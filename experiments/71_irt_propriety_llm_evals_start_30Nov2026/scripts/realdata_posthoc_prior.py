"""Experiment 71, POST HOC sensitivity (not pre-registered; written after the part-2 results were seen).

In the pre-registered real-data run, validation log loss rose steeply with k (65 models give each item
only ~45 training cells), so the standard-normal-prior MIRT baseline may be handicapped by overfitting.
Here the prior precision lam in {1, 3, 10, 30} is also chosen on validation cells, for the 2PL and for
MIRT-k (k in {1, 2, 3, 4, 6, 8}), with the same data, split and test cells as realdata.py.
Usage: python realdata_posthoc_prior.py --parquet /path/to/WILD/data.parquet [--out ../results/real_posthoc]
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse  # noqa: E402
import csv  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
from multiprocessing import Pool  # noqa: E402

import numpy as np  # noqa: E402

sys.path.insert(0, os.path.dirname(__file__))
from irt_core import fit, holm, item_cluster_boot, logloss_cells, split_cells, brier_cells  # noqa: E402
from realdata import BASE, KGRID, build_matrices  # noqa: E402

LAMS = [1.0, 3.0, 10.0, 30.0]


def run(args):
    name, Y, mi = args
    obs = ~np.isnan(Y)
    Yf = np.where(obs, Y, 0.0)
    I, J = Y.shape
    rng = np.random.default_rng(np.random.SeedSequence([BASE, 71, 3, mi]))  # same split as realdata.py
    tr, va, te = split_cells(I, J, (0.7, 0.1), seed=int(rng.integers(2**31)), observed=obs)
    vl = lambda m: float((logloss_cells(m["q"], Yf) * va).sum() / va.sum())
    grid = {}
    for lam in LAMS:
        for k in KGRID:
            m = fit(Yf, tr, "2pl", seed=0, prior=lam) if k == 1 else fit(Yf, tr, "mirt", k=k, seed=0, prior=lam)
            grid[(k, lam)] = (vl(m), m)
    two = min(((v[0], lam) for (k, lam), v in grid.items() if k == 1))
    best = min(((v[0], k, lam) for (k, lam), v in grid.items()))
    m2, mm = grid[(1, two[1])][1], grid[(best[1], best[2])][1]
    t = te.astype(bool)
    yt = Yf[t]
    items = np.nonzero(t)[1]
    l2, lm = logloss_cells(m2["q"][t], yt), logloss_cells(mm["q"][t], yt)
    b2, bm = brier_cells(m2["q"][t], yt), brier_cells(mm["q"][t], yt)
    d = item_cluster_boot(l2 - lm, items, J, 1000, seed=BASE + mi)
    db = item_cluster_boot(b2 - bm, items, J, 1000, seed=BASE + mi)
    return {"matrix": name, "lam_2pl": two[1], "k_mirt": best[1], "lam_mirt": best[2],
            "test_ll_2pl": float(l2.mean()), "test_ll_mirt": float(lm.mean()),
            "d_ll": d[0], "d_ll_lo": d[1], "d_ll_hi": d[2], "p": d[3],
            "d_brier": db[0], "d_brier_lo": db[1], "d_brier_hi": db[2],
            "vloss": {f"{k}|{lam}": v[0] for (k, lam), v in grid.items()}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--parquet", required=True)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "..", "results", "real_posthoc"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    mats, _ = build_matrices(a.parquet)
    names = sorted(mats)
    jobs = sorted([(n, mats[n][0], i) for i, n in enumerate(names)], key=lambda t: -t[1].size)
    with Pool(8) as p:
        rows = p.map(run, jobs, chunksize=1)
    rows.sort(key=lambda r: r["matrix"])
    adj = holm([r["p"] for r in rows])
    for r, h in zip(rows, adj):
        r["holm_p"] = float(h)
    with open(os.path.join(a.out, "real_posthoc_vloss.json"), "w") as f:
        json.dump({r["matrix"]: r.pop("vloss") for r in rows}, f, indent=1, sort_keys=True)
    with open(os.path.join(a.out, "real_posthoc_prior.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.10g}" if isinstance(v, float) else v) for k, v in r.items()})
    for r in rows:
        print(r["matrix"], r["lam_2pl"], r["k_mirt"], r["lam_mirt"], round(r["d_ll"], 4),
              round(r["d_ll_lo"], 4), round(r["d_ll_hi"], 4), round(r["holm_p"], 3))


if __name__ == "__main__":
    main()
