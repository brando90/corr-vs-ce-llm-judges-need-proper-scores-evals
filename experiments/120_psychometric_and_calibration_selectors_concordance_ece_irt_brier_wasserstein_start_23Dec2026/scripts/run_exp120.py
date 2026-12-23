#!/usr/bin/env python3
"""Exp 120: Psychometric & Calibration-Aware Selector Shootout across 12 Git-tracked pools.

Compares Ordinal nRPS against:
  - Multi-Class Brier (order-blind strictly proper)
  - Lin's Concordance Correlation Coefficient (rho_c; affine-bias penalizing)
  - Scalar Mean-MSE (strictly proper for conditional mean only)
  - Argmax ECE_10 (improper top-label binned calibration error)
  - 1D Logistic / IRT Discrimination Slope (psychometric sharpness proxy)
  - Spearman & Pearson
Evaluated on three disjoint held-out distributional targets: nRPS (sp), non-circular 1-Wasserstein W1 (x100), and Brier (sp).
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

EXP120_DIR = Path(__file__).resolve().parents[1]
REPO = EXP120_DIR.parents[1]
RESULTS_DIR = EXP120_DIR / "results"

EXP116_SCRIPTS = REPO / "experiments/116_prospective_validation_only_pool_diagnostic_and_lodfo_prediction_start_22Dec2026/scripts"
EXP118_SCRIPTS = REPO / "experiments/118_paired_tier_transition_budget_curve_and_top2_proper_ensemble_start_23Dec2026/scripts"
sys.path.insert(0, str(EXP116_SCRIPTS))
sys.path.insert(0, str(EXP118_SCRIPTS))
import run_exp116_prospective_diagnostic as E116  # noqa: E402
import run_exp118 as E118  # noqa: E402


def brier_vec(q: np.ndarray, h: np.ndarray) -> np.ndarray:
    """Expected single-rating multi-class Brier score: sum_k (q_k^2 - 2 q_k h_k + h_k)."""
    return np.sum(q * q - 2.0 * q * h + h, axis=-1)


def w1_vec(q: np.ndarray, h: np.ndarray) -> np.ndarray:
    """Normalized 1-Wasserstein / Earth Mover's Distance between ordinal PMFs: mean_{c<K-1} |F_c(q) - F_c(h)|."""
    fq = np.cumsum(q, axis=-1)[..., :-1]
    fh = np.cumsum(h, axis=-1)[..., :-1]
    return np.mean(np.abs(fq - fh), axis=-1)


def lins_concordance(x: np.ndarray, y: np.ndarray) -> float:
    """Lin's Concordance Correlation Coefficient rho_c (penalizes location and scale shift)."""
    mx, my = float(np.mean(x)), float(np.mean(y))
    vx = float(np.mean((x - mx) ** 2))
    vy = float(np.mean((y - my) ** 2))
    denom = vx + vy + (mx - my) ** 2
    if denom < 1e-12:
        return -np.inf
    cov = float(np.mean((x - mx) * (y - my)))
    return float((2.0 * cov) / denom)


def argmax_ece(q: np.ndarray, y: np.ndarray, n_bins: int = 10) -> float:
    """Standard 10-bin top-label Expected Calibration Error (Guo et al., 2017)."""
    conf = np.max(q, axis=-1)
    pred = np.argmax(q, axis=-1)
    acc = (pred == y).astype(np.float64)
    n = len(y)
    ece = 0.0
    for b in range(n_bins):
        lo = b / float(n_bins)
        hi = (b + 1) / float(n_bins)
        mask = (conf >= lo) & (conf <= hi) if b == 0 else (conf > lo) & (conf <= hi)
        cnt = int(np.sum(mask))
        if cnt > 0:
            ece += (cnt / float(n)) * abs(float(np.mean(acc[mask])) - float(np.mean(conf[mask])))
    return float(ece)


def irt_1d_discrimination(mu: np.ndarray, y: np.ndarray) -> float:
    """1D logistic / 2PL-IRT discrimination slope of binary above-median human label on standardized judge score."""
    sd = float(np.std(mu))
    if sd < 1e-12:
        return -np.inf
    z = (mu - float(np.mean(mu))) / sd
    med = float(np.median(y))
    yb = (y > med).astype(np.float64)
    if np.mean(yb) < 1e-6 or np.mean(yb) > 1.0 - 1e-6:
        yb = (y >= med).astype(np.float64)
    if np.mean(yb) < 1e-6 or np.mean(yb) > 1.0 - 1e-6:
        return -np.inf

    # Fast L2-regularized Newton-Raphson (5 steps) for 2-param logistic regression: logit P(yb=1) = a*z + b
    a, b = 0.0, 0.0
    lam = 0.05
    n = float(len(yb))
    for _ in range(8):
        eta = np.clip(a * z + b, -20.0, 20.0)
        p = 1.0 / (1.0 + np.exp(-eta))
        w = np.maximum(p * (1.0 - p), 1e-6)
        g0 = float(np.sum((p - yb) * z)) / n + lam * a
        g1 = float(np.sum(p - yb)) / n + lam * b
        h00 = float(np.sum(w * z * z)) / n + lam
        h01 = float(np.sum(w * z)) / n
        h11 = float(np.sum(w)) / n + lam
        det = h00 * h11 - h01 * h01
        if abs(det) < 1e-12:
            break
        da = (h11 * g0 - h01 * g1) / det
        db = (-h01 * g0 + h00 * g1) / det
        a -= da
        b -= db
        if abs(da) + abs(db) < 1e-6:
            break
    return float(a)


COMP_SELECTORS = ("concordance", "mean_mse", "ece10", "irt_disc", "brier", "spearman", "pearson")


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

    seed = 202612000 + (zlib.crc32(ds["name"].encode("utf-8")) % 10000)
    rng = np.random.default_rng(seed)

    rps_all = np.stack([E116.rps_vec(Q[j], H) for j in range(J)], axis=0)
    brier_all = np.stack([brier_vec(Q[j], H) for j in range(J)], axis=0)
    w1_all = np.stack([w1_vec(Q[j], H) for j in range(J)], axis=0)

    rep_nrps = {s: [] for s in COMP_SELECTORS}
    rep_w1 = {s: [] for s in COMP_SELECTORS}
    rep_brier = {s: [] for s in COMP_SELECTORS}

    for _ in range(reps):
        draw_cl = rng.choice(uniq_cl, size=len(uniq_cl), replace=True)
        mult = defaultdict(int)
        for c in draw_cl:
            mult[c] += 1
        u_draw = sorted(mult.keys())

        sp_nrps = {s: [] for s in COMP_SELECTORS}
        sp_w1 = {s: [] for s in COMP_SELECTORS}
        sp_brier = {s: [] for s in COMP_SELECTORS}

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
                "brier": np.array([-float(np.mean(brier_vec(Q_v[j], h_val_oh))) for j in range(J)]),
                "concordance": np.array([lins_concordance(mu_v[j], y_f) for j in range(J)]),
                "mean_mse": np.array([-float(np.mean((mu_v[j] - y_f) ** 2)) for j in range(J)]),
                "ece10": np.array([-argmax_ece(Q_v[j], y_val, n_bins=10) for j in range(J)]),
                "irt_disc": np.array([irt_1d_discrimination(mu_v[j], y_f) for j in range(J)]),
                "spearman": np.array([E116.spearman_1d(mu_v[j], y_f) for j in range(J)]),
                "pearson": np.array([E116.pearson_1d(mu_v[j], y_f) for j in range(J)]),
            }
            picks = {k: E116.pick_max(v, rng) for k, v in scores.items()}

            base_p = E116.floor_renorm(H[val_pool].mean(axis=0))
            base_test_rps = float(np.mean(E116.rps_vec(np.broadcast_to(base_p, H[test_idx].shape), H[test_idx])))
            base_test_brier = float(np.mean(brier_vec(np.broadcast_to(base_p, H[test_idx].shape), H[test_idx])))

            test_r = rps_all[:, test_idx].mean(axis=1)
            test_b = brier_all[:, test_idx].mean(axis=1)
            test_w1 = w1_all[:, test_idx].mean(axis=1)

            j_pr = picks["nrps"]
            for s in COMP_SELECTORS:
                js = picks[s]
                sp_nrps[s].append(100.0 * (test_r[js] - test_r[j_pr]) / base_test_rps)
                sp_w1[s].append(100.0 * (test_w1[js] - test_w1[j_pr]))
                sp_brier[s].append(100.0 * (test_b[js] - test_b[j_pr]) / base_test_brier)

        if sp_nrps["concordance"]:
            for s in COMP_SELECTORS:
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
        "vs_nrps_target_nrps_sp": {s: E118._summ_reps(rep_nrps[s]) for s in COMP_SELECTORS},
        "vs_nrps_target_w1_x100": {s: E118._summ_reps(rep_w1[s]) for s in COMP_SELECTORS},
        "vs_nrps_target_brier_sp": {s: E118._summ_reps(rep_brier[s]) for s in COMP_SELECTORS},
    }


def _agg(per_pool: list[dict], field: str) -> dict:
    out = {}
    for s in COMP_SELECTORS:
        means = [r[field][s]["mean"] for r in per_pool]
        k3 = [r[field][s]["mean"] for r in per_pool if r["K"] >= 3]
        fr = [r[field][s]["mean"] for r in per_pool if r["pool_type"] == "frontier"]
        out[s] = {
            "all12_mean": float(np.mean(means)),
            "all12_median": float(np.median(means)),
            "all12_n_pos": int(sum(1 for x in means if x > 0.0)),
            "all12_n_ci_above_0": int(sum(1 for r in per_pool if r[field][s]["lo"] > 0.0)),
            "all12_n_ci_below_0": int(sum(1 for r in per_pool if r[field][s]["hi"] < 0.0)),
            "k_ge3_11_mean": float(np.mean(k3)) if k3 else math.nan,
            "frontier4_mean": float(np.mean(fr)) if fr else math.nan,
        }
    return out


def run_exp120(pools: list[dict], n_budget: int = 100, reps: int = 80, splits: int = 5) -> dict:
    tasks = [(ds, n_budget, reps, splits) for ds in pools]
    if len(pools) > 2:
        with ProcessPoolExecutor(max_workers=min(8, os.cpu_count() or 1)) as ex:
            per_pool = list(ex.map(_eval_one_pool, tasks))
    else:
        per_pool = [_eval_one_pool(t) for t in tasks]

    return {
        "experiment": "120_psychometric_and_calibration_selectors_concordance_ece_irt_brier_wasserstein",
        "n_pools": len(per_pool),
        "n_k_ge3_pools": sum(1 for r in per_pool if r["K"] >= 3),
        "n_budget": n_budget,
        "reps": reps,
        "splits": splits,
        "summary_nrps_sp": _agg(per_pool, "vs_nrps_target_nrps_sp"),
        "summary_w1_x100": _agg(per_pool, "vs_nrps_target_w1_x100"),
        "summary_brier_sp": _agg(per_pool, "vs_nrps_target_brier_sp"),
        "per_pool": per_pool,
    }


def main() -> int:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    pools = E118.load_all_local_pools_with_117()
    res = run_exp120(pools)
    out_p = RESULTS_DIR / "exp120_results.json"
    out_p.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")

    print("=== EXP 120: nRPS vs Psychometric & Calibration Selectors (12 pools, n=100) ===")
    print("-- Target: Held-out nRPS (sp; positive favors nRPS) --")
    for s, v in res["summary_nrps_sp"].items():
        print(f"  vs {s:12s}: mean={v['all12_mean']:+6.2f}, med={v['all12_median']:+6.2f}, pos={v['all12_n_pos']:2d}/12, CI>0={v['all12_n_ci_above_0']:2d}, CI<0={v['all12_n_ci_below_0']:2d} | K>=3={v['k_ge3_11_mean']:+6.2f} | Fr={v['frontier4_mean']:+5.2f}")
    print("-- Target: Non-circular 1-Wasserstein W1 (x100; positive favors nRPS) --")
    for s, v in res["summary_w1_x100"].items():
        print(f"  vs {s:12s}: mean={v['all12_mean']:+6.2f}, med={v['all12_median']:+6.2f}, pos={v['all12_n_pos']:2d}/12, CI>0={v['all12_n_ci_above_0']:2d}, CI<0={v['all12_n_ci_below_0']:2d} | K>=3={v['k_ge3_11_mean']:+6.2f}")
    print("-- Target: Multi-Class Brier (sp; positive favors nRPS) --")
    for s, v in res["summary_brier_sp"].items():
        print(f"  vs {s:12s}: mean={v['all12_mean']:+6.2f}, pos={v['all12_n_pos']:2d}/12, CI<0={v['all12_n_ci_below_0']:2d}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
