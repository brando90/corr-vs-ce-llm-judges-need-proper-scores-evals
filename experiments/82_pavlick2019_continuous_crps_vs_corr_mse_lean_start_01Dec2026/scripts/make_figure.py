#!/usr/bin/env python3
"""Generate Figure 1 for Experiment 82 from committed results/exp82_results.json."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = ROOT / "results"
JSON_PATH = RESULTS_DIR / "exp82_results.json"

plt.rcParams.update(
    {
        "font.family": "STIXGeneral",
        "mathtext.fontset": "stix",
        "font.size": 8.0,
        "axes.titlesize": 8.5,
        "axes.labelsize": 8.0,
        "xtick.labelsize": 7.2,
        "ytick.labelsize": 7.2,
        "legend.fontsize": 6.8,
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
    da = payload["design_a"]["methods"]
    db = payload["design_b"]["methods"]

    fig, (ax_a, ax_b) = plt.subplots(1, 2, figsize=(7.0, 3.05))

    # ---------------- Panel A: Design A ----------------
    order_a = [
        ("Oracle-Emp", "Oracle-Emp\n(empirical)", "#1f77b4"),
        ("Oracle-Gauss", "Oracle-Gauss\n(Gaussian)", "#2ca02c"),
        ("Point-Mean", "Point-Mean\n(mean delta)", "#ff7f0e"),
        ("Sampled-1", "Sampled-1\n(single draw)", "#9467bd"),
        ("Constant-Base", "Constant-Base\n(marginal)", "#7f7f7f"),
    ]
    x_a = np.arange(len(order_a))
    means_a = [da[k]["crps_single"]["mean"] for k, _, _ in order_a]
    lo_a = [da[k]["crps_single"]["mean"] - da[k]["crps_single"]["ci_low"] for k, _, _ in order_a]
    hi_a = [da[k]["crps_single"]["ci_high"] - da[k]["crps_single"]["mean"] for k, _, _ in order_a]
    colors_a = [c for _, _, c in order_a]

    ax_a.bar(x_a, means_a, width=0.56, color=colors_a, alpha=0.88, edgecolor="black", linewidth=0.5)
    ax_a.errorbar(
        x_a,
        means_a,
        yerr=[lo_a, hi_a],
        fmt="none",
        ecolor="black",
        elinewidth=1.0,
        capsize=3.0,
        zorder=4,
    )
    ax_a.axhline(
        da["Constant-Base"]["crps_single"]["mean"],
        color="#7f7f7f",
        linestyle="--",
        linewidth=0.9,
        zorder=2,
    )
    ax_a.set_xticks(x_a)
    ax_a.set_xticklabels([lbl for _, lbl, _ in order_a], rotation=20, ha="right")
    ax_a.set_title("A. Design A: Disjoint Rating Split (N = 496)", fontweight="bold")
    ax_a.set_ylabel("Held-out single-rating Continuous Ranked\nProbability Score (CRPS); lower is better")
    ax_a.set_xlabel("Forecast family (95% premise-clustered bootstrap CI)")
    ymax_a = max(da[k]["crps_single"]["ci_high"] for k, _, _ in order_a)
    ax_a.set_ylim(0.0, ymax_a * 1.38)
    for xi, m_val, hi_val in zip(x_a, means_a, hi_a):
        ax_a.text(xi, m_val + hi_val + ymax_a * 0.025, f"{m_val:.2f}", ha="center", va="bottom", fontsize=6.8)

    # Bracket cleanly above all bars and dashed line
    y_br = ymax_a * 1.15
    ax_a.plot([0, 0, 2, 2], [y_br - ymax_a * 0.03, y_br, y_br, y_br - ymax_a * 0.03], color="#222222", lw=0.85)
    ax_a.text(
        1.05,
        y_br + ymax_a * 0.025,
        r"Identical $r$, $\rho$, $\tau_b$, MSE",
        ha="center",
        va="bottom",
        fontsize=6.8,
        color="#222222",
    )
    ax_a.grid(True, which="major", alpha=0.35)
    ax_a.set_axisbelow(True)

    # ---------------- Panel B: Design B ----------------
    order_b = [
        ("Dist-CE-bins", "Dist-CE-bins", "#1f77b4"),
        ("MSE-cal", "MSE-cal", "#17becf"),
        ("Pearson-cal", "Pearson-cal", "#2ca02c"),
        ("MSE-linear", "MSE-linear", "#ff7f0e"),
        ("Pearson-linear-aff", "Pearson-aff*", "#e377c2"),
        ("Pearson-linear", "Pearson-linear", "#d62728"),
        ("Constant-Base", "Constant-Base", "#7f7f7f"),
    ]
    x_b = np.arange(len(order_b))
    means_b = [db[k]["crps_single"]["mean"] for k, _, _ in order_b]
    lo_b = [db[k]["crps_single"]["mean"] - db[k]["crps_single"]["ci_low"] for k, _, _ in order_b]
    hi_b = [db[k]["crps_single"]["ci_high"] - db[k]["crps_single"]["mean"] for k, _, _ in order_b]
    colors_b = [c for _, _, c in order_b]

    ax_b.bar(x_b, means_b, width=0.58, color=colors_b, alpha=0.88, edgecolor="black", linewidth=0.5)
    ax_b.errorbar(
        x_b,
        means_b,
        yerr=[lo_b, hi_b],
        fmt="none",
        ecolor="black",
        elinewidth=1.0,
        capsize=3.0,
        zorder=4,
    )
    ax_b.axhline(
        db["Constant-Base"]["crps_single"]["mean"],
        color="#7f7f7f",
        linestyle="--",
        linewidth=0.9,
        zorder=2,
        label="Fold Constant-Base mean",
    )
    ax_b.set_xticks(x_b)
    ax_b.set_xticklabels([lbl for _, lbl, _ in order_b], rotation=22, ha="right")
    ax_b.set_title("B. Design B: 5-Fold Premise-Disjoint Text Heads", fontweight="bold")
    ax_b.set_ylabel("Held-out single-rating Continuous Ranked\nProbability Score (CRPS); lower is better")
    ax_b.set_xlabel("Text head (*secondary OLS-rescaled Pearson; 95% CI)")
    ymax_b = max(db[k]["crps_single"]["ci_high"] for k, _, _ in order_b)
    ax_b.set_ylim(0.0, ymax_b * 1.16)
    for xi, m_val, hi_val in zip(x_b, means_b, hi_b):
        ax_b.text(xi, m_val + hi_val + ymax_b * 0.02, f"{m_val:.2f}", ha="center", va="bottom", fontsize=6.6)
    ax_b.grid(True, which="major", alpha=0.35)
    ax_b.set_axisbelow(True)

    fig.tight_layout(w_pad=1.4)
    for ext in ("pdf", "svg", "png"):
        out_path = RESULTS_DIR / f"fig_exp82_crps_pavlick.{ext}"
        fig.savefig(out_path)
    plt.close(fig)
    print("Wrote fig_exp82_crps_pavlick.{pdf,svg,png}")


if __name__ == "__main__":
    main()
