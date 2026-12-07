"""Experiment 87: apply the pre-registered decision rules (PROTOCOL.md Section 5) to results/contrasts.csv. Usage: python3 hypotheses87.py RESULTS_DIR"""
import csv, json, sys, collections
from pathlib import Path
res = Path(sys.argv[1])
rows = [r for r in csv.DictReader(open(res / "contrasts.csv")) if r["metric"] == "rps"]
V = collections.defaultdict(lambda: collections.Counter())   # (comparator, N) -> verdict counts over cells
for r in rows:
    V[(r["comparator"], int(r["N"]))][r["verdict"]] += 1
def frac(comp, N, v):
    c = V[(comp, N)]; n = sum(c.values()); return c[v], n
out = {"counts": {f"{c}|N={n}": dict(v) for (c, n), v in sorted(V.items())}}
a, n = frac("pearson", 16, "ce_better"); b, _ = frac("pearson", 16, "comparator_better")
out["H87-1"] = {"rule": "N=16: CE better than raw Pearson (simultaneous lower > 0) in >= 70% of cells and Pearson better in <= 10%", "ce_better": a, "pearson_better": b, "cells": n, "holds": bool(a >= 0.7 * n and b <= 0.1 * n)}
a, n = frac("pcal", 16, "ce_better")
out["H87-2"] = {"rule": "N=16: CE better than Pearson-then-calibrate in >= 50% of cells", "ce_better": a, "cells": n, "holds": bool(a >= 0.5 * n)}
a, n = frac("pearson", 256, "ce_better")
out["H87-4"] = {"rule": "N=256: CE better than raw Pearson in >= 70% of feasible cells", "ce_better": a, "cells": n, "holds": bool(a >= 0.7 * n)}
grid = sorted({N for (c, N) in V if c == "pcal"})
sup = all(frac("pcal", N, "ce_better")[0] >= 0.7 * frac("pcal", N, "ce_better")[1] for N in grid if N <= 256)
pb, n256 = frac("pcal", 256, "comparator_better")
verdict = "SUPPORTED" if sup else ("REFUTED" if pb >= 0.3 * n256 else "MIXED")
out["claim_C"] = {"rule": "SUPPORTED: CE better than Pearson-then-calibrate in >= 70% of feasible cells at every N <= 256; REFUTED: Pearson-then-calibrate better in >= 30% of feasible cells at N=256; else MIXED",
                  "per_budget_ce_better_vs_pcal": {N: frac("pcal", N, "ce_better") for N in grid}, "per_budget_pcal_better": {N: frac("pcal", N, "comparator_better") for N in grid}, "verdict": verdict}
json.dump(out, open(res / "hypotheses.json", "w"), indent=1)
print(json.dumps(out, indent=1))
