#!/usr/bin/env python3
"""Experiment 90 N x k sweep (PROTOCOL.md Sections 1, 4). Writes results/sweep_reps.npz and results/sweep_meta.json.

Usage: python scripts/run_sweep.py [--workers 6] [--reps 200] [--draws 25] [--sets a,b]
"""
from __future__ import annotations

import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import data90 as D  # noqa: E402
import lib90 as L  # noqa: E402

OUT = HERE.parent / "results"
_DATA = None
DRAWS = 25


def _init():
    global _DATA
    if _DATA is None:
        data, _ = D.load_all()
        for d in data.values():
            d["sr"] = L.label_scores(d["P"], d["rule"])
            d["sce"] = L.label_scores(d["P"], "ce")
            d["e"] = d["P"] @ np.arange(d["K"])
            d["_ord_cache"] = L.fit_ordinal
            d["gid"] = np.unique(np.array(d["groups"]), return_inverse=True)[1]
        _DATA = data
    return _DATA


def cells(name):
    ks = L.K_GRID.get(name, L.K_GRID["default"])
    return [(N, k) for N in L.N_GRID for k in ks]


def one_rep(args):
    name, kind, rep = args
    d = _init()[name]
    si = D.SETS.index(name)
    rng = np.random.default_rng(np.random.SeedSequence([L.SEED, 90, si, rep, 0 if kind == "point" else 1]))
    gid = d["gid"]
    ng = gid.max() + 1
    members = [np.flatnonzero(gid == g) for g in range(ng)]
    if kind == "boot":
        drawn = rng.integers(0, ng, ng)
    else:
        drawn = np.arange(ng)
    distinct = np.unique(drawn)
    perm = rng.permutation(len(distinct))
    pool_g = set(distinct[perm[: len(distinct) // 2]].tolist())
    pool, truth, tg = [], [], []
    for g in drawn:
        if g in pool_g:
            pool.extend(members[g])
        else:
            truth.extend(members[g])
            tg.extend([g] * len(members[g]))
    pool, truth, tg = np.array(pool), np.array(truth), np.array(tg)
    raw, cal, base = L.targets(d, truth, tg, rng, ordinal=(name == "veribench_rv1"))
    T = {"raw": raw, "cal": cal}
    orc = {t: int(np.argmin(T[t])) for t in L.TARGETS}
    cl = cells(name)
    # metrics: [cell, ruler, target, (regret, wrong, regret>1)]
    out = np.zeros((len(cl), len(L.RULERS), len(L.TARGETS), 3))
    n_used = np.zeros(len(cl), int)
    for c, (N, k) in enumerate(cl):
        n = min(N, len(pool))
        n_used[c] = n
        acc = np.zeros((len(L.RULERS), len(L.TARGETS), 3))
        for _ in range(DRAWS):
            Li = rng.choice(pool, size=n, replace=False)
            Pc, S, SCE = L.rulers(d["sr"], d["sce"], d["e"], d["ratings"], Li, k, rng)
            picks = (L.pick(Pc, rng, True), L.pick(S, rng, False), L.pick(SCE, rng, False))
            for a, pj in enumerate(picks):
                for b, t in enumerate(L.TARGETS):
                    reg = 100.0 * (T[t][pj] - T[t][orc[t]]) / base
                    acc[a, b] += (reg, float(pj != orc[t]), float(reg > 1.0))
        out[c] = acc / DRAWS
    return dict(name=name, kind=kind, rep=rep, out=out, n_used=n_used, n_pool=len(pool), n_truth=len(truth), base=base,
                T_raw=raw, T_cal=cal, oracle_raw=orc["raw"], oracle_cal=orc["cal"])


def main():
    global DRAWS
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--reps", type=int, default=200)
    ap.add_argument("--draws", type=int, default=25)
    ap.add_argument("--sets", default=",".join(D.SETS))
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    DRAWS = a.draws
    sets = a.sets.split(",")
    tasks = [(s, kind, r) for s in sets for kind in ("point", "boot") for r in range(a.reps)]
    t0 = time.time()
    with Pool(a.workers, initializer=_set_draws, initargs=(a.draws,)) as pool:
        res = pool.map(one_rep, tasks, chunksize=1)
    OUT.mkdir(exist_ok=True)
    arrays, meta = {}, {"reps": a.reps, "draws": a.draws, "seconds": round(time.time() - t0, 1), "sets": {}}
    data, sha = D.load_all()
    meta["bundle_sha256"] = sha
    meta["rv1_sha256"] = D.RV1_SHA
    meta["certjudge_rev"] = D.CERTJUDGE_REV
    for s in sets:
        for kind in ("point", "boot"):
            rr = sorted([r for r in res if r["name"] == s and r["kind"] == kind], key=lambda r: r["rep"])
            arrays[f"{s}__{kind}__out"] = np.stack([r["out"] for r in rr])
            arrays[f"{s}__{kind}__n_used"] = np.stack([r["n_used"] for r in rr])
            arrays[f"{s}__{kind}__T_raw"] = np.stack([r["T_raw"] for r in rr])
            arrays[f"{s}__{kind}__T_cal"] = np.stack([r["T_cal"] for r in rr])
            arrays[f"{s}__{kind}__base"] = np.array([r["base"] for r in rr])
            arrays[f"{s}__{kind}__oracle"] = np.array([[r["oracle_raw"], r["oracle_cal"]] for r in rr])
            arrays[f"{s}__{kind}__npool"] = np.array([[r["n_pool"], r["n_truth"]] for r in rr])
        meta["sets"][s] = dict(cells=cells(s), judges=data[s]["judges"], K=data[s]["K"], rule=data[s]["rule"], items=len(data[s]["ids"]),
                               groups=len(set(data[s]["groups"])))
    np.savez_compressed(OUT / f"sweep_reps{a.tag}.npz", **arrays)
    (OUT / f"sweep_meta{a.tag}.json").write_text(json.dumps(meta, indent=1))
    print("done", meta["seconds"], "s")


def _set_draws(n):
    global DRAWS
    DRAWS = n


if __name__ == "__main__":
    main()
