"""Failure-mode tests for the paper artifact and compliance verifier."""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

PAPER = Path(__file__).resolve().parents[1]
SCRIPT = PAPER / "scripts" / "verify_numbers.py"


def run_verifier(extra_env: dict[str, str]) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env.update(extra_env)
    return subprocess.run(
        [sys.executable, str(SCRIPT)],
        text=True,
        capture_output=True,
        env=env,
        timeout=120,
        check=False,
    )


def test_missing_required_artifacts_fail_closed(tmp_path: Path):
    result = run_verifier({"VERIFY_NUMBERS_REPO": str(tmp_path)})
    output = result.stdout + result.stderr
    assert result.returncode == 2
    assert "Missing required artifacts (69)" in output
    assert "exp123_results.json" in output


def test_check_count_drift_fails_closed():
    result = run_verifier({"VERIFY_NUMBERS_EXPECTED_CHECKS": "1"})
    output = result.stdout + result.stderr
    assert result.returncode == 1
    assert "Check-count drift" in output


def test_changed_numbers_in_exploratory_results_fail(tmp_path: Path):
    """A number that exists elsewhere in the paper cannot validate a changed table row."""
    import shutil

    copy = tmp_path / "paper"
    copy.mkdir()
    (copy / "scripts").mkdir()
    shutil.copy2(SCRIPT, copy / "scripts")
    for folder in ("generated", "sections", "figures"):
        shutil.copytree(PAPER / folder, copy / folder)
    for name in ("main.tex", "main.pdf", "refs.bib", "main.bbl"):
        shutil.copy2(PAPER / name, copy)
    appendix = copy / "sections/B_overnight_appendix.tex"
    appendix.write_text(appendix.read_text().replace("0.3296 & 1,947", "0.6799 & 1,947")
                        .replace("0.11105 $[0.10548", "0.11105 $[0.10549"))
    frank = copy / "sections/D_individual.tex"
    frank.write_text(frank.read_text().replace("Mean squared error & ", "Corrupted row & ")
                     .replace("MSE & 0.035472", "MSE & 0.035471"))
    result = subprocess.run(
        [sys.executable, str(copy / "scripts" / SCRIPT.name)],
        env={**os.environ, "VERIFY_NUMBERS_REPO": str(PAPER.parents[1])},
        text=True, capture_output=True, timeout=120, check=False,
    )
    assert result.returncode == 1, result.stderr
    assert "Exp148 appendix mismatch" in result.stdout
    assert "Exp149 appendix mismatch" in result.stdout
    assert "Exp133 HelpSteer2 Raw" in result.stdout
    assert "Exp132C proper_minus_constant" in result.stdout
