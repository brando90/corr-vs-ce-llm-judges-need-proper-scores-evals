"""Tests for Experiment 63 (run: python -m pytest experiments/63_*/tests -q). The numerics are code checks of known laws, not evidence about real judges."""
from __future__ import annotations

import csv
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

EXP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP / "scripts"))
import posthoc_recount as PH  # noqa: E402


def _run(script):
    return subprocess.run([sys.executable, str(EXP / "scripts" / script)], capture_output=True, text=True)


def test_claims_numerics_pass_and_are_identical_on_two_runs():
    a, b = _run("claims_numerics.py"), _run("claims_numerics.py")
    assert a.returncode == 0 and b.returncode == 0
    assert a.stdout == b.stdout
    assert a.stdout.count("PASS") == 12 and "FAIL" not in a.stdout  # 11 checks plus the summary line
    assert "11 of 11 checks PASS (seed 20261128)" in a.stdout


def test_claimed_false_statements_are_tested_as_failing_cases():
    out = _run("claims_numerics.py").stdout
    for tag in ("N3", "N4a", "N5b", "N6", "N8"):
        line = next(l for l in out.splitlines() if re.match(rf"^PASS\s+{tag}\b", l))
        assert "(claimed false)" in line and "counterexample found" in line


def test_holm_matches_a_hand_computed_case():
    assert np.allclose(PH.holm([0.01, 0.04, 0.03]), [0.03, 0.06, 0.06])
    assert np.allclose(PH.holm([0.5]), [0.5])
    assert np.allclose(PH.holm([0.2, 0.2]), [0.4, 0.4])


def test_posthoc_recount_reproduces_the_frozen_counts_and_the_recount():
    p = EXP / "results" / "posthoc_recount.json"
    if not p.exists():
        pytest.skip("results not generated yet")
    r = json.loads(p.read_text())
    assert r["step1_frozen_reproduced"] and r["step1_max_abs_holm_difference"] < 1e-12
    f = r["frozen_counts_50"]
    assert (f["pearson"]["point_reversals"], f["pearson"]["significant_reversals"]) == (6, 0)
    assert (f["spearman"]["point_reversals"], f["spearman"]["significant_reversals"]) == (10, 2)
    assert f["top1"]["significant_reversals"] == 0 and f["kappa"]["significant_reversals"] == 0
    assert f["pearson"]["both_differences_significant"] == 18 and f["pearson"]["both_significant_and_orders_agree"] == 18
    q = r["posthoc_order_free_30"]
    assert (q["pearson"]["point_reversals"], q["pearson"]["significant_reversals"]) == (4, 0)
    assert q["spearman"]["significant_reversals"] == 1 and q["top1"]["significant_reversals"] == 0
    d = r["posthoc_significant_reversals_order_free_30"]
    assert len(d) == 1 and d[0]["metric"] == "spearman" and d[0]["set"] == "dices350"
    assert d[0]["A"] == "gpt-6-astra" and d[0]["B"] == "glm-5.3"
    assert d[0]["holm30_metric"] < 0.05 and d[0]["holm30_S"] < 0.05 and d[0]["holm50_metric"] >= 0.05 or d[0]["holm50_S"] >= 0.05


def test_invalid_output_counts():
    p = EXP / "results" / "invalid_outputs.csv"
    if not p.exists():
        pytest.skip("results not generated yet")
    rows = list(csv.DictReader(open(p)))
    assert len(rows) == 25
    d350 = {r["judge"]: int(r["invalid"]) for r in rows if r["dataset"] == "dices350"}
    assert [d350[j] for j in ("gpt-6-astra", "claude-opus-5-5", "kimi-k3", "glm-5.3", "deepseek-v4.1-flash")] == [0, 2, 7, 0, 21]
    worst = max(rows, key=lambda r: float(r["invalid_share"]))
    assert worst["judge"] == "kimi-k3" and worst["dataset"] == "chaosnli_mnli" and round(100 * float(worst["invalid_share"]), 1) == 14.2
    ds = next(r for r in rows if r["dataset"] == "dices350" and r["judge"] == "deepseek-v4.1-flash")
    assert round(100 * float(ds["mean_forecast_unsafe_valid_only"]), 1) == 7.0 and round(100 * float(ds["mean_forecast_unsafe_with_placeholders"]), 1) == 8.6


def test_lean_file_and_compiler_output():
    src = (EXP / "lean" / "MegaQA28Nov.lean").read_text()
    assert not re.search(r"\bsorry\b|\badmit\b|^axiom\b", src, re.M)
    out = (EXP / "lean" / "compile_output_28Nov2026.txt").read_text()
    names = ["pair_disagreement", "pair_estimator_brier", "rps_agreement_counterexample", "panel_majority_counterexample", "affine_refit_sign_example",
             "decomposition_any_score", "no_unbiased_estimator_one_rating", "pair_estimator_rps_three"]
    for n in names:
        assert f"'MegaQA.{n}' depends on axioms: [propext, Classical.choice, Quot.sound]" in out
    body = out.split("--- compiler output", 1)[1]
    assert "error" not in body.lower() and "warning" not in body.lower() and "exit code 0" in body
    assert body.count("depends on axioms") == len(names)
