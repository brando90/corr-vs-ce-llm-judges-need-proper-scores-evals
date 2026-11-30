"""Experiment 71, part 1: simulations with known truth p*.

Usage: python simulate.py [--reps 20] [--out ../results/sim]
Writes per-fit rows (sim_rows.csv), replicate-0 bootstrap rows (sim_boot.csv) and a summary json.
"""
from __future__ import annotations

import argparse
import os as _os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    _os.environ.setdefault(_v, "1")
import csv
import json
import os
import sys
from multiprocessing import Pool

import numpy as np
from scipy.special import expit

sys.path.insert(0, os.path.dirname(__file__))
from irt_core import (brier_cells, ece, fit, item_cluster_boot, kl_bern, logloss_cells,  # noqa: E402
                      rank_ruler, split_cells)

BASE = 20261130
KGRID = [1, 2, 3, 4, 6, 8]


def gen(scenario, I, J, rng):
    """Return p* (I, J) for a scenario."""
    if scenario == "S1":
        th = rng.normal(0, 1, I); b = rng.normal(0, 1, J)
        return expit(th[:, None] - b[None, :])
    if scenario == "S2":
        th = rng.normal(0, 1, I); a = rng.lognormal(0, 0.3, J); d = rng.normal(0, 1, J)
        return expit(np.outer(th, a) - d[None, :])
    if scenario == "S3":
        S = np.full((3, 3), 0.3) + 0.7 * np.eye(3)
        th = rng.multivariate_normal(np.zeros(3), S, I)
        A = np.abs(rng.normal(0, 0.15, (J, 3)))
        main = rng.integers(0, 3, J)
        A[np.arange(J), main] = rng.lognormal(0.3, 0.3, J)
        d = rng.normal(0, 1, J)
        return expit(th @ A.T - d[None, :])
    if scenario == "S4":
        th = rng.normal(0, 1, I); b = rng.normal(0, 1, J)
        c = rng.integers(0, 40, J); g = rng.normal(0, 1, (I, 40))
        return expit(th[:, None] - b[None, :] + g[:, c])
    if scenario == "S5":
        th = rng.normal(0, 1, I); a = rng.lognormal(0, 0.3, J); b = rng.normal(0, 1, J)
        return 0.25 + (1 - 0.25 - 0.05) * expit(a[None, :] * (th[:, None] - b[None, :]))
    if scenario in ("S6", "S6sparse"):
        fam = rng.integers(0, 4, I)
        fam_mu = rng.normal(0, 0.8, (4, 3))
        S = np.full((3, 3), 0.3) + 0.7 * np.eye(3)
        th = fam_mu[fam] + rng.multivariate_normal(np.zeros(3), S, I)
        A = np.abs(rng.normal(0, 0.15, (J, 3)))
        main = rng.integers(0, 3, J)
        A[np.arange(J), main] = rng.lognormal(0.3, 0.3, J)
        d = rng.normal(0, 1, J)
        c = rng.integers(0, 30, J); gam = rng.normal(0, 0.7, (I, 30))
        z = th @ A.T - d[None, :] + gam[:, c]
        guess = np.where(rng.random(J) < 0.6, 0.25, 0.0)
        p = guess[None, :] + (1 - guess[None, :] - 0.03) * expit(z)
        contam_models = rng.random(I) < 0.3
        for i in np.where(contam_models)[0]:
            items = rng.random(J) < 0.10
            p[i, items] = 0.98
        return p
    raise ValueError(scenario)


def sizes(s):
    if s in ("S1", "S2"):
        return [(25, 100), (100, 400), (400, 1600)]
    return [(100, 1000)]


def run_one(args):
    scen, I, J, rep = args
    sid = {"S1": 1, "S2": 2, "S3": 3, "S4": 4, "S5": 5, "S6": 6, "S6sparse": 7}[scen]
    rng = np.random.default_rng(np.random.SeedSequence([BASE, 71, sid, I, J, rep]))
    P = gen(scen, I, J, rng)
    Y = (rng.random((I, J)) < P).astype(float)
    fr = (0.1, 0.1) if scen == "S6sparse" else (0.7, 0.1)
    tr, va, te = split_cells(I, J, fr, seed=int(rng.integers(2**31)))
    fits = {"1pl": fit(Y, tr, "1pl", seed=rep)}
    mirt = {}
    for k in KGRID:
        mirt[k] = fit(Y, tr, "2pl", seed=rep) if k == 1 else fit(Y, tr, "mirt", k=k, seed=rep)
    fits["2pl"] = mirt[1]
    vloss = {k: float((logloss_cells(m["q"], Y) * va).sum() / va.sum()) for k, m in mirt.items()}
    kbest = min(vloss, key=vloss.get)
    fits["mirt"] = mirt[kbest]
    fits["oracle"] = {"q": P}
    acc = Y.mean(1)
    tmask = te.astype(bool)
    yt, pt = Y[tmask], P[tmask]
    items = np.nonzero(tmask)[1]
    rows, cells = [], {}
    for name, m in fits.items():
        qt = m["q"][tmask]
        ll, br = logloss_cells(qt, yt), brier_cells(qt, yt)
        cells[name] = (ll, br, kl_bern(pt, qt), (qt - pt) ** 2)
        row = {"scenario": scen, "I": I, "J": J, "rep": rep, "family": name,
               "k": int(m.get("k", 0)) if name != "oracle" else 0,
               "test_logloss": float(ll.mean()), "test_brier": float(br.mean()),
               "excess_logloss": float(kl_bern(pt, qt).mean()), "excess_brier": float(((qt - pt) ** 2).mean()),
               "mean_abs_err": float(np.abs(qt - pt).mean()), "ece": float(ece(qt, yt)),
               "converged": m.get("converged", True)}
        predacc = m["q"].mean(1)
        row["spearman_predacc"], row["kendall_predacc"] = rank_ruler(predacc, acc)
        if name in ("1pl", "2pl"):
            row["spearman_theta"], row["kendall_theta"] = rank_ruler(m["theta"][:, 0], acc)
        else:
            row["spearman_theta"] = row["kendall_theta"] = float("nan")
        # ruler against true expected accuracy as well
        row["spearman_predacc_vs_trueacc"] = rank_ruler(predacc, P.mean(1))[0]
        rows.append(row)
    boot = []
    if rep == 0:
        for a, b in [("1pl", "mirt"), ("2pl", "mirt"), ("1pl", "oracle"), ("2pl", "oracle"), ("mirt", "oracle")]:
            for mi, metric in enumerate(["logloss", "brier"]):
                diff = cells[a][mi] - cells[b][mi]
                m_, lo, hi, p = item_cluster_boot(diff, items, J, 1000, seed=BASE + sid)
                boot.append({"scenario": scen, "I": I, "J": J, "contrast": f"{a}-{b}", "metric": metric,
                             "mean": m_, "lo": lo, "hi": hi, "p": p})
            # excess (vs truth) of a against 0, exact excess per cell
            if b == "oracle":
                for mi, metric in [(2, "excess_logloss"), (3, "excess_brier")]:
                    m_, lo, hi, p = item_cluster_boot(cells[a][mi], items, J, 1000, seed=BASE + sid)
                    boot.append({"scenario": scen, "I": I, "J": J, "contrast": f"{a}-excess", "metric": metric,
                                 "mean": m_, "lo": lo, "hi": hi, "p": p})
    return rows, boot, {"scenario": scen, "I": I, "J": J, "rep": rep, "vloss": vloss, "kbest": kbest}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=20)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "..", "results", "sim"))
    ap.add_argument("--scenarios", default="S1,S2,S3,S4,S5,S6,S6sparse")
    ap.add_argument("--procs", type=int, default=8)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    jobs = [(s, I, J, r) for s in a.scenarios.split(",") for (I, J) in sizes(s) for r in range(a.reps)]
    jobs.sort(key=lambda t: -t[1] * t[2])
    with Pool(a.procs) as pool:
        out = pool.map(run_one, jobs, chunksize=1)
    rows = [r for o in out for r in o[0]]
    boot = [b for o in out for b in o[1]]
    ks = [o[2] for o in out]
    key = lambda r: (r["scenario"], r["I"], r["rep"], r["family"])
    rows.sort(key=key)
    boot.sort(key=lambda r: (r["scenario"], r["I"], r["contrast"], r["metric"]))
    ks.sort(key=lambda r: (r["scenario"], r["I"], r["rep"]))
    for fn, data in [("sim_rows.csv", rows), ("sim_boot.csv", boot)]:
        with open(os.path.join(a.out, fn), "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(data[0].keys()))
            w.writeheader()
            for r in data:
                w.writerow({k: (f"{v:.10g}" if isinstance(v, float) else v) for k, v in r.items()})
    with open(os.path.join(a.out, "sim_kselect.json"), "w") as f:
        json.dump(ks, f, indent=1, sort_keys=True, default=float)
    print("rows", len(rows), "boot", len(boot))


if __name__ == "__main__":
    main()
