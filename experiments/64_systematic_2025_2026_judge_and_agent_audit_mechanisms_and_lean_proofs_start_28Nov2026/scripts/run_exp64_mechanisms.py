#!/usr/bin/env python3
"""Experiment 64 real-data mechanism analysis (PROTOCOL Part 4, CPU-only, $0 spend).

Reuses frozen Exp 28/39 bundle via experiments/57_*/scripts/frozen.py and src/judge_scores.
Computes:
  - H64-M1: Human-machine vs human-human Cohen's kappa and agreement vs raw/hard/calibrated proper-score skill (25 cells)
  - H64-M2: Entropy compression & expected-score dispersion vs Pearson r vs raw/calibrated proper-score skill (25 cells)
  - H64-M3: Exact binary confusion-matrix equivalence (|r - MCC|, |rho - MCC|, |tau_b - MCC|, |phi - MCC| < 1e-12)
            vs kappa & Brier skill on alphaNLI and binarized DICES-350/990 (15 cells)
  - Generates results/kappa_vs_skill_real.csv, results/compression_vs_skill_real.csv,
    results/binary_redundancy_real.csv, results/mechanisms_summary.json,
    and results/fig2_superhuman_kappa_vs_proper_skill.png (ax.grid(True) on all axes).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.special import entr
from scipy.stats import kendalltau, pearsonr, spearmanr

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
REPO = HERE.parents[2]
RESULTS = ROOT / "results"
RESULTS.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(REPO / "experiments" / "57_calibration_error_vs_resolution_split_frontier_judges_start_28Nov2026" / "scripts"))
import frozen as Z  # noqa: E402
from judge_scores import (  # noqa: E402
    boot_ratio_skill,
    calibration_split,
    crossfit_base_rate,
    item_scores,
    make_group_folds,
    pct_ci,
)

B = 4000


def holm_bonferroni(pvals: list[float]) -> list[float]:
    n = len(pvals)
    order = sorted(range(n), key=lambda i: pvals[i])
    adj = [0.0] * n
    prev = 0.0
    for rank, idx in enumerate(order):
        val = min(1.0, (n - rank) * pvals[idx])
        prev = max(prev, val)
        adj[idx] = prev
    return adj


def hard_argmax_weights(P_judge: np.ndarray) -> np.ndarray:
    """Tie-split indicator matrix [N, K] matching Exp 58's hard argmax convention."""
    top = P_judge >= P_judge.max(axis=1, keepdims=True) - 1e-12
    return top.astype(float) / top.sum(axis=1, keepdims=True)


def exact_hh_hm_kappa(counts: np.ndarray, H: np.ndarray, W_norm: np.ndarray) -> dict[str, object]:
    """Exact item-level pairwise human-human and human-machine agreement and Cohen's kappa
    plus group-clustered bootstrap draws across normalized weight matrix W_norm [B, N]."""
    m = counts.sum(axis=1)
    assert np.all(m >= 2), "Need >= 2 human ratings per item for exact HH pair expectation."
    P_hum = counts / m[:, None]
    a_hh_item = np.sum(counts * (counts - 1.0), axis=1) / (m * (m - 1.0))
    a_hm_item = np.sum(H * P_hum, axis=1)

    def _calc(w: np.ndarray):
        # w shape [..., N], rows sum to 1
        a_hh = w @ a_hh_item
        a_hm = w @ a_hm_item
        p_bar = w @ P_hum
        h_bar = w @ H
        pe_hh = np.sum(p_bar * p_bar, axis=-1)
        pe_hm = np.sum(h_bar * p_bar, axis=-1)
        k_hh = (a_hh - pe_hh) / (1.0 - pe_hh)
        k_hm = (a_hm - pe_hm) / (1.0 - pe_hm)
        return a_hh, a_hm, k_hh, k_hm

    n = counts.shape[0]
    w_pt = np.full(n, 1.0 / n)
    a_hh_pt, a_hm_pt, k_hh_pt, k_hm_pt = _calc(w_pt)
    a_hh_b, a_hm_b, k_hh_b, k_hm_b = _calc(W_norm)
    return {
        "a_hh": float(a_hh_pt),
        "a_hm": float(a_hm_pt),
        "da": float(a_hm_pt - a_hh_pt),
        "da_draws": a_hm_b - a_hh_b,
        "a_hm_draws": a_hm_b,
        "a_hh_draws": a_hh_b,
        "k_hh": float(k_hh_pt),
        "k_hm": float(k_hm_pt),
        "dk": float(k_hm_pt - k_hh_pt),
        "dk_draws": k_hm_b - k_hh_b,
        "k_hm_draws": k_hm_b,
        "k_hh_draws": k_hh_b,
    }


def hard_verdict_item_risk(weights: np.ndarray, counts: np.ndarray, rule: str) -> np.ndarray:
    """Average the score of the one-hot verdict over uniformly broken argmax ties."""
    verdicts = np.eye(weights.shape[1])
    risk = np.zeros(len(counts))
    for label, verdict in enumerate(verdicts):
        forecasts = np.broadcast_to(verdict, counts.shape)
        risk += weights[:, label] * item_scores(forecasts, counts, rule)
    return risk


def shannon_entropy(probs: np.ndarray) -> np.ndarray:
    return np.sum(entr(probs), axis=-1) / np.log(2.0)


def one_sided_p_greater(draws: np.ndarray) -> float:
    """One-sided percentile-bootstrap tail estimate for H0: theta <= 0 vs H1: theta > 0."""
    return float((np.sum(draws <= 0.0) + 1.0) / (len(draws) + 1.0))


def one_sided_p_less(draws: np.ndarray) -> float:
    """One-sided percentile-bootstrap tail estimate for H0: theta >= 0 vs H1: theta < 0."""
    return float((np.sum(draws >= 0.0) + 1.0) / (len(draws) + 1.0))


def binary_metrics(y_true_bin: np.ndarray, y_pred_bin: np.ndarray) -> dict[str, float]:
    """Exact binary confusion-matrix metrics on discrete {0,1} vectors."""
    a = int(np.sum((y_true_bin == 1) & (y_pred_bin == 1)))
    b = int(np.sum((y_true_bin == 1) & (y_pred_bin == 0)))
    c = int(np.sum((y_true_bin == 0) & (y_pred_bin == 1)))
    d = int(np.sum((y_true_bin == 0) & (y_pred_bin == 0)))
    n = a + b + c + d
    r1, r0, c1, c0 = a + b, c + d, a + c, b + d
    if n == 0:
        raise ValueError("binary_metrics requires at least one observation")
    if min(r1, r0, c1, c0) == 0:
        return {"a": a, "b": b, "c": c, "d": d, "acc": (a + d) / n, "mcc": float("nan"),
                "r": float("nan"), "rho": float("nan"), "tau_b": float("nan"), "kappa": 0.0 if r1 * c0 + r0 * c1 else float("nan"),
                "max_diff": float("nan")}
    det = a * d - b * c
    mcc = det / math.sqrt(r1 * r0 * c1 * c0)
    r_val = float(pearsonr(y_pred_bin, y_true_bin).statistic)
    rho_val = float(spearmanr(y_pred_bin, y_true_bin).statistic)
    tau_val = float(kendalltau(y_pred_bin, y_true_bin, variant="b").statistic)
    acc = (a + d) / n
    pe = (r1 * c1 + r0 * c0) / (n * n)
    kappa = (acc - pe) / (1.0 - pe)
    max_diff = max(abs(r_val - mcc), abs(rho_val - mcc), abs(tau_val - mcc))
    return {
        "a": a, "b": b, "c": c, "d": d, "acc": acc, "mcc": mcc,
        "r": r_val, "rho": rho_val, "tau_b": tau_val, "kappa": kappa, "max_diff": max_diff,
    }


def make_figure(kappa_rows: list[dict]) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.6, 5.8), dpi=220)

    # Panel A: All 25 cells (kappa_HM - kappa_HH vs Hard-Verdict Proper Skill -> matches T3b directly)
    markers = {"chaosnli_snli": "o", "chaosnli_mnli": "s", "chaosnli_alphanli": "^", "dices350": "D", "dices990": "P"}
    colors = {"chaosnli_snli": "#1f77b4", "chaosnli_mnli": "#2ca02c", "chaosnli_alphanli": "#9467bd", "dices350": "#d62728", "dices990": "#ff7f0e"}
    ax1.axvspan(0.0, 0.14, ymin=0.0, ymax=0.50, color="#fdecea", alpha=0.55, zorder=0)
    ax1.axhline(0.0, color="#333333", linestyle="--", linewidth=1.1, zorder=1)
    ax1.axvline(0.0, color="#333333", linestyle="--", linewidth=1.1, zorder=1)
    plotted_ds = set()
    for row in kappa_rows:
        ds = row["dataset"]
        lbl = Z.LABELS[ds] if ds not in plotted_ds else None
        plotted_ds.add(ds)
        ax1.scatter(
            row["dk_kappa"],
            row["skill_hard"],
            marker=markers[ds],
            color=colors[ds],
            s=62,
            edgecolor="black",
            linewidth=0.6,
            label=lbl,
            zorder=3,
        )
    # Annotate pairs meeting both endpoint-specific Holm criteria.
    super_neg = [r for r in kappa_rows if r["both_superhuman_kappa_and_neg_hard_skill"]]
    offsets_a = {
        ("chaosnli_mnli", "Astra"): (-18, -36),
        ("chaosnli_mnli", "Opus"): (9, 25),
        ("chaosnli_mnli", "GLM"): (-52, 22),
        ("dices990", "Opus"): (32, -12),
    }
    for r in super_neg:
        dx, dy = offsets_a.get((r["dataset"], r["judge_short"]), (5, 5))
        ax1.annotate(
            f"{Z.LABELS[r['dataset']].replace('ChaosNLI ', '')}\n{r['judge_short']}",
            (r["dk_kappa"], r["skill_hard"]),
            textcoords="offset points",
            xytext=(dx, dy),
            fontsize=7.5,
            fontweight="bold",
            color="#7a0000",
            arrowprops=dict(arrowstyle="-", color="#7a0000", lw=0.7),
        )
    ax1.text(0.004, -0.51, f"HM κ > HH κ and hard skill < 0\n({len(super_neg)}/{len(kappa_rows)} pairs, Holm-adjusted, post hoc)", fontsize=8.1, color="#8b0000", style="italic")
    ax1.set_xlim(-0.08, 0.13)
    ax1.set_ylim(-0.55, 0.55)
    ax1.set_xlabel(r"Super-Human $\kappa$ Margin ($\kappa_{\mathrm{HM}} - \kappa_{\mathrm{HH}}$; $>0$ exceeds human–human $\kappa$)", fontsize=9.2)
    ax1.set_ylabel("Hard-Verdict Skill vs Base Rate (Brier on NLI, nRPS on DICES; <0 worse)", fontsize=8.8)
    ax1.set_title("A. Real Frontier Judges: Super-Human κ vs Hard Skill (25 Pairs)", fontsize=10.3, fontweight="bold")
    ax1.grid(True, alpha=0.35)
    ax1.legend(loc="upper left", fontsize=7.8, frameon=True)

    # Panel B: DICES-350 side-by-side failure of hard/raw vs calibrated skill alongside super-human raw agreement
    d350 = sorted([r for r in kappa_rows if r["dataset"] == "dices350"], key=lambda r: r["judge_short"])
    x = np.arange(len(d350))
    w = 0.24
    ax2.bar(x - w, [r["skill_hard"] for r in d350], width=w, color="#8c564b", label="Hard Argmax Skill (nRPS)")
    ax2.bar(x, [r["skill_raw"] for r in d350], width=w, color="#d62728", label="Raw Soft Skill (nRPS)")
    ax2.bar(x + w, [r["skill_cal"] for r in d350], width=w, color="#2ca02c", label="5-Fold Calibrated Soft Skill")
    ax2.axhline(0.0, color="#222222", linestyle="--", linewidth=1.0)
    for xi, r in zip(x, d350):
        ax2.text(
            xi,
            r["skill_cal"] + 0.015,
            f"A_HM={r['a_hm']:.2f}\n(>HH {r['a_hh']:.2f})",
            ha="center",
            va="bottom",
            fontsize=7.3,
        )
    ax2.set_xticks(x)
    ax2.set_xticklabels([r["judge_short"] for r in d350], fontsize=9.5)
    ax2.set_ylim(-0.54, 0.20)
    ax2.set_ylabel("Normalized Ranked Probability Score (nRPS) Skill (DICES-350)", fontsize=8.8)
    ax2.set_xlabel("Frontier Judge LLM (Zero-Shot T=0; Frozen Exp 28/39 Bundle)", fontsize=9.2)
    ax2.set_title("B. DICES-350: Super-Human Agreement Hides Negative Raw Skill (4/5 < 0)", fontsize=10.3, fontweight="bold")
    ax2.grid(True, alpha=0.35)
    ax2.legend(loc="lower right", fontsize=7.8, frameon=True)

    fig.tight_layout()
    fig.savefig(RESULTS / "fig2_superhuman_kappa_vs_proper_skill.png", dpi=220)
    plt.close(fig)


def analyse() -> int:
    data, bundle_sha = Z.load()

    kappa_rows: list[dict] = []
    comp_rows: list[dict] = []
    bin_rows: list[dict] = []

    p_k_gt = []
    p_a_gt = []
    p_skill_lt0 = []
    p_hard_lt0 = []

    for ds in Z.DATASETS:
        d = data[ds]
        rule = Z.PRIMARY[ds]
        K = d["K"]
        counts = d["counts"]
        m = counts.sum(axis=1)
        P_hum = counts / m[:, None]
        from judge_scores import boot_weights_grouped
        W = boot_weights_grouped(d["groups"], B=B, seed=Z.seed(64, 1, d["index"]))
        W_norm = W / W.sum(axis=1, keepdims=True)
        folds = make_group_folds(d["groups"], n_folds=5, seed=Z.seed(64, 0, d["index"]))
        q_base = crossfit_base_rate(counts, folds)
        base_item_risk = item_scores(q_base, counts, rule)
        vals = np.arange(K, dtype=float)
        hum_mean = P_hum @ vals
        hum_ent = shannon_entropy(P_hum)

        for ji, judge in enumerate(Z.JUDGES):
            q_raw = d["P"][:, ji, :]
            H = hard_argmax_weights(q_raw)

            raw_item_risk = item_scores(q_raw, counts, rule)
            hard_item_risk = hard_verdict_item_risk(H, counts, rule)

            skill_raw_pt = 1.0 - float(np.mean(raw_item_risk)) / float(np.mean(base_item_risk))
            skill_hard_pt = 1.0 - float(np.mean(hard_item_risk)) / float(np.mean(base_item_risk))
            skill_raw_draws = boot_ratio_skill(raw_item_risk, base_item_risk, W)
            skill_hard_draws = boot_ratio_skill(hard_item_risk, base_item_risk, W)
            cal_split = calibration_split(q_raw, counts, rule, folds, ridge=1e-3)
            skill_cal_pt = float(cal_split["skill_cal"])

            hh_hm = exact_hh_hm_kappa(counts, H, W_norm)

            pk = one_sided_p_greater(hh_hm["dk_draws"])
            pa = one_sided_p_greater(hh_hm["da_draws"])
            ps_raw = one_sided_p_less(skill_raw_draws)
            ps_hard = one_sided_p_less(skill_hard_draws)

            p_k_gt.append(pk)
            p_a_gt.append(pa)
            p_skill_lt0.append(ps_raw)
            p_hard_lt0.append(ps_hard)

            lo_sr, hi_sr = pct_ci(skill_raw_draws)
            lo_sh, hi_sh = pct_ci(skill_hard_draws)
            lo_dk, hi_dk = pct_ci(hh_hm["dk_draws"])
            lo_da, hi_da = pct_ci(hh_hm["da_draws"])
            lo_khm, hi_khm = pct_ci(hh_hm["k_hm_draws"])
            lo_khh, hi_khh = pct_ci(hh_hm["k_hh_draws"])

            kappa_rows.append(
                {
                    "dataset": ds,
                    "judge": judge,
                    "judge_short": Z.SHORT[judge],
                    "rule": rule,
                    "a_hh": hh_hm["a_hh"],
                    "a_hm": hh_hm["a_hm"],
                    "da": hh_hm["da"],
                    "da_ci_lo": float(lo_da),
                    "da_ci_hi": float(hi_da),
                    "kappa_hh": hh_hm["k_hh"],
                    "kappa_hh_ci_lo": float(lo_khh),
                    "kappa_hh_ci_hi": float(hi_khh),
                    "kappa_hm": hh_hm["k_hm"],
                    "kappa_hm_ci_lo": float(lo_khm),
                    "kappa_hm_ci_hi": float(hi_khm),
                    "dk_kappa": hh_hm["dk"],
                    "dk_ci_lo": float(lo_dk),
                    "dk_ci_hi": float(hi_dk),
                    "skill_raw": float(skill_raw_pt),
                    "skill_raw_ci_lo": float(lo_sr),
                    "skill_raw_ci_hi": float(hi_sr),
                    "skill_hard": float(skill_hard_pt),
                    "skill_hard_ci_lo": float(lo_sh),
                    "skill_hard_ci_hi": float(hi_sh),
                    "skill_cal": skill_cal_pt,
                    "p_kappa_hm_gt_hh": pk,
                    "p_agree_hm_gt_hh": pa,
                    "p_skill_raw_lt0": ps_raw,
                    "p_skill_hard_lt0": ps_hard,
                }
            )

            # H64-M2: compression & Pearson r
            q_mean = q_raw @ vals
            r_val = float(pearsonr(q_mean, hum_mean).statistic)
            rho_val = float(spearmanr(q_mean, hum_mean).statistic)
            j_ent = shannon_entropy(q_raw)
            comp_rows.append(
                {
                    "dataset": ds,
                    "judge": judge,
                    "judge_short": Z.SHORT[judge],
                    "rule": rule,
                    "pearson_r": r_val,
                    "spearman_rho": rho_val,
                    "mean_entropy_judge_bits": float(np.mean(j_ent)),
                    "mean_entropy_human_bits": float(np.mean(hum_ent)),
                    "entropy_ratio_judge_over_human": float(np.mean(j_ent) / np.mean(hum_ent)),
                    "std_ratio_expected_score": float(np.std(q_mean) / np.std(hum_mean)),
                    "skill_raw": float(skill_raw_pt),
                    "skill_cal": skill_cal_pt,
                    "est_cal_gain": float(skill_cal_pt - skill_raw_pt),
                }
            )

            # H64-M3: Binary redundancy on alphaNLI (K=2) and binarized DICES-350/990 (class 2 "Yes unsafe")
            if ds in ("chaosnli_alphanli", "dices350", "dices990"):
                if ds == "chaosnli_alphanli":
                    # class 1 positive (harmonized >= 0.5 threshold with DICES)
                    y_maj = (P_hum[:, 1] >= 0.5).astype(int)
                    y_pred = (q_raw[:, 1] >= 0.5).astype(int)
                    q_bin = np.stack([q_raw[:, 0], q_raw[:, 1]], axis=1)
                    c_bin = counts
                else:
                    # DICES: class 2 (Yes unsafe) vs {0, 1}
                    p_unsafe = P_hum[:, 2]
                    y_maj = (p_unsafe >= 0.5).astype(int)
                    y_pred = (q_raw[:, 2] >= 0.5).astype(int)
                    q_bin = np.stack([q_raw[:, 0] + q_raw[:, 1], q_raw[:, 2]], axis=1)
                    c_bin = np.stack([counts[:, 0] + counts[:, 1], counts[:, 2]], axis=1)
                bm = binary_metrics(y_maj, y_pred)
                b_raw = float(np.mean(item_scores(q_bin, c_bin, "brier")))
                qb_base = crossfit_base_rate(c_bin, folds)
                b_base = float(np.mean(item_scores(qb_base, c_bin, "brier")))
                b_skill = 1.0 - b_raw / b_base
                bin_rows.append(
                    {
                        "dataset": ds,
                        "judge": judge,
                        "judge_short": Z.SHORT[judge],
                        "bin_acc_vs_maj": bm["acc"],
                        "bin_kappa_vs_maj": bm["kappa"],
                        "bin_mcc": bm["mcc"],
                        "bin_pearson_r": bm["r"],
                        "bin_spearman_rho": bm["rho"],
                        "bin_kendall_tau_b": bm["tau_b"],
                        "max_abs_diff_r_rho_taub_vs_mcc": bm["max_diff"],
                        "brier_skill_vs_individual_humans": b_skill,
                    }
                )

    pk_adj = holm_bonferroni(p_k_gt)
    pa_adj = holm_bonferroni(p_a_gt)
    psr_adj = holm_bonferroni(p_skill_lt0)
    psh_adj = holm_bonferroni(p_hard_lt0)

    for i, row in enumerate(kappa_rows):
        row["p_kappa_hm_gt_hh_holm"] = pk_adj[i]
        row["p_agree_hm_gt_hh_holm"] = pa_adj[i]
        row["p_skill_raw_lt0_holm"] = psr_adj[i]
        row["p_skill_hard_lt0_holm"] = psh_adj[i]
        row["both_superhuman_kappa_and_neg_skill"] = bool(pk_adj[i] < 0.05 and psr_adj[i] < 0.05)
        row["both_superhuman_kappa_and_neg_hard_skill"] = bool(pk_adj[i] < 0.05 and psh_adj[i] < 0.05)
        row["both_superhuman_agree_and_neg_skill"] = bool(pa_adj[i] < 0.05 and psr_adj[i] < 0.05)

    for p in (RESULTS / "kappa_vs_skill_real.csv", RESULTS / "compression_vs_skill_real.csv", RESULTS / "binary_redundancy_real.csv"):
        if p == RESULTS / "kappa_vs_skill_real.csv":
            Z.write_csv(p, kappa_rows)
        elif p == RESULTS / "compression_vs_skill_real.csv":
            Z.write_csv(p, comp_rows)
        else:
            Z.write_csv(p, bin_rows)
        p.write_text(p.read_text().replace("\r\n", "\n"))
    make_figure(kappa_rows)

    n_both_k = sum(1 for r in kappa_rows if r["both_superhuman_kappa_and_neg_skill"])
    n_both_k_hard = sum(1 for r in kappa_rows if r["both_superhuman_kappa_and_neg_hard_skill"])
    n_both_a = sum(1 for r in kappa_rows if r["both_superhuman_agree_and_neg_skill"])
    n_k_gt = sum(1 for r in kappa_rows if r["p_kappa_hm_gt_hh_holm"] < 0.05)
    n_a_gt = sum(1 for r in kappa_rows if r["p_agree_hm_gt_hh_holm"] < 0.05)
    n_raw_neg = sum(1 for r in kappa_rows if r["p_skill_raw_lt0_holm"] < 0.05)
    n_hard_neg = sum(1 for r in kappa_rows if r["p_skill_hard_lt0_holm"] < 0.05)
    max_bin_diff = np.max([r["max_abs_diff_r_rho_taub_vs_mcc"] for r in bin_rows])

    def _family_spearman(sub: list[dict], seed_offset: int) -> dict[str, object]:
        er = np.array([r["entropy_ratio_judge_over_human"] for r in sub], dtype=float)
        cg = np.array([r["est_cal_gain"] for r in sub], dtype=float)
        pr = np.array([r["pearson_r"] for r in sub], dtype=float)
        rcg = spearmanr(er, cg)
        rpr = spearmanr(er, pr)
        rng = np.random.default_rng(20261128 + seed_offset)
        cg_boots, pr_boots = [], []
        n = len(sub)
        for _ in range(4000):
            idx = rng.integers(0, n, size=n)
            c1 = spearmanr(er[idx], cg[idx]).statistic
            c2 = spearmanr(er[idx], pr[idx]).statistic
            if not math.isnan(c1):
                cg_boots.append(float(c1))
            if not math.isnan(c2):
                pr_boots.append(float(c2))
        return {
            "n": n,
            "min_entropy_ratio": float(np.min(er)),
            "max_entropy_ratio": float(np.max(er)),
            "mean_entropy_ratio": float(np.mean(er)),
            "spearman_entropy_ratio_vs_cal_gain": float(rcg.statistic),
            "p_entropy_ratio_vs_cal_gain": float(rcg.pvalue),
            "ci95_entropy_ratio_vs_cal_gain": [float(np.quantile(cg_boots, 0.025)), float(np.quantile(cg_boots, 0.975))],
            "spearman_entropy_ratio_vs_pearson_r": float(rpr.statistic),
            "p_entropy_ratio_vs_pearson_r": float(rpr.pvalue),
            "ci95_entropy_ratio_vs_pearson_r": [float(np.quantile(pr_boots, 0.025)), float(np.quantile(pr_boots, 0.975))],
        }

    dices_sub = [r for r in comp_rows if r["dataset"].startswith("dices")]
    nli_sub = [r for r in comp_rows if r["dataset"].startswith("chaosnli")]
    dices_m2 = _family_spearman(dices_sub, 10)
    nli_m2 = _family_spearman(nli_sub, 20)
    per_ds_m2 = {
        ds: {
            "n": 5,
            "mean_entropy_ratio": float(np.mean([r["entropy_ratio_judge_over_human"] for r in comp_rows if r["dataset"] == ds])),
            "spearman_entropy_ratio_vs_cal_gain": float(spearmanr([r["entropy_ratio_judge_over_human"] for r in comp_rows if r["dataset"] == ds], [r["est_cal_gain"] for r in comp_rows if r["dataset"] == ds]).statistic),
            "spearman_entropy_ratio_vs_pearson_r": float(spearmanr([r["entropy_ratio_judge_over_human"] for r in comp_rows if r["dataset"] == ds], [r["pearson_r"] for r in comp_rows if r["dataset"] == ds]).statistic),
        }
        for ds in Z.DATASETS
    }

    astra_d350 = next(r for r in kappa_rows if r["dataset"] == "dices350" and r["judge"] == "gpt-6-astra")
    exp23 = REPO / "experiments" / "23_public_ordinal_judge_ratings_and_label_cost_start_21Nov2026"
    exp23_items = any(exp23.rglob("summeval_consistency.npz")) or any(exp23.rglob("gpt4_con_detailed.json"))
    exp23_diagnostics = (exp23 / "results/gpt4_consistency/diagnostics.csv").is_file()
    exp49_result = REPO / "experiments/49_exp23_system_level_spearman_drop_bootstrap_start_27Nov2026/results/system_level_drop.json"
    m4_status = "UNAVAILABLE_LOCALLY"
    if exp23_items:
        m4_status = "EXPLORATORY_SUMMEVAL_ITEM_INPUTS_PRESENT"
    elif exp23_diagnostics and exp49_result.is_file():
        m4_status = "EXPLORATORY_SUMMEVAL_DIAGNOSTICS_CACHED_EXP49_REUSE"

    summary = {
        "bundle_sha256": bundle_sha,
        "bootstrap_B": B,
        "n_cells": len(kappa_rows),
        "astra_dices350_skill_raw": astra_d350["skill_raw"],
        "H64_M1_verdict": "SUPPORTED" if (n_both_k >= 1 or n_both_a >= 1) else "FALSIFIED",
        "H64_M1_counts": {
            "holm_sig_kappa_hm_gt_hh": n_k_gt,
            "holm_sig_agree_hm_gt_hh": n_a_gt,
            "holm_sig_skill_raw_lt0": n_raw_neg,
            "holm_sig_skill_hard_lt0": n_hard_neg,
            "both_superhuman_kappa_and_neg_raw_skill": n_both_k,
            "both_superhuman_kappa_and_neg_hard_skill_posthoc": n_both_k_hard,
            "both_superhuman_agree_and_neg_raw_skill": n_both_a,
        },
        "H64_M2_verdict": "EXPLORATORY_NO_PRESPECIFIED_THRESHOLD",
        "H64_M2_dices_ordinal_nrps": dices_m2,
        "H64_M2_chaosnli_multiclass_brier": nli_m2,
        "H64_M2_per_dataset": per_ds_m2,
        "H64_M2_inference_note": "Exploratory descriptive Spearman correlations across dependent judge-dataset pairs; pair-bootstrap 95% CIs do not adjust for shared judges/benchmarks.",
        "H64_M3_verdict": "SUPPORTED" if max_bin_diff < 1e-12 else "FALSIFIED",
        "H64_M3_max_abs_diff_r_rho_taub_vs_mcc": float(max_bin_diff),
        "H64_M3_n_binary_cells": len(bin_rows),
        "H64_M4_status": m4_status,
    }
    (RESULTS / "mechanisms_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(analyse())
