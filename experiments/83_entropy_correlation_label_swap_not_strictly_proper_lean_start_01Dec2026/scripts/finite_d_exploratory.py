"""Experiment 83, exploratory (numerics only, synthetic laws): with d human labels per item, EC is computed
against plug-in entropies H(p_hat_i). Does the truthful forecast maximize the *expected* EC?

Synthetic check, not human data. Fixed seed; Monte Carlo with common random numbers across forecasts.
Usage: python finite_d_exploratory.py
"""
from __future__ import annotations

import numpy as np

SEED = 20261201
R = 20000  # Monte Carlo replicates of the human labels
N_ITEMS = 30


def hb(p):
    p = np.clip(np.asarray(p, float), 0, 1)
    with np.errstate(divide="ignore", invalid="ignore"):
        a = np.where(p > 0, -p * np.log(p), 0.0)
        b = np.where(p < 1, -(1 - p) * np.log(1 - p), 0.0)
    return a + b


def inv_hb(h):
    h = np.clip(h, 0, np.log(2))
    lo, hi = np.zeros_like(h), np.full_like(h, 0.5)
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = np.where(hb(mid) < h, mid, lo), np.where(hb(mid) < h, hi, mid)
    return (lo + hi) / 2


def rowwise_pearson(X, y):
    """X: [R, n] reference entropies per replicate; y: [n] forecast entropies. Pearson per row (nan if constant)."""
    Xc = X - X.mean(1, keepdims=True)
    yc = y - y.mean()
    num = (Xc * yc).sum(1)
    den = np.sqrt((Xc ** 2).sum(1) * (yc ** 2).sum())
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(den > 0, num / den, np.nan)


rng = np.random.default_rng(np.random.SeedSequence([SEED, 83, 2]))
p = rng.beta(0.7, 0.7, N_ITEMS)
print(f"synthetic law: {N_ITEMS} items, p_i ~ Beta(0.7, 0.7) (seed {SEED}), R = {R} label replicates")
print("d | E[EC] truthful | E[EC] bias-matched H(q_i)=E[H(p_hat_i)] | diff (matched - truthful) +- 2 MC s.e. | E[EC] swapped (=truthful)")
for d in (2, 3, 5, 10, 50):
    k = rng.binomial(d, p, size=(R, N_ITEMS))
    Hhat = hb(k / d)
    # exact E[H(p_hat_i)] by the binomial law
    from math import comb
    EH = np.array([sum(comb(d, j) * pi ** j * (1 - pi) ** (d - j) * hb(j / d) for j in range(d + 1)) for pi in p])
    truth = rowwise_pearson(Hhat, hb(p))
    matched = rowwise_pearson(Hhat, hb(inv_hb(EH)))
    swapped = rowwise_pearson(Hhat, hb(1 - p))
    ok = ~np.isnan(truth) & ~np.isnan(matched)
    diff = matched[ok] - truth[ok]
    print(f"{d:>3} | {np.nanmean(truth):.4f} | {np.nanmean(matched):.4f} | {diff.mean():+.4f} +- {2 * diff.std(ddof=1) / np.sqrt(ok.sum()):.4f} | {np.nanmean(swapped):.4f}  (valid replicates {ok.sum()})")
print("Reading: a positive, significant diff means a non-truthful forecast has higher expected EC at that d,")
print("i.e. EC against plug-in entropies is not even weakly proper there. The swapped column equals the truthful one by A2.")
