#!/usr/bin/env python3
"""Exp 106 Part A: Quantitative Cross-Pool Dependence Diagnostic across all 20 (pool, dataset) cells
from Exp 93 (9 sets, 5 frontier judges), Exp 94 (4 sets, 7 open-weight judges),
Exp 96 (4 sets, Codex + 7 open-weight judges), and Exp 98 (3 LLM-output sets, 7 open-weight judges).

Computes for each (pool, dataset):
  - Whether the #1 judge on proper score is ALSO #1 on Spearman / Pearson (dominant_sp, dominant_pe)
  - Pool-level Spearman rank correlation between judges' true proper-score rank and Spearman/Pearson rank (rho_pool_sp, rho_pool_pe)
  - Population regret gap (skill points) between the correlation-#1 judge and proper-#1 judge
  - Observed H4 selection regret (n=100, skill points)
"""
from __future__ import annotations
import csv, json, math
from collections import defaultdict
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr

REPO = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "results"
OUT.mkdir(parents=True, exist_ok=True)

def analyze_part1(csv_path: Path, sel_path: Path, exp_label: str, pool_label: str):
    by_set = defaultdict(list)
    with open(csv_path) as f:
        for r in csv.DictReader(f):
            by_set[r["set"]].append(r)
    sel_map = {}
    with open(sel_path) as f:
        for r in csv.DictReader(f):
            if r["n_grid"] == "100":
                sel_map[r["set"]] = r

    rows = []
    for s, jrows in sorted(by_set.items()):
        # Detect column names for raw skill and spearman/pearson
        sk_col = next(c for c in ["raw_skill", "skill_raw", "nrps_skill"] if c in jrows[0])
        sp_col = next(c for c in ["spearman", "rho", "sp"] if c in jrows[0])
        pe_col = next(c for c in ["pearson", "r", "pe"] if c in jrows[0])
        sk = np.array([float(r[sk_col]) for r in jrows])
        sp = np.array([float(r[sp_col]) for r in jrows])
        pe = np.array([float(r[pe_col]) for r in jrows])
        best_sk = int(np.argmax(sk))
        best_sp = int(np.argmax(sp))
        best_pe = int(np.argmax(pe))
        rho_sp = float(spearmanr(sk, sp).statistic)
        rho_pe = float(spearmanr(sk, pe).statistic)
        # Convert skill to percentage points if in [-1, 1]
        scale = 100.0 if np.max(np.abs(sk)) <= 2.5 else 1.0
        pop_gap_sp = float((sk[best_sk] - sk[best_sp]) * scale)
        pop_gap_pe = float((sk[best_sk] - sk[best_pe]) * scale)
        obs_sp = float(sel_map[s]["raw_A_minus_C"]) * 100.0 if s in sel_map else float("nan")
        obs_pe = float(sel_map[s]["raw_AP_minus_C"]) * 100.0 if s in sel_map else float("nan")
        rows.append({
            "exp": exp_label, "pool": pool_label, "set": s, "n_judges": len(jrows),
            "dominant_sp": int(best_sk == best_sp), "dominant_pe": int(best_sk == best_pe),
            "rho_pool_sp": rho_sp, "rho_pool_pe": rho_pe,
            "pop_gap_sp": pop_gap_sp, "pop_gap_pe": pop_gap_pe,
            "obs_regret_sp": obs_sp, "obs_regret_pe": obs_pe,
        })
    return rows

def analyze_exp98():
    p = REPO / "experiments/98_confirmatory_h4_model_output_grading_sets_open_weight_judges_snap_start_14Dec2026/primary_cpu/results_12-17-2026/primary_results.json"
    d = json.loads(p.read_text())
    rows = []
    for s in ["helpsteer2", "summeval_consistency", "mtbench_human"]:
        jm = d["sets"][s]["judges"]
        jnames = sorted(jm.keys())
        sk = np.array([float(jm[j]["rps_skill_points_vs_pilot_base_rate_in_sample"]) for j in jnames])
        sp = np.array([float(jm[j]["spearman"]) for j in jnames])
        pe = np.array([float(jm[j]["pearson"]) for j in jnames])
        best_sk, best_sp, best_pe = int(np.argmax(sk)), int(np.argmax(sp)), int(np.argmax(pe))
        rows.append({
            "exp": "Exp98", "pool": "open_weight_llm", "set": s, "n_judges": len(jnames),
            "dominant_sp": int(best_sk == best_sp), "dominant_pe": int(best_sk == best_pe),
            "rho_pool_sp": float(spearmanr(sk, sp).statistic), "rho_pool_pe": float(spearmanr(sk, pe).statistic),
            "pop_gap_sp": float(sk[best_sk] - sk[best_sp]), "pop_gap_pe": float(sk[best_sk] - sk[best_pe]),
            "obs_regret_sp": float(d["selector_summary"][s]["diff"]["rps|spearman"]["mean"]),
            "obs_regret_pe": float(d["selector_summary"][s]["diff"]["rps|pearson"]["mean"]),
        })
    return rows

def main():
    rows = []
    rows += analyze_part1(
        REPO / "experiments/93_calibrator_convergence_fix_and_nominal_association_rerun_nine_sets_start_13Dec2026/results/part1_cells.csv",
        REPO / "experiments/93_calibrator_convergence_fix_and_nominal_association_rerun_nine_sets_start_13Dec2026/results/part3_selection.csv",
        "Exp93", "frontier_5"
    )
    rows += analyze_part1(
        REPO / "experiments/94_confirmatory_h4_four_unused_rating_sets_open_weight_judges_snap_start_13Dec2026/results/part1_cells.csv",
        REPO / "experiments/94_confirmatory_h4_four_unused_rating_sets_open_weight_judges_snap_start_13Dec2026/results/part3_selection.csv",
        "Exp94", "open_weight_7"
    )
    rows += analyze_part1(
        REPO / "experiments/96_frontier_judge_confirmatory_extension_cli_verbalized_and_base_rate_restricted_start_14Dec2026/results_h4f_ow7_codex/part1_cells.csv",
        REPO / "experiments/96_frontier_judge_confirmatory_extension_cli_verbalized_and_base_rate_restricted_start_14Dec2026/results_h4f_ow7_codex/part3_selection.csv",
        "Exp96", "ow7_plus_codex"
    )
    rows += analyze_exp98()

    dom_sp = [r for r in rows if r["dominant_sp"] == 1]
    nondom_sp = [r for r in rows if r["dominant_sp"] == 0]
    dom_pe = [r for r in rows if r["dominant_pe"] == 1]
    nondom_pe = [r for r in rows if r["dominant_pe"] == 0]

    r_pop_obs_sp = float(spearmanr([r["pop_gap_sp"] for r in rows], [r["obs_regret_sp"] for r in rows]).statistic)
    r_rho_obs_sp = float(spearmanr([r["rho_pool_sp"] for r in rows], [r["obs_regret_sp"] for r in rows]).statistic)

    summary = {
        "n_cells": len(rows),
        "spearman": {
            "n_dominant": len(dom_sp), "mean_regret_dominant": float(np.mean([r["obs_regret_sp"] for r in dom_sp])),
            "n_nondominant": len(nondom_sp), "mean_regret_nondominant": float(np.mean([r["obs_regret_sp"] for r in nondom_sp])),
            "spearman_pop_gap_vs_obs": r_pop_obs_sp,
            "spearman_pool_rho_vs_obs": r_rho_obs_sp,
        },
        "pearson": {
            "n_dominant": len(dom_pe), "mean_regret_dominant": float(np.mean([r["obs_regret_pe"] for r in dom_pe])),
            "n_nondominant": len(nondom_pe), "mean_regret_nondominant": float(np.mean([r["obs_regret_pe"] for r in nondom_pe])),
        },
        "cells": rows,
    }
    (OUT / "pool_dependence_diagnostic.json").write_text(json.dumps(summary, indent=2))
    print(f"Pool-Dependence Diagnostic across {len(rows)} (pool, dataset) cells:")
    print(f"  Spearman: dominant cells (k={len(dom_sp)}) mean regret = {summary['spearman']['mean_regret_dominant']:+.2f} sp | "
          f"non-dominant cells (k={len(nondom_sp)}) mean regret = {summary['spearman']['mean_regret_nondominant']:+.2f} sp")
    print(f"  Pearson:  dominant cells (k={len(dom_pe)}) mean regret = {summary['pearson']['mean_regret_dominant']:+.2f} sp | "
          f"non-dominant cells (k={len(nondom_pe)}) mean regret = {summary['pearson']['mean_regret_nondominant']:+.2f} sp")
    print(f"  Corr(pop_gap, obs_regret) = {r_pop_obs_sp:.3f} | Corr(pool_rank_rho, obs_regret) = {r_rho_obs_sp:.3f}")

if __name__ == "__main__":
    main()
