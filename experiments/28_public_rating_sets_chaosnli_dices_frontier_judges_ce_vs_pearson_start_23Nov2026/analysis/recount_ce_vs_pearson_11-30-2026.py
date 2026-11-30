"""Recount CE-fit vs Pearson-fit wins per metric and the correlation gap, from saved Exp 28 outputs (CPU, no model calls).
Usage: python3 recount_ce_vs_pearson_11-30-2026.py ../results"""
import csv, sys, collections, statistics as st
res = sys.argv[1]
cells = collections.defaultdict(dict)
for r in csv.DictReader(open(f"{res}/scores_absolute.csv")):
    cells[(r["dataset"], r["judge"], r["d"], int(r["B"]))][r["method"]] = r
print("comparisons:", len(cells))
for m in ("rps", "ce", "tvd"):
    w = sum(float(c["ce"][m]) < float(c["pearson"][m]) for c in cells.values())
    print(f"CE-fit lower held-out {m}: {w} of {len(cells)}")
for B in sorted({k[3] for k in cells}):
    cs = [c for k, c in cells.items() if k[3] == B]
    print("B =", B, len(cs), {m: sum(float(c["ce"][m]) < float(c["pearson"][m]) for c in cs) for m in ("rps", "ce", "tvd")})
k = {(r["dataset"], r["judge"], r["d"], r["B"], r["method"]): r for r in csv.DictReader(open(f"{res}/correlations.csv"))}
ds, dp = [], []
for key, r in k.items():
    if key[4] == "ce" and key[:4] + ("pearson",) in k:
        p = k[key[:4] + ("pearson",)]
        ds.append(abs(float(r["spearman_expected_vs_human_mean"]) - float(p["spearman_expected_vs_human_mean"])))
        dp.append(abs(float(r["pearson_expected_vs_human_mean"]) - float(p["pearson_expected_vs_human_mean"])))
print(f"|CE-fit minus Pearson-fit| Spearman: median {st.median(ds):.4f} max {max(ds):.4f}; identical in {sum(x < 1e-9 for x in ds)} of {len(ds)}")
print(f"|CE-fit minus Pearson-fit| Pearson: median {st.median(dp):.4f} max {max(dp):.4f}")
