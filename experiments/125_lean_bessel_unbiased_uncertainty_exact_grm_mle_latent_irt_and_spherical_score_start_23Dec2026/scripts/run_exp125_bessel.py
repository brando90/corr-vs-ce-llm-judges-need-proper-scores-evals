#!/usr/bin/env python3
"""Exp 125B & 125C:
- Part B: Exact Ordered-Threshold Samejima GRM / McCullagh Proportional-Odds Category-Likelihood MLE,
  Joint 1D Latent IRT Factor Loading (SVD across J judges + human validation votes),
  Bounded Strictly Proper Spherical Score (q_y / ||q||_2), and Bayes-L1 Predictive-Median
  Linear-Weighted Cohen's Kappa (kappa_lin) across all 12 Git-tracked pools, dedup_11, and primary_7
  (n=100, 80x5 cluster-disjoint outer bootstrap splits) on held-out nRPS, normalized 100*W1, and Brier.
- Part C: Exact Per-Item Bessel-Unbiased Selective Human-Escalation AURC across the 7 strictly distinct
  primary multi-rater corpora (R_i >= 2 verified on 100% of items), using exact floor(0.20*M)/M
  discrete random escalation baseline.
"""
from __future__ import annotations

import json
import os
import sys
import zlib
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

EXP125_DIR = Path(__file__).resolve().parents[1]
REPO = EXP125_DIR.parents[1]
RESULTS_DIR = EXP125_DIR / "results"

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

COMP_125B = (
    "exact_ordered_grm_mle",
    "joint_latent_irt_loading",
    "spherical_proper",
    "median_kappa_lin",
    "spearman",
    "pearson",
)

ESCALATION_ALPHAS = (0.0, 0.10, 0.20, 0.30, 0.40, 0.50)


def _sigmoid(x: np.ndarray) -> np.ndarray:
    xc = np.clip(x, -30.0, 30.0)
    return 1.0 / (1.0 + np.exp(-xc))


def _softplus(x: np.ndarray) -> np.ndarray:
    return np.logaddexp(0.0, x)


def exact_ordered_grm_mle(mu: np.ndarray, y: np.ndarray, K: int, lam: float = 0.05) -> float:
    """True multinomial ordered-threshold Samejima GRM / McCullagh proportional-odds category-likelihood MLE.

    Parameterizes strictly ordered thresholds tau_0 < tau_1 < ... < tau_{K-2} via
      tau_0 = b_0,  tau_c = tau_{c-1} + softplus(d_c) + 1e-4  (c = 1..K-2),
    with P(Y <= c | z) = sigmoid(tau_c - a * z) and exact multinomial category probabilities
      p_k(z) = F_k(z) - F_{k-1}(z).
    Returns the fitted discrimination slope a.
    """
    sd = float(np.std(mu))
    if sd < 1e-12:
        return -np.inf
    z = (mu - float(np.mean(mu))) / sd
    y_int = np.clip(y.astype(np.int64), 0, K - 1)
    n = len(y_int)
    n_cut = K - 1
    assert n_cut >= 1

    # Initialize thresholds from empirical CDF logits (clipped)
    emp_cdf = np.array([float(np.mean(y_int <= c)) for c in range(n_cut)], dtype=np.float64)
    emp_cdf = np.clip(emp_cdf, 0.02, 0.98)
    init_tau = np.log(emp_cdf / (1.0 - emp_cdf))
    # Enforce strictly increasing init_tau
    for c in range(1, n_cut):
        if init_tau[c] <= init_tau[c - 1] + 0.05:
            init_tau[c] = init_tau[c - 1] + 0.05
    theta0 = np.zeros(1 + n_cut, dtype=np.float64)
    theta0[0] = 0.0
    theta0[1] = init_tau[0]
    if n_cut > 1:
        diffs = np.maximum(np.diff(init_tau) - 1e-4, 1e-3)
        theta0[2:] = np.log(np.expm1(diffs))

    idx_n = np.arange(n)

    def nll_and_grad(theta: np.ndarray) -> tuple[float, np.ndarray]:
        a = theta[0]
        b0 = theta[1]
        if n_cut > 1:
            d = theta[2:]
            gaps = _softplus(d) + 1e-4
            tau = np.empty(n_cut, dtype=np.float64)
            tau[0] = b0
            tau[1:] = b0 + np.cumsum(gaps)
            sig_d = _sigmoid(d)
        else:
            tau = np.array([b0], dtype=np.float64)
            sig_d = np.empty(0, dtype=np.float64)

        # eta: (n, n_cut)
        eta = tau[None, :] - a * z[:, None]
        F = _sigmoid(eta)  # (n, n_cut)
        dF_deta = F * (1.0 - F)

        # Padded F_ext: (n, K + 1) with col 0 = 0, col K = 1
        F_ext = np.empty((n, K + 1), dtype=np.float64)
        F_ext[:, 0] = 0.0
        F_ext[:, 1:K] = F
        F_ext[:, K] = 1.0

        p_y = np.clip(F_ext[idx_n, y_int + 1] - F_ext[idx_n, y_int], 1e-12, 1.0)
        nll = -float(np.mean(np.log(p_y))) + 0.5 * lam * float(np.sum(theta * theta))

        # Gradient of -mean(log p_y) w.r.t. F[:, c]
        inv_np = -1.0 / (float(n) * p_y)  # (n,)
        g_eta = np.zeros((n, n_cut), dtype=np.float64)
        # Upper cutpoint c = y_i (when y_i < K - 1) enters with +1
        mask_hi = y_int < n_cut
        if np.any(mask_hi):
            rows = idx_n[mask_hi]
            cols = y_int[mask_hi]
            g_eta[rows, cols] += inv_np[mask_hi] * dF_deta[rows, cols]
        # Lower cutpoint c = y_i - 1 (when y_i > 0) enters with -1
        mask_lo = y_int > 0
        if np.any(mask_lo):
            rows = idx_n[mask_lo]
            cols = y_int[mask_lo] - 1
            g_eta[rows, cols] -= inv_np[mask_lo] * dF_deta[rows, cols]

        g_a = -float(np.sum(g_eta * z[:, None])) + lam * a
        g_tau = np.sum(g_eta, axis=0)  # (n_cut,)
        g_b0 = float(np.sum(g_tau)) + lam * b0
        if n_cut > 1:
            # tau_c depends on gap_j for all c >= j (1-indexed)
            cum_rev = np.cumsum(g_tau[1:][::-1])[::-1]
            g_d = cum_rev * sig_d + lam * theta[2:]
            grad = np.concatenate(([g_a, g_b0], g_d))
        else:
            grad = np.array([g_a, g_b0], dtype=np.float64)
        return nll, grad

    res = minimize(
        nll_and_grad,
        theta0,
        jac=True,
        method="BFGS",
        options={"gtol": 1e-5, "maxiter": 60},
    )
    return float(res.x[0])


def joint_latent_irt_loadings(mu_v: np.ndarray, y_f: np.ndarray) -> np.ndarray:
    """1D SVD latent item-trait loading across J judges + human validation votes, oriented positively with human votes."""
    J, n = mu_v.shape
    rows = np.zeros((J + 1, n), dtype=np.float64)
    valid_j = np.ones(J, dtype=bool)
    for j in range(J):
        sd = float(np.std(mu_v[j]))
        if sd < 1e-12:
            valid_j[j] = False
        else:
            rows[j] = (mu_v[j] - float(np.mean(mu_v[j]))) / sd
    sd_y = float(np.std(y_f))
    if sd_y < 1e-12:
        return np.zeros(J, dtype=np.float64)
    rows[J] = (y_f - float(np.mean(y_f))) / sd_y

    U, S, _ = np.linalg.svd(rows, full_matrices=False)
    sign = 1.0 if U[J, 0] >= 0.0 else -1.0
    loadings = sign * U[:J, 0] * S[0]
    loadings = np.where(valid_j, loadings, -np.inf)
    return loadings


def spherical_score_mean(q: np.ndarray, y: np.ndarray) -> float:
    """Strictly proper bounded Spherical Score: mean_i (q_{i, y_i} / ||q_i||_2) (higher is better)."""
    norms = np.linalg.norm(q, axis=-1)
    probs = q[np.arange(len(y)), y]
    return float(np.mean(probs / np.maximum(norms, 1e-12)))


def predictive_median(q: np.ndarray) -> np.ndarray:
    """Bayes-L1-optimal predictive median: smallest class k with CDF F_k(q) >= 0.5."""
    cdf = np.cumsum(q, axis=-1)
    return np.argmax(cdf >= 0.5 - 1e-12, axis=-1).astype(np.int64)


def weighted_cohen_kappa_from_pred(pred: np.ndarray, y: np.ndarray, K: int, power: int = 1) -> float:
    pred_i = np.clip(pred.astype(np.int64), 0, K - 1)
    y_i = np.clip(y.astype(np.int64), 0, K - 1)
    n = len(y_i)
    O = np.zeros((K, K), dtype=np.float64)
    np.add.at(O, (pred_i, y_i), 1.0 / float(n))
    E = np.outer(O.sum(axis=1), O.sum(axis=0))
    idx = np.arange(K, dtype=np.float64)
    W = (np.abs(idx[:, None] - idx[None, :]) / max(1.0, float(K - 1))) ** power
    denom = float(np.sum(W * E))
    if denom < 1e-12:
        return 0.0
    return float(1.0 - float(np.sum(W * O)) / denom)


def self_uncertainty_vec(q: np.ndarray) -> np.ndarray:
    fq = np.cumsum(q, axis=-1)[..., :-1]
    return np.mean(fq * (1.0 - fq), axis=-1)


def selective_portfolio_risks(
    rps_item: np.ndarray,
    oracle_item: np.ndarray,
    u_item: np.ndarray,
    alphas: tuple[float, ...] = ESCALATION_ALPHAS,
) -> tuple[dict[float, float], float]:
    M = len(rps_item)
    order = np.argsort(-u_item, kind="mergesort")
    r_ord = rps_item[order]
    o_ord = oracle_item[order]
    total_r = float(np.sum(rps_item))
    cum_saved = np.concatenate(([0.0], np.cumsum(r_ord - o_ord)))
    by_a = {}
    for a in alphas:
        k = int(np.floor(a * M))
        by_a[a] = float((total_r - cum_saved[k]) / float(M))
    aurc = float(np.mean(list(by_a.values())))
    return by_a, aurc


def _eval_part_b_one(args: tuple[dict, int, int, int]) -> dict:
    ds, n_budget, reps, splits = args
    Q, H, K = ds["Q"], ds["H"], ds["K"]
    J, N, _ = Q.shape
    vals = np.arange(K, dtype=np.float64)
    mu_Q = np.einsum("jnk,k->jn", Q, vals)
    med_Q = np.stack([predictive_median(Q[j]) for j in range(J)], axis=0)
    clusters = np.asarray(ds["clusters"], dtype=object)
    uniq_cl = sorted(set(clusters.tolist()))
    cl_to_idx = defaultdict(list)
    for i, c in enumerate(clusters.tolist()):
        cl_to_idx[c].append(i)

    seed = 202612400 + (zlib.crc32(ds["name"].encode("utf-8")) % 10000)
    rng = np.random.default_rng(seed)

    rps_all = np.stack([E116.rps_vec(Q[j], H) for j in range(J)], axis=0)
    brier_all = np.stack([E120.brier_vec(Q[j], H) for j in range(J)], axis=0)
    w1_all = np.stack([E120.w1_vec(Q[j], H) for j in range(J)], axis=0)

    rep_nrps = {s: [] for s in COMP_125B}
    rep_w1 = {s: [] for s in COMP_125B}
    rep_brier = {s: [] for s in COMP_125B}

    for _ in range(reps):
        draw_cl = rng.choice(uniq_cl, size=len(uniq_cl), replace=True)
        mult = defaultdict(int)
        for c in draw_cl:
            mult[c] += 1
        u_draw = sorted(mult.keys())

        sp_nrps = {s: [] for s in COMP_125B}
        sp_w1 = {s: [] for s in COMP_125B}
        sp_brier = {s: [] for s in COMP_125B}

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
            med_v = med_Q[:, vi]

            scores = {
                "nrps": np.array([-float(np.mean(E116.rps_vec(Q_v[j], h_val_oh))) for j in range(J)]),
                "exact_ordered_grm_mle": np.array([exact_ordered_grm_mle(mu_v[j], y_val, K) for j in range(J)]),
                "joint_latent_irt_loading": joint_latent_irt_loadings(mu_v, y_f),
                "spherical_proper": np.array([spherical_score_mean(Q_v[j], y_val) for j in range(J)]),
                "median_kappa_lin": np.array([weighted_cohen_kappa_from_pred(med_v[j], y_val, K, power=1) for j in range(J)]),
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
            for s in COMP_125B:
                js = picks[s]
                sp_nrps[s].append(100.0 * (test_r[js] - test_r[j_pr]) / base_test_rps)
                sp_w1[s].append(100.0 * (test_w1[js] - test_w1[j_pr]))
                sp_brier[s].append(100.0 * (test_b[js] - test_b[j_pr]) / base_test_brier)

        if sp_nrps["exact_ordered_grm_mle"]:
            for s in COMP_125B:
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
        "vs_nrps_target_nrps_sp": {s: E118._summ_reps(rep_nrps[s]) for s in COMP_125B},
        "vs_nrps_target_w1_x100": {s: E118._summ_reps(rep_w1[s]) for s in COMP_125B},
        "vs_nrps_target_brier_sp": {s: E118._summ_reps(rep_brier[s]) for s in COMP_125B},
    }


def _eval_part_c_one(args: tuple[dict, int, int, int]) -> dict:
    ds, n_budget, reps, splits = args
    Q, H, C, K = ds["Q"], ds["H"], ds["C"], ds["K"]
    J, N, _ = Q.shape
    R_vec = C.sum(axis=-1).astype(np.float64)
    assert np.all(R_vec >= 2.0), f"Pool {ds['name']} has items with R_i < 2"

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
    u_single = np.stack([self_uncertainty_vec(Q[j]) for j in range(J)], axis=0)
    oracle_plugin_all = self_uncertainty_vec(H)
    oracle_bessel_all = (R_vec / (R_vec - 1.0)) * oracle_plugin_all

    def eval_mix_item_rps_and_u(w: np.ndarray, idx: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        fmix = np.tensordot(w, Fq_all[:, idx, :], axes=([0], [0]))
        fh = Fh_all[idx]
        rps_i = np.mean(fmix * fmix - 2.0 * fmix * fh + fh, axis=-1)
        u_i = np.mean(fmix * (1.0 - fmix), axis=-1)
        return rps_i, u_i

    seed = 202612450 + (zlib.crc32(ds["name"].encode("utf-8")) % 10000)
    rng = np.random.default_rng(seed)

    c_metrics = (
        "bessel_aurc_pr_vs_sp",
        "bessel_aurc_pr_vs_pe",
        "bessel_aurc_simplex_vs_sp",
        "bessel_esc20_pr_vs_sp",
        "bessel_esc20_pr_vs_pe",
        "bessel_esc20_simplex_vs_sp",
        "bessel_esc20_urps_vs_exact_rand20",
        "plugin_esc20_urps_vs_exact_rand20",
    )
    rep_c = {k: [] for k in c_metrics}

    for _ in range(reps):
        draw_cl = rng.choice(uniq_cl, size=len(uniq_cl), replace=True)
        mult = defaultdict(int)
        for c in draw_cl:
            mult[c] += 1
        u_draw = sorted(mult.keys())
        sp_c = {k: [] for k in c_metrics}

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
            rps_qp, u_qp = eval_mix_item_rps_and_u(w_qp, test_idx)

            base_test_p = E116.floor_renorm(H[test_idx].mean(axis=0))
            base_test_rps = float(np.mean(E116.rps_vec(np.broadcast_to(base_test_p, H[test_idx].shape), H[test_idx])))
            test_r_mean = rps_single[:, test_idx].mean(axis=1)

            ob_t = oracle_bessel_all[test_idx]
            op_t = oracle_plugin_all[test_idx]

            by_pr, aurc_pr = selective_portfolio_risks(rps_single[j_pr, test_idx], ob_t, u_single[j_pr, test_idx])
            by_sp, aurc_sp = selective_portfolio_risks(rps_single[j_sp, test_idx], ob_t, u_single[j_sp, test_idx])
            by_pe, aurc_pe = selective_portfolio_risks(rps_single[j_pe, test_idx], ob_t, u_single[j_pe, test_idx])
            by_qp, aurc_qp = selective_portfolio_risks(rps_qp, ob_t, u_qp)
            by_pr_plug, _ = selective_portfolio_risks(rps_single[j_pr, test_idx], op_t, u_single[j_pr, test_idx])

            M = len(test_idx)
            f_exact = float(int(np.floor(0.20 * M))) / float(M)
            rand20_bessel = (1.0 - f_exact) * float(test_r_mean[j_pr]) + f_exact * float(np.mean(ob_t))
            rand20_plugin = (1.0 - f_exact) * float(test_r_mean[j_pr]) + f_exact * float(np.mean(op_t))

            sp_c["bessel_aurc_pr_vs_sp"].append(100.0 * (aurc_sp - aurc_pr) / base_test_rps)
            sp_c["bessel_aurc_pr_vs_pe"].append(100.0 * (aurc_pe - aurc_pr) / base_test_rps)
            sp_c["bessel_aurc_simplex_vs_sp"].append(100.0 * (aurc_sp - aurc_qp) / base_test_rps)
            sp_c["bessel_esc20_pr_vs_sp"].append(100.0 * (by_sp[0.20] - by_pr[0.20]) / base_test_rps)
            sp_c["bessel_esc20_pr_vs_pe"].append(100.0 * (by_pe[0.20] - by_pr[0.20]) / base_test_rps)
            sp_c["bessel_esc20_simplex_vs_sp"].append(100.0 * (by_sp[0.20] - by_qp[0.20]) / base_test_rps)
            sp_c["bessel_esc20_urps_vs_exact_rand20"].append(100.0 * (rand20_bessel - by_pr[0.20]) / base_test_rps)
            sp_c["plugin_esc20_urps_vs_exact_rand20"].append(100.0 * (rand20_plugin - by_pr_plug[0.20]) / base_test_rps)

        if sp_c["bessel_aurc_pr_vs_sp"]:
            for k in c_metrics:
                rep_c[k].append(float(np.mean(sp_c[k])))

    return {
        "pool": ds["name"],
        "family": ds["family"],
        "pool_type": ds["pool_type"],
        "K": K,
        "J": J,
        "N": N,
        "min_raters": float(np.min(R_vec)),
        "median_raters": float(np.median(R_vec)),
        "max_raters": float(np.max(R_vec)),
        "bessel_factor_mean": float(np.mean(R_vec / (R_vec - 1.0))),
        "metrics": {k: E118._summ_reps(rep_c[k]) for k in c_metrics},
    }


def _agg_part_b(rows: list[dict]) -> dict:
    out = {}
    for target_key in ("vs_nrps_target_nrps_sp", "vs_nrps_target_w1_x100", "vs_nrps_target_brier_sp"):
        out[target_key] = {}
        for s in COMP_125B:
            means = [r[target_key][s]["mean"] for r in rows]
            n_pos = sum(1 for m in means if m > 0.0)
            n_sig_pos = sum(1 for r in rows if r[target_key][s]["lo"] > 0.0)
            n_sig_neg = sum(1 for r in rows if r[target_key][s]["hi"] < 0.0)
            out[target_key][s] = {
                "n_pools": len(rows),
                "mean": float(np.mean(means)),
                "median": float(np.median(means)),
                "min": float(np.min(means)),
                "max": float(np.max(means)),
                "n_pos": n_pos,
                "n_sig_pos": n_sig_pos,
                "n_sig_neg": n_sig_neg,
            }
    return out


def _agg_part_c(rows: list[dict]) -> dict:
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
    pools = E118.load_all_local_pools_with_117()
    primary7 = [p for p in pools if p["name"] in PRIMARY_7_NAMES]
    assert len(pools) == 12, f"Expected 12 pools, got {len(pools)}"
    assert len(primary7) == 7, f"Expected 7 primary pools, got {len(primary7)}"

    n_budget = 100
    reps = 80
    splits = 5
    max_workers = min(os.cpu_count() or 4, 8)

    with ProcessPoolExecutor(max_workers=max_workers) as ex:
        rows_b = list(ex.map(_eval_part_b_one, [(p, n_budget, reps, splits) for p in pools]))
        rows_c = list(ex.map(_eval_part_c_one, [(p, n_budget, reps, splits) for p in primary7]))

    dedup11 = [r for r in rows_b if r["pool"] != "exp112_helpsteer2_f5"]
    prim7_b = [r for r in rows_b if r["pool"] in PRIMARY_7_NAMES]
    frontier3_c = [r for r in rows_c if r["pool_type"] == "frontier"]

    out = {
        "experiment": "125_lean_bessel_unbiased_uncertainty_exact_grm_mle_latent_irt_and_spherical_score_start_23Dec2026",
        "config": {
            "n_budget": n_budget,
            "reps": reps,
            "splits": splits,
            "n_pools_part_b": len(rows_b),
            "n_pools_part_c": len(rows_c),
            "comparators_part_b": list(COMP_125B),
            "escalation_alphas": list(ESCALATION_ALPHAS),
        },
        "part_b_exact_grm_irt_spherical_median_kappa": {
            "pools": rows_b,
            "summary_all_12": _agg_part_b(rows_b),
            "summary_dedup_11": _agg_part_b(dedup11),
            "summary_primary_7": _agg_part_b(prim7_b),
        },
        "part_c_bessel_unbiased_selective_aurc": {
            "pools": rows_c,
            "summary_primary_7": _agg_part_c(rows_c),
            "summary_frontier_3": _agg_part_c(frontier3_c),
        },
    }
    out_path = RESULTS_DIR / "exp125_results.json"
    out_path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")

    print("=== Exp 125B (all_12, nRPS sp) ===")
    for s in COMP_125B:
        v = out["part_b_exact_grm_irt_spherical_median_kappa"]["summary_all_12"]["vs_nrps_target_nrps_sp"][s]
        v7 = out["part_b_exact_grm_irt_spherical_median_kappa"]["summary_primary_7"]["vs_nrps_target_nrps_sp"][s]
        w1 = out["part_b_exact_grm_irt_spherical_median_kappa"]["summary_all_12"]["vs_nrps_target_w1_x100"][s]
        br = out["part_b_exact_grm_irt_spherical_median_kappa"]["summary_all_12"]["vs_nrps_target_brier_sp"][s]
        print(
            f"  {s:26s}: all12 nRPS={v['mean']:+6.2f} sp ({v['n_pos']}/12 pos, {v['n_sig_neg']}/12 CI<0) | "
            f"prim7={v7['mean']:+6.2f} sp | W1x100={w1['mean']:+5.2f} | Brier={br['mean']:+6.2f} sp"
        )

    print("\n=== Exp 125C (primary_7, Bessel-unbiased selective AURC) ===")
    for k, v in out["part_c_bessel_unbiased_selective_aurc"]["summary_primary_7"].items():
        vf = out["part_c_bessel_unbiased_selective_aurc"]["summary_frontier_3"][k]
        print(
            f"  {k:36s}: prim7={v['mean']:+6.2f} sp ({v['n_sig_pos']}/7 CI>0, {v['n_sig_neg']}/7 CI<0) | "
            f"frontier3={vf['mean']:+6.2f} sp"
        )


if __name__ == "__main__":
    main()
