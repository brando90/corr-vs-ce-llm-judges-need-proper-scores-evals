#!/usr/bin/env python3
"""Exp 118: Validation-Budget Scaling, Leak-Free Top-2 Proper Simplex Ensemble, and Paired Tier-Transition Synthesis.

Evaluates 12 self-contained Git-tracked item-level pools across 6 dataset families (Exp 94 x4, Exp 96 x4,
Exp 112/112b, Exp 113A, Exp 117) with strictly cluster-disjoint outer splits and zero test leakage, plus
paired Open-Weight-7 vs Multi-Company Frontier-6 tier-transition synthesis (HelpSteer2, Arena 140k, FRANK).
"""
from __future__ import annotations

import csv
import json
import math
import os
import sys
import zlib
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.stats import pearsonr, spearmanr

EXP118_DIR = Path(__file__).resolve().parents[1]
REPO = EXP118_DIR.parents[1]
RESULTS_DIR = EXP118_DIR / "results"

EXP116_SCRIPTS = REPO / "experiments/116_prospective_validation_only_pool_diagnostic_and_lodfo_prediction_start_22Dec2026/scripts"
sys.path.insert(0, str(EXP116_SCRIPTS))
import run_exp116_prospective_diagnostic as E116  # noqa: E402


def load_all_local_pools_with_117() -> list[dict]:
    """Load canonical Git-tracked item-level pools (Exp 94 x4, Exp 96 x4, Exp 112/112b, Exp 113A) + Exp 117."""
    pools = [p for p in E116.load_all_local_pools() if not p["name"].startswith("exp114")]

    d117 = REPO / "experiments/117_preregistered_multi_frontier_helpsteer3_preference_and_prospective_diagnostic_start_22Dec2026"
    m117 = json.loads((d117 / "manifest/exp117_sample_manifest.json").read_text(encoding="utf-8"))
    tids117 = [str(t["task_id"]) for t in m117["tasks"]]
    cl117 = [str(t["group_id"]) for t in m117["tasks"]]
    C117 = np.array([t["counts"] for t in m117["tasks"]], dtype=np.float64)
    H117 = C117 / C117.sum(axis=-1, keepdims=True)
    f6_117 = [
        "openai__gpt-6.3-astra",
        "openai__gpt-6.2-astra",
        "anthropic__claude-opus-5-5",
        "anthropic__claude-sonnet-5-5",
        "google__gemini-4-carbon-low",
        "google__gemini-4-neon-low",
    ]
    qs117 = []
    for j in f6_117:
        fp = d117 / "forecasts" / f"{j}.jsonl"
        preds = {str(json.loads(l)["task_id"]): json.loads(l)["p"] for l in fp.read_text(encoding="utf-8").splitlines() if l.strip()}
        qs117.append(E116.floor_renorm(np.array([preds.get(tid, [1.0 / 7.0] * 7) for tid in tids117], dtype=np.float64)))
    pools.append({
        "name": "exp117_helpsteer3_f6",
        "family": "HelpSteer3_Preference",
        "pool_type": "frontier",
        "K": 7,
        "judges": f6_117,
        "Q": np.stack(qs117, 0),
        "C": C117,
        "H": H117,
        "clusters": cl117,
    })
    return pools


def val_only_oof_gain_only(
    Q_val: np.ndarray,
    y_val: np.ndarray,
    val_clusters: np.ndarray,
    K: int,
    rng: np.random.Generator,
    n_folds: int = 5,
) -> tuple[float, float]:
    """Exact Exp 116 strictly validation-only 5-fold cluster-grouped OOF gain (zero test access)."""
    J, n, _ = Q_val.shape
    vals = np.arange(K, dtype=np.float64)
    mu_val = np.einsum("jnk,k->jn", Q_val, vals)
    h_oh = np.eye(K, dtype=np.float64)[y_val]
    y_f = y_val.astype(np.float64)

    p_bar = E116.floor_renorm(np.bincount(y_val, minlength=K).astype(np.float64) / float(n))
    base_rps_val = max(float(np.mean(E116.rps_vec(np.broadcast_to(p_bar, h_oh.shape), h_oh))), 1e-6)

    uniq_cl = sorted(set(val_clusters.tolist()))
    perm_cl = list(rng.permutation(uniq_cl))
    cl_to_fold = {c: idx % n_folds for idx, c in enumerate(perm_cl)}
    fold_ids = np.array([cl_to_fold[c] for c in val_clusters.tolist()], dtype=np.int64)

    rps_mat = np.stack([E116.rps_vec(Q_val[j], h_oh) for j in range(J)], axis=0)
    oof_sp_diffs, oof_pe_diffs = [], []
    for f in range(n_folds):
        vm = fold_ids == f
        tm = ~vm
        if not np.any(vm) or np.sum(tm) < 5:
            continue
        r_tr = rps_mat[:, tm].mean(axis=1)
        sp_tr = np.array([E116.spearman_1d(mu_val[j, tm], y_f[tm]) for j in range(J)])
        pe_tr = np.array([E116.pearson_1d(mu_val[j, tm], y_f[tm]) for j in range(J)])
        j_pr = E116.pick_max(-r_tr, rng)
        j_sp = E116.pick_max(sp_tr, rng)
        j_pe = E116.pick_max(pe_tr, rng)
        r_va = rps_mat[:, vm].mean(axis=1)
        oof_sp_diffs.append(100.0 * (r_va[j_sp] - r_va[j_pr]) / base_rps_val)
        oof_pe_diffs.append(100.0 * (r_va[j_pe] - r_va[j_pr]) / base_rps_val)
    return (
        float(np.mean(oof_sp_diffs)) if oof_sp_diffs else 0.0,
        float(np.mean(oof_pe_diffs)) if oof_pe_diffs else 0.0,
    )


def pick_top2(vals: np.ndarray, rng: np.random.Generator) -> tuple[int, int]:
    """Return top-2 distinct indices maximizing vals (ties broken uniformly at random)."""
    v = np.asarray(vals, dtype=np.float64)
    j1 = E116.pick_max(v, rng)
    v2 = v.copy()
    v2[j1] = -np.inf
    j2 = E116.pick_max(v2, rng)
    return j1, j2


def _summ_reps(rep_means: list[float]) -> dict[str, float]:
    a = np.asarray(rep_means, dtype=np.float64)
    return {
        "mean": float(np.mean(a)),
        "sd": float(np.std(a, ddof=1)) if len(a) > 1 else 0.0,
        "lo": float(np.percentile(a, 2.5)),
        "hi": float(np.percentile(a, 97.5)),
    }


def _eval_part_a_one(args: tuple[dict, int, int, int]) -> dict:
    ds, n_budget, reps, splits = args
    Q, H, K = ds["Q"], ds["H"], ds["K"]
    J, _, _ = Q.shape
    vals = np.arange(K, dtype=np.float64)
    mu_Q = np.einsum("jnk,k->jn", Q, vals)
    clusters = np.asarray(ds["clusters"], dtype=object)
    uniq_cl = sorted(set(clusters.tolist()))
    cl_to_idx = defaultdict(list)
    for i, c in enumerate(clusters.tolist()):
        cl_to_idx[c].append(i)

    seed = 202611800 + n_budget * 1000 + (zlib.crc32(ds["name"].encode("utf-8")) % 1000)
    rng = np.random.default_rng(seed)
    rps_all = np.stack([E116.rps_vec(Q[j], H) for j in range(J)], axis=0)

    rep_oof_sp, rep_oof_pe = [], []
    rep_tst_sp, rep_tst_pe = [], []
    all_oof_sp, all_oof_pe = [], []
    all_tst_sp, all_tst_pe = [], []
    n_used_list = []

    for _ in range(reps):
        draw_cl = rng.choice(uniq_cl, size=len(uniq_cl), replace=True)
        mult = defaultdict(int)
        for c in draw_cl:
            mult[c] += 1
        u_draw = sorted(mult.keys())

        s_oof_sp, s_oof_pe, s_tst_sp, s_tst_pe = [], [], [], []
        for _ in range(splits):
            perm = list(rng.permutation(u_draw))
            half = len(perm) // 2
            val_cl, test_cl = perm[:half], perm[half:]
            assert not (set(val_cl) & set(test_cl))

            val_pool = np.array([i for c in val_cl for i in cl_to_idx[c]], dtype=np.int64)
            test_idx = np.concatenate([np.repeat(cl_to_idx[c], mult[c]) for c in test_cl])
            if len(val_pool) < 15:
                continue
            n_use = min(n_budget, len(val_pool))
            vi = rng.choice(val_pool, size=n_use, replace=False)
            assert not (set(clusters[vi].tolist()) & set(clusters[test_idx].tolist()))
            n_used_list.append(n_use)

            y_val = np.array([rng.choice(K, p=H[i]) for i in vi], dtype=np.int64)
            h_val_oh = np.eye(K, dtype=np.float64)[y_val]
            y_f = y_val.astype(np.float64)

            oof_sp_g, oof_pe_g = val_only_oof_gain_only(Q[:, vi, :], y_val, clusters[vi], K, rng, n_folds=5)

            r_val = np.array([float(np.mean(E116.rps_vec(Q[j, vi], h_val_oh))) for j in range(J)])
            sp_val = np.array([E116.spearman_1d(mu_Q[j, vi], y_f) for j in range(J)])
            pe_val = np.array([E116.pearson_1d(mu_Q[j, vi], y_f) for j in range(J)])
            j_pr = E116.pick_max(-r_val, rng)
            j_sp = E116.pick_max(sp_val, rng)
            j_pe = E116.pick_max(pe_val, rng)

            base_p = E116.floor_renorm(H[val_pool].mean(axis=0))
            base_test_rps = float(np.mean(E116.rps_vec(np.broadcast_to(base_p, H[test_idx].shape), H[test_idx])))
            test_r = rps_all[:, test_idx].mean(axis=1)

            g_sp = 100.0 * (test_r[j_sp] - test_r[j_pr]) / base_test_rps
            g_pe = 100.0 * (test_r[j_pe] - test_r[j_pr]) / base_test_rps

            s_oof_sp.append(oof_sp_g)
            s_oof_pe.append(oof_pe_g)
            s_tst_sp.append(g_sp)
            s_tst_pe.append(g_pe)
            all_oof_sp.append(oof_sp_g)
            all_oof_pe.append(oof_pe_g)
            all_tst_sp.append(g_sp)
            all_tst_pe.append(g_pe)

        if s_tst_sp:
            rep_oof_sp.append(float(np.mean(s_oof_sp)))
            rep_oof_pe.append(float(np.mean(s_oof_pe)))
            rep_tst_sp.append(float(np.mean(s_tst_sp)))
            rep_tst_pe.append(float(np.mean(s_tst_pe)))

    return {
        "pool": ds["name"],
        "family": ds["family"],
        "pool_type": ds["pool_type"],
        "n_budget_requested": n_budget,
        "n_used_mean": float(np.mean(n_used_list)),
        "oof_sp": _summ_reps(rep_oof_sp),
        "oof_pe": _summ_reps(rep_oof_pe),
        "test_sp": _summ_reps(rep_tst_sp),
        "test_pe": _summ_reps(rep_tst_pe),
        "single_split_oof_sp_sd": float(np.std(all_oof_sp, ddof=1)),
        "single_split_oof_pe_sd": float(np.std(all_oof_pe, ddof=1)),
        "single_split_regime_acc_sp": float(np.mean((np.array(all_oof_sp) > 1.0) == (np.array(all_tst_sp) > 1.0))),
        "single_split_regime_acc_pe": float(np.mean((np.array(all_oof_pe) > 1.0) == (np.array(all_tst_pe) > 1.0))),
    }


def run_part_a_budget_curve(
    pools: list[dict],
    budgets: tuple[int, ...] = (25, 50, 100, 150, 200),
    reps: int = 60,
    splits: int = 5,
) -> dict:
    """Part A: Validation-budget scaling of validation-only OOF diagnostic and Always-Proper minimax safety."""
    tasks = [(ds, n_b, reps, splits) for n_b in budgets for ds in pools]
    if len(pools) > 2:
        with ProcessPoolExecutor(max_workers=min(8, os.cpu_count() or 1)) as ex:
            results = list(ex.map(_eval_part_a_one, tasks))
    else:
        results = [_eval_part_a_one(t) for t in tasks]

    grouped = defaultdict(list)
    for r in results:
        grouped[r["n_budget_requested"]].append(r)

    by_budget = {}
    for n_budget in budgets:
        per_pool = grouped[n_budget]
        oof_sp_m = np.array([r["oof_sp"]["mean"] for r in per_pool])
        tst_sp_m = np.array([r["test_sp"]["mean"] for r in per_pool])
        oof_pe_m = np.array([r["oof_pe"]["mean"] for r in per_pool])
        tst_pe_m = np.array([r["test_pe"]["mean"] for r in per_pool])

        by_budget[str(n_budget)] = {
            "n_budget": n_budget,
            "n_pools": len(per_pool),
            "pool_r_pe_sp": float(pearsonr(oof_sp_m, tst_sp_m).statistic) if len(per_pool) >= 2 else math.nan,
            "pool_r_sp_sp": float(spearmanr(oof_sp_m, tst_sp_m).statistic) if len(per_pool) >= 2 else math.nan,
            "pool_mae_sp": float(np.mean(np.abs(oof_sp_m - tst_sp_m))),
            "pool_regime_acc_sp": float(np.mean((oof_sp_m > 1.0) == (tst_sp_m > 1.0))),
            "pool_r_pe_pe": float(pearsonr(oof_pe_m, tst_pe_m).statistic) if len(per_pool) >= 2 else math.nan,
            "pool_r_sp_pe": float(spearmanr(oof_pe_m, tst_pe_m).statistic) if len(per_pool) >= 2 else math.nan,
            "pool_mae_pe": float(np.mean(np.abs(oof_pe_m - tst_pe_m))),
            "pool_regime_acc_pe": float(np.mean((oof_pe_m > 1.0) == (tst_pe_m > 1.0))),
            "mean_single_split_oof_sp_sd": float(np.mean([r["single_split_oof_sp_sd"] for r in per_pool])),
            "mean_single_split_regime_acc_sp": float(np.mean([r["single_split_regime_acc_sp"] for r in per_pool])),
            "n_ci_below_0_sp": int(sum(1 for r in per_pool if r["test_sp"]["hi"] < 0.0)),
            "n_ci_below_0_pe": int(sum(1 for r in per_pool if r["test_pe"]["hi"] < 0.0)),
            "min_pool_mean_sp": float(np.min(tst_sp_m)),
            "min_pool_mean_pe": float(np.min(tst_pe_m)),
            "mean_pool_gain_sp": float(np.mean(tst_sp_m)),
            "mean_pool_gain_pe": float(np.mean(tst_pe_m)),
            "per_pool": per_pool,
        }
    return by_budget


PART_B_KEYS = [
    "top2_pr_vs_top1_pr",
    "top2_pr_vs_top1_sp",
    "top2_pr_vs_top1_pe",
    "top2_pr_vs_top2_sp",
    "top2_pr_vs_top2_pe",
    "top1_pr_vs_top1_sp",
    "top1_pr_vs_top1_pe",
]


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

    seed = 202611899 + (zlib.crc32(ds["name"].encode("utf-8")) % 10000)
    rng = np.random.default_rng(seed)

    rps_single = np.stack([E116.rps_vec(Q[j], H) for j in range(J)], axis=0)
    rps_pair = {}
    for j1 in range(J):
        for j2 in range(j1 + 1, J):
            rps_pair[(j1, j2)] = E116.rps_vec(0.5 * (Q[j1] + Q[j2]), H)

    def pair_rps(a: int, b: int, idx: np.ndarray) -> float:
        lo, hi = (a, b) if a < b else (b, a)
        return float(np.mean(rps_pair[(lo, hi)][idx]))

    rep_vals = {k: [] for k in PART_B_KEYS}
    for _ in range(reps):
        draw_cl = rng.choice(uniq_cl, size=len(uniq_cl), replace=True)
        mult = defaultdict(int)
        for c in draw_cl:
            mult[c] += 1
        u_draw = sorted(mult.keys())

        sp_vals = {k: [] for k in PART_B_KEYS}
        for _ in range(splits):
            perm = list(rng.permutation(u_draw))
            half = len(perm) // 2
            val_cl, test_cl = perm[:half], perm[half:]
            assert not (set(val_cl) & set(test_cl))

            val_pool = np.array([i for c in val_cl for i in cl_to_idx[c]], dtype=np.int64)
            test_idx = np.concatenate([np.repeat(cl_to_idx[c], mult[c]) for c in test_cl])
            if len(val_pool) < 25:
                continue
            n_use = min(n_budget, len(val_pool))
            vi = rng.choice(val_pool, size=n_use, replace=False)
            assert not (set(clusters[vi].tolist()) & set(clusters[test_idx].tolist()))

            y_val = np.array([rng.choice(K, p=H[i]) for i in vi], dtype=np.int64)
            h_val_oh = np.eye(K, dtype=np.float64)[y_val]
            y_f = y_val.astype(np.float64)

            r_val = np.array([float(np.mean(E116.rps_vec(Q[j, vi], h_val_oh))) for j in range(J)])
            sp_val = np.array([E116.spearman_1d(mu_Q[j, vi], y_f) for j in range(J)])
            pe_val = np.array([E116.pearson_1d(mu_Q[j, vi], y_f) for j in range(J)])

            pr1, pr2 = pick_top2(-r_val, rng)
            sp1, sp2 = pick_top2(sp_val, rng)
            pe1, pe2 = pick_top2(pe_val, rng)

            base_p = E116.floor_renorm(H[val_pool].mean(axis=0))
            base_test_rps = float(np.mean(E116.rps_vec(np.broadcast_to(base_p, H[test_idx].shape), H[test_idx])))
            test_r = rps_single[:, test_idx].mean(axis=1)

            r_pr1 = float(test_r[pr1])
            r_sp1 = float(test_r[sp1])
            r_pe1 = float(test_r[pe1])
            r_pr2 = pair_rps(pr1, pr2, test_idx)
            r_sp2 = pair_rps(sp1, sp2, test_idx)
            r_pe2 = pair_rps(pe1, pe2, test_idx)

            sp_vals["top2_pr_vs_top1_pr"].append(100.0 * (r_pr1 - r_pr2) / base_test_rps)
            sp_vals["top2_pr_vs_top1_sp"].append(100.0 * (r_sp1 - r_pr2) / base_test_rps)
            sp_vals["top2_pr_vs_top1_pe"].append(100.0 * (r_pe1 - r_pr2) / base_test_rps)
            sp_vals["top2_pr_vs_top2_sp"].append(100.0 * (r_sp2 - r_pr2) / base_test_rps)
            sp_vals["top2_pr_vs_top2_pe"].append(100.0 * (r_pe2 - r_pr2) / base_test_rps)
            sp_vals["top1_pr_vs_top1_sp"].append(100.0 * (r_sp1 - r_pr1) / base_test_rps)
            sp_vals["top1_pr_vs_top1_pe"].append(100.0 * (r_pe1 - r_pr1) / base_test_rps)

        if sp_vals["top2_pr_vs_top1_pr"]:
            for k in PART_B_KEYS:
                rep_vals[k].append(float(np.mean(sp_vals[k])))

    row = {"pool": ds["name"], "family": ds["family"], "pool_type": ds["pool_type"], "K": K, "J": J, "N": N}
    for k in PART_B_KEYS:
        row[k] = _summ_reps(rep_vals[k])
    return row


def run_part_b_top2_ensemble(
    pools: list[dict],
    n_budget: int = 100,
    reps: int = 80,
    splits: int = 5,
) -> dict:
    """Part B: Leak-free Top-2 Proper Simplex Ensemble vs Top-1 Proper, Top-1 Corr, and Top-2 Corr."""
    tasks = [(ds, n_budget, reps, splits) for ds in pools]
    if len(pools) > 2:
        with ProcessPoolExecutor(max_workers=min(8, os.cpu_count() or 1)) as ex:
            per_pool = list(ex.map(_eval_part_b_one, tasks))
    else:
        per_pool = [_eval_part_b_one(t) for t in tasks]

    summary = {}
    for k in PART_B_KEYS:
        means = [r[k]["mean"] for r in per_pool]
        frontier_means = [r[k]["mean"] for r in per_pool if r["pool_type"] == "frontier"]
        ow_means = [r[k]["mean"] for r in per_pool if r["pool_type"] == "open_weight"]
        dom_means = [r[k]["mean"] for r in per_pool if r["pool_type"] == "dominant_mixed"]
        summary[k] = {
            "n_pools": len(per_pool),
            "all_mean": float(np.mean(means)),
            "all_median": float(np.median(means)),
            "all_min": float(np.min(means)),
            "all_max": float(np.max(means)),
            "all_n_pos": int(sum(1 for m in means if m > 0.0)),
            "all_n_ci_above_0": int(sum(1 for r in per_pool if r[k]["lo"] > 0.0)),
            "all_n_ci_below_0": int(sum(1 for r in per_pool if r[k]["hi"] < 0.0)),
            "frontier_mean": float(np.mean(frontier_means)) if frontier_means else math.nan,
            "ow_mean": float(np.mean(ow_means)) if ow_means else math.nan,
            "dom_mean": float(np.mean(dom_means)) if dom_means else math.nan,
        }
    return {"n_budget": n_budget, "reps": reps, "splits": splits, "summary": summary, "per_pool": per_pool}


def run_part_c_tier_transition() -> dict:
    """Part C: Paired Open-Weight-7 vs Multi-Company Frontier-6 tier-transition synthesis."""
    csv18 = REPO / "experiments/101_lodo_and_random_effects_meta_analysis_sixteen_sets_start_20Dec2026/results/per_dataset_18sets.csv"
    with csv18.open("r", encoding="utf-8") as fh:
        rows18 = {r["set"]: r for r in csv.DictReader(fh)}

    e112 = json.loads(
        (REPO / "experiments/112_preregistered_multi_frontier_helpsteer2_model_output_selection_start_21Dec2026/results/exp112_results.json")
        .read_text(encoding="utf-8")
    )
    e112b = json.loads(
        (REPO / "experiments/112_preregistered_multi_frontier_helpsteer2_model_output_selection_start_21Dec2026/exp112b_frontier6_sensitivity/exp112b_results.json")
        .read_text(encoding="utf-8")
    )
    e113a = json.loads(
        (REPO / "experiments/113_preregistered_multi_frontier_frank_cnndm_and_recal_downstream_start_22Dec2026/results/exp113a_results.json")
        .read_text(encoding="utf-8")
    )
    e114 = json.loads(
        (REPO / "experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/results/exp114_results.json")
        .read_text(encoding="utf-8")
    )
    e114c = json.loads(
        (REPO / "experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/exp114c_frontier6_sensitivity/exp114c_results.json")
        .read_text(encoding="utf-8")
    )

    hs2_ow_sp, hs2_ow_pe = float(rows18["helpsteer2"]["sp_mean"]), float(rows18["helpsteer2"]["pe_mean"])
    hs2_f6_sp = float(e112b["frontier6_all"]["100"]["vs_spearman_nrps_sp"]["mean"])
    hs2_f6_pe = float(e112b["frontier6_all"]["100"]["vs_pearson_nrps_sp"]["mean"])
    hs2_f5_sp = float(e112["primary_frontier_all"]["100"]["vs_spearman_nrps_sp"]["mean"])
    hs2_f5_pe = float(e112["primary_frontier_all"]["100"]["vs_pearson_nrps_sp"]["mean"])

    ar_ow_sp, ar_ow_pe = float(rows18["arena_140k"]["sp_mean"]), float(rows18["arena_140k"]["pe_mean"])
    ar_f6_sp = float(e114c["primary_as_is"]["100"]["vs_spearman_nrps_sp"]["mean"])
    ar_f6_pe = float(e114c["primary_as_is"]["100"]["vs_pearson_nrps_sp"]["mean"])
    ar_f4_sp = float(e114["primary_as_is"]["100"]["vs_spearman_nrps_sp"]["mean"])
    ar_f4_pe = float(e114["primary_as_is"]["100"]["vs_pearson_nrps_sp"]["mean"])

    fr_f6_sp = float(e113a["primary_as_is"]["100"]["vs_spearman_nrps_sp"]["mean"])
    fr_f6_pe = float(e113a["primary_as_is"]["100"]["vs_pearson_nrps_sp"]["mean"])

    out_pairs = [
        {
            "benchmark": "HelpSteer2 (K=5, helpfulness)",
            "ow_exp": "Exp 98 (OW-7)",
            "frontier_exp": "Exp 112b (Frontier-6) / Exp 112 (Frontier-5)",
            "ow_sp_mean": hs2_ow_sp,
            "ow_pe_mean": hs2_ow_pe,
            "frontier_sp_mean": hs2_f6_sp,
            "frontier_pe_mean": hs2_f6_pe,
            "prereg_frontier_sp_mean": hs2_f5_sp,
            "prereg_frontier_pe_mean": hs2_f5_pe,
            "delta_sp_frontier_minus_ow": hs2_f6_sp - hs2_ow_sp,
            "delta_pe_frontier_minus_ow": hs2_f6_pe - hs2_ow_pe,
            "ratio_frontier_over_ow_sp": hs2_f6_sp / hs2_ow_sp,
        },
        {
            "benchmark": "Arena 140k (K=3, pairwise preference)",
            "ow_exp": "Exp 99 (OW-7)",
            "frontier_exp": "Exp 114c (Frontier-6) / Exp 114 (Frontier-4)",
            "ow_sp_mean": ar_ow_sp,
            "ow_pe_mean": ar_ow_pe,
            "frontier_sp_mean": ar_f6_sp,
            "frontier_pe_mean": ar_f6_pe,
            "prereg_frontier_sp_mean": ar_f4_sp,
            "prereg_frontier_pe_mean": ar_f4_pe,
            "delta_sp_frontier_minus_ow": ar_f6_sp - ar_ow_sp,
            "delta_pe_frontier_minus_ow": ar_f6_pe - ar_ow_pe,
            "ratio_frontier_over_ow_sp": ar_f6_sp / ar_ow_sp,
        },
    ]

    exp109_primary = (
        REPO
        / "experiments/109_confirmatory_h4_frank_cnndm_summary_factuality_draft_registration_start_21Dec2026/results/primary_results.json"
    )
    if exp109_primary.exists():
        r109 = json.loads(exp109_primary.read_text(encoding="utf-8"))
        ow_sp = float(r109["primary_4test_holm"]["as_is|spearman"]["mean"])
        ow_pe = float(r109["primary_4test_holm"]["as_is|pearson"]["mean"])
        out_pairs.append({
            "benchmark": "FRANK CNN/DM (K=2, summary factuality)",
            "ow_exp": "Exp 109 (OW-7)",
            "frontier_exp": "Exp 113A (Frontier-6)",
            "ow_sp_mean": ow_sp,
            "ow_pe_mean": ow_pe,
            "frontier_sp_mean": fr_f6_sp,
            "frontier_pe_mean": fr_f6_pe,
            "prereg_frontier_sp_mean": fr_f6_sp,
            "prereg_frontier_pe_mean": fr_f6_pe,
            "delta_sp_frontier_minus_ow": fr_f6_sp - ow_sp,
            "delta_pe_frontier_minus_ow": fr_f6_pe - ow_pe,
            "ratio_frontier_over_ow_sp": fr_f6_sp / ow_sp if abs(ow_sp) > 1e-9 else None,
            "exp109_verdict": r109.get("verdict"),
        })
    else:
        out_pairs.append({
            "benchmark": "FRANK CNN/DM (K=2, summary factuality)",
            "ow_exp": "Exp 109 (OW-7; frozen c1f0f88c/730a2a9a, queued on SNAP)",
            "frontier_exp": "Exp 113A (Frontier-6)",
            "ow_sp_mean": None,
            "ow_pe_mean": None,
            "frontier_sp_mean": fr_f6_sp,
            "frontier_pe_mean": fr_f6_pe,
            "prereg_frontier_sp_mean": fr_f6_sp,
            "prereg_frontier_pe_mean": fr_f6_pe,
            "delta_sp_frontier_minus_ow": None,
            "delta_pe_frontier_minus_ow": None,
            "ratio_frontier_over_ow_sp": None,
        })

    return {"n_paired_complete": sum(1 for x in out_pairs if x["ow_sp_mean"] is not None), "pairs": out_pairs}


def main() -> int:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    pools = load_all_local_pools_with_117()
    print(f"Loaded {len(pools)} item-level pools across {len({p['family'] for p in pools})} families:", flush=True)
    for p in pools:
        print(f"  - {p['name']} ({p['family']}, {p['pool_type']}, K={p['K']}, J={len(p['judges'])}, N={p['Q'].shape[1]})", flush=True)

    part_a = run_part_a_budget_curve(pools)
    part_b = run_part_b_top2_ensemble(pools)
    part_c = run_part_c_tier_transition()

    res = {
        "experiment": "118_paired_tier_transition_budget_curve_and_top2_proper_ensemble_start_23Dec2026",
        "n_pools": len(pools),
        "n_families": len({p["family"] for p in pools}),
        "families": sorted({p["family"] for p in pools}),
        "part_a_budget_curve": part_a,
        "part_b_top2_ensemble": part_b,
        "part_c_tier_transition": part_c,
    }
    out_path = RESULTS_DIR / "exp118_results.json"
    out_path.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")

    print("\n=== PART A: Budget Scaling (12 pools, 6 families) ===", flush=True)
    for b, row in part_a.items():
        print(
            f"n={b:>3}: r_Pe(Sp)={row['pool_r_pe_sp']:.3f}, r_Sp(Sp)={row['pool_r_sp_sp']:.3f}, "
            f"MAE={row['pool_mae_sp']:.2f} sp, 1-split SD={row['mean_single_split_oof_sp_sd']:.2f} sp, "
            f"regime_acc={row['pool_regime_acc_sp']*100:.1f}%, CI<0(Sp/Pe)={row['n_ci_below_0_sp']}/{row['n_ci_below_0_pe']}, "
            f"min_pool_mean(Sp)={row['min_pool_mean_sp']:+.2f} sp",
            flush=True,
        )

    print("\n=== PART B: Top-2 Proper Simplex Ensemble (n=100, 12 pools) ===", flush=True)
    for k, s in part_b["summary"].items():
        print(
            f"{k:22s}: mean={s['all_mean']:+.2f} sp, med={s['all_median']:+.2f} sp, "
            f"pos={s['all_n_pos']}/{s['n_pools']}, CI>0={s['all_n_ci_above_0']}/{s['n_pools']}, CI<0={s['all_n_ci_below_0']}/{s['n_pools']}, "
            f"frontier={s['frontier_mean']:+.2f}, ow={s['ow_mean']:+.2f}, dom={s['dom_mean']:+.2f}",
            flush=True,
        )

    print("\n=== PART C: Paired Tier-Transition Synthesis ===", flush=True)
    for p in part_c["pairs"]:
        print(
            f"{p['benchmark']}: OW={p['ow_sp_mean']}/{p['ow_pe_mean']} -> Frontier={p['frontier_sp_mean']:.2f}/{p['frontier_pe_mean']:.2f}",
            flush=True,
        )
    print(f"Saved {out_path}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
