"""Shared code for Experiment 79 (12-01-2026): scores, human floors, the Pearson-then-calibrate map and power-law fits.

Definitions follow PROTOCOL.md Sections 4-5 (frozen 12-01-2026):
  * every forecast is floored, q <- (1 - K 1e-6) q + 1e-6 (src/judge_scores/judge_scores/core.py, floor_probs);
  * proper scores are the unbiased per-sample individual-rating risks against p_hat = counts / m (core.py,
    scores_vs_distribution): Brier sum_r (q_r^2 - 2 q_r p_hat_r) + 1 in [0, 2]; CE -sum_r p_hat_r log q_r (nats);
    nRPS (1/(K-1)) sum_{r<K-1} (F_q^2 - 2 F_q F_p + F_p) in [0, 1]; TVD (1/2) sum_r |q_r - p_hat_r| in [0, 1];
  * ind_accuracy = expected agreement of the forecast's mode (ties split equally) with one random human rating;
    top1_agreement = 1 if q and p_hat both have a unique mode and the modes agree (Experiment 28 definition).
"""
from __future__ import annotations

import numpy as np

FLOOR = 1e-6
TOL = 1e-12
METRICS = ("nrps", "ce", "tvd", "brier", "ind_acc", "top1")
BGRID = np.exp(np.linspace(np.log(0.02), np.log(3.0), 150))     # Exp 31 fit_scaling_laws.py line 23


def floor_probs(q):
    q = np.asarray(q, dtype=float)
    K = q.shape[-1]
    return (1.0 - K * FLOOR) * q + FLOOR


def mode_weights(q):
    t = q >= q.max(-1, keepdims=True) - TOL
    return t / t.sum(-1, keepdims=True)


def unique_mode(q):
    s = np.sort(q, -1)
    return s[..., -1] > s[..., -2] + TOL


def score_all(q, h):
    """q [..., K] (floored here), h [..., K] empirical human distribution (broadcast). Returns [..., 6] in METRICS order."""
    q = floor_probs(q)
    h = np.broadcast_to(h, q.shape)
    f = q.cumsum(-1)[..., :-1]
    g = h.cumsum(-1)[..., :-1]
    nrps = (f * f - 2.0 * f * g + g).mean(-1)
    ce = -(h * np.log(q)).sum(-1)
    tvd = 0.5 * np.abs(q - h).sum(-1)
    brier = (q * q).sum(-1) - 2.0 * (q * h).sum(-1) + 1.0
    ind = (mode_weights(q) * h).sum(-1)
    top1 = (unique_mode(q) & unique_mode(h) & (q.argmax(-1) == h.argmax(-1))).astype(float)
    return np.stack((nrps, ce, tvd, brier, ind, top1), -1)


# ------------------------------------------------------------------------------------------- human floors
def bayes_floors(counts):
    """Unbiased U-statistic floors per item (PROTOCOL.md 4.1 item 2); counts [N, K] integers, every m_i >= 2.
    Returns dict of [N] arrays: nrps_bayes, brier_bayes, ce_miller_madow (asymptotic diagnostic, NOT unbiased)."""
    c = np.asarray(counts, dtype=float)
    m = c.sum(1)
    if np.any(m < 2):
        raise ValueError("the U-statistic floors need m_i >= 2 votes")
    K = c.shape[1]
    p = c / m[:, None]
    F = p.cumsum(1)[:, :-1]
    nrps = m / (m - 1) * (F * (1 - F)).sum(1) / (K - 1)
    brier = 1.0 - (c * (c - 1)).sum(1) / (m * (m - 1))
    with np.errstate(divide="ignore", invalid="ignore"):
        plug = -np.where(p > 0, p * np.log(np.where(p > 0, p, 1)), 0).sum(1)
    mm = plug + ((c > 0).sum(1) - 1) / (2 * m)
    return {"nrps_bayes": nrps, "brier_bayes": brier, "ce_miller_madow": mm}


def lovo_floors(counts):
    """Leave-one-vote-out Laplace-smoothed crowd forecast of each held-out vote (PROTOCOL.md 4.1 item 1).
    q_{-r}(k) = (c_k - 1[k=r] + 0.5) / (m - 1 + 0.5 K); averaged over all m votes (weights c_r / m), per item.
    Returns dict of [N] arrays: nrps, ce, brier, ind_acc, top1 (top1: mode of q_{-r} versus mode of the full p_hat)."""
    c = np.asarray(counts, dtype=float)
    N, K = c.shape
    m = c.sum(1)
    out = {k: np.zeros(N) for k in ("nrps", "ce", "brier", "ind_acc", "top1")}
    p_full = c / m[:, None]
    for r in range(K):
        has = c[:, r] > 0                       # a category with no votes is never held out (weight 0)
        w = c[:, r] / m
        rem = c.copy()
        rem[:, r] -= has
        q = (rem + 0.5) / (m[:, None] - 1.0 + 0.5 * K)
        obs = np.zeros(K)
        obs[r] = 1.0
        f = q.cumsum(1)[:, :-1]
        g = obs.cumsum()[:-1]
        out["nrps"] += w * ((f - g) ** 2).mean(1)
        out["ce"] += np.where(has, w * -np.log(np.where(has, q[:, r], 1.0)), 0.0)
        out["brier"] += w * ((q - obs) ** 2).sum(1)
        out["ind_acc"] += w * mode_weights(q)[:, r]
        out["top1"] += w * (unique_mode(q) & unique_mode(p_full) & (q.argmax(1) == p_full.argmax(1)))
    return out


def split_half_tvd(votes_per_item, K, seed_seq, n_perm=200):
    """Human-human split-half TVD reference (PROTOCOL.md 4.1 item 4). votes_per_item: list of int arrays."""
    rng = np.random.default_rng(seed_seq)
    out = np.zeros(len(votes_per_item))
    for i, v in enumerate(votes_per_item):
        v = np.asarray(v, dtype=int)
        h = len(v) // 2
        tile = np.tile(v, (n_perm, 1))
        perm = rng.permuted(tile, axis=1)
        a = np.stack([np.bincount(x, minlength=K) for x in perm[:, :h]]) / h
        b = np.stack([np.bincount(x, minlength=K) for x in perm[:, h:2 * h]]) / h
        out[i] = (0.5 * np.abs(a - b).sum(1)).mean()
    return out


def counts_to_votes(counts):
    return [np.repeat(np.arange(len(c)), np.asarray(c, dtype=int)) for c in counts]


# ------------------------------------------------------------------- Pearson-then-calibrate (scalar_cal, lambda = 0.2)
def scalar_cal_batch(m_tr, p_tr, m_te, lam=0.2, max_iter=200, tol=1e-11):
    """Experiment 29's continuous 1D scalar_cal map, fitted by batched Newton over draws (the objective is strictly convex).
    m_tr [R,n] scalar score of the training items, p_tr [R,n,K] their empirical training rating distributions,
    m_te [R,E]. Model softmax(a + b1 z u + b2 z u^2), z = (m - mean) / (sd + 1e-6) with the training mean and sd,
    u_k = 2k/(K-1) - 1, a summing to zero, loss = CE(p_tr, softmax)/n + (lam/2n)(|a - a0|^2 + b1^2 + b2^2),
    a0 = centered log of the smoothed training prior (sum p_tr + 0.5) / (n + 0.5 K). Returns q_te [R,E,K], max |grad|."""
    m_tr = np.asarray(m_tr, float)
    p_tr = np.asarray(p_tr, float)
    R, n, K = p_tr.shape
    u = np.array([2.0 * k / (K - 1) - 1.0 for k in range(K)])
    mu, sd = m_tr.mean(1), m_tr.std(1)
    z = (m_tr - mu[:, None]) / (sd[:, None] + 1e-6)
    prior = (p_tr.sum(1) + 0.5) / (n + 0.5 * K)
    a0 = np.log(prior) - np.log(prior).mean(1, keepdims=True)                     # [R,K]
    A = np.vstack([np.eye(K - 1), -np.ones((1, K - 1))])                          # a_full = A theta_a
    P = K + 1
    X = np.zeros((R, n, K, P))
    X[:, :, :, :K - 1] = A[None, None]
    X[:, :, :, K - 1] = z[:, :, None] * u[None, None, :]
    X[:, :, :, K] = z[:, :, None] * (u ** 2)[None, None, :]
    Rm = np.zeros((P, P))
    Rm[:K - 1, :K - 1] = A.T @ A
    Rm[K - 1, K - 1] = Rm[K, K] = 1.0
    theta = np.concatenate([a0[:, :K - 1], np.zeros((R, 2))], 1)

    def loss_grad(th, need_h):
        lg = np.einsum("rikj,rj->rik", X, th)
        lg -= lg.max(-1, keepdims=True)
        e = np.exp(lg)
        pr = e / e.sum(-1, keepdims=True)
        logp = lg - np.log(e.sum(-1, keepdims=True))
        da = th[:, :K - 1] @ A.T - a0
        reg = (da ** 2).sum(1) + th[:, K - 1] ** 2 + th[:, K] ** 2
        loss = -(p_tr * logp).sum((1, 2)) / n + 0.5 * lam / n * reg
        gr = np.einsum("rik,rikj->rj", pr - p_tr, X) / n
        gr[:, :K - 1] += lam / n * da @ A
        gr[:, K - 1:] += lam / n * th[:, K - 1:]
        if not need_h:
            return loss, gr, None
        W = pr[..., :, None] * (np.eye(K)[None, None] - pr[..., None, :])          # diag(p) - p p^T
        WX = np.einsum("rikq,riql->rikl", W, X)
        H = np.einsum("rikj,rikl->rjl", X, WX) / n + lam / n * Rm[None]
        return loss, gr, H

    for _ in range(max_iter):
        loss, gr, H = loss_grad(theta, True)
        if np.abs(gr).max() < tol:
            break
        step = np.linalg.solve(H, gr[..., None])[..., 0]
        t = np.ones(R)
        for _ls in range(60):
            new = theta - t[:, None] * step
            l2, _, _ = loss_grad(new, False)
            ok = l2 <= loss - 1e-4 * t * (gr * step).sum(1) + 1e-15
            if ok.all():
                break
            t = np.where(ok, t, t / 2)
        theta = new
    _, gr, _ = loss_grad(theta, False)
    zt = (np.asarray(m_te, float) - mu[:, None]) / (sd[:, None] + 1e-6)
    a_full = theta[:, :K - 1] @ A.T
    lg = a_full[:, None, :] + theta[:, K - 1, None, None] * zt[..., None] * u + theta[:, K, None, None] * zt[..., None] * u ** 2
    lg -= lg.max(-1, keepdims=True)
    e = np.exp(lg)
    return e / e.sum(-1, keepdims=True), float(np.abs(gr).max())


# --------------------------------------------------------------------------------------------- power-law fits
def fit_batch(N, Y, se, grid=BGRID):
    """Y [S,M] -> (intercept [S], a [S], b [S] (nan where a = 0), fitted [S,M]); weighted LS (weights 1/se^2) of
    Y = c + a (N/N_min)^(-b), c >= 0, a >= 0, exact over the b grid (Exp 31 fit_scaling_laws.py fit_batch)."""
    N = np.asarray(N, float)
    Y = np.atleast_2d(np.asarray(Y, float))
    w = 1.0 / np.maximum(np.asarray(se, float), 1e-9) ** 2
    best = None
    for b in grid:
        x = (N / N[0]) ** (-b)
        S11, S12, S22 = w.sum(), (w * x).sum(), (w * x * x).sum()
        t1, t2 = Y @ w, Y @ (w * x)
        det = S11 * S22 - S12 ** 2
        f = (S22 * t1 - S12 * t2) / det
        a = (S11 * t2 - S12 * t1) / det
        m = a < 0
        a = np.where(m, 0.0, a)
        f = np.where(m, t1 / S11, f)
        m = f < 0
        f = np.where(m, 0.0, f)
        a = np.where(m & (a > 0), t2 / S22, a)
        a = np.maximum(a, 0.0)
        fit = f[:, None] + a[:, None] * x[None, :]
        rss = (((Y - fit) ** 2) * w).sum(1)
        if best is None:
            best = [rss, f, a, np.full(len(Y), b), fit]
        else:
            u = rss < best[0] - 1e-12 * np.maximum(1.0, np.abs(best[0]))
            best[0] = np.where(u, rss, best[0])
            best[1] = np.where(u, f, best[1])
            best[2] = np.where(u, a, best[2])
            best[3] = np.where(u, b, best[3])
            best[4] = np.where(u[:, None], fit, best[4])
    bb = np.where(best[2] > 1e-12, best[3], np.nan)
    return best[1], best[2], bb, best[4]


def pct(x, lo=2.5, hi=97.5):
    x = np.asarray(x, float)
    return float(np.percentile(x, lo)), float(np.percentile(x, hi))


def boot_p_two_sided(d):
    """Two-sided bootstrap p-value (r + 1)/(B + 1), r = 2 min(#{d <= 0}, #{d >= 0}) (capped at B)."""
    d = np.asarray(d, float)
    B = len(d)
    r = min(B, 2 * min(int((d <= 0).sum()), int((d >= 0).sum())))
    return min(1.0, (r + 1) / (B + 1))


def holm(pvals):
    p = np.asarray(pvals, float)
    order = np.argsort(p, kind="stable")
    adj = np.empty_like(p)
    running = 0.0
    n = len(p)
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (n - rank) * p[i]))
        adj[i] = running
    return adj


def curve_analysis(N, y, yb, floor=None, floor_b=None, rmse_cut=0.10):
    """One learning curve: point values y [M], joint bootstrap curves yb [B,M] (same resampled test groups and draws
    at every budget). floor (scalar) and floor_b [B] give M_human (intercept = floor + c_irr, c_irr >= 0); None gives
    M_free (intercept L_inf >= 0). Returns a dict with the pre-registered 'fits' and 'identified' rules (PROTOCOL.md 5)."""
    N = np.asarray(N, float)
    y = np.asarray(y, float)
    yb = np.asarray(yb, float)
    M = len(N)
    human = floor is not None
    t = y - floor if human else y
    tb = yb - floor_b[:, None] if human else yb
    se = tb.std(0, ddof=1)
    c, a, b, fit = fit_batch(N, t[None], se)
    cb, ab, bb, fitb = fit_batch(N, tb, se)
    decline = float(y[0] - y[-1])
    dec_b = yb[:, 0] - yb[:, -1]
    steps_b = yb[:, 1:] - yb[:, :-1]
    up_sig = int((np.percentile(steps_b, 2.5, axis=0) > 0).sum())
    resid = t - fit[0]
    rel_rmse = float(np.sqrt(np.mean(resid ** 2)) / decline) if decline > 0 else float("inf")
    bb_bound = np.where(np.isnan(bb), BGRID[0], bb)          # a = 0 (flat) counts as the lower boundary
    c_ci, b_ci = pct(cb), pct(bb_bound)
    b_pt = float(b[0])
    on_boundary = (not np.isfinite(b_pt)) or b_pt <= BGRID[0] + 1e-12
    dec_ci = pct(dec_b)
    out = dict(M=M, N=N.tolist(), y=y.tolist(), se=se.tolist(), model="M_human" if human else "M_free",
               intercept=float(c[0]), intercept_ci=c_ci, a=float(a[0]), b=b_pt, b_ci=b_ci,
               b_nan_frac=float(np.isnan(bb).mean()), b_ci_lo_at_boundary=bool(b_ci[0] <= BGRID[0] + 1e-12),
               decline=decline, decline_ci=dec_ci, decline_sig=bool(dec_ci[0] > 0), up_steps_sig=up_sig,
               rel_rmse=rel_rmse, fitted=(fit[0] + (floor if human else 0.0)).tolist())
    if human:
        Linf_b = floor_b + cb
        out.update(L_floor=float(floor), L_inf=float(floor + c[0]), L_inf_ci=pct(Linf_b))
    else:
        out.update(L_inf=float(c[0]), L_inf_ci=c_ci)
    width = c_ci[1] - c_ci[0]
    out["fits"] = bool(M >= 6 and out["decline_sig"] and up_sig == 0 and rel_rmse <= rmse_cut)
    out["identified"] = bool(decline > 0 and width <= decline and (b_ci[1] - b_ci[0]) <= 1.0 and not on_boundary)
    if M < 6:
        v = f"indicative ({M} points)"
    elif up_sig > 0:
        v = "non-monotone (significant upward step)"
    elif not out["decline_sig"]:
        v = "flat (decline CI includes 0)"
    elif rel_rmse > rmse_cut:
        v = "poor fit (relative RMSE > 0.10)"
    elif not out["identified"]:
        v = "fits, floor not identified"
    else:
        v = "fits, floor identified"
    if np.isfinite(b_pt) and b_pt <= 0.20 and M >= 6:
        v += "; b <= 0.20"
    out["verdict"] = v
    out["_boot"] = dict(c=cb, b=bb, fit=fitb, y=yb)
    return out
