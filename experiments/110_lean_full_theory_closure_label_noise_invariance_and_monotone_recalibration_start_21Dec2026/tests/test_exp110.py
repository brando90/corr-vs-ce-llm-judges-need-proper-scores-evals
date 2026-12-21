"""Unit tests for Experiment 110 (Lean 4.36.0 theory closure + numerical checks)."""
from __future__ import annotations

import json
from pathlib import Path
import re

EXP_DIR = Path(__file__).resolve().parents[1]
LEAN_FILE = EXP_DIR / "lean/TheoryClosure110.lean"
LEAN_REPORT = EXP_DIR / "results/lean_check_report.json"
NUM_REPORT = EXP_DIR / "results/numerical_check_report.json"

REQUIRED_DECLS = [
    "TheoryClosure110.label_noise_cov_eq",
    "TheoryClosure110.label_noise_var_decomp",
    "TheoryClosure110.label_noise_corr_scale",
    "TheoryClosure110.label_noise_corr_orders_iff",
    "TheoryClosure110.label_noise_witness",
    "TheoryClosure110.pearson_pos_affine_inv",
    "TheoryClosure110.strictMono_order_iff",
    "TheoryClosure110.deployed_sq_risk_unbounded",
    "TheoryClosure110.simplex_rho_one_neg_skill_witness",
    "TheoryClosure110.gAff_strictMono",
    "TheoryClosure110.gMono_strictMono",
    "TheoryClosure110.toy_mono_recal_aff_zero",
    "TheoryClosure110.toy_mono_recal_mono_zero",
    "TheoryClosure110.toy_any_recal_cal_ge",
    "TheoryClosure110.toy_id_recal_cal_eq",
    "TheoryClosure110.toy_best_mono_orders",
    "TheoryClosure110.averaged_regret_Ici_le",
    "TheoryClosure110.averaged_regret_Ici_witness",
]


def test_lean_source_clean():
    src = LEAN_FILE.read_text(encoding="utf-8")
    assert not re.search(r"\bsorry\b|\badmit\b|warn\.sorry|guard_msgs|sorryAx", src)
    assert not re.search(r"(?m)^\s*(@\[[^\]]*\]\s*)*example\b", src)


def test_lean_check_report_passed():
    rep = json.loads(LEAN_REPORT.read_text(encoding="utf-8"))
    assert rep["outcome"] == "passed"
    assert rep["problems"] == []
    core = {"propext", "Classical.choice", "Quot.sound"}
    for decl in REQUIRED_DECLS:
        assert decl in rep["axioms"], f"Missing axiom entry for {decl}"
        assert set(rep["axioms"][decl]).issubset(core), f"Extra axioms in {decl}: {rep['axioms'][decl]}"


def test_numerical_report_passed():
    rep = json.loads(NUM_REPORT.read_text(encoding="utf-8"))
    assert rep["outcome"] == "passed"
    assert rep["exact_witnesses"]["all_exact_match"] is True
    for name, c in rep["checks"].items():
        assert c["outcome"] == "passed", f"Check failed: {name}"
        assert c["failed"] == 0 and c["invalid"] == 0 and c["skipped"] == 0
