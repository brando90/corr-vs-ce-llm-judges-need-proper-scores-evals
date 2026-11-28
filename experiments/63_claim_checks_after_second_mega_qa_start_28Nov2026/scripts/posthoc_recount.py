"""Experiment 63, part 3: post hoc recount of Experiment 46's frozen pairwise results (panel frontier_full|raw, 10 judge pairs x 5 sets = 50 comparisons).
No new bootstrap: it reads 46_*/results/pairwise.csv and 46_*/results/summary.json. Everything after step 1 is POST HOC.
Run:  python experiments/63_*/scripts/posthoc_recount.py      Writes ../results/posthoc_recount.{json,md} (identical on every run); exits nonzero if step 1 fails.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
EXPS = HERE.parents[1]
PW = next(EXPS.glob("46_*/results/pairwise.csv"))
SUMMARY = next(EXPS.glob("46_*/results/summary.json"))
OUT = HERE.parent / "results"
ALPHA = 0.05
METRICS = ["pearson", "spearman", "top1", "kappa"]
PANEL = "frontier_full|raw"
ORDER_FREE = ["chaosnli_alphanli", "dices350", "dices990"]  # labels need no assumed order: two classes, or ordered DICES labels
NLI3 = ["chaosnli_snli", "chaosnli_mnli"]  # three nominal classes, coded as ordered for the correlations and the RPS in Experiment 46


def holm(p):  # identical to 46_*/scripts/analyze_rank_reversal.py
    p = np.asarray(p, float); m = len(p); order = np.argsort(p); adj = np.empty(m); run = 0
    for r, j in enumerate(order):
        run = max(run, min(1, (m - r) * p[j])); adj[j] = run
    return adj


def load():
    rows = [r for r in csv.DictReader(open(PW)) if r["panel"] == PANEL]
    num = ["d_S", "p_S", "holm_S"] + [f"{k}_{m}" for m in METRICS for k in ("d", "p", "holm", "lo", "hi")] + ["lo_S", "hi_S"]
    for r in rows:
        for k in num:
            r[k] = float(r[k])
    return rows


def adjust(rows):
    """Holm within each metric family (and the proper score) across the given comparisons; returns a dict of adjusted p lists."""
    out = {}
    for m in METRICS + ["S"]:
        out[m] = holm(np.nan_to_num([r[f"p_{m}"] for r in rows], nan=1.0))
    return out


def count(rows, adj):
    res = {}
    for m in METRICS:
        pt = sg = both = agree = 0
        sig_list = []
        for i, r in enumerate(rows):
            opp = (r[f"d_{m}"] > 0 and r["d_S"] > 0) or (r[f"d_{m}"] < 0 and r["d_S"] < 0)  # opposite preferences, as in analyze_rank_reversal.py
            hm, hs = adj[m][i], adj["S"][i]
            pt += opp
            sg += bool(opp and hm < ALPHA and hs < ALPHA)
            if hm < ALPHA and hs < ALPHA:
                both += 1
                agree += (not opp)
            if opp and hm < ALPHA and hs < ALPHA:
                sig_list.append(dict(set=r["set"], A=r["A"], B=r["B"], d_metric=r[f"d_{m}"], ci_metric=[r[f"lo_{m}"], r[f"hi_{m}"]], d_S=r["d_S"], ci_S=[r["lo_S"], r["hi_S"]], holm_metric=float(hm), holm_S=float(hs)))
        res[m] = dict(point_reversals=int(pt), significant_reversals=int(sg), both_differences_significant=int(both), both_significant_and_orders_agree=int(agree), significant_reversal_details=sig_list)
    return res


def main():
    rows = load()
    assert len(rows) == 50, len(rows)
    # step 1: reproduce the frozen Holm adjustment and the frozen counts exactly
    adj50 = adjust(rows)
    maxdiff = max(float(np.max(np.abs(adj50[m] - np.array([r[f"holm_{m}"] for r in rows])))) for m in METRICS + ["S"])
    frozen_counts = count(rows, adj50)
    summ = json.load(open(SUMMARY))["panels"][PANEL]
    ok = maxdiff < 1e-12 and all(frozen_counts[m]["significant_reversals"] == summ["significant_reversals"][m] and frozen_counts[m]["point_reversals"] == summ["point_reversals"][m] for m in METRICS)
    # step 2: the comparisons on the three sets whose labels need no assumed order, Holm over those 30
    sub = [r for r in rows if r["set"] in ORDER_FREE]
    assert len(sub) == 30, len(sub)
    adj30 = adjust(sub)
    post = count(sub, adj30)
    # the same 30 comparisons under the frozen 50-comparison correction (for the p-values quoted next to the recomputed ones)
    idx = [i for i, r in enumerate(rows) if r["set"] in ORDER_FREE]
    frozen_on_30 = count(sub, {m: adj50[m][idx] for m in METRICS + ["S"]})
    # step 3 detail: the Spearman reversal on the order-free sets, with both Holm values under both corrections
    detail = []
    for m in METRICS:
        for d in post[m]["significant_reversal_details"]:
            r = next(x for x in sub if x["set"] == d["set"] and x["A"] == d["A"] and x["B"] == d["B"])
            i50 = rows.index(r)
            detail.append(dict(metric=m, **{k: v for k, v in d.items() if k != "holm_metric" and k != "holm_S"}, holm30_metric=d["holm_metric"], holm30_S=d["holm_S"], holm50_metric=float(adj50[m][i50]), holm50_S=float(adj50["S"][i50])))
    out = dict(step1_frozen_reproduced=bool(ok), step1_max_abs_holm_difference=maxdiff, frozen_counts_50={m: {k: v for k, v in frozen_counts[m].items() if k != "significant_reversal_details"} for m in METRICS},
               posthoc_order_free_30={m: {k: v for k, v in post[m].items() if k != "significant_reversal_details"} for m in METRICS},
               posthoc_order_free_30_under_frozen_holm50={m: {k: v for k, v in frozen_on_30[m].items() if k != "significant_reversal_details"} for m in METRICS},
               posthoc_significant_reversals_order_free_30=detail)
    OUT.mkdir(exist_ok=True)
    (OUT / "posthoc_recount.json").write_text(json.dumps(out, indent=2) + "\n")
    L = ["# Experiment 63, part 3: post hoc recount of Experiment 46's pairwise results", "",
         f"Data: Experiment 46's frozen `pairwise.csv`, panel `{PANEL}` (five frontier judges, five public rating sets, 10 judge pairs per set = 50 comparisons; item-clustered bootstrap p-values from the frozen run, 4,000 draws). A *reversal* is a comparison in which a correlation or agreement metric and the primary proper score (Brier on the NLI sets, normalized RPS on the DICES sets) prefer different judges of the pair; it is *significant* when both Holm-adjusted p-values are below 0.05. Step 1 is the frozen analysis; steps 2 and 3 are post hoc.", "",
         f"**Step 1 (reproduction of the frozen result): {'PASSED' if ok else 'FAILED'}** (largest absolute difference between the recomputed and saved Holm-adjusted p-values {maxdiff:.1e}; recomputed counts equal `summary.json`).", "",
         "| Metric | Point reversals, 50 comparisons | Significant reversals, 50 (frozen Holm over 50) | Point reversals, 30 order-free | Significant reversals, 30 (post hoc Holm over 30) | Both differences significant, 50 (frozen) | ... of which the two orders agree | Both differences significant, 30 (post hoc) | ... of which the two orders agree |", "|---|---|---|---|---|---|---|---|---|"]
    for m in METRICS:
        a, b = frozen_counts[m], post[m]
        L.append(f"| {m} | {a['point_reversals']} | {a['significant_reversals']} | {b['point_reversals']} | {b['significant_reversals']} | {a['both_differences_significant']} | {a['both_significant_and_orders_agree']} | {b['both_differences_significant']} | {b['both_significant_and_orders_agree']} |")
    L += ["", f"The 30 order-free comparisons are the 10 judge pairs on {', '.join(ORDER_FREE)}; the 20 excluded comparisons are on {', '.join(NLI3)}, whose three nominal classes were coded as ordered (entailment, neutral, contradiction) for the correlations and the RPS in Experiment 46.", ""]
    if detail:
        L.append("Significant reversals among the 30 order-free comparisons (post hoc Holm over 30; the frozen Holm over 50 in the last two columns):")
        L.append("")
        L.append("| Metric | Set | Judge A | Judge B | Metric difference A minus B [95% interval] | Proper-score difference A minus B [95% interval] (positive: A worse) | Holm p metric / score, over 30 | Holm p metric / score, frozen over 50 |")
        L.append("|---|---|---|---|---|---|---|---|")
        for d in detail:
            L.append(f"| {d['metric']} | {d['set']} | {d['A']} | {d['B']} | {d['d_metric']:+.3f} [{d['ci_metric'][0]:+.3f}, {d['ci_metric'][1]:+.3f}] | {d['d_S']:+.4f} [{d['ci_S'][0]:+.4f}, {d['ci_S'][1]:+.4f}] | {d['holm30_metric']:.3f} / {d['holm30_S']:.3f} | {d['holm50_metric']:.3f} / {d['holm50_S']:.3f} |")
        L.append("")
    L.append("All of steps 2 and 3 is post hoc: the 30-comparison family was chosen after the results were seen, and a Holm correction over fewer comparisons is less strict than the frozen one.")
    (OUT / "posthoc_recount.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    print()
    print("posthoc 30:", json.dumps({m: (post[m]["point_reversals"], post[m]["significant_reversals"], post[m]["both_differences_significant"], post[m]["both_significant_and_orders_agree"]) for m in METRICS}))
    print("frozen 50:", json.dumps({m: (frozen_counts[m]["point_reversals"], frozen_counts[m]["significant_reversals"], frozen_counts[m]["both_differences_significant"], frozen_counts[m]["both_significant_and_orders_agree"]) for m in METRICS}))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
