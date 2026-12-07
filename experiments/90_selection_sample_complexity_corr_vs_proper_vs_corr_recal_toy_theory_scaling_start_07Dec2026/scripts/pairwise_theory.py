#!/usr/bin/env python3
"""Experiment 90 H4: pairwise finite-sample theory check on real data (raw proper-score ruler, one rating per labeled item).

Full data, labeled items drawn uniformly WITH replacement, one rating drawn from the item's ratings, 4,000 draws per N.
For each judge pair (a better than b on the full-data T_raw): empirical wrong-order rate (mean of D over the sample <= 0, D = loss_b - loss_a)
against the Hoeffding bound exp(-2 N Delta^2 / w^2) (w = range of D over the support) and the normal approximation Phi(-sqrt(N) Delta / sigma).
Writes results/pairwise_theory.json and results/pairwise_theory.csv.
"""
from __future__ import annotations

import csv
import json
import math
import os
import sys
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402
from scipy import stats  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import data90 as D  # noqa: E402
import lib90 as L  # noqa: E402

OUT = HERE.parent / "results"
DRAWS = 4000
BATCH = 250


def main():
    data, _ = D.load_all()
    summary, rows = {}, []
    for si, name in enumerate(D.SETS):
        d = data[name]
        sr = L.label_scores(d["P"], d["rule"])  # [n, J, K]
        n, J, K = sr.shape
        h = d["counts"] / d["counts"].sum(1, keepdims=True)
        T = np.einsum("ijk,ik->j", sr, h) / n
        # sampling distribution of one labeled unit: item uniform, label ~ h_i
        w_unit = h / n  # [n, K]
        rng = np.random.default_rng(np.random.SeedSequence([L.SEED, 90, si, 7]))
        pairs = [(a, b) for a in range(J) for b in range(J) if T[b] - T[a] > 1e-12]
        A = np.array([p[0] for p in pairs])
        B = np.array([p[1] for p in pairs])
        Dl = sr[:, B, :] - sr[:, A, :]  # [n, pairs, K]
        Delta = T[B] - T[A]
        sig = np.sqrt(np.einsum("ik,ipk->p", w_unit, Dl ** 2) - Delta ** 2)
        sup = h > 0
        w = np.array([Dl[:, p, :][sup].max() - Dl[:, p, :][sup].min() for p in range(len(pairs))])
        cdf = np.cumsum(h, 1)
        err_norm, viol, cells = [], 0, 0
        for N in L.N_GRID:
            wrong = np.zeros(len(pairs))
            for b0 in range(0, DRAWS, BATCH):
                bs = min(BATCH, DRAWS - b0)
                it = rng.integers(0, n, (bs, N))
                u = rng.random((bs, N))
                y = (u[..., None] > cdf[it]).sum(-1).clip(max=K - 1)
                S = sr[it, :, y].mean(1)  # [bs, J]
                wrong += ((S[:, B] - S[:, A]) <= 0).sum(0)
            wrong /= DRAWS
            hoef = np.exp(-2 * N * Delta ** 2 / w ** 2)
            norm = stats.norm.cdf(-math.sqrt(N) * Delta / sig)
            se = np.sqrt(np.maximum(hoef * (1 - hoef), 1e-12) / DRAWS)
            v = wrong > hoef + 3 * se
            viol += int(v.sum())
            cells += len(pairs)
            err_norm.append(np.abs(wrong - norm))
            for p in range(len(pairs)):
                rows.append(dict(set=name, N=N, better=d["judges"][A[p]], worse=d["judges"][B[p]], Delta=float(Delta[p]), sigma=float(sig[p]),
                                 w=float(w[p]), wrong_mc=float(wrong[p]), normal=float(norm[p]), hoeffding=float(hoef[p])))
        e = np.concatenate(err_norm)
        summary[name] = dict(pairs=len(pairs), cells=cells, hoeffding_violations=viol, normal_mae=float(e.mean()), normal_max_abs=float(e.max()),
                             H4a=viol == 0, H4b=bool(e.mean() <= 0.05))
        print(name, summary[name])
    OUT.mkdir(exist_ok=True)
    (OUT / "pairwise_theory.json").write_text(json.dumps(dict(draws=DRAWS, summary=summary), indent=1))
    with open(OUT / "pairwise_theory.csv", "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0]))
        wr.writeheader()
        for r in rows:
            wr.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in r.items()})


if __name__ == "__main__":
    main()
