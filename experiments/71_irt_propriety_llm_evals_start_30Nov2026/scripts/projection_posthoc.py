"""Experiment 71, POST HOC (not pre-registered; written after the part-1 results were seen).

Separates the misspecification (approximation) gap from estimation error. For a scenario and size,
the population target of IRT maximum likelihood on that design is the KL projection
  q_proj = argmin_{q in family} sum_ij KL(p*_ij || q_ij),
obtained here by fitting the family to the targets p* on every cell (prior weight 1e-8, so essentially
unpenalized). Well-specified: projection gap = 0 and the fitted excess -> 0 with size. Misspecified:
fitted excess -> a positive projection gap. 5 replicates per cell.
Usage: python projection_posthoc.py [--out ../results/projection_posthoc.csv]
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse  # noqa: E402
import csv  # noqa: E402
import sys  # noqa: E402
from multiprocessing import Pool  # noqa: E402

import numpy as np  # noqa: E402

sys.path.insert(0, os.path.dirname(__file__))
from irt_core import fit, kl_bern, split_cells  # noqa: E402
from simulate import BASE, gen  # noqa: E402

SIZES = [(25, 100), (100, 400), (400, 1600)]


def one(args):
    scen, fam, I, J, rep = args
    sid = {"S1": 1, "S2": 2, "S3": 3, "S4": 4, "S5": 5, "S6": 6}[scen]
    rng = np.random.default_rng(np.random.SeedSequence([BASE, 71, 100 + sid, I, J, rep]))
    P = gen(scen, I, J, rng)
    Y = (rng.random((I, J)) < P).astype(float)
    tr, _, te = split_cells(I, J, (0.7, 0.1), seed=int(rng.integers(2**31)))
    m = fit(Y, tr, fam, seed=rep)
    proj = fit(P, np.ones((I, J)), fam, seed=rep, prior=1e-8)
    t = te.astype(bool)
    return {"scenario": scen, "family": fam, "I": I, "J": J, "rep": rep,
            "fitted_excess_logloss": float(kl_bern(P[t], m["q"][t]).mean()),
            "projection_gap_logloss": float(kl_bern(P[t], proj["q"][t]).mean()),
            "fitted_to_projection_kl": float(kl_bern(proj["q"][t], m["q"][t]).mean()),
            "proj_converged": proj["converged"]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "..", "results", "projection_posthoc.csv"))
    a = ap.parse_args()
    jobs = [(s, f, I, J, r) for s, f in [("S1", "1pl"), ("S2", "2pl"), ("S3", "2pl"), ("S4", "2pl"),
                                        ("S5", "2pl"), ("S6", "2pl"), ("S3", "1pl"), ("S6", "1pl")]
            for I, J in SIZES for r in range(5)]
    jobs.sort(key=lambda t: -t[2] * t[3])
    with Pool(8) as p:
        rows = p.map(one, jobs, chunksize=1)
    rows.sort(key=lambda r: (r["scenario"], r["family"], r["I"], r["rep"]))
    with open(a.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.10g}" if isinstance(v, float) else v) for k, v in r.items()})
    import pandas as pd
    df = pd.DataFrame(rows)
    print(df.groupby(["scenario", "family", "I"])[["fitted_excess_logloss", "projection_gap_logloss"]].mean().to_string())


if __name__ == "__main__":
    main()
