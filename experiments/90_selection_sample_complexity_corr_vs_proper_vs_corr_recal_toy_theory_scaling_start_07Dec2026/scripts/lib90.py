"""Shared pieces of Experiment 90: per-label score tables, targets on a truth half, the three rulers, the recalibrators."""
from __future__ import annotations

import numpy as np
from scipy import optimize

import data90  # noqa: F401  (puts src/judge_scores on sys.path)
from judge_scores.calibration import apply_calibrator, fit_calibrator
from judge_scores.core import base_rate_forecast, scores_vs_distribution

SEED = 20261207
N_GRID = [4, 8, 16, 32, 64, 128, 256]
K_GRID = {"default": [1, 2, 4, 8], "veribench_rv1": [1, 2, 4]}
RULERS = ("P", "S", "S_CE")
TARGETS = ("raw", "cal")
N_FOLDS = 5


def label_scores(P, rule):
    """[n, J, K] score of each judge's forecast when the rating is label y (one-hot target)."""
    n, J, K = P.shape
    out = np.empty((n, J, K))
    eye = np.eye(K)
    for y in range(K):
        h = np.broadcast_to(eye[y], (n * J, K))
        out[:, :, y] = scores_vs_distribution(P.reshape(n * J, K), h, rule).reshape(n, J)
    return out


def fit_ordinal(s, counts, l2=1e-3):
    """Cumulative-logit ordinal recalibrator P(H <= m | s) = sigmoid(theta_m - beta s) (cert-judge fit_ce_ordinal form, 6 classes)."""
    s = np.asarray(s, float)
    C = np.asarray(counts, float)
    K = C.shape[1]

    def unpack(w):
        th = np.cumsum(np.concatenate([[w[0]], np.exp(np.clip(w[1:K - 1], -20, 20))]))
        return th, w[K - 1]

    def probs(w, x):
        th, b = unpack(w)
        z = np.clip(th[None, :] - b * x[:, None], -40, 40)
        cum = 1.0 / (1.0 + np.exp(-z))
        full = np.concatenate([np.zeros((len(x), 1)), cum, np.ones((len(x), 1))], 1)
        return np.clip(np.diff(full, axis=1), 1e-9, 1.0)

    def nll(w):
        return float(-(C * np.log(probs(w, s))).sum() / C.sum() + l2 * w[K - 1] ** 2)

    marg = C.sum(0) / C.sum()
    cm = np.clip(np.cumsum(marg)[: K - 1], 1e-3, 1 - 1e-3)
    th0 = np.log(cm / (1 - cm))
    w0 = np.concatenate([[th0[0]], np.log(np.maximum(np.diff(th0), 1e-3)), [0.0]])
    w = optimize.minimize(nll, w0, method="L-BFGS-B").x

    def predict(x):
        p = probs(w, np.asarray(x, float))
        return p / p.sum(1, keepdims=True)

    return predict


def group_folds(gid, rng, n_folds=N_FOLDS):
    ug = np.unique(gid)
    perm = rng.permutation(len(ug))
    f = {ug[j]: pos % n_folds for pos, j in enumerate(perm)}
    return np.array([f[g] for g in gid])


def targets(d, T, tgid, rng, ordinal):
    """T_raw [J], T_cal [J], base-rate risk on the truth items T (index array, duplicates allowed)."""
    P, counts, rule = d["P"], d["counts"], d["rule"]
    h = counts[T] / counts[T].sum(1, keepdims=True)
    J, K = P.shape[1], P.shape[2]
    raw = np.array([scores_vs_distribution(P[T, j], h, rule).mean() for j in range(J)])
    folds = group_folds(tgid, rng)
    cal_item = np.zeros((len(T), J))
    e = P[T] @ np.arange(K)
    for f in range(N_FOLDS):
        te, tr = folds == f, folds != f
        if not te.any():
            continue
        for j in range(J):
            if ordinal:
                q = d["_ord_cache"](e[tr, j], counts[T][tr])(e[te, j])
            else:
                q = apply_calibrator(fit_calibrator(P[T][tr, j], counts[T][tr]), P[T][te, j])
            cal_item[te, j] = scores_vs_distribution(q, h[te], rule)
    cal = cal_item.mean(0)
    base = float(scores_vs_distribution(np.tile(base_rate_forecast(counts[T]), (len(T), 1)), h, rule).mean())
    return raw, cal, base


def pick(v, rng, larger_is_better):
    v = np.where(np.isfinite(v), v, -np.inf if larger_is_better else np.inf)
    best = v.max() if larger_is_better else v.min()
    return int(rng.choice(np.flatnonzero(v == best)))


def pearson_all(E, y):
    """Pearson correlation of each column of E [n, J] with y [n]; nan where a side is constant."""
    Ec = E - E.mean(0)
    yc = y - y.mean()
    den = np.sqrt((Ec ** 2).sum(0) * (yc ** 2).sum())
    with np.errstate(invalid="ignore", divide="ignore"):
        r = (Ec * yc[:, None]).sum(0) / den
    r[den < 1e-12] = np.nan
    return r


def sample_ratings(ratings_rows, k, rng):
    """k ratings per row without replacement among the row's valid (>= 0) ratings -> [n, k]."""
    key = rng.random(ratings_rows.shape)
    key[ratings_rows < 0] = np.inf
    idx = np.argsort(key, 1)[:, :k]
    return np.take_along_axis(ratings_rows, idx, 1)


def rulers(sr, sce, e, ratings_rows, L, k, rng):
    """Values of the three rulers on labeled items L with k sampled ratings each."""
    y = sample_ratings(ratings_rows[L], k, rng)  # [n, k]
    rows = np.repeat(L, k)
    yy = y.ravel()
    S = sr[rows, :, yy].mean(0)
    SCE = sce[rows, :, yy].mean(0)
    Pc = pearson_all(e[L], y.mean(1).astype(float))
    return Pc, S, SCE
