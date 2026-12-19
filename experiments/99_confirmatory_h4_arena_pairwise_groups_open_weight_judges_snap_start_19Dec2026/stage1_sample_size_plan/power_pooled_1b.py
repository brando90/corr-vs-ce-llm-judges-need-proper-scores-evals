#!/usr/bin/env python3
"""Exp 99 stage 1b (12-19-2026): normal-approximation power of the POOLED design (4,800 analysis groups, one Holm family of two, raw p <= 0.025 for the weaker test)
for the two Exp 98 MT-Bench cells, under assumptions about how much information an Arena group carries relative to an MT-Bench group (r).
Planning only; Exp 98's SEs came from 64 groups, so SE_new = SE_98 / sqrt(r * 4800 / 64). Output: power_pooled_1b.json. CPU, no data.  Run: python3 power_pooled_1b.py"""
import json
from math import erf, sqrt
phi = lambda z: 0.5 * (1 + erf(z / sqrt(2)))
cells = {"MT-Bench vs Pearson": (1.74, 2.08), "MT-Bench vs Spearman": (2.53, 2.74)}
z_crit = 2.2414   # two-sided raw p <= 0.025
out = {}
for name, (eff, se) in cells.items():
    for r in (1.0, 0.2, 0.05):
        for frac in (1.0, 0.75, 0.5, 0.25):
            se_new = se / sqrt(r * 4800 / 64)
            z = frac * eff / se_new
            out[f"{name} | r={r} | effect x{frac}"] = dict(effect=round(frac * eff, 3), se_new=round(se_new, 3), power=round(phi(z - z_crit) + phi(-z - z_crit), 3))
json.dump(out, open("power_pooled_1b.json", "w"), indent=1)
for k, v in out.items():
    print(f"{k:55s} effect {v['effect']:6.2f}  SE {v['se_new']:5.2f}  power {v['power']:.2f}")
