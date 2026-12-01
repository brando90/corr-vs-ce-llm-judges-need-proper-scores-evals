#!/usr/bin/env python3
"""Generate Figure 1 for Experiment 84 from committed results/exp84_results.json."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = ROOT / "results"
JSON_PATH = RESULTS_DIR / "exp84_results.json"

plt.rcParams.update(
    {
        "font.family": "STIXGeneral",
        "mathtext.fontset": "stix",
        "font.size": 8.0,
        "axes.titlesize": 8.5,
        "axes.labelsize": 8.0,
        "xtick.labelsize": 7.2,
        "ytick.labelsize": 7.2,
        "axes.linewidth": 0.65,
        "pdf.fonttype": 42,
        "svg.fonttype": "none",
        "axes.grid": True,
        "grid.linewidth": 0.45,
        "figure.dpi": 150,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.04,
    }
)


def main() -> None:
    payload = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    ms = payload["methods"]

    order = [
        ("Oracle-Emp", "Oracle-Emp\n(empirical)", "#1f77b4"),
        ("Cyclic-Shift", "Cyclic-Shift\n(permuted labels)", "#d62728"),
        ("Temp-Sharp", "Temp-Sharp\n(T = 0.25)", "#ff7f0e"),
        ("Temp-Flat", "Temp-Flat\n(T = 2.5)", "#2ca02c"),
        ("Constant-Base", "Constant-Base\n(leave-one-out)", "#7f7f7f"),
    ]
    x = np.arange(len(order))
    colors = [c for _, _, c in order]
    labels = [l for _, l, _ in order]

    fig, (ax_a, ax_b) = plt.subplots(1, 2, figsize=(7.0, 3.05))

    # Panel A: Uma et al. Shannon Entropy Pearson Correlation
    r_m = [ms[k]["r_ent"]["mean"] for k, _, _ in order]
    r_lo = [ms[k]["r_ent"]["mean"] - ms[k]["r_ent"]["ci_low"] for k, _, _ in order]
    r_hi = [ms[k]["r_ent"]["ci_high"] - ms[k]["r_ent"]["mean"] for k, _, _ in order]

    ax_a.bar(x, r_m, width=0.56, color=colors, alpha=0.88, edgecolor="black", linewidth=0.5)
    ax_a.errorbar(x, r_m, yerr=[r_lo, r_hi], fmt="none", ecolor="black", elinewidth=1.0, capsize=3.0, zorder=4)
    ax_a.axhline(0.0, color="#444444", linewidth=0.7)
    ax_a.set_xticks(x)
    ax_a.set_xticklabels(labels, rotation=20, ha="right")
    ax_a.set_title("A. Uma et al. Entropy Pearson Correlation (Improper)", fontweight="bold")
    ax_a.set_ylabel("Held-out Shannon entropy Pearson $r(H(q), H(\\hat{p}_B))$;\nhigher appears better")
    ax_a.set_xlabel("Forecaster (95% image-group bootstrap interval, N = 600)")
    lo_y = min(ms[k]["r_ent"]["ci_low"] for k, _, _ in order)
    hi_y = max(ms[k]["r_ent"]["ci_high"] for k, _, _ in order)
    y_br = max(r_m[0] + r_hi[0], r_m[1] + r_hi[1]) + 0.17
    ax_a.set_ylim(min(-0.20, lo_y - 0.10), max(1.26, y_br + 0.14))
    for xi, mv, lo_e, hi_e in zip(x, r_m, r_lo, r_hi):
        if mv >= 0:
            ax_a.text(xi, mv + hi_e + 0.03, f"{mv:.3f}", ha="center", va="bottom", fontsize=6.8)
        else:
            ax_a.text(xi, mv - lo_e - 0.04, f"{mv:.3f}", ha="center", va="top", fontsize=6.8)

    ax_a.plot([0, 0, 1, 1], [y_br - 0.03, y_br, y_br, y_br - 0.03], color="#222222", lw=0.85)
    ax_a.text(0.5, y_br + 0.025, "Exact tie (diff = 0.000)", ha="center", va="bottom", fontsize=6.8)
    ax_a.grid(True, which="major", alpha=0.35)
    ax_a.set_axisbelow(True)

    # Panel B: Strictly Proper Single-Rating Multiclass Brier Score
    b_m = [ms[k]["brier_single"]["mean"] for k, _, _ in order]
    b_lo = [ms[k]["brier_single"]["mean"] - ms[k]["brier_single"]["ci_low"] for k, _, _ in order]
    b_hi = [ms[k]["brier_single"]["ci_high"] - ms[k]["brier_single"]["mean"] for k, _, _ in order]

    ax_b.bar(x, b_m, width=0.56, color=colors, alpha=0.88, edgecolor="black", linewidth=0.5)
    ax_b.errorbar(x, b_m, yerr=[b_lo, b_hi], fmt="none", ecolor="black", elinewidth=1.0, capsize=3.0, zorder=4)
    ax_b.axhline(ms["Constant-Base"]["brier_single"]["mean"], color="#7f7f7f", linestyle="--", linewidth=0.9, zorder=2)
    ax_b.set_xticks(x)
    ax_b.set_xticklabels(labels, rotation=20, ha="right")
    ax_b.set_title("B. Single-Rating Multiclass Brier Score (Proper)", fontweight="bold")
    ax_b.set_ylabel("Held-out single-rating multiclass Brier score [0, 2];\nlower is better")
    ax_b.set_xlabel("Forecaster (95% image-group bootstrap interval, N = 600)")
    ymax_b = max(ms[k]["brier_single"]["ci_high"] for k, _, _ in order)
    ax_b.set_ylim(0.0, ymax_b * 1.16)
    for xi, mv, hi_e in zip(x, b_m, b_hi):
        ax_b.text(xi, mv + hi_e + ymax_b * 0.02, f"{mv:.3f}", ha="center", va="bottom", fontsize=6.8)
    ax_b.grid(True, which="major", alpha=0.35)
    ax_b.set_axisbelow(True)

    fig.tight_layout(w_pad=1.4)
    for ext in ("pdf", "svg", "png"):
        fig.savefig(RESULTS_DIR / f"fig_exp84_entropy_corr_improper.{ext}")
    plt.close(fig)
    print("Wrote fig_exp84_entropy_corr_improper.{pdf,svg,png}")


if __name__ == "__main__":
    main()
