"""Guard tests for Exp 131A-C (Lean 4 simplex-constrained cutpoint recalibration & infinite-N separation,
zero-refit out-of-Exp-116 diagnostic expansion, and cluster-grouped CV-2p binary/ordinal audit)."""
from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

EXP131 = Path(__file__).resolve().parents[1]
REPO = EXP131.parents[1]
RESULTS = EXP131 / "results"
EXP116_LOCKED = (
    REPO
    / "experiments/116_prospective_validation_only_pool_diagnostic_and_lodfo_prediction_start_22Dec2026"
    / "results/exp116_locked_prospective_model.json"
)


def test_exp131a_lean_and_numerical_verified():
    lean_rep = json.loads((RESULTS / "lean_check_131_report.json").read_text(encoding="utf-8"))
    num_rep = json.loads((RESULTS / "numerical_check_131.json").read_text(encoding="utf-8"))

    assert lean_rep["outcome"] == "passed"
    assert lean_rep["problems"] == []
    assert lean_rep.get("sorry_count", 0) == 0
    assert lean_rep["exit_code"] == 0
    assert "warning:" not in lean_rep.get("output_tail", "").lower()
    core = {"propext", "Classical.choice", "Quot.sound"}
    expected_decls = [
        "SimplexMonotoneSeparation131.pmfFromCdf_simplex_valid_and_cdf_eq",
        "SimplexMonotoneSeparation131.k3_simplex_constrained_cutpoint_affine_qMean_ge",
        "SimplexMonotoneSeparation131.k3_simplex_constrained_cutpoint_affine_attainment_and_reversal",
        "SimplexMonotoneSeparation131.nonparametric_summary_collision_excess_ge",
        "SimplexMonotoneSeparation131.proper_erm_sample_complexity_eps",
        "SimplexMonotoneSeparation131.oracle_corr_selector_infinite_sample_regret_floor",
        "SimplexMonotoneSeparation131.asymptotic_regret_ratio_unbounded",
    ]
    assert lean_rep["declarations"] == expected_decls
    for d in expected_decls:
        assert d in lean_rep["axioms"]
        assert set(lean_rep["axioms"][d]).issubset(core)

    assert num_rep["outcome"] == "passed"
    assert num_rep["total_checks"] == 25000
    assert num_rep["failures"] == 0
    assert num_rep["max_abs_err"] < 1e-12
    w = num_rep["exact_rational_witness"]
    assert w["qMeanW_simplex_constrained_min_excess"] == "77/3952"
    assert w["qCutW_simplex_witness_excess"] == "2307/320000"
    assert w["oracle_corr_raw_regret_floor"] == "29/640"
    assert w["oracle_corr_simplex_recal_regret_floor_vs_raw_qCutW"] == "799/79040"


def test_exp131b_oos_diagnostic_zero_refit_and_provenance():
    summ = json.loads((RESULTS / "exp131_summary.json").read_text(encoding="utf-8"))
    pb = summ["part_b_oos_diagnostic"]
    live_sha = hashlib.sha256(EXP116_LOCKED.read_bytes()).hexdigest()
    assert pb["exp116_locked_model_sha256"] == live_sha

    assert pb["all_oos_8"]["n_pools"] == 8
    assert pb["all_oos_8"]["n_families"] == 4
    assert pb["prospective_1"]["n_pools"] == 1
    assert pb["archive_oos_7"]["n_pools"] == 7
    assert pb["ordinal_binary_oos_6"]["n_pools"] == 6

    # Confirm zero overlap with Exp 116 training families
    locked = json.loads(EXP116_LOCKED.read_text(encoding="utf-8"))
    train_fams = set(locked["trained_on_families"])
    oos_fams = set(pb["all_oos_8"]["families"])
    assert not (train_fams & oos_fams), f"Family overlap: {train_fams & oos_fams}"


def test_exp131c_cluster_cv2p_and_frozen_guards():
    summ = json.loads((RESULTS / "exp131_summary.json").read_text(encoding="utf-8"))
    pc = summ["part_c_cluster_cv2p"]
    assert len(pc["per_pool"]) == 17
    assert pc["ordinal_k_ge_3_15"]["100"]["diffs"]["cluster_cv3_proper_2p_minus_spearman_insample_2p"]["n_pools"] == 15
    assert pc["binary_k2_2"]["100"]["diffs"]["cluster_cv3_proper_2p_minus_spearman_insample_2p"]["n_pools"] == 2
    assert pc["orig_12"]["100"]["diffs"]["cluster_cv3_proper_2p_minus_item_cv3_proper_2p"]["n_pools"] == 12

    # Frozen Exp 124 and Exp 116 locked model must remain completely untouched
    proc = subprocess.run(
        [
            "git", "-C", str(REPO), "status", "--porcelain",
            "experiments/124_validation_fitted_skill_and_single_rating_escalation_start_23Dec2026",
            "experiments/116_prospective_validation_only_pool_diagnostic_and_lodfo_prediction_start_22Dec2026/results/exp116_locked_prospective_model.json",
        ],
        text=True,
        capture_output=True,
        check=True,
    )
    assert proc.stdout.strip() == ""
