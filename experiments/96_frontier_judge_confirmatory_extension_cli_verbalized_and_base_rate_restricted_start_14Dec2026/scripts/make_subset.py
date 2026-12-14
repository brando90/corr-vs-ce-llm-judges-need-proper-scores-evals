#!/usr/bin/env python3
"""Exp 96 subset: 300 items per set from Exp 94 items, numpy default_rng(96), without replacement (PROTOCOL)."""
import json, sys
import numpy as np
items = [json.loads(l) for l in open(sys.argv[1])]
rng = np.random.default_rng(96); out = []
for s in ["humicroedit", "sbic_offensive", "dynasent_r1", "dynasent_r2"]:
    xs = [it for it in items if it["set"] == s]
    idx = rng.choice(len(xs), 300, replace=False)
    out += [xs[i] for i in sorted(idx)]
with open(sys.argv[2], "w") as fh:
    for it in out:
        fh.write(json.dumps(it) + "\n")
print(len(out))
