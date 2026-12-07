#!/usr/bin/env python3
"""Experiment 90 numerical checks of the theory (PROTOCOL.md Section 2). Writes results/theory_numerics.json.

1. moment identity and affine optimum (Lean: affRisk_eq_avg, affRisk_ge, affRisk_ols, recal_excess_rho) on random data;
2. Hoeffding wrong-pick bound (Lean: wrong_pick_hoeffding) by Monte Carlo on the toy judges qCal vs qAff;
3. toy sample complexity: P(wrong pick) vs N for the raw-Brier ruler (target: raw Brier, truth qCal) and the Pearson ruler
   (target: affine-recalibrated Brier, truth qAff), with Bernoulli(p*) labels;
4. scaling heuristic integrals and a two-judge random-gap simulation (numerically checked, Lean pending).
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from scipy import integrate, optimize, stats

OUT = Path(__file__).resolve().parents[1] / "results"
RNG = np.random.default_rng(np.random.SeedSequence([20261207, 90, 99]))
PSTAR = np.array([0.1, 0.3, 0.7, 0.9])
QCAL = np.array([0.2, 0.2, 0.8, 0.8])
QAFF = 0.4 + PSTAR / 4
QMONO = np.array([0.1, 0.125, 0.15, 0.9])


def check_moments(trials=200):
    worst_id, worst_opt = 0.0, 0.0
    for _ in range(trials):
        n = int(RNG.integers(3, 40))
        q, p = RNG.random(n), RNG.random(n)
        a, b = RNG.normal(size=2)
        mq, mp = q.mean(), p.mean()
        Vq, Vp = q.var(), p.var()
        C = ((q - mq) * (p - mp)).mean()
        lhs = ((a + b * q - p) ** 2).mean()
        rhs = (a + b * mq - mp) ** 2 + b * b * Vq - 2 * b * C + Vp
        worst_id = max(worst_id, abs(lhs - rhs))
        X = np.column_stack([np.ones(n), q])
        coef, *_ = np.linalg.lstsq(X, p, rcond=None)
        best = ((X @ coef - p) ** 2).mean()
        rho2 = C * C / (Vq * Vp)
        worst_opt = max(worst_opt, abs(best - Vp * (1 - rho2)))
    return dict(trials=trials, max_abs_identity_error=worst_id, max_abs_optimum_error=worst_opt)


def toy_losses(q, y, p_idx):
    return (q[p_idx] - y) ** 2


def toy_mc(N_grid=(4, 8, 16, 32, 64, 128, 256, 512, 1024), draws=20000):
    """Items uniform over the four types, label ~ Bernoulli(p*)."""
    eb = lambda q: (PSTAR * (q - 1) ** 2 + (1 - PSTAR) * q ** 2).mean()  # noqa: E731
    Delta = eb(QAFF) - eb(QCAL)  # raw ruler: qCal is truly better
    # per-labeled-item difference D = loss_Aff - loss_Cal; support over (type, y)
    Dvals = np.array([[(QAFF[i] - y) ** 2 - (QCAL[i] - y) ** 2 for y in (0, 1)] for i in range(4)])
    probs = np.column_stack([1 - PSTAR, PSTAR]) / 4
    m = (probs * Dvals).sum()
    sd = math.sqrt((probs * Dvals ** 2).sum() - m * m)
    w = Dvals.max() - Dvals.min()
    rows = []
    for N in N_grid:
        it = RNG.integers(0, 4, (draws, N))
        y = (RNG.random((draws, N)) < PSTAR[it]).astype(float)
        sAff = ((QAFF[it] - y) ** 2).mean(1)
        sCal = ((QCAL[it] - y) ** 2).mean(1)
        wrong_S = float(np.mean(sAff - sCal <= 0))
        # Pearson ruler: target is affine-recalibrated Brier, where qAff is optimal; wrong = picks qCal (or qMono)
        def corr(x):
            xc = x - x.mean(1, keepdims=True)
            yc = y - y.mean(1, keepdims=True)
            den = np.sqrt((xc ** 2).sum(1) * (yc ** 2).sum(1))
            with np.errstate(invalid="ignore", divide="ignore"):
                r = (xc * yc).sum(1) / den
            return np.where(den > 1e-12, r, -np.inf)
        rA, rC, rM = corr(QAFF[it]), corr(QCAL[it]), corr(QMONO[it])
        # ties broken uniformly at random among the maximal judges
        stack = np.column_stack([rA, rC, rM])
        mx = stack.max(1, keepdims=True)
        ismax = stack == mx
        u = RNG.random(stack.shape) * ismax
        pickP = u.argmax(1)
        wrong_P = float(np.mean(pickP != 0))
        rows.append(dict(N=N, wrong_raw_ruler_mc=wrong_S, wrong_raw_ruler_normal=float(stats.norm.cdf(-math.sqrt(N) * Delta / sd)),
                         wrong_raw_ruler_hoeffding=float(math.exp(-2 * N * Delta ** 2 / w ** 2)), wrong_pearson_ruler_mc=wrong_P,
                         mc_se=float(math.sqrt(max(wrong_S * (1 - wrong_S), 1e-12) / draws))))
    n05_normal = (stats.norm.ppf(0.95) * sd / Delta) ** 2
    n05_hoeff = w ** 2 * math.log(1 / 0.05) / (2 * Delta ** 2)
    ok = all(r["wrong_raw_ruler_mc"] <= r["wrong_raw_ruler_hoeffding"] + 3 * r["mc_se"] for r in rows)
    return dict(Delta=Delta, sd_D=sd, range_w=w, N_for_5pct_normal=n05_normal, N_for_5pct_hoeffding=n05_hoeff, hoeffding_holds=ok, rows=rows)


def scaling():
    I1 = integrate.quad(lambda u: u * stats.norm.cdf(-u), 0, np.inf)[0]
    I0 = integrate.quad(lambda u: stats.norm.cdf(-u), 0, np.inf)[0]
    # two judges, gap Delta ~ Uniform(0, 1) (density f(0) = 1), per-item difference sd sigma = 1:
    # E regret(N) = int_0^1 Delta Phi(-sqrt(N) Delta) dDelta  ->  1/(4N);  P(wrong) -> 1/sqrt(2 pi N)
    rows = []
    for N in [4, 16, 64, 256, 1024, 4096, 16384]:
        reg = integrate.quad(lambda d: d * stats.norm.cdf(-math.sqrt(N) * d), 0, 1)[0]
        pw = integrate.quad(lambda d: stats.norm.cdf(-math.sqrt(N) * d), 0, 1)[0]
        rows.append(dict(N=N, regret=reg, regret_theory=1 / (4 * N), p_wrong=pw, p_wrong_theory=1 / math.sqrt(2 * math.pi * N)))
    Ns = np.array([r["N"] for r in rows], float)
    b_reg = -np.polyfit(np.log(Ns[2:]), np.log([r["regret"] for r in rows[2:]]), 1)[0]
    b_pw = -np.polyfit(np.log(Ns[2:]), np.log([r["p_wrong"] for r in rows[2:]]), 1)[0]
    # many judges: J judges, true risks Uniform(0, 1), independent per-item noise sd 1; regret of the empirical argmin
    sims = []
    for J in (5, 60):
        mu = np.sort(RNG.random(J))
        for N in [4, 16, 64, 256, 1024, 4096]:
            est = mu[None, :] + RNG.normal(size=(20000, J)) / math.sqrt(N)
            pk = est.argmin(1)
            sims.append(dict(J=J, N=N, regret=float((mu[pk] - mu[0]).mean()), p_wrong=float(np.mean(pk != 0))))
    return dict(int_u_Phi=I1, int_Phi=I0, inv_sqrt_2pi=1 / math.sqrt(2 * math.pi), pair_rows=rows, pair_slope_regret=b_reg,
                pair_slope_p_wrong=b_pw, multi_judge_sims=sims)


def main():
    res = dict(moments=check_moments(), toy=toy_mc(), scaling=scaling())
    OUT.mkdir(exist_ok=True)
    (OUT / "theory_numerics.json").write_text(json.dumps(res, indent=1))
    t = res["toy"]
    print("moments", res["moments"])
    print("toy Delta", t["Delta"], "sd", t["sd_D"], "w", t["range_w"], "N(5%) normal", round(t["N_for_5pct_normal"], 1), "hoeffding", round(t["N_for_5pct_hoeffding"], 1), "holds", t["hoeffding_holds"])
    for r in t["rows"]:
        print(r)
    s = res["scaling"]
    print("integrals", s["int_u_Phi"], s["int_Phi"], s["inv_sqrt_2pi"], "slopes", s["pair_slope_regret"], s["pair_slope_p_wrong"])
    for r in s["multi_judge_sims"]:
        print(r)


if __name__ == "__main__":
    main()
