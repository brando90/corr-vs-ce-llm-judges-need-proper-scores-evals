#!/usr/bin/env python3
"""Exp 93 summary: two-sided Holm (PROTOCOL) on part3_selection.csv, next to Exp 92 Amendment 02 (post hoc) for comparison. Units: skill points (x100)."""
import csv, json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; EXP = HERE.parent
E92 = next(EXP.parent.glob("92_*")) / "results_a02" / "part3_selection.csv"
SETS = ["chaosnli_snli", "chaosnli_mnli", "chaosnli_alphanli", "dices350", "dices990", "mhs_hate", "wiki_toxicity", "popquorn_offensiveness", "md_agreement"]
def holm(p):
    p = np.asarray(p, float); m = len(p); o = np.argsort(p); adj = np.empty(m); run = 0
    for k, j in enumerate(o):
        run = max(run, min(1, (m - k) * p[j])); adj[j] = run
    return adj
def load(f):
    return {(r["set"], int(r["n_grid"])): r for r in csv.DictReader(open(f))}
def table(rows, n, key):
    m = {s: [100 * float(rows[(s, n)][key + x]) for x in ("", "_lo", "_hi")] for s in SETS if (s, n) in rows}
    p2 = [min(1, 2 * min(float(rows[(s, n)][key + "_p_up"]), float(rows[(s, n)][key + "_p_dn"]))) for s in m]
    ph = holm(p2); out = {}
    for i, s in enumerate(m):
        out[s] = dict(diff=m[s][0], lo=m[s][1], hi=m[s][2], p2=p2[i], p_holm=float(ph[i]), sig=bool(ph[i] < 0.05), eq1=bool(m[s][1] >= -1 and m[s][2] <= 1))
    return out
new = load(EXP / "results" / "part3_selection.csv"); old = load(E92)
res = {}
for lab, n, key in (("H4_raw_A_minus_C", 100, "raw_A_minus_C"), ("H4_raw_AP_minus_C", 100, "raw_AP_minus_C"), ("H4_tvd_A_minus_C", 100, "tvd_A_minus_C"),
                    ("H3_cal_A_minus_B", 100, "cal_A_minus_B"), ("H3_cal_AP_minus_B", 100, "cal_AP_minus_B"), ("H5_cal_AP_minus_B_n25", 25, "cal_AP_minus_B")):
    res[lab] = dict(exp93=table(new, n, key), exp92_a02_posthoc=table(old, n, key))
res["fit_fail_share"] = {f"{s}|{n}": float(new[(s, n)]["fit_fail_share"]) for s in SETS for n in (25, 100) if (s, n) in new}
res["fit_fail_share_exp92_a02"] = {f"{s}|{n}": float(old[(s, n)]["fit_fail_share"]) for s in SETS for n in (25, 100) if (s, n) in old}
(EXP / "results" / "summary_two_sided_holm.json").write_text(json.dumps(res, indent=2))
for lab, v in res.items():
    if not lab.startswith("H"):
        continue
    e = v["exp93"]; o = v["exp92_a02_posthoc"]
    print(lab, "| sig+:", sum(x["sig"] and x["diff"] > 0 for x in e.values()), "sig-:", sum(x["sig"] and x["diff"] < 0 for x in e.values()), "eq1:", sum(x["eq1"] for x in e.values()),
          "| exp92a02 sig+:", sum(x["sig"] and x["diff"] > 0 for x in o.values()))
    for s in SETS:
        x = e[s]; y = o[s]
        print(f"   {s:24s} {x['diff']:+6.2f} [{x['lo']:+6.2f},{x['hi']:+6.2f}] pH={x['p_holm']:.3f}{'*' if x['sig'] else ' '}   (92a02 {y['diff']:+6.2f} [{y['lo']:+6.2f},{y['hi']:+6.2f}])")
print("fit fail", {k: round(v, 3) for k, v in res["fit_fail_share"].items() if v > 0}, "| exp92a02", {k: round(v, 3) for k, v in res["fit_fail_share_exp92_a02"].items() if v > 0})
