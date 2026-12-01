#!/usr/bin/env python3
"""Experiment 78 (12-01-2026) figures from results/tests.csv and results/scores_*.csv. Every axis has ax.grid(True) and an axis
label naming the metric, the split (held-out test), the units and the subtraction order.
Usage: python experiments/78_*/scripts/make_figures.py
"""
from __future__ import annotations

import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

EXP = Path(__file__).resolve().parents[1]
RES = EXP / "results"
FIG = EXP / "figures"
RULE_NAME = {"brier": "multiclass Brier (range 0-2)", "nrps": "normalized RPS (range 0-1)", "ce": "cross-entropy (nats)"}
JUDGE_COLORS = {"claude-opus-5-5": "#1f77b4", "deepseek-v4.1-flash": "#ff7f0e", "glm-5.3": "#2ca02c", "gpt-6-astra": "#d62728",
                "kimi-k3": "#9467bd"}
COMP_LABEL = {"pearson_fit": "Pearson-selected (raw)", "pearson_logit_cal_sameB": "Pearson-then-cal (same B)",
              "pearson_logit_cal_splitB": "Pearson-then-cal (split B)"}
plt.rcParams.update({"font.size": 8})


def load(name):
    return list(csv.DictReader(open(RES / name)))


def _grid(ax, logx=True):
    ax.grid(True, which="major", alpha=0.5)
    if logx:
        ax.set_xscale("log", base=2)
        ax.grid(True, which="minor", alpha=0.15)
    ax.axhline(0, color="k", lw=0.8)


def fig_s2(tests):
    ds_list = ("chaosnli_snli", "chaosnli_mnli", "chaosnli_alphanli", "dices350", "dices990")
    comps = ("pearson_fit", "pearson_logit_cal_sameB", "pearson_logit_cal_splitB")
    fig, axes = plt.subplots(3, 5, figsize=(17, 9.5), sharex=True)
    for r, comp in enumerate(comps):
        for c, ds in enumerate(ds_list):
            ax = axes[r, c]
            rule = "nrps" if ds.startswith("dices") else "brier"
            for j, col in JUDGE_COLORS.items():
                rows = sorted([t for t in tests if t["suite"] == "S2" and t["dataset"] == ds and t["model"] == j and t["d"] == "1"
                               and t["comparator"] == comp and t["metric"] == rule and t["target"] == "ce_fit"], key=lambda t: int(t["B"]))
                B = np.array([int(t["B"]) for t in rows])
                y = np.array([float(t["delta_comparator_minus_target"]) for t in rows])
                lo = np.array([float(t["ci95_lo"]) for t in rows])
                hi = np.array([float(t["ci95_hi"]) for t in rows])
                ax.plot(B, y, "-o", ms=3, color=col, label=j)
                ax.fill_between(B, lo, hi, color=col, alpha=0.12)
                win = [t["target_beats"] == "1" for t in rows]
                loss = [t["comparator_beats"] == "1" for t in rows]
                ax.scatter(B[win], y[win], marker="^", s=30, color=col, edgecolor="k", zorder=3)
                ax.scatter(B[loss], y[loss], marker="v", s=30, color=col, edgecolor="k", zorder=3)
            _grid(ax)
            ax.set_title(f"{ds}: CE-fit vs\n{COMP_LABEL[comp]}", fontsize=7.5)
            ax.set_ylabel(f"Held-out test {RULE_NAME[rule]}:\n{comp} minus ce_fit (>0 = CE-fit better)", fontsize=6.5)
            if r == 2:
                ax.set_xlabel("Human training ratings B (d = 1 rating per task), log2 scale")
    axes[0, 0].legend(fontsize=6, loc="best")
    fig.suptitle("Exp 78 Suite S2 (Exp 28 frontier judges): held-out test primary proper score, comparator minus CE-fit judge. "
                 "Bands: 95% prompt-group cluster bootstrap (4,000 draws). ^ = CE-fit beats (Holm p<0.05, CI>0); v = comparator beats.\n"
                 "Judges chosen among 27 fixed transforms of each frozen forecast by CE / Pearson on B ratings (exhaustive search); "
                 "calibrator: ridge multinomial logit (lambda 0.2), L-BFGS-B. 5 group folds x 200 draws.", fontsize=8)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(FIG / "fig1_s2_frontier_ce_vs_pearson_and_pearson_then_calibrate.png", dpi=140)
    plt.close(fig)


def fig_s1(tests):
    comps = ("pearson_fit", "pearson_logit_cal_sameB", "pearson_logit_cal_splitB")
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.2), sharey=True)
    for c, comp in enumerate(comps):
        ax = axes[c]
        for j, col in JUDGE_COLORS.items():
            rows = sorted([t for t in tests if t["suite"] == "S1" and t["model"] == j and t["d"] == "2" and t["comparator"] == comp
                           and t["target"] == "ce_fit"], key=lambda t: int(t["B"]))
            B = np.array([int(t["B"]) for t in rows])
            y = np.array([float(t["delta_comparator_minus_target"]) for t in rows])
            ax.plot(B, y, "-o", ms=3, color=col, label=j)
            ax.fill_between(B, [float(t["ci95_lo"]) for t in rows], [float(t["ci95_hi"]) for t in rows], color=col, alpha=0.12)
        _grid(ax)
        ax.set_title(f"UNT homework: CE-fit vs {COMP_LABEL[comp]}", fontsize=8)
        ax.set_xlabel("Human training ratings B (d = 2 ratings per answer), log2 scale")
        ax.set_ylabel(f"Held-out test nRPS (range 0-1):\n{comp} minus ce_fit (>0 = CE-fit better)", fontsize=7)
    axes[0].legend(fontsize=6)
    fig.suptitle("Exp 78 Suite S1 (Exp 26 frontier judges, 160 answers, leave-one-assignment-out x 200 draws). "
                 "Bands: 95% assignment-cluster bootstrap (10 clusters, 4,000 draws).", fontsize=8)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(FIG / "fig2_s1_unt_ce_vs_pearson_and_pearson_then_calibrate.png", dpi=140)
    plt.close(fig)


def fig_s3(tests):
    panels = (("chaos3_qwen", 1), ("chaos3_qwen", 5), ("alpha2_qwen", 1), ("dices3_qwen", 1), ("hs2_qwen", 1),
              ("chaos3_llama", 1), ("dices3_llama", 1), ("hs2_llama", 1))
    pairs = ((("ce_logit_cal", "pearson_logit_cal"), "E1: CE+cal vs Pearson+cal (both 1.00 b_total)", "#1f77b4"),
             (("ce_raw", "pearson_logit_cal"), "E2: CE raw (0.75 b_total) vs Pearson+cal (1.00 b_total)", "#d62728"),
             (("ce_raw", "pearson_raw"), "F5: CE raw vs Pearson raw (both 0.75 b_total)", "#2ca02c"))
    fig, axes = plt.subplots(2, 4, figsize=(17, 8))
    for ax, (pn, d) in zip(axes.flat, panels):
        rule = "brier" if pn.startswith(("chaos3", "alpha2")) else "nrps"
        for (tg, cp), lab, col in pairs:
            rows = sorted([t for t in tests if t["suite"] == "S3" and t["panel"] == f"{pn}|d{d}" and t["target"] == tg
                           and t["comparator"] == cp and t["metric"] == rule], key=lambda t: int(t["B"]))
            B = np.array([int(t["B"]) for t in rows])
            y = np.array([float(t["delta_comparator_minus_target"]) for t in rows])
            yerr = np.array([[yy - float(t["ci95_lo"]) for yy, t in zip(y, rows)], [float(t["ci95_hi"]) - yy for yy, t in zip(y, rows)]])
            ax.errorbar(B, y, yerr=yerr, fmt="-o", ms=3, capsize=2, color=col, label=lab)
        _grid(ax)
        ax.set_title(f"{pn} (d = {d})", fontsize=8)
        ax.set_xlabel("Nominal human-rating budget b_total, log2 scale")
        ax.set_ylabel(f"Held-out test {RULE_NAME[rule]}:\ncomparator minus CE-trained judge (>0 = CE better)", fontsize=6.5)
    axes[0, 0].legend(fontsize=6)
    fig.suptitle("Exp 78 Suite S3 (fixed LoRA predictions of Exps 24, 25, 29): held-out test primary proper score difference. "
                 "Bars: 95% crossed (10 training draws x test group) cluster bootstrap, 4,000 draws.\n"
                 "Judges: LoRA-trained Qwen3-4B-Instruct-2507 / Llama-3.1-8B-Instruct, checkpoint chosen on val RPS (Exp 29); "
                 "calibrators fit by CE on the cal pool with 4-fold CV over lambda (Exp 29), L-BFGS-B.", fontsize=8)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(FIG / "fig3_s3_lora_equal_budget_pairings.png", dpi=140)
    plt.close(fig)


def fig_h4(tests):
    s2 = {(r["dataset"], r["judge"], r["d"], r["B"], r["method"]): r for r in load("scores_s2.csv")}
    s3 = {(r["view"], r["d"], r["b_total"], r["method"]): r for r in load("scores_s3.csv")}
    xs, ysp, yt, beat = [], [], [], []
    for t in tests:
        if "H78-4" not in t["hypotheses"].split(";"):
            continue
        if t["suite"] == "S2":
            a, b = s2[(t["dataset"], t["model"], t["d"], t["B"], "ce_fit")], s2[(t["dataset"], t["model"], t["d"], t["B"], "pearson_fit")]
        else:
            a, b = s3[(t["dataset"], t["d"], t["B"], "ce_raw")], s3[(t["dataset"], t["d"], t["B"], "pearson_raw")]
        xs.append(float(t["delta_comparator_minus_target"]))
        ysp.append(abs(float(a["spearman"]) - float(b["spearman"])))
        yt.append(abs(float(a["top1_agreement"]) - float(b["top1_agreement"])))
        beat.append(t["target_beats"] == "1")
    xs, ysp, yt, beat = map(np.array, (xs, ysp, yt, beat))
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    for ax, y, nm in ((axes[0], ysp, "Spearman rank correlation"), (axes[1], yt, "modal top-1 agreement")):
        ax.scatter(xs[beat], y[beat], s=14, label="CE beats raw Pearson (Holm p<0.05, CI>0)")
        ax.scatter(xs[~beat], y[~beat], s=14, marker="x", label="CE does not beat raw Pearson")
        ax.axhline(0.03, color="r", ls="--", lw=0.8, label="0.03 (H78-4 threshold)")
        ax.grid(True)
        ax.set_xlabel("Held-out test matched proper score (Brier on NLI, nRPS ordinal):\nraw Pearson-trained minus CE-trained (>0 = CE better)", fontsize=7)
        ax.set_ylabel(f"|held-out test {nm}:\nCE-trained minus Pearson-trained|", fontsize=7.5)
        ax.legend(fontsize=6)
    fig.suptitle("Exp 78 H78-4: does correlation / hard-label accuracy see the proper-score gap? (S2 d = 1 and S3, budgets >= 64)",
                 fontsize=8)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(FIG / "fig4_h78_4_correlation_accuracy_blindness.png", dpi=140)
    plt.close(fig)


def main():
    FIG.mkdir(exist_ok=True)
    tests = load("tests.csv")
    fig_s2(tests)
    fig_s1(tests)
    fig_s3(tests)
    fig_h4(tests)
    print("figures written to", FIG)


if __name__ == "__main__":
    main()
