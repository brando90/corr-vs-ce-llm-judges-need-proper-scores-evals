#!/usr/bin/env python3
"""Preregistered analyzer for Exp 144: Unconfounded Unseen HANNA Individual Frontier Study.

Computes:
  - Per-judge raw nRPS, skill vs constant, Spearman, Pearson, expected-grade MSE, valid rate
  - Primary 4-test Holm family (n=100 single votes, 200 outer prompt-cluster-disjoint 48/48 splits x 5 draws):
      1. nRPS vs Spearman (as-is)
      2. nRPS vs Pearson (as-is)
      3. nRPS vs Expected-Grade MSE (as-is)
      4. nRPS vs Budget-Matched Constant (absolute deployment utility)
  - Secondary arms:
      (a) Matched continuous 2p cumulative-logit recalibration (Cluster-CV3-Pr+2p, Pr+2p, MSE+2p, Sp+2p, Pe+2p, Shrink+2p)
      (b) Matched budget 100x1 vs 50x2 votes
      (c) Downstream 11-system ranking Kendall tau_b & pass-rate MAE (fraction >= 4)
      (d) Prospective Exp 116 locked validation-only 5-fold OOF diagnostic (pool avg & single-draw switching)
"""
from __future__ import annotations

import collections
import hashlib
import json
import math
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import minimize
from scipy.stats import kendalltau, pearsonr, spearmanr

EXP_DIR = Path(__file__).resolve().parents[1]
REPO = EXP_DIR.parents[1]
MANIFEST_PATH = EXP_DIR / "data/frozen_items_manifest.json"
RATINGS_PATH = EXP_DIR / "data/human_ratings.json"
FORECAST_DIR = EXP_DIR / "forecasts"
RESULTS_DIR = EXP_DIR / "results"
EXP116_LOCKED_PATH = REPO / "experiments/116_prospective_validation_only_pool_diagnostic_and_lodfo_prediction_start_22Dec2026/results/exp116_locked_prospective_model.json"

K = 5
EPS = 1e-6
N_SPLITS = 200
N_DRAWS = 5
SEED = 2026122701


def floor_renorm(p: np.ndarray) -> np.ndarray:
    q = np.maximum(np.asarray(p, dtype=np.float64), EPS)
    return q / np.sum(q, axis=-1, keepdims=True)


def nrps_vec(Q: np.ndarray, H: np.ndarray) -> np.ndarray:
    """Q: (..., K), H: (..., K) -> normalized RPS in [0, 1]."""
    cdf_q = np.cumsum(Q, axis=-1)[..., :-1]
    cdf_h = np.cumsum(H, axis=-1)[..., :-1]
    return np.mean((cdf_q - cdf_h) ** 2, axis=-1)


def nrps_vs_votes(Q: np.ndarray, votes: np.ndarray) -> np.ndarray:
    """Individual-vote nRPS averaged across the R=3 human votes per story.
    Q: (N, K), votes: (N, R) integer in 0..K-1.
    """
    N, R = votes.shape
    cdf_q = np.cumsum(Q, axis=-1)[:, :-1]  # (N, K-1)
    cuts = np.arange(K - 1)[None, None, :]  # (1, 1, K-1)
    ind = (votes[:, :, None] <= cuts).astype(np.float64)  # (N, R, K-1)
    return np.mean((cdf_q[:, None, :] - ind) ** 2, axis=(1, 2))


def sigmoid(x: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-np.clip(x, -30.0, 30.0)))


def cdf_logits(Q: np.ndarray) -> np.ndarray:
    cdf = np.clip(np.cumsum(Q, axis=-1)[..., :-1], 1e-6, 1.0 - 1e-6)
    return np.log(cdf / (1.0 - cdf))


def fit_cumlogit_2p(Z: np.ndarray, g_obs: np.ndarray, reg: float = 1e-3) -> tuple[float, float]:
    """Fit monotone 2-param cumulative-logit (a > 0, d) minimizing nRPS + small L2 reg."""
    def loss(theta: np.ndarray) -> float:
        a = math.exp(float(np.clip(theta[0], -3.0, 3.0)))
        d = float(np.clip(theta[1], -8.0, 8.0))
        p = sigmoid(a * Z + d)
        return float(np.mean((p - g_obs) ** 2)) + reg * ((theta[0] ** 2) + (d ** 2))

    res = minimize(loss, np.array([0.0, 0.0]), method="BFGS", options={"maxiter": 60})
    a_opt = math.exp(float(np.clip(res.x[0], -3.0, 3.0)))
    d_opt = float(np.clip(res.x[1], -8.0, 8.0))
    return a_opt, d_opt


def apply_cumlogit_2p_to_pmf(Z: np.ndarray, a: float, d: float) -> np.ndarray:
    cdf = sigmoid(a * Z + d)
    cdf = np.maximum.accumulate(cdf, axis=-1)
    N = cdf.shape[0]
    pmf = np.zeros((N, K), dtype=np.float64)
    pmf[:, 0] = cdf[:, 0]
    for c in range(1, K - 1):
        pmf[:, c] = cdf[:, c] - cdf[:, c - 1]
    pmf[:, K - 1] = 1.0 - cdf[:, K - 2]
    return floor_renorm(pmf)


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
    return {"mean": mean, "sd": sd, "ci_lo": lo, "ci_hi": hi, "p_raw": p_two, "frac_pos": float(np.mean(arr > 0.0))}


def cluster_cv3_oof_2p(Z_j: np.ndarray, g_v: np.ndarray, cl_v: np.ndarray) -> float:
    uniq_cl = list(dict.fromkeys(cl_v.tolist()))
    cl_counts = collections.Counter(cl_v.tolist())
    ordered = sorted(uniq_cl, key=lambda c: (-cl_counts[c], str(c)))
    loads = [0, 0, 0]
    c2f = {}
    for c in ordered:
        f = int(np.argmin(loads))
        c2f[c] = f
        loads[f] += cl_counts[c]
    fids = np.array([c2f[c] for c in cl_v.tolist()])
    sq = 0.0
    for f in range(3):
        tr = fids != f
        va = ~tr
        assert not (set(cl_v[tr].tolist()) & set(cl_v[va].tolist()))
        a, d = fit_cumlogit_2p(Z_j[tr], g_v[tr])
        p = np.maximum.accumulate(sigmoid(a * Z_j[va] + d), axis=-1)
        sq += float(np.sum((p - g_v[va]) ** 2))
    return sq / float(Z_j.size)


def fit_simplex_shrink(Q_v: np.ndarray, h_oh: np.ndarray) -> np.ndarray:
    """Fit convex simplex weights w in Delta^{J-1} minimizing nRPS + small shrinkage to best."""
    J = Q_v.shape[0]
    cdfs = np.cumsum(Q_v, axis=-1)[:, :, :-1]  # (J, n, K-1)
    g = np.cumsum(h_oh, axis=-1)[:, :-1]  # (n, K-1)
    r_j = np.mean((cdfs - g[None, :, :]) ** 2, axis=(1, 2))
    best_j = int(np.argmin(r_j))
    w0 = np.full(J, 1.0 / J)
    e_best = np.zeros(J)
    e_best[best_j] = 1.0

    def obj(w: np.ndarray) -> float:
        mix = np.tensordot(w, cdfs, axes=(0, 0))
        return float(np.mean((mix - g) ** 2)) + 0.002 * float(np.sum((w - e_best) ** 2))

    cons = {"type": "eq", "fun": lambda w: np.sum(w) - 1.0}
    bnds = [(0.0, 1.0)] * J
    res = minimize(obj, w0, method="SLSQP", bounds=bnds, constraints=cons, options={"maxiter": 80})
    w = np.clip(res.x, 0.0, 1.0)
    return w / np.sum(w)


def main() -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    ratings = json.loads(RATINGS_PATH.read_text(encoding="utf-8"))
    items = ratings["items"]
    N = len(items)
    assert N == 288

    votes = np.array([it["relevance_votes_0to4"] for it in items], dtype=np.int64)  # (N, 3)
    prompts = np.array([it["prompt_id"] for it in items], dtype=object)
    systems = np.array([it["system_model"] for it in items], dtype=object)
    H = np.zeros((N, K), dtype=np.float64)
    for i in range(N):
        for v in votes[i]:
            H[i, v] += 1.0 / 3.0
    vals = np.arange(K, dtype=np.float64)
    cuts = np.arange(K - 1, dtype=np.int64)[None, :]
    human_means = H @ vals

    # Load all judge forecast files
    judge_files = sorted(FORECAST_DIR.glob("*.jsonl"))
    assert judge_files, "No forecast files found!"
    judge_names_all = []
    usable_judges = []
    Q_list = []
    per_judge_stats = []

    const_full = floor_renorm(H.mean(axis=0))
    const_full_loss = float(np.mean(nrps_vs_votes(np.broadcast_to(const_full, (N, K)), votes)))

    for jf in judge_files:
        jname = jf.stem
        judge_names_all.append(jname)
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
        j_loss = float(np.mean(nrps_vs_votes(mat, votes)))
        j_skill = 100.0 * (const_full_loss - j_loss) / const_full_loss
        j_mu = mat @ vals
        j_sp = safe_spearman(j_mu, human_means)
        j_pe = safe_pearson(j_mu, human_means)
        j_mse = float(np.mean((j_mu - human_means) ** 2))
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
        })
        if usable:
            usable_judges.append(jname)
            Q_list.append(mat)

    J = len(usable_judges)
    assert J >= 4, f"Only {J} usable judges!"
    Q = np.stack(Q_list, axis=0)  # (J, N, K)
    Z_all = cdf_logits(Q)  # (J, N, K-1)
    mu_Q = np.einsum("jnk,k->jn", Q, vals)  # (J, N)
    judge_vote_loss = np.stack([nrps_vs_votes(Q[j], votes) for j in range(J)], axis=0)  # (J, N)

    # Prompt clusters
    uniq_prompts = sorted(set(prompts.tolist()))
    assert len(uniq_prompts) == 96
    p_to_idx = collections.defaultdict(list)
    for i, p in enumerate(prompts.tolist()):
        p_to_idx[p].append(i)

    # Load Exp 116 locked model SHA-256
    exp116_sha = hashlib.sha256(EXP116_LOCKED_PATH.read_bytes()).hexdigest()

    rng = np.random.default_rng(SEED)
    split_sp, split_pe, split_mse, split_const = [], [], [], []
    split_raw_loss = {m: [] for m in ("proper", "spearman", "pearson", "mse", "constant")}
    split_rec_diffs = {k: [] for k in ("ccv3_minus_sp2p", "ccv3_minus_pe2p", "ccv3_minus_mse2p", "ccv3_minus_const", "shrink_minus_proper")}
    split_50x2 = {k: [] for k in ("sp", "pe", "mse", "const")}
    split_sys_tau = {m: [] for m in ("proper", "spearman", "pearson", "mse")}
    split_pass_mae = {m: [] for m in ("proper", "spearman", "pearson", "mse", "constant")}
    split_oof_sp, split_oof_pe = [], []
    single_draw_oof_sp, single_draw_test_sp = [], []
    single_draw_oof_pe, single_draw_test_pe = [], []
    joint_best_hits = 0
    total_draws = 0

    for s_idx in range(N_SPLITS):
        perm = rng.permutation(len(uniq_prompts))
        val_p = [uniq_prompts[k] for k in perm[:48]]
        tst_p = [uniq_prompts[k] for k in perm[48:]]
        val_pool = [i for p in val_p for i in p_to_idx[p]]
        tst_idx = np.array([i for p in tst_p for i in p_to_idx[p]], dtype=np.int64)
        assert not (set(prompts[val_pool].tolist()) & set(prompts[tst_idx].tolist()))

        d_sp, d_pe, d_mse, d_const = [], [], [], []
        d_raw_l = {m: [] for m in split_raw_loss}
        d_rec = {k: [] for k in split_rec_diffs}
        d_50 = {k: [] for k in split_50x2}
        d_tau = {m: [] for m in split_sys_tau}
        d_pmae = {m: [] for m in split_pass_mae}
        d_oof_s, d_oof_p = [], []

        votes_t = votes[tst_idx]
        H_t = H[tst_idx]
        sys_t = systems[tst_idx]
        human_pass_t = float(np.mean(votes_t >= 3))  # grade >= 4 (0-indexed >= 3)

        for draw_idx in range(N_DRAWS):
            total_draws += 1
            # 100x1 single human votes on 100 distinct validation stories
            vi = rng.choice(val_pool, size=100, replace=False)
            y_v = np.array([votes[i, rng.integers(0, 3)] for i in vi], dtype=np.int64)
            cl_v = prompts[vi]
            h_oh = np.eye(K, dtype=np.float64)[y_v]
            g_v = (y_v[:, None] <= cuts).astype(np.float64)
            y_f = y_v.astype(np.float64)

            Q_v = Q[:, vi, :]
            Z_v = Z_all[:, vi, :]
            mu_v = mu_Q[:, vi]

            const_v = floor_renorm(h_oh.mean(axis=0))
            const_t_loss = float(np.mean(nrps_vs_votes(np.broadcast_to(const_v, (len(tst_idx), K)), votes_t)))

            r_v = np.array([float(np.mean(nrps_vec(Q_v[j], h_oh))) for j in range(J)])
            sp_v = np.array([safe_spearman(mu_v[j], y_f) for j in range(J)])
            pe_v = np.array([safe_pearson(mu_v[j], y_f) for j in range(J)])
            mse_v = np.array([float(np.mean((mu_v[j] - y_f) ** 2)) for j in range(J)])

            j_pr = pick_max(-r_v, rng)
            j_sp = pick_max(sp_v, rng)
            j_pe = pick_max(pe_v, rng)
            j_mse = pick_max(-mse_v, rng)
            if j_pr == j_sp == j_pe:
                joint_best_hits += 1

            l_pr = float(np.mean(judge_vote_loss[j_pr, tst_idx]))
            l_sp = float(np.mean(judge_vote_loss[j_sp, tst_idx]))
            l_pe = float(np.mean(judge_vote_loss[j_pe, tst_idx]))
            l_mse = float(np.mean(judge_vote_loss[j_mse, tst_idx]))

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

            # Downstream 11-system ranking Kendall tau_b & pass-rate MAE (>= 4 -> index >= 3)
            uniq_sys = sorted(set(sys_t.tolist()))
            h_sys = [float(np.mean(human_means[tst_idx][sys_t == sm])) for sm in uniq_sys]
            for mname, jidx in (("proper", j_pr), ("spearman", j_sp), ("pearson", j_pe), ("mse", j_mse)):
                j_sys = [float(np.mean(mu_Q[jidx, tst_idx][sys_t == sm])) for sm in uniq_sys]
                tau_val = kendalltau(j_sys, h_sys).statistic
                d_tau[mname].append(0.0 if not math.isfinite(tau_val) else float(tau_val))
                pred_pass = float(np.mean(np.sum(Q[jidx, tst_idx, 3:], axis=-1)))
                d_pmae[mname].append(100.0 * abs(pred_pass - human_pass_t))
            d_pmae["constant"].append(100.0 * abs(float(np.sum(const_v[3:])) - human_pass_t))

            # Secondary (a): Matched recalibration & Simplex-J-Shrink (run on draw 0 per split for speed = 200 splits)
            if draw_idx == 0:
                ccv_r = np.array([cluster_cv3_oof_2p(Z_v[j], g_v, cl_v) for j in range(J)])
                j_ccv = pick_max(-ccv_r, rng)
                rec_loss_cache: dict[int, float] = {}
                for jidx in {j_ccv, j_sp, j_pe, j_mse}:
                    a_j, d_j = fit_cumlogit_2p(Z_v[jidx], g_v)
                    pmf_t = apply_cumlogit_2p_to_pmf(Z_all[jidx, tst_idx], a_j, d_j)
                    rec_loss_cache[jidx] = float(np.mean(nrps_vs_votes(pmf_t, votes_t)))
                d_rec["ccv3_minus_sp2p"].append(100.0 * (rec_loss_cache[j_sp] - rec_loss_cache[j_ccv]) / const_t_loss)
                d_rec["ccv3_minus_pe2p"].append(100.0 * (rec_loss_cache[j_pe] - rec_loss_cache[j_ccv]) / const_t_loss)
                d_rec["ccv3_minus_mse2p"].append(100.0 * (rec_loss_cache[j_mse] - rec_loss_cache[j_ccv]) / const_t_loss)
                d_rec["ccv3_minus_const"].append(100.0 * (const_t_loss - rec_loss_cache[j_ccv]) / const_t_loss)

                w_shr = fit_simplex_shrink(Q_v, h_oh)
                q_shr_t = np.tensordot(w_shr, Q[:, tst_idx, :], axes=(0, 0))
                l_shr = float(np.mean(nrps_vs_votes(q_shr_t, votes_t)))
                d_rec["shrink_minus_proper"].append(100.0 * (l_pr - l_shr) / const_t_loss)

                # Secondary (b): 50x2 matched budget
                vi50 = vi[:50]
                v2_idx = np.array([rng.choice(3, size=2, replace=False) for _ in range(50)])
                y50_1 = np.array([votes[vi50[k], v2_idx[k, 0]] for k in range(50)], dtype=np.int64)
                y50_2 = np.array([votes[vi50[k], v2_idx[k, 1]] for k in range(50)], dtype=np.int64)
                h50 = 0.5 * (np.eye(K)[y50_1] + np.eye(K)[y50_2])
                y50_mean = 0.5 * (y50_1 + y50_2)
                c50 = floor_renorm(h50.mean(axis=0))
                c50_loss = float(np.mean(nrps_vs_votes(np.broadcast_to(c50, (len(tst_idx), K)), votes_t)))
                r50 = np.array([float(np.mean(nrps_vec(Q[j, vi50], h50))) for j in range(J)])
                sp50 = np.array([safe_spearman(mu_Q[j, vi50], y50_mean) for j in range(J)])
                pe50 = np.array([safe_pearson(mu_Q[j, vi50], y50_mean) for j in range(J)])
                mse50 = np.array([float(np.mean((mu_Q[j, vi50] - y50_mean) ** 2)) for j in range(J)])
                lp50 = float(np.mean(judge_vote_loss[pick_max(-r50, rng), tst_idx]))
                d_50["sp"].append(100.0 * (float(np.mean(judge_vote_loss[pick_max(sp50, rng), tst_idx])) - lp50) / c50_loss)
                d_50["pe"].append(100.0 * (float(np.mean(judge_vote_loss[pick_max(pe50, rng), tst_idx])) - lp50) / c50_loss)
                d_50["mse"].append(100.0 * (float(np.mean(judge_vote_loss[pick_max(-mse50, rng), tst_idx])) - lp50) / c50_loss)
                d_50["const"].append(100.0 * (c50_loss - lp50) / c50_loss)

                # Secondary (d): Prospective Exp 116 validation-only 5-fold OOF diagnostic
                uniq_v_cl = sorted(set(cl_v.tolist()))
                c_perm = rng.permutation(len(uniq_v_cl))
                folds = np.array_split(c_perm, 5)
                oof_pr_l, oof_sp_l, oof_pe_l = [], [], []
                base_v_loss = float(np.mean(nrps_vec(np.broadcast_to(const_v, (len(vi), K)), h_oh)))
                for fld in folds:
                    va_set = {uniq_v_cl[k] for k in fld}
                    va_mask = np.array([c in va_set for c in cl_v.tolist()])
                    tr_mask = ~va_mask
                    if not np.any(tr_mask) or not np.any(va_mask):
                        continue
                    tr_r = np.array([float(np.mean(nrps_vec(Q_v[j, tr_mask], h_oh[tr_mask]))) for j in range(J)])
                    tr_sp = np.array([safe_spearman(mu_v[j, tr_mask], y_f[tr_mask]) for j in range(J)])
                    tr_pe = np.array([safe_pearson(mu_v[j, tr_mask], y_f[tr_mask]) for j in range(J)])
                    oof_pr_l.append(nrps_vec(Q_v[pick_max(-tr_r, rng), va_mask], h_oh[va_mask]))
                    oof_sp_l.append(nrps_vec(Q_v[pick_max(tr_sp, rng), va_mask], h_oh[va_mask]))
                    oof_pe_l.append(nrps_vec(Q_v[pick_max(tr_pe, rng), va_mask], h_oh[va_mask]))
                if oof_pr_l:
                    l_opr = float(np.mean(np.concatenate(oof_pr_l)))
                    l_osp = float(np.mean(np.concatenate(oof_sp_l)))
                    l_ope = float(np.mean(np.concatenate(oof_pe_l)))
                    o_sp = 100.0 * (l_osp - l_opr) / base_v_loss
                    o_pe = 100.0 * (l_ope - l_opr) / base_v_loss
                    d_oof_s.append(o_sp)
                    d_oof_p.append(o_pe)
                    single_draw_oof_sp.append(o_sp)
                    single_draw_test_sp.append(sp_gain_sp)
                    single_draw_oof_pe.append(o_pe)
                    single_draw_test_pe.append(sp_gain_pe)

        split_sp.append(float(np.mean(d_sp)))
        split_pe.append(float(np.mean(d_pe)))
        split_mse.append(float(np.mean(d_mse)))
        split_const.append(float(np.mean(d_const)))
        for m in split_raw_loss:
            split_raw_loss[m].append(float(np.mean(d_raw_l[m])))
        for k in split_rec_diffs:
            split_rec_diffs[k].append(float(np.mean(d_rec[k])))
        for k in split_50x2:
            split_50x2[k].append(float(np.mean(d_50[k])))
        for m in split_sys_tau:
            split_sys_tau[m].append(float(np.mean(d_tau[m])))
        for m in split_pass_mae:
            split_pass_mae[m].append(float(np.mean(d_pmae[m])))
        if d_oof_s:
            split_oof_sp.append(float(np.mean(d_oof_s)))
            split_oof_pe.append(float(np.mean(d_oof_p)))

    s_sp = summarize_unconditional(split_sp)
    s_pe = summarize_unconditional(split_pe)
    s_mse = summarize_unconditional(split_mse)
    s_const = summarize_unconditional(split_const)
    p_holm = holm_adjust([s_sp["p_raw"], s_pe["p_raw"], s_mse["p_raw"], s_const["p_raw"]])
    for s, ph in zip((s_sp, s_pe, s_mse, s_const), p_holm):
        s["p_holm"] = ph

    # Honest preregistered verdicts
    if s_sp["p_holm"] < 0.05 and s_pe["p_holm"] < 0.05 and s_sp["mean"] >= 1.0 and s_pe["mean"] >= 1.0:
        rel_verdict = "CONFIRMED"
    elif s_sp["ci_hi"] < 1.0 and s_pe["ci_hi"] < 1.0:
        rel_verdict = "REFUTED"
    else:
        rel_verdict = "INCONCLUSIVE"
    mse_verdict = "SUPPORTED" if (s_mse["p_holm"] < 0.05 and s_mse["mean"] > 0.0) else "NOT_SUPPORTED"
    const_verdict = "BEATS_CONSTANT" if (s_const["p_holm"] < 0.05 and s_const["mean"] > 0.0) else "DOES_NOT_BEAT_CONSTANT"

    # Prospective Exp 116 diagnostic summary
    oof_sp_arr = np.array(single_draw_oof_sp)
    tst_sp_arr = np.array(single_draw_test_sp)
    oof_pe_arr = np.array(single_draw_oof_pe)
    tst_pe_arr = np.array(single_draw_test_pe)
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

    summary = {
        "experiment": "Exp 144",
        "dataset": "HANNA (Relevance, K=5 ordinal, MIT License)",
        "n_items": N,
        "n_prompt_clusters": 96,
        "n_splits": N_SPLITS,
        "n_draws_per_split": N_DRAWS,
        "usable_judges": usable_judges,
        "n_usable_judges": J,
        "n_above_base_rate": sum(1 for r in per_judge_stats if r["usable"] and r["skill_vs_full_const_sp"] > 0.0),
        "joint_best_dominance_frac": joint_best_hits / float(total_draws),
        "full_sample_constant_nrps": const_full_loss,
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
        "secondary_recalibrated_n100": {k: summarize_unconditional(v) for k, v in split_rec_diffs.items()},
        "secondary_50x2_budget": {k: summarize_unconditional(v) for k, v in split_50x2.items()},
        "secondary_downstream": {
            "system_ranking_kendall_tau": {m: summarize_unconditional(v) for m, v in split_sys_tau.items()},
            "pass_rate_ge4_mae_pp": {m: summarize_unconditional(v) for m, v in split_pass_mae.items()},
        },
        "secondary_prospective_exp116": prosp,
        "per_judge": per_judge_stats,
    }
    (RESULTS_DIR / "exp144_results.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    # Save CSV
    import csv
    with (RESULTS_DIR / "exp144_per_judge.csv").open("w", newline="", encoding="utf-8") as f:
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
    }, indent=2))


if __name__ == "__main__":
    main()
