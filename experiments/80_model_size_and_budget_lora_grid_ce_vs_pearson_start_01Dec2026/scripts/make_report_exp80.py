#!/usr/bin/env python3
"""Experiment 80: pre-registered verdicts (H80-1..4, success / qualification rules), markdown tables and figures.

Reads results/scored/*.csv (score_exp80.py). Writes results/hypotheses.json, results/tables_main.md, results/tables_full.md
and figures/*.png. Counting rules are the ones fixed in ANALYSIS_CLARIFICATIONS.md Section B before scoring.
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

EXP = Path(__file__).resolve().parent.parent
SC = EXP / "results" / "scored"
FIG = EXP / "figures"
SUITES = ("chaos3", "alpha2", "dices3", "hs2")
K3 = ("chaos3", "dices3", "hs2")
BUDGETS = (16, 64, 256, 1024)
QWEN = ("qwen3_0p6b", "qwen3_1p7b", "qwen3_4b", "qwen3_8b", "qwen3_14b")
LLAMA = ("llama32_3b", "llama31_8b")
MODELS = QWEN + LLAMA
LABEL = {"qwen3_0p6b": "Qwen3-0.6B", "qwen3_1p7b": "Qwen3-1.7B", "qwen3_4b": "Qwen3-4B-Instruct-2507", "qwen3_8b": "Qwen3-8B",
         "qwen3_14b": "Qwen3-14B", "llama32_3b": "Llama-3.2-3B-Instruct", "llama31_8b": "Llama-3.1-8B-Instruct", "qwen3_4b_gen": "Qwen3-4B (sensitivity)"}
PRIMARY = {"chaos3": "brier", "alpha2": "brier", "dices3": "nrps", "hs2": "nrps"}
PNAME = {"brier": "Brier", "nrps": "nRPS"}
SNAME = {"chaos3": "ChaosNLI SNLI+MNLI-m (K=3, unordered)", "alpha2": "ChaosNLI alphaNLI (K=2)", "dices3": "DICES (K=3, ordinal)",
         "hs2": "HelpSteer2 helpfulness (K=5, ordinal)", "chaos3_snli": "ChaosNLI SNLI half", "chaos3_mnli": "ChaosNLI MNLI-m half"}
METH = {"ce_raw": "CE-trained, raw", "pearson_raw": "Pearson-trained, raw", "ce_logit_cal": "CE-trained + (K+2) logit_cal",
        "pearson_logit_cal": "Pearson-trained + (K+2) logit_cal", "ce_scalar_cal": "CE-trained + 1D scalar_cal",
        "pearson_scalar_cal": "Pearson-trained + 1D scalar_cal", "rps_raw": "RPS-trained, raw", "rps_logit_cal": "RPS-trained + logit_cal",
        "base_raw": "untrained base model", "base_logit_cal": "untrained base + logit_cal", "uniform": "uniform forecast",
        "training_histogram": "training-vote histogram"}
STYLE = {"ce_raw": ("#2a78d6", "-", "o"), "pearson_raw": ("#eb6834", "-", "s"),
         "ce_logit_cal": ("#2a78d6", "--", "o"), "pearson_logit_cal": ("#eb6834", "--", "s")}


def rd(path: Path) -> list[dict]:
    with path.open() as f:
        return list(csv.DictReader(f))


def fnum(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return float("nan")


def load():
    scores = rd(SC / "scores.csv")
    fam = rd(SC / "holm_families_F1_F2_F4.csv")
    f3 = rd(SC / "holm_family_F3_slopes.csv")
    surf = rd(SC / "scaling_surfaces.csv") if (SC / "scaling_surfaces.csv").exists() else []
    floors = json.loads((SC / "human_floors.json").read_text())
    S = {(r["model_key"], r["panel"], int(r["b_total"]), r["method"]): r for r in scores}
    Fm = {(r["family"], r["model_key"], r["panel"], int(r["b_total"])): r for r in fam}
    return scores, fam, f3, surf, floors, S, Fm


def truthy(x) -> bool:
    return str(x) == "True"


def verdicts(fam, f3, surf, Fm) -> dict:
    out = {}
    # H80-1
    per = {}
    for s in K3:
        for b in (256, 1024):
            n = sum(truthy(Fm.get(("F1", m, s, b), {}).get("beats")) for m in QWEN)
            per[f"{s}_B{b}"] = n
    b64 = [(m, s) for m in QWEN for s in SUITES if fnum(Fm.get(("F1", m, s, 64), {}).get("diff_comparator_minus_target")) > 0]
    h1 = all(v >= 4 for v in per.values()) and len(b64) >= 15
    out["H80-1"] = {"holds": h1, "qwen_sizes_where_ce_raw_beats_pearson_raw_(need>=4_each)": per,
                    "B64_settings_ce_raw_lower_point_(need>=15_of_20)": len(b64)}
    # H80-2
    counts = {}
    for m in QWEN:
        counts[m] = sum(fnum(Fm.get(("F2", m, s, b), {}).get("diff_comparator_minus_target")) > 0 for s in K3 for b in (256, 1024))
    sizes = [m for m, c in counts.items() if c >= 3]
    slopes = {r["suite"]: fnum(r.get("slope_per_decade")) for r in f3 if r["regime"] == "logit_cal" and r.get("status") == "ok"}
    slope_ok = all(slopes.get(s, float("nan")) >= -0.002 for s in K3)
    out["H80-2"] = {"holds": len(sizes) >= 3 and slope_ok, "cells_ce_logit_cal_lower_point_of_6": counts, "sizes_counting": sizes,
                    "logit_cal_slopes_per_decade": slopes, "slope_condition_(each>=-0.002)": slope_ok}
    # Success rule
    wins = {}
    for m in QWEN:
        wins[m] = sum(truthy(Fm.get(("F2", m, s, b), {}).get("beats")) or truthy(Fm.get(("F4", m, s, b), {}).get("beats"))
                      for s in K3 for b in (256, 1024))
    win_sizes = [m for m, c in wins.items() if c >= 3]
    succ = h1 and len(win_sizes) >= 3 and any(m in win_sizes for m in ("qwen3_8b", "qwen3_14b"))
    out["success_rule"] = {"holds": succ, "H80-1": h1, "cells_won_via_F2_or_F4_of_6": wins, "sizes_counting": win_sizes}
    # Failure / qualification rule
    qual = {}
    for s in SUITES:
        cells = [Fm.get(("F2", m, s, b), {}) for m in ("qwen3_8b", "qwen3_14b") for b in (256, 1024)]
        qual[s] = {"all_4_cells_|diff|<0.003_and_holm_p>=0.05": all(abs(fnum(c.get("diff_comparator_minus_target"))) < 0.003 and fnum(c.get("p_holm")) >= 0.05 for c in cells),
                   "diffs": [round(fnum(c.get("diff_comparator_minus_target")), 5) for c in cells],
                   "p_holm": [round(fnum(c.get("p_holm")), 4) for c in cells]}
    nq = sum(v["all_4_cells_|diff|<0.003_and_holm_p>=0.05"] for v in qual.values())
    out["qualification_rule"] = {"fires": bool(h1 and nq >= 3), "suites_qualifying": nq, "per_suite_(8B,256),(8B,1024),(14B,256),(14B,1024)": qual}
    # H80-3
    h3 = {}
    for fl in ("lovo", "ustat"):
        rows = {(r["suite"], r["method"]): r for r in surf if r["floor"] == fl}
        res = {}
        for meth in ("ce_raw", "ce_logit_cal", "pearson_raw", "pearson_logit_cal"):
            good, bad = [], []
            for s in SUITES:
                r = rows.get((s, meth))
                if r is None:
                    continue
                if fnum(r["beta_N_eff_lo95"]) > 0 and fnum(r["beta_P_eff_lo95"]) > 0 and fnum(r["rel_rmse_excess"]) <= 0.12:
                    good.append(s)
                if not truthy(r["monotone"]) or fnum(r["rel_rmse_excess"]) > 0.15:
                    bad.append(s)
            res[meth] = {"suites_law_fits_(betas_CI>0_and_relRMSE<=0.12)": good, "suites_nonmonotone_or_relRMSE>0.15": bad}
        holds = (len(res["ce_raw"]["suites_law_fits_(betas_CI>0_and_relRMSE<=0.12)"]) >= 3
                 and len(res["ce_logit_cal"]["suites_law_fits_(betas_CI>0_and_relRMSE<=0.12)"]) >= 3
                 and len(res["pearson_raw"]["suites_nonmonotone_or_relRMSE>0.15"]) >= 3)
        h3[fl] = {"holds": holds, **res}
    out["H80-3"] = {"holds": h3.get("lovo", {}).get("holds"), "by_floor": h3}
    # H80-4 (needs scores; filled by caller)
    return out


def h4(S, Fm) -> dict:
    per = {}
    for s in SUITES:
        imp = all(fnum(S[("llama31_8b", s, b, m)][PRIMARY[s]]) < fnum(S[("llama32_3b", s, b, m)][PRIMARY[s]])
                  for b in (256, 1024) for m in ("ce_raw", "ce_logit_cal") if ("llama31_8b", s, b, m) in S and ("llama32_3b", s, b, m) in S)
        beat = all(truthy(Fm.get(("F1", m, s, b), {}).get("beats")) for m in LLAMA for b in (256, 1024))
        per[s] = {"8B_lower_than_3B_ce_raw_and_ce_logit_cal_at_256_1024": imp, "ce_raw_beats_pearson_raw_both_sizes_both_budgets": beat}
    n = sum(v["8B_lower_than_3B_ce_raw_and_ce_logit_cal_at_256_1024"] and v["ce_raw_beats_pearson_raw_both_sizes_both_budgets"] for v in per.values())
    return {"holds": n >= 3, "suites_counting": n, "per_suite": per}


# ---------------------------------------------------------------------------------------------------------- tables
def fmt(x, nd=4):
    x = fnum(x)
    return "NaN" if not math.isfinite(x) else f"{x:.{nd}f}"


def family_table(Fm, fam_name, title) -> str:
    lines = [f"**{title}**", "", "| Suite (primary score) | Model | " + " | ".join(f"B={b}" for b in BUDGETS) + " |",
             "|---|---|" + "---|" * len(BUDGETS)]
    for s in SUITES:
        for m in MODELS:
            cells = []
            for b in BUDGETS:
                r = Fm.get((fam_name, m, s, b))
                if r is None or r.get("status") != "ok":
                    cells.append("missing")
                    continue
                mark = " ✓" if truthy(r["beats"]) else (" ✗" if truthy(r["comparator_beats"]) else "")
                cells.append(f"{fnum(r['diff_comparator_minus_target']):+.4f} [{fnum(r['lo95']):+.4f}, {fnum(r['hi95']):+.4f}] p={fnum(r['p_holm']):.3g}{mark}")
            lines.append(f"| {s} ({PNAME[PRIMARY[s]]}) | {LABEL[m]} | " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def metric_table(S, floors, budgets, panels=SUITES, methods=("ce_raw", "pearson_raw", "ce_logit_cal", "pearson_logit_cal"), models=MODELS) -> str:
    hdr = "| Suite | Model | B | Method | labels | nRPS | CE (nats) | TVD | Brier | Spearman | Pearson | ind_accuracy | top1_agreement | mean_bias | draws |"
    lines = [hdr, "|" + "---|" * 15]
    for s in panels:
        fl = floors[s]
        lines.append(f"| {s} | human LOVO floor | – | – | – | {fmt(fl['lovo_nrps'])} | {fmt(fl['lovo_ce'])} | {fmt(fl['lovo_tvd'])} | {fmt(fl['lovo_brier'])} | | | | | | |")
        for m in models:
            for b in budgets:
                for meth in methods:
                    r = S.get((m, s, b, meth))
                    if r is None:
                        lines.append(f"| {s} | {LABEL.get(m, m)} | {b} | {METH.get(meth, meth)} | | missing | | | | | | | | | |")
                        continue
                    und = sum(int(v) for v in (fnum(r.get(f"{k}_n_undefined_draws", 0)) for k in ("pearson", "spearman")) if v == v)
                    lines.append(f"| {s} | {LABEL.get(m, m)} | {b} | {METH.get(meth, meth)} | {r['labels_used']} | {fmt(r['nrps'])} | {fmt(r['ce'])} | {fmt(r['tvd'])} | {fmt(r['brier'])} | "
                                 f"{fmt(r.get('spearman'), 3)} | {fmt(r.get('pearson'), 3)} | {fmt(r.get('ind_accuracy'), 3)} | {fmt(r.get('top1_agreement'), 3)} | {fmt(r.get('mean_bias'), 3)} | {r['n_draws']}{' (undef. corr. draws: ' + str(und) + ')' if und else ''} |")
    return "\n".join(lines) + "\n"


def reference_table(S, floors) -> str:
    lines = ["| Suite | primary | human LOVO floor | human U-stat floor | uniform | training-vote histogram (B=1024) | untrained base (best size) |", "|---|---|---|---|---|---|---|"]
    for s in SUITES:
        p = PRIMARY[s]
        best = min((fnum(S[(m, s, 1024, "base_raw")][p]), m) for m in MODELS if (m, s, 1024, "base_raw") in S)
        lines.append(f"| {s} | {PNAME[p]} | {fmt(floors[s]['lovo_' + p])} | {fmt(floors[s]['ustat_' + p])} | {fmt(S[(MODELS[0], s, 1024, 'uniform')][p])} | "
                     f"{fmt(S[(MODELS[0], s, 1024, 'training_histogram')][p])} | {fmt(best[0])} ({LABEL[best[1]]}) |")
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------------------------------------- figures
def fig_vs_size(S, floors, p_exact):
    fig, axes = plt.subplots(2, 4, figsize=(18, 8.5), constrained_layout=True)
    for i, b in enumerate((256, 1024)):
        for j, s in enumerate(SUITES):
            ax = axes[i, j]
            p = PRIMARY[s]
            for meth, (c, ls, mk) in STYLE.items():
                xs = [p_exact[m] / 1e9 for m in QWEN]
                ys = [fnum(S[(m, s, b, meth)][p]) for m in QWEN]
                lo = [fnum(S[(m, s, b, meth)]["primary_lo95"]) for m in QWEN]
                hi = [fnum(S[(m, s, b, meth)]["primary_hi95"]) for m in QWEN]
                ax.errorbar(xs, ys, yerr=[np.subtract(ys, lo), np.subtract(hi, ys)], color=c, ls=ls, marker=mk, ms=6, lw=2, capsize=3,
                            label=METH[meth] + " (Qwen3)")
                xl = [p_exact[m] / 1e9 for m in LLAMA]
                yl = [fnum(S[(m, s, b, meth)][p]) for m in LLAMA]
                ax.plot(xl, yl, color=c, ls=":", marker="^", ms=8, mfc="none", lw=1.2, label=METH[meth] + " (Llama-3)")
            ax.axhline(floors[s]["lovo_" + p], color="#52514e", lw=1, ls="-.", label="human LOVO floor")
            ax.set_xscale("log")
            ax.grid(True, which="major", alpha=0.5)
            ax.grid(True, which="minor", alpha=0.15)
            ax.set_xlabel("Model parameter count P (billions, log scale)")
            ax.set_ylabel(f"Held-out test {PNAME[p]} (lower is better)")
            ax.set_title(f"{SNAME[s]}, B_total = {b}", fontsize=10)
    h, l = axes[0, 0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=5, bbox_to_anchor=(0.5, -0.07), fontsize=9)
    fig.suptitle("Held-out test primary proper score vs model size (mean over 5 draws; bars: 95% crossed (draw x test-group) bootstrap). "
                 "LoRA judges chosen by validation-matched score over 3 learning rates x 4 checkpoints (AdamW; not a global optimum).", fontsize=10)
    fig.savefig(FIG / "fig1_primary_score_vs_model_size.png", dpi=140, bbox_inches="tight")
    plt.close(fig)


def fig_delta(fam, f3, p_exact):
    blues = {64: "#86b6ef", 256: "#2a78d6", 1024: "#0d366b"}
    fig, axes = plt.subplots(2, 4, figsize=(18, 8), constrained_layout=True)
    F = {(r["family"], r["model_key"], r["panel"], int(r["b_total"])): r for r in fam}
    for i, (fam_name, reg) in enumerate((("F1", "raw"), ("F2", "logit_cal"))):
        for j, s in enumerate(SUITES):
            ax = axes[i, j]
            for b in (64, 256, 1024):
                xs = np.array([p_exact[m] / 1e9 for m in QWEN])
                rr = [F[(fam_name, m, s, b)] for m in QWEN]
                ys = np.array([fnum(r["diff_comparator_minus_target"]) for r in rr])
                lo = np.array([fnum(r["lo95"]) for r in rr])
                hi = np.array([fnum(r["hi95"]) for r in rr])
                ax.errorbar(xs * (1 + 0.04 * (b // 256 - 1)), ys, yerr=[ys - lo, hi - ys], color=blues[b], marker="o", ms=6, lw=2, capsize=3, label=f"B_total = {b}")
            sl = [r for r in f3 if r["suite"] == s and r["regime"] == reg and r.get("status") == "ok"]
            if sl:
                ax.text(0.02, 0.97, f"F3 pooled slope {fnum(sl[0]['slope_per_decade']):+.4f}/decade\n95% CI [{fnum(sl[0]['lo95']):+.4f}, {fnum(sl[0]['hi95']):+.4f}], Holm p={fnum(sl[0]['p_holm']):.3g}",
                        transform=ax.transAxes, va="top", fontsize=8.5, color="#0b0b0b")
            ax.axhline(0, color="#52514e", lw=1)
            ax.set_xscale("log")
            ax.grid(True, which="major", alpha=0.5)
            ax.grid(True, which="minor", alpha=0.15)
            p = PNAME[PRIMARY[s]]
            ax.set_xlabel("Qwen3 parameter count P (billions, log scale)")
            ax.set_ylabel(f"Test {p}: Pearson-trained minus CE-trained\n({'raw' if reg == 'raw' else 'both + logit_cal'}; > 0 = CE-trained better)")
            ax.set_title(SNAME[s], fontsize=10)
    axes[0, 0].legend(fontsize=9, loc="upper right", bbox_to_anchor=(1.0, 0.80))
    fig.suptitle("Paired held-out difference in the primary proper score, Pearson-trained minus CE-trained LoRA judge (top: raw; bottom: both after (K+2) logit_cal). "
                 "Bars: 95% crossed bootstrap.", fontsize=10)
    fig.savefig(FIG / "fig2_paired_difference_vs_model_size.png", dpi=140, bbox_inches="tight")
    plt.close(fig)


def fig_vs_budget(S, floors):
    fig, axes = plt.subplots(2, 4, figsize=(18, 8.5), constrained_layout=True)
    for i, m in enumerate(("qwen3_0p6b", "qwen3_14b")):
        for j, s in enumerate(SUITES):
            ax = axes[i, j]
            p = PRIMARY[s]
            for meth, (c, ls, mk) in STYLE.items():
                ys = [fnum(S[(m, s, b, meth)][p]) for b in BUDGETS]
                lo = [fnum(S[(m, s, b, meth)]["primary_lo95"]) for b in BUDGETS]
                hi = [fnum(S[(m, s, b, meth)]["primary_hi95"]) for b in BUDGETS]
                ax.errorbar(BUDGETS, ys, yerr=[np.subtract(ys, lo), np.subtract(hi, ys)], color=c, ls=ls, marker=mk, ms=6, lw=2, capsize=3, label=METH[meth])
            ax.axhline(floors[s]["lovo_" + p], color="#52514e", lw=1, ls="-.", label="human LOVO floor")
            ax.set_xscale("log", base=2)
            ax.grid(True, which="major", alpha=0.5)
            ax.grid(True, which="minor", alpha=0.15)
            ax.set_xlabel("Total human-rating budget B_total (ratings, log scale)")
            ax.set_ylabel(f"Held-out test {PNAME[p]} (lower is better)")
            ax.set_title(f"{LABEL[m]}: {SNAME[s]}", fontsize=10)
    h, l = axes[0, 0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=5, bbox_to_anchor=(0.5, -0.05), fontsize=9)
    fig.suptitle("Held-out test primary proper score vs rating budget, smallest and largest Qwen3 (mean of 5 draws, 95% crossed bootstrap)", fontsize=10)
    fig.savefig(FIG / "fig3_primary_score_vs_budget.png", dpi=140, bbox_inches="tight")
    plt.close(fig)


def fig_surface(S, surf, floors, p_exact):
    fig, axes = plt.subplots(1, 4, figsize=(18, 4.6), constrained_layout=True)
    rows = {(r["suite"], r["method"]): r for r in surf if r["floor"] == "lovo"}
    for j, s in enumerate(SUITES):
        ax = axes[j]
        p = PRIMARY[s]
        fl = floors[s]["lovo_" + p]
        for meth, (c, ls, mk) in STYLE.items():
            r = rows.get((s, meth))
            if r is None:
                continue
            obs, fit = [], []
            for m in QWEN:
                for b in BUDGETS:
                    obs.append(fnum(S[(m, s, b, meth)][p]) - fl)
                    P = p_exact[m] / 1e9
                    fit.append(fnum(r["c_inf"]) + fnum(r["a_N"]) * b ** (-fnum(r["beta_N"])) + fnum(r["a_P"]) * P ** (-fnum(r["beta_P"])))
            ax.scatter(fit, obs, color=c, marker=mk, s=36, facecolors=c if ls == "-" else "none",
                       label=f"{METH[meth]} (rel. RMSE {fnum(r['rel_rmse_excess']):.2f})")
        lim = ax.get_xlim()
        ax.plot(lim, lim, color="#52514e", lw=1)
        ax.grid(True)
        ax.set_xlabel(f"Fitted excess test {PNAME[p]} above LOVO floor")
        ax.set_ylabel(f"Observed excess test {PNAME[p]} above LOVO floor")
        ax.set_title(SNAME[s], fontsize=10)
        ax.legend(fontsize=7.5, loc="upper left")
    fig.suptitle("Two-dimensional fit L(N,P) = L_LOVO + c + a_N N^-beta_N + a_P P^-beta_P on the 20-point Qwen3 surface (5 sizes x 4 budgets); "
                 "points on the diagonal are fitted exactly", fontsize=10)
    fig.savefig(FIG / "fig4_scaling_surface_fit.png", dpi=140, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    FIG.mkdir(exist_ok=True)
    scores, fam, f3, surf, floors, S, Fm = load()
    meta = json.loads((SC / "scoring_meta.json").read_text())
    p_exact = {k: float(v) for k, v in meta["p_exact"].items()}
    v = verdicts(fam, f3, surf, Fm)
    v["H80-4"] = h4(S, Fm)
    (EXP / "results" / "hypotheses.json").write_text(json.dumps(v, indent=2) + "\n", encoding="utf-8")
    t = ["# Experiment 80 tables (generated by scripts/make_report_exp80.py)\n",
         "Differences are comparator minus target on the held-out test set (same metric, same items, same draws); positive means the "
         "target (first-named) judge is better. Brackets: 95% crossed (draw x test-group) bootstrap interval (B = 4,000). p: Holm-adjusted "
         "within the family. ✓ = target beats (pre-registered rule), ✗ = comparator beats.\n",
         family_table(Fm, "F1", "F1: Pearson-trained raw minus CE-trained raw"),
         family_table(Fm, "F2", "F2: Pearson-trained + logit_cal minus CE-trained + logit_cal (Pearson-then-calibrate, equal labels)"),
         family_table(Fm, "F4", "F4 (E2): Pearson-trained + logit_cal (1.00 B labels) minus CE-trained raw (0.75 B labels)"),
         "## Reference values\n", reference_table(S, floors),
         "## All metrics at B_total = 1024\n", metric_table(S, floors, (1024,))]
    (EXP / "results" / "tables_main.md").write_text("\n".join(t), encoding="utf-8")
    allm = ("ce_raw", "pearson_raw", "ce_scalar_cal", "pearson_scalar_cal", "ce_logit_cal", "pearson_logit_cal", "base_raw", "base_logit_cal")
    full = ["# Experiment 80 full metric table: all 112 settings (generated)\n", metric_table(S, floors, BUDGETS, methods=allm),
            "\n## dices3 RPS-trained Qwen3 judges and the Qwen3-4B (non-2507) sensitivity check\n",
            metric_table(S, floors, BUDGETS, panels=("dices3",), methods=("rps_raw", "rps_logit_cal", "ce_raw", "pearson_raw"), models=QWEN + ("qwen3_4b_gen",)),
            "\n## ChaosNLI halves (descriptive)\n", metric_table(S, {**floors}, BUDGETS, panels=("chaos3_snli", "chaos3_mnli"))]
    (EXP / "results" / "tables_full.md").write_text("\n".join(full), encoding="utf-8")
    fig_vs_size(S, floors, p_exact)
    fig_delta(fam, f3, p_exact)
    fig_vs_budget(S, floors)
    if surf:
        fig_surface(S, surf, floors, p_exact)
    print(json.dumps(v, indent=1))


if __name__ == "__main__":
    main()
