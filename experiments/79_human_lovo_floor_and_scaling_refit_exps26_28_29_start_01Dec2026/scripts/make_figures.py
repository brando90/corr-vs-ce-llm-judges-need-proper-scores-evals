#!/usr/bin/env python3
"""Experiment 79 (12-01-2026) figures from results/*.csv. Every axis has ax.grid(True) and a label naming metric and split.
Colors: categorical slots 1-4 of the dataviz reference palette in fixed order (CE, matched proper, Pearson, Pearson-then-
calibrate), with distinct markers as secondary encoding; human floors in neutral ink (Bayes solid, LOVO dashed)."""
from __future__ import annotations

import csv
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
RES, FIG = HERE / "results", HERE / "figures"
FIG.mkdir(exist_ok=True)
COL = {"ce": "#2a78d6", "matched_proper": "#eb6834", "pearson": "#1baf7a", "pearson_logit_cal": "#eda100"}
MK = {"ce": "o", "matched_proper": "s", "pearson": "^", "pearson_logit_cal": "D"}
LAB = {"ce": "CE-trained / CE-selected", "matched_proper": "matched-proper-trained/selected", "pearson": "Pearson-trained / selected (raw)",
       "pearson_logit_cal": "Pearson, then calibrated"}
MNAME = {"nrps": "normalized RPS", "brier": "multiclass Brier", "ce": "CE (nats)", "tvd": "TVD"}
DSN = {"chaosnli_snli": "ChaosNLI SNLI", "chaosnli_mnli": "ChaosNLI MNLI-m", "chaosnli_alphanli": "alphaNLI", "dices350": "DICES-350",
       "dices990": "DICES-990", "unt": "UNT homework", "chaos3": "ChaosNLI SNLI+MNLI (Exp 29 test)", "alpha2": "alphaNLI (Exp 29 test)",
       "dices3": "DICES (Exp 29 test)", "hs2": "HelpSteer2 (Exp 24/25/29 test)"}
PRIMARY = {"chaosnli_snli": "brier", "chaosnli_mnli": "brier", "chaosnli_alphanli": "brier", "dices350": "nrps", "dices990": "nrps",
           "chaos3": "brier", "alpha2": "brier", "dices3": "nrps", "hs2": "nrps"}
SAVE = dict(dpi=150, bbox_inches="tight", metadata={"Software": None})
rd = lambda n: list(csv.DictReader(open(RES / n)))


def floors():
    fl = {r["dataset"]: r for r in rd("human_floors.csv")}
    order = ["unt", "chaosnli_snli", "chaosnli_mnli", "chaosnli_alphanli", "dices350", "dices990", "chaos3", "alpha2", "dices3", "hs2"]
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.6))
    for ax, (bayes, lovo, name) in zip(axes, (("nrps_bayes", "lovo_nrps", "normalized RPS"), ("brier_bayes", "lovo_brier", "multiclass Brier"))):
        x = np.arange(len(order))
        for off, key, lab, col in ((-0.2, bayes, "unbiased U-statistic Bayes floor (primary)", "#52514e"), (0.2, lovo, "leave-one-vote-out (LOVO), upward-biased", "#b5b3ad")):
            v = np.array([float(fl[d][key]) for d in order])
            lo = np.array([float(fl[d][key + "_lo"]) for d in order])
            hi = np.array([float(fl[d][key + "_hi"]) for d in order])
            ax.bar(x + off, v, 0.38, color=col, label=lab, yerr=[v - lo, hi - v], capsize=2, edgecolor="white", linewidth=1)
        ax.set_xticks(x)
        ax.set_xticklabels([f"{DSN[d]}\n(m={fl[d]['votes_median']} votes/item)" for d in order], rotation=60, ha="right", fontsize=7)
        ax.set_ylabel(f"Human floor, {name}, all items of the set\n(lower = less human disagreement)")
        ax.set_xlabel("Rating set (median human votes per item)")
        ax.grid(True, alpha=0.4)
        ax.set_axisbelow(True)
        ax.set_ylim(0, ax.get_ylim()[1] * 1.25)  # headroom so the legend clears the tallest bars (DICES-350)
        ax.legend(fontsize=7, loc="upper center")
    fig.suptitle("Exp 79: two human floors per rating set; 95% item-group bootstrap intervals (4,000 draws)", fontsize=10)
    fig.savefig(FIG / "fig1_human_floors_12-01-2026.png", **SAVE)
    plt.close(fig)


def curve(ax, pts, fits, panel, judge, metric, floor_b, floor_l, excess=False):
    for meth in COL:
        rows = [r for r in pts if r["panel"] == panel and r["judge"] == judge and r["method"] == meth]
        if not rows:
            continue
        N = np.array([float(r["N"]) for r in rows])
        v = np.array([float(r[metric]) for r in rows])
        lo = np.array([float(r[metric + "_lo"]) for r in rows])
        hi = np.array([float(r[metric + "_hi"]) for r in rows])
        sub = floor_b if excess else 0.0
        ax.errorbar(N, v - sub, yerr=[v - lo, hi - v], color=COL[meth], marker=MK[meth], ms=4, lw=1.2, capsize=2, label=LAB[meth])
        f = [r for r in fits if r["panel"] == panel and r["judge"] == judge and r["method"] == meth and r["metric"] == metric and r["model"] == "M_human_bayes"]
        if f and meth in ("ce", "pearson_logit_cal"):
            f = f[0]
            NN = np.geomspace(float(f["N_min"]), float(f["N_max"]), 100)
            yy = float(f["L_floor"]) + float(f["intercept"]) + float(f["a"]) * (NN / float(f["N_min"])) ** (-float(f["b"])) if f["b"] not in ("nan", "") else np.full(100, float(f["L_inf"]))
            ax.plot(NN, yy - sub, color=COL[meth], lw=0.8, ls=":")
    if not excess:
        ax.axhline(floor_b, color="#0b0b0b", lw=1.0, label="human Bayes floor (U-statistic)")
        ax.axhline(floor_l, color="#0b0b0b", lw=1.0, ls="--", label="human LOVO floor")
    else:
        ax.axhline(floor_l - floor_b, color="#0b0b0b", lw=1.0, ls="--", label="LOVO minus Bayes floor")
        ax.axhline(0, color="#0b0b0b", lw=1.0)
    ax.set_xscale("log")
    ax.grid(True, which="major", alpha=0.45)
    ax.grid(True, which="minor", alpha=0.15)


def lora():
    pts, fits = rd("curve_points.csv"), rd("fits.csv")
    fl = {r["dataset"]: r for r in rd("human_floors.csv")}
    panels = [("chaos3_qwen", "chaos3", "Qwen3-4B LoRA, ChaosNLI"), ("chaos3_llama", "chaos3", "Llama-3.1-8B LoRA, ChaosNLI"),
              ("hs2_qwen", "hs2", "Qwen3-4B LoRA, HelpSteer2 (Exp 24/29)"), ("hs2_qwen_ext", "hs2", "Qwen3-4B LoRA, HelpSteer2 union (to 8,192)"),
              ("hs2_llama", "hs2", "Llama-3.1-8B LoRA, HelpSteer2 (Exp 25)"), ("alpha2_qwen", "alpha2", "Qwen3-4B LoRA, alphaNLI (4 budgets)"),
              ("dices3_qwen", "dices3", "Qwen3-4B LoRA, DICES (4 budgets)"), ("dices3_llama", "dices3", "Llama-3.1-8B LoRA, DICES (4 budgets)")]
    fig, axes = plt.subplots(2, 4, figsize=(19, 8.5))
    for ax, (p, s, title) in zip(axes.flat, panels):
        m = PRIMARY[s]
        fb = float(fl[s]["nrps_bayes" if m == "nrps" else "brier_bayes"])
        flv = float(fl[s]["lovo_nrps" if m == "nrps" else "lovo_brier"])
        curve(ax, pts, fits, p, "", m, fb, flv)
        ax.set_title(title, fontsize=9)
        ax.set_xlabel("Nominal human-rating budget B_total (log scale; raw arms use 0.75 B_total)", fontsize=8)
        ax.set_ylabel(f"Held-out test {MNAME[m]} (lower is better)", fontsize=8)
    axes.flat[0].legend(fontsize=7)
    fig.suptitle("Exp 79 LoRA learning curves, held-out test items, mean over training draws; bars: 95% joint group+draw bootstrap (4,000). "
                 "Dotted: M_human power law fitted by weighted least squares, exact over a 150-point grid of b (not guaranteed beyond the grid).", fontsize=9, y=1.01)
    fig.tight_layout()
    fig.savefig(FIG / "fig2_lora_learning_curves_12-01-2026.png", **SAVE)
    plt.close(fig)


def exp28(d):
    pts, fits = rd("curve_points.csv"), rd("fits.csv")
    fl = {r["dataset"]: r for r in rd("human_floors.csv")}
    sets = ["chaosnli_snli", "chaosnli_mnli", "chaosnli_alphanli", "dices350", "dices990"]
    judges = sorted({r["judge"] for r in pts if r["panel"].endswith(f"_d{d}") and r["judge"]})
    fig, axes = plt.subplots(5, 5, figsize=(22, 19))
    for i, s in enumerate(sets):
        m = PRIMARY[s]
        fb = float(fl[s]["nrps_bayes" if m == "nrps" else "brier_bayes"])
        flv = float(fl[s]["lovo_nrps" if m == "nrps" else "lovo_brier"])
        for j, judge in enumerate(judges):
            ax = axes[i, j]
            curve(ax, pts, fits, f"{s}_d{d}", judge, m, fb, flv, excess=True)
            ax.set_title(f"{DSN[s]}, {judge}", fontsize=8)
            ax.set_xlabel(f"Human training ratings N ({d} per item; log scale)", fontsize=7)
            ax.set_ylabel(f"Held-out test {MNAME[m]}\nminus human Bayes floor (lower is better)", fontsize=7)
            ax.tick_params(labelsize=7)
    axes[0, 0].legend(fontsize=6)
    fig.suptitle(f"Exp 79: Experiment 28 frontier judges, 27-transform head selected on N ratings ({d} per item), 5-fold group cross-validation, "
                 "200 draws per fold; bars: 95% joint item-group bootstrap (4,000). Dotted: M_human power-law fit (weighted least squares, b grid).", fontsize=10, y=1.005)
    fig.tight_layout()
    fig.savefig(FIG / f"fig{3 if d == 1 else 4}_exp28_d{d}_excess_curves_12-01-2026.png", **SAVE)
    plt.close(fig)


def exponents():
    fits = rd("fits.csv")
    rows = [r for r in fits if r["model"] == "M_human_bayes" and int(r["panel_id"]) in (0, 1, 2, 3, 4, 11, 12, 13, 14, 15)
            and r["metric"] == PRIMARY[(r["panel"].rsplit("_d", 1)[0] if int(r["panel_id"]) < 5 else
                                        {"chaos3_qwen": "chaos3", "chaos3_llama": "chaos3", "hs2_qwen": "hs2", "hs2_qwen_ext": "hs2", "hs2_llama": "hs2"}[r["panel"]])]]
    fig, ax = plt.subplots(figsize=(11, 4.8))
    for k, meth in enumerate(COL):
        rr = [r for r in rows if r["method"] == meth]
        x = np.arange(len(rr)) + (k - 1.5) * 0.18
        b = np.array([float(r["b"]) if r["b"] != "nan" else np.nan for r in rr])
        lo = np.array([float(r["b_lo"]) for r in rr])
        hi = np.array([float(r["b_hi"]) for r in rr])
        ax.errorbar(x, np.where(np.isnan(b), 0.02, b), yerr=[np.clip(np.where(np.isnan(b), 0.02, b) - lo, 0, None), np.clip(hi - np.where(np.isnan(b), 0.02, b), 0, None)],
                    fmt=MK[meth], color=COL[meth], ms=4, lw=0.8, capsize=1.5, label=LAB[meth])
    labels = [f"{r['panel'].replace('chaosnli_', '').replace('_d1', '')}" + (f" {r['judge']}" if r["judge"] else "") for r in rows if r["method"] == "ce"]
    ax.set_xticks(np.arange(len(labels)))
    ax.set_xticklabels(labels, rotation=75, fontsize=6)
    ax.set_yscale("log")
    ax.axhline(0.20, color="#52514e", lw=0.8, ls="--", label="b = 0.20 (H79-2, H79-4 threshold)")
    ax.set_ylabel("Fitted exponent b of M_human (Bayes floor),\nprimary held-out score (log scale)")
    ax.set_xlabel("Curve: Exp 28 rating set and judge (one rating per item), then the five LoRA panels with at least 8 budgets")
    ax.grid(True, which="major", alpha=0.45)
    ax.grid(True, which="minor", alpha=0.15)
    ax.legend(fontsize=7, ncol=3)
    ax.set_title("Exp 79: power-law exponents b with 95% joint-bootstrap intervals; b undefined (flat fit) drawn at the 0.02 boundary", fontsize=9)
    fig.savefig(FIG / "fig5_exponents_12-01-2026.png", **SAVE)
    plt.close(fig)


if __name__ == "__main__":
    floors()
    lora()
    exp28(1)
    exp28(5)
    exponents()
    print("figures written to", FIG)
