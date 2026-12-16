#!/usr/bin/env python3
"""Can every primary split supply n = 100 distinct pool tasks? Mimics rep_task's group bootstrap and pool/test halving on the ANALYSIS half
of the task manifest (task ids and groups only; no ratings, no forecasts). Usage: check_n100_feasibility.py MANIFEST.jsonl.gz OUT.json"""
import gzip, json, sys
import numpy as np
rows = [json.loads(l) for l in gzip.open(sys.argv[1], "rt")]
out = {}
for s in ("helpsteer2", "summeval_consistency", "mtbench_human"):
    g = {}
    for r in rows:
        if r["set"] == s and r["split"] == "analysis":
            g.setdefault(r["group_id"], 0); g[r["group_id"]] += 1
    ug = sorted(g); size = np.array([g[k] for k in ug]); G = len(ug)
    rng = np.random.default_rng(20261298)
    mins = []
    for rep in range(1000):
        draw = rng.integers(0, G, G); uniq = np.unique(draw)
        for sp in range(50):
            perm = uniq[rng.permutation(len(uniq))]; pool = perm[: len(perm) // 2]
            mins.append(int(size[pool].sum()))
    mins = np.array(mins)
    out[s] = dict(analysis_groups=G, analysis_tasks=int(size.sum()), splits_checked=len(mins), min_pool_tasks=int(mins.min()), p01_pool_tasks=float(np.percentile(mins, 1)),
                  median_pool_tasks=float(np.median(mins)), splits_below_100=int((mins < 100).sum()))
json.dump(out, open(sys.argv[2], "w"), indent=2, sort_keys=True); print(json.dumps(out, indent=1))
