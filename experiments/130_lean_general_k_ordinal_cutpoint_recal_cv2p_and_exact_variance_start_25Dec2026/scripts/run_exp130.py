#!/usr/bin/env python3
"""Exp 130B-C: Cross-Validated 2p Proper Selection (K=2 vs K>=3) & Exact Law-of-Total-Variance Decomposition.

Part B (Exp 130B):
  Across all 12 Git-tracked non-refuted pools (80x5 cluster-disjoint outer/inner splits,
  strictly matched total single-rating validation budgets n in {25, 50, 100, 200}), compares
  3-fold cross-validated 2p proper selection (`cv3_proper_2p`, the Section 3 Selector B
  instantiated with 2p cumulative-logit recalibration) against `proper_insample_2p` (Pr+2p),
  `simplex_j_shrink_2p` (Shrink+2p), `spearman_insample_2p` (Sp+2p), `pearson_insample_2p`
  (Pe+2p), `top1_proper_asis`, and `top1_spearman_asis`, stratified by:
    - all_12 (12 pools)
    - dedup_11 (11 pools, excluding Exp 112 HelpSteer2 F5)
    - primary_7 (7 primary pools)
    - ordinal_k_ge_3 (11 pools with K >= 3)
    - primary_6_k_ge_3 (6 primary pools with K >= 3)
    - binary_k2 (1 binary pool: exp113a_frank_f6, K = 2)

Part C (Exp 130C):
  Exact non-subtracted law-of-total-variance (LTV) decomposition across the exact same R=200
  cluster-disjoint splits and seeds of Exp 124's 7 primary corpora as Exp 129B (strictly
  read-only import of experiments/124_*; never modifies any file in experiments/124_*).
  On every split r, computes:
    - single-vote realization delta_r (skill points) and delta_nrps_r (raw nRPS),
    - exact conditional expectation mu_r = E[delta | S_r] and mu_nrps_r = E[delta_nrps | S_r]
      using the exact test item histograms H_{T_r},
    - exact conditional test-vote variance v_vote_nrps_r = Var(delta_nrps | S_r),
    - within-split cluster-robust CR1 variance v_cr1_r (matching Exp 129B).
  Reports exact non-subtracted between-split share Var(mu_r) / Var(delta_r) in both skill-point
  and raw-nRPS units alongside Exp 129B's CR1-subtracted share.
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
from scipy.optimize import minimize

EXP130_DIR = Path(__file__).resolve().parents[1]
REPO = EXP130_DIR.parents[1]
RESULTS_DIR = EXP130_DIR / "results"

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

BUDGETS = (25, 50, 100, 200)
METHODS = (
    "cv3_proper_2p",
    "proper_insample_2p",
    "simplex_j_shrink_2p",
    "spearman_insample_2p",
    "pearson_insample_2p",
    "top1_proper_asis",
    "top1_spearman_asis",
)
PAIR_KEYS = [
    ("cv3_proper_2p", "spearman_insample_2p"),
    ("cv3_proper_2p", "pearson_insample_2p"),
    ("cv3_proper_2p", "proper_insample_2p"),
    ("cv3_proper_2p", "simplex_j_shrink_2p"),
    ("proper_insample_2p", "spearman_insample_2p"),
    ("simplex_j_shrink_2p", "spearman_insample_2p"),
    ("simplex_j_shrink_2p", "pearson_insample_2p"),
]

PART_C_SPLITS = 200


def _fit_cumlogit_2p_from_z(z: np.ndarray, g: np.ndarray, lam: float = 1e-4) -> tuple[float, float]:
    """Exact match to E127.fit_cumlogit_2p using precomputed CDF logits z and indicators g."""
    denom = float(z.size)

    def obj_grad(theta: np.ndarray) -> tuple[float, np.ndarray]:
        a = float(theta[0])
        d = float(theta[1])
        p = E127._sigmoid(a * z + d)
        err = p - g
        dp = 2.0 * err * p * (1.0 - p) / denom
        loss = float(np.sum(err * err)) / denom + 0.5 * lam * ((a - 1.0) ** 2 + d * d)
        ga = float(np.sum(dp * z)) + lam * (a - 1.0)
        gd = float(np.sum(dp)) + lam * d
        return loss, np.array([ga, gd], dtype=np.float64)

    res = minimize(
        obj_grad,
        np.array([1.0, 0.0], dtype=np.float64),
        jac=True,
        method="L-BFGS-B",
        bounds=[(0.1, 10.0), (-6.0, 6.0)],
    )
    return float(res.x[0]), float(res.x[1])


def _cv3_oof_rps_2p(z_j: np.ndarray, g_v: np.ndarray, n_folds: int = 3) -> float:
    """3-fold out-of-fold validation nRPS for 2p cumulative-logit recalibration."""
    n = z_j.shape[0]
    fold_ids = np.arange(n) % n_folds
    oof_sq_err = 0.0
    for f in range(n_folds):
        tr = fold_ids != f
        va = ~tr
        a_f, d_f = _fit_cumlogit_2p_from_z(z_j[tr], g_v[tr])
        p_va = E127._sigmoid(a_f * z_j[va] + d_f)
        if p_va.shape[-1] > 1:
            p_va = np.maximum.accumulate(p_va, axis=-1)
        oof_sq_err += float(np.sum((p_va - g_v[va]) ** 2))
    return oof_sq_err / float(z_j.size)


def _eval_one_pool_part_b(args: tuple[dict, int, int]) -> dict:
    ds, reps, splits = args
    Q, H, K = ds["Q"], ds["H"], ds["K"]
    J, N, _ = Q.shape
    vals = np.arange(K, dtype=np.float64)
    cuts = np.arange(K - 1, dtype=np.int64)[None, :]
    mu_Q = np.einsum("jnk,k->jn", Q, vals)
    Z_all = E127._cdf_logits(Q)  # (J, N, K-1)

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
    rep_cv_diff_pr = {n: [] for n in BUDGETS}

    for _ in range(reps):
        draw_cl = rng.choice(uniq_cl, size=len(uniq_cl), replace=True)
        mult = defaultdict(int)
        for c in draw_cl:
            mult[c] += 1
        u_draw = sorted(mult.keys())

        sp_skill = {n: {m: [] for m in METHODS} for n in BUDGETS}
        sp_diff = {n: {f"{a}_minus_{b}": [] for a, b in PAIR_KEYS} for n in BUDGETS}
        sp_cv_diff_pr = {n: [] for n in BUDGETS}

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

                # 3-fold CV 2p proper selection over all J judges
                cv_r = np.array([_cv3_oof_rps_2p(Z_v[j], g_v, n_folds=3) for j in range(J)])
                j_cv = E116.pick_max(-cv_r, rng)
                sp_cv_diff_pr[n_b].append(float(j_cv != j_pr))

                # Evaluate deployed forecasters (cache 2p fits per judge index)
                fit_cache: dict[int, float] = {}

                def _risk_2p_judge(j_idx: int) -> float:
                    if j_idx not in fit_cache:
                        a_j, d_j = _fit_cumlogit_2p_from_z(Z_v[j_idx], g_v)
                        fit_cache[j_idx] = float(
                            np.mean(E116.rps_vec(E127.apply_cumlogit(Q_t[j_idx], a_j, d_j), H_t))
                        )
                    return fit_cache[j_idx]

                risk_pr = float(np.mean(rps_all[j_pr, test_idx]))
                risk_sp = float(np.mean(rps_all[j_sp, test_idx]))
                risk_cv2 = _risk_2p_judge(j_cv)
                risk_pr2 = _risk_2p_judge(j_pr)
                risk_sp2 = _risk_2p_judge(j_sp)
                risk_pe2 = _risk_2p_judge(j_pe)

                # Simplex-J-Shrink + 2p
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
                    "cv3_proper_2p": risk_cv2,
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
                for a, b in PAIR_KEYS:
                    sp_diff[n_b][f"{a}_minus_{b}"].append(skills[a] - skills[b])

        for n_b in BUDGETS:
            if sp_skill[n_b]["cv3_proper_2p"]:
                for m in METHODS:
                    rep_skill[n_b][m].append(float(np.mean(sp_skill[n_b][m])))
                for a, b in PAIR_KEYS:
                    k = f"{a}_minus_{b}"
                    rep_diff[n_b][k].append(float(np.mean(sp_diff[n_b][k])))
                rep_cv_diff_pr[n_b].append(float(np.mean(sp_cv_diff_pr[n_b])))

    return {
        "pool": ds["name"],
        "family": ds["family"],
        "pool_type": ds["pool_type"],
        "is_primary_7": ds["name"] in PRIMARY_7_NAMES,
        "is_dedup_11": ds["name"] not in DEDUP_11_EXCLUDE,
        "is_binary_k2": int(K) == 2,
        "K": int(K),
        "J": int(J),
        "N": int(N),
        "by_budget": {
            str(n_b): {
                "skills": {m: E118._summ_reps(rep_skill[n_b][m]) for m in METHODS},
                "diffs": {k: E118._summ_reps(rep_diff[n_b][k]) for k in rep_diff[n_b]},
                "cv3_differs_from_pr_rate": float(np.mean(rep_cv_diff_pr[n_b])),
            }
            for n_b in BUDGETS
        },
    }


def _agg_subset_part_b(rows: list[dict], budgets: tuple[int, ...]) -> dict:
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
            "mean_cv3_differs_from_pr_rate": float(
                np.mean([r["by_budget"][nb]["cv3_differs_from_pr_rate"] for r in rows])
            ),
        }
    return out


def _expected_nrps_vec(q_sub: np.ndarray, h_sub: np.ndarray) -> np.ndarray:
    """Exact E_{Y ~ h_i}[nRPS(q_i, Y)] for each item i."""
    fq = np.cumsum(q_sub, axis=-1)[..., :-1]
    fh = np.cumsum(h_sub, axis=-1)[..., :-1]
    return np.mean((fq - fh) ** 2 + fh * (1.0 - fh), axis=-1)


def _exact_vote_var_of_mean_diff(q_comp: np.ndarray, q_pr: np.ndarray, h_sub: np.ndarray) -> float:
    """Exact Var(mean_i (nRPS(q_comp_i, Y_i) - nRPS(q_pr_i, Y_i)) | S_r) under Y_i ~ h_i indep."""
    n_t, k = h_sub.shape
    cuts = np.arange(k - 1, dtype=np.int64)[None, :]
    ys = np.arange(k, dtype=np.int64)[:, None]
    ind = (ys <= cuts).astype(np.float64)  # (k, k-1)
    fc = np.cumsum(q_comp, axis=-1)[..., :-1]  # (n_t, k-1)
    fp = np.cumsum(q_pr, axis=-1)[..., :-1]  # (n_t, k-1)
    # d_i(y) = mean_c [(fc_ic - ind_yc)^2 - (fp_ic - ind_yc)^2]
    diff_y = np.mean((fc[:, None, :] - ind[None, :, :]) ** 2 - (fp[:, None, :] - ind[None, :, :]) ** 2, axis=-1)
    mean_i = np.sum(h_sub * diff_y, axis=-1)
    var_i = np.sum(h_sub * ((diff_y - mean_i[:, None]) ** 2), axis=-1)
    return float(np.sum(var_i) / (n_t * n_t))


def _eval_one_pool_part_c(args: tuple[dict, int]) -> list[dict]:
    pool, n_splits = args
    context = E124.prepare_pool(pool)
    name = context["name"]
    k = context["K"]
    h = context["H"]
    q = context["Q"]
    clusters = context["clusters"]

    # Exact same seed as Exp 129B for apples-to-apples comparison
    base_seed = 202612290 + (zlib.crc32(name.encode("utf-8")) % 100000)
    rng = np.random.default_rng(base_seed)

    delta_sp_obs = {comp: [] for comp in E124.COMPARATORS}
    mu_sp_exact = {comp: [] for comp in E124.COMPARATORS}
    delta_nrps_obs = {comp: [] for comp in E124.COMPARATORS}
    mu_nrps_exact = {comp: [] for comp in E124.COMPARATORS}
    var_vote_nrps = {comp: [] for comp in E124.COMPARATORS}
    var_cr1_sp = {comp: [] for comp in E124.COMPARATORS}
    var_cr1_nrps = {comp: [] for comp in E124.COMPARATORS}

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
        h_t = h[test_indices]
        base_rows = np.broadcast_to(base, (len(test_indices), k))
        base_nrps_obs = float(np.mean(E124.sample_rps(base_rows, y_test)))
        base_nrps_exp = float(np.mean(_expected_nrps_vec(base_rows, h_t)))
        test_clusters = clusters[test_indices]

        j_pr = selected["proper"]
        q_pr_t = q[j_pr, test_indices, :]
        r_pr_obs = E124.sample_rps(q_pr_t, y_test)
        r_pr_exp = _expected_nrps_vec(q_pr_t, h_t)

        for comp in E124.COMPARATORS:
            j_comp = selected[comp]
            if j_comp == j_pr:
                delta_sp_obs[comp].append(0.0)
                mu_sp_exact[comp].append(0.0)
                delta_nrps_obs[comp].append(0.0)
                mu_nrps_exact[comp].append(0.0)
                var_vote_nrps[comp].append(0.0)
                var_cr1_sp[comp].append(0.0)
                var_cr1_nrps[comp].append(0.0)
                continue

            q_comp_t = q[j_comp, test_indices, :]
            r_comp_obs = E124.sample_rps(q_comp_t, y_test)
            r_comp_exp = _expected_nrps_vec(q_comp_t, h_t)

            d_obs = r_comp_obs - r_pr_obs
            d_exp = r_comp_exp - r_pr_exp
            tt = E124.cluster_robust_t_test(d_obs, test_clusters)

            scale_obs = 100.0 / base_nrps_obs
            scale_exp = 100.0 / base_nrps_exp

            mean_d_obs = float(np.mean(d_obs))
            mean_d_exp = float(np.mean(d_exp))
            v_cr1_raw = float(tt["var"]) if (tt["var"] is not None and math.isfinite(tt["var"]) and tt["var"] > 0.0) else 0.0

            delta_sp_obs[comp].append(mean_d_obs * scale_obs)
            mu_sp_exact[comp].append(mean_d_exp * scale_exp)
            delta_nrps_obs[comp].append(mean_d_obs)
            mu_nrps_exact[comp].append(mean_d_exp)
            var_vote_nrps[comp].append(_exact_vote_var_of_mean_diff(q_comp_t, q_pr_t, h_t))
            var_cr1_sp[comp].append(v_cr1_raw * (scale_obs ** 2))
            var_cr1_nrps[comp].append(v_cr1_raw)

    rows = []
    for comp in E124.COMPARATORS:
        d_sp = np.asarray(delta_sp_obs[comp], dtype=np.float64)
        m_sp = np.asarray(mu_sp_exact[comp], dtype=np.float64)
        d_nr = np.asarray(delta_nrps_obs[comp], dtype=np.float64)
        m_nr = np.asarray(mu_nrps_exact[comp], dtype=np.float64)
        v_vt = np.asarray(var_vote_nrps[comp], dtype=np.float64)
        v_c1_sp = np.asarray(var_cr1_sp[comp], dtype=np.float64)
        v_c1_nr = np.asarray(var_cr1_nrps[comp], dtype=np.float64)

        var_tot_sp = float(np.var(d_sp, ddof=1))
        var_mu_sp = float(np.var(m_sp, ddof=1))
        var_resid_sp = float(np.var(d_sp - m_sp, ddof=1))
        exact_share_sp = float(var_mu_sp / (var_mu_sp + var_resid_sp)) if (var_mu_sp + var_resid_sp) > 0.0 else 0.0
        direct_ratio_sp = float(var_mu_sp / var_tot_sp) if var_tot_sp > 0.0 else 0.0

        var_tot_nr = float(np.var(d_nr, ddof=1))
        var_mu_nr = float(np.var(m_nr, ddof=1))
        mean_vote_var_nr = float(np.mean(v_vt))
        exact_ltv_share_nr = (
            float(var_mu_nr / (var_mu_nr + mean_vote_var_nr)) if (var_mu_nr + mean_vote_var_nr) > 0.0 else 0.0
        )
        cr1_sub_share_sp = float(max(0.0, var_tot_sp - float(np.mean(v_c1_sp))) / var_tot_sp) if var_tot_sp > 0.0 else 0.0
        cr1_sub_share_nr = float(max(0.0, var_tot_nr - float(np.mean(v_c1_nr))) / var_tot_nr) if var_tot_nr > 0.0 else 0.0

        rows.append(
            {
                "pool": name,
                "comparator": comp,
                "n_splits": n_splits,
                "mean_delta_sp_obs": float(np.mean(d_sp)),
                "mean_mu_sp_exact": float(np.mean(m_sp)),
                "sd_total_sp": float(math.sqrt(var_tot_sp)),
                "sd_mu_sp_exact": float(math.sqrt(var_mu_sp)),
                "sd_resid_vote_sp": float(math.sqrt(var_resid_sp)),
                "exact_non_sub_share_sp": exact_share_sp,
                "direct_var_mu_over_var_tot_sp": direct_ratio_sp,
                "exact_ltv_share_nrps": exact_ltv_share_nr,
                "cr1_subtracted_share_sp_exp129b": cr1_sub_share_sp,
                "cr1_subtracted_share_nrps": cr1_sub_share_nr,
                "var_tot_nrps": var_tot_nr,
                "var_mu_nrps": var_mu_nr,
                "mean_exact_vote_var_nrps": mean_vote_var_nr,
                "mean_cr1_var_nrps": float(np.mean(v_c1_nr)),
            }
        )
    return rows


def main() -> int:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    workers = min(8, os.cpu_count() or 1)

    # --- Part B: 3-fold CV 2p proper selection, stratified by K=2 vs K>=3 ---
    pools_12 = E118.load_all_local_pools_with_117()
    reps, splits = 80, 5
    with ProcessPoolExecutor(max_workers=workers) as ex:
        pool_rows_b = list(ex.map(_eval_one_pool_part_b, [(p, reps, splits) for p in pools_12]))

    dedup_11 = [r for r in pool_rows_b if r["is_dedup_11"]]
    primary_7 = [r for r in pool_rows_b if r["is_primary_7"]]
    ordinal_k_ge_3 = [r for r in pool_rows_b if not r["is_binary_k2"]]
    primary_6_k_ge_3 = [r for r in pool_rows_b if r["is_primary_7"] and not r["is_binary_k2"]]
    binary_k2 = [r for r in pool_rows_b if r["is_binary_k2"]]

    part_b = {
        "protocol": {
            "n_pools_all_12": len(pool_rows_b),
            "n_pools_dedup_11": len(dedup_11),
            "n_pools_primary_7": len(primary_7),
            "n_pools_ordinal_k_ge_3": len(ordinal_k_ge_3),
            "n_pools_primary_6_k_ge_3": len(primary_6_k_ge_3),
            "n_pools_binary_k2": len(binary_k2),
            "budgets": list(BUDGETS),
            "methods": list(METHODS),
            "cv_folds": 3,
            "outer_reps": reps,
            "inner_splits": splits,
            "cash_spend_usd": 0.0,
        },
        "all_12": _agg_subset_part_b(pool_rows_b, BUDGETS),
        "dedup_11": _agg_subset_part_b(dedup_11, BUDGETS),
        "primary_7": _agg_subset_part_b(primary_7, BUDGETS),
        "ordinal_k_ge_3": _agg_subset_part_b(ordinal_k_ge_3, BUDGETS),
        "primary_6_k_ge_3": _agg_subset_part_b(primary_6_k_ge_3, BUDGETS),
        "binary_k2": _agg_subset_part_b(binary_k2, BUDGETS),
        "per_pool": pool_rows_b,
    }

    # --- Part C: Exact non-subtracted LTV variance decomposition ---
    pools_7 = E124_IO.load_primary_pools(REPO)
    with ProcessPoolExecutor(max_workers=workers) as ex:
        nested_c = list(ex.map(_eval_one_pool_part_c, [(p, PART_C_SPLITS) for p in pools_7]))
    rows_c = [row for grp in nested_c for row in grp]

    def _summ_c(comp_filter: str | None = None) -> dict:
        sub = [r for r in rows_c if comp_filter is None or r["comparator"] == comp_filter]
        return {
            "n_cells": len(sub),
            "mean_exact_non_sub_share_sp": float(np.mean([r["exact_non_sub_share_sp"] for r in sub])),
            "median_exact_non_sub_share_sp": float(np.median([r["exact_non_sub_share_sp"] for r in sub])),
            "mean_exact_ltv_share_nrps": float(np.mean([r["exact_ltv_share_nrps"] for r in sub])),
            "median_exact_ltv_share_nrps": float(np.median([r["exact_ltv_share_nrps"] for r in sub])),
            "mean_cr1_subtracted_share_sp_exp129b": float(
                np.mean([r["cr1_subtracted_share_sp_exp129b"] for r in sub])
            ),
            "median_cr1_subtracted_share_sp_exp129b": float(
                np.median([r["cr1_subtracted_share_sp_exp129b"] for r in sub])
            ),
            "min_exact_non_sub_share_sp": float(np.min([r["exact_non_sub_share_sp"] for r in sub])),
            "max_exact_non_sub_share_sp": float(np.max([r["exact_non_sub_share_sp"] for r in sub])),
        }

    part_c = {
        "protocol": {
            "n_corpora": len(pools_7),
            "n_cells": len(rows_c),
            "n_splits_per_corpus": PART_C_SPLITS,
            "n_val_items": E124.PRIMARY_N_VAL_ITEMS,
            "exp124_read_only": True,
            "cash_spend_usd": 0.0,
        },
        "aggregate_14_cells": _summ_c(None),
        "aggregate_spearman_7": _summ_c("spearman"),
        "aggregate_pearson_7": _summ_c("pearson"),
        "per_cell": rows_c,
    }

    summary = {
        "experiment": EXP130_DIR.name,
        "part_b_cv3_proper_2p_and_k_strat": part_b,
        "part_c_exact_ltv_variance_decomp": part_c,
    }
    (RESULTS_DIR / "exp130_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    # Write CSVs
    csv_b = []
    for r in pool_rows_b:
        for n_b in BUDGETS:
            nb = str(n_b)
            row = {
                "pool": r["pool"],
                "K": r["K"],
                "is_binary_k2": r["is_binary_k2"],
                "is_primary_7": r["is_primary_7"],
                "n_budget": n_b,
                "cv3_differs_from_pr_rate": round(r["by_budget"][nb]["cv3_differs_from_pr_rate"], 4),
            }
            for m in METHODS:
                row[f"skill_{m}"] = round(r["by_budget"][nb]["skills"][m]["mean"], 4)
            for k_d, d in r["by_budget"][nb]["diffs"].items():
                row[f"diff_{k_d}"] = round(d["mean"], 4)
                row[f"ci_lo_{k_d}"] = round(d["lo"], 4)
                row[f"ci_hi_{k_d}"] = round(d["hi"], 4)
            csv_b.append(row)
    with open(RESULTS_DIR / "exp130b_cv2p_per_pool.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(csv_b[0].keys()))
        w.writeheader()
        w.writerows(csv_b)

    with open(RESULTS_DIR / "exp130c_exact_variance_decomp.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows_c[0].keys()))
        w.writeheader()
        w.writerows(rows_c)

    print("=== EXP 130B: CV3-Pr+2p vs Pr+2p vs Shrink+2p vs Sp+2p vs Pe+2p ===")
    for label in ("all_12", "ordinal_k_ge_3", "primary_6_k_ge_3", "binary_k2"):
        print(f"\n--- {label} ---")
        for n_b in BUDGETS:
            nb = str(n_b)
            s = part_b[label][nb]["skills"]
            d = part_b[label][nb]["diffs"]
            print(
                f"n={n_b:3d} | CV3-2p={s['cv3_proper_2p']['mean']:6.2f} Pr+2p={s['proper_insample_2p']['mean']:6.2f} "
                f"Shr+2p={s['simplex_j_shrink_2p']['mean']:6.2f} Sp+2p={s['spearman_insample_2p']['mean']:6.2f} "
                f"Pe+2p={s['pearson_insample_2p']['mean']:6.2f} | "
                f"CV3-Sp2p={d['cv3_proper_2p_minus_spearman_insample_2p']['mean']:+.2f} "
                f"(CI>0:{d['cv3_proper_2p_minus_spearman_insample_2p']['ci_gt0_pools']},CI<0:{d['cv3_proper_2p_minus_spearman_insample_2p']['ci_lt0_pools']}) | "
                f"CV3-Pr2p={d['cv3_proper_2p_minus_proper_insample_2p']['mean']:+.2f}"
            )

    print("\n=== EXP 130C: EXACT NON-SUBTRACTED LTV VARIANCE DECOMPOSITION (14 CELLS) ===")
    for r in rows_c:
        print(
            f"{r['pool']:24s} {r['comparator']:8s} | exact_sp={100*r['exact_non_sub_share_sp']:5.1f}% "
            f"exact_nrps={100*r['exact_ltv_share_nrps']:5.1f}% cr1_sub={100*r['cr1_subtracted_share_sp_exp129b']:5.1f}% "
            f"| sd_tot={r['sd_total_sp']:5.2f} sd_mu={r['sd_mu_sp_exact']:5.2f} sd_vote={r['sd_resid_vote_sp']:4.2f}"
        )
    agg = part_c["aggregate_14_cells"]
    print(
        f"AGG 14 cells: exact_non_sub_sp={100*agg['mean_exact_non_sub_share_sp']:.1f}% "
        f"(med {100*agg['median_exact_non_sub_share_sp']:.1f}%), "
        f"exact_ltv_nrps={100*agg['mean_exact_ltv_share_nrps']:.1f}% "
        f"(med {100*agg['median_exact_ltv_share_nrps']:.1f}%), "
        f"cr1_sub_exp129b={100*agg['mean_cr1_subtracted_share_sp_exp129b']:.1f}%"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
