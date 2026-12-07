"""Experiment 88: summary tables and figures from results/*.csv (grid on). Usage: python3 make_figures88.py RESULTS_DIR
Writes tables_88.md, fig1_rps_vs_budget_by_format.png, fig2_ce_advantage_native_vs_verbalized.png."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

r = Path(sys.argv[1])
sc = pd.read_csv(r / "scores_absolute.csv"); con = pd.read_csv(r / "contrasts.csv"); it = pd.read_csv(r / "format_interaction.csv"); raw = pd.read_csv(r / "raw_judge_scores.csv")
Ns = sorted(sc.N.unique()); meths = ["ce", "pearson", "pcal", "rps", "hist", "uniform"]
lab = {"ce": "CE-fit", "pearson": "raw Pearson-fit", "pcal": "Pearson-then-calibrate", "rps": "RPS-fit", "hist": "pooled histogram", "uniform": "uniform"}
md = []
for metric in ("rps", "ce", "tvd"):
    md += [f"\n### Mean held-out {metric.upper()} (lower is better), mean over the 19 used (set, judge) cells\n", "| format | N | " + " | ".join(lab[m] for m in meths) + " |", "|---|---|" + "---|" * len(meths)]
    for fmt in ("native", "verbalized"):
        for N in Ns:
            s = sc[(sc.format == fmt) & (sc.N == N)]
            md.append(f"| {fmt} | {N} | " + " | ".join(f"{s[s.method == m][metric].mean():.4f}" for m in meths) + " |")
md += ["\n### Verdicts, RPS, CE-fit vs comparator, per format (ce_better / indeterminate / comparator_better; cells = set x judge)\n", "| comparator | format | N | CE better | indeterminate | comparator better | cells |", "|---|---|---|---|---|---|---|"]
rp = con[con.metric == "rps"]
for comp in ("pearson", "pcal"):
    for fmt in ("native", "verbalized"):
        for N in Ns:
            s = rp[(rp.comparator == comp) & (rp.format == fmt) & (rp.N == N)]
            md.append(f"| {comp} | {fmt} | {N} | {(s.verdict == 'ce_better').sum()} | {(s.verdict == 'indeterminate').sum()} | {(s.verdict == 'comparator_better').sum()} | {len(s)} |")
md += ["\n### Format interaction on RPS (gap native minus gap verbalized; native_larger = CE advantage larger with native probabilities)\n", "| comparator | N | native larger | indeterminate | verbalized larger | cells |", "|---|---|---|---|---|---|"]
ir = it[it.metric == "rps"]
for comp in ("pearson", "pcal"):
    for N in Ns:
        s = ir[(ir.comparator == comp) & (ir.N == N)]
        md.append(f"| {comp} | {N} | {(s.verdict == 'native_larger').sum()} | {(s.verdict == 'indeterminate').sum()} | {(s.verdict == 'verbalized_larger').sum()} | {len(s)} |")
md += ["\n### Unfitted judge forecast, mean over cells\n", "| format | RPS | CE | TVD | top1 |", "|---|---|---|---|---|"]
for fmt in ("native", "verbalized"):
    s = raw[raw.format == fmt]
    md.append(f"| {fmt} | {s.rps.mean():.4f} | {s.ce.mean():.4f} | {s.tvd.mean():.4f} | {s.top1.mean():.4f} |")
(r / "tables_88.md").write_text("\n".join(md) + "\n")

fig, axes = plt.subplots(1, 2, figsize=(11, 4), sharey=True)
for ax, fmt in zip(axes, ("native", "verbalized")):
    for m, st in (("ce", "-o"), ("pearson", "--s"), ("pcal", "-.^"), ("rps", ":d"), ("hist", ":x"), ("uniform", ":")):
        s = sc[(sc.format == fmt) & (sc.method == m)].groupby("N").rps.mean()
        ax.plot(s.index, s.values, st, label=lab[m], ms=4)
    ax.set_xscale("log", base=2); ax.set_title(f"{fmt} probabilities (4 local judges, 5 sets)", fontsize=9); ax.set_xlabel("ratings N"); ax.grid(True)
axes[0].set_ylabel("held-out RPS (lower better), mean over cells"); axes[0].legend(fontsize=7)
fig.tight_layout(); fig.savefig(r / "fig1_rps_vs_budget_by_format.png", dpi=150)

p = rp[(rp.comparator == "pearson") & (rp.N == 16)].pivot_table(index=["dataset", "judge"], columns="format", values="mean_comparator_minus_ce").dropna()
fig, ax = plt.subplots(figsize=(5.2, 4.8))
for j, g in p.reset_index().groupby("judge"):
    ax.scatter(g.verbalized, g.native, label=j, s=22)
lim = [min(p.min().min(), 0) - 0.01, p.max().max() + 0.01]
ax.plot(lim, lim, "k--", lw=1); ax.axhline(0, color="gray", lw=0.8); ax.axvline(0, color="gray", lw=0.8)
ax.set_xlabel("CE advantage over raw Pearson-fit, verbalized (RPS)"); ax.set_ylabel("same, native"); ax.set_title("N = 16; each point one (set, judge); above the dashed line: larger with native", fontsize=7)
ax.grid(True); ax.legend(fontsize=7)
fig.tight_layout(); fig.savefig(r / "fig2_ce_advantage_native_vs_verbalized.png", dpi=150)
