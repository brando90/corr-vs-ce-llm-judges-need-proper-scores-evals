#!/usr/bin/env python3
"""Exp 112 leak-free prompt-cluster-disjoint selection scorer (preregistered).

Evaluates multi-company frontier judges on HelpSteer2 (T=240 prompt clusters, N=480 responses,
K=5 grades 0..4) using B=1,000 outer prompt-cluster bootstrap replicates x 50 random 50/50
prompt-cluster-disjoint splits. Supports both full-pool selection and prespecified leak-free
validation-filtered above-base-rate (`val_skill > 0`) selection.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import multiprocessing as mp
import os
from pathlib import Path
import numpy as np
from scipy.stats import kendalltau, pearsonr, rankdata, spearmanr

EXP112_DIR = Path(__file__).resolve().parents[1]
PROB_FLOOR = 1e-6
TIE_TOL = 1e-12
VALUES = np.arange(5, dtype=np.float64)


def floor_renorm(probs: np.ndarray, floor: float = PROB_FLOOR) -> np.ndarray:
    p = np.asarray(probs, dtype=np.float64)
    p = np.clip(p, floor, None)
    return p / p.sum(axis=-1, keepdims=True)


def expected_rps_from_counts(p: np.ndarray, counts: np.ndarray) -> np.ndarray:
    """Expected single-rating normalized RPS in [0, 1] per item (Exp 94/98 convention).

    For one item with forecast p (K,) and empirical vote distribution q = counts / m:
      E_{Y ~ q}[ (1/(K-1)) sum_{c=0}^{K-2} (F_p(c) - 1_{Y <= c})^2 ]
    """
    K = p.shape[-1]
    q = counts / counts.sum(axis=-1, keepdims=True)
    Fp = np.cumsum(p, axis=-1)[..., :-1]  # (..., K-1)
    Fq = np.cumsum(q, axis=-1)[..., :-1]  # (..., K-1)
    # E[(F_p(c) - I_c)^2] = F_p(c)^2 - 2 F_p(c) F_q(c) + F_q(c)
    per_c = Fp * Fp - 2.0 * Fp * Fq + Fq
    return per_c.mean(axis=-1)


def single_vote_rps(p: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Single-rating normalized RPS in [0, 1] for forecast p (..., K) and integer vote y (...)."""
    K = p.shape[-1]
    Fp = np.cumsum(p, axis=-1)[..., :-1]  # (..., K-1)
    # 1_{y <= c} for c = 0..K-2
    c_grid = np.arange(K - 1)
    ind = (y[..., None] <= c_grid).astype(np.float64)
    return np.mean((Fp - ind) ** 2, axis=-1)


def expected_ce_from_counts(p: np.ndarray, counts: np.ndarray) -> np.ndarray:
    q = counts / counts.sum(axis=-1, keepdims=True)
    pf = floor_renorm(p)
    return -np.sum(q * np.log(pf), axis=-1)


def tvd_from_counts(p: np.ndarray, counts: np.ndarray) -> np.ndarray:
    q = counts / counts.sum(axis=-1, keepdims=True)
    return 0.5 * np.sum(np.abs(p - q), axis=-1)


def icc_a1_c1(x: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    """Two-way random single-measure ICC(A,1) and consistency ICC(C,1) for two raters x, y."""
    M = np.column_stack([x, y])
    n, k = M.shape
    mean_row = M.mean(axis=1, keepdims=True)
    mean_col = M.mean(axis=0, keepdims=True)
    grand = M.mean()
    ms_r = k * np.sum((mean_row - grand) ** 2) / max(n - 1, 1)
    ms_c = n * np.sum((mean_col - grand) ** 2) / max(k - 1, 1)
    ss_e = np.sum((M - mean_row - mean_col + grand) ** 2)
    ms_e = ss_e / max((n - 1) * (k - 1), 1)
    denom_a = ms_r + (k - 1) * ms_e + k * (ms_c - ms_e) / n
    denom_c = ms_r + (k - 1) * ms_e
    icc_a1 = float((ms_r - ms_e) / denom_a) if denom_a > 0 else float("nan")
    icc_c1 = float((ms_r - ms_e) / denom_c) if denom_c > 0 else float("nan")
    return icc_a1, icc_c1


def leave_one_vote_out_human_metrics(counts: np.ndarray) -> dict[str, float]:
    """Exact leave-one-vote-out (LOVO) human reference on items with >= 2 votes."""
    m = counts.sum(axis=1)
    mask = m >= 2
    c = counts[mask]
    m_sub = m[mask]
    # For each item, average single-vote RPS when forecasting with remaining m-1 votes
    K = c.shape[1]
    rps_vals = []
    ce_vals = []
    pred_means = []
    obs_means = []
    for row, mi in zip(c, m_sub):
        item_rps = 0.0
        item_ce = 0.0
        for y_val in range(K):
            cnt = int(row[y_val])
            if cnt == 0:
                continue
            rem = row.copy()
            rem[y_val] -= 1
            p_lovo = rem / (mi - 1)
            item_rps += (cnt / mi) * float(single_vote_rps(p_lovo[None, :], np.array([y_val]))[0])
            pf = floor_renorm(p_lovo[None, :])[0]
            item_ce += (cnt / mi) * (-math.log(float(pf[y_val])))
        rps_vals.append(item_rps)
        ce_vals.append(item_ce)
        pred_means.append(float((row / mi) @ VALUES))
        obs_means.append(float((row / mi) @ VALUES))
    return {
        "n_items_ge2": int(mask.sum()),
        "lovo_nrps": float(np.mean(rps_vals)),
        "lovo_ce": float(np.mean(ce_vals)),
    }


def compute_judge_panel(
    judge_names: list[str], P: np.ndarray, counts: np.ndarray
) -> dict[str, dict[str, float]]:
    """Compute Hard Rule 11 metric panel (RPS, CE, TVD, Spearman, Pearson, Kendall, ICC, MAE, bias)."""
    q = counts / counts.sum(axis=1, keepdims=True)
    human_mean = q @ VALUES
    # In-sample pooled base rate
    p_base = q.mean(axis=0, keepdims=True).repeat(len(counts), axis=0)
    p_unif = np.full_like(p_base, 1.0 / counts.shape[1])
    base_rps = float(expected_rps_from_counts(p_base, counts).mean())
    unif_rps = float(expected_rps_from_counts(p_unif, counts).mean())

    panel: dict[str, dict[str, float]] = {}
    for j, name in enumerate(judge_names):
        pj = floor_renorm(P[j])
        nrps = float(expected_rps_from_counts(pj, counts).mean())
        ce = float(expected_ce_from_counts(pj, counts).mean())
        tvd = float(tvd_from_counts(pj, counts).mean())
        j_mean = pj @ VALUES
        sp = float(spearmanr(j_mean, human_mean).statistic)
        pe = float(pearsonr(j_mean, human_mean).statistic)
        kt = float(kendalltau(j_mean, human_mean).statistic)
        ia1, ic1 = icc_a1_c1(j_mean, human_mean)
        mae = float(np.mean(np.abs(j_mean - human_mean)))
        bias = float(np.mean(j_mean - human_mean))
        panel[name] = {
            "nrps": nrps,
            "nrps_skill_sp": 100.0 * (1.0 - nrps / base_rps),
            "ce": ce,
            "tvd": tvd,
            "spearman": sp,
            "pearson": pe,
            "kendall_tau_b": kt,
            "icc_a1": ia1,
            "icc_c1": ic1,
            "mae": mae,
            "mean_bias": bias,
            "judge_mean": float(j_mean.mean()),
            "human_mean": float(human_mean.mean()),
        }
    panel["__in_sample_base_rate__"] = {
        "nrps": base_rps,
        "nrps_skill_sp": 0.0,
        "ce": float(expected_ce_from_counts(p_base, counts).mean()),
        "tvd": float(tvd_from_counts(p_base, counts).mean()),
    }
    panel["__uniform__"] = {
        "nrps": unif_rps,
        "nrps_skill_sp": 100.0 * (1.0 - unif_rps / base_rps),
        "ce": float(expected_ce_from_counts(p_unif, counts).mean()),
        "tvd": float(tvd_from_counts(p_unif, counts).mean()),
    }
    return panel


def _argmin_random_tie(vals: np.ndarray, rng: np.random.Generator) -> int:
    m = np.nanmin(vals)
    cands = np.flatnonzero(np.abs(vals - m) <= TIE_TOL)
    return int(cands[0]) if len(cands) == 1 else int(rng.choice(cands))


def _argmax_random_tie(vals: np.ndarray, rng: np.random.Generator) -> int:
    m = np.nanmax(vals)
    cands = np.flatnonzero(np.abs(vals - m) <= TIE_TOL)
    return int(cands[0]) if len(cands) == 1 else int(rng.choice(cands))


def _vec_pearson(X: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Vectorized Pearson correlation between each row of X (J, n) and y (n,)."""
    yc = y - y.mean()
    y_norm = np.linalg.norm(yc)
    if y_norm <= 1e-15:
        return np.full(X.shape[0], -np.inf, dtype=np.float64)
    Xc = X - X.mean(axis=1, keepdims=True)
    x_norm = np.linalg.norm(Xc, axis=1)
    out = np.full(X.shape[0], -np.inf, dtype=np.float64)
    ok = x_norm > 1e-15
    out[ok] = (Xc[ok] @ yc) / (x_norm[ok] * y_norm)
    return out


def _vec_spearman(X: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Vectorized Spearman correlation between each row of X (J, n) and y (n,)."""
    ry = rankdata(y)
    rX = rankdata(X, axis=1)
    return _vec_pearson(rX, ry)


def dominance_diagnostic(
    judge_names: list[str], P: np.ndarray, counts: np.ndarray, groups: np.ndarray,
    n_draws: int = 2000, seed: int = 202612112
) -> dict:
    """Exp 98 §6 joint-best dominance diagnostic over prompt-cluster bootstrap draws."""
    J = len(judge_names)
    Pf = floor_renorm(P)
    q = counts / counts.sum(axis=1, keepdims=True)
    human_mean = q @ VALUES
    j_means = Pf @ VALUES  # (J, N)
    rps_mat = np.stack([expected_rps_from_counts(Pf[j], counts) for j in range(J)], axis=0)

    uniq_g = np.unique(groups)
    g_to_idx = [np.flatnonzero(groups == g) for g in uniq_g]
    G = len(uniq_g)
    rng = np.random.default_rng(seed)

    joint_wins = np.zeros(J, dtype=int)
    rps_wins = np.zeros(J, dtype=int)
    sp_wins = np.zeros(J, dtype=int)
    pe_wins = np.zeros(J, dtype=int)

    for _ in range(n_draws):
        sampled = rng.integers(0, G, size=G)
        idx = np.concatenate([g_to_idx[g] for g in sampled])
        r_j = rps_mat[:, idx].mean(axis=1)
        sp_j = _vec_spearman(j_means[:, idx], human_mean[idx])
        pe_j = _vec_pearson(j_means[:, idx], human_mean[idx])
        b_r = _argmin_random_tie(r_j, rng)
        b_sp = _argmax_random_tie(sp_j, rng)
        b_pe = _argmax_random_tie(pe_j, rng)
        rps_wins[b_r] += 1
        sp_wins[b_sp] += 1
        pe_wins[b_pe] += 1
        if b_r == b_sp == b_pe:
            joint_wins[b_r] += 1

    max_joint_share = float(joint_wins.max() / n_draws)
    return {
        "n_draws": n_draws,
        "seed": seed,
        "threshold": 0.90,
        "max_joint_best_share": max_joint_share,
        "is_dominant_at_90pct": bool(max_joint_share >= 0.90),
        "per_judge": {
            judge_names[j]: {
                "joint_best_share": float(joint_wins[j] / n_draws),
                "rps_best_share": float(rps_wins[j] / n_draws),
                "spearman_best_share": float(sp_wins[j] / n_draws),
                "pearson_best_share": float(pe_wins[j] / n_draws),
            }
            for j in range(J)
        },
    }


# Spawn-safe worker globals
_G_P: np.ndarray | None = None
_G_MEANS: np.ndarray | None = None
_G_COUNTS: np.ndarray | None = None
_G_Q: np.ndarray | None = None
_G_RPS_TEST: np.ndarray | None = None
_G_CE_TEST: np.ndarray | None = None
_G_TVD_TEST: np.ndarray | None = None
_G_GROUP_ITEMS: list[np.ndarray] | None = None
_G_BUDGETS: tuple[int, ...] = (100,)
_G_N_SPLITS: int = 50
_G_VAL_FILTER_BASE: bool = False


def _init_worker(
    P_floor: np.ndarray,
    counts: np.ndarray,
    groups: np.ndarray,
    budgets: tuple[int, ...],
    n_splits: int,
    val_filter_base: bool,
):
    global _G_P, _G_MEANS, _G_COUNTS, _G_Q, _G_RPS_TEST, _G_CE_TEST, _G_TVD_TEST
    global _G_GROUP_ITEMS, _G_BUDGETS, _G_N_SPLITS, _G_VAL_FILTER_BASE
    _G_P = P_floor
    _G_MEANS = P_floor @ VALUES
    _G_COUNTS = counts
    _G_Q = counts / counts.sum(axis=1, keepdims=True)
    J = P_floor.shape[0]
    _G_RPS_TEST = np.stack([expected_rps_from_counts(P_floor[j], counts) for j in range(J)], axis=0)
    _G_CE_TEST = np.stack([expected_ce_from_counts(P_floor[j], counts) for j in range(J)], axis=0)
    _G_TVD_TEST = np.stack([tvd_from_counts(P_floor[j], counts) for j in range(J)], axis=0)
    uniq_g = np.unique(groups)
    _G_GROUP_ITEMS = [np.flatnonzero(groups == g) for g in uniq_g]
    _G_BUDGETS = budgets
    _G_N_SPLITS = n_splits
    _G_VAL_FILTER_BASE = val_filter_base


def _run_replicate(rep_seed: int) -> dict[int, np.ndarray]:
    """Run one outer prompt-cluster bootstrap replicate x n_splits strictly group-disjoint splits."""
    assert _G_P is not None and _G_MEANS is not None and _G_COUNTS is not None
    assert _G_Q is not None and _G_RPS_TEST is not None and _G_CE_TEST is not None
    assert _G_TVD_TEST is not None and _G_GROUP_ITEMS is not None

    rng = np.random.default_rng(rep_seed)
    J, _, K = _G_P.shape
    G = len(_G_GROUP_ITEMS)

    # Outer cluster bootstrap over unique prompt clusters
    boot_g = rng.integers(0, G, size=G)
    uniq_boot_g, boot_counts = np.unique(boot_g, return_counts=True)
    U = len(uniq_boot_g)

    # Pre-accumulate outputs per budget:
    # [0] sp-pr rps_sp, [1] pe-pr rps_sp, [2] sp-pr ce, [3] pe-pr ce,
    # [4] sp-pr tvd*100, [5] pe-pr tvd*100, [6] pr_regret_sp, [7] sp_regret_sp,
    # [8] pe_regret_sp, [9] pr_oracle_hit, [10] sp_oracle_hit, [11] fallback_rate,
    # [12] min_n_used
    acc = {n_b: np.zeros(13, dtype=np.float64) for n_b in _G_BUDGETS}
    for n_b in _G_BUDGETS:
        acc[n_b][12] = 1e9

    for _ in range(_G_N_SPLITS):
        perm = rng.permutation(U)
        half = U // 2
        val_u = perm[:half]
        test_u = perm[half:]
        val_g = uniq_boot_g[val_u]
        test_g = uniq_boot_g[test_u]
        # Strict prompt-cluster disjointness invariant
        assert len(np.intersect1d(val_g, test_g)) == 0

        # Distinct validation items (sampling n distinct pool items, matching Exp 94/98)
        val_items = np.concatenate([_G_GROUP_ITEMS[g] for g in val_g])
        # Test items with bootstrap cluster multiplicities
        test_items = np.concatenate(
            [np.repeat(_G_GROUP_ITEMS[uniq_boot_g[u]], boot_counts[u]) for u in test_u]
        )

        # Validation-half pooled human base rate -> denominator for test RPS skill points
        p_base_val = _G_Q[val_items].mean(axis=0, keepdims=True)
        base_test_rps = float(
            expected_rps_from_counts(
                np.repeat(p_base_val, len(test_items), axis=0), _G_COUNTS[test_items]
            ).mean()
        )
        test_rps_j = _G_RPS_TEST[:, test_items].mean(axis=1)
        test_ce_j = _G_CE_TEST[:, test_items].mean(axis=1)
        test_tvd_j = _G_TVD_TEST[:, test_items].mean(axis=1)

        # Sample one random human vote per distinct validation item
        cdf = np.cumsum(_G_Q[val_items], axis=1)
        u_rand = rng.random(len(val_items))[:, None]
        y_val_all = np.argmax(u_rand < cdf, axis=1)

        order_val = rng.permutation(len(val_items))

        for n_b in _G_BUDGETS:
            n_use = min(n_b, len(val_items))
            acc[n_b][12] = min(acc[n_b][12], float(n_use))
            sel_local = order_val[:n_use]
            sel_items = val_items[sel_local]
            y_sel = y_val_all[sel_local]

            # Single-rating validation RPS for each judge
            val_rps_j = np.array(
                [single_vote_rps(_G_P[j, sel_items], y_sel).mean() for j in range(J)],
                dtype=np.float64,
            )
            val_sp_j = _vec_spearman(_G_MEANS[:, sel_items], y_sel.astype(np.float64))
            val_pe_j = _vec_pearson(_G_MEANS[:, sel_items], y_sel.astype(np.float64))

            # Optional prespecified leak-free validation-filtered above-base-rate arm
            fallback = 0.0
            if _G_VAL_FILTER_BASE:
                hist = np.bincount(y_sel, minlength=K).astype(np.float64)
                p_val_base = hist / hist.sum()
                val_base_rps = float(
                    single_vote_rps(np.repeat(p_val_base[None, :], n_use, axis=0), y_sel).mean()
                )
                eligible = np.flatnonzero(val_rps_j < val_base_rps)
                if len(eligible) < 2:
                    eligible = np.arange(J)
                    fallback = 1.0
            else:
                eligible = np.arange(J)

            j_pr = int(eligible[_argmin_random_tie(val_rps_j[eligible], rng)])
            j_sp = int(eligible[_argmax_random_tie(val_sp_j[eligible], rng)])
            j_pe = int(eligible[_argmax_random_tie(val_pe_j[eligible], rng)])

            # Oracle within the same eligible pool (cancels in paired diff)
            oracle_rps = float(test_rps_j[eligible].min())
            oracle_j = int(eligible[np.argmin(test_rps_j[eligible])])
            scale = 100.0 / base_test_rps

            reg_pr = (test_rps_j[j_pr] - oracle_rps) * scale
            reg_sp = (test_rps_j[j_sp] - oracle_rps) * scale
            reg_pe = (test_rps_j[j_pe] - oracle_rps) * scale

            acc[n_b][0] += reg_sp - reg_pr
            acc[n_b][1] += reg_pe - reg_pr
            acc[n_b][2] += test_ce_j[j_sp] - test_ce_j[j_pr]
            acc[n_b][3] += test_ce_j[j_pe] - test_ce_j[j_pr]
            acc[n_b][4] += (test_tvd_j[j_sp] - test_tvd_j[j_pr]) * 100.0
            acc[n_b][5] += (test_tvd_j[j_pe] - test_tvd_j[j_pr]) * 100.0
            acc[n_b][6] += reg_pr
            acc[n_b][7] += reg_sp
            acc[n_b][8] += reg_pe
            acc[n_b][9] += 1.0 if j_pr == oracle_j else 0.0
            acc[n_b][10] += 1.0 if j_sp == oracle_j else 0.0
            acc[n_b][11] += fallback

    for n_b in _G_BUDGETS:
        acc[n_b][:12] /= float(_G_N_SPLITS)
    return acc


def summarize_vec(x: np.ndarray) -> dict[str, float]:
    B = len(x)
    mean = float(np.mean(x))
    lo, hi = np.percentile(x, [2.5, 97.5])
    # Exp 94/98 two-sided sign-tail bootstrap p-value with (count+1)/(B+1) floor
    p_le = (int(np.sum(x <= 0.0)) + 1.0) / (B + 1.0)
    p_ge = (int(np.sum(x >= 0.0)) + 1.0) / (B + 1.0)
    p_two = min(1.0, 2.0 * min(p_le, p_ge))
    return {
        "mean": mean,
        "sd": float(np.std(x, ddof=1)) if B > 1 else 0.0,
        "ci95_lo": float(lo),
        "ci95_hi": float(hi),
        "p_two_sided": float(p_two),
    }


def holm_adjust(pvals: list[float]) -> list[float]:
    m = len(pvals)
    order = np.argsort(pvals)
    adj = np.zeros(m, dtype=np.float64)
    running = 0.0
    for rank, idx in enumerate(order):
        val = min(1.0, (m - rank) * pvals[idx])
        running = max(running, val)
        adj[idx] = running
    return [float(v) for v in adj]


def three_bin_verdict(
    sp_stat: dict[str, float],
    pe_stat: dict[str, float],
    p_holm_sp: float,
    p_holm_pe: float,
    alpha: float = 0.05,
    margin_sp: float = 1.0,
) -> str:
    """Apply frozen Exp 112 three-bin decision rule (REFUTED checked before CONFIRMED)."""
    refuted_neg = (sp_stat["mean"] < 0 and p_holm_sp < alpha) or (
        pe_stat["mean"] < 0 and p_holm_pe < alpha
    )
    refuted_absent = (sp_stat["ci95_hi"] < margin_sp) and (pe_stat["ci95_hi"] < margin_sp)
    if refuted_neg or refuted_absent:
        return "REFUTED"
    if (
        sp_stat["mean"] > 0
        and pe_stat["mean"] > 0
        and p_holm_sp < alpha
        and p_holm_pe < alpha
    ):
        return "CONFIRMED"
    return "INCONCLUSIVE"


def run_selection_arm(
    P: np.ndarray,
    counts: np.ndarray,
    groups: np.ndarray,
    budgets: tuple[int, ...] = (25, 100, 200),
    n_reps: int = 1000,
    n_splits: int = 50,
    seed: int = 202612112,
    val_filter_base: bool = False,
    workers: int = 1,
) -> dict:
    Pf = floor_renorm(P)
    rng_seeds = np.random.default_rng(seed)
    rep_seeds = rng_seeds.integers(0, 2**31 - 1, size=n_reps).tolist()

    if workers <= 1:
        _init_worker(Pf, counts, groups, budgets, n_splits, val_filter_base)
        reps = [_run_replicate(s) for s in rep_seeds]
    else:
        ctx = mp.get_context("spawn")
        with ctx.Pool(
            processes=workers,
            initializer=_init_worker,
            initargs=(Pf, counts, groups, budgets, n_splits, val_filter_base),
        ) as pool:
            reps = pool.map(_run_replicate, rep_seeds)

    out = {}
    for n_b in budgets:
        M = np.stack([r[n_b] for r in reps], axis=0)  # (B, 13)
        sp_rps = summarize_vec(M[:, 0])
        pe_rps = summarize_vec(M[:, 1])
        p_holm_sp, p_holm_pe = holm_adjust([sp_rps["p_two_sided"], pe_rps["p_two_sided"]])
        sp_rps["p_holm"] = p_holm_sp
        pe_rps["p_holm"] = p_holm_pe
        out[str(n_b)] = {
            "n_budget": n_b,
            "n_used_min": int(M[:, 12].min()),
            "vs_spearman_nrps_sp": sp_rps,
            "vs_pearson_nrps_sp": pe_rps,
            "vs_spearman_ce_nats": summarize_vec(M[:, 2]),
            "vs_pearson_ce_nats": summarize_vec(M[:, 3]),
            "vs_spearman_tvd_x100": summarize_vec(M[:, 4]),
            "vs_pearson_tvd_x100": summarize_vec(M[:, 5]),
            "mean_regret_pr_sp": float(M[:, 6].mean()),
            "mean_regret_sp_sp": float(M[:, 7].mean()),
            "mean_regret_pe_sp": float(M[:, 8].mean()),
            "share_oracle_pr": float(M[:, 9].mean()),
            "share_oracle_sp": float(M[:, 10].mean()),
            "val_filter_fallback_rate": float(M[:, 11].mean()),
            "verdict": three_bin_verdict(sp_rps, pe_rps, p_holm_sp, p_holm_pe),
        }
    return out


def load_forecasts(manifest: dict, forecast_dir: Path, min_valid_rate: float = 0.95):
    tasks = manifest["tasks"]
    task_ids = [t["task_id"] for t in tasks]
    id_to_idx = {tid: i for i, tid in enumerate(task_ids)}
    N = len(tasks)
    K = int(manifest["k_classes"])

    judge_names = []
    P_list = []
    usability = {}

    for path in sorted(forecast_dir.glob("*.jsonl")):
        jname = path.stem
        mat = np.full((N, K), 1.0 / K, dtype=np.float64)
        valid_ids = set()
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            tid = str(row.get("task_id") or row.get("id"))
            if tid not in id_to_idx:
                continue
            p = row.get("p") or row.get("p_raw")
            if (
                isinstance(p, list)
                and len(p) == K
                and all(isinstance(x, (int, float)) and math.isfinite(x) and x >= 0 for x in p)
                and 0.98 <= sum(p) <= 1.02
            ):
                s = float(sum(p))
                mat[id_to_idx[tid]] = [float(x) / s for x in p]
                valid_ids.add(tid)
        rate = len(valid_ids) / float(N)
        passed = rate >= min_valid_rate
        usability[jname] = {
            "n_valid": len(valid_ids),
            "n_total": N,
            "valid_rate": rate,
            "passed_95pct_gate": passed,
        }
        if passed:
            judge_names.append(jname)
            P_list.append(mat)

    if not P_list:
        raise RuntimeError(f"No usable judges found in {forecast_dir}")
    return judge_names, np.stack(P_list, axis=0), usability


def main() -> int:
    ap = argparse.ArgumentParser(description="Run Exp 112 leak-free prompt-disjoint selection analysis.")
    ap.add_argument("--manifest", default=str(EXP112_DIR / "manifest/exp112_sample_manifest.json"))
    ap.add_argument("--forecasts", default=str(EXP112_DIR / "forecasts"))
    ap.add_argument("--out-dir", default=str(EXP112_DIR / "results"))
    ap.add_argument("--reps", type=int, default=1000)
    ap.add_argument("--splits", type=int, default=50)
    ap.add_argument("--seed", type=int, default=202612112)
    ap.add_argument("--workers", type=int, default=min(8, os.cpu_count() or 1))
    args = ap.parse_args()

    manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    tasks = manifest["tasks"]
    counts = np.array([t["counts"] for t in tasks], dtype=np.float64)
    group_map = {g: i for i, g in enumerate(sorted({t["group_id"] for t in tasks}))}
    groups = np.array([group_map[t["group_id"]] for t in tasks], dtype=int)

    judge_names, P, usability = load_forecasts(manifest, Path(args.forecasts))
    panel = compute_judge_panel(judge_names, P, counts)
    lovo = leave_one_vote_out_human_metrics(counts)
    dom = dominance_diagnostic(judge_names, P, counts, groups, n_draws=2000, seed=args.seed)

    budgets = (25, 100, 200)
    primary_all = run_selection_arm(
        P, counts, groups, budgets=budgets, n_reps=args.reps, n_splits=args.splits,
        seed=args.seed, val_filter_base=False, workers=args.workers,
    )
    sec_val_above_base = run_selection_arm(
        P, counts, groups, budgets=(100,), n_reps=args.reps, n_splits=args.splits,
        seed=args.seed + 1000, val_filter_base=True, workers=args.workers,
    )

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    result = {
        "experiment": manifest["experiment"],
        "n_prompt_clusters": int(manifest["n_prompt_clusters"]),
        "n_tasks": int(manifest["n_tasks"]),
        "n_votes": int(manifest["n_votes"]),
        "n_reps": args.reps,
        "n_splits": args.splits,
        "seed": args.seed,
        "usable_judges": judge_names,
        "usability_gate": usability,
        "human_lovo": lovo,
        "judge_panel": panel,
        "dominance_diagnostic": dom,
        "primary_frontier_all": primary_all,
        "secondary_val_filtered_above_base": sec_val_above_base,
        "headline_verdict_n100": primary_all["100"]["verdict"],
    }
    (out_dir / "exp112_results.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

    # Summary CSV (LF line endings!)
    csv_path = out_dir / "exp112_summary.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow([
            "arm", "n_budget", "n_used_min",
            "sp_nrps_mean", "sp_nrps_lo", "sp_nrps_hi", "sp_p_holm",
            "pe_nrps_mean", "pe_nrps_lo", "pe_nrps_hi", "pe_p_holm",
            "sp_ce_mean", "pe_ce_mean", "sp_tvd_x100_mean", "pe_tvd_x100_mean",
            "val_filter_fallback_rate", "verdict",
        ])
        for arm_name, arm_dict in [
            ("primary_frontier_all", primary_all),
            ("secondary_val_filtered_above_base", sec_val_above_base),
        ]:
            for nb, row in arm_dict.items():
                sp = row["vs_spearman_nrps_sp"]
                pe = row["vs_pearson_nrps_sp"]
                w.writerow([
                    arm_name, nb, row["n_used_min"],
                    f"{sp['mean']:.4f}", f"{sp['ci95_lo']:.4f}", f"{sp['ci95_hi']:.4f}", f"{sp['p_holm']:.4f}",
                    f"{pe['mean']:.4f}", f"{pe['ci95_lo']:.4f}", f"{pe['ci95_hi']:.4f}", f"{pe['p_holm']:.4f}",
                    f"{row['vs_spearman_ce_nats']['mean']:.4f}", f"{row['vs_pearson_ce_nats']['mean']:.4f}",
                    f"{row['vs_spearman_tvd_x100']['mean']:.4f}", f"{row['vs_pearson_tvd_x100']['mean']:.4f}",
                    f"{row['val_filter_fallback_rate']:.4f}", row["verdict"],
                ])
    print(f"DONE Exp 112: headline_verdict_n100={result['headline_verdict_n100']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
