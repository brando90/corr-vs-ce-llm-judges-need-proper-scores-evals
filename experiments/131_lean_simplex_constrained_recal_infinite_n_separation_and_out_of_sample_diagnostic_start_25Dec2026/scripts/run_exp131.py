#!/usr/bin/env python3
"""Exp 131B-C: Expanded Out-of-Sample Diagnostic (Zero-Refit Exp 116) & Cluster-Grouped CV-2p Audit.

Part B (Exp 131B):
  Evaluates Exp 116's strictly frozen validation-only 5-fold OOF diagnostic (zero parameter refits,
  verified via SHA-256 of exp116_locked_prospective_model.json) across 8 out-of-Exp-116 pools
  spanning 4 completely unseen dataset families (HelpSteer3, CodeSpec, DICES, ChaosNLI):
    - 1 truly pre-outcome preregistered prospective pool: exp117_helpsteer3_f6 (K=7, nRPS)
    - 7 zero-refit out-of-training archive pools (never used to fit Exp 116):
        exp111_codespec_s45_all11 (K=6, nRPS), exp111_codespec_s45_frontier4 (K=6, nRPS),
        exp57_chaosnli_alphanli_f5 (K=2, nRPS/Brier), exp57_dices350_f5 (K=3, nRPS),
        exp57_dices990_f5 (K=3, nRPS), exp57_chaosnli_snli_f5 (K=3, nominal Brier),
        exp57_chaosnli_mnli_f5 (K=3, nominal Brier).

Part C (Exp 131C):
  Compares strictly cluster-grouped 3-fold inner CV 2p proper selection (`cluster_cv3_proper_2p`)
  against item-level 3-fold CV (`item_cv3_proper_2p`), `proper_insample_2p`, `simplex_j_shrink_2p`,
  `spearman_insample_2p`, `pearson_insample_2p`, `top1_proper_asis`, and `top1_spearman_asis`
  across 17 ordinal/binary pools (12 Exp 130B pools + 5 unseen-family pools, yielding 15 ordinal
  K>=3 pools and 2 binary K=2 pools: FRANK F6 and ChaosNLI-alphaNLI F5) at n in {25, 50, 100, 200}.
"""
from __future__ import annotations

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import csv
import hashlib
import json
import sys
import zlib
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

EXP131_DIR = Path(__file__).resolve().parents[1]
REPO = EXP131_DIR.parents[1]
RESULTS_DIR = EXP131_DIR / "results"

for sub in (
    "experiments/111_multi_frontier_above_base_rate_codespec_human_ratings_selection_start_21Dec2026/scripts",
    "experiments/116_prospective_validation_only_pool_diagnostic_and_lodfo_prediction_start_22Dec2026/scripts",
    "experiments/118_paired_tier_transition_budget_curve_and_top2_proper_ensemble_start_23Dec2026/scripts",
    "experiments/119_lean_ordinal_ambiguity_j_judge_regret_and_convex_simplex_stacking_start_23Dec2026/scripts",
    "experiments/127_lean_single_rating_unbiasedness_pair_rps_and_recal_vs_stacking_crossover_start_25Dec2026/scripts",
    "experiments/130_lean_general_k_ordinal_cutpoint_recal_cv2p_and_exact_variance_start_25Dec2026/scripts",
):
    sys.path.insert(0, str(REPO / sub))

import run_exp111 as E111  # noqa: E402
import run_exp116_prospective_diagnostic as E116  # noqa: E402
import run_exp118 as E118  # noqa: E402
import run_exp119_convex_stacking as E119  # noqa: E402
import run_exp127 as E127  # noqa: E402
import run_exp130 as E130  # noqa: E402

EXP116_LOCKED_PATH = (
    REPO
    / "experiments/116_prospective_validation_only_pool_diagnostic_and_lodfo_prediction_start_22Dec2026"
    / "results/exp116_locked_prospective_model.json"
)
STUDY_A_NPZ = (
    REPO
    / "experiments/39_proper_score_vs_d_study_budget_allocation_start_26Nov2026"
    / "data/processed/study_a_bundle.npz"
)

BUDGETS = (25, 50, 100, 200)
METHODS_C = (
    "cluster_cv3_proper_2p",
    "item_cv3_proper_2p",
    "proper_insample_2p",
    "simplex_j_shrink_2p",
    "spearman_insample_2p",
    "pearson_insample_2p",
    "top1_proper_asis",
    "top1_spearman_asis",
)
PAIR_KEYS_C = [
    ("cluster_cv3_proper_2p", "spearman_insample_2p"),
    ("cluster_cv3_proper_2p", "pearson_insample_2p"),
    ("cluster_cv3_proper_2p", "item_cv3_proper_2p"),
    ("cluster_cv3_proper_2p", "proper_insample_2p"),
    ("cluster_cv3_proper_2p", "simplex_j_shrink_2p"),
    ("item_cv3_proper_2p", "spearman_insample_2p"),
    ("simplex_j_shrink_2p", "spearman_insample_2p"),
]


def _brier_vec(Q: np.ndarray, H: np.ndarray) -> np.ndarray:
    """Linear expected multi-class Brier score E_{Y~H}[||Q - e_Y||^2] = ||Q||^2 - 2 Q.H + 1."""
    return np.sum(Q * Q, axis=1) - 2.0 * np.sum(Q * H, axis=1) + 1.0


def _score_vec(Q: np.ndarray, H: np.ndarray, metric: str) -> np.ndarray:
    if metric == "brier":
        return _brier_vec(Q, H)
    return E116.rps_vec(Q, H)


def _macro_ovr_corr(Q_j: np.ndarray, y_v: np.ndarray, kind: str) -> float:
    """Macro one-vs-rest correlation across K unordered classes (matching Exp 92/57)."""
    K = Q_j.shape[1]
    fn = E116.spearman_1d if kind == "spearman" else E116.pearson_1d
    vals = []
    for k in range(K):
        yk = (y_v == k).astype(np.float64)
        vals.append(fn(Q_j[:, k], yk))
    return float(np.mean(vals))


def _load_codespec_pools() -> list[dict]:
    data_dir = (
        REPO
        / "experiments/111_multi_frontier_above_base_rate_codespec_human_ratings_selection_start_21Dec2026/data"
    )
    with (data_dir / "codespec_items.csv").open() as f:
        item_rows = list(csv.DictReader(f))
    by_id = {r["item_idx"]: r for r in item_rows}
    fc = json.loads((data_dir / "forecasts_11judges.json").read_text())
    judges_meta = fc["judges"]
    judge_names = [j["name"] for j in judges_meta]
    fc_item_ids = fc["item_idx"]
    probs = np.asarray(fc["probs"], dtype=np.float64)        # (J, N, 6) or (N, J, 6)
    valid_mask = np.asarray(fc["valid_mask"], dtype=bool)
    if probs.shape[0] != len(judge_names) and probs.shape[1] == len(judge_names):
        probs = np.transpose(probs, (1, 0, 2))
        valid_mask = np.transpose(valid_mask, (1, 0))
    all_idx = list(range(len(judge_names)))
    fr_idx = [i for i, j in enumerate(judges_meta) if j["tier"] == "frontier"]

    pools = []
    for label, pool_name, j_idxs in [
        ("all_11", "exp111_codespec_s45_all11", all_idx),
        ("frontier_4", "exp111_codespec_s45_frontier4", fr_idx),
    ]:
        keep_pos = []
        for pos, iid in enumerate(fc_item_ids):
            row = by_id.get(iid)
            if row is None or str(row["non_placeholder"]) != "1":
                continue
            if all(bool(valid_mask[j, pos]) for j in j_idxs):
                keep_pos.append(pos)
        H_list, cl_list = [], []
        for pos in keep_pos:
            row = by_id[fc_item_ids[pos]]
            cnt = np.array([float(row[f"c{k}"]) for k in range(6)], dtype=np.float64)
            H_list.append(cnt / cnt.sum())
            cl_list.append(str(row["task_idx"]))
        H = np.stack(H_list, axis=0)
        Q = np.empty((len(j_idxs), len(keep_pos), 6), dtype=np.float64)
        for jj, j in enumerate(j_idxs):
            for ii, pos in enumerate(keep_pos):
                Q[jj, ii] = E116.floor_renorm(probs[j, pos])
        pools.append(
            {
                "name": pool_name,
                "family": "CodeSpec",
                "pool_type": "mixed_11" if label == "all_11" else "frontier_4",
                "provenance": "archive_oos",
                "metric": "nrps",
                "K": 6,
                "Q": Q,
                "H": H,
                "clusters": cl_list,
                "judges": [judge_names[j] for j in j_idxs],
            }
        )
    return pools


def _load_study_a_pools() -> list[dict]:
    raw = np.load(STUDY_A_NPZ, allow_pickle=True)["bundle"].item()
    specs = [
        ("chaosnli_alphanli", "exp57_chaosnli_alphanli_f5", "ChaosNLI", "nrps"),
        ("dices350", "exp57_dices350_f5", "DICES", "nrps"),
        ("dices990", "exp57_dices990_f5", "DICES", "nrps"),
        ("chaosnli_snli", "exp57_chaosnli_snli_f5", "ChaosNLI", "brier"),
        ("chaosnli_mnli", "exp57_chaosnli_mnli_f5", "ChaosNLI", "brier"),
    ]
    pools = []
    for key, name, family, metric in specs:
        v = raw[key]
        counts = np.asarray(v["counts"], dtype=np.float64)
        pj = np.asarray(v["p_judges"], dtype=np.float64)  # (N, J, K)
        jv = np.asarray(v["judge_valid"], dtype=bool)      # (N, J)
        ids = [str(x) for x in v["ids"]]
        mask = jv.all(axis=1) & (counts.sum(axis=1) > 0)
        counts = counts[mask]
        pj = pj[mask]
        ids = [ids[i] for i in range(len(ids)) if mask[i]]
        H = counts / counts.sum(axis=1, keepdims=True)
        # Transpose (N, J, K) -> (J, N, K) and smooth with floor_renorm
        J, N, K = pj.shape[1], pj.shape[0], pj.shape[2]
        Q = np.empty((J, N, K), dtype=np.float64)
        for j in range(J):
            for i in range(N):
                Q[j, i] = E116.floor_renorm(pj[i, j])
        if key == "chaosnli_snli":
            clusters = [x.split("/", 1)[1].split("#", 1)[0] for x in ids]
        else:
            clusters = ids
        pools.append(
            {
                "name": name,
                "family": family,
                "pool_type": "frontier_5",
                "provenance": "archive_oos",
                "metric": metric,
                "K": int(K),
                "Q": Q,
                "H": H,
                "clusters": clusters,
                "judges": [f"frontier_{j}" for j in range(J)],
            }
        )
    return pools


def _eval_one_pool_part_b(args: tuple[dict, dict, int, int, int]) -> dict:
    """Evaluate strictly frozen Exp 116 validation-only 5-fold OOF diagnostic on one OOS pool."""
    ds, locked_model, n_budget, reps, splits = args
    Q, H, K, metric = ds["Q"], ds["H"], ds["K"], ds["metric"]
    J, N, _ = Q.shape
    vals = np.arange(K, dtype=np.float64)
    mu_Q = np.einsum("jnk,k->jn", Q, vals)

    clusters = np.asarray(ds["clusters"], dtype=object)
    uniq_cl = sorted(set(clusters.tolist()))
    cl_to_idx = defaultdict(list)
    for i, c in enumerate(clusters.tolist()):
        cl_to_idx[c].append(i)

    seed = 202612250 + (zlib.crc32(ds["name"].encode("utf-8")) % 10000)
    rng = np.random.default_rng(seed)

    score_all = np.stack([_score_vec(Q[j], H, metric) for j in range(J)], axis=0)
    base_p = E116.floor_renorm(H.mean(axis=0))
    base_vec = _score_vec(np.broadcast_to(base_p, H.shape), H, metric)

    rep_oof_sp, rep_oof_pe = [], []
    rep_test_sp, rep_test_pe = [], []
    rep_flag_sp, rep_flag_pe = [], []
    rep_agree_sp, rep_agree_pe = [], []

    for _ in range(reps):
        draw_cl = rng.choice(uniq_cl, size=len(uniq_cl), replace=True)
        mult = defaultdict(int)
        for c in draw_cl:
            mult[c] += 1
        u_draw = sorted(mult.keys())

        sp_oof_s, sp_oof_p = [], []
        sp_tst_s, sp_tst_p = [], []
        sp_flg_s, sp_flg_p = [], []
        sp_agr_s, sp_agr_p = [], []

        for _s in range(splits):
            perm = rng.permutation(len(u_draw))
            half = len(u_draw) // 2
            val_cl = [u_draw[k] for k in perm[:half]]
            test_cl = [u_draw[k] for k in perm[half:]]
            val_pool = [i for c in val_cl for i in cl_to_idx[c]]
            test_idx = [i for c in test_cl for _m in range(mult[c]) for i in cl_to_idx[c]]
            if len(val_pool) < 15 or not test_idx:
                continue

            n_use = min(n_budget, len(val_pool))
            vi = rng.choice(val_pool, size=n_use, replace=False)
            assert not (set(clusters[vi].tolist()) & set(clusters[test_idx].tolist()))
            y_v = np.array([rng.choice(K, p=H[i]) for i in vi], dtype=np.int64)
            h_oh = np.eye(K, dtype=np.float64)[y_v]
            y_f = y_v.astype(np.float64)
            Q_v = Q[:, vi, :]
            mu_v = mu_Q[:, vi]
            cl_v = clusters[vi]

            # Outer selection on validation draw
            r_v = np.array([float(np.mean(_score_vec(Q_v[j], h_oh, metric))) for j in range(J)])
            if metric == "brier":
                sp_v = np.array([_macro_ovr_corr(Q_v[j], y_v, "spearman") for j in range(J)])
                pe_v = np.array([_macro_ovr_corr(Q_v[j], y_v, "pearson") for j in range(J)])
            else:
                sp_v = np.array([E116.spearman_1d(mu_v[j], y_f) for j in range(J)])
                pe_v = np.array([E116.pearson_1d(mu_v[j], y_f) for j in range(J)])

            j_pr = E116.pick_max(-r_v, rng)
            j_sp = E116.pick_max(sp_v, rng)
            j_pe = E116.pick_max(pe_v, rng)

            base_t = float(np.mean(base_vec[test_idx]))
            r_t_pr = float(np.mean(score_all[j_pr, test_idx]))
            r_t_sp = float(np.mean(score_all[j_sp, test_idx]))
            r_t_pe = float(np.mean(score_all[j_pe, test_idx]))
            sp_tst_s.append(100.0 * (r_t_sp - r_t_pr) / base_t)
            sp_tst_p.append(100.0 * (r_t_pe - r_t_pr) / base_t)
            sp_agr_s.append(float(j_pr == j_sp))
            sp_agr_p.append(float(j_pr == j_pe))

            # Validation-only 5-fold cluster-grouped OOF diagnostic (exact Exp 116 algorithm)
            val_u_cl = sorted(set(cl_v.tolist()))
            cl_perm = rng.permutation(len(val_u_cl))
            n_folds = min(5, len(val_u_cl))
            cl_fold = {val_u_cl[cl_perm[k]]: k % n_folds for k in range(len(val_u_cl))}
            fold_id = np.array([cl_fold[c] for c in cl_v.tolist()], dtype=np.int64)

            base_v_p = E116.floor_renorm(h_oh.mean(axis=0))
            base_v_loss = float(np.mean(_score_vec(np.broadcast_to(base_v_p, h_oh.shape), h_oh, metric)))

            oof_pr_losses, oof_sp_losses, oof_pe_losses = [], [], []
            for f in range(n_folds):
                tr = fold_id != f
                va = ~tr
                if not np.any(tr) or not np.any(va):
                    continue
                Q_tr, h_tr, y_tr, mu_tr = Q_v[:, tr, :], h_oh[tr], y_v[tr], mu_v[:, tr]
                Q_va, h_va = Q_v[:, va, :], h_oh[va]
                r_tr = np.array([float(np.mean(_score_vec(Q_tr[j], h_tr, metric))) for j in range(J)])
                if metric == "brier":
                    s_tr = np.array([_macro_ovr_corr(Q_tr[j], y_tr, "spearman") for j in range(J)])
                    p_tr = np.array([_macro_ovr_corr(Q_tr[j], y_tr, "pearson") for j in range(J)])
                else:
                    s_tr = np.array([E116.spearman_1d(mu_tr[j], y_tr.astype(np.float64)) for j in range(J)])
                    p_tr = np.array([E116.pearson_1d(mu_tr[j], y_tr.astype(np.float64)) for j in range(J)])
                jf_pr = E116.pick_max(-r_tr, rng)
                jf_sp = E116.pick_max(s_tr, rng)
                jf_pe = E116.pick_max(p_tr, rng)
                oof_pr_losses.append(_score_vec(Q_va[jf_pr], h_va, metric))
                oof_sp_losses.append(_score_vec(Q_va[jf_sp], h_va, metric))
                oof_pe_losses.append(_score_vec(Q_va[jf_pe], h_va, metric))

            if oof_pr_losses and base_v_loss > 0:
                l_pr = float(np.mean(np.concatenate(oof_pr_losses)))
                l_sp = float(np.mean(np.concatenate(oof_sp_losses)))
                l_pe = float(np.mean(np.concatenate(oof_pe_losses)))
                d_oof_sp = 100.0 * (l_sp - l_pr) / base_v_loss
                d_oof_pe = 100.0 * (l_pe - l_pr) / base_v_loss
                sp_oof_s.append(d_oof_sp)
                sp_oof_p.append(d_oof_pe)
                thresh = float(locked_model["triage_threshold_sp"])
                sp_flg_s.append(float(d_oof_sp > thresh))
                sp_flg_p.append(float(d_oof_pe > thresh))

        if sp_tst_s and sp_oof_s:
            rep_test_sp.append(float(np.mean(sp_tst_s)))
            rep_test_pe.append(float(np.mean(sp_tst_p)))
            rep_oof_sp.append(float(np.mean(sp_oof_s)))
            rep_oof_pe.append(float(np.mean(sp_oof_p)))
            rep_flag_sp.append(float(np.mean(sp_flg_s)))
            rep_flag_pe.append(float(np.mean(sp_flg_p)))
            rep_agree_sp.append(float(np.mean(sp_agr_s)))
            rep_agree_pe.append(float(np.mean(sp_agr_p)))

    oof_sp_mean = float(np.mean(rep_oof_sp))
    oof_pe_mean = float(np.mean(rep_oof_pe))
    tst_sp = E118._summ_reps(rep_test_sp)
    tst_pe = E118._summ_reps(rep_test_pe)

    # Apply strictly frozen Exp 116 1-feature linear models (ZERO refitting)
    m_sp = locked_model["vs_spearman"]["locked_model_1feat"]
    m_pe = locked_model["vs_pearson"]["locked_model_1feat"]
    pred_lin_sp = float(m_sp["b"] + m_sp["w_oof"] * oof_sp_mean)
    pred_lin_pe = float(m_pe["b"] + m_pe["w_oof"] * oof_pe_mean)

    thresh = float(locked_model["triage_threshold_sp"])
    return {
        "pool": ds["name"],
        "family": ds["family"],
        "pool_type": ds["pool_type"],
        "provenance": ds["provenance"],
        "metric": metric,
        "K": int(K),
        "J": int(J),
        "N": int(N),
        "n_clusters": len(uniq_cl),
        "oof_sp_mean": oof_sp_mean,
        "oof_pe_mean": oof_pe_mean,
        "pred_lin_sp": pred_lin_sp,
        "pred_lin_pe": pred_lin_pe,
        "test_sp": tst_sp,
        "test_pe": tst_pe,
        "abs_err_oof_sp": abs(oof_sp_mean - tst_sp["mean"]),
        "abs_err_oof_pe": abs(oof_pe_mean - tst_pe["mean"]),
        "abs_err_lin_sp": abs(pred_lin_sp - tst_sp["mean"]),
        "abs_err_lin_pe": abs(pred_lin_pe - tst_pe["mean"]),
        "regime_true_sp": bool(tst_sp["mean"] > thresh),
        "regime_pred_oof_sp": bool(oof_sp_mean > thresh),
        "regime_match_sp": bool((tst_sp["mean"] > thresh) == (oof_sp_mean > thresh)),
        "regime_true_pe": bool(tst_pe["mean"] > thresh),
        "regime_pred_oof_pe": bool(oof_pe_mean > thresh),
        "regime_match_pe": bool((tst_pe["mean"] > thresh) == (oof_pe_mean > thresh)),
        "single_split_flag_rate_sp": float(np.mean(rep_flag_sp)),
        "single_split_flag_rate_pe": float(np.mean(rep_flag_pe)),
        "selector_agree_sp": float(np.mean(rep_agree_sp)),
        "selector_agree_pe": float(np.mean(rep_agree_pe)),
    }


def _cluster_cv3_oof_rps_2p(z_j: np.ndarray, g_v: np.ndarray, cl_v: np.ndarray, n_folds: int = 3) -> float:
    """Strictly cluster-grouped 3-fold out-of-fold validation nRPS for 2p recalibration."""
    uniq_cl = list(dict.fromkeys(cl_v.tolist()))
    if len(uniq_cl) < n_folds:
        return E130._cv3_oof_rps_2p(z_j, g_v, n_folds=n_folds)
    # Deterministic balanced cluster-to-fold assignment by cluster size descending
    cl_counts = defaultdict(int)
    for c in cl_v.tolist():
        cl_counts[c] += 1
    ordered_cl = sorted(uniq_cl, key=lambda c: (-cl_counts[c], str(c)))
    fold_loads = [0] * n_folds
    cl_to_fold = {}
    for c in ordered_cl:
        f = int(np.argmin(fold_loads))
        cl_to_fold[c] = f
        fold_loads[f] += cl_counts[c]
    fold_ids = np.array([cl_to_fold[c] for c in cl_v.tolist()], dtype=np.int64)

    oof_sq_err = 0.0
    for f in range(n_folds):
        tr = fold_ids != f
        va = ~tr
        # Guard: zero cluster overlap between inner train and inner val folds
        assert not (set(cl_v[tr].tolist()) & set(cl_v[va].tolist()))
        a_f, d_f = E130._fit_cumlogit_2p_from_z(z_j[tr], g_v[tr])
        p_va = E127._sigmoid(a_f * z_j[va] + d_f)
        if p_va.shape[-1] > 1:
            p_va = np.maximum.accumulate(p_va, axis=-1)
        oof_sq_err += float(np.sum((p_va - g_v[va]) ** 2))
    return oof_sq_err / float(z_j.size)


def _eval_one_pool_part_c(args: tuple[dict, int, int]) -> dict:
    ds, reps, splits = args
    Q, H, K = ds["Q"], ds["H"], ds["K"]
    J, N, _ = Q.shape
    vals = np.arange(K, dtype=np.float64)
    cuts = np.arange(K - 1, dtype=np.int64)[None, :]
    mu_Q = np.einsum("jnk,k->jn", Q, vals)
    Z_all = E127._cdf_logits(Q)

    clusters = np.asarray(ds["clusters"], dtype=object)
    uniq_cl = sorted(set(clusters.tolist()))
    cl_to_idx = defaultdict(list)
    for i, c in enumerate(clusters.tolist()):
        cl_to_idx[c].append(i)

    seed = 202612261 + (zlib.crc32(ds["name"].encode("utf-8")) % 10000)
    rng = np.random.default_rng(seed)

    rps_all = np.stack([E116.rps_vec(Q[j], H) for j in range(J)], axis=0)
    base_p = E116.floor_renorm(H.mean(axis=0))
    base_rps_vec = E116.rps_vec(np.broadcast_to(base_p, H.shape), H)

    rep_skill = {n: {m: [] for m in METHODS_C} for n in BUDGETS}
    rep_diff = {n: {f"{a}_minus_{b}": [] for a, b in PAIR_KEYS_C} for n in BUDGETS}

    for _ in range(reps):
        draw_cl = rng.choice(uniq_cl, size=len(uniq_cl), replace=True)
        mult = defaultdict(int)
        for c in draw_cl:
            mult[c] += 1
        u_draw = sorted(mult.keys())

        sp_skill = {n: {m: [] for m in METHODS_C} for n in BUDGETS}
        sp_diff = {n: {f"{a}_minus_{b}": [] for a, b in PAIR_KEYS_C} for n in BUDGETS}

        for _s in range(splits):
            perm = rng.permutation(len(u_draw))
            half = len(u_draw) // 2
            val_cl = [u_draw[k] for k in perm[:half]]
            test_cl = [u_draw[k] for k in perm[half:]]
            val_pool = [i for c in val_cl for i in cl_to_idx[c]]
            test_idx = [i for c in test_cl for _m in range(mult[c]) for i in cl_to_idx[c]]
            if len(val_pool) < 15 or not test_idx:
                continue

            base_t = float(np.mean(base_rps_vec[test_idx]))
            H_t = H[test_idx]
            Q_t = Q[:, test_idx, :]

            max_n = min(max(BUDGETS), len(val_pool))
            vi_all = rng.choice(val_pool, size=max_n, replace=False)
            assert not (set(clusters[vi_all].tolist()) & set(clusters[test_idx].tolist()))
            y_all = np.array([rng.choice(K, p=H[i]) for i in vi_all], dtype=np.int64)

            for n_b in BUDGETS:
                n_use = min(n_b, len(vi_all))
                vi = vi_all[:n_use]
                y_v = y_all[:n_use]
                cl_v = clusters[vi]
                h_oh = np.eye(K, dtype=np.float64)[y_v]
                g_v = (y_v[:, None] <= cuts).astype(np.float64)
                y_f = y_v.astype(np.float64)
                Q_v = Q[:, vi, :]
                Z_v = Z_all[:, vi, :]
                mu_v = mu_Q[:, vi]

                r_v = np.array([float(np.mean(E116.rps_vec(Q_v[j], h_oh))) for j in range(J)])
                sp_v = np.array([E116.spearman_1d(mu_v[j], y_f) for j in range(J)])
                pe_v = np.array([E116.pearson_1d(mu_v[j], y_f) for j in range(J)])

                j_pr = E116.pick_max(-r_v, rng)
                j_sp = E116.pick_max(sp_v, rng)
                j_pe = E116.pick_max(pe_v, rng)

                # Item-level 3-fold CV (Exp 130B baseline)
                icv_r = np.array([E130._cv3_oof_rps_2p(Z_v[j], g_v, n_folds=3) for j in range(J)])
                j_icv = E116.pick_max(-icv_r, rng)

                # Strictly cluster-grouped 3-fold CV (Exp 131C)
                ccv_r = np.array([_cluster_cv3_oof_rps_2p(Z_v[j], g_v, cl_v, n_folds=3) for j in range(J)])
                j_ccv = E116.pick_max(-ccv_r, rng)

                fit_cache: dict[int, float] = {}

                def _risk_2p(j_idx: int) -> float:
                    if j_idx not in fit_cache:
                        a_j, d_j = E130._fit_cumlogit_2p_from_z(Z_v[j_idx], g_v)
                        fit_cache[j_idx] = float(
                            np.mean(E116.rps_vec(E127.apply_cumlogit(Q_t[j_idx], a_j, d_j), H_t))
                        )
                    return fit_cache[j_idx]

                risk_pr = float(np.mean(rps_all[j_pr, test_idx]))
                risk_sp = float(np.mean(rps_all[j_sp, test_idx]))
                risk_ccv2 = _risk_2p(j_ccv)
                risk_icv2 = _risk_2p(j_icv)
                risk_pr2 = _risk_2p(j_pr)
                risk_sp2 = _risk_2p(j_sp)
                risk_pe2 = _risk_2p(j_pe)

                w_qp = E119.solve_simplex_rps(Q_v, h_oh)
                gamma = min(0.5, 10.0 / float(n_use))
                e1 = np.zeros(J, dtype=np.float64)
                e1[j_pr] = 1.0
                w_shr = (1.0 - gamma) * w_qp + gamma * e1
                q_shr_v = np.tensordot(w_shr, Q_v, axes=([0], [0]))
                q_shr_t = np.tensordot(w_shr, Q_t, axes=([0], [0]))
                a_shr2, d_shr2 = E127.fit_cumlogit_2p(q_shr_v, y_v)
                risk_shr2 = float(np.mean(E116.rps_vec(E127.apply_cumlogit(q_shr_t, a_shr2, d_shr2), H_t)))

                risks = {
                    "cluster_cv3_proper_2p": risk_ccv2,
                    "item_cv3_proper_2p": risk_icv2,
                    "proper_insample_2p": risk_pr2,
                    "simplex_j_shrink_2p": risk_shr2,
                    "spearman_insample_2p": risk_sp2,
                    "pearson_insample_2p": risk_pe2,
                    "top1_proper_asis": risk_pr,
                    "top1_spearman_asis": risk_sp,
                }
                skills = {m: 100.0 * (1.0 - r / base_t) for m, r in risks.items()}
                for m, sk in skills.items():
                    sp_skill[n_b][m].append(sk)
                for a, b in PAIR_KEYS_C:
                    sp_diff[n_b][f"{a}_minus_{b}"].append(skills[a] - skills[b])

        for n_b in BUDGETS:
            if sp_skill[n_b]["cluster_cv3_proper_2p"]:
                for m in METHODS_C:
                    rep_skill[n_b][m].append(float(np.mean(sp_skill[n_b][m])))
                for a, b in PAIR_KEYS_C:
                    k = f"{a}_minus_{b}"
                    rep_diff[n_b][k].append(float(np.mean(sp_diff[n_b][k])))

    return {
        "pool": ds["name"],
        "family": ds["family"],
        "pool_type": ds["pool_type"],
        "is_orig_12": ds.get("is_orig_12", False),
        "is_multi_item_cluster": len(uniq_cl) < int(N),
        "is_binary_k2": int(K) == 2,
        "K": int(K),
        "J": int(J),
        "N": int(N),
        "n_clusters": len(uniq_cl),
        "by_budget": {
            str(n_b): {
                "skills": {m: E118._summ_reps(rep_skill[n_b][m]) for m in METHODS_C},
                "diffs": {k: E118._summ_reps(rep_diff[n_b][k]) for k in rep_diff[n_b]},
            }
            for n_b in BUDGETS
        },
    }


def _agg_part_b_subset(rows: list[dict]) -> dict:
    if not rows:
        return {}
    oof_sp = np.array([r["oof_sp_mean"] for r in rows], dtype=np.float64)
    tst_sp = np.array([r["test_sp"]["mean"] for r in rows], dtype=np.float64)
    oof_pe = np.array([r["oof_pe_mean"] for r in rows], dtype=np.float64)
    tst_pe = np.array([r["test_pe"]["mean"] for r in rows], dtype=np.float64)
    lin_sp = np.array([r["pred_lin_sp"] for r in rows], dtype=np.float64)
    lin_pe = np.array([r["pred_lin_pe"] for r in rows], dtype=np.float64)
    return {
        "n_pools": len(rows),
        "n_families": len({r["family"] for r in rows}),
        "families": sorted({r["family"] for r in rows}),
        "spearman": {
            "oof_mae": float(np.mean(np.abs(oof_sp - tst_sp))),
            "lin_mae": float(np.mean(np.abs(lin_sp - tst_sp))),
            "pearson_r": float(E116.pearson_1d(oof_sp, tst_sp)) if len(rows) >= 2 else None,
            "spearman_r": float(E116.spearman_1d(oof_sp, tst_sp)) if len(rows) >= 2 else None,
            "regime_acc_count": int(sum(r["regime_match_sp"] for r in rows)),
            "regime_acc": float(np.mean([r["regime_match_sp"] for r in rows])),
            "n_ci_lt0": int(sum(r["test_sp"]["hi"] < 0.0 for r in rows)),
        },
        "pearson": {
            "oof_mae": float(np.mean(np.abs(oof_pe - tst_pe))),
            "lin_mae": float(np.mean(np.abs(lin_pe - tst_pe))),
            "pearson_r": float(E116.pearson_1d(oof_pe, tst_pe)) if len(rows) >= 2 else None,
            "spearman_r": float(E116.spearman_1d(oof_pe, tst_pe)) if len(rows) >= 2 else None,
            "regime_acc_count": int(sum(r["regime_match_pe"] for r in rows)),
            "regime_acc": float(np.mean([r["regime_match_pe"] for r in rows])),
            "n_ci_lt0": int(sum(r["test_pe"]["hi"] < 0.0 for r in rows)),
        },
    }


def _agg_part_c_subset(rows: list[dict]) -> dict:
    out = {}
    for n_b in BUDGETS:
        key = str(n_b)
        skills_agg = {
            m: {
                "mean": float(np.mean([r["by_budget"][key]["skills"][m]["mean"] for r in rows])),
                "median": float(np.median([r["by_budget"][key]["skills"][m]["mean"] for r in rows])),
            }
            for m in METHODS_C
        }
        diffs_agg = {}
        for a, b in PAIR_KEYS_C:
            dk = f"{a}_minus_{b}"
            vals = [r["by_budget"][key]["diffs"][dk]["mean"] for r in rows]
            los = [r["by_budget"][key]["diffs"][dk]["lo"] for r in rows]
            his = [r["by_budget"][key]["diffs"][dk]["hi"] for r in rows]
            diffs_agg[dk] = {
                "mean": float(np.mean(vals)),
                "median": float(np.median(vals)),
                "n_pos": int(sum(v > 0.0 for v in vals)),
                "n_ci_gt0": int(sum(lo > 0.0 for lo in los)),
                "n_ci_lt0": int(sum(hi < 0.0 for hi in his)),
                "n_pools": len(rows),
            }
        out[key] = {"skills": skills_agg, "diffs": diffs_agg}
    return out


def main() -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    locked_bytes = EXP116_LOCKED_PATH.read_bytes()
    locked_sha256 = hashlib.sha256(locked_bytes).hexdigest()
    locked_model = json.loads(locked_bytes.decode("utf-8"))

    # Load all pools
    orig_12 = E118.load_all_local_pools_with_117()
    for p in orig_12:
        p["is_orig_12"] = True
        p["metric"] = "nrps"
        p["provenance"] = "prospective" if p["name"] == "exp117_helpsteer3_f6" else "exp116_train"

    codespec_pools = _load_codespec_pools()
    study_a_pools = _load_study_a_pools()
    hs3_pool = [p for p in orig_12 if p["name"] == "exp117_helpsteer3_f6"][0]

    # Part B: 8 strictly out-of-Exp-116 pools across 4 unseen dataset families
    oos_pools_b = [hs3_pool] + codespec_pools + study_a_pools
    print(f"[Exp 131B] Running zero-refit Exp 116 diagnostic on {len(oos_pools_b)} out-of-Exp-116 pools...")
    with ProcessPoolExecutor(max_workers=min(8, os.cpu_count() or 4)) as ex:
        part_b_rows = list(ex.map(_eval_one_pool_part_b, [(p, locked_model, 100, 80, 5) for p in oos_pools_b]))

    part_b_summary = {
        "exp116_locked_model_sha256": locked_sha256,
        "protocol": "n=100 single validation ratings, 80x5 cluster-disjoint splits, strictly frozen Exp 116 diagnostic (0 refits)",
        "prospective_1": _agg_part_b_subset([r for r in part_b_rows if r["provenance"] == "prospective"]),
        "archive_oos_7": _agg_part_b_subset([r for r in part_b_rows if r["provenance"] == "archive_oos"]),
        "ordinal_binary_oos_6": _agg_part_b_subset([r for r in part_b_rows if r["metric"] == "nrps"]),
        "all_oos_8": _agg_part_b_subset(part_b_rows),
        "per_pool": part_b_rows,
    }

    # Write Part B CSV
    with (RESULTS_DIR / "exp131b_oos_diagnostic.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "pool", "family", "provenance", "metric", "K", "J", "N", "n_clusters",
            "oof_sp", "test_sp", "test_sp_lo", "test_sp_hi", "lin_sp", "match_sp",
            "oof_pe", "test_pe", "test_pe_lo", "test_pe_hi", "lin_pe", "match_pe",
            "flag_rate_sp", "flag_rate_pe",
        ])
        for r in part_b_rows:
            w.writerow([
                r["pool"], r["family"], r["provenance"], r["metric"], r["K"], r["J"], r["N"], r["n_clusters"],
                f"{r['oof_sp_mean']:.4f}", f"{r['test_sp']['mean']:.4f}",
                f"{r['test_sp']['lo']:.4f}", f"{r['test_sp']['hi']:.4f}",
                f"{r['pred_lin_sp']:.4f}", int(r["regime_match_sp"]),
                f"{r['oof_pe_mean']:.4f}", f"{r['test_pe']['mean']:.4f}",
                f"{r['test_pe']['lo']:.4f}", f"{r['test_pe']['hi']:.4f}",
                f"{r['pred_lin_pe']:.4f}", int(r["regime_match_pe"]),
                f"{r['single_split_flag_rate_sp']:.4f}", f"{r['single_split_flag_rate_pe']:.4f}",
            ])

    # Part C: 17 ordinal/binary pools (12 orig + 2 CodeSpec + 3 Study-A ordinal/binary)
    part_c_pools = list(orig_12) + codespec_pools + [p for p in study_a_pools if p["metric"] == "nrps"]
    print(f"[Exp 131C] Running Cluster-CV3-Pr+2p vs Item-CV3-Pr+2p across {len(part_c_pools)} ordinal/binary pools...")
    with ProcessPoolExecutor(max_workers=min(8, os.cpu_count() or 4)) as ex:
        part_c_rows = list(ex.map(_eval_one_pool_part_c, [(p, 80, 5) for p in part_c_pools]))

    part_c_summary = {
        "protocol": "80x5 cluster-disjoint outer splits, n in {25, 50, 100, 200}, strictly cluster-grouped inner 3-fold CV vs item-level 3-fold CV",
        "all_17": _agg_part_c_subset(part_c_rows),
        "ordinal_k_ge_3_15": _agg_part_c_subset([r for r in part_c_rows if not r["is_binary_k2"]]),
        "binary_k2_2": _agg_part_c_subset([r for r in part_c_rows if r["is_binary_k2"]]),
        "orig_12": _agg_part_c_subset([r for r in part_c_rows if r["is_orig_12"]]),
        "multi_item_clustered_pools": _agg_part_c_subset([r for r in part_c_rows if r["is_multi_item_cluster"]]),
        "per_pool": part_c_rows,
    }

    with (RESULTS_DIR / "exp131c_cluster_cv2p_per_pool.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "pool", "family", "K", "J", "N", "n_clusters", "is_binary_k2", "is_orig_12", "budget_n",
            "cluster_cv3_2p", "item_cv3_2p", "pr_2p", "shrink_2p", "sp_2p", "pe_2p",
            "ccv3_minus_sp2p", "ccv3_minus_sp2p_lo", "ccv3_minus_sp2p_hi",
            "ccv3_minus_icv3", "ccv3_minus_icv3_lo", "ccv3_minus_icv3_hi",
        ])
        for r in part_c_rows:
            for n_b in BUDGETS:
                bk = r["by_budget"][str(n_b)]
                sk = bk["skills"]
                d_sp = bk["diffs"]["cluster_cv3_proper_2p_minus_spearman_insample_2p"]
                d_ic = bk["diffs"]["cluster_cv3_proper_2p_minus_item_cv3_proper_2p"]
                w.writerow([
                    r["pool"], r["family"], r["K"], r["J"], r["N"], r["n_clusters"],
                    int(r["is_binary_k2"]), int(r["is_orig_12"]), n_b,
                    f"{sk['cluster_cv3_proper_2p']['mean']:.4f}",
                    f"{sk['item_cv3_proper_2p']['mean']:.4f}",
                    f"{sk['proper_insample_2p']['mean']:.4f}",
                    f"{sk['simplex_j_shrink_2p']['mean']:.4f}",
                    f"{sk['spearman_insample_2p']['mean']:.4f}",
                    f"{sk['pearson_insample_2p']['mean']:.4f}",
                    f"{d_sp['mean']:.4f}", f"{d_sp['lo']:.4f}", f"{d_sp['hi']:.4f}",
                    f"{d_ic['mean']:.4f}", f"{d_ic['lo']:.4f}", f"{d_ic['hi']:.4f}",
                ])

    summary = {
        "experiment": "Exp 131B-C",
        "part_b_oos_diagnostic": part_b_summary,
        "part_c_cluster_cv2p": part_c_summary,
    }
    (RESULTS_DIR / "exp131_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print("[Exp 131B] all_oos_8:", json.dumps(part_b_summary["all_oos_8"], indent=2))
    print("[Exp 131B] archive_oos_7:", json.dumps(part_b_summary["archive_oos_7"], indent=2))
    print("[Exp 131C] all_17 n=100/200:", json.dumps({k: part_c_summary["all_17"][k]["diffs"]["cluster_cv3_proper_2p_minus_spearman_insample_2p"] for k in ("100", "200")}, indent=2))
    print("[Exp 131C] ordinal_15 n=100/200:", json.dumps({k: part_c_summary["ordinal_k_ge_3_15"][k]["diffs"]["cluster_cv3_proper_2p_minus_spearman_insample_2p"] for k in ("100", "200")}, indent=2))
    print("[Exp 131C] binary_2 n=100/200:", json.dumps({k: part_c_summary["binary_k2_2"][k]["diffs"]["cluster_cv3_proper_2p_minus_spearman_insample_2p"] for k in ("100", "200")}, indent=2))
    print("[Exp 131C] orig_12 ccv3-icv3 n=100/200:", json.dumps({k: part_c_summary["orig_12"][k]["diffs"]["cluster_cv3_proper_2p_minus_item_cv3_proper_2p"] for k in ("100", "200")}, indent=2))


if __name__ == "__main__":
    main()
