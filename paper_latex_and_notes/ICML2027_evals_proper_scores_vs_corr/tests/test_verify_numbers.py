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
    assert "Missing required artifacts (36)" in output
    assert "exp123_results.json" in output


def test_check_count_drift_fails_closed():
    result = run_verifier({"VERIFY_NUMBERS_EXPECTED_CHECKS": "1"})
    output = result.stdout + result.stderr
    assert result.returncode == 1
    assert "Check-count drift" in output
