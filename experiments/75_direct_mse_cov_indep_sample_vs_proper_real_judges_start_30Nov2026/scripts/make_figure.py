"""Plot the two held-out comparisons from the Experiment 75 main split."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

EXP_DIR = Path(__file__).resolve().parent.parent
MAIN_JSON = EXP_DIR / "results" / "real_judges_main.json"
OUT_STEM = EXP_DIR / "figures" / "fig1_real_judges_mse_cov_indep_proper"

# Both panels use the same method offsets, colors and shapes.
METHODS = [
    ("pearson_fit", "Pearson fit", "#bd2025", "o"),
    ("cov_fit", "Covariance fit", "#7954a0", "s"),
    ("indep_sample_mse_fit", "Independent-draw MSE fit", "#945634", "^"),
    ("scalar_mse_fit", "Scalar MSE fit", "#176ba0", "D"),
    ("proper_fit", "Proper fit (B)", "#268238", "P"),
]
CONTRASTS = {
    "scalar_mse_fit": "H3_scalar_mse_minus_proper_on_primary",
    "indep_sample_mse_fit": "H4_indep_mse_minus_proper_on_primary",
}


def main() -> None:
    sets = json.loads(MAIN_JSON.read_text())["sets"]
    rows = np.arange(len(sets))
    labels = []
    for entry in sets:
        name = entry["label"].removeprefix("ChaosNLI ")
        score = {"brier": "Brier", "nrps": "nRPS"}[entry["primary"]]
        labels.append(f"{name}\n{score}, {entry['K']} classes")

    plt.rcParams.update({"font.size": 8.5, "legend.fontsize": 8, "axes.axisbelow": True, "pdf.fonttype": 42})
    fig, (risk, predictive) = plt.subplots(
        1, 2, sharey=True, figsize=(7.1, 3.55), layout="constrained",
    )
    for (method, label, color, marker), offset in zip(METHODS, np.linspace(-0.30, 0.30, len(METHODS))):
        pos = rows + offset
        metrics = [s["methods"][method] for s in sets]
        predictive.scatter([m["r2_mean"] for m in metrics], pos, label=label,
                           marker=marker, s=22, color=color, zorder=3)
        if method == "pearson_fit":
            for m, y in zip(metrics, pos):
                predictive.plot([m["r2_mean"], m["r_sq"]], [y, y], lw=1, color=color, zorder=2)
            predictive.scatter([m["r_sq"] for m in metrics], pos, marker="o", s=48,
                               edgecolors=color, facecolors="none", linewidths=1,
                               label=r"Pearson fit $r^2$ (B)", zorder=4)
        if method == "proper_fit":
            continue
        diffs = np.array([m["primary"] - s["methods"]["proper_fit"]["primary"]
                          for m, s in zip(metrics, sets)])
        if method in CONTRASTS:
            ci = [s["diffs"][CONTRASTS[method]] for s in sets]
            errors = [diffs - [d["lo"] for d in ci], [d["hi"] for d in ci] - diffs]
            # The scalar-MSE intervals are narrower than the marker at print size.
            risk.errorbar(diffs, pos, xerr=errors, fmt="none", ecolor=color,
                          elinewidth=1, capsize=2, capthick=0.7, zorder=4 if method == "scalar_mse_fit" else 2)
        risk.scatter(diffs, pos, marker=marker, s=22, edgecolors=color,
                     facecolors="none" if method == "scalar_mse_fit" else color, zorder=3)

    risk.set_yticks(rows, labels)
    risk.set_ylim(rows[-1] + 0.46, -0.46)
    risk.set_title("A. Distribution forecasts", fontsize=9, loc="left")
    predictive.set_title("B. Mean rating forecasts", fontsize=9, loc="left")
    risk.set_xlabel("Held-out primary risk difference\n(fitted minus proper; positive favors proper)")
    predictive.set_xlabel("Held-out item-mean predictive $R^2$\n(higher is better)")
    for ax in (risk, predictive):
        ax.axvline(0, color="0.2", linestyle="--", linewidth=0.8)
        ax.grid(True, linestyle=":", alpha=0.65)
    risk.set_xticks([0.0, 0.1, 0.2, 0.3])
    predictive.set_xticks([-2, -1, 0, 1])
    handles, names = predictive.get_legend_handles_labels()
    fig.legend(handles, names, loc="outside upper center", ncols=3, frameon=False,
               columnspacing=1.2, handletextpad=0.35, labelspacing=0.4)

    OUT_STEM.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_STEM.with_suffix(".pdf"), metadata={"CreationDate": None})
    fig.savefig(OUT_STEM.with_suffix(".png"), dpi=220)
    plt.close(fig)


if __name__ == "__main__":
    main()
