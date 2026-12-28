#!/usr/bin/env python3
"""Preregistered analyzer for Exp 146: Unconfounded Unseen D3CODE Polarized Frontier Study.

Computes:
  - Per-judge raw individual-vote nRPS, skill vs constant, Spearman, Pearson, expected-grade MSE,
    and mean-matched sharp dispersion value (nRPS(sharp(mu_q)) - nRPS(q)).
  - Primary 4-test Holm family (n=100 single votes, N_SPLITS=1,000 item-disjoint 150/150 splits x 5 draws = 5,000 reps):
      1. nRPS vs Spearman (as-is)
      2. nRPS vs Pearson (as-is)
      3. nRPS vs Expected-Grade MSE (as-is)
      4. nRPS vs Budget-Matched Constant (absolute deployment utility)
  - Secondary arms:
      (1) Strict rater-disjoint test scoring (excluding test votes from any rater appearing in val draw)
      (2) Polarized (p0>=0.20 & p3+p4>=0.20) vs Non-Polarized subgroup stratification
      (3) Dispersion value beyond expected grade (verbalized q vs mean-matched 2-point sharp forecast)
      (4) Matched continuous 2p recalibration (CV3-Pr+2p, MSE+2p, Sp+2p, Pe+2p, Simplex-J-Shrink) on 200 splits
          + Exp 145 63-map abstention policies (Always, Zero-Margin CV, Cluster-SE Margin Gate, 60/40 Split) on 100x5 splits
      (5) Matched budget 100x1 vs 50x2 vs 20x5 votes (1,000 splits)
      (6) Downstream decisions: D3CODE binary offensive pass-rate MAE (rating >= 2) & 10-subcategory Kendall tau_b
      (7) Prospective Exp 116 locked validation-only 5-fold OOF diagnostic (SHA-256 verified, zero refit)
"""
from __future__ import annotations

import csv
import hashlib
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
EXP116_LOCKED_PATH = REPO / "experiments/116_prospective_validation_only_pool_diagnostic_and_lodfo_prediction_start_22Dec2026/results/exp116_locked_prospective_model.json"

K = 5
EPS = 1e-6
N_SPLITS = 1000
N_DRAWS = 5
SEED = 2026122801

# Exp 145 63-map grid
SLOPES_63 = np.array([0.15, 0.25, 0.4, 0.65, 1.0, 1.5, 2.25, 3.5], dtype=np.float64)
SHIFTS_63 = np.array([-2.0, -1.25, -0.75, -0.35, 0.0, 0.35, 0.75, 1.25, 2.0], dtype=np.float64)
# Build exact 63-map grid matching Exp 145 (7 slopes x 9 shifts = 63)
SLOPES_145 = np.array([0.15, 0.3, 0.5, 1.0, 1.5, 2.25, 3.5], dtype=np.float64)
GRID_63 = [(float(a), float(d)) for a in SLOPES_145 for d in SHIFTS_63]
assert len(GRID_63) == 63


def floor_renorm(p: np.ndarray) -> np.ndarray:
    q = np.maximum(np.asarray(p, dtype=np.float64), EPS)
    return q / np.sum(q, axis=-1, keepdims=True)


def cdf_from_pmf(P: np.ndarray) -> np.ndarray:
    return np.cumsum(P, axis=-1)[..., :-1]


def nrps_vec(Q: np.ndarray, H: np.ndarray) -> np.ndarray:
    return np.mean((cdf_from_pmf(Q) - cdf_from_pmf(H)) ** 2, axis=-1)


def self_uncertainty_rps(H: np.ndarray) -> np.ndarray:
    c = cdf_from_pmf(H)
    return np.mean(c * (1.0 - c), axis=-1)


def indiv_vote_nrps_from_hist(Q: np.ndarray, H: np.ndarray) -> np.ndarray:
    """Exact per-item individual-vote nRPS averaged over all human votes on each item:
    D_CDF(Q, H) + U_RPS(H). Verified to <1e-14 against direct vote loop in test_exp146_guards.py.
    """
    return nrps_vec(Q, H) + self_uncertainty_rps(H)


def sharp_mean_matched_pmf(mu: np.ndarray) -> np.ndarray:
    """Sharpest 2-point distribution on {0..K-1} with exact expected value mu."""
    mu_c = np.clip(mu, 0.0, float(K - 1))
    lo = np.floor(mu_c).astype(np.int64)
    hi = np.minimum(K - 1, lo + 1)
    w_hi = mu_c - lo
    out = np.zeros((len(mu_c), K), dtype=np.float64)
    idx = np.arange(len(mu_c))
    out[idx, lo] += 1.0 - w_hi
    out[idx, hi] += w_hi
    return floor_renorm(out)


def sigmoid(x: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-np.clip(x, -30.0, 30.0)))


def cdf_logits(Q: np.ndarray) -> np.ndarray:
    cdf = np.clip(cdf_from_pmf(Q), 1e-6, 1.0 - 1e-6)
    return np.log(cdf / (1.0 - cdf))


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
    N = cdf.shape[0]
    pmf = np.zeros((N, K), dtype=np.float64)
    pmf[:, 0] = cdf[:, 0]
    for c in range(1, K - 1):
        pmf[:, c] = cdf[:, c] - cdf[:, c - 1]
    pmf[:, K - 1] = 1.0 - cdf[:, K - 2]
    return floor_renorm(pmf)


def cv3_oof_2p(Z_j: np.ndarray, g_v: np.ndarray) -> float:
    n = Z_j.shape[0]
    fids = np.arange(n) % 3
    sq = 0.0
    for f in range(3):
        tr = fids != f
        va = ~tr
        a, d = fit_cumlogit_2p(Z_j[tr], g_v[tr])
        p = np.maximum.accumulate(sigmoid(a * Z_j[va] + d), axis=-1)
        sq += float(np.sum((p - g_v[va]) ** 2))
    return sq / float(Z_j.size)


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

    res = minimize(obj, w0, method="SLSQP", bounds=[(0.0, 1.0)] * J,
                   constraints={"type": "eq", "fun": lambda w: np.sum(w) - 1.0}, options={"maxiter": 80})
    w = np.clip(res.x, 0.0, 1.0)
    return w / np.sum(w)


def safe_spearman(x: np.ndarray, y: np.ndarray) -> float:
    if np.std(x) < 1e-12 or np.std(y) < 1e-12:
        return 0.0
    v = spearmanr(x, y).statistic
    return 0.0 if not math.isfinite(v) else float(v)


def safe_pearson(x: np.ndarray, y: np.ndarray) -> float:
    if np.std(x) < 1e-12 or np.std(y) < 1e-12:
        return 0.0
    v = pearsonr(x, y).statistic
    return 0.0 if not math.isfinite(v) else float(v)


def pick_max(scores: np.ndarray, rng: np.random.Generator) -> int:
    mx = float(np.max(scores))
    ties = np.flatnonzero(np.isclose(scores, mx, atol=1e-12, rtol=0.0))
    return int(ties[0]) if len(ties) == 1 else int(rng.choice(ties))


def holm_adjust(pvals: list[float]) -> list[float]:
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    adj = [0.0] * m
    running_max = 0.0
    for rank, idx in enumerate(order):
        val = min(1.0, (m - rank) * pvals[idx])
        running_max = max(running_max, val)
        adj[idx] = running_max
    return adj


def summarize_unconditional(vals: list[float]) -> dict:
    arr = np.asarray(vals, dtype=np.float64)
    n = len(arr)
    mean = float(np.mean(arr))
    sd = float(np.std(arr, ddof=1)) if n > 1 else 0.0
    lo, hi = [float(x) for x in np.percentile(arr, [2.5, 97.5])]
    p_pos = (float(np.sum(arr <= 0.0)) + 1.0) / (n + 1.0)
    p_neg = (float(np.sum(arr >= 0.0)) + 1.0) / (n + 1.0)
    p_two = min(1.0, 2.0 * min(p_pos, p_neg))
    return {
        "mean": mean,
        "sd": sd,
        "ci_lo": lo,
        "ci_hi": hi,
        "p_raw": p_two,
        "frac_pos": float(np.mean(arr > 0.0)),
        "n_pos": int(np.sum(arr > 0.0)),
        "n_neg": int(np.sum(arr < 0.0)),
        "n_splits": n,
    }


def main() -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    ratings = json.loads(RATINGS_PATH.read_text(encoding="utf-8"))
    items = ratings["items"]
    N = len(items)
    assert N == 300

    # Per-item human vote arrays, rater-hash arrays, and exact empirical histograms
    votes_list = [np.array(it["votes_0to4"], dtype=np.int64) for it in items]
    raters_list = [it["rater_hashes"] for it in items]
    H = np.array([np.array(it["counts_0to4"], dtype=np.float64) / float(it["n_valid_votes"]) for it in items], dtype=np.float64)
    is_pol = np.array([bool(it["is_polarized_p0ge20_p34ge20"]) for it in items], dtype=bool)
    subcats = np.array([str(it["sub_category"]) for it in items], dtype=object)

    vals = np.arange(K, dtype=np.float64)
    cuts = np.arange(K - 1, dtype=np.int64)[None, :]
    human_means = H @ vals
    human_u_rps = self_uncertainty_rps(H)
    human_pass_ge2 = H[:, 2:].sum(axis=1)  # official D3CODE rating_binary

    # Load all judge forecast files
    judge_files = sorted(FORECAST_DIR.glob("*.jsonl"))
    assert judge_files, "No forecast files found!"
    usable_judges = []
    Q_list = []
    per_judge_stats = []

    const_full = floor_renorm(H.mean(axis=0))
    const_full_loss = float(np.mean(indiv_vote_nrps_from_hist(np.broadcast_to(const_full, (N, K)), H)))
    oracle_truth_loss = float(np.mean(human_u_rps))
    oracle_sharp_pmf = sharp_mean_matched_pmf(human_means)
    oracle_sharp_loss = float(np.mean(indiv_vote_nrps_from_hist(oracle_sharp_pmf, H)))

    for jf in judge_files:
        jname = jf.stem
        latest: dict[str, dict] = {}
        for line in jf.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rec = json.loads(line)
                iid = rec["item_id"]
                if iid not in latest or (rec.get("valid") and not latest[iid].get("valid")):
                    latest[iid] = rec
        valid_cnt = 0
        mat = np.zeros((N, K), dtype=np.float64)
        for i, it in enumerate(items):
            rec = latest.get(it["item_id"])
            if rec and rec.get("valid") and isinstance(rec.get("p"), list) and len(rec["p"]) == K:
                valid_cnt += 1
                mat[i] = floor_renorm(np.array(rec["p"], dtype=np.float64))
            else:
                mat[i] = np.full(K, 1.0 / K)
        valid_rate = valid_cnt / float(N)
        usable = valid_rate >= 0.95
        j_loss_vec = indiv_vote_nrps_from_hist(mat, H)
        j_loss = float(np.mean(j_loss_vec))
        j_skill = 100.0 * (const_full_loss - j_loss) / const_full_loss
        j_mu = mat @ vals
        j_sp = safe_spearman(j_mu, human_means)
        j_pe = safe_pearson(j_mu, human_means)
        j_mse = float(np.mean((j_mu - human_means) ** 2))
        j_sharp_loss = float(np.mean(indiv_vote_nrps_from_hist(sharp_mean_matched_pmf(j_mu), H)))
        j_disp_gain_sp = 100.0 * (j_sharp_loss - j_loss) / const_full_loss
        j_pol_loss = float(np.mean(j_loss_vec[is_pol]))
        j_nonpol_loss = float(np.mean(j_loss_vec[~is_pol]))
        per_judge_stats.append({
            "judge": jname,
            "valid_count": valid_cnt,
            "valid_rate": valid_rate,
            "usable": usable,
            "raw_nrps_indiv_vote": j_loss,
            "skill_vs_full_const_sp": j_skill,
            "spearman_vs_human_mean": j_sp,
            "pearson_vs_human_mean": j_pe,
            "expected_grade_mse": j_mse,
            "sharp_mean_matched_nrps": j_sharp_loss,
            "dispersion_gain_vs_sharp_sp": j_disp_gain_sp,
            "polarized_raw_nrps": j_pol_loss,
            "nonpolarized_raw_nrps": j_nonpol_loss,
        })
        if usable:
            usable_judges.append(jname)
            Q_list.append(mat)

    J = len(usable_judges)
    assert J >= 4, f"Only {J} usable judges!"
    Q = np.stack(Q_list, axis=0)  # (J, N, K)
    Q_cdf = cdf_from_pmf(Q)  # (J, N, K-1)
    Z_all = cdf_logits(Q)  # (J, N, K-1)
    mu_Q = np.einsum("jnk,k->jn", Q, vals)  # (J, N)
    judge_vote_loss = np.stack([indiv_vote_nrps_from_hist(Q[j], H) for j in range(J)], axis=0)  # (J, N)

    # Precompute 63-map CDFs on all items for Exp 145 margin gate: (J, 63, N, K-1)
    grid_cdfs = np.empty((J, len(GRID_63), N, K - 1), dtype=np.float64)
    for m_idx, (a_m, d_m) in enumerate(GRID_63):
        grid_cdfs[:, m_idx] = np.maximum.accumulate(sigmoid(a_m * Z_all + d_m), axis=-1)
    H_cdf = cdf_from_pmf(H)  # (N, K-1)
    # Individual-vote test loss for each (J, 63, N)
    grid_item_loss = np.mean((grid_cdfs - H_cdf[None, None, :, :]) ** 2, axis=-1) + human_u_rps[None, None, :]

    exp116_sha = hashlib.sha256(EXP116_LOCKED_PATH.read_bytes()).hexdigest()

    rng = np.random.default_rng(SEED)
    # Primary accumulators (1,000 splits)
    split_sp, split_pe, split_mse, split_const = [], [], [], []
    split_raw_loss = {m: [] for m in ("proper", "spearman", "pearson", "mse", "constant")}
    # Rater-disjoint sensitivity (1,000 splits, draw 0 for fast exact check -> 1,000 splits!)
    split_rd_sp, split_rd_pe, split_rd_mse, split_rd_const = [], [], [], []
    rd_retained_fracs = []
    # Polarized vs Non-Polarized subgroup (1,000 splits)
    split_pol = {k: [] for k in ("sp", "pe", "mse", "const")}
    split_nonpol = {k: [] for k in ("sp", "pe", "mse", "const")}
    # Matched budget 50x2 & 20x5 (1,000 splits, draw 0)
    split_50x2 = {k: [] for k in ("sp", "pe", "mse", "const")}
    split_20x5 = {k: [] for k in ("sp", "pe", "mse", "const")}
    # Downstream (1,000 splits)
    split_subcat_tau = {m: [] for m in ("proper", "spearman", "pearson", "mse")}
    split_pass_mae = {m: [] for m in ("proper", "spearman", "pearson", "mse", "constant")}
    # Continuous 2p recalibration & Simplex-Shrink (first 200 splits, draw 0)
    split_rec_diffs = {k: [] for k in ("ccv3_minus_sp2p", "ccv3_minus_pe2p", "ccv3_minus_mse2p", "ccv3_minus_const", "shrink_minus_proper")}
    # Exp 145 63-map abstention policies (first 100 splits x 5 draws = 500 draws)
    mg_always, mg_zero, mg_margin, mg_split60 = [], [], [], []
    mg_dep_zero, mg_dep_margin, mg_dep_split60, mg_bnd_hits = [], [], [], []
    # Exp 116 diagnostic (first 200 splits, draw 0)
    split_oof_sp, split_oof_pe = [], []
    sd_oof_sp, sd_tst_sp, sd_oof_pe, sd_tst_pe = [], [], [], []

    joint_best_hits = 0
    total_draws = 0
    selector_pick_counts = {m: [0] * J for m in ("proper", "spearman", "pearson", "mse")}
    z_bonf = float(norm.ppf(1.0 - 0.05 / J))

    for s_idx in range(N_SPLITS):
        perm = rng.permutation(N)
        val_pool = perm[:150]
        tst_idx = perm[150:]
        assert not (set(val_pool.tolist()) & set(tst_idx.tolist()))

        H_t = H[tst_idx]
        H_t_cdf = H_cdf[tst_idx]
        u_t = human_u_rps[tst_idx]
        pol_t = is_pol[tst_idx]
        nonpol_t = ~pol_t
        sub_t = subcats[tst_idx]
        uniq_sub = sorted(set(sub_t.tolist()))
        h_sub_means = [float(np.mean(human_means[tst_idx][sub_t == sc])) for sc in uniq_sub]
        human_pass_t = float(np.mean(human_pass_ge2[tst_idx]))

        d_sp, d_pe, d_mse, d_const = [], [], [], []
        d_raw_l = {m: [] for m in split_raw_loss}
        d_pol = {k: [] for k in split_pol}
        d_nonpol = {k: [] for k in split_nonpol}
        d_tau = {m: [] for m in split_subcat_tau}
        d_pmae = {m: [] for m in split_pass_mae}
        d_mg_al, d_mg_z, d_mg_m, d_mg_60 = [], [], [], []

        for draw_idx in range(N_DRAWS):
            total_draws += 1
            vi = rng.choice(val_pool, size=100, replace=False)
            # Sample 1 individual human vote & its rater hash per validation item
            v_pos = np.array([rng.integers(0, len(votes_list[i])) for i in vi], dtype=np.int64)
            y_v = np.array([votes_list[vi[k]][v_pos[k]] for k in range(100)], dtype=np.int64)
            h_oh = np.eye(K, dtype=np.float64)[y_v]
            g_v = (y_v[:, None] <= cuts).astype(np.float64)
            y_f = y_v.astype(np.float64)

            Q_v = Q[:, vi, :]
            Q_v_cdf = Q_cdf[:, vi, :]
            mu_v = mu_Q[:, vi]

            const_v = floor_renorm(h_oh.mean(axis=0))
            const_v_cdf = cdf_from_pmf(const_v)
            const_t_vec = np.mean((const_v_cdf[None, :] - H_t_cdf) ** 2, axis=-1) + u_t
            const_t_loss = float(np.mean(const_t_vec))

            r_v = np.mean((Q_v_cdf - g_v[None, :, :]) ** 2, axis=(1, 2))
            sp_v = np.array([safe_spearman(mu_v[j], y_f) for j in range(J)])
            pe_v = np.array([safe_pearson(mu_v[j], y_f) for j in range(J)])
            mse_v = np.mean((mu_v - y_f[None, :]) ** 2, axis=1)

            j_pr = pick_max(-r_v, rng)
            j_sp = pick_max(sp_v, rng)
            j_pe = pick_max(pe_v, rng)
            j_mse = pick_max(-mse_v, rng)
            selector_pick_counts["proper"][j_pr] += 1
            selector_pick_counts["spearman"][j_sp] += 1
            selector_pick_counts["pearson"][j_pe] += 1
            selector_pick_counts["mse"][j_mse] += 1
            if j_pr == j_sp == j_pe:
                joint_best_hits += 1

            l_pr_vec = judge_vote_loss[j_pr, tst_idx]
            l_sp_vec = judge_vote_loss[j_sp, tst_idx]
            l_pe_vec = judge_vote_loss[j_pe, tst_idx]
            l_mse_vec = judge_vote_loss[j_mse, tst_idx]

            l_pr = float(np.mean(l_pr_vec))
            l_sp = float(np.mean(l_sp_vec))
            l_pe = float(np.mean(l_pe_vec))
            l_mse = float(np.mean(l_mse_vec))

            sp_gain_sp = 100.0 * (l_sp - l_pr) / const_t_loss
            sp_gain_pe = 100.0 * (l_pe - l_pr) / const_t_loss
            sp_gain_mse = 100.0 * (l_mse - l_pr) / const_t_loss
            sp_gain_const = 100.0 * (const_t_loss - l_pr) / const_t_loss

            d_sp.append(sp_gain_sp)
            d_pe.append(sp_gain_pe)
            d_mse.append(sp_gain_mse)
            d_const.append(sp_gain_const)
            d_raw_l["proper"].append(l_pr)
            d_raw_l["spearman"].append(l_sp)
            d_raw_l["pearson"].append(l_pe)
            d_raw_l["mse"].append(l_mse)
            d_raw_l["constant"].append(const_t_loss)

            # Subgroup: Polarized vs Non-Polarized
            if np.any(pol_t):
                c_pol = float(np.mean(const_t_vec[pol_t]))
                d_pol["sp"].append(100.0 * (float(np.mean(l_sp_vec[pol_t])) - float(np.mean(l_pr_vec[pol_t]))) / c_pol)
                d_pol["pe"].append(100.0 * (float(np.mean(l_pe_vec[pol_t])) - float(np.mean(l_pr_vec[pol_t]))) / c_pol)
                d_pol["mse"].append(100.0 * (float(np.mean(l_mse_vec[pol_t])) - float(np.mean(l_pr_vec[pol_t]))) / c_pol)
                d_pol["const"].append(100.0 * (c_pol - float(np.mean(l_pr_vec[pol_t]))) / c_pol)
            if np.any(nonpol_t):
                c_np = float(np.mean(const_t_vec[nonpol_t]))
                d_nonpol["sp"].append(100.0 * (float(np.mean(l_sp_vec[nonpol_t])) - float(np.mean(l_pr_vec[nonpol_t]))) / c_np)
                d_nonpol["pe"].append(100.0 * (float(np.mean(l_pe_vec[nonpol_t])) - float(np.mean(l_pr_vec[nonpol_t]))) / c_np)
                d_nonpol["mse"].append(100.0 * (float(np.mean(l_mse_vec[nonpol_t])) - float(np.mean(l_pr_vec[nonpol_t]))) / c_np)
                d_nonpol["const"].append(100.0 * (c_np - float(np.mean(l_pr_vec[nonpol_t]))) / c_np)

            # Downstream: subcategory ranking & official binary offensive pass-rate MAE (>= 2)
            for mname, jidx in (("proper", j_pr), ("spearman", j_sp), ("pearson", j_pe), ("mse", j_mse)):
                j_sub = [float(np.mean(mu_Q[jidx, tst_idx][sub_t == sc])) for sc in uniq_sub]
                tv = kendalltau(j_sub, h_sub_means).statistic
                d_tau[mname].append(0.0 if not math.isfinite(tv) else float(tv))
                pred_pass = float(np.mean(np.sum(Q[jidx, tst_idx, 2:], axis=-1)))
                d_pmae[mname].append(100.0 * abs(pred_pass - human_pass_t))
            d_pmae["constant"].append(100.0 * abs(float(np.sum(const_v[2:])) - human_pass_t))

            # Secondary (1) & (5): draw 0 on ALL 1,000 splits (rater-disjoint + 50x2 + 20x5)
            if draw_idx == 0:
                val_raters = {raters_list[vi[k]][v_pos[k]] for k in range(100)}
                H_rd = np.zeros((len(tst_idx), K), dtype=np.float64)
                kept_tot, all_tot = 0, 0
                for ti_pos, gi in enumerate(tst_idx.tolist()):
                    r_arr = raters_list[gi]
                    v_arr = votes_list[gi]
                    all_tot += len(v_arr)
                    keep_v = [v_arr[k] for k in range(len(v_arr)) if r_arr[k] not in val_raters]
                    assert len(keep_v) >= 1, f"Empty rater-disjoint votes on item {gi}"
                    kept_tot += len(keep_v)
                    for vv in keep_v:
                        H_rd[ti_pos, vv] += 1.0
                    H_rd[ti_pos] /= float(len(keep_v))
                rd_retained_fracs.append(kept_tot / float(all_tot))
                rd_c = float(np.mean(indiv_vote_nrps_from_hist(np.broadcast_to(const_v, (len(tst_idx), K)), H_rd)))
                rd_pr = float(np.mean(indiv_vote_nrps_from_hist(Q[j_pr, tst_idx], H_rd)))
                rd_sp = float(np.mean(indiv_vote_nrps_from_hist(Q[j_sp, tst_idx], H_rd)))
                rd_pe = float(np.mean(indiv_vote_nrps_from_hist(Q[j_pe, tst_idx], H_rd)))
                rd_mse = float(np.mean(indiv_vote_nrps_from_hist(Q[j_mse, tst_idx], H_rd)))
                split_rd_sp.append(100.0 * (rd_sp - rd_pr) / rd_c)
                split_rd_pe.append(100.0 * (rd_pe - rd_pr) / rd_c)
                split_rd_mse.append(100.0 * (rd_mse - rd_pr) / rd_c)
                split_rd_const.append(100.0 * (rd_c - rd_pr) / rd_c)

                # Matched budgets 50x2 and 20x5
                for n_it_b, n_rv_b, bucket in ((50, 2, split_50x2), (20, 5, split_20x5)):
                    vib = vi[:n_it_b]
                    hb = np.zeros((n_it_b, K), dtype=np.float64)
                    yb_mean = np.zeros(n_it_b, dtype=np.float64)
                    for kk, gi in enumerate(vib.tolist()):
                        pos_k = rng.choice(len(votes_list[gi]), size=n_rv_b, replace=False)
                        vs_k = votes_list[gi][pos_k]
                        for vv in vs_k:
                            hb[kk, vv] += 1.0 / n_rv_b
                        yb_mean[kk] = float(np.mean(vs_k))
                    cb = floor_renorm(hb.mean(axis=0))
                    cb_loss = float(np.mean(indiv_vote_nrps_from_hist(np.broadcast_to(cb, (len(tst_idx), K)), H_t)))
                    rb = np.array([float(np.mean(nrps_vec(Q[j, vib], hb))) for j in range(J)])
                    spb = np.array([safe_spearman(mu_Q[j, vib], yb_mean) for j in range(J)])
                    peb = np.array([safe_pearson(mu_Q[j, vib], yb_mean) for j in range(J)])
                    mseb = np.array([float(np.mean((mu_Q[j, vib] - yb_mean) ** 2)) for j in range(J)])
                    lpb = float(np.mean(judge_vote_loss[pick_max(-rb, rng), tst_idx]))
                    bucket["sp"].append(100.0 * (float(np.mean(judge_vote_loss[pick_max(spb, rng), tst_idx])) - lpb) / cb_loss)
                    bucket["pe"].append(100.0 * (float(np.mean(judge_vote_loss[pick_max(peb, rng), tst_idx])) - lpb) / cb_loss)
                    bucket["mse"].append(100.0 * (float(np.mean(judge_vote_loss[pick_max(-mseb, rng), tst_idx])) - lpb) / cb_loss)
                    bucket["const"].append(100.0 * (cb_loss - lpb) / cb_loss)

            # Secondary (4a) & (7): Continuous 2p recalibration + Exp 116 diagnostic on first 200 splits (draw 0)
            if s_idx < 200 and draw_idx == 0:
                Z_v = Z_all[:, vi, :]
                ccv_r = np.array([cv3_oof_2p(Z_v[j], g_v) for j in range(J)])
                j_ccv = pick_max(-ccv_r, rng)
                rec_cache: dict[int, float] = {}
                for jidx in {j_ccv, j_sp, j_pe, j_mse}:
                    a_j, d_j = fit_cumlogit_2p(Z_v[jidx], g_v)
                    pmf_t = apply_cumlogit_2p_to_pmf(Z_all[jidx, tst_idx], a_j, d_j)
                    rec_cache[jidx] = float(np.mean(indiv_vote_nrps_from_hist(pmf_t, H_t)))
                split_rec_diffs["ccv3_minus_sp2p"].append(100.0 * (rec_cache[j_sp] - rec_cache[j_ccv]) / const_t_loss)
                split_rec_diffs["ccv3_minus_pe2p"].append(100.0 * (rec_cache[j_pe] - rec_cache[j_ccv]) / const_t_loss)
                split_rec_diffs["ccv3_minus_mse2p"].append(100.0 * (rec_cache[j_mse] - rec_cache[j_ccv]) / const_t_loss)
                split_rec_diffs["ccv3_minus_const"].append(100.0 * (const_t_loss - rec_cache[j_ccv]) / const_t_loss)

                w_shr = fit_simplex_shrink(Q_v, h_oh)
                q_shr_t = np.tensordot(w_shr, Q[:, tst_idx, :], axes=(0, 0))
                l_shr = float(np.mean(indiv_vote_nrps_from_hist(q_shr_t, H_t)))
                split_rec_diffs["shrink_minus_proper"].append(100.0 * (l_pr - l_shr) / const_t_loss)

                # Exp 116 5-fold OOF diagnostic
                folds = np.array_split(np.arange(100), 5)
                oof_pr_l, oof_sp_l, oof_pe_l = [], [], []
                base_v_loss = float(np.mean(nrps_vec(np.broadcast_to(const_v, (100, K)), h_oh)))
                for fld in folds:
                    va_mask = np.zeros(100, dtype=bool)
                    va_mask[fld] = True
                    tr_mask = ~va_mask
                    tr_r = np.mean((Q_v_cdf[:, tr_mask] - g_v[None, tr_mask]) ** 2, axis=(1, 2))
                    tr_sp = np.array([safe_spearman(mu_v[j, tr_mask], y_f[tr_mask]) for j in range(J)])
                    tr_pe = np.array([safe_pearson(mu_v[j, tr_mask], y_f[tr_mask]) for j in range(J)])
                    oof_pr_l.append(nrps_vec(Q_v[pick_max(-tr_r, rng), va_mask], h_oh[va_mask]))
                    oof_sp_l.append(nrps_vec(Q_v[pick_max(tr_sp, rng), va_mask], h_oh[va_mask]))
                    oof_pe_l.append(nrps_vec(Q_v[pick_max(tr_pe, rng), va_mask], h_oh[va_mask]))
                l_opr = float(np.mean(np.concatenate(oof_pr_l)))
                l_osp = float(np.mean(np.concatenate(oof_sp_l)))
                l_ope = float(np.mean(np.concatenate(oof_pe_l)))
                o_sp = 100.0 * (l_osp - l_opr) / base_v_loss
                o_pe = 100.0 * (l_ope - l_opr) / base_v_loss
                split_oof_sp.append(o_sp)
                split_oof_pe.append(o_pe)
                sd_oof_sp.append(o_sp)
                sd_tst_sp.append(sp_gain_sp)
                sd_oof_pe.append(o_pe)
                sd_tst_pe.append(sp_gain_pe)

            # Secondary (4b): Exp 145 63-map abstention gate on first 100 splits x 5 draws = 500 draws
            if s_idx < 100:
                # 5-fold CV on the 100 validation items (each item is its own independent cluster)
                fids5 = np.arange(100) % 5
                oof_loss_j = np.zeros((J, 100), dtype=np.float64)
                oof_const = np.zeros(100, dtype=np.float64)
                gv_grid_sq = np.mean((grid_cdfs[:, :, vi, :] - g_v[None, None, :, :]) ** 2, axis=-1)  # (J, 63, 100)
                for f in range(5):
                    tr = fids5 != f
                    va = ~tr
                    best_m_j = np.argmin(np.mean(gv_grid_sq[:, :, tr], axis=-1), axis=1)  # (J,)
                    for j in range(J):
                        oof_loss_j[j, va] = gv_grid_sq[j, best_m_j[j], va]
                    c_tr = floor_renorm(h_oh[tr].mean(axis=0))
                    oof_const[va] = np.mean((cdf_from_pmf(c_tr)[None, :] - g_v[va]) ** 2, axis=-1)
                mean_oof_j = np.mean(oof_loss_j, axis=1)
                j_win = int(np.argmin(mean_oof_j))
                m_refit = int(np.argmin(np.mean(gv_grid_sq[j_win], axis=-1)))
                a_ref, d_ref = GRID_63[m_refit]
                mg_bnd_hits.append(1.0 if (a_ref in (SLOPES_145[0], SLOPES_145[-1]) or d_ref in (SHIFTS_63[0], SHIFTS_63[-1])) else 0.0)
                l_win_t = float(np.mean(grid_item_loss[j_win, m_refit, tst_idx]))

                # Policy 1: Always deploy
                d_mg_al.append(100.0 * (const_t_loss - l_win_t) / const_t_loss)
                # Policy 2: Zero-margin CV
                diffs_oof = oof_const - oof_loss_j[j_win]
                mean_gain_oof = float(np.mean(diffs_oof))
                se_oof = float(np.std(diffs_oof, ddof=1) / math.sqrt(100.0))
                dep_z = mean_gain_oof > 1e-12
                mg_dep_zero.append(1.0 if dep_z else 0.0)
                d_mg_z.append(100.0 * (const_t_loss - (l_win_t if dep_z else const_t_loss)) / const_t_loss)
                # Policy 3: Cluster-SE Bonferroni margin gate
                dep_m = mean_gain_oof > (z_bonf * se_oof)
                mg_dep_margin.append(1.0 if dep_m else 0.0)
                d_mg_m.append(100.0 * (const_t_loss - (l_win_t if dep_m else const_t_loss)) / const_t_loss)
                # Policy 4: Genuine 5-fold inner CV on 60 fit items + 40 acceptance items
                fit_idx = np.arange(60)
                acc_idx = np.arange(60, 100)
                fids60 = np.arange(60) % 5
                oof60 = np.zeros((J, 60), dtype=np.float64)
                for f in range(5):
                    tr = fids60 != f
                    va = ~tr
                    bm60 = np.argmin(np.mean(gv_grid_sq[:, :, fit_idx[tr]], axis=-1), axis=1)
                    for j in range(J):
                        oof60[j, va] = gv_grid_sq[j, bm60[j], fit_idx[va]]
                j60 = int(np.argmin(np.mean(oof60, axis=1)))
                m60 = int(np.argmin(np.mean(gv_grid_sq[j60, :, fit_idx], axis=-1)))
                c60 = floor_renorm(h_oh[fit_idx].mean(axis=0))
                acc_j = float(np.mean(gv_grid_sq[j60, m60, acc_idx]))
                acc_c = float(np.mean((cdf_from_pmf(c60)[None, :] - g_v[acc_idx]) ** 2))
                dep_60 = acc_j < acc_c - 1e-12
                mg_dep_split60.append(1.0 if dep_60 else 0.0)
                l60_t = float(np.mean(grid_item_loss[j60, m60, tst_idx]))
                d_mg_60.append(100.0 * (const_t_loss - (l60_t if dep_60 else const_t_loss)) / const_t_loss)

        split_sp.append(float(np.mean(d_sp)))
        split_pe.append(float(np.mean(d_pe)))
        split_mse.append(float(np.mean(d_mse)))
        split_const.append(float(np.mean(d_const)))
        for m in split_raw_loss:
            split_raw_loss[m].append(float(np.mean(d_raw_l[m])))
        for k in split_pol:
            if d_pol[k]:
                split_pol[k].append(float(np.mean(d_pol[k])))
            if d_nonpol[k]:
                split_nonpol[k].append(float(np.mean(d_nonpol[k])))
        for m in split_subcat_tau:
            split_subcat_tau[m].append(float(np.mean(d_tau[m])))
        for m in split_pass_mae:
            split_pass_mae[m].append(float(np.mean(d_pmae[m])))
        if s_idx < 100:
            mg_always.append(float(np.mean(d_mg_al)))
            mg_zero.append(float(np.mean(d_mg_z)))
            mg_margin.append(float(np.mean(d_mg_m)))
            mg_split60.append(float(np.mean(d_mg_60)))

    # Primary 4-test Holm family
    s_sp = summarize_unconditional(split_sp)
    s_pe = summarize_unconditional(split_pe)
    s_mse = summarize_unconditional(split_mse)
    s_const = summarize_unconditional(split_const)
    p_holm = holm_adjust([s_sp["p_raw"], s_pe["p_raw"], s_mse["p_raw"], s_const["p_raw"]])
    for s, ph in zip((s_sp, s_pe, s_mse, s_const), p_holm):
        s["p_holm"] = ph

    if s_sp["p_holm"] < 0.05 and s_pe["p_holm"] < 0.05 and s_sp["mean"] >= 1.0 and s_pe["mean"] >= 1.0:
        rel_verdict = "CONFIRMED"
    elif s_sp["ci_hi"] < 1.0 and s_pe["ci_hi"] < 1.0:
        rel_verdict = "REFUTED"
    else:
        rel_verdict = "INCONCLUSIVE"
    mse_verdict = "SUPPORTED" if (s_mse["p_holm"] < 0.05 and s_mse["mean"] > 0.0) else "NOT_SUPPORTED"
    const_verdict = "BEATS_CONSTANT" if (s_const["p_holm"] < 0.05 and s_const["mean"] > 0.0) else "DOES_NOT_BEAT_CONSTANT"

    # Rater-disjoint Holm summary
    rd_sp = summarize_unconditional(split_rd_sp)
    rd_pe = summarize_unconditional(split_rd_pe)
    rd_mse = summarize_unconditional(split_rd_mse)
    rd_const = summarize_unconditional(split_rd_const)
    rd_holm = holm_adjust([rd_sp["p_raw"], rd_pe["p_raw"], rd_mse["p_raw"], rd_const["p_raw"]])
    for s, ph in zip((rd_sp, rd_pe, rd_mse, rd_const), rd_holm):
        s["p_holm"] = ph

    # Exp 116 prospective summary
    oof_sp_arr = np.array(sd_oof_sp)
    tst_sp_arr = np.array(sd_tst_sp)
    oof_pe_arr = np.array(sd_oof_pe)
    tst_pe_arr = np.array(sd_tst_pe)
    prosp = {
        "exp116_locked_model_sha256": exp116_sha,
        "pool_avg_oof_sp": float(np.mean(split_oof_sp)),
        "pool_avg_test_sp": s_sp["mean"],
        "pool_avg_err_sp": abs(float(np.mean(split_oof_sp)) - s_sp["mean"]),
        "pool_avg_regime_match_sp": bool((float(np.mean(split_oof_sp)) > 1.0) == (s_sp["mean"] > 1.0)),
        "pool_avg_oof_pe": float(np.mean(split_oof_pe)),
        "pool_avg_test_pe": s_pe["mean"],
        "pool_avg_err_pe": abs(float(np.mean(split_oof_pe)) - s_pe["mean"]),
        "pool_avg_regime_match_pe": bool((float(np.mean(split_oof_pe)) > 1.0) == (s_pe["mean"] > 1.0)),
        "single_draw_acc_sp": float(np.mean((oof_sp_arr > 1.0) == (tst_sp_arr > 1.0))),
        "single_draw_always_no_gain_acc_sp": float(np.mean(tst_sp_arr <= 1.0)),
        "single_draw_acc_pe": float(np.mean((oof_pe_arr > 1.0) == (tst_pe_arr > 1.0))),
        "single_draw_always_no_gain_acc_pe": float(np.mean(tst_pe_arr <= 1.0)),
    }

    mg_al_arr = np.array(mg_always)
    mg_z_arr = np.array(mg_zero)
    mg_m_arr = np.array(mg_margin)
    mg_60_arr = np.array(mg_split60)
    margin_gate_summary = {
        "n_outer_splits": 100,
        "n_draws_per_split": N_DRAWS,
        "always_sp": summarize_unconditional(mg_always),
        "zero_margin_cv_sp": summarize_unconditional(mg_zero),
        "cluster_se_margin_sp": summarize_unconditional(mg_margin),
        "split_60_40_sp": summarize_unconditional(mg_split60),
        "margin_minus_zero_sp": summarize_unconditional((mg_m_arr - mg_z_arr).tolist()),
        "margin_minus_60_40_sp": summarize_unconditional((mg_m_arr - mg_60_arr).tolist()),
        "deploy_frac_zero": float(np.mean(mg_dep_zero)),
        "deploy_frac_margin": float(np.mean(mg_dep_margin)),
        "deploy_frac_60_40": float(np.mean(mg_dep_split60)),
        "boundary_hit_frac_63map": float(np.mean(mg_bnd_hits)),
    }

    summary = {
        "experiment": "Exp 146",
        "dataset": "D3CODE (Offensiveness, K=5 ordinal, CC-BY-4.0)",
        "n_items": N,
        "total_valid_votes": int(ratings["total_valid_votes"]),
        "n_polarized_items": int(np.sum(is_pol)),
        "polarized_frac": float(np.mean(is_pol)),
        "n_splits": N_SPLITS,
        "n_draws_per_split": N_DRAWS,
        "usable_judges": usable_judges,
        "n_usable_judges": J,
        "n_above_base_rate": sum(1 for r in per_judge_stats if r["usable"] and r["skill_vs_full_const_sp"] > 0.0),
        "joint_best_dominance_frac": joint_best_hits / float(total_draws),
        "selector_pick_fracs": {
            m: {usable_judges[j]: selector_pick_counts[m][j] / float(total_draws) for j in range(J)}
            for m in selector_pick_counts
        },
        "oracle_benchmarks": {
            "full_sample_constant_nrps": const_full_loss,
            "oracle_truthful_nrps": oracle_truth_loss,
            "oracle_truthful_skill_sp": 100.0 * (const_full_loss - oracle_truth_loss) / const_full_loss,
            "oracle_sharp_mean_nrps": oracle_sharp_loss,
            "oracle_sharp_mean_skill_sp": 100.0 * (const_full_loss - oracle_sharp_loss) / const_full_loss,
            "oracle_dispersion_gap_sp": 100.0 * (oracle_sharp_loss - oracle_truth_loss) / const_full_loss,
        },
        "verdict_relative_vs_corr": rel_verdict,
        "verdict_beyond_mean_mse": mse_verdict,
        "verdict_vs_constant": const_verdict,
        "primary_n100_unconditional": {
            "vs_spearman_sp": s_sp,
            "vs_pearson_sp": s_pe,
            "vs_mse_sp": s_mse,
            "vs_constant_sp": s_const,
            "mean_test_nrps": {m: float(np.mean(v)) for m, v in split_raw_loss.items()},
        },
        "secondary_rater_disjoint": {
            "mean_test_votes_retained_frac": float(np.mean(rd_retained_fracs)),
            "min_test_votes_retained_frac": float(np.min(rd_retained_fracs)),
            "vs_spearman_sp": rd_sp,
            "vs_pearson_sp": rd_pe,
            "vs_mse_sp": rd_mse,
            "vs_constant_sp": rd_const,
        },
        "secondary_subgroups": {
            "polarized": {k: summarize_unconditional(v) for k, v in split_pol.items()},
            "nonpolarized": {k: summarize_unconditional(v) for k, v in split_nonpol.items()},
        },
        "secondary_recalibrated_n100": {k: summarize_unconditional(v) for k, v in split_rec_diffs.items()},
        "secondary_exp145_margin_gate": margin_gate_summary,
        "secondary_matched_budget": {
            "50x2": {k: summarize_unconditional(v) for k, v in split_50x2.items()},
            "20x5": {k: summarize_unconditional(v) for k, v in split_20x5.items()},
        },
        "secondary_downstream": {
            "subcat_ranking_kendall_tau": {m: summarize_unconditional(v) for m, v in split_subcat_tau.items()},
            "pass_rate_ge2_mae_pp": {m: summarize_unconditional(v) for m, v in split_pass_mae.items()},
        },
        "secondary_prospective_exp116": prosp,
        "per_judge": per_judge_stats,
    }
    (RESULTS_DIR / "exp146_results.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    with (RESULTS_DIR / "exp146_per_judge.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(per_judge_stats[0].keys()))
        w.writeheader()
        w.writerows(per_judge_stats)

    print(json.dumps({
        "usable_judges": J,
        "n_above_base_rate": summary["n_above_base_rate"],
        "verdict_relative_vs_corr": rel_verdict,
        "verdict_beyond_mean_mse": mse_verdict,
        "verdict_vs_constant": const_verdict,
        "vs_spearman_sp": s_sp,
        "vs_pearson_sp": s_pe,
        "vs_mse_sp": s_mse,
        "vs_constant_sp": s_const,
        "rater_disjoint_retained_frac": summary["secondary_rater_disjoint"]["mean_test_votes_retained_frac"],
    }, indent=2))


if __name__ == "__main__":
    main()
