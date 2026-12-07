#!/usr/bin/env python3
"""Experiment 90 figures (every axis has a grid). Reads results/summary.json, pairwise_theory.csv, theory_numerics.json."""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import data90 as D  # noqa: E402

RES = HERE.parent / "results"
FIG = HERE.parent / "figures"
ARMS = [("P", "raw", "corr (raw)", "tab:red", "-"), ("S", "raw", "proper (raw)", "tab:blue", "-"), ("S_CE", "raw", "CE (raw)", "tab:green", "-"),
        ("P", "cal", "corr+recal", "tab:red", "--"), ("S", "cal", "proper+recal", "tab:blue", "--"), ("S_CE", "cal", "CE+recal", "tab:green", "--")]


def curves(metric, fname, ylabel, logy):
    S = json.loads((RES / "summary.json").read_text())
    sets = list(S["sets"])
    fig, axes = plt.subplots(2, len(sets), figsize=(3.2 * len(sets), 6.4), squeeze=False)
    for col, s in enumerate(sets):
        cells = [r for r in S["sets"][s]["cells"] if r["k"] == 1]
        for row, tgt in enumerate(("raw", "cal")):
            ax = axes[row, col]
            for r_, t_, lab, colr, ls in ARMS:
                if t_ != tgt:
                    continue
                N = np.array([r["n_used_min"] for r in cells], float)
                y = np.array([r[f"{r_}|{t_}|{metric}"] for r in cells])
                lo = np.array([r[f"{r_}|{t_}|{metric}|ci"][0] for r in cells])
                hi = np.array([r[f"{r_}|{t_}|{metric}|ci"][1] for r in cells])
                if logy:
                    y, lo, hi = (np.clip(v, 1e-3, None) for v in (y, lo, hi))
                ax.plot(N, y, ls, color=colr, marker="o", ms=3, label=lab)
                ax.fill_between(N, lo, hi, color=colr, alpha=0.12)
            ax.set_xscale("log", base=2)
            if logy:
                ax.set_yscale("log")
                ax.set_ylim(bottom=1e-3)
            ax.grid(True, which="both", alpha=0.4)
            ax.set_title(f"{D.LABEL[s]}\ntarget: {'raw' if tgt == 'raw' else 'recalibrated'}", fontsize=9)
            if row == 1:
                ax.set_xlabel("labeled items N (1 rating each)")
            if col == 0:
                ax.set_ylabel(ylabel)
            if col == len(sets) - 1:
                ax.legend(fontsize=7, loc="upper right")
    fig.tight_layout()
    FIG.mkdir(exist_ok=True)
    fig.savefig(FIG / fname, dpi=130)
    plt.close(fig)


def pairwise():
    rows = list(csv.DictReader(open(RES / "pairwise_theory.csv")))
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
    mc = np.array([float(r["wrong_mc"]) for r in rows])
    nm = np.array([float(r["normal"]) for r in rows])
    hf = np.array([float(r["hoeffding"]) for r in rows])
    rv = np.array([r["set"] == "veribench_rv1" for r in rows])
    for ax, pred, lab in ((axes[0], nm, "normal approximation"), (axes[1], hf, "Hoeffding bound")):
        ax.scatter(pred[rv], mc[rv], s=3, alpha=0.25, label="VeriBench R_v1 pairs")
        ax.scatter(pred[~rv], mc[~rv], s=10, alpha=0.8, label="public-set pairs")
        ax.plot([0, 1], [0, 1], "k--", lw=1)
        ax.set_xlabel(f"predicted P(wrong order), {lab}")
        ax.set_ylabel("simulated P(wrong order)")
        ax.grid(True, alpha=0.4)
        ax.legend(fontsize=8)
    axes[0].set_title("raw proper-score ruler, every judge pair and N")
    axes[1].set_title("the bound must sit on or right of the diagonal")
    fig.tight_layout()
    fig.savefig(FIG / "fig3_pairwise_theory.png", dpi=130)
    plt.close(fig)


def toy():
    T = json.loads((RES / "theory_numerics.json").read_text())["toy"]
    N = [r["N"] for r in T["rows"]]
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(N, [r["wrong_raw_ruler_mc"] for r in T["rows"]], "o-", label="raw Brier ruler (target raw Brier), simulated")
    ax.plot(N, [r["wrong_raw_ruler_normal"] for r in T["rows"]], "--", label="raw Brier ruler, normal approximation")
    ax.plot(N, [min(1, r["wrong_raw_ruler_hoeffding"]) for r in T["rows"]], ":", label="raw Brier ruler, Hoeffding bound (Lean)")
    ax.plot(N, [r["wrong_pearson_ruler_mc"] for r in T["rows"]], "s-", label="Pearson ruler (target affine-recal Brier), simulated")
    ax.set_xscale("log", base=2)
    ax.set_xlabel("labeled items N (one Bernoulli(p*) label each)")
    ax.set_ylabel("P(wrong pick)")
    ax.set_title("Toy example: each ruler picking the best judge for its own target")
    ax.grid(True, which="both", alpha=0.4)
    ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(FIG / "fig4_toy_sample_complexity.png", dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    curves("regret", "fig1_regret_vs_N.png", "mean regret (points of skill, floored at 0.001)", True)
    curves("wrong", "fig2_p_wrong_vs_N.png", "P(wrong pick)", False)
    pairwise()
    toy()
    print("figures written")
