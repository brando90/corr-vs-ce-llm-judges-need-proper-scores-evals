#!/usr/bin/env python3
"""Experiment 78 (12-01-2026): compare the SHA-256 of every CSV/JSON written by run_exp78.py in results/ (run 1) with the
second run in _build/rerun/ (run 2, `run_exp78.py --out _build/rerun`). Writes results/rerun_check.json; exits 1 on any difference."""
import hashlib, json, sys
from pathlib import Path

EXP = Path(__file__).resolve().parents[1]
MAIN_OUTPUTS = ("scores_s1.csv", "scores_s2.csv", "scores_s3.csv", "tests.csv", "tests_s2_rater_resampling.csv", "e2_interpolation.csv",
                "draw_counts.csv", "parity_prior_experiments.csv", "hypotheses.json", "hypotheses_sensitivity_not_preregistered.json",
                "run_summary.json")
rows, ok = [], True
for n in MAIN_OUTPUTS:
    a, b = EXP / "results" / n, EXP / "_build" / "rerun" / n
    ha = hashlib.sha256(a.read_bytes()).hexdigest()
    hb = hashlib.sha256(b.read_bytes()).hexdigest() if b.exists() else None
    rows.append({"file": n, "run1_sha256": ha, "run2_sha256": hb, "identical": ha == hb})
    ok &= ha == hb
(EXP / "results" / "rerun_check.json").write_text(json.dumps({"all_identical": ok, "files": rows}, indent=1) + "\n")
print("all identical" if ok else "DIFFERENCES", len(rows), "files")
sys.exit(0 if ok else 1)
