"""Regression checks for the Experiment 74 exact numerics and Lean proof receipts."""
from collections import Counter
import json
from pathlib import Path
import re
import subprocess
import sys

EXP_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = EXP_DIR.parent.parent
SCRIPT = EXP_DIR / "scripts" / "check_mse_moments_and_antiproperness.py"
LEAN_FILE = EXP_DIR / "lean" / "MseMomentsAndJudgeAudit.lean"
REQUIRED_THEOREMS = {
    "mse_zero_iff_eq_on_support",
    "mse_zero_implies_all_expectations_equal",
    "mse_zero_implies_all_moments_equal",
    "same_marginal_first_two_moments_diff_third_witness",
    "positive_mse_same_joint_second_moments_diff_third_witness",
    "scaled_positive_mse_diff_third",
    "item_indep_mse_decomp_general",
    "item_indep_mse_ge_cond_var_general",
    "item_indep_mse_truthful_eq_twice_var_general",
    "item_indep_mse_point_mass_general",
    "binary_label_tie_witness",
    "grid_nearest_risk_and_equality",
    "sampled_judge_mse_strictly_antiproper_general",
    "sampled_judge_mse_antiproper_concrete_witness",
    "brier_raw_risk_decomp_general",
    "brier_zero_excess_implies_all_cond_moments_equal",
    "brier_positive_floor_yet_unique_witness",
}


def test_numerics_deterministic_twice() -> None:
    outputs = []
    for _ in range(2):
        run = subprocess.run(
            [sys.executable, str(SCRIPT)], cwd=REPO_ROOT, capture_output=True, check=True
        )
        assert not run.stderr
        outputs.append(run.stdout)
    assert outputs[0] == outputs[1]
    assert outputs[0] == (EXP_DIR / "results" / "numerics_output_30Nov2026.txt").read_bytes()
    lines = outputs[0].splitlines()
    assert lines[0] == b"Exact Fraction checks, seed=2026113074"
    assert sum(line.startswith(b"PASS ") for line in lines) == 6
    assert lines[-1] == b"ALL 6 CHECK GROUPS PASSED"


def test_lean_compiles_clean_with_standard_axioms() -> None:
    src = LEAN_FILE.read_text()
    assert not re.search(r"\b(sorry|admit|native_decide)\b|^\s*(?:private\s+)?axiom\s", src, re.M)
    pin = LEAN_FILE.with_name("lean-toolchain").read_text().strip()
    assert pin == "leanprover/lean4:v4.36.0"
    run = subprocess.run(
        ["elan", "run", pin, "lean", "-DwarningAsError=true", "--json", str(LEAN_FILE)],
        cwd=REPO_ROOT, capture_output=True, text=True, check=True,
    )
    assert not run.stderr
    names = re.findall(r"^theorem\s+(\w+)\b", src, re.M)
    assert set(names) == REQUIRED_THEOREMS and len(names) == len(REQUIRED_THEOREMS)
    namespace = "MseMomentsAndJudgeAudit."
    expected = Counter(namespace + name for name in names)
    printed = Counter(re.findall(r"^#print axioms (\S+)\s*$", src, re.M))
    assert printed == expected
    observed = Counter()
    allowed = {"propext", "Classical.choice", "Quot.sound"}
    for line in run.stdout.splitlines():
        msg = json.loads(line)
        assert msg["severity"] == "information", msg["data"]
        record = re.fullmatch(
            r"'([^']+)' (?:does not depend on any axioms|depends on axioms: \[([^\]]+)\])",
            msg["data"],
        )
        assert record, msg["data"]
        observed[record[1]] += 1
        if record[2]:
            assert {axiom.strip() for axiom in record[2].split(",")} <= allowed, msg["data"]
    assert observed == expected
