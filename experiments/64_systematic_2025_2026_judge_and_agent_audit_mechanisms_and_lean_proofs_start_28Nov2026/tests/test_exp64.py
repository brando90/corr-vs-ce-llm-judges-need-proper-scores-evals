"""Pytest verification suite for Experiment 64 (2026-11-28)."""
from __future__ import annotations

import ast
import csv
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

EXP_DIR = Path(__file__).resolve().parents[1]
SCRIPTS = EXP_DIR / "scripts"
RESULTS = EXP_DIR / "results"
LEAN_FILE = EXP_DIR / "lean" / "AgreementKappaAudit.lean"


def _load_mod(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_exact_numerics_script_matches_saved_output_deterministically() -> None:
    script = SCRIPTS / "check_math_numerics.py"
    r1 = subprocess.run([sys.executable, str(script)], capture_output=True, text=True, check=True)
    r2 = subprocess.run([sys.executable, str(script)], capture_output=True, text=True, check=True)
    assert r1.stdout == r2.stdout
    saved = (RESULTS / "math_numerics_output_28Nov2026.txt").read_text()
    assert r1.stdout == saved
    assert "[PASS] T1_binary_equivalence_500_tables" in r1.stdout
    assert "[PASS] T1_claimed_false_kappa_eq_phi_counterexample_found" in r1.stdout
    assert "[PASS] T1_claimed_false_biconditional_without_nonzero_det" in r1.stdout
    assert "[PASS] T2_binary_threshold_blindness_vs_brier_400_laws -- checked=400" in r1.stdout
    assert "[PASS] T3a_per_item_hm_ge_hh_601_grid" in r1.stdout
    assert "[PASS] T3b_superhuman_kappa_negative_brier_skill_exact" in r1.stdout
    assert "[PASS] T4_perfect_system_corr_negative_item_skill_exact" in r1.stdout
    assert len([ln for ln in r1.stdout.splitlines() if ln.startswith("[PASS]")]) == 9
    assert "FAIL" not in r1.stdout


def test_lean_file_has_zero_sorry_and_all_public_theorems_in_compile_log() -> None:
    lean_src = LEAN_FILE.read_text()
    code_only = re.sub(r"/-.*?-/", "", lean_src, flags=re.S)
    code_only = re.sub(r"--.*", "", code_only)
    assert not re.search(r"\bsorry\b", code_only)
    assert not re.search(r"^\s*axiom\b", code_only, flags=re.M)
    public_thms = re.findall(r"^theorem\s+([A-Za-z0-9_]+)\b", code_only, flags=re.M)
    assert len(public_thms) == 9
    log_txt = (EXP_DIR / "lean" / "compile_output_28Nov2026.txt").read_text()
    assert "sorry" not in log_txt.lower()
    for thm in public_thms:
        assert f"AgreementKappaAudit.{thm}" in log_txt


def test_census_screening_and_readme_consistency() -> None:
    summary = json.loads((RESULTS / "audit_summary.json").read_text())
    assert summary["screening"]["A_LLM_JUDGE"]["included"] == 40
    assert summary["screening"]["B_AGENT_JUDGE"]["included"] == 20
    assert summary["stratum_a_llm_judge"]["n"] == 40
    assert summary["stratum_b_agent_judge"]["n"] == 20
    assert summary["combined_ab_systematic"]["n"] == 60
    assert summary["stratum_c_named_anchors"]["n"] == 16
    assert summary["stratum_c_named_anchors"]["C"]["k"] == 11
    for key, val in summary["hypotheses"].items():
        assert val == "SUPPORTED", f"Hypothesis {key} unexpectedly {val}"

    readme_txt = (EXP_DIR / "README.md").read_text()
    assert "11/16 (68.8%)" in readme_txt
    assert "12/16" not in readme_txt
    assert "6/25 < 33/100" in readme_txt
    assert "7/50" not in readme_txt
    assert "checked=400" in readme_txt

    rows = list(csv.DictReader((RESULTS / "systematic_census.csv").open()))
    assert len(rows) == 76
    stratum_b_ids = {r["arxiv_id"] for r in rows if r["stratum"] == "B_AGENT_JUDGE"}
    for excluded_id in ("2611.22949", "2610.26828", "2610.04832", "2609.39958"):
        assert excluded_id not in stratum_b_ids
    for repl_id in ("2608.00785", "2607.18529", "2607.07985", "2606.30887"):
        assert repl_id in stratum_b_ids

    by_stratum_id = {(r["stratum"], r["arxiv_id"]): r for r in rows}
    strict_c = sorted(r["arxiv_id"] for r in rows if r["stratum"] == "C_ANCHOR_TRILOGY" and int(r["P_strict_human"]) == 1)
    assert strict_c == ["2510.00263", "2610.37868"]
    ps_c = sorted(r["arxiv_id"] for r in rows if r["stratum"] == "C_ANCHOR_TRILOGY" and int(r["Ps"]) == 1)
    assert ps_c == ["2510.17638"]

    # Check ALL metadata & flag columns match for overlapping Strata A & C arXiv IDs
    shared_cols = [
        "judge_kind", "scale_encoding", "read_depth",
        "C", "A", "K", "R", "P_div", "P_strict_human", "Ps",
        "M1_point_estimate_output", "M2_sparse_human_labels", "M3_system_level_elo",
        "M4_algebraic_redundancy", "M5_human_interchangeability_framing", "M6_legacy_baseline_reuse",
    ]
    for shared_id in ("2611.26073", "2610.38076", "2610.37868", "2610.02877"):
        ra = by_stratum_id[("A_LLM_JUDGE", shared_id)]
        rc = by_stratum_id[("C_ANCHOR_TRILOGY", shared_id)]
        for col in shared_cols:
            assert ra[col] == rc[col], f"Mismatch on {shared_id} col {col}: A={ra[col]} vs C={rc[col]}"


def test_kappa_and_binary_metrics_match_lean_t1_t3b() -> None:
    mech = _load_mod("run_exp64_mechanisms", SCRIPTS / "run_exp64_mechanisms.py")

    y_true = np.array([1] * 50 + [0] * 50)
    y_pred = np.array([1] * 40 + [0] * 10 + [1] * 30 + [0] * 20)
    bm = mech.binary_metrics(y_true, y_pred)
    assert abs(bm["kappa"] - 0.2) < 1e-12
    assert abs(bm["mcc"] ** 2 - 1.0 / 21.0) < 1e-12
    assert bm["max_diff"] < 1e-12

    counts = np.array([[2, 3]] * 50 + [[3, 2]] * 50, dtype=float)
    H = np.array([[0.0, 1.0]] * 50 + [[1.0, 0.0]] * 50, dtype=float)
    W_norm = np.full((2, 100), 1.0 / 100.0)
    res = mech.exact_hh_hm_kappa(counts, H, W_norm)
    assert abs(res["a_hh"] - 0.4) < 1e-12 and abs(res["a_hm"] - 0.6) < 1e-12

    counts_inf = np.array([[400, 600]] * 50 + [[600, 400]] * 50, dtype=float)
    res_inf = mech.exact_hh_hm_kappa(counts_inf, H, W_norm)
    assert abs(res_inf["a_hm"] - 0.60) < 1e-6
    assert abs(res_inf["a_hh"] - 0.5195195) < 1e-3
    assert res_inf["k_hm"] > 4.9 * res_inf["k_hh"]


def test_real_mechanisms_outputs_and_two_axis_gridlines() -> None:
    msum = json.loads((RESULTS / "mechanisms_summary.json").read_text())
    assert msum["n_cells"] == 25
    assert msum["bootstrap_B"] == 4000
    assert msum["H64_M1_verdict"] == "SUPPORTED"
    assert msum["H64_M2_verdict"] == "SUPPORTED"
    assert msum["H64_M3_verdict"] == "SUPPORTED"
    assert msum["H64_M3_max_abs_diff_r_rho_taub_vs_mcc"] < 1e-12
    assert "H64_M2_dices_ordinal_nrps" in msum and "H64_M2_chaosnli_multiclass_brier" in msum
    assert abs(msum["exp57_parity_astra_dices350_skill_raw"] - (-0.14244500126070214)) < 1e-9

    # Enforce repository rule: matplotlib axes use two-axis .grid(True, ...) without single-axis restriction
    for fname in ("tally_audit.py", "run_exp64_mechanisms.py"):
        src = (SCRIPTS / fname).read_text()
        tree = ast.parse(src)
        grid_calls = [
            node for node in ast.walk(tree)
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == "grid"
            and node.args
            and isinstance(node.args[0], ast.Constant)
            and node.args[0].value is True
            and not any(kw.arg == "axis" for kw in node.keywords)
        ]
        assert len(grid_calls) >= 2, f"Expected >= 2 full two-axis .grid(True) calls in {fname}"
