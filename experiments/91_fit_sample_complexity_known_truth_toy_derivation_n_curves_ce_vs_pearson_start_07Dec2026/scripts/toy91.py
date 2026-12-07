"""Experiment 91: known-truth N-curves for CE-fit vs Pearson-fit (toy). CPU only, numpy/scipy.

Usage: python3 toy91.py OUT_CSV [--seeds 200] [--procs 3] [--ns 8,16,...] [--scen S1,S2,S3]
One rating per item (N items = N ratings). Model: softmax over K=5 ratings of a linear map of phi(x)=(1,x,x^2,x^3).
Test metrics are exact: computed against the true p*(.|x) on a fixed 2001-point grid of x in [-1,1] (no test-set noise).
"""
import argparse, itertools, sys
import numpy as np
from math import comb
from scipy.optimize import minimize
from scipy.stats import rankdata

K = 5
V = np.arange(K, dtype=float)
NS = [8, 16, 32, 64, 128, 256, 512, 1024, 2048, 4096]
RIDGE_C = 0.1   # AMENDMENT_01: was 1.0 in the first draft; plan QA showed c=1 adds ~9632/N^2 to excess CE at the true W
GRID = np.linspace(-1, 1, 2001)


def feats(x):
    return np.stack([np.ones_like(x), x, x ** 2, x ** 3], axis=1)


def sigm(t):
    return 1 / (1 + np.exp(-t))


def binom_probs(eta):
    p = sigm(eta)
    return np.stack([comb(4, y) * p ** y * (1 - p) ** (4 - y) for y in range(K)], axis=1)


def truth(scen, x):
    """True conditional rating distribution p*(.|x), shape (len(x), K)."""
    if scen == "S1":      # exponential-family, inside the model class, mean-sufficient
        return binom_probs(1.2 * x + 0.6 * x ** 3)
    if scen == "S2":      # AMENDMENT_02: EVEN mean m(x) = 4 sigmoid(1.8 x^2 - 0.6) (x and -x have equal mean) but an odd-increasing polarized mass w(x): items with equal mean, different distributions -> mean-insufficient, outside the class
        eta = 1.8 * x ** 2 - 0.6
        m = 4 * sigm(eta)
        w = (0.6 * sigm(4 * x))[:, None]
        pol = np.zeros((len(x), K)); pol[:, 0] = 1 - m / 4; pol[:, 4] = m / 4
        return (1 - w) * binom_probs(eta) + w * pol
    if scen == "S3":      # mean-sufficient but rough: cubic features cannot match eta(x)
        return binom_probs(1.5 * np.sin(4 * x))
    raise ValueError(scen)


def softmax(Z):
    Z = Z - Z.max(axis=1, keepdims=True)
    E = np.exp(Z)
    return E / E.sum(axis=1, keepdims=True)


def init_W(y, N, rng, scale=0.01, p=4):
    h = (np.bincount(y, minlength=K) + 0.5) / (N + 0.5 * K)
    W = scale * rng.standard_normal((K, p))
    W[:, 0] += np.log(h)
    return W


LAST_STATUS = [1]   # optimizer success flag of the most recent fit_ce call (diagnostic only)


def fit_ce(Phi, y, rng):
    N = len(y)
    p = Phi.shape[1]
    W0 = init_W(y, N, rng, p=p)
    Y = np.eye(K)[y]

    def fg(w):
        W = w.reshape(K, p)
        q = softmax(Phi @ W.T)
        loss = -np.log(np.maximum(q[np.arange(N), y], 1e-300)).mean() + RIDGE_C / N * (W ** 2).sum()
        g = ((q - Y) / N).T @ Phi + 2 * RIDGE_C / N * W
        return loss, g.ravel()
    r = minimize(fg, W0.ravel(), jac=True, method="L-BFGS-B", options=dict(maxiter=400, maxfun=600))
    LAST_STATUS[0] = int(r.success)
    return r.x.reshape(K, p)


def fit_pearson(Phi, y, rng, scale=0.01):
    N = len(y)
    W0 = init_W(y, N, rng, scale)
    yc = y - y.mean()
    sy = np.sqrt((yc ** 2).mean())
    if sy == 0:
        return None

    def fg(w):
        W = w.reshape(K, 4)
        q = softmax(Phi @ W.T)
        s = q @ V
        sc = s - s.mean()
        ss = np.sqrt((sc ** 2).mean())
        if ss < 1e-12:      # constant score: correlation undefined; objective reduces to the penalty (counted as a "flat" event in diag)
            return RIDGE_C / N * (W ** 2).sum(), 2 * RIDGE_C / N * W.ravel()
        rho = (sc * yc).mean() / (ss * sy)
        drho_ds = yc / (ss * sy * N) - rho * sc / (ss ** 2 * N)
        gZ = -drho_ds[:, None] * q * (V[None, :] - s[:, None])
        loss = -rho + RIDGE_C / N * (W ** 2).sum()
        g = gZ.T @ Phi + 2 * RIDGE_C / N * W
        return loss, g.ravel()
    r = minimize(fg, W0.ravel(), jac=True, method="L-BFGS-B", options=dict(maxiter=400, maxfun=600))
    return r.x.reshape(K, 4)


def pcal_forecast(Wp, Phi_tr, y, Phi_te, nbins=4):
    """Pearson-fit transform, then 4 training quantile bins of its expected score, smoothed (+0.5) histogram per bin."""
    s_tr = softmax(Phi_tr @ Wp.T) @ V
    s_te = softmax(Phi_te @ Wp.T) @ V
    qs = np.quantile(s_tr, np.linspace(0, 1, nbins + 1)[1:-1])
    b_tr = np.searchsorted(qs, s_tr, side="right")
    b_te = np.searchsorted(qs, s_te, side="right")
    out = np.zeros((len(s_te), K))
    for b in range(nbins):
        cnt = np.bincount(y[b_tr == b], minlength=K) + 0.5
        out[b_te == b] = cnt / cnt.sum()
    return out


def cal_feats(s, mu=2.0, sd=2.0):
    u = (s - mu) / sd
    return np.stack([np.ones_like(u), u, u ** 2, u ** 3], axis=1)


def pcal_logit_forecast(Wp, Phi_tr, y, Phi_te, rng):
    """Pearson-fit transform, then a cubic-in-score multinomial-logit calibrator fitted by CE on the same ratings (AMENDMENT_01; 16 identifiable parameters, as the CE-fit)."""
    s_tr = softmax(Phi_tr @ Wp.T) @ V
    s_te = softmax(Phi_te @ Wp.T) @ V
    mu, sd = s_tr.mean(), max(s_tr.std(), 1e-9)      # standardise the stage-1 score on the training items (it can have a tiny scale)
    Wc = fit_ce(cal_feats(s_tr, mu, sd), y, rng)
    return softmax(cal_feats(s_te, mu, sd) @ Wc.T)


def hist_forecast(y, n_te):
    cnt = np.bincount(y, minlength=K) + 0.5
    return np.tile(cnt / cnt.sum(), (n_te, 1))


def metrics(q, p):
    """Exact test metrics of forecast q (G,K) against truth p (G,K) averaged over the uniform x grid."""
    qq = np.maximum(q, 1e-300)
    ce = (p * (np.log(np.maximum(p, 1e-300)) - np.log(qq))).sum(axis=1).mean()   # excess CE = E_x KL(p||q), nats
    Fq, Fp = np.cumsum(q, 1)[:, :-1], np.cumsum(p, 1)[:, :-1]
    nrps = ((Fq - Fp) ** 2).sum(axis=1).mean() / (K - 1)                         # excess normalized RPS
    tvd = 0.5 * np.abs(q - p).sum(axis=1).mean()
    sq, sp = q @ V, p @ V
    if sq.std() < 1e-12:
        pear = np.nan; spear = np.nan
    else:
        pear = np.corrcoef(sq, sp)[0, 1]
        spear = np.corrcoef(rankdata(sq), rankdata(sp))[0, 1]
    return ce, nrps, tvd, pear, spear


def one_cell(args):
    scen, N, seed = args
    ss = lambda tag: np.random.default_rng(np.random.SeedSequence([20261207, 91, tag, ord(scen[1]), N, seed]))
    rng = ss(0)
    P = truth(scen, GRID)
    x = rng.uniform(-1, 1, N)
    p_x = truth(scen, x)
    u = rng.random(N)
    y = (u[:, None] > np.cumsum(p_x, 1)).sum(axis=1).clip(max=K - 1)
    Phi, PhiG = feats(x), feats(GRID)
    NAN5 = (np.nan,) * 5
    rows = []
    def add(m, met, aux=np.nan):
        rows.append((scen, N, seed, m) + tuple(met) + (aux,))
    Wc = fit_ce(Phi, y, ss(1))
    add("ce_fit", metrics(softmax(PhiG @ Wc.T), P), float(LAST_STATUS[0]))
    add("histogram", metrics(hist_forecast(y, len(GRID)), P))
    Wp = fit_pearson(Phi, y, ss(2))
    Wa = fit_pearson(Phi, y, ss(3), scale=1.0)       # exploratory: different arbitrary start, same objective
    if Wp is None:                                   # all ratings equal: Pearson undefined; use the histogram forecast and flag
        h = metrics(hist_forecast(y, len(GRID)), P)
        for m in ("pearson_raw", "pearson_cal_logit", "pearson_cal_4bin", "pearson_raw_alt_start"):
            add(m, h, -1.0)
    else:
        qg = softmax(PhiG @ Wp.T)
        add("pearson_raw", metrics(qg, P), float(np.linalg.norm(Wp)))
        add("pearson_cal_logit", metrics(pcal_logit_forecast(Wp, Phi, y, PhiG, ss(4)), P))
        s_tr = softmax(Phi @ Wp.T) @ V
        qs = np.quantile(s_tr, [0.25, 0.5, 0.75])
        occ = int(np.bincount(np.searchsorted(qs, s_tr, side="right"), minlength=4).min())
        add("pearson_cal_4bin", metrics(pcal_forecast(Wp, Phi, y, PhiG), P), float(occ))   # aux = smallest bin occupancy (training items)
        add("pearson_stage1_score_sd", (np.nan,) * 5, float(s_tr.std()))
        add("pearson_raw_alt_start", metrics(softmax(PhiG @ Wa.T), P), float(np.linalg.norm(Wa)))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--seeds", type=int, default=200)
    ap.add_argument("--procs", type=int, default=3)
    ap.add_argument("--ns", default=",".join(map(str, NS)))
    ap.add_argument("--scen", default="S1,S2,S3")
    ap.add_argument("--seed0", type=int, default=0, help="first seed id; the full run uses 1000 (fresh seeds, disjoint from the smoke tests, which used 0-24)")
    a = ap.parse_args()
    ns = [int(v) for v in a.ns.split(",")]
    jobs = [(s, n, k) for s in a.scen.split(",") for n in ns for k in range(a.seed0, a.seed0 + a.seeds)]
    import multiprocessing as mp
    with mp.Pool(a.procs) as pool, open(a.out, "w") as f:
        f.write("scenario,N,seed,method,ce_excess,nrps_excess,tvd,pearson,spearman,aux\n")
        for i, rows in enumerate(pool.imap_unordered(one_cell, jobs, chunksize=4)):
            for r in rows:
                f.write(",".join(str(v) for v in r) + "\n")
            if i % 500 == 0:
                print(i, len(jobs), flush=True)
                f.flush()


if __name__ == "__main__":
    main()
