#!/usr/bin/env python3
"""Exp 122B & 122C:
- Part B: Extended Ordinal Psychometric & Cross-Proper-Rule Selector Shootout across all 12 Git-tracked pools,
  dedup_11 (dropping HS2 F5), and primary_7 (7 strictly distinct full corpora):
  Ordinal nRPS vs Cumulative Ordinal-Logit (Proportional-Odds / Samejima GRM) Discrimination,
  Quadratic-Weighted Cohen's Kappa, Linear-Weighted Cohen's Kappa, Krippendorff's Interval Alpha,
  and Regularized Log-Score / Cross-Entropy (eps=0.01) on held-out nRPS, normalized 1-Wasserstein W1, and Brier.
- Part C: Stacking Sample-Complexity & Shrinkage Curve across n in {15, 25, 50, 100, 200}:
  Top-1 Proper vs Closed-Form Convex-Top2 vs Simplex-J vs Simplex-J-Shrink (gamma_n = min(0.5, 10/n)).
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

EXP122_DIR = Path(__file__).resolve().parents[1]
REPO = EXP122_DIR.parents[1]
RESULTS_DIR = EXP122_DIR / "results"

for sub in (
    "experiments/116_prospective_validation_only_pool_diagnostic_and_lodfo_prediction_start_22Dec2026/scripts",
    "experiments/118_paired_tier_transition_budget_curve_and_top2_proper_ensemble_start_23Dec2026/scripts",
    "experiments/119_lean_ordinal_ambiguity_j_judge_regret_and_convex_simplex_stacking_start_23Dec2026/scripts",
    "experiments/120_psychometric_and_calibration_selectors_concordance_ece_irt_brier_wasserstein_start_23Dec2026/scripts",
):
    sys.path.insert(0, str(REPO / sub))

import run_exp116_prospective_diagnostic as E116  # noqa: E402
import run_exp118 as E118  # noqa: E402
import run_exp119_convex_stacking as E119  # noqa: E402
import run_exp120 as E120  # noqa: E402

PRIMARY_7_NAMES = {
    "exp94_humicroedit",
    "exp94_sbic_offensive",
    "exp94_dynasent_r1",
    "exp94_dynasent_r2",
    "exp112b_helpsteer2_f6",
    "exp113a_frank_f6",
    "exp117_helpsteer3_f6",
}


def ordinal_grm_discrimination(mu: np.ndarray, y: np.ndarray, K: int, lam: float = 0.05) -> float:
    """Cumulative ordinal-logit (proportional-odds / Samejima GRM) discrimination slope across all active cutpoints."""
    sd = float(np.std(mu))
    if sd < 1e-12:
        return -np.inf
    z = (mu - float(np.mean(mu))) / sd
    active = []
    for c in range(K - 1):
        yb = (y > c).astype(np.float64)
        m = float(np.mean(yb))
        if 1e-6 < m < 1.0 - 1e-6:
            active.append(yb)
    if not active:
        return -np.inf
    Ymat = np.stack(active, axis=0)  # (C, n)
    C, n = Ymat.shape
    denom = float(C * n)

    def obj_grad(theta: np.ndarray) -> tuple[float, np.ndarray]:
        a = theta[0]
        bs = theta[1:]  # (C,)
        eta = np.clip(a * z[None, :] + bs[:, None], -20.0, 20.0)
        p = 1.0 / (1.0 + np.exp(-eta))
        # Negative log-likelihood + L2 penalty
        nll = float(np.sum(np.logaddexp(0.0, eta) - Ymat * eta)) / denom
        reg = 0.5 * lam * float(np.sum(theta * theta))
        diff = (p - Ymat) / denom
        ga = float(np.sum(diff * z[None, :])) + lam * a
        gb = np.sum(diff, axis=1) + lam * bs
        return nll + reg, np.concatenate(([ga], gb))

    res = minimize(obj_grad, np.zeros(1 + C, dtype=np.float64), jac=True, method="BFGS", options={"gtol": 1e-5, "maxiter": 40})
    return float(res.x[0])


def weighted_cohen_kappa(mu: np.ndarray, y: np.ndarray, K: int, power: int = 2) -> float:
    """Linear (power=1) or Quadratic (power=2) weighted Cohen's kappa on rounded ordinal grades."""
    pred = np.clip(np.rint(mu).astype(np.int64), 0, K - 1)
    y_int = np.clip(y.astype(np.int64), 0, K - 1)
    n = len(y_int)
    O = np.zeros((K, K), dtype=np.float64)
    np.add.at(O, (pred, y_int), 1.0 / float(n))
    r = O.sum(axis=1)
    c = O.sum(axis=0)
    E = np.outer(r, c)
    idx = np.arange(K, dtype=np.float64)
    W = (np.abs(idx[:, None] - idx[None, :]) / max(1.0, float(K - 1))) ** power
    denom = float(np.sum(W * E))
    if denom < 1e-12:
        return 0.0
    return float(1.0 - float(np.sum(W * O)) / denom)


def krippendorff_alpha_interval(mu: np.ndarray, y: np.ndarray) -> float:
    """Two-coder Krippendorff's interval alpha on ordinal numeric ratings."""
    x = mu.astype(np.float64)
    yv = y.astype(np.float64)
    n = len(yv)
    if n < 2:
        return -np.inf
    do = float(np.mean((x - yv) ** 2))
    v = np.concatenate([x, yv])
    de = float(2.0 * np.sum((v - float(np.mean(v))) ** 2) / float(2 * n - 1))
    if de < 1e-12:
        return 0.0
    return float(1.0 - do / de)


def neg_reg_ce(q: np.ndarray, y: np.ndarray, K: int, eps: float = 0.01) -> float:
    """Negative regularized Cross-Entropy / Log-Score (higher is better)."""
    q_sm = (1.0 - eps) * q + (eps / float(K))
    probs = np.clip(q_sm[np.arange(len(y)), y], 1e-12, 1.0)
    return float(np.mean(np.log(probs)))


COMP_122B = ("ordinal_grm_disc", "kappa_quad", "kappa_lin", "krippendorff_alpha", "reg_ce_1e2", "spearman", "pearson")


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

    seed = 202612210 + (zlib.crc32(ds["name"].encode("utf-8")) % 10000)
    rng = np.random.default_rng(seed)

    rps_all = np.stack([E116.rps_vec(Q[j], H) for j in range(J)], axis=0)
    brier_all = np.stack([E120.brier_vec(Q[j], H) for j in range(J)], axis=0)
    w1_all = np.stack([E120.w1_vec(Q[j], H) for j in range(J)], axis=0)

    rep_nrps = {s: [] for s in COMP_122B}
    rep_w1 = {s: [] for s in COMP_122B}
    rep_brier = {s: [] for s in COMP_122B}

    for _ in range(reps):
        draw_cl = rng.choice(uniq_cl, size=len(uniq_cl), replace=True)
        mult = defaultdict(int)
        for c in draw_cl:
            mult[c] += 1
        u_draw = sorted(mult.keys())

        sp_nrps = {s: [] for s in COMP_122B}
        sp_w1 = {s: [] for s in COMP_122B}
        sp_brier = {s: [] for s in COMP_122B}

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
            mu_v = mu_Q[:, vi]

            scores = {
                "nrps": np.array([-float(np.mean(E116.rps_vec(Q_v[j], h_val_oh))) for j in range(J)]),
                "ordinal_grm_disc": np.array([ordinal_grm_discrimination(mu_v[j], y_val, K) for j in range(J)]),
                "kappa_quad": np.array([weighted_cohen_kappa(mu_v[j], y_val, K, power=2) for j in range(J)]),
                "kappa_lin": np.array([weighted_cohen_kappa(mu_v[j], y_val, K, power=1) for j in range(J)]),
                "krippendorff_alpha": np.array([krippendorff_alpha_interval(mu_v[j], y_f) for j in range(J)]),
                "reg_ce_1e2": np.array([neg_reg_ce(Q_v[j], y_val, K, eps=0.01) for j in range(J)]),
                "spearman": np.array([E116.spearman_1d(mu_v[j], y_f) for j in range(J)]),
                "pearson": np.array([E116.pearson_1d(mu_v[j], y_f) for j in range(J)]),
            }
            picks = {k: E116.pick_max(v, rng) for k, v in scores.items()}

            base_p = E116.floor_renorm(H[val_pool].mean(axis=0))
            base_test_rps = float(np.mean(E116.rps_vec(np.broadcast_to(base_p, H[test_idx].shape), H[test_idx])))
            base_test_brier = float(np.mean(E120.brier_vec(np.broadcast_to(base_p, H[test_idx].shape), H[test_idx])))

            test_r = rps_all[:, test_idx].mean(axis=1)
            test_b = brier_all[:, test_idx].mean(axis=1)
            test_w1 = w1_all[:, test_idx].mean(axis=1)
            j_pr = picks["nrps"]
            for s in COMP_122B:
                js = picks[s]
                sp_nrps[s].append(100.0 * (test_r[js] - test_r[j_pr]) / base_test_rps)
                sp_w1[s].append(100.0 * (test_w1[js] - test_w1[j_pr]))
                sp_brier[s].append(100.0 * (test_b[js] - test_b[j_pr]) / base_test_brier)

        if sp_nrps["ordinal_grm_disc"]:
            for s in COMP_122B:
                rep_nrps[s].append(float(np.mean(sp_nrps[s])))
                rep_w1[s].append(float(np.mean(sp_w1[s])))
                rep_brier[s].append(float(np.mean(sp_brier[s])))

    return {
        "pool": ds["name"],
        "family": ds["family"],
        "pool_type": ds["pool_type"],
        "K": K,
        "J": J,
        "N": N,
        "vs_nrps_target_nrps_sp": {s: E118._summ_reps(rep_nrps[s]) for s in COMP_122B},
        "vs_nrps_target_w1_x100": {s: E118._summ_reps(rep_w1[s]) for s in COMP_122B},
        "vs_nrps_target_brier_sp": {s: E118._summ_reps(rep_brier[s]) for s in COMP_122B},
    }


BUDGETS_122C = (15, 25, 50, 100, 200)
STACK_KEYS = ("convex2_vs_top1_pr", "simplex_vs_top1_pr", "shrink_vs_top1_pr", "shrink_vs_top1_sp", "simplex_vs_top1_sp")


def _eval_part_c_one(args: tuple[dict, int, int]) -> dict:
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

    Fq_all = np.cumsum(Q, axis=-1)[..., :-1]
    Fh_all = np.cumsum(H, axis=-1)[..., :-1]
    rps_single = np.stack([E116.rps_vec(Q[j], H) for j in range(J)], axis=0)

    def eval_mix_rps(w: np.ndarray, idx: np.ndarray) -> float:
        fmix = np.tensordot(w, Fq_all[:, idx, :], axes=([0], [0]))
        fh = Fh_all[idx]
        return float(np.mean(fmix * fmix - 2.0 * fmix * fh + fh))

    by_n = {}
    for nb in BUDGETS_122C:
        seed = 202612250 + nb * 17 + (zlib.crc32(ds["name"].encode("utf-8")) % 1000)
        rng = np.random.default_rng(seed)
        rep_vals = {k: [] for k in STACK_KEYS}
        for _ in range(reps):
            draw_cl = rng.choice(uniq_cl, size=len(uniq_cl), replace=True)
            mult = defaultdict(int)
            for c in draw_cl:
                mult[c] += 1
            u_draw = sorted(mult.keys())
            sp_vals = {k: [] for k in STACK_KEYS}
            for _ in range(splits):
                perm = list(rng.permutation(u_draw))
                half = len(perm) // 2
                val_cl, test_cl = perm[:half], perm[half:]
                assert not (set(val_cl) & set(test_cl))
                val_pool = np.array([i for c in val_cl for i in cl_to_idx[c]], dtype=np.int64)
                test_idx = np.concatenate([np.repeat(cl_to_idx[c], mult[c]) for c in test_cl])
                if len(val_pool) < 15:
                    continue
                n_use = min(nb, len(val_pool))
                vi = rng.choice(val_pool, size=n_use, replace=False)
                assert not (set(clusters[vi].tolist()) & set(clusters[test_idx].tolist()))

                y_val = np.array([rng.choice(K, p=H[i]) for i in vi], dtype=np.int64)
                h_val_oh = np.eye(K, dtype=np.float64)[y_val]
                y_f = y_val.astype(np.float64)
                Q_v = Q[:, vi, :]
                mu_v = mu_Q[:, vi]

                r_val = np.array([float(np.mean(E116.rps_vec(Q_v[j], h_val_oh))) for j in range(J)])
                sp_val = np.array([E116.spearman_1d(mu_v[j], y_f) for j in range(J)])

                order_pr = np.argsort(r_val + rng.uniform(0.0, 1e-12, size=J))
                j1, j2 = int(order_pr[0]), int(order_pr[1])
                j_sp = E116.pick_max(sp_val, rng)

                w_c2 = np.zeros(J, dtype=np.float64)
                w_star = E119.closed_form_convex_top2_weight(Q_v, r_val, j1, j2)
                w_c2[j1] = w_star
                w_c2[j2] = 1.0 - w_star

                w_qp = E119.solve_simplex_rps(Q_v, h_val_oh)
                gamma = min(0.5, 10.0 / float(n_use))
                e1 = np.zeros(J, dtype=np.float64)
                e1[j1] = 1.0
                w_shr = (1.0 - gamma) * w_qp + gamma * e1

                base_p = E116.floor_renorm(H[val_pool].mean(axis=0))
                base_test_rps = float(np.mean(E116.rps_vec(np.broadcast_to(base_p, H[test_idx].shape), H[test_idx])))
                test_r = rps_single[:, test_idx].mean(axis=1)
                r_top1 = float(test_r[j1])
                r_sp = float(test_r[j_sp])
                r_c2 = eval_mix_rps(w_c2, test_idx)
                r_qp = eval_mix_rps(w_qp, test_idx)
                r_shr = eval_mix_rps(w_shr, test_idx)

                sp_vals["convex2_vs_top1_pr"].append(100.0 * (r_top1 - r_c2) / base_test_rps)
                sp_vals["simplex_vs_top1_pr"].append(100.0 * (r_top1 - r_qp) / base_test_rps)
                sp_vals["shrink_vs_top1_pr"].append(100.0 * (r_top1 - r_shr) / base_test_rps)
                sp_vals["shrink_vs_top1_sp"].append(100.0 * (r_sp - r_shr) / base_test_rps)
                sp_vals["simplex_vs_top1_sp"].append(100.0 * (r_sp - r_qp) / base_test_rps)

            if sp_vals["convex2_vs_top1_pr"]:
                for k in STACK_KEYS:
                    rep_vals[k].append(float(np.mean(sp_vals[k])))
        by_n[str(nb)] = {k: E118._summ_reps(rep_vals[k]) for k in STACK_KEYS}

    return {
        "pool": ds["name"],
        "family": ds["family"],
        "pool_type": ds["pool_type"],
        "K": K,
        "J": J,
        "by_n": by_n,
    }


def _agg_b(per_pool: list[dict], field: str) -> dict:
    subsets = {
        "all_12": per_pool,
        "dedup_11": [r for r in per_pool if r["pool"] != "exp112_helpsteer2_f5"],
        "primary_7": [r for r in per_pool if r["pool"] in PRIMARY_7_NAMES],
    }
    out = {}
    for s in COMP_122B:
        out[s] = {}
        for sname, rows in subsets.items():
            means = [r[field][s]["mean"] for r in rows]
            out[s][sname] = {
                "n_pools": len(rows),
                "mean": float(np.mean(means)),
                "median": float(np.median(means)),
                "n_pos": int(sum(1 for x in means if x > 0.0)),
                "n_ci_above_0": int(sum(1 for r in rows if r[field][s]["lo"] > 0.0)),
                "n_ci_below_0": int(sum(1 for r in rows if r[field][s]["hi"] < 0.0)),
            }
    return out


def _agg_c(per_pool: list[dict]) -> dict:
    out = {}
    for nb in BUDGETS_122C:
        snb = str(nb)
        out[snb] = {}
        for k in STACK_KEYS:
            all_m = [r["by_n"][snb][k]["mean"] for r in per_pool]
            d11 = [r for r in per_pool if r["pool"] != "exp112_helpsteer2_f5"]
            p7 = [r for r in per_pool if r["pool"] in PRIMARY_7_NAMES]
            dom = [r for r in per_pool if "dominant" in str(r["pool_type"])]
            out[snb][k] = {
                "all12_mean": float(np.mean(all_m)),
                "all12_n_ci_below_0": int(sum(1 for r in per_pool if r["by_n"][snb][k]["hi"] < 0.0)),
                "dedup11_mean": float(np.mean([r["by_n"][snb][k]["mean"] for r in d11])),
                "primary7_mean": float(np.mean([r["by_n"][snb][k]["mean"] for r in p7])),
                "dom4_mean": float(np.mean([r["by_n"][snb][k]["mean"] for r in dom])),
            }
    return out


def main() -> int:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    pools = E118.load_all_local_pools_with_117()
    with ProcessPoolExecutor(max_workers=min(8, os.cpu_count() or 1)) as ex:
        part_b = list(ex.map(_eval_part_b_one, [(ds, 100, 80, 5) for ds in pools]))
        part_c = list(ex.map(_eval_part_c_one, [(ds, 50, 5) for ds in pools]))

    res = {
        "experiment": "122_lean_j_simplex_ambiguity_argmin_bridge_ordinal_grm_kappa_and_stacking_budget",
        "part_b_summary_nrps_sp": _agg_b(part_b, "vs_nrps_target_nrps_sp"),
        "part_b_summary_w1_x100": _agg_b(part_b, "vs_nrps_target_w1_x100"),
        "part_b_summary_brier_sp": _agg_b(part_b, "vs_nrps_target_brier_sp"),
        "part_b_per_pool": part_b,
        "part_c_summary": _agg_c(part_c),
        "part_c_per_pool": part_c,
    }
    out_p = RESULTS_DIR / "exp122_results.json"
    out_p.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")

    print("=== EXP 122B: Ordinal GRM / Kappa / Krippendorff Alpha / Reg-CE Shootout (n=100, 80x5) ===")
    for s in COMP_122B:
        v12 = res["part_b_summary_nrps_sp"][s]["all_12"]
        v11 = res["part_b_summary_nrps_sp"][s]["dedup_11"]
        v7 = res["part_b_summary_nrps_sp"][s]["primary_7"]
        w12 = res["part_b_summary_w1_x100"][s]["all_12"]
        print(f"  vs {s:18s}: all12={v12['mean']:+6.2f} (pos={v12['n_pos']:2d}/12, CI>0={v12['n_ci_above_0']}, CI<0={v12['n_ci_below_0']}) | dedup11={v11['mean']:+6.2f} | prim7={v7['mean']:+6.2f} | W1={w12['mean']:+5.2f} (CI<0={w12['n_ci_below_0']})")

    print("=== EXP 122C: Stacking Sample-Complexity & Shrinkage Curve (n=15..200, 50x5) ===")
    for nb in BUDGETS_122C:
        snb = str(nb)
        c2 = res["part_c_summary"][snb]["convex2_vs_top1_pr"]
        qp = res["part_c_summary"][snb]["simplex_vs_top1_pr"]
        sh = res["part_c_summary"][snb]["shrink_vs_top1_pr"]
        sh_sp = res["part_c_summary"][snb]["shrink_vs_top1_sp"]
        print(f"  n={nb:3d}: Convex2={c2['all12_mean']:+5.2f}(CI<0:{c2['all12_n_ci_below_0']},dom:{c2['dom4_mean']:+5.2f}) | SimplexJ={qp['all12_mean']:+5.2f}(CI<0:{qp['all12_n_ci_below_0']},dom:{qp['dom4_mean']:+5.2f}) | Shrink={sh['all12_mean']:+5.2f}(CI<0:{sh['all12_n_ci_below_0']},dom:{sh['dom4_mean']:+5.2f}) | Shrink-vs-Sp={sh_sp['all12_mean']:+6.2f}(CI<0:{sh_sp['all12_n_ci_below_0']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
