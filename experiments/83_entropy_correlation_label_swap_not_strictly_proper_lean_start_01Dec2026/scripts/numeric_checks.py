"""Experiment 83, Part A: seeded numerical checks of the entropy-correlation claims (PROTOCOL.md A1-A7).

Usage: python numeric_checks.py   (prints PASS/FAIL per claim; exits nonzero on any FAIL)
Deterministic: fixed seed; exact fractions for the Brier identity, tolerance TOL for logs.
"""
from __future__ import annotations

import itertools
import sys
from fractions import Fraction

import numpy as np

SEED = 20261201
TOL = 1e-12
rng = np.random.default_rng(np.random.SeedSequence([SEED, 83, 1]))
results = []


def report(name, ok, detail=""):
    results.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  [{detail}]" if detail else ""))


def H(q):
    q = np.asarray(q, float)
    with np.errstate(divide="ignore", invalid="ignore"):
        t = np.where(q > 0, -q * np.log(q), 0.0)
    return t.sum(-1)


def hb(p):
    p = np.asarray(p, float)
    return H(np.stack([p, 1 - p], -1))


def pearson(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    sx, sy = x.std(), y.std()
    if sx == 0 or sy == 0:
        return float("nan")
    return float(((x - x.mean()) * (y - y.mean())).mean() / (sx * sy))


def ec_binary(p, q):
    return pearson(hb(p), hb(q))


def brier_b(p, q):  # expected binary Brier per item, two-coordinate form
    return 2 * ((q - p) ** 2 + p * (1 - p))


def logloss_b(p, q):
    return -(p * np.log(q) + (1 - p) * np.log(1 - q))


# A1: H(1-q) = H(q); K-class: H(q o sigma) = H(q)
q = rng.uniform(0, 1, 100000)
report("A1 binary H(1-q)=H(q)", np.max(np.abs(hb(1 - q) - hb(q))) < TOL)
okk = True
for K in (3, 4, 6):
    Q = rng.dirichlet(np.ones(K), 2000)
    for perm in list(itertools.permutations(range(K)))[:24]:
        okk &= np.max(np.abs(H(Q[:, list(perm)]) - H(Q))) < TOL
report("A1 K-class H(q o sigma)=H(q), K in {3,4,6}", bool(okk))

# A2: EC(p, q o sigma_i) = EC(p, q) with per-item permutations
ok2 = True
for trial in range(500):
    n, K = int(rng.integers(3, 40)), int(rng.integers(2, 6))
    P = rng.dirichlet(np.ones(K), n)
    Q = rng.dirichlet(np.ones(K), n)
    Qs = np.stack([Q[i, rng.permutation(K)] for i in range(n)])
    ok2 &= abs(pearson(H(P), H(Qs)) - pearson(H(P), H(Q))) < 1e-10
report("A2 EC invariant to per-item label permutations (500 random instances)", bool(ok2))

# A3: non-constant human entropies => EC(p,p) = EC(p,1-p) = 1
ok3, worst = True, 0.0
for trial in range(2000):
    n = int(rng.integers(2, 60))
    p = rng.uniform(0.01, 0.99, n)
    if np.ptp(hb(p)) < 1e-9:
        continue
    a, b = ec_binary(p, p), ec_binary(p, 1 - p)
    worst = max(worst, abs(a - 1), abs(b - 1))
    ok3 &= abs(a - 1) < 1e-10 and abs(b - 1) < 1e-10
report("A3 EC(p,p)=EC(p,1-p)=1 when H(p_i) non-constant", bool(ok3), f"max |EC-1| = {worst:.2e}")
# A3 necessity: constant entropies -> undefined
pc = np.array([0.2, 0.8, 0.2, 0.8])  # H equal for p and 1-p: constant entropy
report("A3 necessity: constant H(p_i) gives undefined EC (nan)", np.isnan(ec_binary(pc, pc)) and np.isnan(ec_binary(pc, 1 - pc)))

# A4: exact Brier gap (1-2p)^2 per item (two-coordinate Brier: 2(1-2p)^2), exact fractions
ok4 = True
for trial in range(3000):
    pf = Fraction(int(rng.integers(0, 1001)), 1000)
    def eb(p, q):
        return p * ((q - 1) ** 2 + (1 - q - 0) ** 2) + (1 - p) * ((q - 0) ** 2 + (1 - q - 1) ** 2)
    gap = eb(pf, 1 - pf) - eb(pf, pf)
    ok4 &= gap == 2 * (1 - 2 * pf) ** 2
    ok4 &= (gap > 0) == (pf != Fraction(1, 2))
report("A4 Brier(1-p)-Brier(p) = 2(1-2p)^2 (two-coordinate) exactly; >0 iff p != 1/2", bool(ok4))
# one-coordinate convention (Li et al., Brier = (y-q)^2): gap = (1-2p)^2
ok4b = True
for trial in range(3000):
    pf = Fraction(int(rng.integers(0, 1001)), 1000)
    e1 = lambda p, q: p * (1 - q) ** 2 + (1 - p) * q ** 2
    ok4b &= e1(pf, 1 - pf) - e1(pf, pf) == (1 - 2 * pf) ** 2
report("A4 one-coordinate Brier gap = (1-2p)^2 exactly", bool(ok4b))

# A5: log-loss gap (2p-1) log(p/(1-p)) > 0 iff p != 1/2
p = rng.uniform(1e-6, 1 - 1e-6, 200000)
gap = logloss_b(p, 1 - p) - logloss_b(p, p)
form = (2 * p - 1) * np.log(p / (1 - p))
report("A5 log-loss gap formula", np.max(np.abs(gap - form) / np.maximum(1, np.abs(form))) < 1e-9)
report("A5 log-loss gap > 0 for p != 1/2", bool(np.all(gap[np.abs(p - 0.5) > 1e-9] > 0)))
report("A5 log-loss gap = 0 at p = 1/2", abs(float(logloss_b(np.array(0.5), 1 - np.array(0.5)) - logloss_b(np.array(0.5), np.array(0.5)))) < TOL)

# A6: swapped mode is the human minority label wherever p != 1/2
p = rng.uniform(0, 1, 10000); p = p[np.abs(p - 0.5) > 1e-9]
report("A6 top-1 agreement of swapped forecast with human majority = 0", bool(np.all((1 - p > 0.5) != (p > 0.5))))

# A7: forecasts with entropies affine in human entropies get EC = 1 but q != p
def inv_hb(h):  # q in (0, 1/2] with hb(q) = h, bisection
    lo, hi = np.zeros_like(h), np.full_like(h, 0.5)
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = np.where(hb(mid) < h, mid, lo), np.where(hb(mid) < h, hi, mid)
    return (lo + hi) / 2
p = rng.uniform(0.05, 0.95, 50)
hq = 0.1 + 0.5 * hb(p)  # positive affine, inside (0, log 2)
qa = inv_hb(hq)
report("A7 EC = 1 for an affine-entropy forecast with q != p", abs(ec_binary(p, qa) - 1) < 1e-9 and np.max(np.abs(qa - p)) > 0.1,
       f"EC = {ec_binary(p, qa):.12f}, max|q-p| = {np.max(np.abs(qa - p)):.3f}")

# Claimed-false statements (each must be refuted by a witness)
p = np.array([0.9, 0.7, 0.5, 0.2])
report("FALSE 'EC=1 implies q=p' refuted (q = 1-p)", abs(ec_binary(p, 1 - p) - 1) < 1e-12 and np.max(np.abs((1 - p) - p)) > 0)
report("FALSE 'EC=1 implies minimal Brier' refuted", abs(ec_binary(p, 1 - p) - 1) < 1e-12 and brier_b(p, 1 - p).sum() > brier_b(p, p).sum(),
       f"Brier sum truthful {brier_b(p, p).sum():.4f} vs swapped {brier_b(p, 1 - p).sum():.4f}")
report("FALSE 'swap result holds with constant entropies' refuted (EC undefined)", np.isnan(ec_binary(pc, 1 - pc)))

# Concrete instance used in Lean: p = (1/2, 9/10)
p = np.array([0.5, 0.9])
report("Instance p=(1/2, 9/10): EC(p,1-p)=1, Brier and log loss strictly worse",
       abs(ec_binary(p, 1 - p) - 1) < 1e-12 and brier_b(p, 1 - p).sum() > brier_b(p, p).sum() and logloss_b(p, 1 - p).sum() > logloss_b(p, p).sum(),
       f"one-coord Brier gap {(((1 - 2 * p) ** 2).sum()):.4f}; log gap {(logloss_b(p, 1 - p) - logloss_b(p, p)).sum():.6f} nats")

print(f"{sum(results)}/{len(results)} checks passed")
sys.exit(0 if all(results) else 1)
