You are an independent reviewer (read-only; do not edit anything, do not run anything that writes outside /tmp). Review the PLAN of a research experiment BEFORE it is run. Deliver: (1) a verdict PASS / PASS-WITH-FIXES / FAIL; (2) a numbered list of concrete must-fixes and optional fixes; (3) for each hypothesis H1-H6 whether the decision rule is well defined, falsifiable, and whether any threshold is clearly wrong given the math; (4) check the closed-form constants a_CE=8, a_nRPS=0.539, a_TVD=1.378 (the file theory91.py computes them; verify the formulas: E excess KL ~ d/(2N) with d=16 identifiable parameters; excess nRPS = quadratic form with the Jacobian of the cumulative map; TVD ~ sqrt(2/pi) E|N(0,s^2)| scaling) and say whether the S1 truth is in the model class; (5) check the toy code toy91.py for bugs: Pearson-objective gradient, softmax Jacobian, exact metrics, the pcal construction, seeding, any way the comparison between methods is unfair or leaks; (6) check the derivation outline for mathematical errors or over-claims (especially: the claim that a_CE <= a_cal needs a well-specified class and which efficiency statement is actually true; the crossover formula; what correlation can and cannot identify). Be specific and brief (under 900 words). State your model name and effort at the top.

The project: Brando Miranda's "Corr vs CE" study: does training/fitting an LLM judge with cross-entropy (a strictly proper score) beat fitting it with Pearson correlation, and how does that depend on the number of ratings N? Capture-bucket request: one more toy example, a derivation of sample complexity, empirics of error vs N with a scaling-law fit.

=== PROTOCOL.md ===
# Experiment 91 protocol (pre-registration): how fast do CE-fit and correlation-fit judges approach the truth as the number of ratings N grows?

**Written:** 12-07-2026 (America/Los_Angeles), before any run of `scripts/toy91.py` beyond a 4-seed, 3-N smoke test (3 scenarios; the smoke output was looked at to check that the code runs and that the theory constants of `scripts/theory91.py` are the right order of magnitude; no hypothesis below was changed after it). Author of the design: ub9sc (ultimate brando9 scalable coworker) for Brando Miranda, with Claude Code (`claude-sonnet-5-5`) as the harness. Plan review before the run: Vals Codex CLI (`gpt-6.2-astra`, ultra; fallback listed in `qa/`), recorded in `qa/PLAN_QA_12-07-2026.md`.

**Source of the question.** Brando's capture line (11-27-2026 notebook, Day 5): "Corr vs CE: +1 ex. to the synthetic/toy examples; -> theoretical derivation; -> empirics & sample complexity, N; ~ scaling laws."

**Division of work with Experiment 90** (Grok Bot, claimed 12-07-2026 in agent-sync, its own PROTOCOL.md): Exp 90 asks how many labeled items a *ruler* needs to pick the better judge (selection), with its own toy example and Lean theorems. This experiment asks the fitting side: how the held-out error of a *fitted* judge falls with N for a CE-fit versus a correlation-fit, in a world where the truth is known exactly. It does not touch Exp 90's files.

**Spend:** CPU only; no model calls; API spend $0.

## 1. What the new toy example adds (one line)
The existing toys (Exps 06, 07, 08, 11, 20, 42) ask *at which N the CE-trained judge wins*. This toy computes the excess error **exactly** (no test-set noise) for three truths, so the floor and the exponent of `error = floor + a * N^-b` are identified, and the fitted constants are checked against closed-form theory (the derivation in `derivation/`). Real rating sets cannot do this: their human floor is not computable at these N (Exp 79).

## 2. Setup (frozen)
- Items `x ~ U[-1,1]`; one rating per item (N items = N ratings); K = 5 ratings (0..4).
- Judge class (all methods): `q_W(y|x) = softmax_y(W_y . phi(x))`, `phi(x) = (1, x, x^2, x^3)`, W is 5x4 (16 identifiable parameters). Optimizer: L-BFGS-B, 400 iterations, 600 evaluations; start at the training histogram (+0.5 Laplace) plus a seeded 0.01 N(0,1) perturbation; ridge `(c/N)||W||^2`, c = 1 (the conventions of Experiments 08 and 13).
- Truths: **S1** `p*(.|x) = Binomial(4, sigmoid(1.2x + 0.6x^3))`, inside the judge class, mean-sufficient. **S2** the same mean as S1, but with mass `w(x) = 0.6 sigmoid(4x)` moved to the polarized pair {0, 4} (same mean): outside the class, mean-insufficient. **S3** `Binomial(4, sigmoid(1.5 sin 4x))`: mean-sufficient but not representable by cubic features.
- Methods: `ce_fit` (empirical CE); `pearson_raw` (maximise the sample Pearson correlation of `E_q[y|x]` with y; its probabilities used as is; scale not identified, so its output depends on start and optimizer, as in Exps 08 and 80); `pearson_cal` (Pearson-fit, then four training-quantile bins of its expected score, each bin's smoothed histogram as the forecast: the Exp 28 / Exp 87 "Pearson-then-calibrate"); `histogram` (training histogram, reference); `pearson_raw_alt_start` (exploratory: perturbation 1.0 instead of 0.01).
- Grid: N in {8, 16, 32, 64, 128, 256, 512, 1024, 2048, 4096}; 200 seeds per (scenario, N) (`numpy` `SeedSequence([20261207, 91, ...])`); all methods share the same data in a seed.
- Held-out metrics, **exact** against `p*` on a fixed 2001-point grid of x (uniform weights): excess cross-entropy `E_x KL(p*||q)` (nats); excess normalized RPS `E_x sum_k (F_q(k) - F_p(k))^2 / (K-1)`; TVD `E_x 0.5 sum |q - p*|`; then Pearson and Spearman between `E_q[y|x]` and the true mean (secondary).
- Curves: per (scenario, method, metric) the mean over seeds at each N; fit `L(N) = c + a N^-b` (c in [0, min L], a >= 0, b in [0, 3]) by least squares on relative residuals, multi-start; 95% intervals from 500 seed-bootstrap replicates (seeds resampled independently inside each N). **Floor identified** when the bootstrap interval of `c` excludes 0 and the fit's relative RMSE <= 0.10; **no power law** when relative RMSE > 0.10 or the b interval touches 3 or 0.
- Theory constants (S1, CE-fit, no data): `scripts/theory91.py` gives `a_CE = 8.000` (= 16/2), `a_nRPS = 0.5390`, `a_TVD = 1.3778` in `E[excess CE] ~ a_CE/N`, `E[excess nRPS] ~ a_nRPS/N`, `E[TVD] ~ a_TVD/sqrt(N)`.

## 3. Hypotheses and decision rules (fixed now; each is reported as met / not met)
- **H1 (CE-fit, S1, regular rate).** For excess CE and excess nRPS: the interval of `c` includes 0, the interval of `b` includes 1 and lies within [0.8, 1.2]; and `N x mean excess` at N = 2048 and 4096 is within a factor [0.8, 1.25] of `a_CE` and `a_nRPS`.
- **H2 (TVD is a square-root law).** CE-fit, S1: the interval of `b` for TVD includes 0.5 and lies within [0.4, 0.6]; `sqrt(N) x mean TVD` at N = 4096 within [0.8, 1.25] of `a_TVD`.
- **H3 (raw correlation-fit has no N-law).** In S1, S2 and S3: for `pearson_raw`, the log-log slope of mean excess CE and of mean excess nRPS between N = 1024 and 4096 is > -0.25, and in S1 its excess CE at N = 4096 is at least 10x that of `ce_fit`.
- **H4 (correlation-then-calibrate has a higher floor).** nRPS floor `c`: interval excludes 0 for `pearson_cal` in S1, S2 and S3; for `ce_fit` it includes 0 in S1 and excludes 0 in S2 and S3; and in S2 the `pearson_cal` floor is at least 3x the `ce_fit` floor (point estimates).
- **H5 (crossover).** Let N* be the smallest grid N from which the mean nRPS excess of `ce_fit` is below that of `pearson_cal` at every larger N. Prediction: N* <= 128 in S1 and S2, and N* <= 1024 in S3. Reported with the share of seeds in which `ce_fit` beats `pearson_cal` at each N.
- **H6 (correlation cannot tell them apart; proper scores can).** At N = 4096 in S1 and S2: |Pearson(ce_fit) - Pearson(pearson_cal)| < 0.05 while the nRPS excess of `pearson_cal` is at least 10x that of `ce_fit`.
- Not predicted (reported, labeled exploratory): `b` for misspecified cases (S2, S3), Spearman, `pearson_raw_alt_start`, pooled-over-N slopes.

## 4. Part B: consolidation of saved real-data curves (descriptive, no new model call)
Refit `L(N) = c + a N^-b` per method with the same fit rule on the saved per-N tables of Exp 87 (20 cells; CE-fit, Pearson-fit, Pearson-then-calibrate, RPS, CE, TVD; N = 8..512), and report medians of `b` and the share of cells with a power-law fit (relative RMSE <= 0.10, b inside (0, 3)), with 95% intervals from a bootstrap over cells. Quote, with no refit, the already-published bootstrap fits of Exp 79 (Exps 26/28/29, human-floor referenced) and the Exp 80 scaling surfaces (1,260 LoRA trainings). Everything labelled with model and harness as in those experiments' own results files. Dollars: the Exp 41 price assumptions ($0.05 crowd, derived; $5 expert, assumed; $30,000 per researcher-month, assumed) applied to the N values found; no new price is measured.

## 5. Anything not listed is exploratory. Deviations will be logged in `results.md` with the reason.

=== plan_outline.md ===
## Derivation outline (to be typeset as LaTeX/PDF after this plan is reviewed)
Setting: items x, one rating y in {0..K-1} per item, true conditional p*(.|x). Judge q_theta in a parametric class of dimension d (identifiable).
1. What each objective identifies at the population level. CE/log score, Brier, RPS are strictly proper: the population minimiser over all q is p*. Pearson correlation of the judge's expected score s_theta(x)=E_q[y|x] with y is invariant under s -> a s + b (a>0), so it constrains only the first moment of the judge's output up to an unknown affine map; any q whose mean is an affine image of the true mean attains correlation 1 whatever its spread/shape. Hence a correlation-trained judge's probabilities are not identified by its loss (raw forecast floor depends on start/optimizer/scale); after post-hoc calibration they are identified only through the mean.
2. Finite-N error of CE-fit (M-estimation): E[excess CE] = floor_CE + tr(H^{-1}V)/(2N) + o(1/N), with floor_CE = min_theta KL(p*||q_theta) (zero iff well specified), H Hessian, V score covariance; well specified: tr(H^{-1}V)=d so a=d/2. Same 1/N rate for excess RPS (a quadratic form in the parameter error) and a sqrt(N) rate for TVD (linear in the error, E|N(0,s^2)|=s sqrt(2/pi)).
3. Correlation-fit: raw forecast: error does not vanish (floor set by non-identified scale), no power law in N. Correlation-then-calibrate: error floor_cal = distance of p* from the best forecast that is a function of the (calibrated) mean-score; zero iff p*(.|x) is a function of the mean score (mean-sufficiency); rate 1/N toward its floor (parametric regular case); the extra stage adds parameters, so the variance constant differs.
4. Comparison: CE-fit is the MLE, so in a well-specified class it attains the Cramer-Rao bound in the CE/KL excess: a_CE <= a_cal; when the calibrator class is richer in the wrong directions its variance constant can be larger at small N; crossover N* solves a_CE/N + c_CE = a_cal/N + c_cal. With c_CE < c_cal and a_CE > a_cal, N* = (a_CE - a_cal)/(c_cal - c_CE). Nonparametric/capacity-limited regime: rate N^{-2s/(2s+d)} so 0<b<1; real data fits b in 0.3 to 0.9 (Exp 79) are consistent with this, not with b=1.
5. Assumptions stated: iid items, one rating per item, bounded K, regular parametric class, L-BFGS reaches the optimum (CE convex; Pearson not), forecasts floored.
6. Dollars: cost = N * price per rating; use Exp 41's assumptions.

=== toy91.py ===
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
RIDGE_C = 1.0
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
    if scen == "S2":      # same mean as S1, extra polarized mass w(x): mean-insufficient, outside the class
        m = 4 * sigm(1.2 * x + 0.6 * x ** 3)
        w = (0.6 * sigm(4 * x))[:, None]
        pol = np.zeros((len(x), K)); pol[:, 0] = 1 - m / 4; pol[:, 4] = m / 4
        return (1 - w) * binom_probs(1.2 * x + 0.6 * x ** 3) + w * pol
    if scen == "S3":      # mean-sufficient but rough: cubic features cannot match eta(x)
        return binom_probs(1.5 * np.sin(4 * x))
    raise ValueError(scen)


def softmax(Z):
    Z = Z - Z.max(axis=1, keepdims=True)
    E = np.exp(Z)
    return E / E.sum(axis=1, keepdims=True)


def init_W(y, N, rng, scale=0.01):
    h = (np.bincount(y, minlength=K) + 0.5) / (N + 0.5 * K)
    W = scale * rng.standard_normal((K, 4))
    W[:, 0] += np.log(h)
    return W


def fit_ce(Phi, y, rng):
    N = len(y)
    W0 = init_W(y, N, rng)
    Y = np.eye(K)[y]

    def fg(w):
        W = w.reshape(K, 4)
        q = softmax(Phi @ W.T)
        loss = -np.log(np.maximum(q[np.arange(N), y], 1e-300)).mean() + RIDGE_C / N * (W ** 2).sum()
        g = ((q - Y) / N).T @ Phi + 2 * RIDGE_C / N * W
        return loss, g.ravel()
    r = minimize(fg, W0.ravel(), jac=True, method="L-BFGS-B", options=dict(maxiter=400, maxfun=600))
    return r.x.reshape(K, 4)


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
        if ss < 1e-12:
            return 1.0, np.zeros_like(w)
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


def hist_forecast(y, n_te):
    cnt = np.bincount(y, minlength=K) + 0.5
    return np.tile(cnt / cnt.sum(), (n_te, 1))


def metrics(q, p):
    """Exact test metrics of forecast q (G,K) against truth p (G,K) averaged over the uniform x grid."""
    qq = np.maximum(q, 1e-12)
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
    rng = np.random.default_rng(np.random.SeedSequence([20261207, 91, ord(scen[1]), N, seed]))
    P = truth(scen, GRID)
    # sample training data: x ~ U[-1,1], one rating each
    x = rng.uniform(-1, 1, N)
    p_x = truth(scen, x)
    u = rng.random(N)
    y = (u[:, None] > np.cumsum(p_x, 1)).sum(axis=1).clip(max=K - 1)
    Phi, PhiG = feats(x), feats(GRID)
    rows = []
    rng_fit = np.random.default_rng(np.random.SeedSequence([20261207, 91, 1, ord(scen[1]), N, seed]))
    Wc = fit_ce(Phi, y, rng_fit)
    rows.append((scen, N, seed, "ce_fit") + metrics(softmax(PhiG @ Wc.T), P))
    Wp = fit_pearson(Phi, y, rng_fit)
    if Wp is None:
        for m in ("pearson_raw", "pearson_cal"):
            rows.append((scen, N, seed, m) + (np.nan,) * 5)
    else:
        rows.append((scen, N, seed, "pearson_raw") + metrics(softmax(PhiG @ Wp.T), P))
        rows.append((scen, N, seed, "pearson_cal") + metrics(pcal_forecast(Wp, Phi, y, PhiG), P))
    Wa = fit_pearson(Phi, y, rng_fit, scale=1.0)   # exploratory arm: different arbitrary start, same objective
    rows.append((scen, N, seed, "pearson_raw_alt_start") + (metrics(softmax(PhiG @ Wa.T), P) if Wa is not None else (np.nan,) * 5))
    rows.append((scen, N, seed, "histogram") + metrics(hist_forecast(y, len(GRID)), P))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--seeds", type=int, default=200)
    ap.add_argument("--procs", type=int, default=3)
    ap.add_argument("--ns", default=",".join(map(str, NS)))
    ap.add_argument("--scen", default="S1,S2,S3")
    a = ap.parse_args()
    ns = [int(v) for v in a.ns.split(",")]
    jobs = [(s, n, k) for s in a.scen.split(",") for n in ns for k in range(a.seeds)]
    import multiprocessing as mp
    with mp.Pool(a.procs) as pool, open(a.out, "w") as f:
        f.write("scenario,N,seed,method,ce_excess,nrps_excess,tvd,pearson,spearman\n")
        for i, rows in enumerate(pool.imap_unordered(one_cell, jobs, chunksize=4)):
            for r in rows:
                f.write(",".join(str(v) for v in r) + "\n")
            if i % 500 == 0:
                print(i, len(jobs), flush=True)
                f.flush()


if __name__ == "__main__":
    main()

=== theory91.py ===
"""Experiment 91: theoretical constants for the well-specified scenario S1 (CE-fit, no data used).
Prints a_th such that E[excess] ~ a_th / N (CE, nRPS) and a_th / sqrt(N) (TVD), from the Fisher information of the
softmax model at the true parameters (pseudo-inverse: the model has K*4 weights but only (K-1)*4 identifiable).
Usage: python3 theory91.py [OUT_JSON]"""
import json, sys
import numpy as np
from toy91 import K, V, GRID, feats, softmax, truth
from math import comb

W = np.zeros((K, 4))
for y in range(K):
    W[y] = [np.log(comb(4, y)), 1.2 * y, 0.0, 0.6 * y]
Phi = feats(GRID)
q = softmax(Phi @ W.T)
assert np.abs(q - truth("S1", GRID)).max() < 1e-9, "S1 is not inside the model class"
G = len(GRID)
Jx = []
for g in range(G):
    Dq = np.diag(q[g]) - np.outer(q[g], q[g])          # dq/dz
    Jx.append(np.kron(Dq, Phi[g][None, :]))             # (K, K*4), index k*4+j
Jx = np.array(Jx)
I = np.zeros((K * 4, K * 4))
for g in range(G):
    Dq = np.diag(q[g]) - np.outer(q[g], q[g])
    I += np.kron(Dq, np.outer(Phi[g], Phi[g]))           # Fisher of the softmax = E_x sum_k ... (Dq is the per-x Fisher in z)
I /= G
Ip = np.linalg.pinv(I)
rank = np.linalg.matrix_rank(I, tol=1e-9)
a_ce = 0.5 * np.trace(Ip @ I)
L = np.tril(np.ones((K, K)))[:-1]                        # cumulative map, (K-1, K)
M = np.zeros_like(I)
for g in range(G):
    Jg = L @ Jx[g]
    M += Jg.T @ Jg
M /= G * (K - 1)
a_nrps = np.trace(Ip @ M)
s = np.sqrt(np.einsum("gki,ij,gkj->gk", Jx, Ip, Jx))     # sd of each q_k error at unit N
a_tvd = 0.5 * np.sqrt(2 / np.pi) * s.sum(axis=1).mean()
out = dict(rank=int(rank), a_ce=float(a_ce), a_nrps=float(a_nrps), a_tvd=float(a_tvd))
print(out)
if len(sys.argv) > 1:
    json.dump(out, open(sys.argv[1], "w"), indent=1)
