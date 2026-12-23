#!/usr/bin/env python3
"""Exp 119B: Leak-Free Validation-Optimal Convex Proper Simplex Stacking across all 12 Git-tracked pools.

Compares:
  1. Top-1 Proper (min validation nRPS)
  2. Equal-Top2 Proper (0.5 q_j1 + 0.5 q_j2; Exp 118 baseline)
  3. Closed-Form Convex-Top2 Proper: w* q_j1 + (1-w*) q_j2 where w* = clip_[0,1](0.5 + (R_val(j2)-R_val(j1)) / (2 D_CDF_val(j1,j2)))
  4. Simplex-J Proper Stacking: argmin_{w in Delta^{J-1}} mean_val nRPS(sum_j w_j q_j, y)
  5. Top-1 Spearman, Top-1 Pearson, and ReLU-Spearman-Weighted Simplex Ensemble.
"""
from __future__ import annotations

import json
import math
import os
import sys
import zlib
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

EXP119_DIR = Path(__file__).resolve().parents[1]
REPO = EXP119_DIR.parents[1]
RESULTS_DIR = EXP119_DIR / "results"

EXP116_SCRIPTS = REPO / "experiments/116_prospective_validation_only_pool_diagnostic_and_lodfo_prediction_start_22Dec2026/scripts"
EXP118_SCRIPTS = REPO / "experiments/118_paired_tier_transition_budget_curve_and_top2_proper_ensemble_start_23Dec2026/scripts"
sys.path.insert(0, str(EXP116_SCRIPTS))
sys.path.insert(0, str(EXP118_SCRIPTS))
import run_exp116_prospective_diagnostic as E116  # noqa: E402
import run_exp118 as E118  # noqa: E402


def tvd_vec(q: np.ndarray, h: np.ndarray) -> np.ndarray:
    return 0.5 * np.sum(np.abs(q - h), axis=-1)


def solve_simplex_rps(Q_val: np.ndarray, h_val_oh: np.ndarray) -> np.ndarray:
    """Solve min_{w in Delta^{J-1}} mean_i nRPS(sum_j w_j Q_val[j, i], h_val_oh[i]) via exact QP over simplex."""
    J, n, K = Q_val.shape
    # F_q has shape (J, n, K-1), F_h has shape (n, K-1)
    Fq = np.cumsum(Q_val, axis=-1)[..., :-1].reshape(J, -1)  # (J, M)
    Fh = np.cumsum(h_val_oh, axis=-1)[..., :-1].reshape(-1)  # (M,)
    M = float(Fq.shape[1])
    # Quadratic objective: (1/M) || Fq^T w - Fh ||^2 = w^T A w - 2 b^T w + const
    A = (Fq @ Fq.T) / M
    b = (Fq @ Fh) / M

    def obj(w: np.ndarray) -> float:
        return float(w @ (A @ w) - 2.0 * (b @ w))

    def grad(w: np.ndarray) -> np.ndarray:
        return 2.0 * (A @ w - b)

    # Initialize at best single judge
    diag_risks = np.diag(A) - 2.0 * b
    w0 = np.zeros(J, dtype=np.float64)
    w0[int(np.argmin(diag_risks))] = 1.0

    res = minimize(
        obj,
        w0,
        jac=grad,
        method="SLSQP",
        bounds=[(0.0, 1.0)] * J,
        constraints={"type": "eq", "fun": lambda w: float(np.sum(w) - 1.0), "jac": lambda w: np.ones(J)},
        options={"ftol": 1e-10, "maxiter": 200},
    )
    w = np.clip(res.x if res.success else w0, 0.0, 1.0)
    s = float(np.sum(w))
    return w / s if s > 0 else w0


def closed_form_convex_top2_weight(
    Q_val: np.ndarray, r_val: np.ndarray, j1: int, j2: int
) -> float:
    """Exact closed-form validation weight w* in [0, 1] from Theorem ordinalRPS_ambiguity_decomp."""
    f1 = np.cumsum(Q_val[j1], axis=-1)[..., :-1]
    f2 = np.cumsum(Q_val[j2], axis=-1)[..., :-1]
    d12 = float(np.mean((f1 - f2) ** 2))
    if d12 <= 1e-12:
        return 1.0
    w_star = 0.5 + (float(r_val[j2]) - float(r_val[j1])) / (2.0 * d12)
    return float(np.clip(w_star, 0.0, 1.0))


METRICS = [
    "convex2_vs_top1_pr",
    "convex2_vs_equal2_pr",
    "convex2_vs_top1_sp",
    "convex2_vs_top1_pe",
    "simplex_vs_top1_pr",
    "simplex_vs_equal2_pr",
    "simplex_vs_top1_sp",
    "simplex_vs_top1_pe",
    "simplex_vs_corr_ens",
    "equal2_vs_top1_pr",
    "convex2_vs_top1_pr_tvd",
    "simplex_vs_top1_sp_tvd",
]


def _eval_one_pool(args: tuple[dict, int, int, int]) -> dict:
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

    seed = 202611900 + (zlib.crc32(ds["name"].encode("utf-8")) % 10000)
    rng = np.random.default_rng(seed)

    # Precompute CDFs for fast exact test evaluation of any simplex combination w
    Fq_all = np.cumsum(Q, axis=-1)[..., :-1]  # (J, N, K-1)
    Fh_all = np.cumsum(H, axis=-1)[..., :-1]  # (N, K-1)
    rps_single = np.stack([E116.rps_vec(Q[j], H) for j in range(J)], axis=0)  # (J, N)
    tvd_single = np.stack([tvd_vec(Q[j], H) for j in range(J)], axis=0)  # (J, N)

    def eval_mix_rps(w: np.ndarray, idx: np.ndarray) -> float:
        # w shape (J,)
        fmix = np.tensordot(w, Fq_all[:, idx, :], axes=([0], [0]))  # (n_test, K-1)
        fh = Fh_all[idx]
        return float(np.mean(fmix * fmix - 2.0 * fmix * fh + fh))

    def eval_mix_tvd(w: np.ndarray, idx: np.ndarray) -> float:
        qmix = np.tensordot(w, Q[:, idx, :], axes=([0], [0]))
        return float(np.mean(tvd_vec(qmix, H[idx])))

    rep_vals = {m: [] for m in METRICS}
    w1_conv_list = []
    wmax_simp_list = []

    for _ in range(reps):
        draw_cl = rng.choice(uniq_cl, size=len(uniq_cl), replace=True)
        mult = defaultdict(int)
        for c in draw_cl:
            mult[c] += 1
        u_draw = sorted(mult.keys())

        sp_vals = {m: [] for m in METRICS}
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

            Q_v = Q[:, vi, :]
            r_val = np.array([float(np.mean(E116.rps_vec(Q_v[j], h_val_oh))) for j in range(J)])
            sp_val = np.array([E116.spearman_1d(mu_Q[j, vi], y_f) for j in range(J)])
            pe_val = np.array([E116.pearson_1d(mu_Q[j, vi], y_f) for j in range(J)])

            pr1, pr2 = E118.pick_top2(-r_val, rng)
            sp1 = E116.pick_max(sp_val, rng)
            pe1 = E116.pick_max(pe_val, rng)

            # 1. Closed-form Convex-Top2
            w_star = closed_form_convex_top2_weight(Q_v, r_val, pr1, pr2)
            w1_conv_list.append(w_star)
            w_conv2 = np.zeros(J, dtype=np.float64)
            w_conv2[pr1] = w_star
            w_conv2[pr2] += 1.0 - w_star

            # 2. Equal-Top2
            w_eq2 = np.zeros(J, dtype=np.float64)
            w_eq2[pr1] = 0.5
            w_eq2[pr2] += 0.5

            # 3. Simplex-J Proper Stacking
            w_simp = solve_simplex_rps(Q_v, h_val_oh)
            wmax_simp_list.append(float(np.max(w_simp)))

            # 4. ReLU-Spearman-Weighted Ensemble
            sp_pos = np.where(np.isfinite(sp_val), np.maximum(sp_val, 0.0), 0.0)
            w_corr = sp_pos / sp_pos.sum() if sp_pos.sum() > 0 else np.ones(J) / float(J)

            base_p = E116.floor_renorm(H[val_pool].mean(axis=0))
            base_test_rps = float(np.mean(E116.rps_vec(np.broadcast_to(base_p, H[test_idx].shape), H[test_idx])))
            test_r = rps_single[:, test_idx].mean(axis=1)
            test_t = tvd_single[:, test_idx].mean(axis=1)

            r_pr1, r_sp1, r_pe1 = float(test_r[pr1]), float(test_r[sp1]), float(test_r[pe1])
            r_eq2 = eval_mix_rps(w_eq2, test_idx)
            r_c2 = eval_mix_rps(w_conv2, test_idx)
            r_simp = eval_mix_rps(w_simp, test_idx)
            r_cens = eval_mix_rps(w_corr, test_idx)

            t_pr1, t_sp1 = float(test_t[pr1]), float(test_t[sp1])
            t_c2 = eval_mix_tvd(w_conv2, test_idx)
            t_simp = eval_mix_tvd(w_simp, test_idx)

            sp_vals["convex2_vs_top1_pr"].append(100.0 * (r_pr1 - r_c2) / base_test_rps)
            sp_vals["convex2_vs_equal2_pr"].append(100.0 * (r_eq2 - r_c2) / base_test_rps)
            sp_vals["convex2_vs_top1_sp"].append(100.0 * (r_sp1 - r_c2) / base_test_rps)
            sp_vals["convex2_vs_top1_pe"].append(100.0 * (r_pe1 - r_c2) / base_test_rps)
            sp_vals["simplex_vs_top1_pr"].append(100.0 * (r_pr1 - r_simp) / base_test_rps)
            sp_vals["simplex_vs_equal2_pr"].append(100.0 * (r_eq2 - r_simp) / base_test_rps)
            sp_vals["simplex_vs_top1_sp"].append(100.0 * (r_sp1 - r_simp) / base_test_rps)
            sp_vals["simplex_vs_top1_pe"].append(100.0 * (r_pe1 - r_simp) / base_test_rps)
            sp_vals["simplex_vs_corr_ens"].append(100.0 * (r_cens - r_simp) / base_test_rps)
            sp_vals["equal2_vs_top1_pr"].append(100.0 * (r_pr1 - r_eq2) / base_test_rps)
            sp_vals["convex2_vs_top1_pr_tvd"].append(100.0 * (t_pr1 - t_c2))
            sp_vals["simplex_vs_top1_sp_tvd"].append(100.0 * (t_sp1 - t_simp))

        if sp_vals["convex2_vs_top1_pr"]:
            for m in METRICS:
                rep_vals[m].append(float(np.mean(sp_vals[m])))

    row = {
        "pool": ds["name"],
        "family": ds["family"],
        "pool_type": ds["pool_type"],
        "K": K,
        "J": J,
        "N": N,
        "mean_w1_convex2": float(np.mean(w1_conv_list)),
        "mean_wmax_simplex": float(np.mean(wmax_simp_list)),
    }
    for m in METRICS:
        row[m] = E118._summ_reps(rep_vals[m])
    return row


def run_stacking(pools: list[dict], n_budget: int = 100, reps: int = 80, splits: int = 5) -> dict:
    tasks = [(ds, n_budget, reps, splits) for ds in pools]
    if len(pools) > 2:
        with ProcessPoolExecutor(max_workers=min(8, os.cpu_count() or 1)) as ex:
            per_pool = list(ex.map(_eval_one_pool, tasks))
    else:
        per_pool = [_eval_one_pool(t) for t in tasks]

    summary = {}
    for m in METRICS:
        means = [r[m]["mean"] for r in per_pool]
        fr = [r[m]["mean"] for r in per_pool if r["pool_type"] == "frontier"]
        ow = [r[m]["mean"] for r in per_pool if r["pool_type"] == "open_weight"]
        dm = [r[m]["mean"] for r in per_pool if r["pool_type"] == "dominant_mixed"]
        summary[m] = {
            "n_pools": len(per_pool),
            "all_mean": float(np.mean(means)),
            "all_median": float(np.median(means)),
            "all_min": float(np.min(means)),
            "all_max": float(np.max(means)),
            "all_n_pos": int(sum(1 for x in means if x > 0.0)),
            "all_n_ci_above_0": int(sum(1 for r in per_pool if r[m]["lo"] > 0.0)),
            "all_n_ci_below_0": int(sum(1 for r in per_pool if r[m]["hi"] < 0.0)),
            "frontier_mean": float(np.mean(fr)) if fr else math.nan,
            "ow_mean": float(np.mean(ow)) if ow else math.nan,
            "dom_mean": float(np.mean(dm)) if dm else math.nan,
        }

    weights_by_regime = {}
    for pt in ("frontier", "open_weight", "dominant_mixed"):
        sub = [r for r in per_pool if r["pool_type"] == pt]
        if sub:
            weights_by_regime[pt] = {
                "mean_w1_convex2": float(np.mean([r["mean_w1_convex2"] for r in sub])),
                "mean_wmax_simplex": float(np.mean([r["mean_wmax_simplex"] for r in sub])),
            }

    return {
        "experiment": "119b_leak_free_convex_proper_simplex_stacking",
        "n_pools": len(per_pool),
        "n_families": len({r["family"] for r in per_pool}),
        "n_budget": n_budget,
        "reps": reps,
        "splits": splits,
        "weights_by_regime": weights_by_regime,
        "summary": summary,
        "per_pool": per_pool,
    }


def main() -> int:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    pools = E118.load_all_local_pools_with_117()
    res = run_stacking(pools)
    out_p = RESULTS_DIR / "exp119b_stacking_results.json"
    out_p.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")

    print("=== EXP 119B: Convex Proper Simplex Stacking (n=100, 12 pools, 80x5 splits) ===")
    print("Weights by regime:", json.dumps(res["weights_by_regime"], indent=2))
    for m, s in res["summary"].items():
        print(
            f"{m:24s}: mean={s['all_mean']:+6.2f}, med={s['all_median']:+6.2f}, "
            f"pos={s['all_n_pos']:2d}/12, CI>0={s['all_n_ci_above_0']:2d}, CI<0={s['all_n_ci_below_0']:2d} | "
            f"Fr={s['frontier_mean']:+6.2f}, OW={s['ow_mean']:+6.2f}, Dom={s['dom_mean']:+6.2f}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
