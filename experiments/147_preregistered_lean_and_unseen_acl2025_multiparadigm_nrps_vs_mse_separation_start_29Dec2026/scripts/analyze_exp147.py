#!/usr/bin/env python3
"""Preregistered analyzer for Exp 147B: Multi-Paradigm vs. Homogeneous Frontier Judge Selection
Separating Ordinal nRPS from Expected-Grade MSE on Unseen ACL 2025 Cultural Familiarity Annotations.

Standalone-supplement safe (supports both canonical repo paths and anonymized archive paths).
"""
from __future__ import annotations

import collections
import hashlib
import itertools
import json
import math
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from scipy.stats import kendalltau, norm, pearsonr, spearmanr

EXP_DIR = Path(__file__).resolve().parents[1]
REPO = EXP_DIR.parents[1]
MANIFEST_PATH = EXP_DIR / "data/frozen_items_manifest.json"
RATINGS_PATH = EXP_DIR / "data/human_ratings.json"
FORECAST_DIR = EXP_DIR / "forecasts"
RESULTS_DIR = EXP_DIR / "results"

_CAND_EXP116 = [
    REPO / "experiments/116_prospective_validation_only_pool_diagnostic_and_lodfo_prediction_start_22Dec2026/results/exp116_locked_prospective_model.json",
    REPO / "experiments/exp116/results/exp116_locked_prospective_model.json",
]
EXP116_LOCKED_PATH = next((p for p in _CAND_EXP116 if p.exists()), _CAND_EXP116[0])

K = 5
EPS = 1e-6
N_SPLITS = 1000
N_DRAWS = 5
SEED = 2026122901

# Exact Exp 145 63-map grid (7 slopes x 9 shifts = 63 maps)
EXP145_SLOPES = np.array([0.15, 0.35, 0.6, 1.0, 1.5, 2.2, 3.5], dtype=np.float64)
EXP145_SHIFTS = np.array([-2.0, -1.0, -0.5, -0.25, 0.0, 0.25, 0.5, 1.0, 2.0], dtype=np.float64)
EXP145_GRID = [(float(a), float(d)) for a in EXP145_SLOPES for d in EXP145_SHIFTS]
assert len(EXP145_GRID) == 63


def smooth_simplex(p: np.ndarray) -> np.ndarray:
    """Standard paper smoothing (1 - K * 1e-6) * q + 1e-6 after renormalization."""
    arr = np.maximum(np.asarray(p, dtype=np.float64), 0.0)
    s = np.sum(arr, axis=-1, keepdims=True)
    arr = np.where(s > 0.0, arr / np.maximum(s, 1e-30), 1.0 / K)
    out = (1.0 - K * EPS) * arr + EPS
    return out / np.sum(out, axis=-1, keepdims=True)


def cdf_from_pmf(P: np.ndarray) -> np.ndarray:
    return np.cumsum(P, axis=-1)[..., :-1]


def nrps_vec(Q: np.ndarray, H: np.ndarray) -> np.ndarray:
    return np.mean((cdf_from_pmf(Q) - cdf_from_pmf(H)) ** 2, axis=-1)


def self_uncertainty_rps(H: np.ndarray) -> np.ndarray:
    c = cdf_from_pmf(H)
    return np.mean(c * (1.0 - c), axis=-1)


def indiv_vote_nrps_from_hist(Q: np.ndarray, H: np.ndarray) -> np.ndarray:
    return nrps_vec(Q, H) + self_uncertainty_rps(H)


def sharp_mean_matched_pmf(mu: np.ndarray) -> np.ndarray:
    mu_c = np.clip(np.asarray(mu, dtype=np.float64), 0.0, float(K - 1))
    lo = np.minimum(np.floor(mu_c).astype(np.int64), K - 2)
    w_hi = mu_c - lo
    out = np.zeros((len(mu_c), K), dtype=np.float64)
    idx = np.arange(len(mu_c))
    out[idx, lo] = 1.0 - w_hi
    out[idx, lo + 1] = w_hi
    return smooth_simplex(out)


def sigmoid(x: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-np.clip(x, -30.0, 30.0)))


def cdf_logits(Q: np.ndarray) -> np.ndarray:
    cdf = np.clip(cdf_from_pmf(Q), 1e-6, 1.0 - 1e-6)
    return np.log(cdf / (1.0 - cdf))


def safe_spearman(x: np.ndarray, y: np.ndarray) -> float:
    if np.std(x) < 1e-12 or np.std(y) < 1e-12:
        return 0.0
    v = float(spearmanr(x, y).statistic)
    return 0.0 if math.isnan(v) else v


def safe_pearson(x: np.ndarray, y: np.ndarray) -> float:
    if np.std(x) < 1e-12 or np.std(y) < 1e-12:
        return 0.0
    v = float(pearsonr(x, y).statistic)
    return 0.0 if math.isnan(v) else v


def safe_kendall(x: np.ndarray, y: np.ndarray) -> float:
    if len(x) < 2 or np.std(x) < 1e-12 or np.std(y) < 1e-12:
        return 0.0
    v = float(kendalltau(x, y).statistic)
    return 0.0 if math.isnan(v) else v


def pick_max(scores: np.ndarray, rng: np.random.Generator) -> int:
    m = float(np.max(scores))
    ties = np.flatnonzero(np.abs(scores - m) <= 1e-12)
    if len(ties) == 1:
        return int(ties[0])
    return int(rng.choice(ties))


def holm_adjust(p_vals: list[float]) -> list[float]:
    m = len(p_vals)
    order = sorted(range(m), key=lambda i: p_vals[i])
    adj = [0.0] * m
    running = 0.0
    for rank, idx in enumerate(order):
        running = min(1.0, max(running, (m - rank) * p_vals[idx]))
        adj[idx] = running
    return adj


def summarize_splits(vals: list[float]) -> dict:
    arr = np.asarray(vals, dtype=np.float64)
    n = len(arr)
    n_le0 = int(np.sum(arr <= 0.0))
    n_ge0 = int(np.sum(arr >= 0.0))
    p_raw = min(1.0, 2.0 * (min(n_le0, n_ge0) + 1.0) / (n + 1.0))
    lo, hi = [float(x) for x in np.percentile(arr, [2.5, 97.5])]
    return {
        "mean": float(np.mean(arr)),
        "sd": float(np.std(arr, ddof=1)) if n > 1 else 0.0,
        "ci95_lo": lo,
        "ci95_hi": hi,
        "pos_frac": float(np.mean(arr > 0.0)),
        "n_pos": int(np.sum(arr > 0.0)),
        "n_splits": n,
        "p_raw": float(p_raw),
    }


def fit_cumlogit_2p(Z: np.ndarray, g_obs: np.ndarray, reg: float = 1e-3) -> tuple[float, float]:
    def loss(theta: np.ndarray) -> float:
        a = math.exp(float(np.clip(theta[0], -3.0, 3.0)))
        d = float(np.clip(theta[1], -8.0, 8.0))
        p = sigmoid(a * Z + d)
        return float(np.mean((p - g_obs) ** 2)) + reg * ((theta[0] ** 2) + (d ** 2))

    res = minimize(loss, np.array([0.0, 0.0]), method="BFGS", options={"maxiter": 60})
    return math.exp(float(np.clip(res.x[0], -3.0, 3.0))), float(np.clip(res.x[1], -8.0, 8.0))


def apply_cumlogit_2p_to_pmf(Z: np.ndarray, a: float, d: float) -> np.ndarray:
    cdf = np.maximum.accumulate(sigmoid(a * Z + d), axis=-1)
    pmf = np.zeros((cdf.shape[0], K), dtype=np.float64)
    pmf[:, 0] = cdf[:, 0]
    for c in range(1, K - 1):
        pmf[:, c] = cdf[:, c] - cdf[:, c - 1]
    pmf[:, K - 1] = 1.0 - cdf[:, K - 2]
    return smooth_simplex(pmf)


def fit_mean_only_cumlogit(mu_tr: np.ndarray, g_obs: np.ndarray, reg: float = 1e-3) -> tuple[np.ndarray, float]:
    """Fit 5-class ordinal cumulative-logit map solely from scalar expected grade mu:
    F_c(mu) = sigmoid(alpha_c - beta * mu), with monotone thresholds alpha_0 <= ... <= alpha_3 and beta >= 0.
    Gives any scalar or distributional judge optimal homoscedastic spread around mu!
    """
    init = np.array([-1.5, 0.0, 0.0, 0.0, 0.0], dtype=np.float64)

    def unpack(th: np.ndarray) -> tuple[np.ndarray, float]:
        a0 = float(np.clip(th[0], -8.0, 8.0))
        inc = np.exp(np.clip(th[1:4], -4.0, 4.0))
        alphas = np.array([a0, a0 + inc[0], a0 + inc[0] + inc[1], a0 + inc[0] + inc[1] + inc[2]], dtype=np.float64)
        beta = math.exp(float(np.clip(th[4], -3.0, 3.0)))
        return alphas, beta

    def loss(th: np.ndarray) -> float:
        alphas, beta = unpack(th)
        p = sigmoid(alphas[None, :] - beta * mu_tr[:, None])
        return float(np.mean((p - g_obs) ** 2)) + reg * float(np.sum(th ** 2))

    res = minimize(loss, init, method="BFGS", options={"maxiter": 70})
    return unpack(res.x)


def apply_mean_only_cumlogit(mu_arr: np.ndarray, alphas: np.ndarray, beta: float) -> np.ndarray:
    cdf = np.maximum.accumulate(sigmoid(alphas[None, :] - beta * mu_arr[:, None]), axis=-1)
    pmf = np.zeros((len(mu_arr), K), dtype=np.float64)
    pmf[:, 0] = cdf[:, 0]
    for c in range(1, K - 1):
        pmf[:, c] = cdf[:, c] - cdf[:, c - 1]
    pmf[:, K - 1] = 1.0 - cdf[:, K - 2]
    return smooth_simplex(pmf)


def fit_apply_tertile_dirichlet(mu_tr: np.ndarray, y_tr: np.ndarray, mu_eval: np.ndarray, pseudo: float = 20.0) -> np.ndarray:
    """Exp 142 empirical tertile-binning 1D mean-to-simplex recalibrator with 20 Dirichlet pseudo-votes."""
    marg = np.bincount(y_tr, minlength=K).astype(np.float64)
    marg = marg / max(1.0, float(np.sum(marg)))
    q1, q2 = [float(x) for x in np.quantile(mu_tr, [1.0 / 3.0, 2.0 / 3.0])]
    edges = [-1e9, q1, q2, 1e9]
    bin_pmfs = []
    for b_idx in range(3):
        if b_idx < 2:
            mask = (mu_tr >= edges[b_idx]) & (mu_tr <= edges[b_idx + 1] if b_idx == 0 and q1 == q2 else mu_tr < edges[b_idx + 1])
        else:
            mask = mu_tr >= edges[b_idx]
        cnts = np.bincount(y_tr[mask], minlength=K).astype(np.float64) if np.any(mask) else np.zeros(K)
        pmf_b = (cnts + pseudo * marg) / (float(np.sum(cnts)) + pseudo)
        bin_pmfs.append(smooth_simplex(pmf_b))
    out = np.zeros((len(mu_eval), K), dtype=np.float64)
    for i, m_val in enumerate(mu_eval):
        if m_val < q1 or (q1 == q2 and m_val <= q1):
            out[i] = bin_pmfs[0]
        elif m_val < q2:
            out[i] = bin_pmfs[1]
        else:
            out[i] = bin_pmfs[2]
    return out


def fit_simplex_shrink(Q_v: np.ndarray, h_oh: np.ndarray) -> np.ndarray:
    J = Q_v.shape[0]
    cdfs = cdf_from_pmf(Q_v)
    g = cdf_from_pmf(h_oh)
    r_j = np.mean((cdfs - g[None, :, :]) ** 2, axis=(1, 2))
    best_j = int(np.argmin(r_j))
    w0 = np.full(J, 1.0 / J)
    e_best = np.zeros(J)
    e_best[best_j] = 1.0

    def obj(w: np.ndarray) -> float:
        mix = np.tensordot(w, cdfs, axes=(0, 0))
        return float(np.mean((mix - g) ** 2)) + 0.002 * float(np.sum((w - e_best) ** 2))

    res = minimize(
        obj,
        w0,
        method="SLSQP",
        bounds=[(0.0, 1.0)] * J,
        constraints={"type": "eq", "fun": lambda w: np.sum(w) - 1.0},
        options={"maxiter": 80},
    )
    w = np.clip(res.x, 0.0, 1.0)
    return w / np.sum(w)


def load_company_symmetric_forecasts(items: list[dict], roster_prov: dict) -> tuple[list[str], np.ndarray, dict]:
    """Load forecasts, enforce >=95% usability and 3-paradigm company symmetry, and audit duplicates."""
    N = len(items)
    paradigms = ("scalar", "rubric_conf", "crowd_dist")
    audit = {
        "per_judge_valid": {},
        "per_judge_total_rows": {},
        "per_judge_duplicates": {},
        "usable_companies": [],
        "excluded_companies": {},
    }
    raw_mats: dict[str, np.ndarray] = {}
    valid_fracs: dict[str, float] = {}

    for comp in sorted(roster_prov["companies"].keys()):
        comp_ok = True
        reasons = []
        for par in paradigms:
            jname = f"{comp}__{par}"
            jf = FORECAST_DIR / f"{jname}.jsonl"
            if not jf.exists():
                comp_ok = False
                reasons.append(f"{par}:missing_file")
                audit["per_judge_valid"][jname] = 0
                audit["per_judge_total_rows"][jname] = 0
                audit["per_judge_duplicates"][jname] = 0
                continue
            rows = [json.loads(line) for line in jf.read_text(encoding="utf-8").splitlines() if line.strip()]
            audit["per_judge_total_rows"][jname] = len(rows)
            by_id: dict[str, list[dict]] = collections.defaultdict(list)
            for r in rows:
                by_id[r["item_id"]].append(r)
            audit["per_judge_duplicates"][jname] = sum(len(v) - 1 for v in by_id.values() if len(v) > 1)
            chosen: dict[str, dict] = {}
            for r in rows:
                iid = r["item_id"]
                if iid not in chosen or (r.get("valid") and not chosen[iid].get("valid")):
                    chosen[iid] = r
            mat = np.zeros((N, K), dtype=np.float64)
            v_cnt = 0
            for idx, it in enumerate(items):
                rec = chosen.get(it["item_id"])
                if rec and rec.get("valid") and isinstance(rec.get("p"), list) and len(rec["p"]) == K:
                    v_cnt += 1
                    mat[idx] = smooth_simplex(np.array(rec["p"], dtype=np.float64))
                else:
                    mat[idx] = np.full(K, 1.0 / K)
            audit["per_judge_valid"][jname] = v_cnt
            v_frac = v_cnt / float(N)
            valid_fracs[jname] = v_frac
            raw_mats[jname] = mat
            if v_frac < 0.95:
                comp_ok = False
                reasons.append(f"{par}:valid={v_cnt}/{N}")
        if comp_ok:
            audit["usable_companies"].append(comp)
        else:
            audit["excluded_companies"][comp] = reasons

    min_comp = int(roster_prov.get("min_complete_companies", 3))
    if len(audit["usable_companies"]) < min_comp:
        raise RuntimeError(
            f"Only {len(audit['usable_companies'])} complete companies passed >=95% gate (< {min_comp}): {audit}"
        )

    usable_judges = []
    Q_list = []
    for comp in audit["usable_companies"]:
        for par in paradigms:
            jname = f"{comp}__{par}"
            usable_judges.append(jname)
            Q_list.append(raw_mats[jname])
    return usable_judges, np.stack(Q_list, axis=0), audit


def generate_stratified_prompt_splits(items: list[dict], n_splits: int, seed: int) -> list[tuple[np.ndarray, np.ndarray]]:
    """Generate N_SPLITS country-stratified 50/50 prompt-cluster splits (5 val prompts + 5 test prompts per country)."""
    by_country_prompts: dict[str, list[str]] = collections.defaultdict(list)
    prompt_to_indices: dict[str, list[int]] = collections.defaultdict(list)
    for idx, it in enumerate(items):
        cid = it["prompt_cluster_id"]
        if cid not in prompt_to_indices:
            by_country_prompts[it["country"]].append(cid)
        prompt_to_indices[cid].append(idx)

    countries = sorted(by_country_prompts.keys())
    for c in countries:
        by_country_prompts[c] = sorted(by_country_prompts[c])
        assert len(by_country_prompts[c]) == 10, f"Expected 10 prompts in {c}"

    rng = np.random.default_rng(seed)
    splits = []
    for _ in range(n_splits):
        val_idx, tst_idx = [], []
        for c in countries:
            p_list = by_country_prompts[c]
            perm = rng.permutation(10)
            for pos in perm[:5]:
                val_idx.extend(prompt_to_indices[p_list[int(pos)]])
            for pos in perm[5:]:
                tst_idx.extend(prompt_to_indices[p_list[int(pos)]])
        v_arr = np.array(sorted(val_idx), dtype=np.int64)
        t_arr = np.array(sorted(tst_idx), dtype=np.int64)
        assert len(v_arr) == 100 and len(t_arr) == 100
        assert len(set(v_arr.tolist()) & set(t_arr.tolist())) == 0
        splits.append((v_arr, t_arr))
    return splits


def evaluate_pool(
    pool_name: str,
    judge_names: list[str],
    Q: np.ndarray,
    H: np.ndarray,
    votes_list: list[np.ndarray],
    items: list[dict],
    splits: list[tuple[np.ndarray, np.ndarray]],
    seed_offset: int,
) -> dict:
    """Evaluate 4-test Holm family + fixed-split prompt-cluster bootstrap + joint prompt-cluster bootstrap."""
    J, N, _ = Q.shape
    vals = np.arange(K, dtype=np.float64)
    cuts = np.arange(K - 1, dtype=np.int64)[None, :]
    Q_cdf = cdf_from_pmf(Q)
    mu_Q = np.einsum("jnk,k->jn", Q, vals)
    H_cdf = cdf_from_pmf(H)
    u_all = self_uncertainty_rps(H)
    item_loss = np.stack([indiv_vote_nrps_from_hist(Q[j], H) for j in range(J)], axis=0)

    rng = np.random.default_rng(SEED + seed_offset)
    sp_splits, pe_splits, mse_splits, const_splits = [], [], [], []
    mse_vs_const_splits = []
    pr_losses, sp_losses, pe_losses, mse_losses, const_losses = [], [], [], [], []
    mse_disagree_draws = 0
    sp_disagree_draws = 0
    pe_disagree_draws = 0
    joint_best_draws = 0
    total_draws = 0
    pick_counts_pr = np.zeros(J, dtype=np.int64)
    pick_counts_mse = np.zeros(J, dtype=np.int64)
    pick_counts_sp = np.zeros(J, dtype=np.int64)
    pick_counts_pe = np.zeros(J, dtype=np.int64)

    fixed_split0_boot = None
    split0_val_votes = None

    # Subgroup masks on items: spread_ge2 vs spread_lt2
    spread_mask = np.array([bool(it["spread_ge2"]) for it in items], dtype=bool)
    hi_sp, hi_pe, hi_mse, hi_const = [], [], [], []
    lo_sp, lo_pe, lo_mse, lo_const = [], [], [], []

    for s_idx, (val_idx, tst_idx) in enumerate(splits):
        H_t_cdf = H_cdf[tst_idx]
        u_t = u_all[tst_idx]
        tst_hi = tst_idx[spread_mask[tst_idx]]
        tst_lo = tst_idx[~spread_mask[tst_idx]]

        d_sp, d_pe, d_mse, d_const, d_mc = [], [], [], [], []
        d_hi_sp, d_hi_pe, d_hi_mse, d_hi_c = [], [], [], []
        d_lo_sp, d_lo_pe, d_lo_mse, d_lo_c = [], [], [], []

        for draw_idx in range(N_DRAWS):
            total_draws += 1
            y_v = np.array([votes_list[i][rng.integers(0, len(votes_list[i]))] for i in val_idx], dtype=np.int64)
            if s_idx == 0 and draw_idx == 0:
                split0_val_votes = y_v.copy()
            h_oh = np.eye(K, dtype=np.float64)[y_v]
            g_v = (y_v[:, None] <= cuts).astype(np.float64)
            y_f = y_v.astype(np.float64)

            const_v = smooth_simplex(h_oh.mean(axis=0))
            const_t_vec = np.mean((cdf_from_pmf(const_v)[None, :] - H_t_cdf) ** 2, axis=-1) + u_t
            l_const = float(np.mean(const_t_vec))

            r_v = np.mean((Q_cdf[:, val_idx, :] - g_v[None, :, :]) ** 2, axis=(1, 2))
            sp_v = np.array([safe_spearman(mu_Q[j, val_idx], y_f) for j in range(J)])
            pe_v = np.array([safe_pearson(mu_Q[j, val_idx], y_f) for j in range(J)])
            mse_v = np.mean((mu_Q[:, val_idx] - y_f[None, :]) ** 2, axis=1)

            j_pr = pick_max(-r_v, rng)
            j_sp = pick_max(sp_v, rng)
            j_pe = pick_max(pe_v, rng)
            j_mse = pick_max(-mse_v, rng)

            pick_counts_pr[j_pr] += 1
            pick_counts_mse[j_mse] += 1
            pick_counts_sp[j_sp] += 1
            pick_counts_pe[j_pe] += 1

            if j_pr != j_mse:
                mse_disagree_draws += 1
            if j_pr != j_sp:
                sp_disagree_draws += 1
            if j_pr != j_pe:
                pe_disagree_draws += 1
            if j_pr == j_sp == j_pe == j_mse:
                joint_best_draws += 1

            l_pr = float(np.mean(item_loss[j_pr, tst_idx]))
            l_sp = float(np.mean(item_loss[j_sp, tst_idx]))
            l_pe = float(np.mean(item_loss[j_pe, tst_idx]))
            l_mse = float(np.mean(item_loss[j_mse, tst_idx]))

            pr_losses.append(l_pr)
            sp_losses.append(l_sp)
            pe_losses.append(l_pe)
            mse_losses.append(l_mse)
            const_losses.append(l_const)

            d_sp.append(100.0 * (l_sp - l_pr) / l_const)
            d_pe.append(100.0 * (l_pe - l_pr) / l_const)
            d_mse.append(100.0 * (l_mse - l_pr) / l_const)
            d_const.append(100.0 * (l_const - l_pr) / l_const)
            d_mc.append(100.0 * (l_const - l_mse) / l_const)

            # Subgroup losses
            for sub_idx, acc in ((tst_hi, (d_hi_sp, d_hi_pe, d_hi_mse, d_hi_c)),
                                 (tst_lo, (d_lo_sp, d_lo_pe, d_lo_mse, d_lo_c))):
                if len(sub_idx) > 0:
                    c_sub = float(np.mean(np.mean((cdf_from_pmf(const_v)[None, :] - H_cdf[sub_idx]) ** 2, axis=-1) + u_all[sub_idx]))
                    pr_sub = float(np.mean(item_loss[j_pr, sub_idx]))
                    acc[0].append(100.0 * (float(np.mean(item_loss[j_sp, sub_idx])) - pr_sub) / c_sub)
                    acc[1].append(100.0 * (float(np.mean(item_loss[j_pe, sub_idx])) - pr_sub) / c_sub)
                    acc[2].append(100.0 * (float(np.mean(item_loss[j_mse, sub_idx])) - pr_sub) / c_sub)
                    acc[3].append(100.0 * (c_sub - pr_sub) / c_sub)

            # Fixed-split prompt-cluster bootstrap on Split 0, Draw 0 (50 independent test prompt clusters, B = 10,000)
            if s_idx == 0 and draw_idx == 0:
                tst_clusters = sorted({items[i]["prompt_cluster_id"] for i in tst_idx.tolist()})
                assert len(tst_clusters) == 50
                cl_pos = [[pos for pos, gi in enumerate(tst_idx.tolist()) if items[gi]["prompt_cluster_id"] == cid] for cid in tst_clusters]
                # Average loss per prompt cluster (each cluster has exactly 2 items)
                c_cl = np.array([float(np.mean(const_t_vec[pos])) for pos in cl_pos], dtype=np.float64)
                pr_cl = np.array([float(np.mean(item_loss[j_pr, tst_idx[pos]])) for pos in cl_pos], dtype=np.float64)
                sp_cl = np.array([float(np.mean(item_loss[j_sp, tst_idx[pos]])) for pos in cl_pos], dtype=np.float64)
                pe_cl = np.array([float(np.mean(item_loss[j_pe, tst_idx[pos]])) for pos in cl_pos], dtype=np.float64)
                mse_cl = np.array([float(np.mean(item_loss[j_mse, tst_idx[pos]])) for pos in cl_pos], dtype=np.float64)

                brng = np.random.default_rng(SEED + 999 + seed_offset)
                B = 10000
                bidx = brng.integers(0, len(tst_clusters), size=(B, len(tst_clusters)))
                cb_mean = np.mean(c_cl[bidx], axis=1)
                prb_mean = np.mean(pr_cl[bidx], axis=1)
                fixed_split0_boot = {
                    "n_test_prompt_clusters": len(tst_clusters),
                    "n_test_items": len(tst_idx),
                    "bootstrap_B": B,
                    "selected_judges": {
                        "proper": judge_names[j_pr],
                        "mse": judge_names[j_mse],
                        "spearman": judge_names[j_sp],
                        "pearson": judge_names[j_pe],
                    },
                }
                for k_name, vec_cl in (
                    ("vs_mse_sp", mse_cl),
                    ("vs_spearman_sp", sp_cl),
                    ("vs_pearson_sp", pe_cl),
                    ("vs_constant_sp", c_cl),
                ):
                    arr_b = 100.0 * (np.mean(vec_cl[bidx], axis=1) - prb_mean) / cb_mean
                    pt = float(100.0 * (np.mean(vec_cl) - np.mean(pr_cl)) / np.mean(c_cl))
                    lo_b, hi_b = [float(x) for x in np.percentile(arr_b, [2.5, 97.5])]
                    p_b = min(
                        1.0,
                        2.0
                        * min(
                            (float(np.sum(arr_b <= 0.0)) + 1.0) / (B + 1.0),
                            (float(np.sum(arr_b >= 0.0)) + 1.0) / (B + 1.0),
                        ),
                    )
                    fixed_split0_boot[k_name] = {
                        "point": pt,
                        "ci95_lo": lo_b,
                        "ci95_hi": hi_b,
                        "p_boot": p_b,
                    }
                # Also MSE-selected vs Constant on Split 0
                arr_mc = 100.0 * (cb_mean - np.mean(mse_cl[bidx], axis=1)) / cb_mean
                lo_mc, hi_mc = [float(x) for x in np.percentile(arr_mc, [2.5, 97.5])]
                fixed_split0_boot["mse_selected_vs_constant_sp"] = {
                    "point": float(100.0 * (np.mean(c_cl) - np.mean(mse_cl)) / np.mean(c_cl)),
                    "ci95_lo": lo_mc,
                    "ci95_hi": hi_mc,
                }

        sp_splits.append(float(np.mean(d_sp)))
        pe_splits.append(float(np.mean(d_pe)))
        mse_splits.append(float(np.mean(d_mse)))
        const_splits.append(float(np.mean(d_const)))
        mse_vs_const_splits.append(float(np.mean(d_mc)))

        if d_hi_c:
            hi_sp.append(float(np.mean(d_hi_sp)))
            hi_pe.append(float(np.mean(d_hi_pe)))
            hi_mse.append(float(np.mean(d_hi_mse)))
            hi_const.append(float(np.mean(d_hi_c)))
        if d_lo_c:
            lo_sp.append(float(np.mean(d_lo_sp)))
            lo_pe.append(float(np.mean(d_lo_pe)))
            lo_mse.append(float(np.mean(d_lo_mse)))
            lo_const.append(float(np.mean(d_lo_c)))

    # Joint validation + test prompt-cluster bootstrap on Split 0 (2,000 redraws resampling val clusters & test clusters)
    val0, tst0 = splits[0]
    assert split0_val_votes is not None
    val0_clusters = sorted({items[i]["prompt_cluster_id"] for i in val0.tolist()})
    tst0_clusters = sorted({items[i]["prompt_cluster_id"] for i in tst0.tolist()})
    val0_cl_pos = [[pos for pos, gi in enumerate(val0.tolist()) if items[gi]["prompt_cluster_id"] == cid] for cid in val0_clusters]
    tst0_cl_idx = [[gi for gi in tst0.tolist() if items[gi]["prompt_cluster_id"] == cid] for cid in tst0_clusters]
    jrng = np.random.default_rng(SEED + 7777 + seed_offset)
    j_mse_gains, j_sp_gains, j_pe_gains, j_const_gains = [], [], [], []
    for _ in range(2000):
        vc_draw = jrng.integers(0, len(val0_clusters), size=len(val0_clusters))
        tc_draw = jrng.integers(0, len(tst0_clusters), size=len(tst0_clusters))
        v_pos_flat = [p for c_i in vc_draw for p in val0_cl_pos[int(c_i)]]
        v_items_flat = val0[v_pos_flat]
        yv_flat = split0_val_votes[v_pos_flat]
        t_items_flat = np.array([gi for c_i in tc_draw for gi in tst0_cl_idx[int(c_i)]], dtype=np.int64)

        h_oh_j = np.eye(K, dtype=np.float64)[yv_flat]
        gv_j = (yv_flat[:, None] <= cuts).astype(np.float64)
        yf_j = yv_flat.astype(np.float64)
        const_vj = smooth_simplex(h_oh_j.mean(axis=0))
        lc_j = float(np.mean(np.mean((cdf_from_pmf(const_vj)[None, :] - H_cdf[t_items_flat]) ** 2, axis=-1) + u_all[t_items_flat]))

        rv_j = np.mean((Q_cdf[:, v_items_flat, :] - gv_j[None, :, :]) ** 2, axis=(1, 2))
        spv_j = np.array([safe_spearman(mu_Q[j, v_items_flat], yf_j) for j in range(J)])
        pev_j = np.array([safe_pearson(mu_Q[j, v_items_flat], yf_j) for j in range(J)])
        msev_j = np.mean((mu_Q[:, v_items_flat] - yf_j[None, :]) ** 2, axis=1)

        jp = pick_max(-rv_j, jrng)
        jm = pick_max(-msev_j, jrng)
        js = pick_max(spv_j, jrng)
        je = pick_max(pev_j, jrng)
        lp_j = float(np.mean(item_loss[jp, t_items_flat]))
        j_mse_gains.append(100.0 * (float(np.mean(item_loss[jm, t_items_flat])) - lp_j) / lc_j)
        j_sp_gains.append(100.0 * (float(np.mean(item_loss[js, t_items_flat])) - lp_j) / lc_j)
        j_pe_gains.append(100.0 * (float(np.mean(item_loss[je, t_items_flat])) - lp_j) / lc_j)
        j_const_gains.append(100.0 * (lc_j - lp_j) / lc_j)

    primary = {
        "vs_mse_sp": summarize_splits(mse_splits),
        "vs_spearman_sp": summarize_splits(sp_splits),
        "vs_pearson_sp": summarize_splits(pe_splits),
        "vs_constant_sp": summarize_splits(const_splits),
    }
    keys4 = ("vs_mse_sp", "vs_spearman_sp", "vs_pearson_sp", "vs_constant_sp")
    p_holm = holm_adjust([primary[k]["p_raw"] for k in keys4])
    for k, ph in zip(keys4, p_holm):
        primary[k]["p_holm"] = ph

    mse_vs_c_summary = summarize_splits(mse_vs_const_splits)

    # Frozen decision rules
    beyond_mean_confirmed = bool(
        primary["vs_mse_sp"]["p_holm"] < 0.05
        and primary["vs_mse_sp"]["mean"] >= 1.0
        and fixed_split0_boot["vs_mse_sp"]["p_boot"] < 0.05
    )
    if (
        primary["vs_spearman_sp"]["p_holm"] < 0.05
        and primary["vs_pearson_sp"]["p_holm"] < 0.05
        and primary["vs_spearman_sp"]["mean"] >= 1.0
        and primary["vs_pearson_sp"]["mean"] >= 1.0
    ):
        verdict_corr = "CONFIRMED"
    elif primary["vs_spearman_sp"]["ci95_hi"] < 1.0 and primary["vs_pearson_sp"]["ci95_hi"] < 1.0:
        verdict_corr = "REFUTED"
    else:
        verdict_corr = "INCONCLUSIVE"

    beats_const = bool(primary["vs_constant_sp"]["p_holm"] < 0.05 and primary["vs_constant_sp"]["mean"] > 0.0)
    sign_flip = bool(primary["vs_constant_sp"]["mean"] > 0.0 and mse_vs_c_summary["mean"] < 0.0)

    return {
        "pool_name": pool_name,
        "n_judges": J,
        "judges": judge_names,
        "primary_4test_holm": primary,
        "mse_selected_vs_constant_sp": mse_vs_c_summary,
        "verdict_beyond_mean_vs_mse": "CONFIRMED" if beyond_mean_confirmed else "NOT_CONFIRMED",
        "verdict_relative_vs_corr": verdict_corr,
        "verdict_vs_constant": "BEATS_CONSTANT" if beats_const else "DOES_NOT_BEAT_CONSTANT",
        "deployment_sign_flip_nrps_pos_mse_neg": sign_flip,
        "mean_test_nrps": {
            "proper": float(np.mean(pr_losses)),
            "mse": float(np.mean(mse_losses)),
            "spearman": float(np.mean(sp_losses)),
            "pearson": float(np.mean(pe_losses)),
            "constant": float(np.mean(const_losses)),
        },
        "disagreement_draws": {
            "total_draws": total_draws,
            "nrps_vs_mse": mse_disagree_draws,
            "nrps_vs_mse_frac": mse_disagree_draws / float(total_draws),
            "nrps_vs_spearman": sp_disagree_draws,
            "nrps_vs_pearson": pe_disagree_draws,
            "all4_agree_frac": joint_best_draws / float(total_draws),
        },
        "selection_shares": {
            "proper": {judge_names[j]: round(float(pick_counts_pr[j]) / total_draws, 4) for j in range(J)},
            "mse": {judge_names[j]: round(float(pick_counts_mse[j]) / total_draws, 4) for j in range(J)},
            "spearman": {judge_names[j]: round(float(pick_counts_sp[j]) / total_draws, 4) for j in range(J)},
            "pearson": {judge_names[j]: round(float(pick_counts_pe[j]) / total_draws, 4) for j in range(J)},
        },
        "fixed_split0_prompt_cluster_bootstrap": fixed_split0_boot,
        "joint_split0_prompt_cluster_bootstrap_2000": {
            "vs_mse_sp": summarize_splits(j_mse_gains),
            "vs_spearman_sp": summarize_splits(j_sp_gains),
            "vs_pearson_sp": summarize_splits(j_pe_gains),
            "vs_constant_sp": summarize_splits(j_const_gains),
        },
        "subgroup_high_disagreement_spread_ge2": {
            "vs_mse_sp": summarize_splits(hi_mse),
            "vs_spearman_sp": summarize_splits(hi_sp),
            "vs_pearson_sp": summarize_splits(hi_pe),
            "vs_constant_sp": summarize_splits(hi_const),
        },
        "subgroup_low_disagreement_spread_lt2": {
            "vs_mse_sp": summarize_splits(lo_mse),
            "vs_spearman_sp": summarize_splits(lo_sp),
            "vs_pearson_sp": summarize_splits(lo_pe),
            "vs_constant_sp": summarize_splits(lo_const),
        },
    }


def run_recalibration_and_margin_gate(
    judge_names: list[str],
    Q: np.ndarray,
    H: np.ndarray,
    votes_list: list[np.ndarray],
    items: list[dict],
    splits_100: list[tuple[np.ndarray, np.ndarray]],
) -> dict:
    """Secondary Arm 3:
    (a) 1D Mean-Only Distributional Recalibration (Tertile-Dirichlet & Mean->Cumulative-Logit),
    (b) Cluster-CV3-Pr+2p simplex recalibration vs MSE+2p / Sp+2p / Pe+2p / Simplex-J-Shrink,
        AND Full-Simplex CV3-Pr+2p vs 1D Mean-Only Cumulative-Logit on MSE-selected judge (pure heteroscedastic test!),
    (c) Exact Exp 145 63-map Always, Zero-Margin CV, 60/40 Split (bug-free!), and Cluster-SE Bonferroni Margin Gate
        using prompt-cluster SE over the 50 validation prompt clusters.
    """
    J, N, _ = Q.shape
    vals = np.arange(K, dtype=np.float64)
    cuts = np.arange(K - 1, dtype=np.int64)[None, :]
    mu_Q = np.einsum("jnk,k->jn", Q, vals)
    Z_all = cdf_logits(Q)
    H_cdf = cdf_from_pmf(H)
    u_all = self_uncertainty_rps(H)
    z_bonf = float(norm.ppf(1.0 - 0.05 / J))

    grid_cdfs = np.empty((J, len(EXP145_GRID), N, K - 1), dtype=np.float64)
    for m_idx, (a_m, d_m) in enumerate(EXP145_GRID):
        grid_cdfs[:, m_idx] = np.maximum.accumulate(sigmoid(a_m * Z_all + d_m), axis=-1)
    grid_item_loss = np.mean((grid_cdfs - H_cdf[None, None, :, :]) ** 2, axis=-1) + u_all[None, None, :]

    rng = np.random.default_rng(SEED + 300)
    cv2p_vs_const, cv2p_vs_mse2p, cv2p_vs_sp2p, cv2p_vs_pe2p = [], [], [], []
    cv2p_vs_mse_meancumlogit, cv2p_vs_mse_tertile = [], []
    shrink_vs_raw_pr = []

    al_s, z_s, m_s, s60_s = [], [], [], []
    dep_z, dep_m, dep_60, bnd_h, bad_z, bad_m, bad_60 = [], [], [], [], [], [], []

    for val_idx, tst_idx in splits_100:
        H_t = H[tst_idx]
        H_t_cdf = H_cdf[tst_idx]
        u_t = u_all[tst_idx]

        # Group validation items by prompt_cluster_id (50 clusters of 2 items each)
        val_cids = [items[i]["prompt_cluster_id"] for i in val_idx.tolist()]
        uniq_cids = sorted(set(val_cids))
        assert len(uniq_cids) == 50
        cid_to_fold3 = {c: idx % 3 for idx, c in enumerate(uniq_cids)}
        cid_to_fold5 = {c: idx % 5 for idx, c in enumerate(uniq_cids)}
        fids3 = np.array([cid_to_fold3[c] for c in val_cids], dtype=np.int64)
        fids5 = np.array([cid_to_fold5[c] for c in val_cids], dtype=np.int64)
        cl_groups50 = [[pos for pos, c in enumerate(val_cids) if c == uc] for uc in uniq_cids]

        # First 30 prompt clusters (60 items) vs last 20 prompt clusters (40 items) for cluster-clean 60/40 split!
        fit_cids = set(uniq_cids[:30])
        fit_idx = np.array([pos for pos, c in enumerate(val_cids) if c in fit_cids], dtype=np.int64)
        acc_idx = np.array([pos for pos, c in enumerate(val_cids) if c not in fit_cids], dtype=np.int64)
        assert len(fit_idx) == 60 and len(acc_idx) == 40
        fit_ucids = uniq_cids[:30]
        cid60_to_f5 = {c: idx % 5 for idx, c in enumerate(fit_ucids)}
        fids60 = np.array([cid60_to_f5[val_cids[pos]] for pos in fit_idx], dtype=np.int64)

        d_c, d_m2, d_s2, d_p2, d_mcl, d_mter, d_sh = [], [], [], [], [], [], []
        da, dz, dm, d60 = [], [], [], []

        for draw_idx in range(N_DRAWS):
            y_v = np.array([votes_list[i][rng.integers(0, len(votes_list[i]))] for i in val_idx], dtype=np.int64)
            h_oh = np.eye(K, dtype=np.float64)[y_v]
            g_v = (y_v[:, None] <= cuts).astype(np.float64)
            y_f = y_v.astype(np.float64)
            const_v = smooth_simplex(h_oh.mean(axis=0))
            const_t_loss = float(np.mean(np.mean((cdf_from_pmf(const_v)[None, :] - H_t_cdf) ** 2, axis=-1) + u_t))

            # Run continuous BFGS 2p + 1D Mean-only recalibrators on draw 0 of each split (100 full evaluations)
            if draw_idx == 0:
                oof_2p = np.zeros(J, dtype=np.float64)
                for j in range(J):
                    sq = 0.0
                    Z_jv = Z_all[j, val_idx]
                    for f in range(3):
                        tr = fids3 != f
                        va = ~tr
                        a_f, d_f = fit_cumlogit_2p(Z_jv[tr], g_v[tr])
                        p_va = np.maximum.accumulate(sigmoid(a_f * Z_jv[va] + d_f), axis=-1)
                        sq += float(np.sum((p_va - g_v[va]) ** 2))
                    oof_2p[j] = sq / float(Z_jv.size)

                j_cv2p = pick_max(-oof_2p, rng)
                j_mse = pick_max(-np.mean((mu_Q[:, val_idx] - y_f[None, :]) ** 2, axis=1), rng)
                j_sp = pick_max(np.array([safe_spearman(mu_Q[j, val_idx], y_f) for j in range(J)]), rng)
                j_pe = pick_max(np.array([safe_pearson(mu_Q[j, val_idx], y_f) for j in range(J)]), rng)
                j_raw_pr = pick_max(-np.mean((cdf_from_pmf(Q[:, val_idx]) - g_v[None, :, :]) ** 2, axis=(1, 2)), rng)

                def eval_2p(j_sel: int) -> float:
                    a_s, d_s = fit_cumlogit_2p(Z_all[j_sel, val_idx], g_v)
                    q_t = apply_cumlogit_2p_to_pmf(Z_all[j_sel, tst_idx], a_s, d_s)
                    return float(np.mean(indiv_vote_nrps_from_hist(q_t, H_t)))

                l_cv2p = eval_2p(j_cv2p)
                l_mse2p = eval_2p(j_mse)
                l_sp2p = eval_2p(j_sp)
                l_pe2p = eval_2p(j_pe)

                # 1D Mean-Only recalibrators applied to MSE-selected judge (gives scalar judge optimal homoscedastic spread!)
                al_m, be_m = fit_mean_only_cumlogit(mu_Q[j_mse, val_idx], g_v)
                q_mse_mcl = apply_mean_only_cumlogit(mu_Q[j_mse, tst_idx], al_m, be_m)
                l_mse_mcl = float(np.mean(indiv_vote_nrps_from_hist(q_mse_mcl, H_t)))

                q_mse_ter = fit_apply_tertile_dirichlet(mu_Q[j_mse, val_idx], y_v, mu_Q[j_mse, tst_idx])
                l_mse_ter = float(np.mean(indiv_vote_nrps_from_hist(q_mse_ter, H_t)))

                w_sh = fit_simplex_shrink(Q[:, val_idx], h_oh)
                q_sh_t = smooth_simplex(np.tensordot(w_sh, Q[:, tst_idx], axes=(0, 0)))
                l_sh = float(np.mean(indiv_vote_nrps_from_hist(q_sh_t, H_t)))
                l_raw_pr = float(np.mean(indiv_vote_nrps_from_hist(Q[j_raw_pr, tst_idx], H_t)))

                d_c.append(100.0 * (const_t_loss - l_cv2p) / const_t_loss)
                d_m2.append(100.0 * (l_mse2p - l_cv2p) / const_t_loss)
                d_s2.append(100.0 * (l_sp2p - l_cv2p) / const_t_loss)
                d_p2.append(100.0 * (l_pe2p - l_cv2p) / const_t_loss)
                d_mcl.append(100.0 * (l_mse_mcl - l_cv2p) / const_t_loss)
                d_mter.append(100.0 * (l_mse_ter - l_cv2p) / const_t_loss)
                d_sh.append(100.0 * (l_raw_pr - l_sh) / const_t_loss)

            # Exact Exp 145 63-map policies across all 100 x 5 = 500 draws
            gv_grid_sq = np.mean((grid_cdfs[:, :, val_idx, :] - g_v[None, None, :, :]) ** 2, axis=-1)  # (J, 63, 100)
            oof_loss_j = np.zeros((J, 100), dtype=np.float64)
            oof_const = np.zeros(100, dtype=np.float64)
            for f in range(5):
                tr = fids5 != f
                va = ~tr
                best_m_j = np.argmin(np.mean(gv_grid_sq[:, :, tr], axis=-1), axis=1)
                for j in range(J):
                    oof_loss_j[j, va] = gv_grid_sq[j, best_m_j[j], va]
                c_tr = smooth_simplex(h_oh[tr].mean(axis=0))
                oof_const[va] = np.mean((cdf_from_pmf(c_tr)[None, :] - g_v[va]) ** 2, axis=-1)

            j_win = int(np.argmin(np.mean(oof_loss_j, axis=1)))
            m_refit = int(np.argmin(np.mean(gv_grid_sq[j_win], axis=-1)))
            a_ref, d_ref = EXP145_GRID[m_refit]
            bnd_h.append(
                1.0
                if (a_ref in (EXP145_SLOPES[0], EXP145_SLOPES[-1]) or d_ref in (EXP145_SHIFTS[0], EXP145_SHIFTS[-1]))
                else 0.0
            )
            l_win_t = float(np.mean(grid_item_loss[j_win, m_refit, tst_idx]))

            da.append(100.0 * (const_t_loss - l_win_t) / const_t_loss)
            # Cluster-level SE across the 50 independent validation prompt clusters (Exp 145A Theorem 6!)
            diffs_item = oof_const - oof_loss_j[j_win]
            cl_means = np.array([float(np.mean(diffs_item[g])) for g in cl_groups50], dtype=np.float64)
            mean_gain_oof = float(np.mean(cl_means))
            se_cluster = float(np.std(cl_means, ddof=1) / math.sqrt(len(cl_groups50)))

            use_z = mean_gain_oof > 1e-12
            dep_z.append(1.0 if use_z else 0.0)
            if use_z:
                bad_z.append(1.0 if l_win_t > const_t_loss else 0.0)
            dz.append(100.0 * (const_t_loss - (l_win_t if use_z else const_t_loss)) / const_t_loss)

            use_m = mean_gain_oof > (z_bonf * se_cluster)
            dep_m.append(1.0 if use_m else 0.0)
            if use_m:
                bad_m.append(1.0 if l_win_t > const_t_loss else 0.0)
            dm.append(100.0 * (const_t_loss - (l_win_t if use_m else const_t_loss)) / const_t_loss)

            # Bug-free Policy 4 (60/40 cluster-disjoint split): gv_grid_sq[j60][:, fit_idx] has shape (63, 60)
            oof60 = np.zeros((J, 60), dtype=np.float64)
            for f in range(5):
                tr = fids60 != f
                va = ~tr
                bm60 = np.argmin(np.mean(gv_grid_sq[:, :, fit_idx[tr]], axis=-1), axis=1)
                for j in range(J):
                    oof60[j, va] = gv_grid_sq[j, bm60[j], fit_idx[va]]
            j60 = int(np.argmin(np.mean(oof60, axis=1)))
            sub_60 = gv_grid_sq[j60][:, fit_idx]
            assert sub_60.shape == (len(EXP145_GRID), 60), f"Axis bug guard failed: {sub_60.shape}"
            m60 = int(np.argmin(np.mean(sub_60, axis=1)))
            c60 = smooth_simplex(h_oh[fit_idx].mean(axis=0))
            acc_j = float(np.mean(gv_grid_sq[j60, m60, acc_idx]))
            acc_c = float(np.mean((cdf_from_pmf(c60)[None, :] - g_v[acc_idx]) ** 2))
            use_60 = acc_j < acc_c - 1e-12
            dep_60.append(1.0 if use_60 else 0.0)
            l60_t = float(np.mean(grid_item_loss[j60, m60, tst_idx]))
            if use_60:
                bad_60.append(1.0 if l60_t > const_t_loss else 0.0)
            d60.append(100.0 * (const_t_loss - (l60_t if use_60 else const_t_loss)) / const_t_loss)

        cv2p_vs_const.append(float(np.mean(d_c)))
        cv2p_vs_mse2p.append(float(np.mean(d_m2)))
        cv2p_vs_sp2p.append(float(np.mean(d_s2)))
        cv2p_vs_pe2p.append(float(np.mean(d_p2)))
        cv2p_vs_mse_meancumlogit.append(float(np.mean(d_mcl)))
        cv2p_vs_mse_tertile.append(float(np.mean(d_mter)))
        shrink_vs_raw_pr.append(float(np.mean(d_sh)))

        al_s.append(float(np.mean(da)))
        z_s.append(float(np.mean(dz)))
        m_s.append(float(np.mean(dm)))
        s60_s.append(float(np.mean(d60)))

    m_arr, z_arr, s60_arr = np.array(m_s), np.array(z_s), np.array(s60_s)
    return {
        "cv3_pr2p_vs_constant_sp": summarize_splits(cv2p_vs_const),
        "cv3_pr2p_vs_mse2p_sp": summarize_splits(cv2p_vs_mse2p),
        "cv3_pr2p_vs_sp2p_sp": summarize_splits(cv2p_vs_sp2p),
        "cv3_pr2p_vs_pe2p_sp": summarize_splits(cv2p_vs_pe2p),
        "cv3_pr2p_vs_mse_mean_cumlogit_sp": summarize_splits(cv2p_vs_mse_meancumlogit),
        "cv3_pr2p_vs_mse_mean_tertile_dirichlet_sp": summarize_splits(cv2p_vs_mse_tertile),
        "simplex_shrink_vs_raw_proper_sp": summarize_splits(shrink_vs_raw_pr),
        "exp145_63map_abstention": {
            "always_sp": summarize_splits(al_s),
            "zero_margin_cv_sp": summarize_splits(z_s),
            "cluster_se_margin_sp": summarize_splits(m_s),
            "split_60_40_sp": summarize_splits(s60_s),
            "margin_minus_zero_sp": summarize_splits((m_arr - z_arr).tolist()),
            "margin_minus_60_40_sp": summarize_splits((m_arr - s60_arr).tolist()),
            "deploy_frac_zero": float(np.mean(dep_z)),
            "deploy_frac_margin": float(np.mean(dep_m)),
            "deploy_frac_60_40": float(np.mean(dep_60)),
            "bad_deploy_frac_zero": float(np.mean(bad_z)) if bad_z else 0.0,
            "bad_deploy_frac_margin": float(np.mean(bad_m)) if bad_m else 0.0,
            "bad_deploy_frac_60_40": float(np.mean(bad_60)) if bad_60 else 0.0,
            "boundary_hit_frac_63map": float(np.mean(bnd_h)),
        },
    }


def run_downstream_and_exp116_diagnostic(
    judge_names: list[str],
    Q: np.ndarray,
    H: np.ndarray,
    votes_list: list[np.ndarray],
    items: list[dict],
    splits: list[tuple[np.ndarray, np.ndarray]],
    observed_sp_mean: float,
    observed_pe_mean: float,
) -> tuple[dict, dict]:
    """Secondary Arm 5: Downstream 3-strategy & 9-variant ranking + pass-rate (>=3) MAE + locked Exp 116 diagnostic."""
    J, N, _ = Q.shape
    vals = np.arange(K, dtype=np.float64)
    cuts = np.arange(K - 1, dtype=np.int64)[None, :]
    Q_cdf = cdf_from_pmf(Q)
    mu_Q = np.einsum("jnk,k->jn", Q, vals)
    pass_Q = Q[:, :, 3] + Q[:, :, 4]  # P(score >= 3)
    mu_H = H @ vals
    pass_H = H[:, 3] + H[:, 4]

    strats3 = ["Vanilla", "KB_RAG", "Search_Grounded"]
    variants9 = sorted({it["strategy_variant"] for it in items})

    rng = np.random.default_rng(SEED + 500)
    tau3 = {k: [] for k in ("proper", "mse", "spearman", "pearson")}
    tau9 = {k: [] for k in ("proper", "mse", "spearman", "pearson")}
    mae_pass = {k: [] for k in ("proper", "mse", "spearman", "pearson", "constant")}

    oof_sp_draws, oof_pe_draws, oof_mse_draws = [], [], []

    for s_idx, (val_idx, tst_idx) in enumerate(splits):
        val_cids = [items[i]["prompt_cluster_id"] for i in val_idx.tolist()]
        uniq_cids = sorted(set(val_cids))
        cid_to_f5 = {c: idx % 5 for idx, c in enumerate(uniq_cids)}
        fids5 = np.array([cid_to_f5[c] for c in val_cids], dtype=np.int64)

        for draw_idx in range(N_DRAWS):
            y_v = np.array([votes_list[i][rng.integers(0, len(votes_list[i]))] for i in val_idx], dtype=np.int64)
            h_oh = np.eye(K, dtype=np.float64)[y_v]
            g_v = (y_v[:, None] <= cuts).astype(np.float64)
            y_f = y_v.astype(np.float64)
            const_v = smooth_simplex(h_oh.mean(axis=0))

            r_v = np.mean((Q_cdf[:, val_idx, :] - g_v[None, :, :]) ** 2, axis=(1, 2))
            sp_v = np.array([safe_spearman(mu_Q[j, val_idx], y_f) for j in range(J)])
            pe_v = np.array([safe_pearson(mu_Q[j, val_idx], y_f) for j in range(J)])
            mse_v = np.mean((mu_Q[:, val_idx] - y_f[None, :]) ** 2, axis=1)

            picks = {
                "proper": pick_max(-r_v, rng),
                "mse": pick_max(-mse_v, rng),
                "spearman": pick_max(sp_v, rng),
                "pearson": pick_max(pe_v, rng),
            }

            true_pass_rate = float(np.mean(pass_H[tst_idx]))
            mae_pass["constant"].append(100.0 * abs(float(const_v[3] + const_v[4]) - true_pass_rate))

            # 3-strategy & 9-variant test means
            s3_pos = [[gi for gi in tst_idx.tolist() if items[gi]["strategy_group"] == s] for s in strats3]
            v9_pos = [
                [gi for gi in tst_idx.tolist() if items[gi]["strategy_variant"] == v]
                for v in variants9
                if any(items[gi]["strategy_variant"] == v for gi in tst_idx.tolist())
            ]
            true_s3 = np.array([float(np.mean(mu_H[pos])) for pos in s3_pos])
            true_v9 = np.array([float(np.mean(mu_H[pos])) for pos in v9_pos])

            for k_sel, j_sel in picks.items():
                mae_pass[k_sel].append(100.0 * abs(float(np.mean(pass_Q[j_sel, tst_idx])) - true_pass_rate))
                pred_s3 = np.array([float(np.mean(mu_Q[j_sel, pos])) for pos in s3_pos])
                pred_v9 = np.array([float(np.mean(mu_Q[j_sel, pos])) for pos in v9_pos])
                tau3[k_sel].append(safe_kendall(pred_s3, true_s3))
                tau9[k_sel].append(safe_kendall(pred_v9, true_v9))

            # 5-fold validation-only OOF diagnostic (first 200 splits x 5 draws = 1,000 draws)
            if s_idx < 200:
                fold_sp, fold_pe, fold_mse = [], [], []
                for f in range(5):
                    tr = fids5 != f
                    va = ~tr
                    vi_tr = val_idx[tr]
                    vi_va = val_idx[va]
                    g_tr, g_va = g_v[tr], g_v[va]
                    yf_tr = y_f[tr]
                    c_tr = smooth_simplex(h_oh[tr].mean(axis=0))
                    c_va_loss = float(np.mean((cdf_from_pmf(c_tr)[None, :] - g_va) ** 2))
                    if c_va_loss <= 1e-12:
                        continue
                    r_tr = np.mean((Q_cdf[:, vi_tr, :] - g_tr[None, :, :]) ** 2, axis=(1, 2))
                    sp_tr = np.array([safe_spearman(mu_Q[j, vi_tr], yf_tr) for j in range(J)])
                    pe_tr = np.array([safe_pearson(mu_Q[j, vi_tr], yf_tr) for j in range(J)])
                    mse_tr = np.mean((mu_Q[:, vi_tr] - yf_tr[None, :]) ** 2, axis=1)

                    jp_f = pick_max(-r_tr, rng)
                    js_f = pick_max(sp_tr, rng)
                    je_f = pick_max(pe_tr, rng)
                    jm_f = pick_max(-mse_tr, rng)

                    lp_va = float(np.mean((Q_cdf[jp_f, vi_va, :] - g_va) ** 2))
                    ls_va = float(np.mean((Q_cdf[js_f, vi_va, :] - g_va) ** 2))
                    le_va = float(np.mean((Q_cdf[je_f, vi_va, :] - g_va) ** 2))
                    lm_va = float(np.mean((Q_cdf[jm_f, vi_va, :] - g_va) ** 2))
                    fold_sp.append(100.0 * (ls_va - lp_va) / c_va_loss)
                    fold_pe.append(100.0 * (le_va - lp_va) / c_va_loss)
                    fold_mse.append(100.0 * (lm_va - lp_va) / c_va_loss)
                if fold_sp:
                    oof_sp_draws.append(float(np.mean(fold_sp)))
                    oof_pe_draws.append(float(np.mean(fold_pe)))
                    oof_mse_draws.append(float(np.mean(fold_mse)))

    downstream = {
        "kendall_tau_3_strategies": {k: float(np.mean(v)) for k, v in tau3.items()},
        "kendall_tau_9_variants": {k: float(np.mean(v)) for k, v in tau9.items()},
        "pass_rate_ge3_mae_pp": {k: float(np.mean(v)) for k, v in mae_pass.items()},
    }

    oof_sp_mean = float(np.mean(oof_sp_draws))
    oof_pe_mean = float(np.mean(oof_pe_draws))
    oof_mse_mean = float(np.mean(oof_mse_draws))

    locked_sha = hashlib.sha256(EXP116_LOCKED_PATH.read_bytes()).hexdigest() if EXP116_LOCKED_PATH.exists() else "unavailable"
    pred_sp_1f, pred_pe_1f = None, None
    if EXP116_LOCKED_PATH.exists():
        locked = json.loads(EXP116_LOCKED_PATH.read_text(encoding="utf-8"))
        msp = locked["vs_spearman"]["locked_model_1feat"]
        mpe = locked["vs_pearson"]["locked_model_1feat"]
        pred_sp_1f = float(msp["w_oof"] * oof_sp_mean + msp["b"])
        pred_pe_1f = float(mpe["w_oof"] * oof_pe_mean + mpe["b"])

    diag = {
        "exp116_locked_sha256": locked_sha,
        "direct_oof_vs_mse_sp": oof_mse_mean,
        "direct_oof_vs_spearman_sp": oof_sp_mean,
        "direct_oof_vs_pearson_sp": oof_pe_mean,
        "locked_1feat_pred_vs_spearman_sp": pred_sp_1f,
        "locked_1feat_pred_vs_pearson_sp": pred_pe_1f,
        "observed_test_vs_spearman_sp": observed_sp_mean,
        "observed_test_vs_pearson_sp": observed_pe_mean,
        "direct_oof_regime_match_sp": bool((oof_sp_mean > 1.0) == (observed_sp_mean > 1.0)),
        "direct_oof_regime_match_pe": bool((oof_pe_mean > 1.0) == (observed_pe_mean > 1.0)),
        "locked_1feat_regime_match_sp": bool((pred_sp_1f > 1.0) == (observed_sp_mean > 1.0)) if pred_sp_1f is not None else None,
        "locked_1feat_regime_match_pe": bool((pred_pe_1f > 1.0) == (observed_pe_mean > 1.0)) if pred_pe_1f is not None else None,
    }
    return downstream, diag


def main() -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    ratings = json.loads(RATINGS_PATH.read_text(encoding="utf-8"))
    roster_prov = json.loads((EXP_DIR / "roster_provenance.json").read_text(encoding="utf-8"))
    items = ratings["items"]
    N = len(items)
    votes_list = [np.array(it["votes_0to4"], dtype=np.int64) for it in items]
    H = np.array([np.array(it["counts_0to4"], dtype=np.float64) / float(it["n_valid_votes"]) for it in items], dtype=np.float64)
    vals = np.arange(K, dtype=np.float64)

    usable_judges, Q_all, usability_audit = load_company_symmetric_forecasts(items, roster_prov)
    J_all = len(usable_judges)

    # Full-sample baselines & Bessel-unbiased population ceilings
    vote_weights = np.array([it["n_valid_votes"] for it in items], dtype=np.float64)
    pooled_counts = np.sum([np.array(it["counts_0to4"], dtype=np.float64) for it in items], axis=0)
    b_full = smooth_simplex(pooled_counts / np.sum(pooled_counts))
    const_full_nrps = float(np.mean(indiv_vote_nrps_from_hist(np.broadcast_to(b_full, (N, K)), H)))
    bessel_truthful_nrps = float(np.mean((vote_weights / (vote_weights - 1.0)) * self_uncertainty_rps(H)))
    human_means = H @ vals

    # Per-judge raw metrics across all 200 items (using individual-vote MSE too!)
    per_judge = {}
    for j, jname in enumerate(usable_judges):
        q_j = Q_all[j]
        mu_j = q_j @ vals
        raw_nrps = float(np.mean(indiv_vote_nrps_from_hist(q_j, H)))
        skill_sp = 100.0 * (const_full_nrps - raw_nrps) / const_full_nrps
        sp_item = safe_spearman(mu_j, human_means)
        pe_item = safe_pearson(mu_j, human_means)
        # Both item-mean MSE and individual-vote MSE (averaged over votes per item, then over items)
        mse_item_mean = float(np.mean((mu_j - human_means) ** 2))
        mse_indiv_vote = float(
            np.mean([float(np.mean((mu_j[i] - votes_list[i].astype(np.float64)) ** 2)) for i in range(N)])
        )
        q_sharp = sharp_mean_matched_pmf(mu_j)
        sharp_nrps = float(np.mean(indiv_vote_nrps_from_hist(q_sharp, H)))
        disp_gain_sp = 100.0 * (sharp_nrps - raw_nrps) / const_full_nrps
        per_judge[jname] = {
            "paradigm": jname.split("__")[-1],
            "company": "__".join(jname.split("__")[:-1]),
            "valid_items": usability_audit["per_judge_valid"][jname],
            "raw_nrps": raw_nrps,
            "skill_vs_const_sp": skill_sp,
            "spearman_vs_item_mean": sp_item,
            "pearson_vs_item_mean": pe_item,
            "mse_vs_item_mean": mse_item_mean,
            "mse_vs_indiv_vote": mse_indiv_vote,
            "dispersion_gain_vs_sharp_sp": disp_gain_sp,
            "mean_forecast_entropy_nats": float(np.mean(-np.sum(q_j * np.log(np.clip(q_j, 1e-12, 1.0)), axis=-1))),
        }

    # Generate 1,000 country-stratified prompt-cluster-disjoint 50/50 splits
    splits_1000 = generate_stratified_prompt_splits(items, N_SPLITS, SEED)

    # 1. Primary Pool-All (scalar + rubric_conf + crowd_dist)
    res_all = evaluate_pool("Pool-All", usable_judges, Q_all, H, votes_list, items, splits_1000, seed_offset=0)

    # 2. Secondary Arm 1a: Pool-SimplexOnly (rubric_conf + crowd_dist ONLY, zero 2-point scalar embeddings!)
    simplex_idx = [i for i, jn in enumerate(usable_judges) if not jn.endswith("__scalar")]
    res_simplex = evaluate_pool(
        "Pool-SimplexOnly",
        [usable_judges[i] for i in simplex_idx],
        Q_all[simplex_idx],
        H,
        votes_list,
        items,
        splits_1000,
        seed_offset=10,
    )

    # 3. Secondary Arm 1b: Pool-CrowdOnly (crowd_dist ONLY — homogeneous-prompt Exp 144/146 control!)
    crowd_idx = [i for i, jn in enumerate(usable_judges) if jn.endswith("__crowd_dist")]
    res_crowd = evaluate_pool(
        "Pool-CrowdOnly",
        [usable_judges[i] for i in crowd_idx],
        Q_all[crowd_idx],
        H,
        votes_list,
        items,
        splits_1000,
        seed_offset=20,
    )

    # 4. Secondary Arm 2: All 252 = C(10, 5) exact 5-country validation / 5-country test splits (0% rater/prompt/country overlap!)
    countries = sorted({it["country"] for it in items})
    assert len(countries) == 10
    country_splits = []
    for val_countries in itertools.combinations(countries, 5):
        vc_set = set(val_countries)
        v_idx = np.array([i for i, it in enumerate(items) if it["country"] in vc_set], dtype=np.int64)
        t_idx = np.array([i for i, it in enumerate(items) if it["country"] not in vc_set], dtype=np.int64)
        # Verify 0% rater overlap
        v_raters = {rh for i in v_idx.tolist() for rh in items[i]["rater_hashes"]}
        t_raters = {rh for i in t_idx.tolist() for rh in items[i]["rater_hashes"]}
        assert len(v_raters & t_raters) == 0, "Rater overlap across countries!"
        country_splits.append((v_idx, t_idx))
    assert len(country_splits) == 252

    ood_all = evaluate_pool("CountryDisjoint-Pool-All", usable_judges, Q_all, H, votes_list, items, country_splits, seed_offset=30)
    ood_simplex = evaluate_pool(
        "CountryDisjoint-Pool-SimplexOnly",
        [usable_judges[i] for i in simplex_idx],
        Q_all[simplex_idx],
        H,
        votes_list,
        items,
        country_splits,
        seed_offset=40,
    )
    ood_crowd = evaluate_pool(
        "CountryDisjoint-Pool-CrowdOnly",
        [usable_judges[i] for i in crowd_idx],
        Q_all[crowd_idx],
        H,
        votes_list,
        items,
        country_splits,
        seed_offset=50,
    )

    # 5. Secondary Arm 3: Matched Distributional Recalibration & Repaired Exp 145 63-Map Margin Gate (first 100 splits)
    recal_res = run_recalibration_and_margin_gate(usable_judges, Q_all, H, votes_list, items, splits_1000[:100])

    # 6. Secondary Arm 5: Downstream decisions & Exp 116 diagnostic on Pool-All
    downstream_res, exp116_diag = run_downstream_and_exp116_diagnostic(
        usable_judges,
        Q_all,
        H,
        votes_list,
        items,
        splits_1000,
        observed_sp_mean=res_all["primary_4test_holm"]["vs_spearman_sp"]["mean"],
        observed_pe_mean=res_all["primary_4test_holm"]["vs_pearson_sp"]["mean"],
    )

    summary = {
        "experiment": 147,
        "corpus": "google-research-datasets/cultural_familiarity_annotations",
        "corpus_commit": ratings["corpus_commit"],
        "corpus_license": "Apache-2.0",
        "n_items": N,
        "n_prompt_clusters": 100,
        "n_countries": 10,
        "total_valid_votes": ratings["total_valid_votes"],
        "distinct_raters": ratings["distinct_raters"],
        "n_splits": N_SPLITS,
        "n_draws_per_split": N_DRAWS,
        "n_usable_companies": len(usability_audit["usable_companies"]),
        "n_usable_judges": J_all,
        "usable_companies": usability_audit["usable_companies"],
        "usable_judges": usable_judges,
        "usability_audit": usability_audit,
        "full_sample_reference": {
            "constant_nrps": const_full_nrps,
            "bessel_unbiased_truthful_nrps": bessel_truthful_nrps,
            "bessel_unbiased_truthful_skill_sp": 100.0 * (const_full_nrps - bessel_truthful_nrps) / const_full_nrps,
        },
        "per_judge_raw": per_judge,
        "verdict_beyond_mean_vs_mse": res_all["verdict_beyond_mean_vs_mse"],
        "verdict_relative_vs_corr": res_all["verdict_relative_vs_corr"],
        "verdict_vs_constant": res_all["verdict_vs_constant"],
        "deployment_sign_flip_nrps_pos_mse_neg": res_all["deployment_sign_flip_nrps_pos_mse_neg"],
        "primary_pool_all": res_all,
        "secondary_pool_simplex_only": res_simplex,
        "secondary_pool_crowd_only": res_crowd,
        "secondary_country_rater_disjoint_252splits": {
            "pool_all": ood_all["primary_4test_holm"],
            "pool_all_mse_vs_const_sp": ood_all["mse_selected_vs_constant_sp"],
            "pool_simplex_only": ood_simplex["primary_4test_holm"],
            "pool_crowd_only": ood_crowd["primary_4test_holm"],
        },
        "secondary_recalibration_and_margin_gate": recal_res,
        "secondary_downstream": downstream_res,
        "secondary_prospective_exp116": exp116_diag,
    }

    out_json = RESULTS_DIR / "exp147_results.json"
    out_json.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "n_usable_judges": J_all,
                "verdict_beyond_mean_vs_mse": summary["verdict_beyond_mean_vs_mse"],
                "verdict_relative_vs_corr": summary["verdict_relative_vs_corr"],
                "verdict_vs_constant": summary["verdict_vs_constant"],
                "deployment_sign_flip": summary["deployment_sign_flip_nrps_pos_mse_neg"],
                "pool_all_vs_mse_sp": res_all["primary_4test_holm"]["vs_mse_sp"],
                "pool_all_vs_sp_sp": res_all["primary_4test_holm"]["vs_spearman_sp"],
                "pool_all_vs_pe_sp": res_all["primary_4test_holm"]["vs_pearson_sp"],
                "pool_all_vs_const_sp": res_all["primary_4test_holm"]["vs_constant_sp"],
                "pool_all_mse_vs_const_sp": res_all["mse_selected_vs_constant_sp"],
                "pool_simplex_vs_mse_sp": res_simplex["primary_4test_holm"]["vs_mse_sp"],
                "pool_crowd_vs_mse_sp": res_crowd["primary_4test_holm"]["vs_mse_sp"],
                "ood_252_all_vs_mse_sp": ood_all["primary_4test_holm"]["vs_mse_sp"],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
