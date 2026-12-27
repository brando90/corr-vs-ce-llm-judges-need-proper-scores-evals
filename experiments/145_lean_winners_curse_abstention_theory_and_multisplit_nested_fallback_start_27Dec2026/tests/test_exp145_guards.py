#!/usr/bin/env python3
"""Guard tests for Exp 145A (Lean + numerics) and Exp 145B (multi-split abstention)."""
from __future__ import annotations

import json
from pathlib import Path

EXP_DIR = Path(__file__).resolve().parents[1]
RESULTS = EXP_DIR / "results"
CORE_AXIOMS = {"Classical.choice", "Quot.sound", "propext"}


def test_exp145a_lean_and_numerical_verified():
    lean_rep = json.loads((RESULTS / "lean_check_145_report.json").read_text(encoding="utf-8"))
    num_rep = json.loads((RESULTS / "numerical_check_145.json").read_text(encoding="utf-8"))

    assert lean_rep["outcome"] == "passed"
    assert lean_rep["problems"] == []
    assert lean_rep["exit_code"] == 0
    assert "warning:" not in lean_rep.get("output_tail", "").lower()
    expected_decls = {
        "AbstentionGate145.winners_curse_zero_margin_false_deploy_gt",
        "AbstentionGate145.margin_gate_false_deploy_union_le",
        "AbstentionGate145.margin_gate_hoeffding_threshold_suff",
        "AbstentionGate145.abstention_oracle_excess_regret_le",
        "AbstentionGate145.sample_split_vs_margin_width_ratio",
        "AbstentionGate145.cluster_average_hoeffding_effective_g",
        "AbstentionGate145.shared_label_n100_counterexample",
    }
    assert set(lean_rep["axioms"].keys()) == expected_decls
    for decl, axs in lean_rep["axioms"].items():
        assert set(axs).issubset(CORE_AXIOMS), f"Non-core axioms in {decl}: {axs}"

    assert num_rep["outcome"] == "passed"
    assert num_rep["total_checks"] == 25000
    assert num_rep["failures"] == 0


def test_exp145b_multisplit_summary_valid():
    summ = json.loads((RESULTS / "exp145_summary.json").read_text(encoding="utf-8"))
    assert summ["n_splits"] == 100
    assert summ["n_calibration_maps"] == 63
    assert summ["aggregate"]["n_panels"] >= 7
    assert summ["aggregate"]["n_panels_margin_ci_lt0_vs_const"] == 0
    humi = [p for p in summ["panels"] if p["panel"] == "exp94_humicroedit"][0]
    assert humi["deploy_rate_margin"] < 0.10
    assert humi["skill_vs_const_margin_gate"]["mean"] > humi["skill_vs_const_zero_gate"]["mean"]
