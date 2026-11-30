"""Experiment 71 core: IRT families fit by penalized maximum likelihood, proper scores, bootstrap.

Families (logit z_ij):
  1PL : theta_i - d_j                      (a fixed to 1)
  2PL : a_j * theta_i - d_j                (k = 1)
  MIRT-k : a_j . theta_i - d_j             (theta_i, a_j in R^k; low-rank logistic matrix factorization)
Objective: sum over training cells of the binary log loss (targets may be fractions in [0, 1])
plus 0.5 * ||params||^2 (standard normal prior, i.e. MAP). L-BFGS-B with analytic gradients.
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from scipy.stats import kendalltau, spearmanr

EPS = 1e-6


def _unpack(x, I, J, k, family):
    if family == "1pl":
        theta = x[:I].reshape(I, 1)
        a = np.ones((J, 1))
        d = x[I:I + J]
    else:
        theta = x[:I * k].reshape(I, k)
        a = x[I * k:I * k + J * k].reshape(J, k)
        d = x[I * k + J * k:]
    return theta, a, d


def _obj(x, Y, W, I, J, k, family, prior=1.0):
    theta, a, d = _unpack(x, I, J, k, family)
    Z = theta @ a.T - d[None, :]
    # stable log loss: log(1 + e^z) - y z
    ll = np.logaddexp(0.0, Z) - Y * Z
    f = float((W * ll).sum()) + 0.5 * prior * float(x @ x)
    G = W * (expit(Z) - Y)
    gd = -G.sum(axis=0)
    if family == "1pl":
        gth = G.sum(axis=1)
        g = np.concatenate([gth, gd])
    else:
        gth = G @ a
        ga = G.T @ theta
        g = np.concatenate([gth.ravel(), ga.ravel(), gd])
    return f, g + prior * x


def init_params(Y, W, k, family, seed):
    I, J = Y.shape
    rng = np.random.default_rng(seed)
    row = (W * Y).sum(1) / np.maximum(W.sum(1), 1)
    col = (W * Y).sum(0) / np.maximum(W.sum(0), 1)
    lr = np.log(np.clip(row, 0.02, 0.98) / (1 - np.clip(row, 0.02, 0.98)))
    lc = np.log(np.clip(col, 0.02, 0.98) / (1 - np.clip(col, 0.02, 0.98)))
    th0 = lr - lr.mean()
    d0 = -lc
    if family == "1pl":
        return np.concatenate([th0, d0])
    theta = rng.normal(0, 0.1, size=(I, k))
    a = rng.normal(0, 0.1, size=(J, k))
    theta[:, 0] = th0
    a[:, 0] = 1.0
    return np.concatenate([theta.ravel(), a.ravel(), d0])


def fit(Y, W, family="2pl", k=1, seed=0, maxiter=3000, prior=1.0):
    """Fit one family. Y: targets (I, J) in [0, 1]; W: 0/1 training mask. Returns dict."""
    I, J = Y.shape
    if family == "2pl":
        k = 1
    x0 = init_params(Y, W, k, family, seed)
    res = minimize(_obj, x0, args=(Y, W, I, J, k, family, prior), jac=True, method="L-BFGS-B",
                   options={"maxiter": maxiter, "maxfun": maxiter * 2, "gtol": 1e-6, "ftol": 1e-12})
    theta, a, d = _unpack(res.x, I, J, k, family)
    if family == "2pl" and a.mean() < 0:  # orient: larger theta = more correct
        theta, a = -theta, -a
    q = expit(theta @ a.T - d[None, :])
    return {"family": family, "k": k, "theta": theta, "a": a, "d": d, "q": q,
            "obj": float(res.fun), "converged": bool(res.success), "nit": int(res.nit)}


def logloss_cells(q, y):
    q = np.clip(q, EPS, 1 - EPS)
    return -(y * np.log(q) + (1 - y) * np.log(1 - q))


def brier_cells(q, y):
    return (q - y) ** 2


def kl_bern(p, q):
    p = np.clip(p, EPS, 1 - EPS)
    q = np.clip(q, EPS, 1 - EPS)
    return p * np.log(p / q) + (1 - p) * np.log((1 - p) / (1 - q))


def ece(q, y, bins=10):
    edges = np.linspace(0, 1, bins + 1)
    idx = np.clip(np.digitize(q, edges[1:-1]), 0, bins - 1)
    tot = 0.0
    for b in range(bins):
        m = idx == b
        if m.any():
            tot += m.sum() * abs(q[m].mean() - y[m].mean())
    return tot / len(q)


def rank_ruler(score, acc):
    return float(spearmanr(score, acc).statistic), float(kendalltau(score, acc).statistic)


def item_cluster_boot(diff, items, J, n_boot=1000, seed=0):
    """Paired item-clustered percentile bootstrap for the mean of per-cell differences.

    diff: per-test-cell difference; items: item index of each cell. Returns mean, lo, hi, p (two-sided).
    """
    sums = np.bincount(items, weights=diff, minlength=J)
    cnts = np.bincount(items, minlength=J).astype(float)
    keep = cnts > 0
    sums, cnts = sums[keep], cnts[keep]
    n = len(sums)
    rng = np.random.default_rng(seed)
    draws = np.empty(n_boot)
    for b in range(n_boot):
        s = rng.integers(0, n, n)
        draws[b] = sums[s].sum() / cnts[s].sum()
    m = sums.sum() / cnts.sum()
    lo, hi = np.percentile(draws, [2.5, 97.5])
    p = min(1.0, 2 * min((draws <= 0).mean(), (draws >= 0).mean()))
    p = max(p, 1.0 / n_boot)
    return float(m), float(lo), float(hi), float(p)


def split_cells(I, J, fracs, seed, observed=None):
    """Random cell split into train / val / test masks (0/1 float arrays)."""
    rng = np.random.default_rng(seed)
    u = rng.random((I, J))
    obs = np.ones((I, J), bool) if observed is None else observed
    tr = obs & (u < fracs[0])
    va = obs & (u >= fracs[0]) & (u < fracs[0] + fracs[1])
    te = obs & (u >= fracs[0] + fracs[1])
    return tr.astype(float), va.astype(float), te.astype(float)


def holm(ps):
    ps = np.asarray(ps, float)
    order = np.argsort(ps)
    m = len(ps)
    adj = np.empty(m)
    run = 0.0
    for r, i in enumerate(order):
        run = max(run, (m - r) * ps[i])
        adj[i] = min(1.0, run)
    return adj
