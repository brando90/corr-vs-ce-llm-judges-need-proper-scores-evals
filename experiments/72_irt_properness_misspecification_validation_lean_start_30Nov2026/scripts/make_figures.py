"""Generate publication figures for Experiment 72 (all axes have ax.grid(True), full metric+split labels)."""
from __future__ import annotations

import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

EXP = Path(__file__).resolve().parents[1]
RES = EXP / "results"
FIG = EXP / "figures"


def style_ax(ax) -> None:
    ax.grid(True, which="major", alpha=0.45, linestyle="-")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


def make_fig1(syn: dict) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(16.5, 5.2), dpi=180)

    # Panel A: S1 Well-Specified 1D GRM vs S2 Misspecified 2D Brier/nRPS
    ax = axes[0]
    style_ax(ax)
    s1 = syn["S1_well_specified_1d"]
    labels_a = ["Oracle\n(true)", "1D GRM\n(a>0)", "2D MIRT", "Item-only\n(Laplace)", "Base rate"]
    vals_a = [s1["oracle"]["nrps"], s1["grm_1d_pos"]["nrps"], s1["mirt_2d"]["nrps"], s1["item_only"]["nrps"], s1["base_rate"]["nrps"]]
    colors_a = ["#2ca02c", "#1f77b4", "#17becf", "#ff7f0e", "#7f7f7f"]
    bars = ax.bar(range(len(labels_a)), vals_a, color=colors_a, edgecolor="#222222", linewidth=0.7)
    ax.set_xticks(range(len(labels_a)))
    ax.set_xticklabels(labels_a, fontsize=8.5)
    ax.set_ylabel("Held-out test normalized ranked probability\nscore (nRPS, lower = better)", fontsize=9)
    ax.set_title("S1 Well-Specified 1D GRM:\n1D MLE Recovers Near-Oracle Proper Risk")
    for b, v in zip(bars, vals_a):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.004, f"{v:.3f}", ha="center", va="bottom", fontsize=8)
    ax.set_ylim(0, max(vals_a) * 1.18)

    # Panel B: S2 Misspecified 2D (Dual y-axes: Brier left vs System Spearman right)
    ax = axes[1]
    style_ax(ax)
    s2m = syn["S2_misspecified_2d"]["mixed_split"]
    s2x = syn["S2_misspecified_2d"]["cross_domain_math_to_code"]
    cats = ["Mixed Split\n1D IRT (a>0)", "Mixed Split\n2D MIRT", "Math->Code\n1D IRT (a>0)", "Math->Code\n2D MIRT"]
    briers = [s2m["irt_1d_pos"]["brier"], s2m["mirt_2d"]["brier"], s2x["irt_1d_pos"]["brier"], s2x["mirt_2d"]["brier"]]
    spearmans = [s2m["irt_1d_pos"]["sys_spearman"], s2m["mirt_2d"]["sys_spearman"], s2x["irt_1d_pos"]["sys_spearman"], s2x["mirt_2d"]["sys_spearman"]]
    x = np.arange(len(cats))
    w = 0.36
    b1 = ax.bar(x - w / 2, briers, width=w, label="Held-out test Brier score [0,2] (left, lower=better)", color="#d62728", edgecolor="#222222", linewidth=0.7)
    ax.set_xticks(x)
    ax.set_xticklabels(cats, fontsize=8.0)
    ax.set_ylabel("Held-out test Brier score [0,2] (lower = better)", fontsize=8.8, color="#b2182b")
    ax.tick_params(axis="y", colors="#b2182b")
    ax.set_ylim(0, max(briers) * 1.32)

    ax2 = ax.twinx()
    ax2.spines["top"].set_visible(False)
    b2 = ax2.bar(x + w / 2, spearmans, width=w, label="Held-out system Spearman rho [-1,1] (right, higher=better)", color="#4c72b0", edgecolor="#222222", linewidth=0.7)
    ax2.set_ylabel("Held-out system Spearman rho [-1,1] (higher = better)", fontsize=8.8, color="#2166ac")
    ax2.tick_params(axis="y", colors="#2166ac")
    ax2.set_ylim(0, 1.28)

    ax.set_title("S2 Misspecified 2D Evaluation:\nHigh Mixed Spearman (0.96) Hides Item Error & Shift")
    for b, v in zip(b1, briers):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.018, f"{v:.2f}", ha="center", va="bottom", fontsize=7.6, color="#7f0000")
    for b, v in zip(b2, spearmans):
        ax2.text(b.get_x() + b.get_width() / 2, v + 0.018, f"{v:.2f}", ha="center", va="bottom", fontsize=7.6, color="#053061")
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, fontsize=7.2, loc="upper left")

    # Panel C: S4 Shifted Judge Discrimination (right) vs Proper nRPS Skill (left)
    ax = axes[2]
    style_ax(ax)
    s4 = syn["S4_judge_discrimination"]["judges"]
    j_names = [j["judge"].replace("Judge_", "").replace("_", "\n") for j in s4]
    disc = [j["fit_a"] for j in s4]
    skill = [j["nrps_skill"] for j in s4]
    x = np.arange(len(j_names))
    b1 = ax.bar(x + w / 2, skill, width=w, label="nRPS skill vs base rate (left, higher=better, >0 beats)", color="#2ca02c", edgecolor="#222222", linewidth=0.7)
    ax.axhline(0.0, color="black", linewidth=0.9, linestyle="--")
    ax.set_xticks(x)
    ax.set_xticklabels(j_names, fontsize=8.2)
    ax.set_ylabel("Held-out nRPS skill score (higher = better, >0 beats base)", fontsize=8.8, color="#1b7837")
    ax.tick_params(axis="y", colors="#1b7837")
    ax.set_ylim(-0.28, 0.34)

    ax2 = ax.twinx()
    ax2.spines["top"].set_visible(False)
    b2 = ax2.bar(x - w / 2, disc, width=w, label="Fitted IRT discrimination a_j (right, scale-dependent)", color="#9467bd", edgecolor="#222222", linewidth=0.7)
    ax2.set_ylabel("Fitted IRT discrimination a_j (scale-dependent)", fontsize=8.8, color="#542788")
    ax2.tick_params(axis="y", colors="#542788")
    y2_top = max(disc) * 1.28
    ax2.set_ylim((-0.28 / 0.34) * y2_top, y2_top)

    ax.set_title("S4 Threshold-Shifted Judge:\nHighest Discrimination (a=2.50) Has Negative Skill (-0.19)")
    for b, v in zip(b2, disc):
        ax2.text(b.get_x() + b.get_width() / 2, v + 0.05, f"{v:.2f}", ha="center", va="bottom", fontsize=7.6, color="#3f007d")
    for b, v in zip(b1, skill):
        va = "bottom" if v >= 0 else "top"
        dy = 0.012 if v >= 0 else -0.014
        ax.text(b.get_x() + b.get_width() / 2, v + dy, f"{v:+.2f}", ha="center", va=va, fontsize=7.6, color="#00441b")
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, fontsize=7.0, loc="upper right")

    fig.suptitle(
        "Figure 1: Synthetic Controlled IRT Studies (S1 Well-Specified vs S2 2D Misspecified vs S4 Shifted Judge)\n"
        "Penalized MLE (L-BFGS-B, 3 starts, maxiter=400); S3 local-dependence joint Brier 0.450 (1D) vs 0.438 (corr-adjusted)",
        fontsize=10.5, y=1.02
    )
    fig.tight_layout()
    fig.savefig(FIG / "fig1_synthetic_irt_controls_and_misspecification.png", bbox_inches="tight")
    plt.close(fig)


def make_fig2(study_a: dict) -> None:
    datasets = ["dices350", "dices990", "popquorn_offensiveness", "popquorn_politeness"]
    nice = {"dices350": "DICES-350\n(K=3, 123 raters)", "dices990": "DICES-990\n(K=3, 170 raters)",
            "popquorn_offensiveness": "POPQUORN Offens.\n(K=5, 262 raters)", "popquorn_politeness": "POPQUORN Polite.\n(K=5, 506 raters)"}

    fig, axes = plt.subplots(1, 2, figsize=(15.5, 5.4), dpi=180)

    # Panel A: Held-out test nRPS across models on (R_test, I_test)
    ax = axes[0]
    style_ax(ax)
    models = ["base_rate", "item_only", "grm_1d_pos", "grm_1d_unrestricted", "mirt_val_selected"]
    mlabs = ["Base rate", "Item-only", "1D GRM (a>0)", "1D GRM (unres.)", "Val-selected MIRT"]
    mcols = ["#7f7f7f", "#ff7f0e", "#1f77b4", "#6baed6", "#2ca02c"]
    x = np.arange(len(datasets))
    w = 0.15
    for idx_m, (m, lab, col) in enumerate(zip(models, mlabs, mcols)):
        vals = [study_a[d]["models"][m]["nrps"] for d in datasets]
        err_lo = [study_a[d]["models"][m]["nrps"] - study_a[d]["models"][m]["nrps_ci"][0] for d in datasets]
        err_hi = [study_a[d]["models"][m]["nrps_ci"][1] - study_a[d]["models"][m]["nrps"] for d in datasets]
        pos = x + (idx_m - 2) * w
        ax.bar(pos, vals, width=w, label=lab, color=col, edgecolor="#222222", linewidth=0.5,
               yerr=[err_lo, err_hi], capsize=2.5, error_kw={"elinewidth": 1.0})
    ax.set_xticks(x)
    ax.set_xticklabels([nice[d] for d in datasets], fontsize=8.8)
    ax.set_ylabel("Held-out (R_test, I_test) normalized ranked\nprobability score (nRPS, lower = better)", fontsize=9)
    ax.set_title("Study A: Held-Out Test nRPS on Real Multi-Annotator Matrices\n(95% item-clustered bootstrap CIs, B=10,000)")
    ax.legend(fontsize=8.0, loc="upper right")

    # Panel B: Paired differences (Positive = 1D GRM worse / MIRT better; and A1 Item-only minus 1D)
    ax = axes[1]
    style_ax(ax)
    c_keys = ["A1_item_minus_1d", "A2_1d_minus_mirt", "A3_1dunres_minus_mirt"]
    c_labs = [
        "Item-only minus 1D GRM (>0: 1D GRM better)",
        "1D GRM (a>0) minus MIRT (>0: MIRT better)",
        "1D GRM (unres.) minus MIRT (>0: MIRT better)",
    ]
    c_cols = ["#ff7f0e", "#2ca02c", "#17becf"]
    w2 = 0.24
    for idx_c, (ck, cl, col) in enumerate(zip(c_keys, c_labs, c_cols)):
        diffs = [study_a[d]["contrasts"][ck]["diff"] for d in datasets]
        elo = [study_a[d]["contrasts"][ck]["diff"] - study_a[d]["contrasts"][ck]["ci"][0] for d in datasets]
        ehi = [study_a[d]["contrasts"][ck]["ci"][1] - study_a[d]["contrasts"][ck]["diff"] for d in datasets]
        pos = x + (idx_c - 1) * w2
        bars = ax.bar(pos, diffs, width=w2, label=cl, color=col, edgecolor="#222222", linewidth=0.6,
                      yerr=[elo, ehi], capsize=3.0, error_kw={"elinewidth": 1.1})
        for b, dname, v in zip(bars, datasets, diffs):
            ph = study_a[dname]["contrasts"][ck]["p_holm"]
            star = "*" if ph < 0.05 else "ns"
            dy = (ehi[datasets.index(dname)] + 0.001) if v >= 0 else -(elo[datasets.index(dname)] + 0.0015)
            ax.text(b.get_x() + b.get_width() / 2, v + dy, f"{v:+.4f}\n({star})", ha="center",
                    va="bottom" if v >= 0 else "top", fontsize=7.1)
    ax.axhline(0.0, color="black", linewidth=1.0, linestyle="--")
    ax.set_xticks(x)
    ax.set_xticklabels([nice[d] for d in datasets], fontsize=8.8)
    ax.set_ylim(-0.032, 0.082)
    ax.set_ylabel("Held-out (R_test, I_test) nRPS paired difference\n(method A minus method B)", fontsize=9)
    ax.set_title("Study A Paired Contrasts (B=10,000 item-clustered bootstrap, * = Holm p < 0.05)")
    ax.legend(fontsize=7.6, loc="upper right")

    fig.suptitle(
        "Figure 2: Real Multi-Annotator Human Rating Matrices (2x2 Leak-Free Split, Inner-Val L2/Alpha)\n"
        "Penalized MLE (L-BFGS-B, 3 starts, maxiter=400); prior-exposure datasets",
        fontsize=10.5, y=1.02
    )
    fig.tight_layout()
    fig.savefig(FIG / "fig2_real_human_raters_1d_vs_mirt.png", bbox_inches="tight")
    plt.close(fig)


def make_fig3(study_b: dict, study_c: dict) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(17.0, 5.2), dpi=180)

    # Panel A: Study B1 (SummEval) & B2 (Exp 46) - High system Spearman vs proper skill / MIRT vs 1D
    ax = axes[0]
    style_ax(ax)
    b1 = study_b["B1_sumeval"]["within_dist_cv"]
    b1x = study_b["B1_sumeval"]["cross_dim_transfer"]["models"]
    b2 = study_b["B2_exp46_16judges"]["within_dist_cv"]
    b2x = study_b["B2_exp46_16judges"]["cross_benchmark_chaosnli_to_dices"]["models"]

    groups = ["SummEval\nWithin-CV\n(nRPS)", "SummEval\nCross-Dim\n(nRPS)", "Exp46 16J\nWithin-CV\n(Brier)", "Exp46 16J\nChaos->DICES\n(Brier)"]
    v_1d = [b1["grm_1d_pos"]["nrps"], b1x["grm_1d_pos"]["nrps"], b2["irt_2pl_1d_pos"]["brier"], b2x["irt_2pl_1d_pos"]["brier"]]
    v_m3 = [b1["mirt_3d"]["nrps"], b1x["mirt_3d"]["nrps"], b2["mirt_2pl_3d"]["brier"], b2x["mirt_2pl_3d"]["brier"]]
    sp_1d = [b1["grm_1d_pos"]["sys_spearman"], b1x["grm_1d_pos"]["sys_spearman"], b2["irt_2pl_1d_pos"]["sys_spearman"], b2x["irt_2pl_1d_pos"]["sys_spearman"]]

    x = np.arange(len(groups))
    w = 0.27
    bars1 = ax.bar(x - w, v_1d, width=w, label="1D IRT (a>0) proper risk (left, lower=better)", color="#1f77b4", edgecolor="#222222", linewidth=0.6)
    bars2 = ax.bar(x, v_m3, width=w, label="3D MIRT proper risk (left, lower=better)", color="#2ca02c", edgecolor="#222222", linewidth=0.6)
    ax.set_xticks(x)
    ax.set_xticklabels(groups, fontsize=8.0)
    ax.set_ylabel("Held-out proper risk (nRPS or Brier, lower = better)", fontsize=8.8, color="#1f4e79")
    ax.tick_params(axis="y", colors="#1f4e79")
    ax.set_ylim(0, max(v_1d) * 1.38)

    ax2 = ax.twinx()
    ax2.spines["top"].set_visible(False)
    bars3 = ax2.bar(x + w, sp_1d, width=w, label="1D IRT system Spearman rho [-1,1] (right, higher=better)", color="#ff7f0e", edgecolor="#222222", linewidth=0.6)
    ax2.set_ylabel("Held-out system Spearman rho [-1,1] (higher = better)", fontsize=8.8, color="#b35900")
    ax2.tick_params(axis="y", colors="#b35900")
    ax2.set_ylim(0, 1.28)
    ax.set_title("Study B: Real LLM/System Benchmarks\nHigh Within-CV Spearman vs MIRT & Transfer")
    for bset, target_ax, col in ((bars1, ax, "#1f4e79"), (bars2, ax, "#145a32"), (bars3, ax2, "#804000")):
        for b in bset:
            v = b.get_height()
            target_ax.text(b.get_x() + b.get_width() / 2, v + 0.012, f"{v:.2f}", ha="center", va="bottom", fontsize=7.0, color=col)
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, fontsize=6.9, loc="upper left")

    # Panel B: Study B1 Local Independence Audit on SummEval
    ax = axes[1]
    style_ax(ax)
    li = study_b["B1_sumeval"]["local_independence_audit"]
    b_labs = ["1D GRM\nProduct", "Gaussian\nCopula 1D", "Platt\nRecal. 1D", "Train Emp.\nItem Rate"]
    b_vals = [li["joint_brier_1d_local_indep"], li["joint_brier_gaussian_copula"], li["joint_brier_platt_1d"], li["joint_brier_item_emp"]]
    b_cols = ["#d62728", "#17becf", "#2ca02c", "#9467bd"]
    bars = ax.bar(range(4), b_vals, color=b_cols, edgecolor="#222222", linewidth=0.7)
    ax.set_xticks(range(4))
    ax.set_xticklabels(b_labs, fontsize=8.0)
    ax.set_ylabel("Held-out test joint Brier score for\nP(all 4 dims >= 4) (lower = better)", fontsize=9)
    ax.set_title(f"Study B1 SummEval Local Independence Audit\nMean resid. r={li['mean_pairwise_resid_corr']:+.3f} "
                 f"[{li['resid_corr_ci'][0]:+.3f}, {li['resid_corr_ci'][1]:+.3f}]")
    for b, v in zip(bars, b_vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.008, f"{v:.4f}", ha="center", va="bottom", fontsize=7.7)
    ax.set_ylim(0, max(b_vals) * 1.2)

    # Panel C: Study C Frontier Judges on DICES-350 (IRT discrimination vs held-out nRPS Skill)
    ax = axes[2]
    style_ax(ax)
    sc = study_c["dices350"]["judges"]
    short = {"gpt-6-astra": "Astra", "claude-opus-5-5": "Opus", "kimi-k3": "Kimi", "glm-5.3": "GLM", "deepseek-v4.1-flash": "DeepSeek"}
    x_a = [j["irt_a_te"] for j in sc]
    y_sk = [j["nrps_skill"] for j in sc]
    y_cal = [j["cal_nrps_skill"] for j in sc]
    names = [short.get(j["judge"], j["judge"]) for j in sc]
    ax.scatter(x_a, y_sk, s=85, color="#d62728", label="Raw judge held-out nRPS skill", zorder=4)
    ax.scatter(x_a, y_cal, s=85, marker="^", color="#2ca02c", label="Train-recalibrated held-out nRPS skill", zorder=4)
    offsets = {"Astra": (-30, 6), "Opus": (7, -3), "Kimi": (7, -2), "GLM": (7, -3), "DeepSeek": (-54, -3)}
    for nm, xa, ys, yc in zip(names, x_a, y_sk, y_cal):
        ax.plot([xa, xa], [ys, yc], color="#888888", linestyle=":", linewidth=1.2, zorder=3)
        ax.annotate(nm, (xa, ys), textcoords="offset points", xytext=offsets.get(nm, (6, -3)), fontsize=8.2)
    ax.axhline(0.0, color="black", linewidth=0.9, linestyle="--")
    ax.set_xlim(0.48, 1.15)
    ax.set_ylim(-0.155, 0.125)
    ax.set_xlabel("Test-split descriptive IRT-GRM discrimination a_j (fit on I_test vs human theta)", fontsize=8.4)
    ax.set_ylabel("Held-out test nRPS skill score vs base\n(higher = better, >0 beats base)", fontsize=9)
    ax.set_title("Study C (DICES-350 Frontier Judges):\nHigh Discrimination Masks Negative Raw Skill")
    ax.legend(fontsize=7.5, loc="center right")

    fig.suptitle(
        "Figure 3: Real LLM Evaluation & Judge Validation (SummEval, Exp 46 16-Judge Panel, DICES-350 Frontier Judges)\n"
        "Penalized MLE (L-BFGS-B, 3 starts, maxiter=400); B=10,000 item/article/group-clustered bootstrap",
        fontsize=10.5, y=1.02
    )
    fig.tight_layout()
    fig.savefig(FIG / "fig3_real_llm_eval_and_judge_ruler.png", bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    FIG.mkdir(parents=True, exist_ok=True)
    syn = json.loads((RES / "synthetic_irt_results.json").read_text())
    study_a = json.loads((RES / "real_study_a.json").read_text())
    study_b = json.loads((RES / "real_study_b.json").read_text())
    study_c = json.loads((RES / "real_study_c.json").read_text())
    make_fig1(syn)
    make_fig2(study_a)
    make_fig3(study_b, study_c)
    print("Generated 3 figures in", FIG)


if __name__ == "__main__":
    main()
