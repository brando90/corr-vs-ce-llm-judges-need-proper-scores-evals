#!/usr/bin/env python3
"""Experiment 79 (12-01-2026): exact-fraction numerical checks of the human-floor claims (PROTOCOL.md Sections 4.1, 7).

Usage:  python3 scripts/check_lovo_numerics.py        (standard library only; seed = 20261201; prints PASS/FAIL per claim,
exits 1 on any FAIL). Run twice: the output is byte-identical (results/check_lovo_numerics_output_run{1,2}.txt).

Claims checked (true claims must hold; claims marked CLAIMED-FALSE must be refuted by an exact counterexample):
  N1  pair identity: (1/2) sum_{r<K-1} [exactly one of y1<=r, y2<=r] = |y1-y2|/2, every pair, K = 2..9.
  N2  pair expectation: E|Y1-Y2| / (2(K-1)) = (1/(K-1)) sum_r F(r)(1-F(r)) under Y1, Y2 iid ~ p (random rational laws).
  N3  closed forms of the panel U-statistics (random vote panels): pair average = m/(m-1) * plug-in, for nRPS and Brier.
  N4  unbiasedness for m >= 2 votes: exact expectation over all multinomial vote counts equals the population floor.
  N5  LOVO (Laplace 0.5) is biased upward: E[L_LOVO] > population floor (exact, nRPS and Brier; CE with tolerance 1e-12).
  F1  CLAIMED-FALSE: "LOVO is unbiased for the Bayes floor".
  F2  CLAIMED-FALSE: "the plug-in 1 - sum p_hat^2 is unbiased for the Brier floor".
  F3  CLAIMED-FALSE (1-rating case): "some function of ONE rating is unbiased for the Brier / nRPS floor".
  F4  CLAIMED-FALSE: "some function of m votes is unbiased for the Shannon entropy (the CE floor)" (m = 1..4, K = 2).
"""
from __future__ import annotations

import itertools
import math
import random
import sys
from fractions import Fraction as Fr

SEED = 20261201
rng = random.Random(SEED)
results: list[tuple[str, bool, str]] = []


def report(name: str, ok: bool, detail: str) -> None:
    results.append((name, ok, detail))
    print(f"{'PASS' if ok else 'FAIL'} {name}: {detail}")


def rand_law(K: int, allow_zero: bool = True) -> list[Fr]:
    w = [rng.randint(0 if allow_zero else 1, 9) for _ in range(K)]
    if sum(w) == 0:
        w[rng.randrange(K)] = 1
    s = sum(w)
    return [Fr(x, s) for x in w]


def cdf(p):
    out, acc = [], Fr(0)
    for x in p[:-1]:
        acc += x
        out.append(acc)
    return out


def nrps_floor(p) -> Fr:
    K = len(p)
    return sum(F * (1 - F) for F in cdf(p)) / (K - 1)


def brier_floor(p) -> Fr:
    return 1 - sum(x * x for x in p)


def ustat_nrps(c) -> Fr:
    """(1/(m(m-1))) sum_{a != b} |Y_a - Y_b| / (2(K-1)) from vote counts c."""
    K, m = len(c), sum(c)
    tot = sum(c[i] * c[j] * abs(i - j) for i in range(K) for j in range(K))
    return Fr(tot, m * (m - 1) * 2 * (K - 1))


def ustat_brier(c) -> Fr:
    m = sum(c)
    return 1 - Fr(sum(x * (x - 1) for x in c), m * (m - 1))


def multinomial_counts(K: int, m: int):
    for cut in itertools.combinations(range(m + K - 1), K - 1):
        prev, c = -1, []
        for x in cut + (m + K - 1,):
            c.append(x - prev - 1)
            prev = x
        yield c


def multinomial_prob(c, p) -> Fr:
    m = sum(c)
    coef = math.factorial(m)
    for x in c:
        coef //= math.factorial(x)
    pr = Fr(coef)
    for x, q in zip(c, p):
        pr *= q ** x
    return pr


def lovo_forecast(c, r):
    K, m = len(c), sum(c)
    return [Fr(2 * (c[k] - (k == r)) + 1, 2 * (m - 1) + K) for k in range(K)]   # (c_k - 1[k=r] + 0.5) / (m - 1 + 0.5 K)


def nrps_vs_obs(q, r) -> Fr:
    K = len(q)
    Fq = cdf(q)
    return sum((Fq[t] - (1 if r <= t else 0)) ** 2 for t in range(K - 1)) / (K - 1)


def brier_vs_obs(q, r) -> Fr:
    return sum((q[k] - (1 if k == r else 0)) ** 2 for k in range(len(q)))


def lovo_item(c, score) -> Fr:
    m = sum(c)
    return sum(c[r] * score(lovo_forecast(c, r), r) for r in range(len(c)) if c[r]) / m


# ---------------------------------------------------------------- N1
bad = 0
for K in range(2, 10):
    for y1 in range(K):
        for y2 in range(K):
            s = sum(((y1 <= r) and not (y2 <= r)) or ((not (y1 <= r)) and (y2 <= r)) for r in range(K - 1))
            bad += Fr(s, 2) != Fr(abs(y1 - y2), 2)
report("N1 pair identity (K = 2..9, all 284 ordered pairs)", bad == 0, f"{bad} mismatches")

# ---------------------------------------------------------------- N2
bad = n = 0
for _ in range(600):
    K = rng.randint(2, 9)
    p = rand_law(K)
    lhs = sum(p[i] * p[j] * abs(i - j) for i in range(K) for j in range(K)) / (2 * (K - 1))
    bad += lhs != nrps_floor(p)
    n += 1
report("N2 pair expectation equals the nRPS Bayes floor (600 random rational laws, K = 2..9)", bad == 0, f"{bad} of {n} mismatch")

# ---------------------------------------------------------------- N3
bad = n = 0
for _ in range(600):
    K, m = rng.randint(2, 8), rng.randint(2, 40)
    votes = [rng.randrange(K) for _ in range(m)]
    c = [votes.count(k) for k in range(K)]
    ph = [Fr(x, m) for x in c]
    pair_nrps = Fr(sum(abs(a - b) for i, a in enumerate(votes) for j, b in enumerate(votes) if i != j), m * (m - 1) * 2 * (K - 1))
    pair_brier = Fr(sum(a != b for i, a in enumerate(votes) for j, b in enumerate(votes) if i != j), m * (m - 1))
    ok = (pair_nrps == ustat_nrps(c) == Fr(m, m - 1) * nrps_floor(ph)) and (pair_brier == ustat_brier(c) == Fr(m, m - 1) * brier_floor(ph))
    bad += not ok
    n += 1
report("N3 pair-average U-statistics equal m/(m-1) x plug-in (600 random panels, m = 2..40)", bad == 0, f"{bad} of {n} mismatch")

# ---------------------------------------------------------------- N4, N5, F1, F2
bad4 = bad5 = n = 0
min_gap_nrps = min_gap_brier = None
f1_witness = f2_witness = None
for _ in range(150):
    K, m = rng.randint(2, 4), rng.randint(2, 5)
    p = rand_law(K)
    E_un = E_ub = E_ln = E_lb = E_plug = Fr(0)
    for c in multinomial_counts(K, m):
        pr = multinomial_prob(c, p)
        if pr == 0:
            continue
        E_un += pr * ustat_nrps(c)
        E_ub += pr * ustat_brier(c)
        E_ln += pr * lovo_item(c, nrps_vs_obs)
        E_lb += pr * lovo_item(c, brier_vs_obs)
        E_plug += pr * brier_floor([Fr(x, m) for x in c])
    bad4 += (E_un != nrps_floor(p)) or (E_ub != brier_floor(p))
    gn, gb = E_ln - nrps_floor(p), E_lb - brier_floor(p)
    bad5 += not (gn > 0 and gb > 0)
    min_gap_nrps = gn if min_gap_nrps is None else min(min_gap_nrps, gn)
    min_gap_brier = gb if min_gap_brier is None else min(min_gap_brier, gb)
    if f1_witness is None and gn != 0:
        f1_witness = (p, m, E_ln, nrps_floor(p))
    if f2_witness is None and E_plug != brier_floor(p):
        f2_witness = (p, m, E_plug, brier_floor(p))
    n += 1
report("N4 E[U-statistic] = population floor, nRPS and Brier (150 laws, K = 2..4, m = 2..5, exact enumeration)", bad4 == 0, f"{bad4} of {n} mismatch")
report("N5 E[LOVO] > population floor, nRPS and Brier (same 150 laws)", bad5 == 0,
       f"{bad5} of {n} not strictly above; smallest gaps nRPS {float(min_gap_nrps):.6g}, Brier {float(min_gap_brier):.6g}")
p, m, e, h = f1_witness
report("F1 CLAIMED-FALSE 'LOVO is unbiased' is refuted", e != h, f"law {[str(x) for x in p]}, m = {m}: E[LOVO nRPS] = {e} != floor {h}")
p, m, e, h = f2_witness
report("F2 CLAIMED-FALSE 'plug-in Brier floor is unbiased' is refuted", e == (1 - Fr(1, m)) * h and e != h,
       f"law {[str(x) for x in p]}, m = {m}: E[plug-in] = {e} = (1 - 1/m) x floor {h}")

# CE LOVO upward bias with a float tolerance (logs are irrational)
bad = 0
for _ in range(100):
    K, m = rng.randint(2, 4), rng.randint(2, 5)
    p = rand_law(K, allow_zero=False)
    H = -sum(float(x) * math.log(float(x)) for x in p)
    E = 0.0
    for c in multinomial_counts(K, m):
        pr = float(multinomial_prob(c, p))
        E += pr * sum(c[r] * -math.log(float(lovo_forecast(c, r)[r])) for r in range(K) if c[r]) / m
    bad += not (E > H + 1e-12)
report("N5b E[LOVO CE] > Shannon entropy (100 full-support laws, tolerance 1e-12)", bad == 0, f"{bad} of 100 not above")

# ---------------------------------------------------------------- F3: one rating cannot estimate the floor
# A function f of one rating has E f(Y) = sum_k f(k) p_k, linear in p. Along the edge p = (1 - t, t, 0, ...) the Brier floor
# is 2t(1-t) and the nRPS floor is t(1-t)/(K-1) (both quadratic in t). Fit f(0), f(1) at t = 0 and t = 1, test t = 1/2.
fails = []
for K in range(2, 9):
    for name, floor in (("Brier", brier_floor), ("nRPS", nrps_floor)):
        law = lambda t: [1 - t, t] + [Fr(0)] * (K - 2)
        f0, f1 = floor(law(Fr(0))), floor(law(Fr(1)))       # forced by t = 0 and t = 1
        t = Fr(1, 2)
        pred, true = (1 - t) * f0 + t * f1, floor(law(t))
        fails.append(pred != true)
report("F3 CLAIMED-FALSE (1-rating case) 'a function of one rating is unbiased for the floor' is refuted",
       all(fails), f"K = 2..8, Brier and nRPS: forced f(0) = f(1) = 0, yet floor(1/2) > 0 in {sum(fails)} of {len(fails)} cases")

# ---------------------------------------------------------------- F4: no unbiased estimator of Shannon entropy from m votes (K = 2)
# E f(count) is a polynomial of degree <= m in t; match the entropy at m+1 points, then it misses at another point.
ok_all = True
for m in range(1, 5):
    ts = [Fr(j + 1, m + 2) for j in range(m + 1)]
    A = [[float(math.comb(m, k) * t ** k * (1 - t) ** (m - k)) for k in range(m + 1)] for t in ts]
    y = [-(float(t) * math.log(float(t)) + (1 - float(t)) * math.log(1 - float(t))) for t in ts]
    n_ = m + 1
    M = [row[:] + [yy] for row, yy in zip(A, y)]                # Gauss-Jordan solve
    for i in range(n_):
        piv = max(range(i, n_), key=lambda r: abs(M[r][i]))
        M[i], M[piv] = M[piv], M[i]
        for r in range(n_):
            if r != i:
                fac = M[r][i] / M[i][i]
                M[r] = [a - fac * b for a, b in zip(M[r], M[i])]
    f = [M[i][-1] / M[i][i] for i in range(n_)]
    t = 1 / (m + 3)
    pred = sum(math.comb(m, k) * t ** k * (1 - t) ** (m - k) * f[k] for k in range(m + 1))
    true = -(t * math.log(t) + (1 - t) * math.log(1 - t))
    ok_all &= abs(pred - true) > 1e-6
report("F4 CLAIMED-FALSE 'an m-vote function is unbiased for Shannon entropy' is refuted (m = 1..4, K = 2, tolerance 1e-6)",
       ok_all, "interpolating estimator misses the entropy at t = 1/(m+3) for every m")

n_fail = sum(not ok for _, ok, _ in results)
print(f"SUMMARY seed={SEED}: {len(results) - n_fail} of {len(results)} checks PASS")
sys.exit(1 if n_fail else 0)
