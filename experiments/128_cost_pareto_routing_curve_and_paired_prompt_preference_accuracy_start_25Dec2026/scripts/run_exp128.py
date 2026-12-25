#!/usr/bin/env python3
"""Exp 128:
- Part A (Full Cost-Aware Fast -> Flagship Compute-Budget Pareto Curve & Uncertainty-Rule Ablation):
  Across all 8 multi-tier pools (Exp 96 x4, CodeSpec All-11 clean N=159, HS2 F6, FRANK F6, HS3 F6;
  n=100 single-rating validation, 80x5 cluster-disjoint splits), sweeps flagship routing budget
  alpha in {0.0, 0.05, 0.10, 0.20, 0.30, 0.50, 1.0} comparing 6 routing policies:
    proper_urps, proper_entropy, proper_least_conf, proper_exact_random, spearman_urps, pearson_urps.
  Reports deployed nRPS skill at each alpha and trapezoidal Area Under the Cost-Skill Curve (AUCSC).
- Part B (Within-Cluster Multi-Response Pairwise Human-Preference Accuracy & Best-of-k Regret):
  Across all 3 strictly distinct Git-tracked multi-response-per-cluster benchmarks (FRANK F6 198x3,
  HelpSteer2 F6 240x2, CodeSpec All-11 clean 45 tasks / 159 specs; n=100, 80x5 cluster-disjoint splits),
  evaluates Top-1 Proper, Simplex-J-Shrink, Top-1 Spearman, and Top-1 Pearson on:
    (1) within-cluster non-tied pairwise preference accuracy (%),
    (2) within-cluster Best-of-k human-score regret (% of ordinal scale K-1),
    (3) within-cluster item-mean RMSE (% of ordinal scale K-1),
    (4) item-level held-out nRPS skill (sp).
"""
from __future__ import annotations

import csv
import json
import os
import sys
import zlib
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

EXP128_DIR = Path(__file__).resolve().parents[1]
REPO = EXP128_DIR.parents[1]
RESULTS_DIR = EXP128_DIR / "results"

for sub in (
    "experiments/116_prospective_validation_only_pool_diagnostic_and_lodfo_prediction_start_22Dec2026/scripts",
    "experiments/118_paired_tier_transition_budget_curve_and_top2_proper_ensemble_start_23Dec2026/scripts",
    "experiments/119_lean_ordinal_ambiguity_j_judge_regret_and_convex_simplex_stacking_start_23Dec2026/scripts",
    "experiments/126_cost_aware_pareto_frontier_judge_routing_and_leaderboard_system_ranking_regret_start_23Dec2026/scripts",
):
    sys.path.insert(0, str(REPO / sub))

import run_exp116_prospective_diagnostic as E116  # noqa: E402
import run_exp118 as E118  # noqa: E402
import run_exp119_convex_stacking as E119  # noqa: E402
import run_exp126_cascade as E126  # noqa: E402

ALPHAS = (0.0, 0.05, 0.10, 0.20, 0.30, 0.50, 1.0)
POLICIES_A = (
    "proper_urps",
    "proper_entropy",
    "proper_least_conf",
    "proper_exact_random",
    "spearman_urps",
    "pearson_urps",
)


def norm_shannon_entropy(q: np.ndarray) -> np.ndarray:
    K = q.shape[-1]
    qc = np.clip(q, 1e-12, 1.0)
    return -np.sum(qc * np.log(qc), axis=-1) / float(np.log(K))


def least_confidence(q: np.ndarray) -> np.ndarray:
    return 1.0 - np.max(q, axis=-1)


def routed_risk(rps_fast: np.ndarray, rps_flag: np.ndarray, score: np.ndarray, alpha: float) -> float:
    M = len(rps_fast)
    k = int(np.floor(alpha * M))
    if k <= 0:
        return float(np.mean(rps_fast))
    if k >= M:
        return float(np.mean(rps_flag))
    order = np.argsort(-score, kind="mergesort")
    top_k = order[:k]
    return float((np.sum(rps_fast) - np.sum(rps_fast[top_k]) + np.sum(rps_flag[top_k])) / float(M))


def exact_random_risk(rps_fast: np.ndarray, rps_flag: np.ndarray, alpha: float) -> float:
    M = len(rps_fast)
    k = int(np.floor(alpha * M))
    f = float(k) / float(M)
    return float((1.0 - f) * np.mean(rps_fast) + f * np.mean(rps_flag))


def _eval_part_a_one(args: tuple[dict, int, int, int]) -> dict:
    ds, n_budget, reps, splits = args
    Q, H, K = ds["Q"], ds["H"], ds["K"]
    J, N, _ = Q.shape
    fast_idx, flag_idx = E126.split_fast_flagship_indices(ds)
    vals = np.arange(K, dtype=np.float64)
    mu_Q = np.einsum("jnk,k->jn", Q, vals)
    clusters = np.asarray(ds["clusters"], dtype=object)
    uniq_cl = sorted(set(clusters.tolist()))
    cl_to_idx = defaultdict(list)
    for i, c in enumerate(clusters.tolist()):
        cl_to_idx[c].append(i)

    seed = 202612281 + (zlib.crc32(ds["name"].encode("utf-8")) % 10000)
    rng = np.random.default_rng(seed)

    rps_all = np.stack([E116.rps_vec(Q[j], H) for j in range(J)], axis=0)
    u_rps_all = np.stack([E126.self_uncertainty_vec(Q[j]) for j in range(J)], axis=0)
    ent_all = np.stack([norm_shannon_entropy(Q[j]) for j in range(J)], axis=0)
    lc_all = np.stack([least_confidence(Q[j]) for j in range(J)], axis=0)
    base_p = E116.floor_renorm(H.mean(axis=0))
    base_rps = E116.rps_vec(np.broadcast_to(base_p, H.shape), H)

    alpha_arr = np.asarray(ALPHAS, dtype=np.float64)
    rep_curve = {pol: {a: [] for a in ALPHAS} for pol in POLICIES_A}
    rep_aucsc = {pol: [] for pol in POLICIES_A}
    diff_pairs = [
        ("proper_urps", "spearman_urps"),
        ("proper_urps", "pearson_urps"),
        ("proper_urps", "proper_exact_random"),
        ("proper_urps", "proper_entropy"),
        ("proper_urps", "proper_least_conf"),
        ("proper_entropy", "proper_exact_random"),
        ("proper_least_conf", "proper_exact_random"),
    ]
    rep_aucsc_diff = {f"{a}_minus_{b}": [] for a, b in diff_pairs}

    for _ in range(reps):
        draw_cl = rng.choice(uniq_cl, size=len(uniq_cl), replace=True)
        mult = defaultdict(int)
        for c in draw_cl:
            mult[c] += 1
        u_draw = sorted(mult.keys())

        sp_curve = {pol: {a: [] for a in ALPHAS} for pol in POLICIES_A}
        sp_aucsc = {pol: [] for pol in POLICIES_A}
        sp_aucsc_diff = {f"{a}_minus_{b}": [] for a, b in diff_pairs}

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

            y_val = np.array([rng.choice(K, p=H[i]) for i in vi], dtype=np.int64)
            h_oh = np.eye(K, dtype=np.float64)[y_val]
            y_f = y_val.astype(np.float64)
            Q_v = Q[:, vi, :]
            mu_v = mu_Q[:, vi]

            r_v = np.array([float(np.mean(E116.rps_vec(Q_v[j], h_oh))) for j in range(J)])
            sp_v = np.array([E116.spearman_1d(mu_v[j], y_f) for j in range(J)])
            pe_v = np.array([E116.pearson_1d(mu_v[j], y_f) for j in range(J)])

            j_fast_pr = fast_idx[E116.pick_max(-r_v[fast_idx], rng)]
            j_flag_pr = flag_idx[E116.pick_max(-r_v[flag_idx], rng)]
            j_fast_sp = fast_idx[E116.pick_max(sp_v[fast_idx], rng)]
            j_flag_sp = flag_idx[E116.pick_max(sp_v[flag_idx], rng)]
            j_fast_pe = fast_idx[E116.pick_max(pe_v[fast_idx], rng)]
            j_flag_pe = flag_idx[E116.pick_max(pe_v[flag_idx], rng)]

            base_t = float(np.mean(base_rps[test_idx]))
            rf_pr = rps_all[j_fast_pr, test_idx]
            rg_pr = rps_all[j_flag_pr, test_idx]
            rf_sp = rps_all[j_fast_sp, test_idx]
            rg_sp = rps_all[j_flag_sp, test_idx]
            rf_pe = rps_all[j_fast_pe, test_idx]
            rg_pe = rps_all[j_flag_pe, test_idx]

            u_pr = u_rps_all[j_fast_pr, test_idx]
            e_pr = ent_all[j_fast_pr, test_idx]
            l_pr = lc_all[j_fast_pr, test_idx]
            u_sp = u_rps_all[j_fast_sp, test_idx]
            u_pe = u_rps_all[j_fast_pe, test_idx]

            sk_curves = {pol: [] for pol in POLICIES_A}
            for a in ALPHAS:
                r_map = {
                    "proper_urps": routed_risk(rf_pr, rg_pr, u_pr, a),
                    "proper_entropy": routed_risk(rf_pr, rg_pr, e_pr, a),
                    "proper_least_conf": routed_risk(rf_pr, rg_pr, l_pr, a),
                    "proper_exact_random": exact_random_risk(rf_pr, rg_pr, a),
                    "spearman_urps": routed_risk(rf_sp, rg_sp, u_sp, a),
                    "pearson_urps": routed_risk(rf_pe, rg_pe, u_pe, a),
                }
                for pol, rv in r_map.items():
                    sk = 100.0 * (1.0 - rv / base_t)
                    sp_curve[pol][a].append(sk)
                    sk_curves[pol].append(sk)

            aucs = {pol: float(np.trapezoid(sk_curves[pol], alpha_arr)) for pol in POLICIES_A}
            for pol, av in aucs.items():
                sp_aucsc[pol].append(av)
            for a_p, b_p in diff_pairs:
                sp_aucsc_diff[f"{a_p}_minus_{b_p}"].append(aucs[a_p] - aucs[b_p])

        if sp_aucsc["proper_urps"]:
            for pol in POLICIES_A:
                rep_aucsc[pol].append(float(np.mean(sp_aucsc[pol])))
                for a in ALPHAS:
                    rep_curve[pol][a].append(float(np.mean(sp_curve[pol][a])))
            for k in sp_aucsc_diff:
                rep_aucsc_diff[k].append(float(np.mean(sp_aucsc_diff[k])))

    return {
        "pool": ds["name"],
        "family": ds["family"],
        "K": K,
        "J": J,
        "N": N,
        "n_fast": len(fast_idx),
        "n_flag": len(flag_idx),
        "aucsc": {pol: E118._summ_reps(rep_aucsc[pol]) for pol in POLICIES_A},
        "aucsc_diffs": {k: E118._summ_reps(v) for k, v in rep_aucsc_diff.items()},
        "curve": {
            pol: {f"{a:.2f}": E118._summ_reps(rep_curve[pol][a]) for a in ALPHAS}
            for pol in POLICIES_A
        },
    }


def within_cluster_metrics(
    q_pred: np.ndarray,
    h_true: np.ndarray,
    cluster_ids: np.ndarray,
    K: int,
) -> tuple[float, float, float]:
    """Return (pairwise_pref_acc_pct, best_of_k_regret_pct, cond_cal_rmse_pct)."""
    vals = np.arange(K, dtype=np.float64)
    mu_p = q_pred @ vals
    mu_t = h_true @ vals

    by_cl = defaultdict(list)
    for i, c in enumerate(cluster_ids.tolist()):
        by_cl[c].append(i)

    n_pairs = 0
    n_correct = 0.0
    regrets = []
    multi_idx = []

    for idxs in by_cl.values():
        if len(idxs) < 2:
            continue
        multi_idx.extend(idxs)
        mt = mu_t[idxs]
        mp = mu_p[idxs]
        # Pairwise preference accuracy on non-tied human pairs
        m = len(idxs)
        for a in range(m):
            for b in range(a + 1, m):
                dt = mt[a] - mt[b]
                if abs(dt) < 1e-12:
                    continue
                dp = mp[a] - mp[b]
                n_pairs += 1
                if abs(dp) < 1e-12:
                    n_correct += 0.5
                elif (dp > 0.0) == (dt > 0.0):
                    n_correct += 1.0
        # Best-of-k regret (average over exact judge argmax ties)
        max_mp = float(np.max(mp))
        winners = np.flatnonzero(np.abs(mp - max_mp) <= 1e-12)
        picked_true = float(np.mean(mt[winners]))
        regrets.append(100.0 * (float(np.max(mt)) - picked_true) / float(K - 1))

    pair_acc = 100.0 * n_correct / float(n_pairs) if n_pairs > 0 else float("nan")
    bok_reg = float(np.mean(regrets)) if regrets else float("nan")
    cal_rmse = 100.0 * float(np.sqrt(np.mean((mu_p[multi_idx] - mu_t[multi_idx]) ** 2))) / float(K - 1)
    return pair_acc, bok_reg, cal_rmse


def _eval_part_b_one(args: tuple[dict, int, int, int]) -> dict:
    ds, n_budget, reps, splits = args
    Q, H, K = ds["Q"], ds["H"], ds["K"]
    J, N, _ = Q.shape
    vals = np.arange(K, dtype=np.float64)
    mu_Q = np.einsum("jnk,k->jn", Q, vals)
    clusters = np.asarray(ds["clusters"], dtype=object)
    uniq_cl = sorted(set(clusters.tolist()))
    cl_to_idx = defaultdict(list)
    for i, c in enumerate(clusters.tolist()):
        cl_to_idx[c].append(i)

    seed = 202612282 + (zlib.crc32(ds["name"].encode("utf-8")) % 10000)
    rng = np.random.default_rng(seed)
    rps_all = np.stack([E116.rps_vec(Q[j], H) for j in range(J)], axis=0)
    base_p = E116.floor_renorm(H.mean(axis=0))
    base_rps = E116.rps_vec(np.broadcast_to(base_p, H.shape), H)

    keys = [
        "pair_acc_pr", "pair_acc_shr", "pair_acc_sp", "pair_acc_pe",
        "pair_acc_diff_pr_vs_sp", "pair_acc_diff_pr_vs_pe",
        "pair_acc_diff_shr_vs_sp", "pair_acc_diff_shr_vs_pe",
        "bok_reg_pr", "bok_reg_shr", "bok_reg_sp", "bok_reg_pe",
        "bok_reg_red_pr_vs_sp", "bok_reg_red_pr_vs_pe",
        "bok_reg_red_shr_vs_sp", "bok_reg_red_shr_vs_pe",
        "cal_rmse_pr", "cal_rmse_shr", "cal_rmse_sp", "cal_rmse_pe",
        "cal_rmse_red_pr_vs_sp", "cal_rmse_red_pr_vs_pe",
        "cal_rmse_red_shr_vs_sp", "cal_rmse_red_shr_vs_pe",
        "nrps_gain_pr_vs_sp", "nrps_gain_pr_vs_pe",
        "nrps_gain_shr_vs_sp", "nrps_gain_shr_vs_pe",
    ]
    rep_acc = {k: [] for k in keys}

    for _ in range(reps):
        draw_cl = rng.choice(uniq_cl, size=len(uniq_cl), replace=True)
        mult = defaultdict(int)
        for c in draw_cl:
            mult[c] += 1
        u_draw = sorted(mult.keys())
        sp_acc = {k: [] for k in keys}

        for _s in range(splits):
            perm = rng.permutation(len(u_draw))
            half = len(u_draw) // 2
            val_cl = [u_draw[k] for k in perm[:half]]
            test_cl = [u_draw[k] for k in perm[half:]]
            val_pool = [i for c in val_cl for i in cl_to_idx[c]]
            # Keep unique test items per cluster (with cluster-level weighting via unique cluster IDs per copy)
            test_idx = []
            test_cl_ids = []
            for c in test_cl:
                for m_copy in range(mult[c]):
                    for i in cl_to_idx[c]:
                        test_idx.append(i)
                        test_cl_ids.append(f"{c}__rep{m_copy}")
            if len(val_pool) < 15 or not test_idx:
                continue
            n_use = min(n_budget, len(val_pool))
            vi = rng.choice(val_pool, size=n_use, replace=False)
            assert not (set(clusters[vi].tolist()) & set(clusters[test_idx].tolist()))

            y_val = np.array([rng.choice(K, p=H[i]) for i in vi], dtype=np.int64)
            h_oh = np.eye(K, dtype=np.float64)[y_val]
            y_f = y_val.astype(np.float64)
            Q_v = Q[:, vi, :]
            mu_v = mu_Q[:, vi]

            r_v = np.array([float(np.mean(E116.rps_vec(Q_v[j], h_oh))) for j in range(J)])
            sp_v = np.array([E116.spearman_1d(mu_v[j], y_f) for j in range(J)])
            pe_v = np.array([E116.pearson_1d(mu_v[j], y_f) for j in range(J)])
            j_pr = E116.pick_max(-r_v, rng)
            j_sp = E116.pick_max(sp_v, rng)
            j_pe = E116.pick_max(pe_v, rng)

            w_qp = E119.solve_simplex_rps(Q_v, h_oh)
            gamma = min(0.5, 10.0 / float(n_use))
            e1 = np.zeros(J, dtype=np.float64)
            e1[j_pr] = 1.0
            w_shr = (1.0 - gamma) * w_qp + gamma * e1

            H_t = H[test_idx]
            cl_t = np.asarray(test_cl_ids, dtype=object)
            q_pr_t = Q[j_pr, test_idx]
            q_sp_t = Q[j_sp, test_idx]
            q_pe_t = Q[j_pe, test_idx]
            q_shr_t = np.tensordot(w_shr, Q[:, test_idx, :], axes=([0], [0]))

            pa_pr, bk_pr, cr_pr = within_cluster_metrics(q_pr_t, H_t, cl_t, K)
            pa_shr, bk_shr, cr_shr = within_cluster_metrics(q_shr_t, H_t, cl_t, K)
            pa_sp, bk_sp, cr_sp = within_cluster_metrics(q_sp_t, H_t, cl_t, K)
            pa_pe, bk_pe, cr_pe = within_cluster_metrics(q_pe_t, H_t, cl_t, K)
            if np.isnan(pa_pr):
                continue

            base_t = float(np.mean(base_rps[test_idx]))
            r_pr_t = float(np.mean(rps_all[j_pr, test_idx]))
            r_sp_t = float(np.mean(rps_all[j_sp, test_idx]))
            r_pe_t = float(np.mean(rps_all[j_pe, test_idx]))
            r_shr_t = float(np.mean(E116.rps_vec(q_shr_t, H_t)))

            vals_map = {
                "pair_acc_pr": pa_pr, "pair_acc_shr": pa_shr, "pair_acc_sp": pa_sp, "pair_acc_pe": pa_pe,
                "pair_acc_diff_pr_vs_sp": pa_pr - pa_sp, "pair_acc_diff_pr_vs_pe": pa_pr - pa_pe,
                "pair_acc_diff_shr_vs_sp": pa_shr - pa_sp, "pair_acc_diff_shr_vs_pe": pa_shr - pa_pe,
                "bok_reg_pr": bk_pr, "bok_reg_shr": bk_shr, "bok_reg_sp": bk_sp, "bok_reg_pe": bk_pe,
                "bok_reg_red_pr_vs_sp": bk_sp - bk_pr, "bok_reg_red_pr_vs_pe": bk_pe - bk_pr,
                "bok_reg_red_shr_vs_sp": bk_sp - bk_shr, "bok_reg_red_shr_vs_pe": bk_pe - bk_shr,
                "cal_rmse_pr": cr_pr, "cal_rmse_shr": cr_shr, "cal_rmse_sp": cr_sp, "cal_rmse_pe": cr_pe,
                "cal_rmse_red_pr_vs_sp": cr_sp - cr_pr, "cal_rmse_red_pr_vs_pe": cr_pe - cr_pr,
                "cal_rmse_red_shr_vs_sp": cr_sp - cr_shr, "cal_rmse_red_shr_vs_pe": cr_pe - cr_shr,
                "nrps_gain_pr_vs_sp": 100.0 * (r_sp_t - r_pr_t) / base_t,
                "nrps_gain_pr_vs_pe": 100.0 * (r_pe_t - r_pr_t) / base_t,
                "nrps_gain_shr_vs_sp": 100.0 * (r_sp_t - r_shr_t) / base_t,
                "nrps_gain_shr_vs_pe": 100.0 * (r_pe_t - r_shr_t) / base_t,
            }
            for k, v in vals_map.items():
                sp_acc[k].append(v)

        if sp_acc["pair_acc_pr"]:
            for k in keys:
                rep_acc[k].append(float(np.mean(sp_acc[k])))

    n_multi_cl = sum(1 for idxs in cl_to_idx.values() if len(idxs) >= 2)
    return {
        "pool": ds["name"],
        "family": ds["family"],
        "K": K,
        "J": J,
        "N": N,
        "n_unique_clusters": len(uniq_cl),
        "n_multi_response_clusters": n_multi_cl,
        "metrics": {k: E118._summ_reps(rep_acc[k]) for k in keys},
    }


def main() -> int:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    all12 = E118.load_all_local_pools_with_117()
    by_name = {p["name"]: p for p in all12}
    codespec = E126.load_codespec_pool()

    # 8 multi-tier pools for Part A (exact match to Exp 126B)
    pools_a = [
        by_name["exp96_humicroedit_codex"],
        by_name["exp96_sbic_offensive_codex"],
        by_name["exp96_dynasent_r1_codex"],
        by_name["exp96_dynasent_r2_codex"],
        codespec,
        by_name["exp112b_helpsteer2_f6"],
        by_name["exp113a_frank_f6"],
        by_name["exp117_helpsteer3_f6"],
    ]

    # 3 strictly distinct Git-tracked multi-response-per-cluster benchmarks for Part B
    pools_b = [
        by_name["exp113a_frank_f6"],
        by_name["exp112b_helpsteer2_f6"],
        codespec,
    ]

    workers = min(8, os.cpu_count() or 1)
    n_budget, reps, splits = 100, 80, 5

    with ProcessPoolExecutor(max_workers=workers) as ex:
        rows_a = list(ex.map(_eval_part_a_one, [(p, n_budget, reps, splits) for p in pools_a]))
        rows_b = list(ex.map(_eval_part_b_one, [(p, n_budget, reps, splits) for p in pools_b]))

    # Aggregate Part A
    agg_a_aucsc = {
        pol: {
            "mean": float(np.mean([r["aucsc"][pol]["mean"] for r in rows_a])),
            "median": float(np.median([r["aucsc"][pol]["mean"] for r in rows_a])),
        }
        for pol in POLICIES_A
    }
    diff_keys = list(rows_a[0]["aucsc_diffs"].keys())
    agg_a_diffs = {}
    for k in diff_keys:
        ds_list = [r["aucsc_diffs"][k] for r in rows_a]
        means = [d["mean"] for d in ds_list]
        agg_a_diffs[k] = {
            "mean": float(np.mean(means)),
            "median": float(np.median(means)),
            "pos_pools": int(sum(m > 0.0 for m in means)),
            "ci_gt0_pools": int(sum(d["lo"] > 0.0 for d in ds_list)),
            "ci_lt0_pools": int(sum(d["hi"] < 0.0 for d in ds_list)),
            "n_pools": len(rows_a),
        }
    agg_a_curve = {
        pol: {
            f"{a:.2f}": float(np.mean([r["curve"][pol][f"{a:.2f}"]["mean"] for r in rows_a]))
            for a in ALPHAS
        }
        for pol in POLICIES_A
    }

    # Aggregate Part B
    b_keys = list(rows_b[0]["metrics"].keys())
    agg_b = {}
    for k in b_keys:
        ds_list = [r["metrics"][k] for r in rows_b]
        means = [d["mean"] for d in ds_list]
        agg_b[k] = {
            "mean": float(np.mean(means)),
            "median": float(np.median(means)),
            "pos_pools": int(sum(m > 0.0 for m in means)),
            "ci_gt0_pools": int(sum(d["lo"] > 0.0 for d in ds_list)),
            "ci_lt0_pools": int(sum(d["hi"] < 0.0 for d in ds_list)),
            "n_pools": len(rows_b),
        }

    summary = {
        "experiment": EXP128_DIR.name,
        "protocol": {
            "n_budget": n_budget,
            "outer_reps": reps,
            "inner_splits": splits,
            "alphas": list(ALPHAS),
            "network_access": "none; strict local readers only",
            "cash_spend_usd": 0.0,
        },
        "part_a_pareto_routing": {
            "n_pools": len(rows_a),
            "aucsc_mean_across_8": agg_a_aucsc,
            "aucsc_diffs_across_8": agg_a_diffs,
            "mean_curve_across_8": agg_a_curve,
            "per_pool": rows_a,
        },
        "part_b_within_cluster_preference": {
            "n_pools": len(rows_b),
            "aggregate_3": agg_b,
            "per_pool": rows_b,
        },
    }
    (RESULTS_DIR / "exp128_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    # CSVs
    with open(RESULTS_DIR / "exp128a_pareto_per_pool.csv", "w", encoding="utf-8", newline="") as f:
        fieldnames = ["pool", "family", "n_fast", "n_flag"] + [f"aucsc_{p}" for p in POLICIES_A] + [f"diff_{k}" for k in diff_keys]
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows_a:
            row = {"pool": r["pool"], "family": r["family"], "n_fast": r["n_fast"], "n_flag": r["n_flag"]}
            for p in POLICIES_A:
                row[f"aucsc_{p}"] = round(r["aucsc"][p]["mean"], 4)
            for k in diff_keys:
                row[f"diff_{k}"] = round(r["aucsc_diffs"][k]["mean"], 4)
            w.writerow(row)

    with open(RESULTS_DIR / "exp128b_within_cluster_per_pool.csv", "w", encoding="utf-8", newline="") as f:
        fieldnames = ["pool", "family", "n_multi_response_clusters"] + b_keys
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows_b:
            row = {"pool": r["pool"], "family": r["family"], "n_multi_response_clusters": r["n_multi_response_clusters"]}
            for k in b_keys:
                row[k] = round(r["metrics"][k]["mean"], 4)
            w.writerow(row)

    print("=== PART A: 8-Pool AUCSC (sp) ===")
    for pol, d in agg_a_aucsc.items():
        print(f"  {pol:22s}: mean={d['mean']:+7.2f}  med={d['median']:+7.2f}")
    print("=== PART A: AUCSC Diffs ===")
    for k, d in agg_a_diffs.items():
        print(f"  {k:42s}: mean={d['mean']:+6.2f}  pos={d['pos_pools']}/8  CI>0={d['ci_gt0_pools']}/8  CI<0={d['ci_lt0_pools']}/8")
    print("=== PART B: 3-Benchmark Within-Cluster Preference & Best-of-k ===")
    for r in rows_b:
        m = r["metrics"]
        print(
            f"  {r['pool']:24s} (cl={r['n_multi_response_clusters']:3d}) | "
            f"PairAcc Pr={m['pair_acc_pr']['mean']:.2f}% Shr={m['pair_acc_shr']['mean']:.2f}% Sp={m['pair_acc_sp']['mean']:.2f}% "
            f"(Pr-Sp={m['pair_acc_diff_pr_vs_sp']['mean']:+.2f}pp, Shr-Sp={m['pair_acc_diff_shr_vs_sp']['mean']:+.2f}pp) | "
            f"BoKRegRed Pr-Sp={m['bok_reg_red_pr_vs_sp']['mean']:+.2f}% Shr-Sp={m['bok_reg_red_shr_vs_sp']['mean']:+.2f}% | "
            f"CalRMSERed Pr-Sp={m['cal_rmse_red_pr_vs_sp']['mean']:+.2f}% Shr-Sp={m['cal_rmse_red_shr_vs_sp']['mean']:+.2f}% | "
            f"nRPS Pr-Sp={m['nrps_gain_pr_vs_sp']['mean']:+.2f}sp"
        )
    print(
        f"  AGG-3 | PairAcc Pr-Sp={agg_b['pair_acc_diff_pr_vs_sp']['mean']:+.2f}pp (CI<0:{agg_b['pair_acc_diff_pr_vs_sp']['ci_lt0_pools']}/3) "
        f"Shr-Sp={agg_b['pair_acc_diff_shr_vs_sp']['mean']:+.2f}pp (CI<0:{agg_b['pair_acc_diff_shr_vs_sp']['ci_lt0_pools']}/3) | "
        f"BoKRegRed Pr-Sp={agg_b['bok_reg_red_pr_vs_sp']['mean']:+.2f}% Shr-Sp={agg_b['bok_reg_red_shr_vs_sp']['mean']:+.2f}% | "
        f"CalRMSERed Pr-Sp={agg_b['cal_rmse_red_pr_vs_sp']['mean']:+.2f}% Shr-Sp={agg_b['cal_rmse_red_shr_vs_sp']['mean']:+.2f}% | "
        f"nRPS Pr-Sp={agg_b['nrps_gain_pr_vs_sp']['mean']:+.2f}sp Shr-Sp={agg_b['nrps_gain_shr_vs_sp']['mean']:+.2f}sp"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
