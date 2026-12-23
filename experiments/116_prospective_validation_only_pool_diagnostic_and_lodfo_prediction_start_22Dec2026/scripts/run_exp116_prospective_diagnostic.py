#!/usr/bin/env python3
"""Exp 116: Leak-Free Prospective Validation-Only Pool Diagnostic & LODFO Regret Prediction.

Evaluates strictly validation-only diagnostics (computed purely from n single-vote validation labels
on cluster-disjoint splits with ZERO test access) across all locally stored item-level forecast pools:
  - Exp 94 (4 open-weight sets: Humicroedit, SBIC, DynaSent R1, DynaSent R2)
  - Exp 96 (4 Codex-dominated mixed pools: 7 OW + Codex on subset96)
  - Exp 111 (CodeSpec-S45 All-11 and Frontier-4)
  - Exp 112 / 112b (HelpSteer2 Frontier-5 and Frontier-6)
  - Exp 113A (FRANK CNN/DM Frontier-6)
  - Exp 114 / 114c (Arena 140k Frontier-4 and Frontier-6)

Saves:
  - results/exp116_results.json
  - results/exp116_locked_prospective_model.json (frozen prior to Exp 117)
"""
from __future__ import annotations

import csv
import gzip
import json
import math
import sys
import zlib
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import pearsonr, rankdata, spearmanr

EXP116_DIR = Path(__file__).resolve().parents[1]
REPO = EXP116_DIR.parents[1]
RESULTS_DIR = EXP116_DIR / "results"
EPS_FLOOR = 1e-6


def floor_renorm(p: np.ndarray) -> np.ndarray:
    p = np.clip(np.asarray(p, dtype=np.float64), 0.0, None)
    k = p.shape[-1]
    s = p.sum(axis=-1, keepdims=True)
    p = np.where(s > 0, p / np.where(s > 0, s, 1.0), 1.0 / k)
    p = (1.0 - k * EPS_FLOOR) * p + EPS_FLOOR
    return p / p.sum(axis=-1, keepdims=True)


def rps_vec(q: np.ndarray, h: np.ndarray) -> np.ndarray:
    f = np.cumsum(q, axis=-1)[..., :-1]
    g = np.cumsum(h, axis=-1)[..., :-1]
    return np.mean(f * f - 2.0 * f * g + g, axis=-1)


def pearson_1d(x: np.ndarray, y: np.ndarray) -> float:
    if np.std(x) < 1e-12 or np.std(y) < 1e-12:
        return -np.inf
    return float(np.corrcoef(x, y)[0, 1])


def spearman_1d(x: np.ndarray, y: np.ndarray) -> float:
    if np.std(x) < 1e-12 or np.std(y) < 1e-12:
        return -np.inf
    return float(np.corrcoef(rankdata(x), rankdata(y))[0, 1])


def pick_max(vals: np.ndarray, rng: np.random.Generator) -> int:
    m = np.max(vals)
    if not np.isfinite(m):
        return int(rng.integers(len(vals)))
    c = np.where(vals >= m - 1e-12)[0]
    return int(rng.choice(c))


def val_only_prospective_diagnostic(
    Q_val: np.ndarray,
    y_val: np.ndarray,
    val_clusters: np.ndarray,
    K: int,
    rng: np.random.Generator,
    n_folds: int = 5,
    n_boot: int = 40,
) -> dict[str, float]:
    """Compute strictly validation-only prospective diagnostics (ZERO test data passed or accessed).

    Args:
        Q_val: shape (J, n, K) judge forecast simplexes on the n validation items.
        y_val: shape (n,) single integer human ratings in {0..K-1}.
        val_clusters: shape (n,) cluster IDs for strictly cluster-grouped inner 5-fold CV and bootstrap.
    Returns:
        Dict with oof_sp_gain, oof_pe_gain, p_disagree_sp, p_disagree_pe, val_rho_pool_sp, val_rho_pool_pe.
    """
    J, n, _ = Q_val.shape
    vals = np.arange(K, dtype=np.float64)
    mu_val = np.einsum("jnk,k->jn", Q_val, vals)
    h_oh = np.eye(K, dtype=np.float64)[y_val]
    y_f = y_val.astype(np.float64)

    # Validation empirical single-vote base-rate RPS (unbiased finite-sample base denominator)
    p_bar = floor_renorm(np.bincount(y_val, minlength=K).astype(np.float64) / float(n))
    base_rps_val = float(np.mean(rps_vec(np.broadcast_to(p_bar, h_oh.shape), h_oh)))
    base_rps_val = max(base_rps_val, 1e-6)

    # 1. Strictly cluster-grouped 5-fold out-of-fold validation selection gain
    uniq_cl = sorted(set(val_clusters.tolist()))
    perm_cl = list(rng.permutation(uniq_cl))
    cl_to_fold = {c: idx % n_folds for idx, c in enumerate(perm_cl)}
    fold_ids = np.array([cl_to_fold[c] for c in val_clusters.tolist()], dtype=np.int64)

    rps_mat = np.stack([rps_vec(Q_val[j], h_oh) for j in range(J)], axis=0)  # (J, n)
    oof_sp_diffs = []
    oof_pe_diffs = []
    for f in range(n_folds):
        vm = fold_ids == f
        tm = ~vm
        if not np.any(vm) or np.sum(tm) < 5:
            continue
        r_tr = rps_mat[:, tm].mean(axis=1)
        sp_tr = np.array([spearman_1d(mu_val[j, tm], y_f[tm]) for j in range(J)])
        pe_tr = np.array([pearson_1d(mu_val[j, tm], y_f[tm]) for j in range(J)])
        j_pr = pick_max(-r_tr, rng)
        j_sp = pick_max(sp_tr, rng)
        j_pe = pick_max(pe_tr, rng)
        r_va = rps_mat[:, vm].mean(axis=1)
        oof_sp_diffs.append(100.0 * (r_va[j_sp] - r_va[j_pr]) / base_rps_val)
        oof_pe_diffs.append(100.0 * (r_va[j_pe] - r_va[j_pr]) / base_rps_val)

    oof_sp_gain = float(np.mean(oof_sp_diffs)) if oof_sp_diffs else 0.0
    oof_pe_gain = float(np.mean(oof_pe_diffs)) if oof_pe_diffs else 0.0

    # 2. Inner validation cluster-bootstrap selector disagreement & pool rank alignment
    cl_to_idx = defaultdict(list)
    for i, c in enumerate(val_clusters.tolist()):
        cl_to_idx[c].append(i)
    cl_arr = np.array(uniq_cl, dtype=object)
    dis_sp, dis_pe = 0, 0
    for _ in range(n_boot):
        draw_cl = rng.choice(cl_arr, size=len(cl_arr), replace=True)
        b_idx = np.concatenate([cl_to_idx[c] for c in draw_cl])
        r_b = rps_mat[:, b_idx].mean(axis=1)
        sp_b = np.array([spearman_1d(mu_val[j, b_idx], y_f[b_idx]) for j in range(J)])
        pe_b = np.array([pearson_1d(mu_val[j, b_idx], y_f[b_idx]) for j in range(J)])
        j_pr = pick_max(-r_b, rng)
        j_sp = pick_max(sp_b, rng)
        j_pe = pick_max(pe_b, rng)
        dis_sp += int(j_pr != j_sp)
        dis_pe += int(j_pr != j_pe)

    r_full = rps_mat.mean(axis=1)
    sp_full = np.array([spearman_1d(mu_val[j], y_f) for j in range(J)])
    pe_full = np.array([pearson_1d(mu_val[j], y_f) for j in range(J)])
    rho_sp = float(spearmanr(-r_full, sp_full).statistic) if np.all(np.isfinite(sp_full)) else 0.0
    rho_pe = float(spearmanr(-r_full, pe_full).statistic) if np.all(np.isfinite(pe_full)) else 0.0
    if not math.isfinite(rho_sp):
        rho_sp = 0.0
    if not math.isfinite(rho_pe):
        rho_pe = 0.0

    return {
        "oof_sp_gain": oof_sp_gain,
        "oof_pe_gain": oof_pe_gain,
        "p_disagree_sp": dis_sp / float(n_boot),
        "p_disagree_pe": dis_pe / float(n_boot),
        "val_rho_pool_sp": rho_sp,
        "val_rho_pool_pe": rho_pe,
    }


def load_all_local_pools() -> list[dict]:
    """Load all locally available item-level dataset-pool matrices."""
    pools: list[dict] = []

    # 1. Exp 94 (4 unseen OW sets) & Exp 96 (4 Codex-dominated pools on subset96)
    base94 = REPO / "experiments/94_confirmatory_h4_four_unused_rating_sets_open_weight_judges_snap_start_13Dec2026/data_frozen"
    items_by_set = defaultdict(list)
    with gzip.open(base94 / "items.jsonl.gz", "rt", encoding="utf-8") as fh:
        for line in fh:
            r = json.loads(line)
            items_by_set[r["set"]].append(r)
    fc_files = sorted((base94 / "forecasts").glob("*.jsonl.gz"))
    ow_judges = [p.name.replace(".jsonl.gz", "") for p in fc_files]
    fc_map = {}
    for j, p in zip(ow_judges, fc_files):
        m = {}
        with gzip.open(p, "rt", encoding="utf-8") as fh:
            for line in fh:
                r = json.loads(line)
                m[r["id"]] = r["p_raw"]
        fc_map[j] = m

    fam_map94 = {
        "humicroedit": "Humicroedit",
        "sbic_offensive": "SBIC",
        "dynasent_r1": "DynaSent",
        "dynasent_r2": "DynaSent",
    }
    for s in sorted(items_by_set):
        items = items_by_set[s]
        ids = [it["id"] for it in items if all(it["id"] in fc_map[j] for j in ow_judges)]
        id_to_it = {it["id"]: it for it in items}
        C = np.array([id_to_it[i]["counts"] for i in ids], dtype=np.float64)
        H = C / C.sum(axis=-1, keepdims=True)
        K = C.shape[1]
        qs = []
        for j in ow_judges:
            p = np.array([fc_map[j][i] for i in ids], dtype=np.float64)
            if s.startswith("dynasent"):
                p = np.column_stack([p[:, 0], p[:, 1] + p[:, 2], p[:, 3]])
            qs.append(floor_renorm(p))
        pools.append({
            "name": f"exp94_{s}",
            "family": fam_map94[s],
            "pool_type": "open_weight",
            "K": K,
            "judges": ow_judges,
            "Q": np.stack(qs, 0),
            "C": C,
            "H": H,
            "clusters": ids,
        })

    # Exp 96 Codex-dominated pools (7 OW + codex__gpt-6.3-astra on subset96)
    base96 = REPO / "experiments/96_frontier_judge_confirmatory_extension_cli_verbalized_and_base_rate_restricted_start_14Dec2026/data_frozen"
    if (base96 / "codex__gpt-6.3-astra.jsonl").exists() and (base96 / "subset96.jsonl.gz").exists():
        codex_map = {}
        for line in (base96 / "codex__gpt-6.3-astra.jsonl").read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                codex_map[r["id"]] = r.get("p_raw", r.get("p"))
        sub96_by_set = defaultdict(list)
        with gzip.open(base96 / "subset96.jsonl.gz", "rt", encoding="utf-8") as fh:
            for line in fh:
                r = json.loads(line)
                sub96_by_set[r["set"]].append(r)
        for s in sorted(sub96_by_set):
            items = sub96_by_set[s]
            ids = [it["id"] for it in items if it["id"] in codex_map and all(it["id"] in fc_map[j] for j in ow_judges)]
            if len(ids) < 200:
                continue
            id_to_it = {it["id"]: it for it in items}
            C = np.array([id_to_it[i]["counts"] for i in ids], dtype=np.float64)
            H = C / C.sum(axis=-1, keepdims=True)
            K = C.shape[1]
            qs = []
            for j in ow_judges:
                p = np.array([fc_map[j][i] for i in ids], dtype=np.float64)
                if s.startswith("dynasent"):
                    p = np.column_stack([p[:, 0], p[:, 1] + p[:, 2], p[:, 3]])
                qs.append(floor_renorm(p))
            pc = np.array([codex_map[i] for i in ids], dtype=np.float64)
            if s.startswith("dynasent") and pc.shape[1] == 4:
                pc = np.column_stack([pc[:, 0], pc[:, 1] + pc[:, 2], pc[:, 3]])
            qs.append(floor_renorm(pc))
            pools.append({
                "name": f"exp96_{s}_codex",
                "family": fam_map94[s],
                "pool_type": "dominant_mixed",
                "K": K,
                "judges": ow_judges + ["codex__gpt-6.3-astra"],
                "Q": np.stack(qs, 0),
                "C": C,
                "H": H,
                "clusters": ids,
            })

    # 2. Exp 112 / 112b HelpSteer2 (Frontier-5 and Frontier-6)
    d112 = REPO / "experiments/112_preregistered_multi_frontier_helpsteer2_model_output_selection_start_21Dec2026"
    m112 = json.loads((d112 / "manifest/exp112_sample_manifest.json").read_text(encoding="utf-8"))
    tids112 = [str(t["task_id"]) for t in m112["tasks"]]
    cl112 = [str(t["group_id"]) for t in m112["tasks"]]
    C112 = np.array([t["counts"] for t in m112["tasks"]], dtype=np.float64)
    H112 = C112 / C112.sum(axis=-1, keepdims=True)
    f6_112 = [
        "openai__gpt-6.3-astra",
        "openai__gpt-6.2-astra",
        "anthropic__claude-opus-5-5",
        "anthropic__claude-sonnet-5-5",
        "google__gemini-4-carbon-low",
        "google__gemini-4-neon-low",
    ]
    q112 = {}
    for j in f6_112:
        fp = d112 / "exp112b_frontier6_sensitivity/anthropic__claude-opus-5-5_complete.jsonl" if j == "anthropic__claude-opus-5-5" else d112 / "forecasts" / f"{j}.jsonl"
        preds = {str(json.loads(l)["task_id"]): json.loads(l)["p"] for l in fp.read_text(encoding="utf-8").splitlines() if l.strip()}
        q112[j] = floor_renorm(np.array([preds.get(tid, [0.2] * 5) for tid in tids112], dtype=np.float64))
    f5_112 = [j for j in f6_112 if j != "anthropic__claude-opus-5-5"]
    pools.append({"name": "exp112_helpsteer2_f5", "family": "HelpSteer2", "pool_type": "frontier", "K": 5, "judges": f5_112, "Q": np.stack([q112[j] for j in f5_112], 0), "C": C112, "H": H112, "clusters": cl112})
    pools.append({"name": "exp112b_helpsteer2_f6", "family": "HelpSteer2", "pool_type": "frontier", "K": 5, "judges": f6_112, "Q": np.stack([q112[j] for j in f6_112], 0), "C": C112, "H": H112, "clusters": cl112})

    # 3. Exp 113A FRANK CNN/DM (Frontier-6)
    d113 = REPO / "experiments/113_preregistered_multi_frontier_frank_cnndm_and_recal_downstream_start_22Dec2026"
    sys.path.insert(0, str(d113 / "scripts"))
    import elicit_frontier_exp113 as E113
    import run_exp113 as R113
    m113 = json.loads((d113 / "manifest/exp113_sample_manifest.json").read_text(encoding="utf-8"))
    E113.ensure_frank_texts(m113)
    C113 = R113.load_human_counts(m113)
    H113 = C113 / C113.sum(axis=-1, keepdims=True)
    tids113 = [str(t["task_id"]) for t in m113["tasks"]]
    cl113 = [str(t["article_hash"]) for t in m113["tasks"]]
    j113 = sorted(p.stem for p in (d113 / "forecasts").glob("*.jsonl"))
    qs113 = []
    for j in j113:
        preds = {str(json.loads(l)["task_id"]): json.loads(l)["p"] for l in (d113 / "forecasts" / f"{j}.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()}
        qs113.append(floor_renorm(np.array([preds.get(tid, [0.5, 0.5]) for tid in tids113], dtype=np.float64)))
    pools.append({"name": "exp113a_frank_f6", "family": "FRANK_CNNDM", "pool_type": "frontier", "K": 2, "judges": j113, "Q": np.stack(qs113, 0), "C": C113, "H": H113, "clusters": cl113})

    # 4. Exp 114 / 114c Arena 140k (Frontier-4 and Frontier-6)
    d114 = REPO / "experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026"
    labels114 = Path("/tmp/exp114_labels_private.jsonl")
    if labels114.exists():
        m114 = json.loads((d114 / "manifest/exp114_sample_manifest.json").read_text(encoding="utf-8"))
        raw114 = {str(json.loads(l)["task_id"]): json.loads(l) for l in labels114.read_text(encoding="utf-8").splitlines() if l.strip()}
        tids114 = [str(t["task_id"]) for t in m114["tasks"]]
        cl114 = [str(t["group_id"]) for t in m114["tasks"]]
        y114 = np.array([int(raw114[tid]["y"]) for tid in tids114], dtype=np.int64)
        H114 = np.eye(3, dtype=np.float64)[y114]
        f4_114 = ["openai__gpt-6.3-astra", "openai__gpt-6.2-astra", "google__gemini-4-carbon-low", "google__gemini-4-neon-low"]
        f6_114 = f4_114 + ["anthropic__claude-opus-5-5", "anthropic__claude-sonnet-5-5"]
        q114 = {}
        for j in f6_114:
            if j == "anthropic__claude-opus-5-5":
                fp = d114 / "exp114b_frontier5_sensitivity/anthropic__claude-opus-5-5_complete.jsonl"
            elif j == "anthropic__claude-sonnet-5-5":
                fp = d114 / "exp114c_frontier6_sensitivity/anthropic__claude-sonnet-5-5_complete.jsonl"
            else:
                fp = d114 / "forecasts" / f"{j}.jsonl"
            preds = {str(json.loads(l)["task_id"]): json.loads(l)["p"] for l in fp.read_text(encoding="utf-8").splitlines() if l.strip()}
            q114[j] = floor_renorm(np.array([preds[tid] for tid in tids114], dtype=np.float64))
        pools.append({"name": "exp114_arena_f4", "family": "Arena140k", "pool_type": "frontier", "K": 3, "judges": f4_114, "Q": np.stack([q114[j] for j in f4_114], 0), "C": H114.copy(), "H": H114, "clusters": cl114})
        pools.append({"name": "exp114c_arena_f6", "family": "Arena140k", "pool_type": "frontier", "K": 3, "judges": f6_114, "Q": np.stack([q114[j] for j in f6_114], 0), "C": H114.copy(), "H": H114, "clusters": cl114})

    return pools


def evaluate_pool(ds: dict, n_budget: int = 100, reps: int = 80, splits: int = 5) -> dict:
    Q, H, K = ds["Q"], ds["H"], ds["K"]
    J, N, _ = Q.shape
    vals = np.arange(K, dtype=np.float64)
    mu_Q = np.einsum("jnk,k->jn", Q, vals)

    clusters = np.asarray(ds["clusters"], dtype=object)
    uniq_cl = sorted(set(clusters.tolist()))
    cl_to_idx = defaultdict(list)
    for i, c in enumerate(clusters.tolist()):
        cl_to_idx[c].append(i)

    seed = 202611600 + (zlib.crc32(ds["name"].encode("utf-8")) % 100000)
    rng = np.random.default_rng(seed)
    rps_all = np.stack([rps_vec(Q[j], H) for j in range(J)], axis=0)  # (J, N)

    oof_sp_list, oof_pe_list = [], []
    test_sp_list, test_pe_list = [], []
    gated_sp_list, gated_pe_list = [], []
    pdis_sp_list, pdis_pe_list = [], []
    vrho_sp_list, vrho_pe_list = [], []
    flag_sp_list, flag_pe_list = [], []
    always_pr_regret_sp, always_corr_regret_sp = [], []

    for _ in range(reps):
        # Cluster-bootstrap outer draw
        draw_cl = rng.choice(uniq_cl, size=len(uniq_cl), replace=True)
        mult = defaultdict(int)
        for c in draw_cl:
            mult[c] += 1
        u_draw = sorted(mult.keys())

        for _ in range(splits):
            perm = list(rng.permutation(u_draw))
            half = len(perm) // 2
            val_cl, test_cl = perm[:half], perm[half:]
            assert not (set(val_cl) & set(test_cl)), "Cluster leak between val and test!"

            val_pool = np.array([i for c in val_cl for i in cl_to_idx[c]], dtype=np.int64)
            test_idx = np.concatenate([np.repeat(cl_to_idx[c], mult[c]) for c in test_cl])
            if len(val_pool) < min(n_budget, 25):
                continue
            n_use = min(n_budget, len(val_pool))
            vi = rng.choice(val_pool, size=n_use, replace=False)
            assert not (set(clusters[vi].tolist()) & set(clusters[test_idx].tolist())), "Item cluster leak!"

            # Draw single human vote per validation item
            y_val = np.array([rng.choice(K, p=H[i]) for i in vi], dtype=np.int64)
            h_val_oh = np.eye(K, dtype=np.float64)[y_val]
            y_f = y_val.astype(np.float64)

            # Strictly validation-only prospective diagnostic (ZERO test data passed!)
            diag = val_only_prospective_diagnostic(Q[:, vi, :], y_val, clusters[vi], K, rng)

            # Standard validation selectors on S_val
            r_val = np.array([float(np.mean(rps_vec(Q[j, vi], h_val_oh))) for j in range(J)])
            sp_val = np.array([spearman_1d(mu_Q[j, vi], y_f) for j in range(J)])
            pe_val = np.array([pearson_1d(mu_Q[j, vi], y_f) for j in range(J)])
            j_pr = pick_max(-r_val, rng)
            j_sp = pick_max(sp_val, rng)
            j_pe = pick_max(pe_val, rng)

            # Held-out test evaluation (strictly disjoint)
            base_p = floor_renorm(H[val_pool].mean(axis=0))
            base_test_rps = float(np.mean(rps_vec(np.broadcast_to(base_p, H[test_idx].shape), H[test_idx])))
            test_r = rps_all[:, test_idx].mean(axis=1)
            best_r = float(np.min(test_r))

            gain_sp = 100.0 * (test_r[j_sp] - test_r[j_pr]) / base_test_rps
            gain_pe = 100.0 * (test_r[j_pe] - test_r[j_pr]) / base_test_rps

            # Validation-Gated policy: pick j_pr iff oof_gain > +1.0 sp else j_corr
            fl_sp = diag["oof_sp_gain"] > 1.0
            fl_pe = diag["oof_pe_gain"] > 1.0
            j_gate_sp = j_pr if fl_sp else j_sp
            j_gate_pe = j_pr if fl_pe else j_pe
            # Regret reduction of Validation-Gated over Always-Correlation
            g_sp = 100.0 * (test_r[j_sp] - test_r[j_gate_sp]) / base_test_rps
            g_pe = 100.0 * (test_r[j_pe] - test_r[j_gate_pe]) / base_test_rps

            oof_sp_list.append(diag["oof_sp_gain"])
            oof_pe_list.append(diag["oof_pe_gain"])
            test_sp_list.append(gain_sp)
            test_pe_list.append(gain_pe)
            gated_sp_list.append(g_sp)
            gated_pe_list.append(g_pe)
            pdis_sp_list.append(diag["p_disagree_sp"])
            pdis_pe_list.append(diag["p_disagree_pe"])
            vrho_sp_list.append(diag["val_rho_pool_sp"])
            vrho_pe_list.append(diag["val_rho_pool_pe"])
            flag_sp_list.append(float(fl_sp))
            flag_pe_list.append(float(fl_pe))
            always_pr_regret_sp.append(100.0 * (test_r[j_pr] - best_r) / base_test_rps)
            always_corr_regret_sp.append(100.0 * (test_r[j_sp] - best_r) / base_test_rps)

    def summ(arr: list[float]) -> dict[str, float]:
        a = np.asarray(arr, dtype=np.float64)
        return {
            "mean": float(np.mean(a)),
            "lo": float(np.percentile(a, 2.5)),
            "hi": float(np.percentile(a, 97.5)),
        }

    # Conditional held-out gain when flagged vs unflagged (across splits)
    t_sp = np.asarray(test_sp_list)
    f_sp = np.asarray(flag_sp_list) > 0.5
    return {
        "pool": ds["name"],
        "family": ds["family"],
        "pool_type": ds["pool_type"],
        "K": K,
        "N": int(N),
        "J": int(J),
        "n_splits_eval": len(test_sp_list),
        "oof_sp_gain": summ(oof_sp_list),
        "oof_pe_gain": summ(oof_pe_list),
        "test_sp_gain": summ(test_sp_list),
        "test_pe_gain": summ(test_pe_list),
        "gated_vs_corr_sp_gain": summ(gated_sp_list),
        "gated_vs_corr_pe_gain": summ(gated_pe_list),
        "p_disagree_sp_mean": float(np.mean(pdis_sp_list)),
        "p_disagree_pe_mean": float(np.mean(pdis_pe_list)),
        "val_rho_pool_sp_mean": float(np.mean(vrho_sp_list)),
        "val_rho_pool_pe_mean": float(np.mean(vrho_pe_list)),
        "flag_rate_sp": float(np.mean(flag_sp_list)),
        "flag_rate_pe": float(np.mean(flag_pe_list)),
        "cond_test_sp_when_flagged": float(np.mean(t_sp[f_sp])) if np.any(f_sp) else None,
        "cond_test_sp_when_unflagged": float(np.mean(t_sp[~f_sp])) if np.any(~f_sp) else None,
        "always_proper_regret_sp": float(np.mean(always_pr_regret_sp)),
        "always_sp_regret_sp": float(np.mean(always_corr_regret_sp)),
    }


def fit_nonneg_linear(X: np.ndarray, y: np.ndarray, l2: float = 1e-2) -> tuple[np.ndarray, float]:
    """Simple L2-regularized linear predictor y ~ w^T x + b (1D or 2D)."""
    Xm = np.column_stack([X, np.ones(len(X))])
    reg = np.eye(Xm.shape[1]) * l2
    reg[-1, -1] = 0.0
    coef = np.linalg.solve(Xm.T @ Xm + reg, Xm.T @ y)
    return coef[:-1], float(coef[-1])


def main() -> int:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    pools = load_all_local_pools()
    print(f"[Exp 116] Loaded {len(pools)} local item-level pools across {len({p['family'] for p in pools})} families", flush=True)

    rows = []
    for ds in pools:
        r = evaluate_pool(ds, n_budget=100, reps=80, splits=5)
        rows.append(r)
        print(
            f"  {r['pool']:24s} ({r['family']:11s}): val_oof_sp={r['oof_sp_gain']['mean']:+6.2f} "
            f"test_sp={r['test_sp_gain']['mean']:+6.2f}  p_dis={r['p_disagree_sp_mean']:.2f}  "
            f"flag={r['flag_rate_sp']:.2f}  gated_sp={r['gated_vs_corr_sp_gain']['mean']:+6.2f}",
            flush=True,
        )

    # Cross-pool prospective prediction metrics (Spearman and Pearson comparators)
    def analyze_comp(comp: str) -> dict:
        x_oof = np.array([r[f"oof_{comp}_gain"]["mean"] for r in rows], dtype=np.float64)
        x_pdis = np.array([r[f"p_disagree_{comp}_mean"] for r in rows], dtype=np.float64)
        y_true = np.array([r[f"test_{comp}_gain"]["mean"] for r in rows], dtype=np.float64)
        fams = [r["family"] for r in rows]

        # 1. Zero-tuning direct rule: predict > +1.0 sp iff mean val_oof > +1.0 sp
        pred_pos = x_oof > 1.0
        true_pos = y_true > 1.0
        acc_direct = float(np.mean(pred_pos == true_pos))
        mae_direct = float(np.mean(np.abs(x_oof - y_true)))
        sp_r = float(spearmanr(x_oof, y_true).statistic)
        pe_r = float(pearsonr(x_oof, y_true).statistic)

        # 2. Leave-One-Dataset-Family-Out (LODFO) regression
        X1 = x_oof[:, None]
        X2 = np.column_stack([x_oof, x_pdis])
        pred_lodfo_1 = np.zeros_like(y_true)
        pred_lodfo_2 = np.zeros_like(y_true)
        for fam in sorted(set(fams)):
            te = np.array([f == fam for f in fams], dtype=bool)
            tr = ~te
            w1, b1 = fit_nonneg_linear(X1[tr], y_true[tr])
            pred_lodfo_1[te] = X1[te] @ w1 + b1
            w2, b2 = fit_nonneg_linear(X2[tr], y_true[tr])
            pred_lodfo_2[te] = X2[te] @ w2 + b2

        # Fit full locked model on all Exp 116 pools for out-of-sample prospective test on unseen Exp 117
        w1_all, b1_all = fit_nonneg_linear(X1, y_true)
        w2_all, b2_all = fit_nonneg_linear(X2, y_true)

        return {
            "n_pools": len(rows),
            "n_families": len(set(fams)),
            "direct_val_oof_vs_test": {
                "spearman_r": sp_r,
                "pearson_r": pe_r,
                "mae_sp": mae_direct,
                "regime_gt_1sp_acc": acc_direct,
                "n_correct_regime": int(np.sum(pred_pos == true_pos)),
                "true_pos_count": int(np.sum(true_pos)),
                "pred_pos_count": int(np.sum(pred_pos)),
            },
            "lodfo_1feat_oof": {
                "spearman_r": float(spearmanr(pred_lodfo_1, y_true).statistic),
                "pearson_r": float(pearsonr(pred_lodfo_1, y_true).statistic),
                "mae_sp": float(np.mean(np.abs(pred_lodfo_1 - y_true))),
                "regime_gt_1sp_acc": float(np.mean((pred_lodfo_1 > 1.0) == true_pos)),
            },
            "lodfo_2feat_oof_pdis": {
                "spearman_r": float(spearmanr(pred_lodfo_2, y_true).statistic),
                "pearson_r": float(pearsonr(pred_lodfo_2, y_true).statistic),
                "mae_sp": float(np.mean(np.abs(pred_lodfo_2 - y_true))),
                "regime_gt_1sp_acc": float(np.mean((pred_lodfo_2 > 1.0) == true_pos)),
            },
            "locked_model_1feat": {"w_oof": float(w1_all[0]), "b": float(b1_all)},
            "locked_model_2feat": {"w_oof": float(w2_all[0]), "w_pdis": float(w2_all[1]), "b": float(b2_all)},
        }

    sp_summary = analyze_comp("sp")
    pe_summary = analyze_comp("pe")

    # Minimax safety across all pools: Always-Proper vs Always-Correlation
    n_always_proper_sig_worse_sp = sum(1 for r in rows if r["test_sp_gain"]["hi"] < 0.0)
    n_always_proper_sig_worse_pe = sum(1 for r in rows if r["test_pe_gain"]["hi"] < 0.0)

    out = {
        "schema_version": "exp116-prospective-diagnostic-v1",
        "n_budget": 100,
        "reps": 80,
        "splits": 5,
        "pools": rows,
        "summary_vs_spearman": sp_summary,
        "summary_vs_pearson": pe_summary,
        "minimax_safety": {
            "n_pools": len(rows),
            "n_always_proper_ci_below_0_sp": n_always_proper_sig_worse_sp,
            "n_always_proper_ci_below_0_pe": n_always_proper_sig_worse_pe,
            "mean_always_proper_gain_sp": float(np.mean([r["test_sp_gain"]["mean"] for r in rows])),
            "mean_gated_gain_sp": float(np.mean([r["gated_vs_corr_sp_gain"]["mean"] for r in rows])),
        },
    }
    (RESULTS_DIR / "exp116_results.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")

    locked = {
        "schema_version": "exp116-locked-prospective-model-v1",
        "triage_threshold_sp": 1.0,
        "trained_on_pools": [r["pool"] for r in rows],
        "trained_on_families": sorted({r["family"] for r in rows}),
        "vs_spearman": {
            "locked_model_1feat": sp_summary["locked_model_1feat"],
            "locked_model_2feat": sp_summary["locked_model_2feat"],
        },
        "vs_pearson": {
            "locked_model_1feat": pe_summary["locked_model_1feat"],
            "locked_model_2feat": pe_summary["locked_model_2feat"],
        },
    }
    (RESULTS_DIR / "exp116_locked_prospective_model.json").write_text(json.dumps(locked, indent=2) + "\n", encoding="utf-8")

    print("\n=== EXP 116 SUMMARY ===")
    for label, s in (("Spearman", sp_summary), ("Pearson", pe_summary)):
        d = s["direct_val_oof_vs_test"]
        l1 = s["lodfo_1feat_oof"]
        print(
            f"  vs {label:8s}: direct val_oof r_sp={d['spearman_r']:.3f} r_pe={d['pearson_r']:.3f} "
            f"MAE={d['mae_sp']:.2f} sp regime_acc={d['n_correct_regime']}/{s['n_pools']} ({100*d['regime_gt_1sp_acc']:.1f}%) | "
            f"LODFO-1f r_sp={l1['spearman_r']:.3f} MAE={l1['mae_sp']:.2f} acc={100*l1['regime_gt_1sp_acc']:.1f}%"
        )
    print(f"  Minimax safety (Always-Proper CI < 0): {n_always_proper_sig_worse_sp}/{len(rows)} (Sp), {n_always_proper_sig_worse_pe}/{len(rows)} (Pe)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
