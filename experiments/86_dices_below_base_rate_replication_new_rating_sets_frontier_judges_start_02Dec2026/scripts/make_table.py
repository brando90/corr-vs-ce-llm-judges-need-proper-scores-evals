#!/usr/bin/env python3
"""Flatten results/results.json (primary read) into results/primary_table.csv. Usage: python make_table.py RESULTS_DIR"""
import csv, json, sys
from pathlib import Path
out = Path(sys.argv[1]); R = json.loads((out / "results.json").read_text())
cols = ["set", "judge", "n_items", "invalid_rate", "skill_raw", "ci_lo", "ci_hi", "holm_p_one_sided", "skill_cal", "cal_lo", "cal_hi", "pearson", "spearman",
        "top1", "top1_marginal_mode", "kappa", "judge_harm_mass", "human_harm_item_mean", "human_harm_pooled"]
with open(out / "primary_table.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(cols)
    for r in R["primary"]["rows"]:
        if r.get("skipped"): continue
        w.writerow([r["set"], r["judge"], r["n_items"], round(r["invalid_rate"], 4), round(r["skill_raw"], 4), round(r["skill_raw_ci"][0], 4), round(r["skill_raw_ci"][1], 4),
                    round(r["holm_p"], 4), round(r["skill_calibrated"], 4), round(r["skill_calibrated_ci"][0], 4), round(r["skill_calibrated_ci"][1], 4), round(r["pearson"], 3),
                    round(r["spearman"], 3), round(r["top1"], 3), round(r["top1_marginal_mode"], 3), round(r["kappa"], 3), round(r["judge_harm_mass"], 3),
                    round(r["human_harm_item_mean"], 3), round(r["human_harm_pooled"], 3)])
