#!/usr/bin/env python3
"""Exp 127B: Matched-Budget End-to-End Validation Pipeline Shootout.

Across all 12 Git-tracked non-refuted pools (primary_7 and all_12; 80x5 cluster-disjoint
outer/inner splits) and strictly matched total single-rating validation budgets
n in {25, 50, 100, 200}, compares 7 end-to-end deployed forecasters using ONLY the same n
single human ratings:
  1. top1_proper_asis: select by nRPS on n ratings, deploy as-is
  2. simplex_j_shrink_asis: empirical-Bayes shrinkage proper stacking on n ratings, deploy as-is
  3. proper_insample_1p: select by nRPS on n ratings + 1p cumulative-logit shift on same n ratings
  4. spearman_insample_1p: select by Spearman on n ratings + 1p cumulative-logit shift on same n ratings
  5. spearman_splitval_1p: select by Spearman on floor(n/2) + 1p shift on remaining n - floor(n/2)
  6. spearman_insample_2p: select by Spearman on n ratings + monotone 2p cumulative-logit (temp, shift)
  7. top1_spearman_asis: select by Spearman on n ratings, deploy as-is (reference anchor)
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
from scipy.optimize import minimize

EXP127_DIR = Path(__file__).resolve().parents[1]
REPO = EXP127_DIR.parents[1]
RESULTS_DIR = EXP127_DIR / "results"

for sub in (
    "experiments/116_prospective_validation_only_pool_diagnostic_and_lodfo_prediction_start_22Dec2026/scripts",
    "experiments/118_paired_tier_transition_budget_curve_and_top2_proper_ensemble_start_23Dec2026/scripts",
    "experiments/119_lean_ordinal_ambiguity_j_judge_regret_and_convex_simplex_stacking_start_23Dec2026/scripts",
):
    sys.path.insert(0, str(REPO / sub))

import run_exp116_prospective_diagnostic as E116  # noqa: E402
import run_exp118 as E118  # noqa: E402
import run_exp119_convex_stacking as E119  # noqa: E402

PRIMARY_7_NAMES = {
    "exp94_humicroedit",
    "exp94_sbic_offensive",
    "exp94_dynasent_r1",
    "exp94_dynasent_r2",
    "exp112b_helpsteer2_f6",
    "exp113a_frank_f6",
    "exp117_helpsteer3_f6",
}

BUDGETS = (25, 50, 100, 200)
METHODS = (
    "top1_proper_asis",
    "simplex_j_shrink_asis",
    "proper_insample_1p",
    "spearman_insample_1p",
    "spearman_splitval_1p",
    "spearman_insample_2p",
    "top1_spearman_asis",
)


def _sigmoid(x: np.ndarray) -> np.ndarray:
    xc = np.clip(x, -30.0, 30.0)
    return 1.0 / (1.0 + np.exp(-xc))


def _cdf_logits(q: np.ndarray) -> np.ndarray:
    f = np.clip(np.cumsum(q, axis=-1)[..., :-1], 1e-6, 1.0 - 1e-6)
    return np.log(f / (1.0 - f))


def fit_cumlogit_1p(q_val: np.ndarray, y_val: np.ndarray, lam: float = 1e-4) -> float:
    """Fit 1-parameter cumulative-logit shift delta minimizing validation nRPS + ridge."""
    K = q_val.shape[-1]
    z = _cdf_logits(q_val)  # (n, K-1)
    cuts = np.arange(K - 1, dtype=np.int64)[None, :]
    g = (y_val[:, None] <= cuts).astype(np.float64)
    denom = float(z.size)

    def obj_grad(theta: np.ndarray) -> tuple[float, np.ndarray]:
        d = float(theta[0])
        p = _sigmoid(z + d)
        err = p - g
        loss = float(np.sum(err * err)) / denom + 0.5 * lam * d * d
        grad = 2.0 * float(np.sum(err * p * (1.0 - p))) / denom + lam * d
        return loss, np.array([grad], dtype=np.float64)

    res = minimize(obj_grad, np.zeros(1, dtype=np.float64), jac=True, method="L-BFGS-B", bounds=[(-6.0, 6.0)])
    return float(res.x[0])


def fit_cumlogit_2p(q_val: np.ndarray, y_val: np.ndarray, lam: float = 1e-4) -> tuple[float, float]:
    """Fit monotone 2-parameter cumulative-logit (a > 0, delta) minimizing validation nRPS + ridge."""
    K = q_val.shape[-1]
    z = _cdf_logits(q_val)
    cuts = np.arange(K - 1, dtype=np.int64)[None, :]
    g = (y_val[:, None] <= cuts).astype(np.float64)
    denom = float(z.size)

    def obj_grad(theta: np.ndarray) -> tuple[float, np.ndarray]:
        a = float(theta[0])
        d = float(theta[1])
        p = _sigmoid(a * z + d)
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


def apply_cumlogit(q: np.ndarray, a: float, d: float) -> np.ndarray:
    """Apply monotone cumulative-logit map and return floor-renormed category probabilities."""
    z = _cdf_logits(q)
    f = _sigmoid(a * z + d)
    # Enforce non-decreasing CDF numerically
    f = np.maximum.accumulate(f, axis=-1)
    p0 = f[..., :1]
    pm = np.diff(f, axis=-1) if f.shape[-1] > 1 else np.empty((*f.shape[:-1], 0), dtype=np.float64)
    pk = 1.0 - f[..., -1:]
    q_out = np.clip(np.concatenate([p0, pm, pk], axis=-1), 0.0, 1.0)
    return E116.floor_renorm(q_out)


def _eval_one_pool(args: tuple[dict, int, int]) -> dict:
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

    seed = 202612250 + (zlib.crc32(ds["name"].encode("utf-8")) % 10000)
    rng = np.random.default_rng(seed)

    rps_all = np.stack([E116.rps_vec(Q[j], H) for j in range(J)], axis=0)
    base_p = E116.floor_renorm(H.mean(axis=0))
    base_rps_vec = E116.rps_vec(np.broadcast_to(base_p, H.shape), H)

    # Accumulators per budget
    rep_skill = {n: {m: [] for m in METHODS} for n in BUDGETS}
    pair_keys = [
        ("simplex_j_shrink_asis", "spearman_insample_1p"),
        ("simplex_j_shrink_asis", "spearman_splitval_1p"),
        ("simplex_j_shrink_asis", "spearman_insample_2p"),
        ("simplex_j_shrink_asis", "top1_proper_asis"),
        ("proper_insample_1p", "spearman_insample_1p"),
        ("proper_insample_1p", "spearman_splitval_1p"),
        ("proper_insample_1p", "spearman_insample_2p"),
        ("proper_insample_1p", "top1_proper_asis"),
        ("proper_insample_1p", "simplex_j_shrink_asis"),
        ("top1_proper_asis", "spearman_insample_1p"),
        ("top1_proper_asis", "spearman_splitval_1p"),
        ("top1_proper_asis", "spearman_insample_2p"),
        ("top1_proper_asis", "top1_spearman_asis"),
        ("spearman_insample_1p", "spearman_splitval_1p"),
    ]
    rep_diff = {n: {f"{a}_minus_{b}": [] for a, b in pair_keys} for n in BUDGETS}

    for _ in range(reps):
        draw_cl = rng.choice(uniq_cl, size=len(uniq_cl), replace=True)
        mult = defaultdict(int)
        for c in draw_cl:
            mult[c] += 1
        u_draw = sorted(mult.keys())

        sp_skill = {n: {m: [] for m in METHODS} for n in BUDGETS}
        sp_diff = {n: {f"{a}_minus_{b}": [] for a, b in pair_keys} for n in BUDGETS}

        for _s in range(splits):
            perm = rng.permutation(len(u_draw))
            half = len(u_draw) // 2
            val_cl = [u_draw[k] for k in perm[:half]]
            test_cl = [u_draw[k] for k in perm[half:]]
            val_pool = [i for c in val_cl for i in cl_to_idx[c]]
            test_idx = [i for c in test_cl for _m in range(mult[c]) for i in cl_to_idx[c]]
            if len(val_pool) < 25 or not test_idx:
                continue

            base_t = float(np.mean(base_rps_vec[test_idx]))
            H_t = H[test_idx]
            Q_t = Q[:, test_idx, :]

            # Draw one nested permutation of val_pool up to max(BUDGETS) so budgets are paired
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

                # Full-n selection
                r_v = np.array([float(np.mean(E116.rps_vec(Q_v[j], h_oh))) for j in range(J)])
                sp_v = np.array([E116.spearman_1d(mu_v[j], y_f) for j in range(J)])
                j_pr = E116.pick_max(-r_v, rng)
                j_sp = E116.pick_max(sp_v, rng)

                # 1. Top-1 Proper as-is
                risk_pr = float(np.mean(rps_all[j_pr, test_idx]))
                # 7. Top-1 Spearman as-is
                risk_sp = float(np.mean(rps_all[j_sp, test_idx]))

                # 2. Simplex-J-Shrink as-is
                w_qp = E119.solve_simplex_rps(Q_v, h_oh)
                gamma = min(0.5, 10.0 / float(n_use))
                e1 = np.zeros(J, dtype=np.float64)
                e1[j_pr] = 1.0
                w_shr = (1.0 - gamma) * w_qp + gamma * e1
                q_shr_t = np.tensordot(w_shr, Q_t, axes=([0], [0]))
                risk_shr = float(np.mean(E116.rps_vec(q_shr_t, H_t)))

                # 3. Proper + in-sample 1p shift
                d_pr1 = fit_cumlogit_1p(Q_v[j_pr], y_v)
                risk_pr1 = float(np.mean(E116.rps_vec(apply_cumlogit(Q_t[j_pr], 1.0, d_pr1), H_t)))

                # 4. Spearman + in-sample 1p shift
                d_sp1 = fit_cumlogit_1p(Q_v[j_sp], y_v)
                risk_sp1 = float(np.mean(E116.rps_vec(apply_cumlogit(Q_t[j_sp], 1.0, d_sp1), H_t)))

                # 5. Spearman + split-val 1p shift (n/2 select, n/2 recal)
                n_sel = n_use // 2
                sp_sub = np.array([E116.spearman_1d(mu_v[j, :n_sel], y_f[:n_sel]) for j in range(J)])
                j_sp_sub = E116.pick_max(sp_sub, rng)
                d_sp_split = fit_cumlogit_1p(Q_v[j_sp_sub, n_sel:], y_v[n_sel:])
                risk_sp_split = float(np.mean(E116.rps_vec(apply_cumlogit(Q_t[j_sp_sub], 1.0, d_sp_split), H_t)))

                # 6. Spearman + in-sample 2p (temp, shift)
                a_sp2, d_sp2 = fit_cumlogit_2p(Q_v[j_sp], y_v)
                risk_sp2 = float(np.mean(E116.rps_vec(apply_cumlogit(Q_t[j_sp], a_sp2, d_sp2), H_t)))

                risks = {
                    "top1_proper_asis": risk_pr,
                    "simplex_j_shrink_asis": risk_shr,
                    "proper_insample_1p": risk_pr1,
                    "spearman_insample_1p": risk_sp1,
                    "spearman_splitval_1p": risk_sp_split,
                    "spearman_insample_2p": risk_sp2,
                    "top1_spearman_asis": risk_sp,
                }
                skills = {m: 100.0 * (1.0 - r / base_t) for m, r in risks.items()}
                for m, sk in skills.items():
                    sp_skill[n_b][m].append(sk)
                for a, b in pair_keys:
                    sp_diff[n_b][f"{a}_minus_{b}"].append(skills[a] - skills[b])

        for n_b in BUDGETS:
            if sp_skill[n_b]["top1_proper_asis"]:
                for m in METHODS:
                    rep_skill[n_b][m].append(float(np.mean(sp_skill[n_b][m])))
                for a, b in pair_keys:
                    k = f"{a}_minus_{b}"
                    rep_diff[n_b][k].append(float(np.mean(sp_diff[n_b][k])))

    return {
        "pool": ds["name"],
        "family": ds["family"],
        "pool_type": ds["pool_type"],
        "is_primary_7": ds["name"] in PRIMARY_7_NAMES,
        "K": K,
        "J": J,
        "N": N,
        "by_budget": {
            str(n_b): {
                "skills": {m: E118._summ_reps(rep_skill[n_b][m]) for m in METHODS},
                "diffs": {k: E118._summ_reps(rep_diff[n_b][k]) for k in rep_diff[n_b]},
            }
            for n_b in BUDGETS
        },
    }


def _agg_subset(rows: list[dict], budgets: tuple[int, ...]) -> dict:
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
        out[nb] = {"skills": skills_agg, "diffs": diffs_agg}
    return out


def main() -> int:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    pools = E118.load_all_local_pools_with_117()
    workers = min(8, os.cpu_count() or 1)
    reps, splits = 80, 5
    with ProcessPoolExecutor(max_workers=workers) as ex:
        pool_rows = list(ex.map(_eval_one_pool, [(p, reps, splits) for p in pools]))

    prim_rows = [r for r in pool_rows if r["is_primary_7"]]
    summary = {
        "experiment": EXP127_DIR.name,
        "protocol": {
            "n_pools_all": len(pool_rows),
            "n_pools_primary_7": len(prim_rows),
            "budgets": list(BUDGETS),
            "outer_reps": reps,
            "inner_splits": splits,
            "network_access": "none; strict local readers only",
            "cash_spend_usd": 0.0,
        },
        "all_12": _agg_subset(pool_rows, BUDGETS),
        "primary_7": _agg_subset(prim_rows, BUDGETS),
        "per_pool": pool_rows,
    }
    (RESULTS_DIR / "exp127_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    csv_rows = []
    for r in pool_rows:
        for n_b in BUDGETS:
            nb = str(n_b)
            row = {
                "pool": r["pool"],
                "family": r["family"],
                "is_primary_7": r["is_primary_7"],
                "n_budget": n_b,
            }
            for m in METHODS:
                row[f"skill_{m}"] = round(r["by_budget"][nb]["skills"][m]["mean"], 4)
            for k, d in r["by_budget"][nb]["diffs"].items():
                row[f"diff_{k}"] = round(d["mean"], 4)
                row[f"ci_lo_{k}"] = round(d["lo"], 4)
                row[f"ci_hi_{k}"] = round(d["hi"], 4)
            csv_rows.append(row)
    with open(RESULTS_DIR / "exp127_per_pool.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(csv_rows[0].keys()))
        w.writeheader()
        w.writerows(csv_rows)

    for subset_name in ("all_12", "primary_7"):
        print(f"=== {subset_name} ===")
        for n_b in BUDGETS:
            nb = str(n_b)
            s = summary[subset_name][nb]["skills"]
            d = summary[subset_name][nb]["diffs"]
            print(
                f"n={n_b:3d} | PrAsIs={s['top1_proper_asis']['mean']:6.2f} "
                f"Shrink={s['simplex_j_shrink_asis']['mean']:6.2f} "
                f"Pr+1p={s['proper_insample_1p']['mean']:6.2f} "
                f"Sp+1p={s['spearman_insample_1p']['mean']:6.2f} "
                f"SpSplit={s['spearman_splitval_1p']['mean']:6.2f} "
                f"Sp+2p={s['spearman_insample_2p']['mean']:6.2f} "
                f"SpAsIs={s['top1_spearman_asis']['mean']:6.2f} | "
                f"Pr1p-Sp1p={d['proper_insample_1p_minus_spearman_insample_1p']['mean']:+.2f} "
                f"(CI<0:{d['proper_insample_1p_minus_spearman_insample_1p']['ci_lt0_pools']}) | "
                f"Pr1p-Sp2p={d['proper_insample_1p_minus_spearman_insample_2p']['mean']:+.2f} "
                f"(CI<0:{d['proper_insample_1p_minus_spearman_insample_2p']['ci_lt0_pools']}) | "
                f"Shr-Sp1p={d['simplex_j_shrink_asis_minus_spearman_insample_1p']['mean']:+.2f} "
                f"(CI<0:{d['simplex_j_shrink_asis_minus_spearman_insample_1p']['ci_lt0_pools']})"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
