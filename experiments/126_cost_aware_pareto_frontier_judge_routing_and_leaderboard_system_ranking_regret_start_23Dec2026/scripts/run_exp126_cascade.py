#!/usr/bin/env python3
"""Exp 126:
- Part A (Multi-System Leaderboard & Exogenous Cohort Calibration Audit):
  Across 4 real LLM-output benchmarks (FRANK F6 5 summarization systems, HelpSteer3 F6 4 domain x length cohorts,
  CodeSpec All-11 2 benchmark cohorts, HelpSteer2 F6 4 exogenous response-slot x prompt-length cohorts; n=100,
  80x5 cluster-disjoint outer splits), compares Top-1 Proper and Simplex-J-Shrink against Spearman and Pearson on:
    (1) cohort mean-score RMSE reduction (% of ordinal scale K-1),
    (2) cohort pass-rate RMSE reduction (percentage points, pp),
    (3) pairwise system/cohort ordering accuracy difference (pp).
- Part B (Compute-Matched 20%-Budget Two-Stage Fast -> Flagship LLM Judge Cascade):
  Across 8 multi-tier pools (Exp 96 x4, CodeSpec All-11, HS2 F6, FRANK F6, HS3 F6; n=100, 80x5 splits),
  selects Stage-1 fast and Stage-2 flagship judges strictly on validation and routes the top floor(0.20*M)
  highest-U_RPS(q_fast, i) test items to the Stage-2 flagship judge. Reports:
    (1) Proper 20%-Cascade vs Spearman/Pearson 20%-Cascade (sp),
    (2) Within-Proper-Cascade U_RPS vs exact floor(0.20*M)/M random 20% routing (sp),
    (3) Fraction of 100%-flagship gain recovered at 20% flagship budget.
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

EXP126_DIR = Path(__file__).resolve().parents[1]
REPO = EXP126_DIR.parents[1]
DATA_DIR = EXP126_DIR / "data"
RESULTS_DIR = EXP126_DIR / "results"

for sub in (
    "experiments/116_prospective_validation_only_pool_diagnostic_and_lodfo_prediction_start_22Dec2026/scripts",
    "experiments/118_paired_tier_transition_budget_curve_and_top2_proper_ensemble_start_23Dec2026/scripts",
    "experiments/119_lean_ordinal_ambiguity_j_judge_regret_and_convex_simplex_stacking_start_23Dec2026/scripts",
):
    sys.path.insert(0, str(REPO / sub))

import run_exp116_prospective_diagnostic as E116  # noqa: E402
import run_exp118 as E118  # noqa: E402
import run_exp119_convex_stacking as E119  # noqa: E402


def self_uncertainty_vec(q: np.ndarray) -> np.ndarray:
    fq = np.cumsum(q, axis=-1)[..., :-1]
    return np.mean(fq * (1.0 - fq), axis=-1)


def load_codespec_pool() -> dict:
    """Load Exp 111 CodeSpec All-11 clean pool (N=159, non_placeholder==1 & valid_mask.all(), K=6, J=11)."""
    d111 = REPO / "experiments/111_multi_frontier_above_base_rate_codespec_human_ratings_selection_start_21Dec2026/data"
    with open(d111 / "codespec_items.csv", encoding="utf-8") as f:
        rows_all = list(csv.DictReader(f))
    f111 = json.loads((d111 / "forecasts_11judges.json").read_text(encoding="utf-8"))
    judges = [str(j["name"]) for j in f111["judges"]]
    tiers = [str(j["tier"]) for j in f111["judges"]]
    f_item_idx = [str(x) for x in f111["item_idx"]]
    pos = {iid: i for i, iid in enumerate(f_item_idx)}
    probs_raw = np.asarray(f111["probs"], dtype=np.float64)
    vmask_raw = np.asarray(f111["valid_mask"], dtype=bool)
    if probs_raw.shape[0] != len(judges):
        probs_raw = np.transpose(probs_raw, (1, 0, 2))
    if vmask_raw.shape[0] == len(judges):
        valid_all = np.all(vmask_raw, axis=0)
    else:
        valid_all = np.all(vmask_raw, axis=1)

    rows = [r for r in rows_all if int(r["non_placeholder"]) == 1 and bool(valid_all[pos[str(r["item_idx"])]])]
    assert len(rows) == 159, f"Expected 159 clean CodeSpec rows matching Exp 111, got {len(rows)}"
    item_ids = [str(r["item_idx"]) for r in rows]
    clusters = [str(r["task_idx"]) for r in rows]
    cohorts = [str(r["pool"]) for r in rows]
    C = np.array([[float(r[f"c{k}"]) for k in range(6)] for r in rows], dtype=np.float64)
    H = C / C.sum(axis=-1, keepdims=True)
    order = [pos[iid] for iid in item_ids]
    Q = E116.floor_renorm(probs_raw[:, order, :])
    return {
        "name": "exp111_codespec_all11",
        "family": "CodeSpec",
        "pool_type": "mixed_11",
        "K": 6,
        "judges": judges,
        "tiers": tiers,
        "Q": Q,
        "C": C,
        "H": H,
        "clusters": clusters,
        "task_ids": item_ids,
        "cohorts": cohorts,
    }


def attach_cohorts_to_pools(pools_by_name: dict[str, dict], codespec: dict) -> list[dict]:
    cohort_data = json.loads((DATA_DIR / "exp126_cohort_ids.json").read_text(encoding="utf-8"))
    out = []

    # 1. FRANK F6 (5 summarization systems)
    p_frank = dict(pools_by_name["exp113a_frank_f6"])
    m113 = json.loads((REPO / "experiments/113_preregistered_multi_frontier_frank_cnndm_and_recal_downstream_start_22Dec2026/manifest/exp113_sample_manifest.json").read_text())
    tids113 = [str(t["task_id"]) for t in m113["tasks"]]
    p_frank["cohorts"] = [cohort_data["frank_f6_systems"][tid] for tid in tids113]
    p_frank["cohort_label"] = "5 summarization systems (bart/bert_sum/bus/pgn/s2s)"
    out.append(p_frank)

    # 2. HelpSteer3 F6 (4 domain x length cohorts)
    p_hs3 = dict(pools_by_name["exp117_helpsteer3_f6"])
    m117 = json.loads((REPO / "experiments/117_preregistered_multi_frontier_helpsteer3_preference_and_prospective_diagnostic_start_22Dec2026/manifest/exp117_sample_manifest.json").read_text())
    tids117 = [str(t["task_id"]) for t in m117["tasks"]]
    p_hs3["cohorts"] = [cohort_data["hs3_f6_domain_len"][tid] for tid in tids117]
    p_hs3["cohort_label"] = "4 domain x length cohorts (general/stem x short/long)"
    out.append(p_hs3)

    # 3. CodeSpec All-11 (2 benchmark cohorts)
    p_cs = dict(codespec)
    p_cs["cohort_label"] = "2 specification benchmark cohorts (CodeSpec-A/B)"
    out.append(p_cs)

    # 4. HelpSteer2 F6 (4 exogenous response-slot x prompt-length cohorts)
    p_hs2 = dict(pools_by_name["exp112b_helpsteer2_f6"])
    m112 = json.loads((REPO / "experiments/112_preregistered_multi_frontier_helpsteer2_model_output_selection_start_21Dec2026/manifest/exp112_sample_manifest.json").read_text())
    tids112 = [str(t["task_id"]) for t in m112["tasks"]]
    p_hs2["cohorts"] = [cohort_data["hs2_f6_slot_len"][tid] for tid in tids112]
    p_hs2["cohort_label"] = "4 exogenous response-slot x prompt-length cohorts"
    out.append(p_hs2)

    return out


def cohort_metrics(
    q_pred: np.ndarray,
    h_true: np.ndarray,
    cohorts: np.ndarray,
    K: int,
) -> tuple[float, float, float]:
    """Return (mean_rmse_pct_scale, pass_rmse_pp, pairwise_order_acc_pct)."""
    vals = np.arange(K, dtype=np.float64)
    tau = int(math.ceil((K - 1) / 2.0))
    mu_p = q_pred @ vals
    mu_t = h_true @ vals
    pass_p = q_pred[:, tau:].sum(axis=-1)
    pass_t = h_true[:, tau:].sum(axis=-1)

    uniq_g = sorted(set(cohorts.tolist()))
    g_mu_p, g_mu_t = [], []
    g_pa_p, g_pa_t = [], []
    for g in uniq_g:
        mask = cohorts == g
        if not np.any(mask):
            continue
        g_mu_p.append(float(np.mean(mu_p[mask])))
        g_mu_t.append(float(np.mean(mu_t[mask])))
        g_pa_p.append(float(np.mean(pass_p[mask])))
        g_pa_t.append(float(np.mean(pass_t[mask])))

    g_mu_p_a = np.asarray(g_mu_p, dtype=np.float64)
    g_mu_t_a = np.asarray(g_mu_t, dtype=np.float64)
    g_pa_p_a = np.asarray(g_pa_p, dtype=np.float64)
    g_pa_t_a = np.asarray(g_pa_t, dtype=np.float64)

    mean_rmse_pct = 100.0 * float(np.sqrt(np.mean((g_mu_p_a - g_mu_t_a) ** 2))) / float(K - 1)
    pass_rmse_pp = 100.0 * float(np.sqrt(np.mean((g_pa_p_a - g_pa_t_a) ** 2)))

    n_g = len(g_mu_t_a)
    pairs = 0
    correct = 0.0
    for a in range(n_g):
        for b in range(a + 1, n_g):
            dt = g_mu_t_a[a] - g_mu_t_a[b]
            if abs(dt) < 1e-12:
                continue
            dp = g_mu_p_a[a] - g_mu_p_a[b]
            pairs += 1
            if abs(dp) < 1e-12:
                correct += 0.5
            elif (dp > 0) == (dt > 0):
                correct += 1.0
    order_acc_pct = 100.0 * (correct / float(pairs)) if pairs > 0 else 100.0
    return mean_rmse_pct, pass_rmse_pp, order_acc_pct


def _eval_part_a_one(args: tuple[dict, int, int, int]) -> dict:
    ds, n_budget, reps, splits = args
    Q, H, K = ds["Q"], ds["H"], ds["K"]
    J, N, _ = Q.shape
    vals = np.arange(K, dtype=np.float64)
    mu_Q = np.einsum("jnk,k->jn", Q, vals)
    clusters = np.asarray(ds["clusters"], dtype=object)
    cohorts = np.asarray(ds["cohorts"], dtype=object)
    uniq_cl = sorted(set(clusters.tolist()))
    cl_to_idx = defaultdict(list)
    for i, c in enumerate(clusters.tolist()):
        cl_to_idx[c].append(i)

    seed = 202612500 + (zlib.crc32(ds["name"].encode("utf-8")) % 10000)
    rng = np.random.default_rng(seed)

    keys = (
        "mean_rmse_red_top1_vs_sp",
        "mean_rmse_red_top1_vs_pe",
        "mean_rmse_red_shrink_vs_sp",
        "mean_rmse_red_shrink_vs_pe",
        "pass_rmse_red_top1_vs_sp",
        "pass_rmse_red_top1_vs_pe",
        "pass_rmse_red_shrink_vs_sp",
        "pass_rmse_red_shrink_vs_pe",
        "order_acc_diff_top1_vs_sp",
        "order_acc_diff_top1_vs_pe",
        "order_acc_diff_shrink_vs_sp",
        "order_acc_diff_shrink_vs_pe",
        "abs_mean_rmse_top1_pr",
        "abs_mean_rmse_sp",
        "abs_pass_rmse_top1_pr",
        "abs_pass_rmse_sp",
        "abs_order_acc_top1_pr",
        "abs_order_acc_sp",
    )
    rep_acc = {k: [] for k in keys}

    for _ in range(reps):
        draw_cl = rng.choice(uniq_cl, size=len(uniq_cl), replace=True)
        mult = defaultdict(int)
        for c in draw_cl:
            mult[c] += 1
        u_draw = sorted(mult.keys())
        sp_acc = {k: [] for k in keys}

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
            coh_t = cohorts[test_idx]
            q_pr_t = Q[j_pr, test_idx]
            q_sp_t = Q[j_sp, test_idx]
            q_pe_t = Q[j_pe, test_idx]
            q_shr_t = np.tensordot(w_shr, Q[:, test_idx, :], axes=([0], [0]))

            m_pr, p_pr, o_pr = cohort_metrics(q_pr_t, H_t, coh_t, K)
            m_sp, p_sp, o_sp = cohort_metrics(q_sp_t, H_t, coh_t, K)
            m_pe, p_pe, o_pe = cohort_metrics(q_pe_t, H_t, coh_t, K)
            m_sh, p_sh, o_sh = cohort_metrics(q_shr_t, H_t, coh_t, K)

            sp_acc["mean_rmse_red_top1_vs_sp"].append(m_sp - m_pr)
            sp_acc["mean_rmse_red_top1_vs_pe"].append(m_pe - m_pr)
            sp_acc["mean_rmse_red_shrink_vs_sp"].append(m_sp - m_sh)
            sp_acc["mean_rmse_red_shrink_vs_pe"].append(m_pe - m_sh)
            sp_acc["pass_rmse_red_top1_vs_sp"].append(p_sp - p_pr)
            sp_acc["pass_rmse_red_top1_vs_pe"].append(p_pe - p_pr)
            sp_acc["pass_rmse_red_shrink_vs_sp"].append(p_sp - p_sh)
            sp_acc["pass_rmse_red_shrink_vs_pe"].append(p_pe - p_sh)
            sp_acc["order_acc_diff_top1_vs_sp"].append(o_pr - o_sp)
            sp_acc["order_acc_diff_top1_vs_pe"].append(o_pr - o_pe)
            sp_acc["order_acc_diff_shrink_vs_sp"].append(o_sh - o_sp)
            sp_acc["order_acc_diff_shrink_vs_pe"].append(o_sh - o_pe)
            sp_acc["abs_mean_rmse_top1_pr"].append(m_pr)
            sp_acc["abs_mean_rmse_sp"].append(m_sp)
            sp_acc["abs_pass_rmse_top1_pr"].append(p_pr)
            sp_acc["abs_pass_rmse_sp"].append(p_sp)
            sp_acc["abs_order_acc_top1_pr"].append(o_pr)
            sp_acc["abs_order_acc_sp"].append(o_sp)

        if sp_acc["mean_rmse_red_top1_vs_sp"]:
            for k in keys:
                rep_acc[k].append(float(np.mean(sp_acc[k])))

    return {
        "pool": ds["name"],
        "family": ds["family"],
        "cohort_label": ds["cohort_label"],
        "n_cohorts": len(set(ds["cohorts"])),
        "K": K,
        "J": J,
        "N": N,
        "metrics": {k: E118._summ_reps(rep_acc[k]) for k in keys},
    }


def split_fast_flagship_indices(ds: dict) -> tuple[list[int], list[int]]:
    """Strictly exogenous Fast vs Flagship tier partition (zero label access)."""
    name = ds["name"]
    judges = ds["judges"]
    if name.startswith("exp96_"):
        fast = [i for i, j in enumerate(judges) if not j.startswith("codex__")]
        flag = [i for i, j in enumerate(judges) if j.startswith("codex__")]
    elif name == "exp111_codespec_all11":
        tiers = ds["tiers"]
        fast = [i for i, t in enumerate(tiers) if t != "frontier"]
        flag = [i for i, t in enumerate(tiers) if t == "frontier"]
    else:
        # Multi-company Frontier-6: 3 faster/lighter vs 3 heavyweight flagship judges
        flag_names = {
            "openai__gpt-6.3-astra",
            "anthropic__claude-opus-5-5",
            "google__gemini-4-carbon-low",
        }
        fast = [i for i, j in enumerate(judges) if j not in flag_names]
        flag = [i for i, j in enumerate(judges) if j in flag_names]
    assert len(fast) >= 1 and len(flag) >= 1 and not (set(fast) & set(flag))
    return fast, flag


def cascade_20_risk(
    rps_fast: np.ndarray,
    rps_flag: np.ndarray,
    u_fast: np.ndarray,
    budget: float = 0.20,
) -> tuple[float, float]:
    """Return (u_rps_routed_cascade_risk, exact_k_over_M_random_cascade_risk)."""
    M = len(rps_fast)
    k = int(np.floor(budget * M))
    order = np.argsort(-u_fast, kind="mergesort")
    top_k = order[:k]
    risk_routed = float((np.sum(rps_fast) - np.sum(rps_fast[top_k]) + np.sum(rps_flag[top_k])) / float(M))
    f_exact = float(k) / float(M)
    risk_rand = float((1.0 - f_exact) * np.mean(rps_fast) + f_exact * np.mean(rps_flag))
    return risk_routed, risk_rand


def _eval_part_b_one(args: tuple[dict, int, int, int]) -> dict:
    ds, n_budget, reps, splits = args
    Q, H, K = ds["Q"], ds["H"], ds["K"]
    J, N, _ = Q.shape
    fast_idx, flag_idx = split_fast_flagship_indices(ds)
    vals = np.arange(K, dtype=np.float64)
    mu_Q = np.einsum("jnk,k->jn", Q, vals)
    clusters = np.asarray(ds["clusters"], dtype=object)
    uniq_cl = sorted(set(clusters.tolist()))
    cl_to_idx = defaultdict(list)
    for i, c in enumerate(clusters.tolist()):
        cl_to_idx[c].append(i)

    rps_single = np.stack([E116.rps_vec(Q[j], H) for j in range(J)], axis=0)
    u_single = np.stack([self_uncertainty_vec(Q[j]) for j in range(J)], axis=0)

    seed = 202612550 + (zlib.crc32(ds["name"].encode("utf-8")) % 10000)
    rng = np.random.default_rng(seed)

    keys = (
        "cascade20_pr_vs_sp",
        "cascade20_pr_vs_pe",
        "cascade20_urps_vs_rand_within_pr",
        "cascade20_vs_fast_only_pr",
        "flagship100_vs_fast_only_pr",
        "flagship100_pr_vs_sp",
    )
    rep_b = {k: [] for k in keys}

    for _ in range(reps):
        draw_cl = rng.choice(uniq_cl, size=len(uniq_cl), replace=True)
        mult = defaultdict(int)
        for c in draw_cl:
            mult[c] += 1
        u_draw = sorted(mult.keys())
        sp_b = {k: [] for k in keys}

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
            h_oh = np.eye(K, dtype=np.float64)[y_val]
            y_f = y_val.astype(np.float64)
            Q_v = Q[:, vi, :]
            mu_v = mu_Q[:, vi]

            r_v = np.array([float(np.mean(E116.rps_vec(Q_v[j], h_oh))) for j in range(J)])
            sp_v = np.array([E116.spearman_1d(mu_v[j], y_f) for j in range(J)])
            pe_v = np.array([E116.pearson_1d(mu_v[j], y_f) for j in range(J)])

            def pick_in_tier(scores: np.ndarray, idxs: list[int]) -> int:
                sub = scores[idxs]
                return idxs[E116.pick_max(sub, rng)]

            fa_pr, fl_pr = pick_in_tier(-r_v, fast_idx), pick_in_tier(-r_v, flag_idx)
            fa_sp, fl_sp = pick_in_tier(sp_v, fast_idx), pick_in_tier(sp_v, flag_idx)
            fa_pe, fl_pe = pick_in_tier(pe_v, fast_idx), pick_in_tier(pe_v, flag_idx)

            base_p = E116.floor_renorm(H[test_idx].mean(axis=0))
            base_rps = float(np.mean(E116.rps_vec(np.broadcast_to(base_p, H[test_idx].shape), H[test_idx])))

            c_pr, c_pr_rand = cascade_20_risk(rps_single[fa_pr, test_idx], rps_single[fl_pr, test_idx], u_single[fa_pr, test_idx])
            c_sp, _ = cascade_20_risk(rps_single[fa_sp, test_idx], rps_single[fl_sp, test_idx], u_single[fa_sp, test_idx])
            c_pe, _ = cascade_20_risk(rps_single[fa_pe, test_idx], rps_single[fl_pe, test_idx], u_single[fa_pe, test_idx])

            r_fa_pr = float(np.mean(rps_single[fa_pr, test_idx]))
            r_fl_pr = float(np.mean(rps_single[fl_pr, test_idx]))
            r_fl_sp = float(np.mean(rps_single[fl_sp, test_idx]))

            sp_b["cascade20_pr_vs_sp"].append(100.0 * (c_sp - c_pr) / base_rps)
            sp_b["cascade20_pr_vs_pe"].append(100.0 * (c_pe - c_pr) / base_rps)
            sp_b["cascade20_urps_vs_rand_within_pr"].append(100.0 * (c_pr_rand - c_pr) / base_rps)
            sp_b["cascade20_vs_fast_only_pr"].append(100.0 * (r_fa_pr - c_pr) / base_rps)
            sp_b["flagship100_vs_fast_only_pr"].append(100.0 * (r_fa_pr - r_fl_pr) / base_rps)
            sp_b["flagship100_pr_vs_sp"].append(100.0 * (r_fl_sp - r_fl_pr) / base_rps)

        if sp_b["cascade20_pr_vs_sp"]:
            for k in keys:
                rep_b[k].append(float(np.mean(sp_b[k])))

    summ = {k: E118._summ_reps(rep_b[k]) for k in keys}
    gain_100 = summ["flagship100_vs_fast_only_pr"]["mean"]
    gain_20 = summ["cascade20_vs_fast_only_pr"]["mean"]
    frac_rec = float(gain_20 / gain_100) if gain_100 > 0.5 else None

    return {
        "pool": ds["name"],
        "family": ds["family"],
        "pool_type": ds["pool_type"],
        "K": K,
        "J_fast": len(fast_idx),
        "J_flag": len(flag_idx),
        "N": N,
        "fast_judges": [ds["judges"][i] for i in fast_idx],
        "flag_judges": [ds["judges"][i] for i in flag_idx],
        "frac_flagship_gain_recovered_at_20pct": frac_rec,
        "metrics": summ,
    }


def _agg_metrics(rows: list[dict]) -> dict:
    keys = list(rows[0]["metrics"].keys())
    out = {}
    for k in keys:
        means = [r["metrics"][k]["mean"] for r in rows]
        out[k] = {
            "n_pools": len(rows),
            "mean": float(np.mean(means)),
            "median": float(np.median(means)),
            "min": float(np.min(means)),
            "max": float(np.max(means)),
            "n_pos": sum(1 for m in means if m > 0.0),
            "n_sig_pos": sum(1 for r in rows if r["metrics"][k]["lo"] > 0.0),
            "n_sig_neg": sum(1 for r in rows if r["metrics"][k]["hi"] < 0.0),
        }
    return out


def main() -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    pools_12 = E118.load_all_local_pools_with_117()
    by_name = {p["name"]: p for p in pools_12}
    codespec = load_codespec_pool()

    part_a_pools = attach_cohorts_to_pools(by_name, codespec)
    part_b_names = [
        "exp96_dynasent_r1_codex",
        "exp96_dynasent_r2_codex",
        "exp96_humicroedit_codex",
        "exp96_sbic_offensive_codex",
        "exp112b_helpsteer2_f6",
        "exp113a_frank_f6",
        "exp117_helpsteer3_f6",
    ]
    part_b_pools = [by_name[nm] for nm in part_b_names] + [codespec]
    assert len(part_a_pools) == 4
    assert len(part_b_pools) == 8

    n_budget = 100
    reps = 80
    splits = 5
    max_workers = min(os.cpu_count() or 4, 8)

    with ProcessPoolExecutor(max_workers=max_workers) as ex:
        rows_a = list(ex.map(_eval_part_a_one, [(p, n_budget, reps, splits) for p in part_a_pools]))
        rows_b = list(ex.map(_eval_part_b_one, [(p, n_budget, reps, splits) for p in part_b_pools]))

    rec_fracs = [r["frac_flagship_gain_recovered_at_20pct"] for r in rows_b if r["frac_flagship_gain_recovered_at_20pct"] is not None]
    out = {
        "experiment": "126_cost_aware_pareto_frontier_judge_routing_and_leaderboard_system_ranking_regret_start_23Dec2026",
        "config": {
            "n_budget": n_budget,
            "reps": reps,
            "splits": splits,
            "n_pools_part_a": len(rows_a),
            "n_pools_part_b": len(rows_b),
            "cascade_budget": 0.20,
        },
        "part_a_leaderboard_cohort_calibration": {
            "pools": rows_a,
            "summary_4_benchmarks": _agg_metrics(rows_a),
        },
        "part_b_fast_to_flagship_cascade": {
            "pools": rows_b,
            "summary_8_pools": _agg_metrics(rows_b),
            "summary_ow_to_flagship_5": _agg_metrics([r for r in rows_b if r["pool"].startswith("exp96_") or r["pool"] == "exp111_codespec_all11"]),
            "summary_frontier_3": _agg_metrics([r for r in rows_b if r["pool_type"] == "frontier"]),
            "mean_frac_flagship_gain_recovered_at_20pct": float(np.mean(rec_fracs)) if rec_fracs else None,
            "n_pools_with_positive_flagship_gap": len(rec_fracs),
        },
    }
    out_path = RESULTS_DIR / "exp126_results.json"
    out_path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")

    print("=== Exp 126A (4 real LLM-output benchmarks, Cohort Calibration & Ranking) ===")
    for r in rows_a:
        m = r["metrics"]
        print(
            f"  {r['pool']:24s} ({r['n_cohorts']} cohorts): "
            f"meanRMSE red Top1={m['mean_rmse_red_top1_vs_sp']['mean']:+5.2f}% / Shr={m['mean_rmse_red_shrink_vs_sp']['mean']:+5.2f}% | "
            f"passRMSE red Top1={m['pass_rmse_red_top1_vs_sp']['mean']:+5.2f}pp / Shr={m['pass_rmse_red_shrink_vs_sp']['mean']:+5.2f}pp | "
            f"orderAcc Top1={m['order_acc_diff_top1_vs_sp']['mean']:+5.2f}pp (Pr={m['abs_order_acc_top1_pr']['mean']:.1f}%)"
        )
    sa = out["part_a_leaderboard_cohort_calibration"]["summary_4_benchmarks"]
    print(
        f"  MEAN-4: meanRMSE red Top1={sa['mean_rmse_red_top1_vs_sp']['mean']:+5.2f}% ({sa['mean_rmse_red_top1_vs_sp']['n_sig_neg']}/4 CI<0) "
        f"Shr={sa['mean_rmse_red_shrink_vs_sp']['mean']:+5.2f}% | "
        f"passRMSE red Top1={sa['pass_rmse_red_top1_vs_sp']['mean']:+5.2f}pp Shr={sa['pass_rmse_red_shrink_vs_sp']['mean']:+5.2f}pp | "
        f"orderAcc Top1={sa['order_acc_diff_top1_vs_sp']['mean']:+5.2f}pp Shr={sa['order_acc_diff_shrink_vs_sp']['mean']:+5.2f}pp"
    )

    print("\n=== Exp 126B (8 multi-tier pools, 20%-Budget Fast -> Flagship Cascade) ===")
    for r in rows_b:
        m = r["metrics"]
        rec = f"{100.0 * r['frac_flagship_gain_recovered_at_20pct']:.1f}%" if r["frac_flagship_gain_recovered_at_20pct"] is not None else "n/a"
        print(
            f"  {r['pool']:28s} ({r['J_fast']}->{r['J_flag']}): "
            f"C20 Pr-Sp={m['cascade20_pr_vs_sp']['mean']:+6.2f} sp | "
            f"C20 Pr-Pe={m['cascade20_pr_vs_pe']['mean']:+6.2f} sp | "
            f"U_RPS-Rand={m['cascade20_urps_vs_rand_within_pr']['mean']:+5.2f} sp | "
            f"C20-Fast={m['cascade20_vs_fast_only_pr']['mean']:+5.2f} / Flag100-Fast={m['flagship100_vs_fast_only_pr']['mean']:+5.2f} (rec={rec})"
        )
    sb = out["part_b_fast_to_flagship_cascade"]["summary_8_pools"]
    print(
        f"  MEAN-8: C20 Pr-Sp={sb['cascade20_pr_vs_sp']['mean']:+6.2f} sp ({sb['cascade20_pr_vs_sp']['n_sig_neg']}/8 CI<0) | "
        f"Pr-Pe={sb['cascade20_pr_vs_pe']['mean']:+6.2f} sp ({sb['cascade20_pr_vs_pe']['n_sig_neg']}/8 CI<0) | "
        f"U_RPS-Rand={sb['cascade20_urps_vs_rand_within_pr']['mean']:+5.2f} sp ({sb['cascade20_urps_vs_rand_within_pr']['n_sig_neg']}/8 CI<0) | "
        f"mean rec@20%={100.0 * (out['part_b_fast_to_flagship_cascade']['mean_frac_flagship_gain_recovered_at_20pct'] or 0.0):.1f}% "
        f"({out['part_b_fast_to_flagship_cascade']['n_pools_with_positive_flagship_gap']} pools)"
    )


if __name__ == "__main__":
    main()
