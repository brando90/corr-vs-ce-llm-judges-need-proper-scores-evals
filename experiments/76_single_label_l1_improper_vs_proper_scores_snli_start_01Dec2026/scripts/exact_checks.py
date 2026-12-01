"""Experiment 76: exact-fraction checks of the identities proved in Lean (run before the proofs).

1. E_{Y~p} sum_k |q_k - 1[Y=k]| = 1 + sum_k q_k (1 - 2 p_k) = 2 (1 - <p, q>)
2. The minimizer over the simplex is the vertex at argmax p (checked on a fine rational grid of q).
3. Brier: E_{Y~p} sum_k (q_k - 1[Y=k])^2 = sum_k (q_k - p_k)^2 + sum_k p_k (1 - p_k).
Prints PASS/FAIL lines; exit code 1 on any failure. Deterministic (fixed seed).
"""
from __future__ import annotations

import random
import sys
from fractions import Fraction as F


def simplex(rng, k, den=12):
    cuts = sorted(rng.randint(0, den) for _ in range(k - 1))
    parts = [b - a for a, b in zip([0] + cuts, cuts + [den])]
    return [F(x, den) for x in parts]


def el1(q, p):
    return sum(p[y] * sum(abs(q[k] - (1 if k == y else 0)) for k in range(len(q))) for y in range(len(p)))


def ebrier(q, p):
    return sum(p[y] * sum((q[k] - (1 if k == y else 0)) ** 2 for k in range(len(q))) for y in range(len(p)))



def all_q(k, den):
    def rec(k, left):
        if k == 1:
            yield [left]
            return
        for a in range(left + 1):
            for r in rec(k - 1, left - a):
                yield [a] + r
    for v in rec(k, den):
        yield [F(x, den) for x in v]


def main():
    rng = random.Random(20261201)
    ok = True
    n1 = n3 = 0
    for _ in range(2000):
        k = rng.randint(2, 6)
        p, q = simplex(rng, k), simplex(rng, k)
        lhs = el1(q, p)
        ok &= lhs == 1 + sum(q[i] * (1 - 2 * p[i]) for i in range(k)) == 2 * (1 - sum(a * b for a, b in zip(p, q)))
        ok &= ebrier(q, p) == sum((q[i] - p[i]) ** 2 for i in range(k)) + sum(x * (1 - x) for x in p)
        n1 += 1
    print("identities (L1, Brier) on 2000 random rational (p, q):", "PASS" if ok else "FAIL")
    ok2 = True
    for _ in range(300):
        k = rng.randint(2, 4)
        p = simplex(rng, k, den=10)
        m = max(p)
        argm = [i for i in range(k) if p[i] == m]
        vals = [(el1(q, p), q) for q in all_q(k, 8)]
        best = min(v for v, _ in vals)
        minimizers = [q for v, q in vals if v == best]
        vertex = [[F(1) if i == j else F(0) for i in range(k)] for j in argm]
        if len(argm) == 1:
            ok2 &= minimizers == vertex  # unique minimizer = the argmax vertex
            if m < 1:  # truthful forecast strictly worse than the vertex
                ok2 &= el1(p, p) > el1(vertex[0], p)
        else:
            ok2 &= all(v in minimizers for v in vertex)
        # Brier: truthful forecast is the unique minimizer whenever p is on the grid
        bvals = [(ebrier(q, p), q) for q in all_q(k, 10)]
        bbest = min(v for v, _ in bvals)
        ok2 &= [q for v, q in bvals if v == bbest] == [p]
        n3 += 1
    print("argmin over rational simplex grid: L1 -> argmax vertex (unique max), Brier -> p:", "PASS" if ok2 else "FAIL")
    # claimed-false statement: L1 is proper (truthful minimizes) -- must fail on a concrete law
    p = [F(1, 2), F(3, 10), F(1, 5)]
    claimed_false = el1(p, p) <= el1([F(1), F(0), F(0)], p)
    print("claimed-false 'truthful minimizes single-label L1' on p=(1/2,3/10,1/5):",
          "correctly FALSE" if not claimed_false else "UNEXPECTEDLY TRUE",
          f"E L1(p)={el1(p, p)}, E L1(vertex)={el1([F(1), F(0), F(0)], p)}")
    allok = ok and ok2 and not claimed_false
    print("ALL", "PASS" if allok else "FAIL")
    sys.exit(0 if allok else 1)


if __name__ == "__main__":
    main()
