"""Experiment 83 amendment 12-01-2026: a same-side witness for entropy correlation = 1 with q != p.

The A7 check in numeric_checks.py builds q = inv_hb(h) with q in (0, 1/2] for every item, so every item whose
human probability p exceeds 1/2 is also label-swapped; the reported gap max|q - p| = 0.88 mixes that swap with the
non-identification we want to show. Here q is put on the SAME side of 1/2 as p, so no label is swapped.

Usage: python3 -I a7_same_side_witness_01Dec2026.py   (prints PASS/FAIL per claim; exits nonzero on any FAIL)
Deterministic: seeds SeedSequence([20261201, 83, 101 + s]) for s in 0..19; bisection with 200 steps.
"""
import sys
import numpy as np

SEED, TOL = 20261201, 1e-9
res = []


def report(name, ok, detail=""):
    res.append(bool(ok))
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  [{detail}]" if detail else ""))


def hb(p):
    p = np.asarray(p, float)
    with np.errstate(divide="ignore", invalid="ignore"):
        a = np.where(p > 0, -p * np.log(p), 0.0)
        b = np.where(p < 1, -(1 - p) * np.log(1 - p), 0.0)
    return a + b


def pearson(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    return float(((x - x.mean()) * (y - y.mean())).mean() / (x.std() * y.std()))


def inv_hb(h):  # q in (0, 1/2] with hb(q) = h, bisection
    lo, hi = np.zeros_like(h), np.full_like(h, 0.5)
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = np.where(hb(mid) < h, mid, lo), np.where(hb(mid) < h, hi, mid)
    return (lo + hi) / 2


orig_gaps, same_gaps, shares = [], [], []
ok_ec, ok_side = True, True
for s in range(20):
    rng = np.random.default_rng(np.random.SeedSequence([SEED, 83, 101 + s]))
    p = rng.uniform(0.05, 0.95, 50)
    hq = 0.1 + 0.5 * hb(p)                       # positive affine image of the human entropies, inside (0, log 2)
    qa = inv_hb(hq)                              # the original construction: always <= 1/2
    qs = np.where(p > 0.5, 1 - qa, qa)           # same side of 1/2 as p
    ok_ec &= abs(pearson(hb(p), hb(qa)) - 1) < TOL and abs(pearson(hb(p), hb(qs)) - 1) < TOL
    ok_side &= bool(np.all((qs > 0.5) == (p > 0.5)))
    orig_gaps.append(float(np.max(np.abs(qa - p))))
    same_gaps.append(float(np.max(np.abs(qs - p))))
    shares.append(float(np.mean(p > 0.5)))

report("EC = 1 for both constructions on all 20 seeds", ok_ec)
report("same-side q is on the same side of 1/2 as p for every item (no label swapped)", ok_side)
report("same-side gap max|q-p| > 0.1 on every seed (non-identification without any permutation)", min(same_gaps) > 0.1,
       f"min {min(same_gaps):.3f}, max {max(same_gaps):.3f}")
report("original construction's gap is larger because it also swaps labels",
       all(o > s_ for o, s_ in zip(orig_gaps, same_gaps)),
       f"original {min(orig_gaps):.3f} to {max(orig_gaps):.3f}; share of items with p > 1/2: {min(shares):.2f} to {max(shares):.2f}")

# Counterexample to 'a binary forecast and its swap 1-q both score 1' for a NON-truthful forecast q.
p = np.array([0.5, 0.9, 0.7]); q = np.array([0.5, 0.6, 0.9])
e1, e2 = pearson(hb(p), hb(q)), pearson(hb(p), hb(1 - q))
report("non-truthful q and its swap 1-q score the SAME entropy correlation, and that score is not 1",
       abs(e1 - e2) < 1e-12 and abs(e1 - 1) > 0.5, f"EC(p,q) = EC(p,1-q) = {e1:.4f}")
# The Lean theorem covers the truthful forecast: p and 1-p both score 1 when the human entropies are not constant.
report("truthful p and its swap 1-p both score 1 (the Lean-checked statement)",
       abs(pearson(hb(p), hb(p)) - 1) < 1e-12 and abs(pearson(hb(p), hb(1 - p)) - 1) < 1e-12)
print("ALL PASS" if all(res) else "SOME FAIL")
sys.exit(0 if all(res) else 1)
