#!/usr/bin/env python3
"""Generate Figure 1 for the blog post:
Panel A: Pearson r vs. regression R^2 under affine scale/offset shifts f = aY + b.
Panel B: Real held-out test proper-risk gap from Experiment 69 (five frontier judges x five sets).

Saves identical PNGs to:
- experiments/73_r2_vs_mse_vs_corr_decomposition_lean_start_30Nov2026/results/fig1_r2_vs_corr_and_real_judges.png
- ~/brandomiranda/assets/corr_cov_mse_r2/r2_vs_corr_and_real_judges.png
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.axes import Axes
import numpy as np


REPO_ROOT = Path(__file__).resolve().parents[3]
EXP69_JSON = (
    REPO_ROOT
    / "experiments"
    / "69_corr_vs_proper_fit_real_judges_adversarial_laws_lean_start_30Nov2026"
    / "results"
    / "real_data_main.json"
)
EXP73_PNG = (
    Path(__file__).resolve().parent.parent
    / "results"
    / "fig1_r2_vs_corr_and_real_judges.png"
)
BLOG_PNG = Path.home() / "brandomiranda" / "assets" / "corr_cov_mse_r2" / "r2_vs_corr_and_real_judges.png"

DATASET_NAMES = {
    "chaosnli_mnli": "ChaosNLI MNLI-m",
    "dices350": "DICES-350",
    "dices990": "DICES-990 subset",
    "chaosnli_snli": "ChaosNLI SNLI",
    "chaosnli_alphanli": "ChaosNLI alphaNLI",
}


ORANGE = "#AD4900"
BLUE = "#006DA8"
GREEN = "#007A57"


def draw_affine_scores(ax: Axes) -> None:
    a = np.arange(10, 281) / 100
    ax.axhline(0, color="0.4", linestyle=":", linewidth=1)
    ax.plot(a, np.ones_like(a), color=ORANGE, linestyle="--", linewidth=2.3,
             label=r"Pearson $r$, any $b$")
    ax.plot(a, 1 - (a - 1) ** 2, color=BLUE, linewidth=2.3,
             label=r"Regression $R^2$, $b=0$")
    ax.plot(a, -(a - 1) ** 2, color=GREEN, linestyle="-.", linewidth=2.3,
             label=r"Regression $R^2$, $b=1$")
    ax.scatter([1], [1], color=BLUE, zorder=5, s=32)
    ax.annotate("Exact prediction\n" + r"$a=1,\ b=0$", xy=(1, 0.98),
                 xytext=(1, 0.35), ha="center", va="center", fontsize=9,
                 arrowprops={"arrowstyle": "->", "color": BLUE})
    ax.text(2.76, 0.08, "Mean baseline\n" + r"($R^2=0$)", ha="right", va="bottom", fontsize=9)
    ax.set_title("A. Scale and offset change $R^2$ while Pearson $r$ stays at 1",
                  loc="left", fontsize=12)
    ax.set_xlabel(r"Positive scale $a$ in $f=aY+b$ for equally likely $Y=-1,+1$")
    ax.set_ylabel("Population Pearson $r$ or regression $R^2$")
    ax.set_xlim(a[0], a[-1])
    ax.set_ylim(-3.45, 1.3)
    ax.set_yticks([-3, -2, -1, 0, 1])
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.24),
               ncol=3, fontsize=9, frameon=False, columnspacing=1.25)
    ax.grid(True, alpha=0.3)


def draw_test_risk_differences(ax: Axes, rows: list[dict]) -> None:
    y = np.arange(len(rows))[::-1]
    ax.axvline(0, color="0.25", linewidth=1.2)
    comparisons = [
        ("C1_pearson_minus_proper", 0.17, "o", ORANGE, "Pearson fit"),
        ("C2_corr_ls_tilt_minus_proper", -0.17, "s", BLUE,
         "Pearson fit with least squares and tilt"),
    ]
    for key, offset, marker, color, label in comparisons:
        diffs = [row["diffs"][key] for row in rows]
        estimates = np.array([d["estimate"] for d in diffs])
        lower = np.array([d["lo"] for d in diffs])
        upper = np.array([d["hi"] for d in diffs])
        ax.errorbar(estimates, y + offset, xerr=[estimates - lower, upper - estimates],
                     fmt=marker, color=color, elinewidth=1.6, capsize=3,
                     markersize=4.0, label=label)
        for yi, estimate, high in zip(y + offset, estimates, upper):
            ax.annotate(f"{estimate:+.4f}", (high, yi), xytext=(4, 0),
                         textcoords="offset points", va="center", fontsize=9, color=color)

    ax.set_yticks(y, [
        f"{DATASET_NAMES[row['dataset']]}\n"
        f"{row['K']} levels · {row['n_test']} test items"
        for row in rows
    ], fontsize=9)
    ax.set_ylim(-0.48, y[0] + 0.48)
    ax.set_xlim(-0.008, 0.179)
    ax.set_xticks(np.arange(0, 0.161, 0.04))
    ax.set_title("B. Recalibration leaves a gap on four three-level test sets",
                  loc="left", fontsize=12)
    ax.set_xlabel("Held-out test Brier score or normalized ranked probability score\n"
                   "Indicated fit minus proper-score fit (positive favors the proper-score fit)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.25),
               ncol=2, frameon=False, fontsize=9, columnspacing=1.2)
    ax.grid(True, alpha=0.3)


def main() -> None:
    data = json.loads(EXP69_JSON.read_text())
    by_name = {row["dataset"]: row for row in data["sets"]}
    rows = [by_name[name] for name in DATASET_NAMES]

    # Stacked panels keep the type legible within the blog's 740 px column.
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7.0, 8.3),
                                   gridspec_kw={"height_ratios": [0.85, 1.0]})
    draw_affine_scores(ax1)
    draw_test_risk_differences(ax2, rows)
    fig.tight_layout(h_pad=2.0)
    fig.text(0.5, -0.005,
             "ChaosNLI uses Brier score (0 to 2). DICES uses normalized ranked probability score (0 to 1).\n"
             f"Bars give 95% percentile intervals from {data['bootstrap_draws']:,} paired bootstrap draws,\n"
             "resampling test images in ChaosNLI SNLI and test items elsewhere.",
             ha="center", va="top", fontsize=9)

    EXP73_PNG.parent.mkdir(parents=True, exist_ok=True)
    BLOG_PNG.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(EXP73_PNG, dpi=200, bbox_inches="tight")
    shutil.copyfile(EXP73_PNG, BLOG_PNG)
    plt.close(fig)
    print(f"Wrote {EXP73_PNG}")
    print(f"Wrote {BLOG_PNG}")


if __name__ == "__main__":
    main()
