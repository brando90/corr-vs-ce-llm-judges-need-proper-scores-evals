"""Experiment 87: summary tables and figures from results/*.csv (grid on). Usage: python3 make_figures87.py RESULTS_DIR
Writes tables_87.md and fig1_rps_vs_budget.png, fig2_ce_advantage_over_pcal.png."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

r = Path(sys.argv[1])
sc = pd.read_csv(r / "scores_absolute.csv"); con = pd.read_csv(r / "contrasts.csv"); cor = pd.read_csv(r / "correlations.csv")
sets = list(dict.fromkeys(sc.dataset)); Ns = sorted(sc.N.unique())
meths = ["ce", "pearson", "pcal", "rps", "hist", "uniform"]
lab = {"ce": "CE-fit", "pearson": "raw Pearson-fit", "pcal": "Pearson-then-calibrate", "rps": "RPS-fit", "hist": "pooled histogram", "uniform": "uniform"}
md = []
for metric in ("rps", "ce", "tvd"):
    md += [f"\n### Mean held-out {metric.upper()} (lower is better), mean over the judges of each set, by method and N\n", "| set | N | " + " | ".join(lab[m] for m in meths) + " |", "|---|---|" + "---|" * len(meths)]
    for ds in sets:
        for N in (16, 64, 256):
            sub = sc[(sc.dataset == ds) & (sc.N == N)]
            if sub.empty: continue
            md.append(f"| {ds} | {N} | " + " | ".join(f"{sub[sub.method == m][metric].mean():.4f}" for m in meths) + " |")
md += ["\n### Verdict counts (RPS, simultaneous 97.5% one-sided, cells = set x judge): CE-fit vs comparator\n", "| comparator | N | CE better | indeterminate | comparator better | cells |", "|---|---|---|---|---|---|"]
rps = con[con.metric == "rps"]
for comp in ("pearson", "pcal", "hist", "uniform", "rps"):
    for N in Ns:
        s = rps[(rps.comparator == comp) & (rps.N == N)]
        md.append(f"| {comp} | {N} | {(s.verdict == 'ce_better').sum()} | {(s.verdict == 'indeterminate').sum()} | {(s.verdict == 'comparator_better').sum()} | {len(s)} |")
md += ["\n### Same, CE and TVD, CE-fit vs Pearson-then-calibrate (cells where CE-fit is better / comparator better)\n", "| metric | N | CE better | comparator better | cells |", "|---|---|---|---|---|"]
for metric in ("ce", "tvd"):
    for N in Ns:
        s = con[(con.metric == metric) & (con.comparator == "pcal") & (con.N == N)]
        md.append(f"| {metric} | {N} | {(s.verdict == 'ce_better').sum()} | {(s.verdict == 'comparator_better').sum()} | {len(s)} |")
md += ["\n### Secondary: mean Spearman / Pearson of the method's expected score vs the human mean (mean over all cells)\n", "| N | " + " | ".join(f"{lab[m]} (S/P)" for m in ("ce", "pearson", "pcal")) + " |", "|---|---|---|---|"]
for N in Ns:
    s = cor[cor.N == N]
    md.append(f"| {N} | " + " | ".join(f"{s[s.method == m].spearman_expected_vs_human_mean.mean():.3f} / {s[s.method == m].pearson_expected_vs_human_mean.mean():.3f}" for m in ("ce", "pearson", "pcal")) + " |")
(r / "tables_87.md").write_text("\n".join(md) + "\n")

fig, axes = plt.subplots(1, len(sets), figsize=(4 * len(sets), 3.8), sharey=False)
for ax, ds in zip(np.atleast_1d(axes), sets):
    for m, st in (("ce", "-o"), ("pearson", "--s"), ("pcal", "-.^"), ("rps", ":d"), ("hist", ":x"), ("uniform", ":")):
        s = sc[(sc.dataset == ds) & (sc.method == m)].groupby("N").rps.mean()
        ax.plot(s.index, s.values, st, label=lab[m], ms=4)
    ax.set_xscale("log", base=2); ax.set_title(ds, fontsize=9); ax.set_xlabel("ratings N"); ax.grid(True)
np.atleast_1d(axes)[0].set_ylabel("held-out RPS (lower better), mean over 5 judges")
np.atleast_1d(axes)[0].legend(fontsize=6)
fig.tight_layout(); fig.savefig(r / "fig1_rps_vs_budget.png", dpi=150)

fig, ax = plt.subplots(figsize=(6.5, 4))
for ds in sets:
    s = rps[(rps.dataset == ds) & (rps.comparator == "pcal")].groupby("N").mean_comparator_minus_ce.mean()
    ax.plot(s.index, s.values, "-o", label=ds, ms=4)
ax.axhline(0, color="k", lw=1); ax.set_xscale("log", base=2); ax.grid(True)
ax.set_xlabel("ratings N"); ax.set_ylabel("RPS(Pearson-then-calibrate) minus RPS(CE-fit); >0: CE better"); ax.legend(fontsize=7)
fig.tight_layout(); fig.savefig(r / "fig2_ce_advantage_over_pcal.png", dpi=150)
