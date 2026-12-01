"""Experiment 78 (12-01-2026) shared library: scores, calibrators, bootstraps and Holm, as fixed in PROTOCOL.md.

Scoring conventions (PROTOCOL.md Section 4, src/judge_scores/judge_scores/core.py):
  * every forecast is floored q <- (1 - K*1e-6) q + 1e-6 immediately before scoring (never np.clip);
  * an item's proper score is the unbiased per-sample individual-rating risk: the expected score of one rating drawn from the item's
    empirical human distribution p_hat. Because Brier, CE and nRPS are linear in the one-hot rating, we store per item the K-vector
    "score if the rating were k" (`onehot_scores`), averaged over training draws; the item score is that vector dotted with p_hat;
  * multiclass Brier = sum_r q_r^2 - 2 q_y + 1 in [0, 2] (NOT the per-class mean of Experiment 29's brier_per_item);
  * nRPS = (K-1)^-1 sum_{m<K-1} (F_q(m) - 1{y<=m})^2 in [0, 1]; CE = -log q_y in nats; TVD = 0.5 sum |q - p_hat|.
Calibrators: the Experiment 29 1D scalar_cal and (K+2) logit_cal maps (copied from
experiments/29_*/scripts/calibrate_and_score_exp29.py lines 42-147 with the gradient-norm assert turned into a recorded count;
tests/test_exp78.py checks the copy against the original).
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import minimize
from scipy.special import softmax
from scipy.stats import rankdata

FLOOR = 1e-6
TOL = 1e-12
B_BOOT = 4000
SEED_ROOT = 20261201
EXP_ID = 78
RULES = ("brier", "ce", "nrps")
LAMBDA_FIXED = 0.2                      # S1/S2 Pearson-then-calibrate ridge (PROTOCOL.md Section 5 item 1)
LAMBDA_GRID = (0.05, 0.2, 1.0, 5.0)     # S3: Experiment 29's 4-fold CV grid (calibrate_and_score_exp29.py line 20)
GNORM_OK = 1e-6                         # Experiment 29's convergence criterion (line 109)


# ----------------------------------------------------------------------------------------------------------- scoring
def floor_probs(q, floor: float = FLOOR):
    q = np.asarray(q, dtype=np.float64)
    k = q.shape[-1]
    return (1.0 - k * floor) * q + floor


def renorm(q):
    """float32 archives: cast to float64 and renormalize rows to sum exactly to 1 (changes values by <= ~1e-7)."""
    q = np.asarray(q, dtype=np.float64)
    q = np.clip(q, 0.0, None)  # float32 rounding can give -0.0; no other clipping is applied anywhere
    return q / q.sum(-1, keepdims=True)


def onehot_scores(q, rule: str):
    """q [..., K] (already floored) -> [..., K]: the score of q if the observed rating were k."""
    q = np.asarray(q, dtype=np.float64)
    K = q.shape[-1]
    if rule == "brier":
        return (q * q).sum(-1, keepdims=True) - 2.0 * q + 1.0
    if rule == "ce":
        return -np.log(q)
    if rule == "nrps":
        F = np.cumsum(q, -1)[..., :-1]                                    # [..., K-1]
        G = (np.arange(K)[:, None] <= np.arange(K - 1)[None, :]).astype(float)  # G[k, m] = 1{k <= m}
        return ((F[..., None, :] - G) ** 2).mean(-1)                      # [..., K]
    raise ValueError(rule)


def item_score(onehot, p_hat):
    """Expected score under p_hat: onehot [..., K] . p_hat [..., K]."""
    return (np.asarray(onehot) * np.asarray(p_hat)).sum(-1)


def tvd(q, p_hat):
    return 0.5 * np.abs(np.asarray(q) - np.asarray(p_hat)).sum(-1)


def mode_weights(v):
    """w_mode(v, r): ties within 1e-12 of the max share the weight equally."""
    v = np.asarray(v, dtype=np.float64)
    t = v >= v.max(-1, keepdims=True) - TOL
    return t / t.sum(-1, keepdims=True)


def tie_levels(values):
    order = np.argsort(values, kind="mergesort")
    lev = np.empty(len(values), dtype=np.int64)
    lev[order] = np.r_[0, np.cumsum(np.diff(values[order]) > TOL)]
    return lev


def safe_pearson(x, y):
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    if np.ptp(x) <= TOL or np.ptp(y) <= TOL:
        return float("nan")
    xc, yc = x - x.mean(), y - y.mean()
    return float((xc @ yc) / (np.linalg.norm(xc) * np.linalg.norm(yc)))


def safe_spearman(x, y):
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    if np.ptp(x) <= TOL or np.ptp(y) <= TOL:
        return float("nan")
    return safe_pearson(rankdata(tie_levels(x)), rankdata(tie_levels(y)))


def matched_rule(dataset: str) -> str:
    """Encoding-matched primary proper score (PROTOCOL.md Section 4 table)."""
    unordered = ("chaosnli_snli", "chaosnli_mnli", "chaosnli_alphanli", "chaos3", "chaos3_snli", "chaos3_mnli", "alpha2")
    return "brier" if any(dataset.startswith(u) for u in unordered) else "nrps"


# ------------------------------------------------------------------------- Experiment 29 calibrators (copied, see doc)
def u_pos_for_k(n_cat: int) -> np.ndarray:
    return np.array([(2.0 * k / (n_cat - 1)) - 1.0 for k in range(n_cat)], dtype=np.float64)


def centered_log_probs(q: np.ndarray) -> np.ndarray:
    # Experiment 29's calibrator FEATURE (not a scoring floor): log of q clipped at 1e-5, centered.
    lq = np.log(np.clip(q, 1e-5, 1.0))
    return lq - lq.mean(axis=1, keepdims=True)


def _cal_loss_and_grad(theta, ell, m_std, p_cal, a0, u_pos, lam, use_logits):
    n_items, n_cat = p_cal.shape
    a_full = np.append(theta[: n_cat - 1], -np.sum(theta[: n_cat - 1]))
    b1, b2 = float(theta[-2]), float(theta[-1])
    tau = float(theta[n_cat - 1]) if use_logits else 0.0
    logits = a_full[None, :] + b1 * (m_std[:, None] * u_pos[None, :]) + b2 * (m_std[:, None] * (u_pos[None, :] ** 2))
    if use_logits and ell is not None:
        logits = logits + tau * ell
    probs = softmax(logits, axis=1)
    da = a_full - a0
    ce = float(-np.sum(p_cal * np.log(np.clip(probs, 1e-12, 1.0))) / n_items)
    reg = 0.5 * (lam / n_items) * float(np.sum(da ** 2) + tau ** 2 + b1 ** 2 + b2 ** 2)
    diff = (probs - p_cal) / n_items
    ga_full = diff.sum(axis=0) + (lam / n_items) * da
    g_a = ga_full[: n_cat - 1] - ga_full[n_cat - 1]
    g_b1 = float(np.sum(diff * (m_std[:, None] * u_pos[None, :]))) + (lam / n_items) * b1
    g_b2 = float(np.sum(diff * (m_std[:, None] * (u_pos[None, :] ** 2)))) + (lam / n_items) * b2
    if use_logits and ell is not None:
        g_tau = float(np.sum(diff * ell)) + (lam / n_items) * tau
        grad = np.concatenate([g_a, [g_tau, g_b1, g_b2]])
    else:
        grad = np.concatenate([g_a, [g_b1, g_b2]])
    return ce + reg, grad.astype(np.float64)


def fit_calibrator_single(ell_cal, m_std_cal, p_cal, lam, use_logits):
    n_cat = p_cal.shape[1]
    prior = (p_cal.sum(axis=0) + 0.5) / (len(p_cal) + 0.5 * n_cat)
    a0 = np.log(prior) - np.mean(np.log(prior))
    u_pos = u_pos_for_k(n_cat)
    n_extra = 3 if use_logits else 2
    theta0 = np.concatenate([a0[: n_cat - 1], np.zeros(n_extra, dtype=np.float64)])
    if use_logits:
        theta0[n_cat - 1] = 1.0
    res = minimize(lambda th: _cal_loss_and_grad(th, ell_cal, m_std_cal, p_cal, a0, u_pos, lam, use_logits),
                   theta0, jac=True, method="L-BFGS-B", options={"ftol": 1e-15, "gtol": 1e-12, "maxiter": 600})
    gnorm = float(np.linalg.norm(res.jac, ord=np.inf))
    return res.x, gnorm


def apply_calibrator(theta, q, mu_cal, sd_cal, use_logits):
    n_cat = q.shape[1]
    grid = np.arange(n_cat, dtype=np.float64)
    u_pos = u_pos_for_k(n_cat)
    a_full = np.append(theta[: n_cat - 1], -np.sum(theta[: n_cat - 1]))
    b1, b2 = float(theta[-2]), float(theta[-1])
    m_std = ((q @ grid) - mu_cal) / (sd_cal + 1e-6)
    logits = a_full[None, :] + b1 * (m_std[:, None] * u_pos[None, :]) + b2 * (m_std[:, None] * (u_pos[None, :] ** 2))
    if use_logits:
        logits = logits + float(theta[n_cat - 1]) * centered_log_probs(q)
    return softmax(logits, axis=1)


def rps_per_item_29(q, h):
    """Experiment 29's CV selection criterion (un-normalized by nothing: mean over K-1 thresholds = nRPS)."""
    n_cat = q.shape[1]
    cq = np.cumsum(q, axis=1)[:, : n_cat - 1]
    ch = np.cumsum(h, axis=1)[:, : n_cat - 1]
    return np.mean((cq - ch) ** 2 + ch * (1.0 - ch), axis=1)


def fit_and_apply_cv(q_cal, p_cal, q_eval, use_logits):
    """Experiment 29 calibrator with its 4-fold CV over LAMBDA_GRID on the cal pool (S3 only). Returns q, meta."""
    n_items, n_cat = q_cal.shape
    grid = np.arange(n_cat, dtype=np.float64)
    ell_all = centered_log_probs(q_cal) if use_logits else None
    m_all = q_cal @ grid
    fold_ids = np.arange(n_items) % 4
    cv_rps, worst = {}, 0.0
    for lam in LAMBDA_GRID:
        f_scores = []
        for f in range(4):
            tr, va = fold_ids != f, fold_ids == f
            m_tr = m_all[tr]
            mu_f, sd_f = float(m_tr.mean()), float(m_tr.std())
            ell_tr = ell_all[tr] if ell_all is not None else None
            th_f, g = fit_calibrator_single(ell_tr, (m_tr - mu_f) / (sd_f + 1e-6), p_cal[tr], lam, use_logits)
            worst = max(worst, g)
            f_scores.append(float(rps_per_item_29(apply_calibrator(th_f, q_cal[va], mu_f, sd_f, use_logits), p_cal[va]).mean()))
        cv_rps[lam] = float(np.mean(f_scores))
    best_cv = min(cv_rps.values())
    best_lam = max(lam for lam, val in cv_rps.items() if val <= best_cv + 1e-12)
    mu_full, sd_full = float(m_all.mean()), float(m_all.std())
    th_full, gnorm = fit_calibrator_single(ell_all, (m_all - mu_full) / (sd_full + 1e-6), p_cal, best_lam, use_logits)
    return apply_calibrator(th_full, q_eval, mu_full, sd_full, use_logits), {
        "selected_lambda": best_lam, "grad_inf_norm": gnorm, "final_converged": gnorm < GNORM_OK,
        "worst_cv_grad_inf_norm": worst}


def fit_scalar_fixed(m_cal, p_cal, lam: float = LAMBDA_FIXED):
    """S1/S2 continuous Pearson-then-calibrate map on the selected transform's expected score m (fixed ridge, no CV).
    softmax(a + b1 m_std u + b2 m_std u^2), a shrunk to the add-0.5 prior of p_cal, (b1, b2) to 0; L-BFGS-B."""
    m_cal = np.asarray(m_cal, float)
    mu, sd = float(m_cal.mean()), float(m_cal.std())
    theta, gnorm = fit_calibrator_single(None, (m_cal - mu) / (sd + 1e-6), np.asarray(p_cal, float), lam, False)
    return theta, mu, sd, gnorm


def apply_scalar_m(theta, m, mu, sd, K):
    u_pos = u_pos_for_k(K)
    a_full = np.append(theta[: K - 1], -np.sum(theta[: K - 1]))
    b1, b2 = float(theta[-2]), float(theta[-1])
    m_std = (np.asarray(m, float) - mu) / (sd + 1e-6)
    logits = a_full[None, :] + b1 * (m_std[:, None] * u_pos[None, :]) + b2 * (m_std[:, None] * (u_pos[None, :] ** 2))
    return softmax(logits, axis=1)


# ------------------------------------------------------------------------------------------------- bootstrap / tests
def boot_rng(suite_id: int, panel_id: int, extra=None):
    key = [SEED_ROOT, EXP_ID] + ([extra] if extra is not None else []) + [suite_id, panel_id]
    return np.random.default_rng(np.random.SeedSequence(key))


def group_index(groups):
    """groups (list of hashables) -> (inverse [N], sizes [G]); groups sorted by their string form."""
    keys = [str(g) for g in groups]
    uniq = sorted(set(keys))
    pos = {g: i for i, g in enumerate(uniq)}
    inv = np.array([pos[g] for g in keys])
    return inv, np.bincount(inv, minlength=len(uniq)).astype(float)


def group_sums(x, inv, n_groups):
    """x [..., N] -> [..., G]."""
    x = np.asarray(x, float)
    flat = x.reshape(-1, x.shape[-1])
    out = np.stack([np.bincount(inv, weights=row, minlength=n_groups) for row in flat])
    return out.reshape(x.shape[:-1] + (n_groups,))


def cluster_ratio_boot(gs, g_counts, g_sizes):
    """gs [..., G] group sums of a per-item quantity; g_counts [B, G]. Returns the item-equal mean per bootstrap draw [B, ...]."""
    den = g_counts @ g_sizes                                   # [B]
    num = np.tensordot(g_counts, gs, axes=([1], [-1]))         # [B, ...]
    return num / den.reshape((-1,) + (1,) * (num.ndim - 1))


def crossed_ratio_boot(gs_dg, d_weights, g_counts, g_sizes):
    """gs_dg [D, G] per-draw group sums; d_weights [B, D] (multinomial / D); g_counts [B, G]. Experiment 29's crossed estimator."""
    den = g_counts @ g_sizes
    return np.einsum("bd,dg,bg->b", d_weights, gs_dg, g_counts) / den


def paired_summary(point, boots):
    """point = S(Y) - S(X); boots [B] the paired bootstrap differences. Percentile 95% interval and the two-sided
    finite-sample p = min(1, 2 (min(#{<=0}, #{>=0}) + 1) / (B + 1)) of PROTOCOL.md Section 6."""
    boots = np.asarray(boots, float)
    B = len(boots)
    lo, hi = np.quantile(boots, [0.025, 0.975])
    r = min(int((boots <= 0).sum()), int((boots >= 0).sum()))
    p = min(1.0, 2.0 * (r + 1) / (B + 1))
    return float(point), float(lo), float(hi), float(p)


def holm(pvals):
    """Holm-Bonferroni step-down adjusted p-values (monotone, capped at 1)."""
    p = np.asarray(pvals, float)
    m = len(p)
    order = np.argsort(p, kind="mergesort")
    adj = np.empty(m)
    run = 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (m - rank) * p[i]))
        adj[i] = run
    return adj


def beats(delta, lo, hi, p_holm):
    """(target beats comparator, comparator beats target) per PROTOCOL.md Section 6."""
    t = (delta > 0) and (p_holm < 0.05) and (lo > 0)
    c = (delta < 0) and (p_holm < 0.05) and (hi < 0)
    return bool(t), bool(c)


def fmt(x) -> str:
    if isinstance(x, (bool, np.bool_)):
        return str(int(x))
    if isinstance(x, (int, np.integer)):
        return str(int(x))
    if isinstance(x, (float, np.floating)):
        x = float(x)
        return "nan" if np.isnan(x) else format(x, ".10g")
    return str(x)
