"""Guard tests for Exp 130A-C (Lean 4 general-K cutpoint theory, CV-2p shootout, exact LTV variance)."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

EXP130 = Path(__file__).resolve().parents[1]
REPO = EXP130.parents[1]
RESULTS = EXP130 / "results"


def test_exp130a_lean_and_numerical_verified():
    lean_rep = json.loads((RESULTS / "lean_check_130_report.json").read_text(encoding="utf-8"))
    num_rep = json.loads((RESULTS / "numerical_check_130.json").read_text(encoding="utf-8"))

    assert lean_rep["outcome"] == "passed"
    assert lean_rep["problems"] == []
    assert lean_rep["exit_code"] == 0
    core = {"propext", "Classical.choice", "Quot.sound"}
    expected_decls = [
        "OrdinalCutpoint130.ordinal_excess_rps_eq_cutpoint_mse",
        "OrdinalCutpoint130.cutpoint_affine_excess_ge",
        "OrdinalCutpoint130.cutpoint_affine_excess_ols",
        "OrdinalCutpoint130.expected_score_eq_k_sub_sum_cdf",
        "OrdinalCutpoint130.binary_mean_corr_sq_eq_cutpoint_corr_sq",
        "OrdinalCutpoint130.k3_reversal_simplex_valid",
        "OrdinalCutpoint130.k3_scalar_corr_recal_reversal_witness",
    ]
    assert lean_rep["declarations"] == expected_decls
    for d in expected_decls:
        assert d in lean_rep["axioms"]
        assert set(lean_rep["axioms"][d]).issubset(core)

    assert num_rep["all_passed"] is True
    assert num_rep["total_checks"] == 25000
    assert num_rep["violations"] == 0
    assert num_rep["exact_k3_witness"]["all_exact_match"] is True
    assert num_rep["exact_k3_witness"]["cut_aff_excess_qMean"] == "1/52"
    assert num_rep["exact_k3_witness"]["raw_excess_qCut"] == "3/320"


def test_exp130b_cv2p_k_stratified_structure_and_guards():
    summ = json.loads((RESULTS / "exp130_summary.json").read_text(encoding="utf-8"))
    pb = summ["part_b_cv3_proper_2p_and_k_strat"]
    assert pb["protocol"]["n_pools_all_12"] == 12
    assert pb["protocol"]["n_pools_ordinal_k_ge_3"] == 11
    assert pb["protocol"]["n_pools_primary_6_k_ge_3"] == 6
    assert pb["protocol"]["n_pools_binary_k2"] == 1
    assert pb["protocol"]["cash_spend_usd"] == 0.0

    for nb in ("25", "50", "100", "200"):
        d_all = pb["all_12"][nb]["diffs"]["cv3_proper_2p_minus_spearman_insample_2p"]
        d_ord = pb["ordinal_k_ge_3"][nb]["diffs"]["cv3_proper_2p_minus_spearman_insample_2p"]
        assert d_all["mean"] > 0.0
        assert d_all["ci_lt0_pools"] == 0
        assert d_ord["mean"] > 0.0
        assert d_ord["ci_lt0_pools"] == 0


def test_exp130c_exact_ltv_variance_and_exp124_untouched():
    summ = json.loads((RESULTS / "exp130_summary.json").read_text(encoding="utf-8"))
    pc = summ["part_c_exact_ltv_variance_decomp"]
    assert pc["protocol"]["exp124_read_only"] is True
    assert pc["protocol"]["n_cells"] == 14
    assert len(pc["per_cell"]) == 14

    for row in pc["per_cell"]:
        assert 0.0 <= row["exact_non_sub_share_sp"] <= 1.0
        assert 0.0 <= row["exact_ltv_share_nrps"] <= 1.0
        assert 0.0 <= row["cr1_subtracted_share_sp_exp129b"] <= 1.0

    agg = pc["aggregate_14_cells"]
    assert 0.85 <= agg["mean_exact_non_sub_share_sp"] <= 1.0
    assert 0.85 <= agg["mean_exact_ltv_share_nrps"] <= 1.0

    # Frozen Exp 124 must remain completely untouched
    proc = subprocess.run(
        ["git", "-C", str(REPO), "status", "--porcelain", "experiments/124_validation_fitted_skill_and_single_rating_escalation_start_23Dec2026"],
        text=True,
        capture_output=True,
        check=True,
    )
    assert proc.stdout.strip() == ""
