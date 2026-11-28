"""Quick seeded numerical checks for the statements corrected or added after the second mega QA (Codex gpt-6.2-astra ultra and Fable 5.2 max), 11-28-2026.

Run:  python3 experiments/63_*/scripts/claims_numerics.py      (exit code 0 iff every claim behaves as stated; run twice, identical output)
Seed 20261128; exact fractions (no floating point) for every claim.

Claims (C = claimed true, F = claimed false and tested as a failing case):
  N1  C  two independent ratings: (1/2) 1[Y1 != Y2] is an unbiased estimate of the normalized-Brier uncertainty term (1 - sum p^2)/2.
  N2  C  two independent ratings: |Y1 - Y2| / (2 (K - 1)) is an unbiased estimate of the normalized-RPS uncertainty term sum_t P_t (1 - P_t) / (K - 1).
  N3  F  "the exact-label agreement probability sum p^2 determines the normalized-RPS uncertainty term": counterexample on K = 3 (1/8 versus 1/4).
  N4  F  "accuracy against the empirical panel majority is maximized by the population mode": counterexample (two votes, tie to 0: 9/25 versus 16/25);
     C  for an odd panel of binary votes the verdict that maximizes agreement with the panel majority is the population mode (random p, odd m).
  N5  C  squared Pearson correlation = 1 - MSE(best affine refit) / Var(Y) on random finite joint laws;  F  "correlation is a function of the refit error":
     Y = S and Y = -S have the same (zero) refit error and opposite correlations.
  N6  F  "the sampled-readout comparison needs only that ratings vary between items": two items with the same mean and different shapes give a constant
     mean readout (variance zero, Pearson undefined).
  N7  C  the proper-score decomposition identity of appendix C, E S(q,Y) = E S(pbar,Y) - E d(pbar,p_q) + E d(q,p_q), holds exactly for IMPROPER scores
     too (cubic and linear score; 400 random finite laws each), so "holds for any score S" is true; the second and third terms are then not always >= 0.
  N8  F  "one rating per item gives an unbiased estimate of p (1 - p) for every p": no function of one binary rating has expectation p (1 - p) for all p
     (closed form: p = 0 and p = 1 force the estimator to 0, which is wrong at p = 1/2); a grid search shows the best worst-case bias is 1/8.
"""
from __future__ import annotations

import sys
from fractions import Fraction as Fr
from itertools import product
import random

SEED = 20261128
results: list[tuple[str, bool, str]] = []


def record(name: str, ok: bool, detail: str) -> None:
    results.append((name, bool(ok), detail))


def rand_law(rng: random.Random, K: int, den: int = 12) -> list[Fr]:
    """A random probability vector on K labels with denominator den (zeros allowed)."""
    while True:
        w = [rng.randint(0, den) for _ in range(K)]
        if sum(w):
            return [Fr(x, sum(w)) for x in w]


def brier_norm(q: list[Fr], y: int) -> Fr:
    return Fr(1, 2) * sum((q[j] - (1 if j == y else 0)) ** 2 for j in range(len(q)))


def rps_norm(q: list[Fr], y: int) -> Fr:
    K = len(q)
    s = Fr(0)
    for t in range(K - 1):
        Ft = sum(q[: t + 1])
        s += (Ft - (1 if y <= t else 0)) ** 2
    return s / (K - 1)


def expected(score, p: list[Fr]) -> Fr:  # E_{y ~ p} score(p, y): the truthful forecast's expected score (the uncertainty term)
    return sum(p[y] * score(p, y) for y in range(len(p)))


def n1_n2(rng: random.Random) -> None:
    bad1 = bad2 = 0
    n = 0
    for K in range(2, 7):
        for _ in range(120):
            p = rand_law(rng, K)
            est_b = sum(p[i] * p[j] * (Fr(1, 2) * (0 if i == j else 1)) for i in range(K) for j in range(K))
            est_r = sum(p[i] * p[j] * Fr(abs(i - j), 2 * (K - 1)) for i in range(K) for j in range(K))
            if est_b != expected(brier_norm, p):
                bad1 += 1
            if est_r != expected(rps_norm, p):
                bad2 += 1
            n += 1
    record("N1 pair estimate (1/2)1[Y1!=Y2] is unbiased for the normalized-Brier uncertainty term", bad1 == 0, f"{n} laws, K = 2..6, {bad1} violations")
    record("N2 pair estimate |Y1-Y2|/(2(K-1)) is unbiased for the normalized-RPS uncertainty term", bad2 == 0, f"{n} laws, K = 2..6, {bad2} violations")


def n3() -> None:
    p, q = [Fr(1, 2), Fr(1, 2), Fr(0)], [Fr(1, 2), Fr(0), Fr(1, 2)]
    agree = (sum(x * x for x in p), sum(x * x for x in q))
    unc = (expected(rps_norm, p), expected(rps_norm, q))
    record("N3 (claimed false) exact-label agreement determines the normalized-RPS uncertainty term: counterexample found",
           agree[0] == agree[1] == Fr(1, 2) and unc == (Fr(1, 8), Fr(1, 4)), f"agreement {agree[0]} and {agree[1]}; RPS uncertainty {unc[0]} versus {unc[1]}")


def panel_verdict_law(p1: Fr, m: int, tie_to: int) -> Fr:
    """P(panel majority = 1) for m independent binary votes with P(vote = 1) = p1, ties assigned to the label tie_to."""
    tot = Fr(0)
    for k in range(m + 1):
        pr = Fr(1)
        # binomial pmf with exact fractions
        from math import comb
        pr = comb(m, k) * p1**k * (1 - p1) ** (m - k)
        if 2 * k > m:
            tot += pr
        elif 2 * k == m and tie_to == 1:
            tot += pr
    return tot


def n4(rng: random.Random) -> None:
    p1 = Fr(3, 5)
    p_two = panel_verdict_law(p1, 2, 0)
    record("N4a (claimed false) accuracy against the empirical panel majority is maximized by the population mode: counterexample found",
           p_two == Fr(9, 25) and 1 - p_two == Fr(16, 25) and p1 > Fr(1, 2),
           f"two votes, P(1) = 3/5, ties to 0: P(panel verdict = 1) = {p_two}, P(panel verdict = 0) = {1 - p_two}; the population mode is 1")
    bad = 0
    n = 0
    for m in (1, 3, 5, 7):
        for _ in range(200):
            p1 = Fr(rng.randint(0, 40), 40)
            if p1 == Fr(1, 2):
                continue
            v = panel_verdict_law(p1, m, 0)
            n += 1
            if (v > Fr(1, 2)) != (p1 > Fr(1, 2)):
                bad += 1
    record("N4b odd binary panels: the panel-majority verdict has the population mode", bad == 0, f"{n} laws, panels of 1, 3, 5, 7 votes, {bad} violations")


def n5(rng: random.Random) -> None:
    bad = 0
    n = 0
    for _ in range(300):
        # random finite joint law of (S, Y) on small grids with distinct support points
        ns = rng.randint(2, 4)
        ny = rng.randint(2, 4)
        w = [[rng.randint(0, 6) for _ in range(ny)] for _ in range(ns)]
        tot = sum(map(sum, w))
        if tot == 0:
            continue
        sv = [Fr(rng.randint(-5, 5)) for _ in range(ns)]
        yv = [Fr(rng.randint(-5, 5)) for _ in range(ny)]
        P = [[Fr(w[i][j], tot) for j in range(ny)] for i in range(ns)]
        ES = sum(P[i][j] * sv[i] for i in range(ns) for j in range(ny))
        EY = sum(P[i][j] * yv[j] for i in range(ns) for j in range(ny))
        VS = sum(P[i][j] * (sv[i] - ES) ** 2 for i in range(ns) for j in range(ny))
        VY = sum(P[i][j] * (yv[j] - EY) ** 2 for i in range(ns) for j in range(ny))
        if VS == 0 or VY == 0:
            continue
        C = sum(P[i][j] * (sv[i] - ES) * (yv[j] - EY) for i in range(ns) for j in range(ny))
        slope = C / VS
        icpt = EY - slope * ES
        mse = sum(P[i][j] * (yv[j] - icpt - slope * sv[i]) ** 2 for i in range(ns) for j in range(ny))
        r2 = C * C / (VS * VY)
        n += 1
        if r2 != 1 - mse / VY:
            bad += 1
    record("N5a squared Pearson correlation = 1 - MSE(best affine refit)/Var(Y) on random finite joint laws", bad == 0 and n > 100, f"{n} laws, {bad} violations")
    # claimed false: r is a function of the refit error (Y = S and Y = -S)
    S = [Fr(0), Fr(1), Fr(2)]
    out = []
    for sign in (1, -1):
        Y = [sign * s for s in S]
        ES, EY = sum(S) / 3, sum(Y) / 3
        VS = sum((s - ES) ** 2 for s in S) / 3
        C = sum((s - ES) * (y - EY) for s, y in zip(S, Y)) / 3
        VY = sum((y - EY) ** 2 for y in Y) / 3
        slope = C / VS
        icpt = EY - slope * ES
        mse = sum((y - icpt - slope * s) ** 2 for s, y in zip(S, Y)) / 3
        r = 1 if C > 0 else -1  # |r| = 1 here since r^2 = C^2/(VS VY) = 1
        out.append((mse, C * C / (VS * VY), r))
    ok = out[0][0] == out[1][0] == 0 and out[0][1] == out[1][1] == 1 and out[0][2] == 1 and out[1][2] == -1
    record("N5b (claimed false) correlation is a function of the refit error: counterexample found", ok, f"Y = S and Y = -S: refit MSE {out[0][0]} and {out[1][0]}, r^2 {out[0][1]} and {out[1][1]}, signs {out[0][2]} and {out[1][2]}")


def n6() -> None:
    # two items with the same mean (1) and different shapes: item A uniform on {1}, item B uniform on {0, 2}
    items = [([Fr(0), Fr(1), Fr(0)], Fr(1, 2)), ([Fr(1, 2), Fr(0), Fr(1, 2)], Fr(1, 2))]
    means = [sum(i * p for i, p in enumerate(pm)) for pm, _ in items]
    varmu = sum(w * (m - sum(w2 * m2 for (_, w2), m2 in zip(items, means))) ** 2 for (_, w), m in zip(items, means))
    ok = means[0] == means[1] == 1 and varmu == 0
    record("N6 (claimed false) 'ratings vary between items' suffices for the sampled-readout comparison: counterexample found", ok,
           f"item means {means[0]} and {means[1]}, variance of the item means {varmu} (the mean readout is constant, so its Pearson correlation is undefined)")


def n7(rng: random.Random) -> None:
    """The decomposition identity needs no propriety: exact check for two improper scores on random finite joint laws of (issued forecast, outcome)."""
    scores = {"cubic (1 - q_y)^3": lambda q, y: (1 - q[y]) ** 3, "linear -q_y": lambda q, y: -q[y]}
    for name, S in scores.items():
        bad = neg = n = 0
        for _ in range(400):
            A, K = rng.randint(1, 4), rng.randint(2, 4)
            w = rand_law(rng, A)
            p = [rand_law(rng, K) for _ in range(A)]    # conditional law of Y given the issued forecast value a
            q = [rand_law(rng, K) for _ in range(A)]    # the issued forecast at value a
            pbar = [sum(w[a] * p[a][y] for a in range(A)) for y in range(K)]
            E = sum(w[a] * sum(p[a][y] * S(q[a], y) for y in range(K)) for a in range(A))
            UNC = sum(pbar[y] * S(pbar, y) for y in range(K))
            d = lambda qq, pp: sum(pp[y] * (S(qq, y) - S(pp, y)) for y in range(K))  # noqa: E731
            RES = sum(w[a] * d(pbar, p[a]) for a in range(A))
            CAL = sum(w[a] * d(q[a], p[a]) for a in range(A))
            n += 1
            bad += E != UNC - RES + CAL
            neg += (RES < 0) or (CAL < 0)
        record(f"N7 decomposition identity holds exactly for the improper score {name}", bad == 0 and neg > 0, f"{n} laws, {bad} violations; the resolution or calibration term is negative in {neg} laws (so the score is improper)")


def n8() -> None:
    """With one binary rating, an estimator is a pair (f0, f1); its expectation at p is p f1 + (1 - p) f0, which is affine in p, while p (1 - p) is not."""
    target = lambda p: p * (1 - p)  # noqa: E731
    f0, f1 = target(Fr(0)), target(Fr(1))  # forced by unbiasedness at p = 0 and p = 1
    half = Fr(1, 2)
    forced_ok = (f0 == 0 and f1 == 0 and half * f1 + (1 - half) * f0 == 0 and target(half) == Fr(1, 4))
    grid = [Fr(k, 16) for k in range(-16, 17)]
    ps = [Fr(k, 8) for k in range(0, 9)]
    best = min(max(abs(p * b + (1 - p) * a - target(p)) for p in ps) for a in grid for b in grid)
    record("N8 (claimed false) a function of one binary rating is unbiased for p (1 - p) at every p: counterexample found", forced_ok and best == Fr(1, 8),
           f"unbiasedness at p = 0 and p = 1 forces the estimator to 0, whose expectation at p = 1/2 is 0, not 1/4; the best worst-case bias on a grid of estimators and of p is {best}")


def main() -> int:
    rng = random.Random(SEED)
    n1_n2(rng)
    n3()
    n4(rng)
    n5(rng)
    n6()
    n7(rng)
    n8()
    fails = 0
    for name, ok, detail in results:
        print(f"{'PASS' if ok else 'FAIL'}  {name}  [{detail}]")
        fails += (not ok)
    print(f"{len(results) - fails} of {len(results)} checks PASS (seed {SEED})")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
