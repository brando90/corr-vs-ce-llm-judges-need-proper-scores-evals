#!/usr/bin/env python3
"""Exp 129A-B: Symmetric Matched-Budget 2p Recalibration & Unconditional Selection Variance Decomposition.

Part A (Exp 129A):
  Closes the asymmetry in Exp 127B (Table 31) where Sp+2p was compared against Top-1 Pr,
  Shrink, and Pr+1p without Pr+2p, Shrink+2p, or Pe+2p. Across all 12 Git-tracked pools
  (all_12, dedup_11, primary_7; 80x5 cluster-disjoint outer/inner splits) and strictly
  matched total single-rating validation budgets n in {15, 25, 50, 100, 200}, compares
  10 symmetric end-to-end deployed forecasters using ONLY the exact same n_use ratings:
    1. top1_proper_asis
    2. top1_spearman_asis
    3. top1_pearson_asis
    4. simplex_j_shrink_asis
    5. proper_insample_1p
    6. spearman_insample_1p
    7. proper_insample_2p
    8. spearman_insample_2p
    9. pearson_insample_2p
   10. simplex_j_shrink_2p

Part B (Exp 129B):
  Unconditional multi-split vs. fixed-split CR1 law-of-total-variance decomposition on the
  7 Exp 124 primary corpora (read-only import of Exp 124 pool_io and CR1 functions; never
  modifies any file in experiments/124_*). Across R=200 independent cluster-disjoint
  half/half splits (n_val=100 single frozen votes, 1 single frozen vote per test item),
  decomposes single-split uncertainty into between-split selection/split variance vs.
  within-split CR1 cluster-robust variance and computes the percentile rank of Exp 124's
  frozen single-split realization.
"""
from __future__ import annotations

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import csv
import json
import math
import sys
import zlib
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

EXP129_DIR = Path(__file__).resolve().parents[1]
REPO = EXP129_DIR.parents[1]
RESULTS_DIR = EXP129_DIR / "results"

for sub in (
    "experiments/116_prospective_validation_only_pool_diagnostic_and_lodfo_prediction_start_22Dec2026/scripts",
    "experiments/118_paired_tier_transition_budget_curve_and_top2_proper_ensemble_start_23Dec2026/scripts",
    "experiments/119_lean_ordinal_ambiguity_j_judge_regret_and_convex_simplex_stacking_start_23Dec2026/scripts",
    "experiments/124_validation_fitted_skill_and_single_rating_escalation_start_23Dec2026/scripts",
    "experiments/127_lean_single_rating_unbiasedness_pair_rps_and_recal_vs_stacking_crossover_start_25Dec2026/scripts",
):
    sys.path.insert(0, str(REPO / sub))

import pool_io as E124_IO  # noqa: E402
import run_exp116_prospective_diagnostic as E116  # noqa: E402
import run_exp118 as E118  # noqa: E402
import run_exp119_convex_stacking as E119  # noqa: E402
import run_exp124 as E124  # noqa: E402
import run_exp127 as E127  # noqa: E402

PRIMARY_7_NAMES = {
    "exp94_humicroedit",
    "exp94_sbic_offensive",
    "exp94_dynasent_r1",
    "exp94_dynasent_r2",
    "exp112b_helpsteer2_f6",
    "exp113a_frank_f6",
    "exp117_helpsteer3_f6",
}

DEDUP_11_EXCLUDE = {"exp112_helpsteer2_f5"}

BUDGETS = (15, 25, 50, 100, 200)
METHODS = (
    "top1_proper_asis",
    "top1_spearman_asis",
    "top1_pearson_asis",
    "simplex_j_shrink_asis",
    "proper_insample_1p",
    "spearman_insample_1p",
    "proper_insample_2p",
    "spearman_insample_2p",
    "pearson_insample_2p",
    "simplex_j_shrink_2p",
)

PAIR_KEYS = [
    ("proper_insample_2p", "spearman_insample_2p"),
    ("proper_insample_2p", "pearson_insample_2p"),
    ("simplex_j_shrink_2p", "spearman_insample_2p"),
    ("simplex_j_shrink_2p", "pearson_insample_2p"),
    ("simplex_j_shrink_2p", "proper_insample_2p"),
    ("proper_insample_2p", "proper_insample_1p"),
    ("proper_insample_2p", "simplex_j_shrink_asis"),
    ("proper_insample_1p", "spearman_insample_1p"),
    ("simplex_j_shrink_asis", "spearman_insample_1p"),
    ("top1_proper_asis", "top1_spearman_asis"),
    ("top1_proper_asis", "top1_pearson_asis"),
]

PART_B_SPLITS = 200


def _eval_one_pool_part_a(args: tuple[dict, int, int]) -> dict:
    ds, reps, splits = args
    Q, H, K = ds["Q"], ds["H"], ds["K"]
    J, N, _ = Q.shape
    vals = np.arange(K, dtype=np.float64)
    mu_Q = np.einsum("jnk,k->jn", Q, vals)
    clusters = np.asarray(ds["clusters"], dtype=object)
    uniq_cl = sorted(set(clusters.tolist()))
    cl_to_idx = defaultdict(list)
    for i, c in enumerate(clusters.tolist()):
        cl_to_idx[c].append(i)

    seed = 202612259 + (zlib.crc32(ds["name"].encode("utf-8")) % 10000)
    rng = np.random.default_rng(seed)

    rps_all = np.stack([E116.rps_vec(Q[j], H) for j in range(J)], axis=0)
    base_p = E116.floor_renorm(H.mean(axis=0))
    base_rps_vec = E116.rps_vec(np.broadcast_to(base_p, H.shape), H)

    rep_skill = {n: {m: [] for m in METHODS} for n in BUDGETS}
    rep_diff = {n: {f"{a}_minus_{b}": [] for a, b in PAIR_KEYS} for n in BUDGETS}
    rep_tie_sp = {n: [] for n in BUDGETS}
    rep_tie_pe = {n: [] for n in BUDGETS}

    for _ in range(reps):
        draw_cl = rng.choice(uniq_cl, size=len(uniq_cl), replace=True)
        mult = defaultdict(int)
        for c in draw_cl:
            mult[c] += 1
        u_draw = sorted(mult.keys())

        sp_skill = {n: {m: [] for m in METHODS} for n in BUDGETS}
        sp_diff = {n: {f"{a}_minus_{b}": [] for a, b in PAIR_KEYS} for n in BUDGETS}
        sp_tie_sp = {n: [] for n in BUDGETS}
        sp_tie_pe = {n: [] for n in BUDGETS}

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
                h_oh = np.eye(K, dtype=np.float64)[y_v]
                y_f = y_v.astype(np.float64)
                Q_v = Q[:, vi, :]
                mu_v = mu_Q[:, vi]

                r_v = np.array([float(np.mean(E116.rps_vec(Q_v[j], h_oh))) for j in range(J)])
                sp_v = np.array([E116.spearman_1d(mu_v[j], y_f) for j in range(J)])
                pe_v = np.array([E116.pearson_1d(mu_v[j], y_f) for j in range(J)])

                j_pr = E116.pick_max(-r_v, rng)
                j_sp = E116.pick_max(sp_v, rng)
                j_pe = E116.pick_max(pe_v, rng)

                sp_tie_sp[n_b].append(float(j_pr == j_sp))
                sp_tie_pe[n_b].append(float(j_pr == j_pe))

                # 1-3. As-is Top-1 selectors
                risk_pr = float(np.mean(rps_all[j_pr, test_idx]))
                risk_sp = float(np.mean(rps_all[j_sp, test_idx]))
                risk_pe = float(np.mean(rps_all[j_pe, test_idx]))

                # 4. Simplex-J-Shrink as-is
                w_qp = E119.solve_simplex_rps(Q_v, h_oh)
                gamma = min(0.5, 10.0 / float(n_use))
                e1 = np.zeros(J, dtype=np.float64)
                e1[j_pr] = 1.0
                w_shr = (1.0 - gamma) * w_qp + gamma * e1
                q_shr_t = np.tensordot(w_shr, Q_t, axes=([0], [0]))
                risk_shr = float(np.mean(E116.rps_vec(q_shr_t, H_t)))

                # 5-6. 1-parameter cumulative-logit shift on same n_use ratings
                d_pr1 = E127.fit_cumlogit_1p(Q_v[j_pr], y_v)
                risk_pr1 = float(np.mean(E116.rps_vec(E127.apply_cumlogit(Q_t[j_pr], 1.0, d_pr1), H_t)))

                if j_sp == j_pr:
                    risk_sp1 = risk_pr1
                else:
                    d_sp1 = E127.fit_cumlogit_1p(Q_v[j_sp], y_v)
                    risk_sp1 = float(np.mean(E116.rps_vec(E127.apply_cumlogit(Q_t[j_sp], 1.0, d_sp1), H_t)))

                # 7-9. Symmetric monotone 2-parameter cumulative-logit (temp, shift) on same n_use ratings
                a_pr2, d_pr2 = E127.fit_cumlogit_2p(Q_v[j_pr], y_v)
                risk_pr2 = float(np.mean(E116.rps_vec(E127.apply_cumlogit(Q_t[j_pr], a_pr2, d_pr2), H_t)))

                if j_sp == j_pr:
                    risk_sp2 = risk_pr2
                else:
                    a_sp2, d_sp2 = E127.fit_cumlogit_2p(Q_v[j_sp], y_v)
                    risk_sp2 = float(np.mean(E116.rps_vec(E127.apply_cumlogit(Q_t[j_sp], a_sp2, d_sp2), H_t)))

                if j_pe == j_pr:
                    risk_pe2 = risk_pr2
                elif j_pe == j_sp:
                    risk_pe2 = risk_sp2
                else:
                    a_pe2, d_pe2 = E127.fit_cumlogit_2p(Q_v[j_pe], y_v)
                    risk_pe2 = float(np.mean(E116.rps_vec(E127.apply_cumlogit(Q_t[j_pe], a_pe2, d_pe2), H_t)))

                # 10. Simplex-J-Shrink + 2-parameter cumulative-logit recalibration on same n_use ratings
                q_shr_v = np.tensordot(w_shr, Q_v, axes=([0], [0]))
                a_shr2, d_shr2 = E127.fit_cumlogit_2p(q_shr_v, y_v)
                risk_shr2 = float(np.mean(E116.rps_vec(E127.apply_cumlogit(q_shr_t, a_shr2, d_shr2), H_t)))

                risks = {
                    "top1_proper_asis": risk_pr,
                    "top1_spearman_asis": risk_sp,
                    "top1_pearson_asis": risk_pe,
                    "simplex_j_shrink_asis": risk_shr,
                    "proper_insample_1p": risk_pr1,
                    "spearman_insample_1p": risk_sp1,
                    "proper_insample_2p": risk_pr2,
                    "spearman_insample_2p": risk_sp2,
                    "pearson_insample_2p": risk_pe2,
                    "simplex_j_shrink_2p": risk_shr2,
                }
                skills = {m: 100.0 * (1.0 - r / base_t) for m, r in risks.items()}
                for m, sk in skills.items():
                    sp_skill[n_b][m].append(sk)
                for a, b in PAIR_KEYS:
                    sp_diff[n_b][f"{a}_minus_{b}"].append(skills[a] - skills[b])

        for n_b in BUDGETS:
            if sp_skill[n_b]["top1_proper_asis"]:
                for m in METHODS:
                    rep_skill[n_b][m].append(float(np.mean(sp_skill[n_b][m])))
                for a, b in PAIR_KEYS:
                    k = f"{a}_minus_{b}"
                    rep_diff[n_b][k].append(float(np.mean(sp_diff[n_b][k])))
                rep_tie_sp[n_b].append(float(np.mean(sp_tie_sp[n_b])))
                rep_tie_pe[n_b].append(float(np.mean(sp_tie_pe[n_b])))

    return {
        "pool": ds["name"],
        "family": ds["family"],
        "pool_type": ds["pool_type"],
        "is_primary_7": ds["name"] in PRIMARY_7_NAMES,
        "is_dedup_11": ds["name"] not in DEDUP_11_EXCLUDE,
        "K": K,
        "J": J,
        "N": N,
        "by_budget": {
            str(n_b): {
                "skills": {m: E118._summ_reps(rep_skill[n_b][m]) for m in METHODS},
                "diffs": {k: E118._summ_reps(rep_diff[n_b][k]) for k in rep_diff[n_b]},
                "tie_rate_pr_eq_sp": float(np.mean(rep_tie_sp[n_b])),
                "tie_rate_pr_eq_pe": float(np.mean(rep_tie_pe[n_b])),
            }
            for n_b in BUDGETS
        },
    }


def _agg_subset_part_a(rows: list[dict], budgets: tuple[int, ...]) -> dict:
    out = {}
    for n_b in budgets:
        nb = str(n_b)
        skills_agg = {}
        for m in METHODS:
            vals = [r["by_budget"][nb]["skills"][m]["mean"] for r in rows]
            skills_agg[m] = {"mean": float(np.mean(vals)), "median": float(np.median(vals))}
        diffs_agg = {}
        diff_keys = list(rows[0]["by_budget"][nb]["diffs"].keys())
        for k in diff_keys:
            ds_list = [r["by_budget"][nb]["diffs"][k] for r in rows]
            means = [d["mean"] for d in ds_list]
            diffs_agg[k] = {
                "mean": float(np.mean(means)),
                "median": float(np.median(means)),
                "pos_pools": int(sum(m > 0.0 for m in means)),
                "ci_gt0_pools": int(sum(d["lo"] > 0.0 for d in ds_list)),
                "ci_lt0_pools": int(sum(d["hi"] < 0.0 for d in ds_list)),
                "n_pools": len(rows),
            }
        out[nb] = {
            "skills": skills_agg,
            "diffs": diffs_agg,
            "mean_tie_rate_pr_eq_sp": float(np.mean([r["by_budget"][nb]["tie_rate_pr_eq_sp"] for r in rows])),
            "mean_tie_rate_pr_eq_pe": float(np.mean([r["by_budget"][nb]["tie_rate_pr_eq_pe"] for r in rows])),
        }
    return out


def _eval_one_pool_part_b(args: tuple[dict, dict, int]) -> list[dict]:
    pool, exp124_by_key, n_splits = args
    context = E124.prepare_pool(pool)
    name = context["name"]
    k = context["K"]
    h = context["H"]
    q = context["Q"]
    clusters = context["clusters"]

    base_seed = 202612290 + (zlib.crc32(name.encode("utf-8")) % 100000)
    rng = np.random.default_rng(base_seed)

    deltas_sp = {comp: [] for comp in E124.COMPARATORS}
    var_cr1_sp = {comp: [] for comp in E124.COMPARATORS}
    ties = {comp: [] for comp in E124.COMPARATORS}
    sig_pos = {comp: [] for comp in E124.COMPARATORS}
    sig_neg = {comp: [] for comp in E124.COMPARATORS}

    for _r in range(n_splits):
        val_indices, test_indices, split_info = E124.fixed_split(context, rng)
        assert val_indices is not None and test_indices is not None, f"Split failed gate on {name}: {split_info}"
        assert set(clusters[val_indices].tolist()).isdisjoint(set(clusters[test_indices].tolist()))

        n_val_use = min(E124.PRIMARY_N_VAL_ITEMS, len(val_indices))
        val_chosen = rng.choice(val_indices, size=n_val_use, replace=False)
        y_val = E124.sample_ratings(h, val_chosen, rng)
        selected = E124.select_judges(q[:, val_chosen, :], y_val, rng)
        base = E124.fit_base(y_val, k)

        y_test = E124.sample_ratings(h, test_indices, rng)
        base_rows = np.broadcast_to(base, (len(test_indices), k))
        base_nrps = float(np.mean(E124.sample_rps(base_rows, y_test)))
        test_clusters = clusters[test_indices]

        j_pr = selected["proper"]
        r_pr = E124.sample_rps(q[j_pr, test_indices, :], y_test)

        for comp in E124.COMPARATORS:
            j_comp = selected[comp]
            if j_comp == j_pr:
                deltas_sp[comp].append(0.0)
                var_cr1_sp[comp].append(0.0)
                ties[comp].append(1.0)
                sig_pos[comp].append(0.0)
                sig_neg[comp].append(0.0)
                continue

            r_comp = E124.sample_rps(q[j_comp, test_indices, :], y_test)
            d_nrps = r_comp - r_pr
            tt = E124.cluster_robust_t_test(d_nrps, test_clusters)
            scale = 100.0 / base_nrps
            delta_sp = float(np.mean(d_nrps)) * scale
            v_cr1 = float(tt["var"]) * (scale ** 2) if (tt["var"] is not None and math.isfinite(tt["var"]) and tt["var"] > 0.0) else 0.0
            p_val = tt["p"]
            deltas_sp[comp].append(delta_sp)
            var_cr1_sp[comp].append(v_cr1)
            ties[comp].append(0.0)
            sig_pos[comp].append(1.0 if (p_val is not None and p_val < 0.05 and delta_sp > 0.0) else 0.0)
            sig_neg[comp].append(1.0 if (p_val is not None and p_val < 0.05 and delta_sp < 0.0) else 0.0)

    out_rows = []
    for comp in E124.COMPARATORS:
        arr = np.asarray(deltas_sp[comp], dtype=np.float64)
        v_cr1_arr = np.asarray(var_cr1_sp[comp], dtype=np.float64)
        var_total = float(np.var(arr, ddof=1))
        mean_var_cr1 = float(np.mean(v_cr1_arr))
        var_between = max(0.0, var_total - mean_var_cr1)
        between_share = float(var_between / var_total) if var_total > 0.0 else 0.0
        exp124_cell = exp124_by_key[(name, comp)]
        e124_sp = float(exp124_cell["skill_points"])
        # Mid-rank percentile of Exp 124 single-split realization in the 200-split distribution
        pct = float(100.0 * (np.sum(arr < e124_sp) + 0.5 * np.sum(np.isclose(arr, e124_sp, atol=1e-12))) / len(arr))
        out_rows.append(
            {
                "pool": name,
                "comparator": comp,
                "n_splits": n_splits,
                "uncond_mean_sp": float(np.mean(arr)),
                "uncond_se_of_mean_sp": float(np.std(arr, ddof=1) / math.sqrt(len(arr))),
                "uncond_median_sp": float(np.median(arr)),
                "single_split_p025_sp": float(np.percentile(arr, 2.5)),
                "single_split_p975_sp": float(np.percentile(arr, 97.5)),
                "tie_frac": float(np.mean(ties[comp])),
                "var_total_single_split": var_total,
                "sd_total_single_split": float(math.sqrt(var_total)),
                "var_between_uncaptured": var_between,
                "sd_between_uncaptured": float(math.sqrt(var_between)),
                "mean_var_cr1_within": mean_var_cr1,
                "rms_se_cr1_within": float(math.sqrt(mean_var_cr1)),
                "between_share_of_total": between_share,
                "cr1_raw_p_lt_005_pos_frac": float(np.mean(sig_pos[comp])),
                "cr1_raw_p_lt_005_neg_frac": float(np.mean(sig_neg[comp])),
                "exp124_single_split_sp": e124_sp,
                "exp124_verdict": exp124_cell["verdict"],
                "exp124_percentile_in_200": pct,
            }
        )
    return out_rows


def main() -> int:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    workers = min(8, os.cpu_count() or 1)

    # --- Part A: Symmetric 2p matched-budget shootout ---
    pools_12 = E118.load_all_local_pools_with_117()
    reps, splits = 80, 5
    with ProcessPoolExecutor(max_workers=workers) as ex:
        pool_rows_a = list(ex.map(_eval_one_pool_part_a, [(p, reps, splits) for p in pools_12]))

    dedup_rows_a = [r for r in pool_rows_a if r["is_dedup_11"]]
    prim_rows_a = [r for r in pool_rows_a if r["is_primary_7"]]
    part_a = {
        "protocol": {
            "n_pools_all_12": len(pool_rows_a),
            "n_pools_dedup_11": len(dedup_rows_a),
            "n_pools_primary_7": len(prim_rows_a),
            "budgets": list(BUDGETS),
            "methods": list(METHODS),
            "outer_reps": reps,
            "inner_splits": splits,
            "network_access": "none; strict local readers only",
            "cash_spend_usd": 0.0,
        },
        "all_12": _agg_subset_part_a(pool_rows_a, BUDGETS),
        "dedup_11": _agg_subset_part_a(dedup_rows_a, BUDGETS),
        "primary_7": _agg_subset_part_a(prim_rows_a, BUDGETS),
        "per_pool": pool_rows_a,
    }

    # --- Part B: Unconditional 200-split vs fixed-split CR1 variance decomposition ---
    exp124_json = json.loads(
        (REPO / "experiments/124_validation_fitted_skill_and_single_rating_escalation_start_23Dec2026/results/exp124_results.json").read_text(
            encoding="utf-8"
        )
    )
    exp124_by_key = {(c["pool"], c["comparator"]): c for c in exp124_json["primary_cells"]}
    pools_7 = E124_IO.load_primary_pools(REPO)
    with ProcessPoolExecutor(max_workers=workers) as ex:
        nested_b = list(ex.map(_eval_one_pool_part_b, [(p, exp124_by_key, PART_B_SPLITS) for p in pools_7]))
    rows_b = [row for grp in nested_b for row in grp]

    def _summ_b(comp_filter: str | None = None) -> dict:
        sub = [r for r in rows_b if comp_filter is None or r["comparator"] == comp_filter]
        return {
            "n_cells": len(sub),
            "mean_uncond_sp": float(np.mean([r["uncond_mean_sp"] for r in sub])),
            "mean_tie_frac": float(np.mean([r["tie_frac"] for r in sub])),
            "mean_sd_total_single_split": float(np.mean([r["sd_total_single_split"] for r in sub])),
            "mean_sd_between_uncaptured": float(np.mean([r["sd_between_uncaptured"] for r in sub])),
            "mean_rms_se_cr1_within": float(np.mean([r["rms_se_cr1_within"] for r in sub])),
            "mean_between_share_of_total": float(np.mean([r["between_share_of_total"] for r in sub])),
            "median_between_share_of_total": float(np.median([r["between_share_of_total"] for r in sub])),
            "mean_cr1_pos_reject_frac": float(np.mean([r["cr1_raw_p_lt_005_pos_frac"] for r in sub])),
            "mean_cr1_neg_reject_frac": float(np.mean([r["cr1_raw_p_lt_005_neg_frac"] for r in sub])),
        }

    part_b = {
        "protocol": {
            "n_corpora": len(pools_7),
            "n_cells": len(rows_b),
            "n_splits_per_corpus": PART_B_SPLITS,
            "n_val_items": E124.PRIMARY_N_VAL_ITEMS,
            "exp124_read_only": True,
            "cash_spend_usd": 0.0,
        },
        "aggregate_14_cells": _summ_b(None),
        "aggregate_spearman_7": _summ_b("spearman"),
        "aggregate_pearson_7": _summ_b("pearson"),
        "per_cell": rows_b,
    }

    summary = {
        "experiment": EXP129_DIR.name,
        "part_a_symmetric_2p_shootout": part_a,
        "part_b_unconditional_cr1_variance_decomp": part_b,
    }
    (RESULTS_DIR / "exp129_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    # Write Part A CSV
    csv_a = []
    for r in pool_rows_a:
        for n_b in BUDGETS:
            nb = str(n_b)
            row = {
                "pool": r["pool"],
                "family": r["family"],
                "is_dedup_11": r["is_dedup_11"],
                "is_primary_7": r["is_primary_7"],
                "n_budget": n_b,
                "tie_rate_pr_eq_sp": round(r["by_budget"][nb]["tie_rate_pr_eq_sp"], 4),
                "tie_rate_pr_eq_pe": round(r["by_budget"][nb]["tie_rate_pr_eq_pe"], 4),
            }
            for m in METHODS:
                row[f"skill_{m}"] = round(r["by_budget"][nb]["skills"][m]["mean"], 4)
            for k, d in r["by_budget"][nb]["diffs"].items():
                row[f"diff_{k}"] = round(d["mean"], 4)
                row[f"ci_lo_{k}"] = round(d["lo"], 4)
                row[f"ci_hi_{k}"] = round(d["hi"], 4)
            csv_a.append(row)
    with open(RESULTS_DIR / "exp129a_per_pool.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(csv_a[0].keys()))
        w.writeheader()
        w.writerows(csv_a)

    # Write Part B CSV
    with open(RESULTS_DIR / "exp129b_variance_decomp.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows_b[0].keys()))
        w.writeheader()
        w.writerows(rows_b)

    print("=== EXP 129A: SYMMETRIC 2P SHOOTOUT (all_12) ===")
    for n_b in BUDGETS:
        nb = str(n_b)
        s = part_a["all_12"][nb]["skills"]
        d = part_a["all_12"][nb]["diffs"]
        print(
            f"n={n_b:3d} | PrAsIs={s['top1_proper_asis']['mean']:6.2f} Shrink={s['simplex_j_shrink_asis']['mean']:6.2f} "
            f"Pr+1p={s['proper_insample_1p']['mean']:6.2f} Sp+1p={s['spearman_insample_1p']['mean']:6.2f} | "
            f"Pr+2p={s['proper_insample_2p']['mean']:6.2f} Shr+2p={s['simplex_j_shrink_2p']['mean']:6.2f} "
            f"Sp+2p={s['spearman_insample_2p']['mean']:6.2f} Pe+2p={s['pearson_insample_2p']['mean']:6.2f} | "
            f"Pr2p-Sp2p={d['proper_insample_2p_minus_spearman_insample_2p']['mean']:+.2f} "
            f"(CI>0:{d['proper_insample_2p_minus_spearman_insample_2p']['ci_gt0_pools']},CI<0:{d['proper_insample_2p_minus_spearman_insample_2p']['ci_lt0_pools']}) | "
            f"Shr2p-Sp2p={d['simplex_j_shrink_2p_minus_spearman_insample_2p']['mean']:+.2f} "
            f"(CI>0:{d['simplex_j_shrink_2p_minus_spearman_insample_2p']['ci_gt0_pools']},CI<0:{d['simplex_j_shrink_2p_minus_spearman_insample_2p']['ci_lt0_pools']})"
        )

    print("\n=== EXP 129A: SYMMETRIC 2P SHOOTOUT (primary_7) ===")
    for n_b in BUDGETS:
        nb = str(n_b)
        s = part_a["primary_7"][nb]["skills"]
        d = part_a["primary_7"][nb]["diffs"]
        print(
            f"n={n_b:3d} | Pr+2p={s['proper_insample_2p']['mean']:6.2f} Shr+2p={s['simplex_j_shrink_2p']['mean']:6.2f} "
            f"Sp+2p={s['spearman_insample_2p']['mean']:6.2f} Pe+2p={s['pearson_insample_2p']['mean']:6.2f} | "
            f"Pr2p-Sp2p={d['proper_insample_2p_minus_spearman_insample_2p']['mean']:+.2f} "
            f"(CI<0:{d['proper_insample_2p_minus_spearman_insample_2p']['ci_lt0_pools']}) | "
            f"Shr2p-Sp2p={d['simplex_j_shrink_2p_minus_spearman_insample_2p']['mean']:+.2f} "
            f"(CI<0:{d['simplex_j_shrink_2p_minus_spearman_insample_2p']['ci_lt0_pools']})"
        )

    print("\n=== EXP 129B: 200-SPLIT VS FIXED-SPLIT CR1 VARIANCE DECOMPOSITION ===")
    for r in rows_b:
        print(
            f"{r['pool']:24s} {r['comparator']:8s} | mean200={r['uncond_mean_sp']:+6.2f} "
            f"[{r['single_split_p025_sp']:+6.2f},{r['single_split_p975_sp']:+6.2f}] "
            f"tie={100*r['tie_frac']:4.1f}% | sd_tot={r['sd_total_single_split']:5.2f} "
            f"rms_cr1={r['rms_se_cr1_within']:5.2f} share={100*r['between_share_of_total']:5.1f}% | "
            f"p<.05(+/-)={100*r['cr1_raw_p_lt_005_pos_frac']:4.1f}%/{100*r['cr1_raw_p_lt_005_neg_frac']:3.1f}% | "
            f"e124={r['exp124_single_split_sp']:+6.2f} (p{r['exp124_percentile_in_200']:4.1f})"
        )
    agg = part_b["aggregate_14_cells"]
    print(
        f"AGG 14 cells: mean_between_share={100*agg['mean_between_share_of_total']:.1f}%, "
        f"median_between_share={100*agg['median_between_share_of_total']:.1f}%, "
        f"mean_sd_tot={agg['mean_sd_total_single_split']:.2f}, mean_rms_cr1={agg['mean_rms_se_cr1_within']:.2f}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
