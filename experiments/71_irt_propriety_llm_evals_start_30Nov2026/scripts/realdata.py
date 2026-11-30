"""Experiment 71, part 2: IRT families on the public WILD LLM response matrix (65 models, 27 benchmarks).

Usage: python realdata.py --parquet /path/to/WILD/data.parquet [--out ../results/real]
Raw data are not committed; the SHA-256 of the parquet is written to the output.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse  # noqa: E402
import csv  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
from multiprocessing import Pool  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, os.path.dirname(__file__))
from irt_core import (brier_cells, ece, fit, holm, item_cluster_boot, logloss_cells,  # noqa: E402
                      rank_ruler, split_cells)

BASE = 20261130
KGRID = [1, 2, 3, 4, 6, 8]
CAP = 2000
POOL_PER = 150
MIN_ITEMS = 250


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def build_matrices(parquet):
    df = pd.read_parquet(parquet, columns=["model", "task", "item_id", "score"])
    df["key"] = df["task"] + "::" + df["item_id"]
    cell = df.groupby(["model", "key"], sort=True)["score"].agg(["mean", "size"]).reset_index()
    ndup = int((cell["size"] > 1).sum())
    cell["task"] = cell["key"].str.split("::").str[0]
    models = sorted(cell["model"].unique())
    tasks = sorted(cell["task"].unique())
    keep_tasks = [t for t in tasks if cell.loc[cell.task == t, "key"].nunique() >= MIN_ITEMS]
    mats = {}
    pool_keys = []
    for ti, t in enumerate(keep_tasks):
        keys = np.array(sorted(cell.loc[cell.task == t, "key"].unique()))
        rng = np.random.default_rng(np.random.SeedSequence([BASE, 71, 2, ti]))
        sel = keys if len(keys) <= CAP else np.sort(rng.choice(keys, CAP, replace=False))
        mats[t] = sel
        pool_keys.extend(np.sort(rng.choice(keys, POOL_PER, replace=False)).tolist())
    mats["pooled"] = np.array(pool_keys)
    out = {}
    piv = cell.pivot(index="model", columns="key", values="mean").reindex(index=models)
    for name, keys in mats.items():
        sub = piv.reindex(columns=keys)
        Y = sub.to_numpy(float)
        out[name] = (Y, list(keys))
    meta = {"n_models": len(models), "tasks_all": tasks, "tasks_kept": keep_tasks, "duplicate_cells": ndup,
            "models": models}
    return out, meta


def run_matrix(args):
    name, Y, mi = args
    obs = ~np.isnan(Y)
    Yf = np.where(obs, Y, 0.0)
    I, J = Y.shape
    rng = np.random.default_rng(np.random.SeedSequence([BASE, 71, 3, mi]))
    tr, va, te = split_cells(I, J, (0.7, 0.1), seed=int(rng.integers(2**31)), observed=obs)
    fits = {"1pl": fit(Yf, tr, "1pl", seed=0)}
    mirt = {k: (fit(Yf, tr, "2pl", seed=0) if k == 1 else fit(Yf, tr, "mirt", k=k, seed=0)) for k in KGRID}
    fits["2pl"] = mirt[1]
    vloss = {k: float((logloss_cells(m["q"], Yf) * va).sum() / va.sum()) for k, m in mirt.items()}
    kbest = min(vloss, key=vloss.get)
    fits["mirt"] = mirt[kbest]
    acc = np.nanmean(Y, axis=1)
    base_rate = float((Yf * tr).sum() / tr.sum())
    tmask = te.astype(bool)
    yt = Yf[tmask]
    items = np.nonzero(tmask)[1]
    rows, cells = [], {}
    q_base = np.full(yt.shape, base_rate)
    base_ll, base_br = float(logloss_cells(q_base, yt).mean()), float(brier_cells(q_base, yt).mean())
    for fam, m in fits.items():
        qt = m["q"][tmask]
        ll, br = logloss_cells(qt, yt), brier_cells(qt, yt)
        cells[fam] = (ll, br)
        r = {"matrix": name, "I": I, "J": J, "n_test": int(tmask.sum()), "family": fam, "k": int(m["k"]),
             "test_logloss": float(ll.mean()), "test_brier": float(br.mean()), "ece": float(ece(qt, yt)),
             "logloss_skill": 1 - float(ll.mean()) / base_ll, "brier_skill": 1 - float(br.mean()) / base_br,
             "converged": m["converged"]}
        r["spearman_predacc"], r["kendall_predacc"] = rank_ruler(m["q"].mean(1), acc)
        if fam in ("1pl", "2pl"):
            r["spearman_theta"], r["kendall_theta"] = rank_ruler(m["theta"][:, 0], acc)
        else:
            r["spearman_theta"] = r["kendall_theta"] = float("nan")
        rows.append(r)
    boot = []
    for a, b in [("2pl", "mirt"), ("1pl", "mirt"), ("1pl", "2pl")]:
        for mi_, metric in enumerate(["logloss", "brier"]):
            m_, lo, hi, p = item_cluster_boot(cells[a][mi_] - cells[b][mi_], items, J, 1000, seed=BASE + mi)
            boot.append({"matrix": name, "contrast": f"{a}-{b}", "metric": metric, "mean": m_, "lo": lo,
                         "hi": hi, "p": p})
    return rows, boot, {"matrix": name, "vloss": vloss, "kbest": kbest, "missing_cells": int((~obs).sum())}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--parquet", required=True)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "..", "results", "real"))
    ap.add_argument("--procs", type=int, default=8)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    mats, meta = build_matrices(a.parquet)
    meta["sha256"] = sha256(a.parquet)
    names = sorted(mats)
    jobs = [(n, mats[n][0], i) for i, n in enumerate(names)]
    jobs.sort(key=lambda t: -t[1].size)
    with Pool(a.procs) as pool:
        out = pool.map(run_matrix, jobs, chunksize=1)
    rows = sorted([r for o in out for r in o[0]], key=lambda r: (r["matrix"], r["family"]))
    boot = sorted([b for o in out for b in o[1]], key=lambda r: (r["matrix"], r["contrast"], r["metric"]))
    prim = [b for b in boot if b["contrast"] == "2pl-mirt" and b["metric"] == "logloss"]
    adj = holm([b["p"] for b in prim])
    for b, h in zip(prim, adj):
        b["holm_p"] = float(h)
    for b in boot:
        b.setdefault("holm_p", float("nan"))
    for fn, data in [("real_rows.csv", rows), ("real_boot.csv", boot)]:
        with open(os.path.join(a.out, fn), "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(data[0].keys()))
            w.writeheader()
            for r in data:
                w.writerow({k: (f"{v:.10g}" if isinstance(v, float) else v) for k, v in r.items()})
    meta["kselect"] = sorted([o[2] for o in out], key=lambda r: r["matrix"])
    meta["shapes"] = {n: list(mats[n][0].shape) for n in names}
    with open(os.path.join(a.out, "real_meta.json"), "w") as f:
        json.dump(meta, f, indent=1, sort_keys=True, default=float)
    print("matrices", len(names))


if __name__ == "__main__":
    main()
