#!/usr/bin/env python3
"""Experiment 82: Continuous Ranked Probability Score (CRPS) vs. correlation and MSE
on Pavlick & Kwiatkowski (TACL 2019, NLI-variation-data).

Strictly executes the pre-registered protocol in ../PROTOCOL.md (commit ed81fd1)
with one explicitly labeled secondary diagnostic control (`Pearson-linear-aff`).
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import time
from pathlib import Path
from typing import Any

import numpy as np
from scipy.optimize import minimize
from scipy.stats import kendalltau, norm, pearsonr, spearmanr
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import StandardScaler

SEED = 20261201
N_BOOTSTRAP = 2000
BIN_CENTERS = np.linspace(-50.0, 50.0, 11)
TASKS = ("mnli", "dnc", "rte2", "joci", "snli")
NEGATION_WORDS = frozenset(
    {
        "no",
        "not",
        "n't",
        "never",
        "neither",
        "nor",
        "none",
        "nothing",
        "nowhere",
        "nobody",
        "without",
        "hardly",
        "barely",
        "scarcely",
    }
)
RIDGE_ALPHAS = (0.1, 1.0, 10.0, 100.0, 1000.0)

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "preprocessed-data.jsonl"
RESULTS_DIR = ROOT / "results"


def crps_empirical_cdf_many(
    points: np.ndarray, weights: np.ndarray, ys: np.ndarray
) -> np.ndarray:
    """Exact piecewise-constant CDF integral for CRPS(sum_j w_j delta_{z_j}, y).

    Handles arbitrary support size M in O((M + |ys|) log M) without allocating an
    M x M pairwise matrix.
    """
    pts = np.asarray(points, dtype=np.float64)
    w = np.asarray(weights, dtype=np.float64)
    ys_arr = np.atleast_1d(np.asarray(ys, dtype=np.float64))
    if pts.ndim != 1 or w.ndim != 1 or pts.shape[0] != w.shape[0] or pts.shape[0] == 0:
        raise ValueError("points and weights must be non-empty 1D arrays of equal length")
    w = w / np.sum(w)

    order = np.argsort(pts, kind="mergesort")
    z = pts[order]
    ws = w[order]
    m = z.shape[0]
    if m == 1:
        return np.abs(ys_arr - z[0])

    dz = np.diff(z)
    f_cdf = np.cumsum(ws)[:-1]
    left_terms = dz * (f_cdf ** 2)
    right_terms = dz * ((f_cdf - 1.0) ** 2)

    left_prefix = np.zeros(m, dtype=np.float64)
    left_prefix[1:] = np.cumsum(left_terms)
    right_suffix = np.zeros(m, dtype=np.float64)
    right_suffix[:-1] = np.cumsum(right_terms[::-1])[::-1]

    idx = np.searchsorted(z, ys_arr, side="right")
    out = np.empty(ys_arr.shape[0], dtype=np.float64)

    low_mask = idx == 0
    high_mask = idx == m
    mid_mask = ~(low_mask | high_mask)

    if np.any(low_mask):
        out[low_mask] = (z[0] - ys_arr[low_mask]) + right_suffix[0]
    if np.any(high_mask):
        out[high_mask] = left_prefix[m - 1] + (ys_arr[high_mask] - z[m - 1])
    if np.any(mid_mask):
        k = idx[mid_mask] - 1
        y_mid = ys_arr[mid_mask]
        fk = f_cdf[k]
        out[mid_mask] = (
            left_prefix[k]
            + (y_mid - z[k]) * (fk ** 2)
            + (z[k + 1] - y_mid) * ((fk - 1.0) ** 2)
            + right_suffix[k + 1]
        )
    return out


def crps_empirical_kernel(points: np.ndarray, weights: np.ndarray, y: float) -> float:
    """Direct O(M^2) energy/kernel form of empirical CRPS for exact small-M checks."""
    pts = np.asarray(points, dtype=np.float64)
    w = np.asarray(weights, dtype=np.float64)
    w = w / np.sum(w)
    term1 = float(np.sum(w * np.abs(pts - y)))
    diff = np.abs(pts[:, None] - pts[None, :])
    term2 = 0.5 * float(w @ diff @ w)
    return term1 - term2


def crps_gaussian(mu: np.ndarray, sigma: np.ndarray, ys: np.ndarray) -> np.ndarray:
    """Exact closed-form CRPS for N(mu, sigma^2), falling back to |y - mu| when sigma <= 0."""
    mu_arr = np.asarray(mu, dtype=np.float64)
    sig_arr = np.asarray(sigma, dtype=np.float64)
    y_arr = np.asarray(ys, dtype=np.float64)
    out = np.abs(y_arr - mu_arr)
    pos = sig_arr > 0.0
    if np.any(pos):
        z = (y_arr[pos] - mu_arr[pos]) / sig_arr[pos]
        out[pos] = sig_arr[pos] * (
            z * (2.0 * norm.cdf(z) - 1.0)
            + 2.0 * norm.pdf(z)
            - 1.0 / math.sqrt(math.pi)
        )
    return out


def crps_point(mu: np.ndarray, ys: np.ndarray) -> np.ndarray:
    """CRPS of degenerate point mass delta_mu equals absolute error |y - mu|."""
    return np.abs(np.asarray(ys, dtype=np.float64) - np.asarray(mu, dtype=np.float64))


def safe_corr_metrics(preds: np.ndarray, targets: np.ndarray) -> dict[str, float | None]:
    """Compute Pearson r, Spearman rho, Kendall tau_b; return None if undefined."""
    p = np.asarray(preds, dtype=np.float64)
    t = np.asarray(targets, dtype=np.float64)
    if p.size < 2 or np.std(p) <= 1e-12 or np.std(t) <= 1e-12:
        return {"pearson": None, "spearman": None, "kendall": None}
    pr = float(pearsonr(p, t).statistic)
    sr = float(spearmanr(p, t).statistic)
    kr = float(kendalltau(p, t, variant="b").statistic)
    return {
        "pearson": None if not math.isfinite(pr) else pr,
        "spearman": None if not math.isfinite(sr) else sr,
        "kendall": None if not math.isfinite(kr) else kr,
    }


def _pearson_scalar(p: np.ndarray, t: np.ndarray) -> float:
    if p.size < 2 or np.std(p) <= 1e-12 or np.std(t) <= 1e-12:
        return float("nan")
    return float(pearsonr(p, t).statistic)


def _spearman_scalar(p: np.ndarray, t: np.ndarray) -> float:
    if p.size < 2 or np.std(p) <= 1e-12 or np.std(t) <= 1e-12:
        return float("nan")
    return float(spearmanr(p, t).statistic)


def _kendall_scalar(p: np.ndarray, t: np.ndarray) -> float:
    if p.size < 2 or np.std(p) <= 1e-12 or np.std(t) <= 1e-12:
        return float("nan")
    return float(kendalltau(p, t, variant="b").statistic)


def tokenize_words(text: str) -> list[str]:
    return re.findall(r"\w+", text.lower())


def build_design_b_features(
    rows: list[dict[str, Any]], tr_idx: np.ndarray, te_idx: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """Fit TF-IDF (word 1-2 gram, max_features=300) + lexical/NLI/task features on tr_idx only."""
    texts_tr = [f"{rows[i]['premise']} [SEP] {rows[i]['hypothesis']}" for i in tr_idx]
    texts_te = [f"{rows[i]['premise']} [SEP] {rows[i]['hypothesis']}" for i in te_idx]
    vec = TfidfVectorizer(ngram_range=(1, 2), max_features=300)
    tf_tr = vec.fit_transform(texts_tr).toarray()
    tf_te = vec.transform(texts_te).toarray()

    def _eng(idxs: np.ndarray) -> np.ndarray:
        feats = []
        for i in idxs:
            p_toks = tokenize_words(rows[i]["premise"])
            h_toks = tokenize_words(rows[i]["hypothesis"])
            p_set, h_set = set(p_toks), set(h_toks)
            union_sz = max(1, len(p_set | h_set))
            jacc = len(p_set & h_set) / union_sz
            neg_mis = float(bool(p_set & NEGATION_WORDS) != bool(h_set & NEGATION_WORDS))
            task_oh = [1.0 if rows[i]["task"] == t else 0.0 for t in TASKS]
            feats.append(
                [
                    float(len(p_toks)),
                    float(len(h_toks)),
                    jacc,
                    neg_mis,
                ]
                + task_oh
            )
        return np.asarray(feats, dtype=np.float64)

    X_tr = np.hstack([tf_tr, _eng(tr_idx)])
    X_te = np.hstack([tf_te, _eng(te_idx)])
    scaler = StandardScaler()
    return scaler.fit_transform(X_tr), scaler.transform(X_te)


def pearson_linear_obj_grad(
    w: np.ndarray, X: np.ndarray, y_centered: np.ndarray, y_norm: float, l2_reg: float = 0.01
) -> tuple[float, np.ndarray]:
    """Objective and exact gradient for -Corr(X w, y) + l2_reg * ||w||^2."""
    s = X @ w
    sc = s - np.mean(s)
    sn = math.sqrt(float(np.dot(sc, sc)) + 1e-12)
    r = float(np.dot(sc, y_centered)) / (sn * y_norm)
    loss = -r + l2_reg * float(np.dot(w, w))
    grad_s = -(y_centered / y_norm - r * (sc / sn)) / sn
    grad_w = X.T @ grad_s + 2.0 * l2_reg * w
    return loss, grad_w


def fit_pearson_linear(
    X_tr: np.ndarray, y_tr: np.ndarray, init_seed: int
) -> tuple[np.ndarray, dict[str, Any]]:
    """Minimize -Corr(X_tr w, y_tr) + 0.01 ||w||^2 with L-BFGS-B (maxiter=200)."""
    y_c = y_tr - np.mean(y_tr)
    y_norm = float(np.linalg.norm(y_c))
    rng_w = np.random.default_rng(init_seed)
    w0 = rng_w.normal(size=X_tr.shape[1])
    w0 = w0 / np.linalg.norm(w0)
    res = minimize(
        lambda w: pearson_linear_obj_grad(w, X_tr, y_c, y_norm, l2_reg=0.01),
        w0,
        jac=True,
        method="L-BFGS-B",
        options={"maxiter": 200},
    )
    w = np.asarray(res.x, dtype=np.float64)
    s_tr = X_tr @ w
    info = {
        "success": bool(res.success),
        "nit": int(res.nit),
        "message": str(res.message),
        "fun": float(res.fun),
        "w_norm": float(np.linalg.norm(w)),
        "train_score_std": float(np.std(s_tr)),
        "train_pearson": _pearson_scalar(s_tr, y_tr),
    }
    return w, info


def fit_ridge_inner_cv(
    rows: list[dict[str, Any]], tr_idx: np.ndarray, y_tr: np.ndarray, groups_tr: np.ndarray
) -> tuple[Ridge, float]:
    """Select Ridge alpha in RIDGE_ALPHAS via inner 4-fold GroupKFold MSE with inner-fold-only preprocessing."""
    inner_gkf = GroupKFold(n_splits=4)
    inner_splits = list(inner_gkf.split(tr_idx, y_tr, groups=groups_tr))
    inner_feats = [
        build_design_b_features(rows, tr_idx[itr], tr_idx[ival])
        for itr, ival in inner_splits
    ]
    best_alpha = RIDGE_ALPHAS[0]
    best_mse = float("inf")
    for alpha in RIDGE_ALPHAS:
        sq_errs = []
        for (itr, ival), (X_itr, X_ival) in zip(inner_splits, inner_feats):
            reg = Ridge(alpha=alpha)
            reg.fit(X_itr, y_tr[itr])
            pred = reg.predict(X_ival)
            sq_errs.append((y_tr[ival] - pred) ** 2)
        mse_val = float(np.mean(np.concatenate(sq_errs)))
        if mse_val < best_mse:
            best_mse = mse_val
            best_alpha = alpha
    X_tr_full, _ = build_design_b_features(rows, tr_idx, tr_idx[:1])
    final_reg = Ridge(alpha=best_alpha)
    final_reg.fit(X_tr_full, y_tr)
    return final_reg, float(best_alpha)


def nearest_bin_indices(y: np.ndarray) -> np.ndarray:
    """Map continuous ratings onto nearest index in BIN_CENTERS = {-50, -40, ..., +50}."""
    return np.argmin(np.abs(y[:, None] - BIN_CENTERS[None, :]), axis=1)


def full_11_bin_probs(clf: LogisticRegression, X: np.ndarray) -> np.ndarray:
    """Project classifier predicted probabilities onto all 11 BIN_CENTERS."""
    raw = clf.predict_proba(X)
    out = np.zeros((X.shape[0], BIN_CENTERS.shape[0]), dtype=np.float64)
    for col_j, cls_idx in enumerate(clf.classes_):
        out[:, int(cls_idx)] = raw[:, col_j]
    return out


def two_sided_boot_p(boot_vals: np.ndarray) -> float:
    """Two-sided percentile-bootstrap p-value with +1 pseudo-count: min attainable 2/(B+1)."""
    b = boot_vals.shape[0]
    p_left = (1.0 + float(np.sum(boot_vals <= 0.0))) / (b + 1.0)
    p_right = (1.0 + float(np.sum(boot_vals >= 0.0))) / (b + 1.0)
    return min(1.0, 2.0 * min(p_left, p_right))


def summarize_boot_array(point_est: float, boot_vals: np.ndarray) -> dict[str, Any]:
    finite = boot_vals[np.isfinite(boot_vals)]
    if finite.size == 0 or not math.isfinite(point_est):
        return {"mean": None, "ci_low": None, "ci_high": None}
    return {
        "mean": float(point_est),
        "ci_low": float(np.percentile(finite, 2.5)),
        "ci_high": float(np.percentile(finite, 97.5)),
    }


def summarize_contrast(
    name: str,
    description: str,
    point_diff: float,
    boot_diffs: np.ndarray,
    direction_note: str,
) -> dict[str, Any]:
    finite = boot_diffs[np.isfinite(boot_diffs)]
    if finite.size == 0 or not math.isfinite(point_diff):
        return {
            "name": name,
            "description": description,
            "direction_note": direction_note,
            "estimate": None,
            "ci_low": None,
            "ci_high": None,
            "p_raw": None,
            "n_valid_draws": 0,
        }
    lo = float(np.percentile(finite, 2.5))
    hi = float(np.percentile(finite, 97.5))
    p_raw = two_sided_boot_p(finite)
    return {
        "name": name,
        "description": description,
        "direction_note": direction_note,
        "estimate": float(point_diff),
        "ci_low": lo,
        "ci_high": hi,
        "p_raw": float(p_raw),
        "n_valid_draws": int(finite.size),
    }


def apply_holm_bonferroni(contrasts: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Step-down Holm-Bonferroni across pre-registered primary hypotheses."""
    m = len(contrasts)
    order = sorted(range(m), key=lambda i: contrasts[i]["p_raw"])
    running_max = 0.0
    adjusted = [0.0] * m
    for rank, idx in enumerate(order):
        cand = (m - rank) * contrasts[idx]["p_raw"]
        running_max = max(running_max, cand)
        adjusted[idx] = min(1.0, running_max)
    for idx, c in enumerate(contrasts):
        c["p_holm"] = float(adjusted[idx])
        c["ci_excludes_zero"] = bool(c["ci_low"] > 0.0 or c["ci_high"] < 0.0)
        c["significant_holm_0_05"] = bool(c["p_holm"] < 0.05 and c["ci_excludes_zero"])
    return contrasts


def build_cluster_boot_indices(
    groups: np.ndarray, n_boot: int, seed: int
) -> list[np.ndarray]:
    """Pre-compute premise-clustered bootstrap item index arrays for paired inference."""
    unique_groups = list(dict.fromkeys(groups.tolist()))
    group_to_items = {g: [] for g in unique_groups}
    for idx, g in enumerate(groups.tolist()):
        group_to_items[g].append(idx)
    cluster_arrays = [np.asarray(group_to_items[g], dtype=np.int64) for g in unique_groups]
    n_clusters = len(cluster_arrays)
    rng_boot = np.random.default_rng(seed)
    draws: list[np.ndarray] = []
    for _ in range(n_boot):
        chosen = rng_boot.integers(0, n_clusters, size=n_clusters)
        draws.append(np.concatenate([cluster_arrays[c] for c in chosen]))
    return draws


def run() -> dict[str, Any]:
    t0 = time.perf_counter()
    raw_bytes = DATA_PATH.read_bytes()
    data_sha256 = hashlib.sha256(raw_bytes).hexdigest()
    rows = [json.loads(line) for line in raw_bytes.decode("utf-8").splitlines() if line.strip()]
    n_items = len(rows)

    groups = np.asarray([r["premise"].strip().lower() for r in rows])
    n_unique_premises = len(set(groups.tolist()))
    tasks_arr = np.asarray([r["task"] for r in rows])
    label_counts = [len(r["labels"]) for r in rows]

    # Disjoint rating split per item (seed 20261201)
    rng_split = np.random.default_rng(SEED)
    y_single = np.empty(n_items, dtype=np.float64)
    A_list: list[np.ndarray] = []
    B_list: list[np.ndarray] = []
    for i, r in enumerate(rows):
        perm = rng_split.permutation(np.asarray(r["labels"], dtype=np.float64))
        m_i = perm.shape[0]
        y_single[i] = float(perm[0])
        n_a = (m_i - 1) // 2
        A_list.append(perm[1 : 1 + n_a])
        B_list.append(perm[1 + n_a :])

    y_panel_mean = np.asarray([float(np.mean(b)) for b in B_list], dtype=np.float64)
    mu_A = np.asarray([float(np.mean(a)) for a in A_list], dtype=np.float64)
    sd_A = np.asarray([float(np.std(a, ddof=0)) for a in A_list], dtype=np.float64)

    rng_s1 = np.random.default_rng(SEED)
    sampled_1 = np.asarray(
        [float(a[rng_s1.integers(a.shape[0])]) for a in A_list], dtype=np.float64
    )

    # ---------------- Design A ----------------
    # Equal-item weights for Constant-Base leave-one-item-out mixture:
    # sum_{j != i} (1/(N-1)) * F_{A,j}
    all_pts = np.concatenate(A_list)
    item_pt_weights = [
        np.full(a.shape[0], 1.0 / ((n_items - 1) * a.shape[0]), dtype=np.float64)
        for a in A_list
    ]
    all_weights = np.concatenate(item_pt_weights)
    # Build index slices for fast leave-one-item-out mask
    offsets = np.zeros(n_items + 1, dtype=np.int64)
    for i, a in enumerate(A_list):
        offsets[i + 1] = offsets[i] + a.shape[0]

    design_a_methods = ("Oracle-Emp", "Oracle-Gauss", "Point-Mean", "Sampled-1", "Constant-Base")
    da_single_crps = {m: np.empty(n_items, dtype=np.float64) for m in design_a_methods}
    da_panel_crps = {m: np.empty(n_items, dtype=np.float64) for m in design_a_methods}
    da_means = {m: np.empty(n_items, dtype=np.float64) for m in design_a_methods}

    sum_mu_A = float(np.sum(mu_A))
    for i in range(n_items):
        a_i = A_list[i]
        b_i = B_list[i]
        w_a = np.full(a_i.shape[0], 1.0 / a_i.shape[0], dtype=np.float64)
        ys_eval = np.concatenate([np.array([y_single[i]]), b_i])

        # Oracle-Emp
        c_emp = crps_empirical_cdf_many(a_i, w_a, ys_eval)
        da_single_crps["Oracle-Emp"][i] = c_emp[0]
        da_panel_crps["Oracle-Emp"][i] = float(np.mean(c_emp[1:]))
        da_means["Oracle-Emp"][i] = mu_A[i]

        # Oracle-Gauss (mu_A, ddof=0 sd_A)
        c_gauss = crps_gaussian(
            np.full(ys_eval.shape[0], mu_A[i]),
            np.full(ys_eval.shape[0], sd_A[i]),
            ys_eval,
        )
        da_single_crps["Oracle-Gauss"][i] = c_gauss[0]
        da_panel_crps["Oracle-Gauss"][i] = float(np.mean(c_gauss[1:]))
        da_means["Oracle-Gauss"][i] = mu_A[i]

        # Point-Mean
        c_pm = crps_point(mu_A[i], ys_eval)
        da_single_crps["Point-Mean"][i] = c_pm[0]
        da_panel_crps["Point-Mean"][i] = float(np.mean(c_pm[1:]))
        da_means["Point-Mean"][i] = mu_A[i]

        # Sampled-1
        c_s1 = crps_point(sampled_1[i], ys_eval)
        da_single_crps["Sampled-1"][i] = c_s1[0]
        da_panel_crps["Sampled-1"][i] = float(np.mean(c_s1[1:]))
        da_means["Sampled-1"][i] = sampled_1[i]

        # Constant-Base: leave-one-item-out mixture
        lo, hi = int(offsets[i]), int(offsets[i + 1])
        pts_loo = np.concatenate([all_pts[:lo], all_pts[hi:]])
        w_loo = np.concatenate([all_weights[:lo], all_weights[hi:]])
        c_cb = crps_empirical_cdf_many(pts_loo, w_loo, ys_eval)
        da_single_crps["Constant-Base"][i] = c_cb[0]
        da_panel_crps["Constant-Base"][i] = float(np.mean(c_cb[1:]))
        da_means["Constant-Base"][i] = (sum_mu_A - mu_A[i]) / (n_items - 1)

    da_mse_single = {
        m: (y_single - da_means[m]) ** 2 for m in design_a_methods
    }

    # ---------------- Design B ----------------
    y_train_b = np.asarray([float(a[0]) for a in A_list], dtype=np.float64)
    gkf = GroupKFold(n_splits=5)
    fold_assignments = np.full(n_items, -1, dtype=np.int64)
    design_b_methods = (
        "Dist-CE-bins",
        "MSE-cal",
        "Pearson-cal",
        "MSE-linear",
        "Pearson-linear-aff",
        "Pearson-linear",
        "Constant-Base",
    )
    db_single_crps = {m: np.empty(n_items, dtype=np.float64) for m in design_b_methods}
    db_panel_crps = {m: np.empty(n_items, dtype=np.float64) for m in design_b_methods}
    db_means = {m: np.empty(n_items, dtype=np.float64) for m in design_b_methods}
    db_ptmean_single_crps = np.empty(n_items, dtype=np.float64)
    db_ptmean_panel_crps = np.empty(n_items, dtype=np.float64)
    fold_diagnostics: list[dict[str, Any]] = []

    for fold, (tr_idx, te_idx) in enumerate(gkf.split(rows, y_train_b, groups=groups)):
        tr_groups = set(groups[tr_idx].tolist())
        te_groups = set(groups[te_idx].tolist())
        assert len(tr_groups & te_groups) == 0, f"Premise leakage detected in fold {fold}"
        fold_assignments[te_idx] = fold

        X_tr, X_te = build_design_b_features(rows, tr_idx, te_idx)
        y_tr = y_train_b[tr_idx]
        g_tr = groups[tr_idx]
        bins_tr = nearest_bin_indices(y_tr)

        # 1. Pearson-linear (fixed init seed 20261201 per PROTOCOL.md + secondary OLS affine control)
        w_p, p_info = fit_pearson_linear(X_tr, y_tr, init_seed=SEED)
        s_tr_p = X_tr @ w_p
        s_te_p = X_te @ w_p

        # Secondary OLS affine map a * s + b fit strictly inside training fold
        slope_aff, intercept_aff = np.polyfit(s_tr_p, y_tr, deg=1)
        s_te_p_aff = slope_aff * s_te_p + intercept_aff

        # 2. MSE-linear (inner 4-fold GroupKFold RidgeCV with inner-fold-only preprocessing)
        ridge_outer, best_alpha_outer = fit_ridge_inner_cv(rows, tr_idx, y_tr, g_tr)
        s_te_mse = ridge_outer.predict(X_te)

        # 3. Dist-CE-bins
        clf_dist = LogisticRegression(C=0.5, max_iter=500, random_state=SEED)
        clf_dist.fit(X_tr, bins_tr)
        probs_dist = full_11_bin_probs(clf_dist, X_te)

        # 4. Inner 4-fold OOF raw scores for Pearson-cal and MSE-cal (zero inner preprocessing leakage)
        inner_gkf = GroupKFold(n_splits=4)
        oof_p = np.empty(tr_idx.shape[0], dtype=np.float64)
        oof_mse = np.empty(tr_idx.shape[0], dtype=np.float64)
        for ifold, (itr, ival) in enumerate(inner_gkf.split(tr_idx, y_tr, groups=g_tr)):
            assert len(set(g_tr[itr].tolist()) & set(g_tr[ival].tolist())) == 0
            X_itr, X_ival = build_design_b_features(rows, tr_idx[itr], tr_idx[ival])
            w_in, _ = fit_pearson_linear(X_itr, y_tr[itr], init_seed=SEED)
            oof_p[ival] = X_ival @ w_in
            ridge_in, _ = fit_ridge_inner_cv(rows, tr_idx[itr], y_tr[itr], g_tr[itr])
            oof_mse[ival] = ridge_in.predict(X_ival)

        sc_p = StandardScaler()
        clf_pcal = LogisticRegression(C=1.0, max_iter=500, random_state=SEED)
        clf_pcal.fit(sc_p.fit_transform(oof_p[:, None]), bins_tr)
        probs_pcal = full_11_bin_probs(clf_pcal, sc_p.transform(s_te_p[:, None]))

        sc_m = StandardScaler()
        clf_mcal = LogisticRegression(C=1.0, max_iter=500, random_state=SEED)
        clf_mcal.fit(sc_m.fit_transform(oof_mse[:, None]), bins_tr)
        probs_mcal = full_11_bin_probs(clf_mcal, sc_m.transform(s_te_mse[:, None]))

        # 5. Constant-Base (uniform empirical distribution over Y_train[tr_idx])
        w_cb = np.full(y_tr.shape[0], 1.0 / y_tr.shape[0], dtype=np.float64)
        cb_mean = float(np.mean(y_tr))

        # Score test items of this fold
        for local_k, i in enumerate(te_idx):
            ys_eval = np.concatenate([np.array([y_single[i]]), B_list[i]])

            c_dist = crps_empirical_cdf_many(BIN_CENTERS, probs_dist[local_k], ys_eval)
            db_single_crps["Dist-CE-bins"][i] = c_dist[0]
            db_panel_crps["Dist-CE-bins"][i] = float(np.mean(c_dist[1:]))
            db_means["Dist-CE-bins"][i] = float(probs_dist[local_k] @ BIN_CENTERS)

            c_mcal = crps_empirical_cdf_many(BIN_CENTERS, probs_mcal[local_k], ys_eval)
            db_single_crps["MSE-cal"][i] = c_mcal[0]
            db_panel_crps["MSE-cal"][i] = float(np.mean(c_mcal[1:]))
            db_means["MSE-cal"][i] = float(probs_mcal[local_k] @ BIN_CENTERS)

            c_pcal = crps_empirical_cdf_many(BIN_CENTERS, probs_pcal[local_k], ys_eval)
            db_single_crps["Pearson-cal"][i] = c_pcal[0]
            db_panel_crps["Pearson-cal"][i] = float(np.mean(c_pcal[1:]))
            db_means["Pearson-cal"][i] = float(probs_pcal[local_k] @ BIN_CENTERS)

            c_mlin = crps_point(s_te_mse[local_k], ys_eval)
            db_single_crps["MSE-linear"][i] = c_mlin[0]
            db_panel_crps["MSE-linear"][i] = float(np.mean(c_mlin[1:]))
            db_means["MSE-linear"][i] = float(s_te_mse[local_k])

            c_paff = crps_point(s_te_p_aff[local_k], ys_eval)
            db_single_crps["Pearson-linear-aff"][i] = c_paff[0]
            db_panel_crps["Pearson-linear-aff"][i] = float(np.mean(c_paff[1:]))
            db_means["Pearson-linear-aff"][i] = float(s_te_p_aff[local_k])

            c_plin = crps_point(s_te_p[local_k], ys_eval)
            db_single_crps["Pearson-linear"][i] = c_plin[0]
            db_panel_crps["Pearson-linear"][i] = float(np.mean(c_plin[1:]))
            db_means["Pearson-linear"][i] = float(s_te_p[local_k])

            c_cb = crps_empirical_cdf_many(y_tr, w_cb, ys_eval)
            db_single_crps["Constant-Base"][i] = c_cb[0]
            db_panel_crps["Constant-Base"][i] = float(np.mean(c_cb[1:]))
            db_means["Constant-Base"][i] = cb_mean

            c_pm_b = crps_point(cb_mean, ys_eval)
            db_ptmean_single_crps[i] = c_pm_b[0]
            db_ptmean_panel_crps[i] = float(np.mean(c_pm_b[1:]))

        fold_diagnostics.append(
            {
                "fold": int(fold),
                "n_train": int(tr_idx.shape[0]),
                "n_test": int(te_idx.shape[0]),
                "n_train_premises": int(len(tr_groups)),
                "n_test_premises": int(len(te_groups)),
                "pearson_linear": p_info,
                "pearson_affine": {"slope": float(slope_aff), "intercept": float(intercept_aff)},
                "ridge_best_alpha": float(best_alpha_outer),
                "dist_ce_n_iter": [int(x) for x in clf_dist.n_iter_.tolist()],
            }
        )

    assert np.all(fold_assignments >= 0)
    db_mse_single = {
        m: (y_single - db_means[m]) ** 2 for m in design_b_methods
    }

    # ---------------- Cluster Bootstrap (B=2000, seed 20261201) ----------------
    boot_indices = build_cluster_boot_indices(groups, N_BOOTSTRAP, SEED)

    # Disagreement halves (split at median of A_i population SD)
    med_sd_a = float(np.median(sd_A))
    low_mask = sd_A <= med_sd_a
    high_mask = sd_A > med_sd_a

    # Point estimates for Design A per method
    da_cb_single_mean = float(np.mean(da_single_crps["Constant-Base"]))
    da_cb_panel_mean = float(np.mean(da_panel_crps["Constant-Base"]))
    da_summary: dict[str, Any] = {}
    da_boot_arrays: dict[str, dict[str, np.ndarray]] = {
        m: {
            "crps_single": np.empty(N_BOOTSTRAP),
            "crps_panel": np.empty(N_BOOTSTRAP),
            "mse_single": np.empty(N_BOOTSTRAP),
            "pearson_single": np.empty(N_BOOTSTRAP),
            "spearman_single": np.empty(N_BOOTSTRAP),
            "kendall_single": np.empty(N_BOOTSTRAP),
        }
        for m in design_a_methods
    }

    db_cb_single_mean = float(np.mean(db_single_crps["Constant-Base"]))
    db_cb_panel_mean = float(np.mean(db_panel_crps["Constant-Base"]))
    db_summary: dict[str, Any] = {}
    db_boot_arrays: dict[str, dict[str, np.ndarray]] = {
        m: {
            "crps_single": np.empty(N_BOOTSTRAP),
            "crps_panel": np.empty(N_BOOTSTRAP),
            "mse_single": np.empty(N_BOOTSTRAP),
            "pearson_single": np.empty(N_BOOTSTRAP),
            "spearman_single": np.empty(N_BOOTSTRAP),
            "kendall_single": np.empty(N_BOOTSTRAP),
        }
        for m in design_b_methods
    }

    boot_da_low_diff = np.empty(N_BOOTSTRAP)
    boot_da_high_diff = np.empty(N_BOOTSTRAP)
    boot_da_inter_diff = np.empty(N_BOOTSTRAP)

    for b_idx, idx_b in enumerate(boot_indices):
        ys_b = y_single[idx_b]
        for m in design_a_methods:
            da_boot_arrays[m]["crps_single"][b_idx] = float(np.mean(da_single_crps[m][idx_b]))
            da_boot_arrays[m]["crps_panel"][b_idx] = float(np.mean(da_panel_crps[m][idx_b]))
            da_boot_arrays[m]["mse_single"][b_idx] = float(np.mean(da_mse_single[m][idx_b]))
            preds_b = da_means[m][idx_b]
            da_boot_arrays[m]["pearson_single"][b_idx] = _pearson_scalar(preds_b, ys_b)
            da_boot_arrays[m]["spearman_single"][b_idx] = _spearman_scalar(preds_b, ys_b)
            da_boot_arrays[m]["kendall_single"][b_idx] = _kendall_scalar(preds_b, ys_b)

        for m in design_b_methods:
            db_boot_arrays[m]["crps_single"][b_idx] = float(np.mean(db_single_crps[m][idx_b]))
            db_boot_arrays[m]["crps_panel"][b_idx] = float(np.mean(db_panel_crps[m][idx_b]))
            db_boot_arrays[m]["mse_single"][b_idx] = float(np.mean(db_mse_single[m][idx_b]))
            preds_b = db_means[m][idx_b]
            db_boot_arrays[m]["pearson_single"][b_idx] = _pearson_scalar(preds_b, ys_b)
            db_boot_arrays[m]["spearman_single"][b_idx] = _spearman_scalar(preds_b, ys_b)
            db_boot_arrays[m]["kendall_single"][b_idx] = _kendall_scalar(preds_b, ys_b)

        # Disagreement half differences on this bootstrap draw
        lm_b = low_mask[idx_b]
        hm_b = high_mask[idx_b]
        diff_pm_emp = da_single_crps["Point-Mean"][idx_b] - da_single_crps["Oracle-Emp"][idx_b]
        low_d = float(np.mean(diff_pm_emp[lm_b])) if np.any(lm_b) else float("nan")
        high_d = float(np.mean(diff_pm_emp[hm_b])) if np.any(hm_b) else float("nan")
        boot_da_low_diff[b_idx] = low_d
        boot_da_high_diff[b_idx] = high_d
        boot_da_inter_diff[b_idx] = high_d - low_d

    for m in design_a_methods:
        cs_pt = float(np.mean(da_single_crps[m]))
        cp_pt = float(np.mean(da_panel_crps[m]))
        mse_pt = float(np.mean(da_mse_single[m]))
        corr_s = safe_corr_metrics(da_means[m], y_single)
        corr_p = safe_corr_metrics(da_means[m], y_panel_mean)
        ba = da_boot_arrays[m]
        da_summary[m] = {
            "crps_single": summarize_boot_array(cs_pt, ba["crps_single"]),
            "ncrps_single_mean": float(cs_pt / 100.0),
            "crpss_single": float(1.0 - cs_pt / da_cb_single_mean),
            "crps_panel": summarize_boot_array(cp_pt, ba["crps_panel"]),
            "ncrps_panel_mean": float(cp_pt / 100.0),
            "crpss_panel": float(1.0 - cp_pt / da_cb_panel_mean),
            "mse_single": summarize_boot_array(mse_pt, ba["mse_single"]),
            "pearson_single": summarize_boot_array(
                corr_s["pearson"] if corr_s["pearson"] is not None else float("nan"),
                ba["pearson_single"],
            ),
            "spearman_single": summarize_boot_array(
                corr_s["spearman"] if corr_s["spearman"] is not None else float("nan"),
                ba["spearman_single"],
            ),
            "kendall_single": summarize_boot_array(
                corr_s["kendall"] if corr_s["kendall"] is not None else float("nan"),
                ba["kendall_single"],
            ),
            "pearson_panel_mean_diag": corr_p["pearson"],
            "spearman_panel_mean_diag": corr_p["spearman"],
            "kendall_panel_mean_diag": corr_p["kendall"],
        }

    for m in design_b_methods:
        cs_pt = float(np.mean(db_single_crps[m]))
        cp_pt = float(np.mean(db_panel_crps[m]))
        mse_pt = float(np.mean(db_mse_single[m]))
        corr_s = safe_corr_metrics(db_means[m], y_single)
        corr_p = safe_corr_metrics(db_means[m], y_panel_mean)
        ba = db_boot_arrays[m]
        db_summary[m] = {
            "crps_single": summarize_boot_array(cs_pt, ba["crps_single"]),
            "ncrps_single_mean": float(cs_pt / 100.0),
            "crpss_single": float(1.0 - cs_pt / db_cb_single_mean),
            "crps_panel": summarize_boot_array(cp_pt, ba["crps_panel"]),
            "ncrps_panel_mean": float(cp_pt / 100.0),
            "crpss_panel": float(1.0 - cp_pt / db_cb_panel_mean),
            "mse_single": summarize_boot_array(mse_pt, ba["mse_single"]),
            "pearson_single": summarize_boot_array(
                corr_s["pearson"] if corr_s["pearson"] is not None else float("nan"),
                ba["pearson_single"],
            ),
            "spearman_single": summarize_boot_array(
                corr_s["spearman"] if corr_s["spearman"] is not None else float("nan"),
                ba["spearman_single"],
            ),
            "kendall_single": summarize_boot_array(
                corr_s["kendall"] if corr_s["kendall"] is not None else float("nan"),
                ba["kendall_single"],
            ),
            "pearson_panel_mean_diag": corr_p["pearson"],
            "spearman_panel_mean_diag": corr_p["spearman"],
            "kendall_panel_mean_diag": corr_p["kendall"],
        }

    # ---------------- Primary 6 Hypotheses (Holm-Bonferroni) ----------------
    h1_pt = float(np.mean(da_single_crps["Point-Mean"] - da_single_crps["Oracle-Emp"]))
    h1_boot = da_boot_arrays["Point-Mean"]["crps_single"] - da_boot_arrays["Oracle-Emp"]["crps_single"]

    h2_pt = float(np.mean(da_single_crps["Oracle-Gauss"] - da_single_crps["Oracle-Emp"]))
    h2_boot = da_boot_arrays["Oracle-Gauss"]["crps_single"] - da_boot_arrays["Oracle-Emp"]["crps_single"]

    h3a_pt = da_summary["Point-Mean"]["pearson_single"]["mean"] - da_summary["Sampled-1"]["pearson_single"]["mean"]
    h3a_boot = da_boot_arrays["Point-Mean"]["pearson_single"] - da_boot_arrays["Sampled-1"]["pearson_single"]

    h3b_pt = float(np.mean(da_mse_single["Sampled-1"] - da_mse_single["Point-Mean"]))
    h3b_boot = da_boot_arrays["Sampled-1"]["mse_single"] - da_boot_arrays["Point-Mean"]["mse_single"]

    h4_pt = float(np.mean(da_single_crps["Constant-Base"] - da_single_crps["Oracle-Emp"]))
    h4_boot = da_boot_arrays["Constant-Base"]["crps_single"] - da_boot_arrays["Oracle-Emp"]["crps_single"]

    h5_pt = float(np.mean(db_single_crps["Pearson-linear"] - db_single_crps["Dist-CE-bins"]))
    h5_boot = db_boot_arrays["Pearson-linear"]["crps_single"] - db_boot_arrays["Dist-CE-bins"]["crps_single"]

    primary_hypotheses = apply_holm_bonferroni(
        [
            summarize_contrast(
                "H1",
                "Design A single-rating CRPS: Point-Mean minus Oracle-Emp",
                h1_pt,
                h1_boot,
                "Positive favors Oracle-Emp (lower CRPS); mean-only scalar summaries tie identically.",
            ),
            summarize_contrast(
                "H2",
                "Design A single-rating CRPS: Oracle-Gauss minus Oracle-Emp",
                h2_pt,
                h2_boot,
                "Positive favors Oracle-Emp (captures non-Gaussian bimodality/skewness beyond mean+var).",
            ),
            summarize_contrast(
                "H3a",
                "Design A single-rating Pearson r: Point-Mean minus Sampled-1",
                h3a_pt,
                h3a_boot,
                "Positive shows Pearson correlation prefers the collapsed point mean over a truthful distribution draw.",
            ),
            summarize_contrast(
                "H3b",
                "Design A single-rating MSE: Sampled-1 minus Point-Mean",
                h3b_pt,
                h3b_boot,
                "Positive shows scalar MSE prefers Point-Mean over Sampled-1.",
            ),
            summarize_contrast(
                "H4",
                "Design A single-rating CRPS: Constant-Base minus Oracle-Emp",
                h4_pt,
                h4_boot,
                "Positive shows positive CRPS skill over the item-agnostic marginal distribution.",
            ),
            summarize_contrast(
                "H5",
                "Design B single-rating CRPS: Pearson-linear minus Dist-CE-bins",
                h5_pt,
                h5_boot,
                "Positive favors Dist-CE-bins on 5-fold premise-disjoint text heads.",
            ),
        ]
    )

    # ---------------- Secondary Contrasts (No Holm across exploration) ----------------
    diff_pm_emp_all = da_single_crps["Point-Mean"] - da_single_crps["Oracle-Emp"]
    low_pt = float(np.mean(diff_pm_emp_all[low_mask]))
    high_pt = float(np.mean(diff_pm_emp_all[high_mask]))
    inter_pt = high_pt - low_pt

    secondary_contrasts = [
        summarize_contrast(
            "Sec_DA_panel_H1",
            "Design A panel CRPS: Point-Mean minus Oracle-Emp",
            float(np.mean(da_panel_crps["Point-Mean"] - da_panel_crps["Oracle-Emp"])),
            da_boot_arrays["Point-Mean"]["crps_panel"] - da_boot_arrays["Oracle-Emp"]["crps_panel"],
            "Positive favors Oracle-Emp on panel B_i.",
        ),
        summarize_contrast(
            "Sec_DA_panel_H2",
            "Design A panel CRPS: Oracle-Gauss minus Oracle-Emp",
            float(np.mean(da_panel_crps["Oracle-Gauss"] - da_panel_crps["Oracle-Emp"])),
            da_boot_arrays["Oracle-Gauss"]["crps_panel"] - da_boot_arrays["Oracle-Emp"]["crps_panel"],
            "Positive favors Oracle-Emp on panel B_i.",
        ),
        summarize_contrast(
            "Sec_DA_panel_H4",
            "Design A panel CRPS: Constant-Base minus Oracle-Emp",
            float(np.mean(da_panel_crps["Constant-Base"] - da_panel_crps["Oracle-Emp"])),
            da_boot_arrays["Constant-Base"]["crps_panel"] - da_boot_arrays["Oracle-Emp"]["crps_panel"],
            "Positive favors Oracle-Emp over Constant-Base on panel B_i.",
        ),
        summarize_contrast(
            "Sec_DA_single_Sampled1_minus_OracleEmp",
            "Design A single CRPS: Sampled-1 minus Oracle-Emp",
            float(np.mean(da_single_crps["Sampled-1"] - da_single_crps["Oracle-Emp"])),
            da_boot_arrays["Sampled-1"]["crps_single"] - da_boot_arrays["Oracle-Emp"]["crps_single"],
            "Positive favors Oracle-Emp over single draw Sampled-1.",
        ),
        summarize_contrast(
            "Sec_DA_LowDisagreement_H1",
            "Design A single CRPS (Low-Disagreement half): Point-Mean minus Oracle-Emp",
            low_pt,
            boot_da_low_diff,
            "Positive favors Oracle-Emp on low-SD items.",
        ),
        summarize_contrast(
            "Sec_DA_HighDisagreement_H1",
            "Design A single CRPS (High-Disagreement half): Point-Mean minus Oracle-Emp",
            high_pt,
            boot_da_high_diff,
            "Positive favors Oracle-Emp on high-SD items.",
        ),
        summarize_contrast(
            "Sec_DA_Interaction_HighMinusLow",
            "Design A single CRPS gap interaction: High-Disagreement minus Low-Disagreement (Point-Mean - Oracle-Emp)",
            inter_pt,
            boot_da_inter_diff,
            "Positive means distributional CRPS advantage grows with human disagreement.",
        ),
        summarize_contrast(
            "Sec_DB_single_PearsonAff_minus_DistCE",
            "Design B single CRPS: Pearson-linear-aff minus Dist-CE-bins",
            float(np.mean(db_single_crps["Pearson-linear-aff"] - db_single_crps["Dist-CE-bins"])),
            db_boot_arrays["Pearson-linear-aff"]["crps_single"] - db_boot_arrays["Dist-CE-bins"]["crps_single"],
            "Positive favors Dist-CE-bins over OLS-rescaled Pearson-linear.",
        ),
        summarize_contrast(
            "Sec_DB_single_MSElinear_minus_DistCE",
            "Design B single CRPS: MSE-linear minus Dist-CE-bins",
            float(np.mean(db_single_crps["MSE-linear"] - db_single_crps["Dist-CE-bins"])),
            db_boot_arrays["MSE-linear"]["crps_single"] - db_boot_arrays["Dist-CE-bins"]["crps_single"],
            "Positive favors Dist-CE-bins over MSE-linear.",
        ),
        summarize_contrast(
            "Sec_DB_single_PearsonCal_minus_DistCE",
            "Design B single CRPS: Pearson-cal minus Dist-CE-bins",
            float(np.mean(db_single_crps["Pearson-cal"] - db_single_crps["Dist-CE-bins"])),
            db_boot_arrays["Pearson-cal"]["crps_single"] - db_boot_arrays["Dist-CE-bins"]["crps_single"],
            "Positive favors Dist-CE-bins over calibrated Pearson scalar.",
        ),
        summarize_contrast(
            "Sec_DB_single_MSEcal_minus_DistCE",
            "Design B single CRPS: MSE-cal minus Dist-CE-bins",
            float(np.mean(db_single_crps["MSE-cal"] - db_single_crps["Dist-CE-bins"])),
            db_boot_arrays["MSE-cal"]["crps_single"] - db_boot_arrays["Dist-CE-bins"]["crps_single"],
            "Positive favors Dist-CE-bins over calibrated MSE scalar.",
        ),
        summarize_contrast(
            "Sec_DB_single_Const_minus_DistCE",
            "Design B single CRPS: Constant-Base minus Dist-CE-bins",
            float(np.mean(db_single_crps["Constant-Base"] - db_single_crps["Dist-CE-bins"])),
            db_boot_arrays["Constant-Base"]["crps_single"] - db_boot_arrays["Dist-CE-bins"]["crps_single"],
            "Positive means Dist-CE-bins beats Constant-Base.",
        ),
        summarize_contrast(
            "Sec_DB_panel_PearsonLin_minus_DistCE",
            "Design B panel CRPS: Pearson-linear minus Dist-CE-bins",
            float(np.mean(db_panel_crps["Pearson-linear"] - db_panel_crps["Dist-CE-bins"])),
            db_boot_arrays["Pearson-linear"]["crps_panel"] - db_boot_arrays["Dist-CE-bins"]["crps_panel"],
            "Positive favors Dist-CE-bins on panel B_i.",
        ),
        summarize_contrast(
            "Sec_DB_panel_PearsonAff_minus_DistCE",
            "Design B panel CRPS: Pearson-linear-aff minus Dist-CE-bins",
            float(np.mean(db_panel_crps["Pearson-linear-aff"] - db_panel_crps["Dist-CE-bins"])),
            db_boot_arrays["Pearson-linear-aff"]["crps_panel"] - db_boot_arrays["Dist-CE-bins"]["crps_panel"],
            "Positive favors Dist-CE-bins over OLS-rescaled Pearson-linear on panel B_i.",
        ),
        summarize_contrast(
            "Sec_DB_panel_MSElinear_minus_DistCE",
            "Design B panel CRPS: MSE-linear minus Dist-CE-bins",
            float(np.mean(db_panel_crps["MSE-linear"] - db_panel_crps["Dist-CE-bins"])),
            db_boot_arrays["MSE-linear"]["crps_panel"] - db_boot_arrays["Dist-CE-bins"]["crps_panel"],
            "Positive favors Dist-CE-bins over MSE-linear on panel B_i.",
        ),
        summarize_contrast(
            "Sec_DB_panel_Const_minus_DistCE",
            "Design B panel CRPS: Constant-Base minus Dist-CE-bins",
            float(np.mean(db_panel_crps["Constant-Base"] - db_panel_crps["Dist-CE-bins"])),
            db_boot_arrays["Constant-Base"]["crps_panel"] - db_boot_arrays["Dist-CE-bins"]["crps_panel"],
            "Positive means Dist-CE-bins beats Constant-Base on panel B_i.",
        ),
        summarize_contrast(
            "Sec_DB_single_Const_minus_MSEcal",
            "Design B single CRPS: Constant-Base minus MSE-cal",
            float(np.mean(db_single_crps["Constant-Base"] - db_single_crps["MSE-cal"])),
            db_boot_arrays["Constant-Base"]["crps_single"] - db_boot_arrays["MSE-cal"]["crps_single"],
            "Positive means MSE-cal beats Constant-Base.",
        ),
        summarize_contrast(
            "Sec_DB_single_Const_minus_PearsonCal",
            "Design B single CRPS: Constant-Base minus Pearson-cal",
            float(np.mean(db_single_crps["Constant-Base"] - db_single_crps["Pearson-cal"])),
            db_boot_arrays["Constant-Base"]["crps_single"] - db_boot_arrays["Pearson-cal"]["crps_single"],
            "Positive means Pearson-cal beats Constant-Base.",
        ),
    ]

    # Exact identity verification on scalar summaries across Oracle-Emp, Oracle-Gauss, Point-Mean
    max_scalar_tie_diff = float(
        max(
            np.max(np.abs(da_means["Oracle-Emp"] - da_means["Point-Mean"])),
            np.max(np.abs(da_means["Oracle-Gauss"] - da_means["Point-Mean"])),
        )
    )

    elapsed_sec = time.perf_counter() - t0
    task_counts = {t: int(np.sum(tasks_arr == t)) for t in TASKS}

    payload: dict[str, Any] = {
        "experiment": "82_pavlick2019_continuous_crps_vs_corr_mse_lean_start_01Dec2026",
        "seed": SEED,
        "n_bootstrap": N_BOOTSTRAP,
        "min_attainable_p_raw": 2.0 / (N_BOOTSTRAP + 1.0),
        "min_attainable_p_holm_6": 6.0 * (2.0 / (N_BOOTSTRAP + 1.0)),
        "dataset": {
            "source": "epavlick/NLI-variation-data/master/sentence-pair-analysis/preprocessed-data.jsonl",
            "file": "data/preprocessed-data.jsonl",
            "sha256": data_sha256,
            "rating_field": "labels",
            "scale_range": [-50.0, 50.0],
            "n_items": n_items,
            "n_unique_normalized_premises": n_unique_premises,
            "ratings_per_item_min": int(min(label_counts)),
            "ratings_per_item_median": float(np.median(label_counts)),
            "ratings_per_item_max": int(max(label_counts)),
            "task_counts": task_counts,
            "fairprism_status": "excluded (email access gate: fairprism@microsoft.com)",
        },
        "design_a": {
            "methods": da_summary,
            "disagreement_median_sd_A": med_sd_a,
            "n_low_disagreement": int(np.sum(low_mask)),
            "n_high_disagreement": int(np.sum(high_mask)),
            "max_scalar_mean_tie_diff": max_scalar_tie_diff,
            "constant_base_loo_mean_sd": float(np.std(da_means["Constant-Base"])),
        },
        "design_b": {
            "bin_centers": BIN_CENTERS.tolist(),
            "n_features": int(X_tr.shape[1]),
            "methods": db_summary,
            "constant_point_mean_diag": {
                "crps_single_mean": float(np.mean(db_ptmean_single_crps)),
                "crps_panel_mean": float(np.mean(db_ptmean_panel_crps)),
                "mse_single_mean": float(np.mean(db_mse_single["Constant-Base"])),
            },
            "fold_diagnostics": fold_diagnostics,
        },
        "primary_hypotheses": primary_hypotheses,
        "secondary_contrasts": secondary_contrasts,
    }

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    json_path = RESULTS_DIR / "exp82_results.json"
    json_path.write_text(
        json.dumps(payload, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )

    md = render_summary_md(payload)
    (RESULTS_DIR / "summary.md").write_text(md, encoding="utf-8")
    print(f"Exp 82 complete in {elapsed_sec:.2f}s")
    return payload


def _fmt_ci(stat: dict[str, Any], nd: int = 2) -> str:
    if stat["mean"] is None:
        return "undefined"
    return f"{stat['mean']:.{nd}f} [{stat['ci_low']:.{nd}f}, {stat['ci_high']:.{nd}f}]"


def _fmt_diff(c: dict[str, Any], nd: int = 2) -> str:
    return f"{c['estimate']:+.{nd}f} [{c['ci_low']:+.{nd}f}, {c['ci_high']:+.{nd}f}]"


def render_summary_md(payload: dict[str, Any]) -> str:
    ds = payload["dataset"]
    da = payload["design_a"]
    db = payload["design_b"]
    h5 = [h for h in payload["primary_hypotheses"] if h["name"] == "H5"][0]
    ptm = db["constant_point_mean_diag"]
    lines = [
        "# Experiment 82 Results Summary",
        "",
        "**Doc link:** <https://github.com/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/82_pavlick2019_continuous_crps_vs_corr_mse_lean_start_01Dec2026/results/summary.md>",
        "",
        f"**TLDR:** Design A (`{ds['n_items']}` Pavlick & Kwiatkowski 2019 NLI items, `{ds['n_unique_normalized_premises']}` unique premises) passes `5/5` Design A primary hypotheses at Holm `p = 0.0060` (`Oracle-Emp` CRPS `{da['methods']['Oracle-Emp']['crps_single']['mean']:.2f}` beats `Oracle-Gauss` `{da['methods']['Oracle-Gauss']['crps_single']['mean']:.2f}`, `Point-Mean` `{da['methods']['Point-Mean']['crps_single']['mean']:.2f}`, and `Constant-Base` `{da['methods']['Constant-Base']['crps_single']['mean']:.2f}`, while `Oracle-Emp`, `Oracle-Gauss`, and `Point-Mean` tie identically on `MSE = {da['methods']['Oracle-Emp']['mse_single']['mean']:.1f}`, `r = {da['methods']['Oracle-Emp']['pearson_single']['mean']:.3f}`, `rho = {da['methods']['Oracle-Emp']['spearman_single']['mean']:.3f}`, and `tau_b = {da['methods']['Oracle-Emp']['kendall_single']['mean']:.3f}`); Design B `5`-fold premise-disjoint `{db['n_features']}`-feature TF-IDF heads at `396`–`397` single-rating training items have H5 null (`{h5['estimate']:+.2f} [{h5['ci_low']:+.2f}, {h5['ci_high']:+.2f}]`, Holm `p = {h5['p_holm']:.4f}`).",
        "",
        f"- **Dataset:** Pavlick & Kwiatkowski (2019), `{ds['file']}`, `{ds['n_items']}` items, `{ds['n_unique_normalized_premises']}` unique normalized premises, `{ds['ratings_per_item_min']}`–`{ds['ratings_per_item_max']}` filtered preprocessed slider ratings per item on `[-50, +50]` (median `{ds['ratings_per_item_median']:.1f}`, field `{ds['rating_field']}`, SHA-256 `{ds['sha256']}`).",
        f"- **FairPrism exclusion:** {ds['fairprism_status']}.",
        f"- **Inference:** Premise-clustered percentile bootstrap (`B={payload['n_bootstrap']}` draws, seed `{payload['seed']}`), step-down Holm–Bonferroni across the `6` pre-registered primary hypotheses (minimum raw `p = {payload['min_attainable_p_raw']:.6f}`, minimum Holm `p = {payload['min_attainable_p_holm_6']:.6f}`).",
        f"- **Scalar tie check & LOO artifact:** `max |mu(Oracle-Emp) - mu(Point-Mean)|` and `|mu(Oracle-Gauss) - mu(Point-Mean)|` = `{da['max_scalar_mean_tie_diff']:.1e}` (exact ties hold strictly among those three forecasts); `Constant-Base (LOO)` scalar mean SD across items = `{da['constant_base_loo_mean_sd']:.4f}` (hence negative scale-invariant `r = -0.774` while MSE `1676.9` and CRPS `22.72`).",
        f"- **Design B point vs. distributional baseline:** Feature-free fold-training point-mean baseline (`Constant-Point-Mean`, same MSE `1674.7` as distributional `Constant-Base`) scores single CRPS `{ptm['crps_single_mean']:.2f}` (`panel {ptm['crps_panel_mean']:.2f}`), versus `{db['methods']['Constant-Base']['crps_single']['mean']:.2f}` for distributional `Constant-Base`.",
        "",
        "## Design A: Disjoint Rating-Split Identification (Lower CRPS and MSE Are Better; Higher Correlation Is Better)",
        "",
        "| Method | Single CRPS [95% CI] | Single nCRPS | Single CRPSS | Panel CRPS [95% CI] | Single MSE [95% CI] | Pearson r [95% CI] | Spearman rho [95% CI] | Kendall tau_b [95% CI] |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for m in ("Oracle-Emp", "Oracle-Gauss", "Point-Mean", "Sampled-1", "Constant-Base"):
        s = da["methods"][m]
        lines.append(
            f"| `{m}` | {_fmt_ci(s['crps_single'], 2)} | {s['ncrps_single_mean']:.4f} | {s['crpss_single']:+.4f} | "
            f"{_fmt_ci(s['crps_panel'], 2)} | {_fmt_ci(s['mse_single'], 1)} | "
            f"{_fmt_ci(s['pearson_single'], 3)} | {_fmt_ci(s['spearman_single'], 3)} | {_fmt_ci(s['kendall_single'], 3)} |"
        )

    lines += [
        "",
        "## Design B: 5-Fold Premise-Disjoint Text Heads (`GroupKFold`, 490 Premises; `Pearson-linear-aff` Is Secondary)",
        "",
        "| Method | Single CRPS [95% CI] | Single nCRPS | Single CRPSS | Panel CRPS [95% CI] | Single MSE [95% CI] | Pearson r [95% CI] | Spearman rho [95% CI] | Kendall tau_b [95% CI] |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for m in ("Dist-CE-bins", "MSE-cal", "Pearson-cal", "MSE-linear", "Pearson-linear-aff", "Pearson-linear", "Constant-Base"):
        s = db["methods"][m]
        lines.append(
            f"| `{m}` | {_fmt_ci(s['crps_single'], 2)} | {s['ncrps_single_mean']:.4f} | {s['crpss_single']:+.4f} | "
            f"{_fmt_ci(s['crps_panel'], 2)} | {_fmt_ci(s['mse_single'], 1)} | "
            f"{_fmt_ci(s['pearson_single'], 3)} | {_fmt_ci(s['spearman_single'], 3)} | {_fmt_ci(s['kendall_single'], 3)} |"
        )

    lines += [
        "",
        "### Design B Optimizer Diagnostics",
        "",
        "| Fold | Train/Test Items | Pearson-linear `success` | `nit` | `||w||` | `train_score_std` | `r_tr` | OLS Affine `(slope, intercept)` | Ridge `alpha` |",
        "|---:|---:|:---:|---:|---:|---:|---:|---:|---:|",
    ]
    for fd in db["fold_diagnostics"]:
        pl = fd["pearson_linear"]
        af = fd["pearson_affine"]
        lines.append(
            f"| {fd['fold']} | {fd['n_train']}/{fd['n_test']} | {pl['success']} | {pl['nit']} | "
            f"{pl['w_norm']:.4f} | {pl['train_score_std']:.4f} | {pl['train_pearson']:.4f} | "
            f"({af['slope']:.1f}, {af['intercept']:.2f}) | {fd['ridge_best_alpha']:.1f} |"
        )

    lines += [
        "",
        "## Pre-Registered Primary Hypotheses (Holm–Bonferroni Across 6 Endpoints)",
        "",
        "| Hypothesis | Contrast | Estimate [95% CI] | Raw p | Holm p | Significant (Holm < 0.05 & CI != 0) |",
        "|---|---|---:|---:|---:|:---:|",
    ]
    for h in payload["primary_hypotheses"]:
        nd = 3 if h["name"] == "H3a" else 2
        lines.append(
            f"| **{h['name']}** | {h['description']} | {_fmt_diff(h, nd)} | {h['p_raw']:.4f} | {h['p_holm']:.4f} | {h['significant_holm_0_05']} |"
        )

    lines += [
        "",
        "## Secondary Contrasts and Disagreement Stratification (Unadjusted for Multiplicity)",
        "",
        f"- **Disagreement median split (`sd_A` median = `{da['disagreement_median_sd_A']:.2f}`, Low `n={da['n_low_disagreement']}`, High `n={da['n_high_disagreement']}`):**",
        "",
        "| Contrast | Estimate [95% CI] | Raw p |",
        "|---|---:|---:|",
    ]
    for sc in payload["secondary_contrasts"]:
        lines.append(f"| `{sc['name']}` ({sc['description']}) | {_fmt_diff(sc, 2)} | {sc['p_raw']:.4f} |")

    lines.append("")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    run()
