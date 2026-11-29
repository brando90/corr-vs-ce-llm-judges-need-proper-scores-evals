#!/usr/bin/env python3
"""Deterministic tally, Wilson 95% CIs, hypothesis verdicts (H64-A1..A4), Exp 43 cross-check,
and Figure 1 generator for Experiment 64.

Reads results/systematic_census.csv, results/screening_log.csv, and ../43_*/papers.py (read-only).
Writes results/audit_summary.json, results/audit_tally.txt, and results/fig1_systematic_audit_and_mechanisms.png.
"""
from __future__ import annotations

import csv
import importlib.util
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
RESULTS = ROOT / "results"


def wilson_ci(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float, float]:
    if n == 0:
        return 0.0, 0.0, 0.0
    p = k / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / denom
    half = z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n) / denom
    return p, max(0.0, center - half), min(1.0, center + half)


def summarize_group(rows: list[dict]) -> dict:
    n = len(rows)
    out: dict[str, object] = {"n": n}
    flag_cols = [
        "C", "A", "K", "R", "P_div", "P_strict_human", "Ps",
        "M1_point_estimate_output", "M2_sparse_human_labels", "M3_system_level_elo",
        "M4_algebraic_redundancy", "M5_human_interchangeability_framing", "M6_legacy_baseline_reuse",
    ]
    for col in flag_cols:
        k = sum(int(r[col]) for r in rows)
        p, lo, hi = wilson_ci(k, n)
        out[col] = {"k": k, "n": n, "rate": round(p, 4), "wilson_lo": round(lo, 4), "wilson_hi": round(hi, 4)}

    cak_no_strict = sum(
        1 for r in rows if (int(r["C"]) or int(r["A"]) or int(r["K"])) and int(r["P_strict_human"]) == 0
    )
    p, lo, hi = wilson_ci(cak_no_strict, n)
    out["CAK_without_P_strict_human"] = {"k": cak_no_strict, "n": n, "rate": round(p, 4), "wilson_lo": round(lo, 4), "wilson_hi": round(hi, 4)}

    cak_no_any_p = sum(
        1 for r in rows if (int(r["C"]) or int(r["A"]) or int(r["K"])) and int(r["P_strict_human"]) == 0 and int(r["P_div"]) == 0
    )
    p2, lo2, hi2 = wilson_ci(cak_no_any_p, n)
    out["CAK_without_any_P_or_div"] = {"k": cak_no_any_p, "n": n, "rate": round(p2, 4), "wilson_lo": round(lo2, 4), "wilson_hi": round(hi2, 4)}

    non_proper = [r for r in rows if int(r["P_strict_human"]) == 0]
    m1_or_m2 = sum(1 for r in non_proper if int(r["M1_point_estimate_output"]) or int(r["M2_sparse_human_labels"]))
    mp, mlo, mhi = wilson_ci(m1_or_m2, len(non_proper))
    out["M1_or_M2_among_non_proper"] = {"k": m1_or_m2, "n": len(non_proper), "rate": round(mp, 4), "wilson_lo": round(mlo, 4), "wilson_hi": round(mhi, 4)}
    return out


def make_fig1(stats_a: dict, stats_b: dict, stats_ab: dict) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.6, 5.6), dpi=220)

    # Panel A: Metric family prevalence in Stratum A (LLM judges, n=40) vs Stratum B (Agent judges, n=20)
    cats = [
        ("CAK w/o\nStrict Proper", "CAK_without_P_strict_human"),
        ("Correlation\n(r, ρ, τ)", "C"),
        ("Agreement /\nAcc. / F1", "A"),
        ("κ / α / ICC", "K"),
        ("IRT / G-Theory\n(Psychometrics)", "R"),
        ("Item-Level\nStrictly Proper", "P_strict_human"),
    ]
    x = np.arange(len(cats))
    w = 0.36
    vals_a = [stats_a[k]["rate"] * 100.0 for _, k in cats]
    vals_b = [stats_b[k]["rate"] * 100.0 for _, k in cats]
    err_a = [[(stats_a[k]["rate"] - stats_a[k]["wilson_lo"]) * 100.0 for _, k in cats],
             [(stats_a[k]["wilson_hi"] - stats_a[k]["rate"]) * 100.0 for _, k in cats]]
    err_b = [[(stats_b[k]["rate"] - stats_b[k]["wilson_lo"]) * 100.0 for _, k in cats],
             [(stats_b[k]["wilson_hi"] - stats_b[k]["rate"]) * 100.0 for _, k in cats]]

    b1 = ax1.bar(x - w / 2, vals_a, width=w, yerr=err_a, capsize=3, color="#1f77b4", label=f"LLM Judges (Stratum A, n={stats_a['n']})")
    b2 = ax1.bar(x + w / 2, vals_b, width=w, yerr=err_b, capsize=3, color="#ff7f0e", label=f"Agent Judges (Stratum B, n={stats_b['n']})")
    for bar, (_, k), st in zip(b1, cats, [stats_a] * len(cats)):
        ax1.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + (st[k]["wilson_hi"] - st[k]["rate"]) * 100.0 + 2.0,
                 f"{st[k]['k']}/{st['n']}", ha="center", va="bottom", fontsize=7.5)
    for bar, (_, k), st in zip(b2, cats, [stats_b] * len(cats)):
        ax1.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + (st[k]["wilson_hi"] - st[k]["rate"]) * 100.0 + 2.0,
                 f"{st[k]['k']}/{st['n']}", ha="center", va="bottom", fontsize=7.5)

    ax1.axhline(80.0, color="#666666", linestyle="--", linewidth=0.9, label="80% PREREG H64-A1/A2 threshold")
    ax1.set_xticks(x)
    ax1.set_xticklabels([lbl for lbl, _ in cats], fontsize=8.5)
    ax1.set_ylim(0, 118)
    ax1.set_ylabel("Share of Audited Papers (% with Wilson 95% CI)", fontsize=9.5)
    ax1.set_title("A. Systematic 2025–2026 Validation Metrics (N = 60)", fontsize=10.5, fontweight="bold")
    ax1.grid(True, axis="y", alpha=0.35)
    ax1.legend(loc="upper right", fontsize=8.0, frameon=True)

    # Panel B: Structural Mechanism Tags across Strata A+B (n=60), sorted descending by count
    mechs = sorted([
        ("M2: Sparse / Agg.\nHuman Labels", "M2_sparse_human_labels"),
        ("M6: Legacy\nBaseline Inertia", "M6_legacy_baseline_reuse"),
        ("M1: Point-Estimate\nVerdict Output", "M1_point_estimate_output"),
        ("M4: Algebraic\nMetric Redundancy", "M4_algebraic_redundancy"),
        ("M5: Human-Rater\nInterchangeability", "M5_human_interchangeability_framing"),
        ("M3: System-Level\nRank Proxy", "M3_system_level_elo"),
    ], key=lambda item: (-stats_ab[item[1]]["k"], item[0]))
    y = np.arange(len(mechs))[::-1]
    rates = [stats_ab[k]["rate"] * 100.0 for _, k in mechs]
    xerr = [[(stats_ab[k]["rate"] - stats_ab[k]["wilson_lo"]) * 100.0 for _, k in mechs],
            [(stats_ab[k]["wilson_hi"] - stats_ab[k]["rate"]) * 100.0 for _, k in mechs]]
    ax2.barh(y, rates, xerr=xerr, capsize=3, height=0.58, color="#2ca02c", edgecolor="black", linewidth=0.5)
    for yi, r_val, (_, k) in zip(y, rates, mechs):
        hi_pct = stats_ab[k]["wilson_hi"] * 100.0
        ax2.text(hi_pct + 2.0, yi, f"{stats_ab[k]['k']}/{stats_ab['n']} ({r_val:.0f}%)", va="center", ha="left", fontsize=8.2)
    ax2.set_yticks(y)
    ax2.set_yticklabels([lbl for lbl, _ in mechs], fontsize=8.8)
    ax2.set_xlim(0, 122)
    ax2.set_xlabel("Share of Empirical Judge Papers Exhibiting Mechanism (% with Wilson 95% CI)", fontsize=9.2)
    ax2.set_title("B. Why Correlation/Agreement Persist (Mechanisms, N = 60)", fontsize=10.5, fontweight="bold")
    ax2.grid(True, axis="x", alpha=0.35)

    fig.tight_layout()
    fig.savefig(RESULTS / "fig1_systematic_audit_and_mechanisms.png", dpi=220)
    plt.close(fig)


def exp43_overlap_check(census_rows: list[dict]) -> dict:
    p43 = REPO / "experiments" / "43_llm_judge_validation_practice_survey_start_27Nov2026" / "papers.py"
    spec = importlib.util.spec_from_file_location("papers43", p43)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    exp43_ids = {row[6] for row in mod.R}
    stratum_ab_ids = {r["arxiv_id"] for r in census_rows if r["stratum"] in ("A_LLM_JUDGE", "B_AGENT_JUDGE")}
    stratum_c_ids = {r["arxiv_id"] for r in census_rows if r["stratum"] == "C_ANCHOR_TRILOGY"}
    return {
        "exp43_total_papers": len(mod.R),
        "overlap_between_exp43_and_stratum_ab": sorted(exp43_ids & stratum_ab_ids),
        "overlap_between_exp43_and_stratum_c": sorted(exp43_ids & stratum_c_ids),
        "new_ab_papers_unseen_in_exp43": len(stratum_ab_ids - exp43_ids),
    }


def main() -> int:
    with (RESULTS / "systematic_census.csv").open() as f:
        census_rows = list(csv.DictReader(f))
    with (RESULTS / "screening_log.csv").open() as f:
        screen_rows = list(csv.DictReader(f))

    rows_a = [r for r in census_rows if r["stratum"] == "A_LLM_JUDGE"]
    rows_b = [r for r in census_rows if r["stratum"] == "B_AGENT_JUDGE"]
    rows_ab = rows_a + rows_b
    rows_c = [r for r in census_rows if r["stratum"] == "C_ANCHOR_TRILOGY"]

    stats_a = summarize_group(rows_a)
    stats_b = summarize_group(rows_b)
    stats_ab = summarize_group(rows_ab)
    stats_c = summarize_group(rows_c)

    # Pre-registered hypotheses
    h_a1 = stats_a["CAK_without_P_strict_human"]["rate"] >= 0.80 and stats_a["CAK_without_P_strict_human"]["wilson_lo"] > 0.65
    h_a2 = stats_b["CAK_without_P_strict_human"]["rate"] >= 0.80
    h_a3 = stats_ab["M1_or_M2_among_non_proper"]["rate"] >= 0.70
    h_a4 = stats_ab["M4_algebraic_redundancy"]["rate"] >= 0.25

    verdicts = {
        "H64_A1_llm_judges_ge80pct_without_strict_proper": "SUPPORTED" if h_a1 else "FALSIFIED",
        "H64_A2_agent_judges_ge80pct_without_strict_proper": "SUPPORTED" if h_a2 else "FALSIFIED",
        "H64_A3_m1_or_m2_ge70pct_of_non_proper": "SUPPORTED" if h_a3 else "FALSIFIED",
        "H64_A4_m4_redundancy_ge25pct": "SUPPORTED" if h_a4 else "FALSIFIED",
    }

    overlap = exp43_overlap_check(census_rows)

    screen_summary = {}
    for st in ("A_LLM_JUDGE", "B_AGENT_JUDGE"):
        sub = [r for r in screen_rows if r["stratum"] == st]
        screen_summary[st] = {
            "screened_total": len(sub),
            "included": sum(1 for r in sub if r["decision"] == "INCLUDED"),
            "excluded": sum(1 for r in sub if r["decision"] == "EXCLUDED"),
        }

    out = {
        "screening": screen_summary,
        "stratum_a_llm_judge": stats_a,
        "stratum_b_agent_judge": stats_b,
        "combined_ab_systematic": stats_ab,
        "stratum_c_named_anchors": stats_c,
        "hypotheses": verdicts,
        "exp43_crosscheck": overlap,
    }
    (RESULTS / "audit_summary.json").write_text(json.dumps(out, indent=2) + "\n")

    lines = [
        "=== Experiment 64 Systematic Literature Audit Tally (2026-11-28) ===",
        f"Screening A: {screen_summary['A_LLM_JUDGE']} | B: {screen_summary['B_AGENT_JUDGE']}",
        f"Stratum A (LLM-as-a-Judge, n={stats_a['n']}): CAK_no_strict_proper = {stats_a['CAK_without_P_strict_human']['k']}/{stats_a['n']} ({stats_a['CAK_without_P_strict_human']['rate']:.1%}, Wilson [{stats_a['CAK_without_P_strict_human']['wilson_lo']:.1%}, {stats_a['CAK_without_P_strict_human']['wilson_hi']:.1%}])",
        f"  C={stats_a['C']['k']}/{stats_a['n']}, A={stats_a['A']['k']}/{stats_a['n']}, K={stats_a['K']['k']}/{stats_a['n']}, R={stats_a['R']['k']}/{stats_a['n']}, P_div={stats_a['P_div']['k']}/{stats_a['n']}, P_strict_human={stats_a['P_strict_human']['k']}/{stats_a['n']}",
        f"Stratum B (Agent-as-a-Judge, n={stats_b['n']}): CAK_no_strict_proper = {stats_b['CAK_without_P_strict_human']['k']}/{stats_b['n']} ({stats_b['CAK_without_P_strict_human']['rate']:.1%}, Wilson [{stats_b['CAK_without_P_strict_human']['wilson_lo']:.1%}, {stats_b['CAK_without_P_strict_human']['wilson_hi']:.1%}])",
        f"  C={stats_b['C']['k']}/{stats_b['n']}, A={stats_b['A']['k']}/{stats_b['n']}, K={stats_b['K']['k']}/{stats_b['n']}, R={stats_b['R']['k']}/{stats_b['n']}, P_div={stats_b['P_div']['k']}/{stats_b['n']}, P_strict_human={stats_b['P_strict_human']['k']}/{stats_b['n']}",
        f"Combined Strata A+B (N={stats_ab['n']}): CAK_no_strict_proper = {stats_ab['CAK_without_P_strict_human']['k']}/{stats_ab['n']} ({stats_ab['CAK_without_P_strict_human']['rate']:.1%}, Wilson [{stats_ab['CAK_without_P_strict_human']['wilson_lo']:.1%}, {stats_ab['CAK_without_P_strict_human']['wilson_hi']:.1%}])",
        f"  P_strict_human = {stats_ab['P_strict_human']['k']}/{stats_ab['n']} ({stats_ab['P_strict_human']['rate']:.1%}, Wilson [{stats_ab['P_strict_human']['wilson_lo']:.1%}, {stats_ab['P_strict_human']['wilson_hi']:.1%}])",
        f"  Mechanisms: M1={stats_ab['M1_point_estimate_output']['k']}/{stats_ab['n']}, M2={stats_ab['M2_sparse_human_labels']['k']}/{stats_ab['n']}, M3={stats_ab['M3_system_level_elo']['k']}/{stats_ab['n']}, M4={stats_ab['M4_algebraic_redundancy']['k']}/{stats_ab['n']}, M5={stats_ab['M5_human_interchangeability_framing']['k']}/{stats_ab['n']}, M6={stats_ab['M6_legacy_baseline_reuse']['k']}/{stats_ab['n']}",
        f"  M1_or_M2 among non-proper = {stats_ab['M1_or_M2_among_non_proper']['k']}/{stats_ab['M1_or_M2_among_non_proper']['n']} ({stats_ab['M1_or_M2_among_non_proper']['rate']:.1%})",
        f"Exp 43 cross-check: {overlap['new_ab_papers_unseen_in_exp43']}/{stats_ab['n']} new unseen papers (overlap A+B={len(overlap['overlap_between_exp43_and_stratum_ab'])}, overlap C={len(overlap['overlap_between_exp43_and_stratum_c'])})",
        f"Hypotheses: {verdicts}",
    ]
    (RESULTS / "audit_tally.txt").write_text("\n".join(lines) + "\n")
    make_fig1(stats_a, stats_b, stats_ab)
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
