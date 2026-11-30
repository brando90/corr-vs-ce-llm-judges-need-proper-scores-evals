"""Tests for Experiment 73: R^2 vs. MSE vs. squared Pearson correlation."""
from pathlib import Path
import re
import subprocess
import sys

EXP_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = EXP_DIR.parent.parent
SCRIPT = EXP_DIR / "scripts" / "check_r2_mse_corr.py"
LEAN_FILE = EXP_DIR / "lean" / "R2MseCorrAudit.lean"


def test_numerics_deterministic_twice() -> None:
    r1 = subprocess.run(
        [sys.executable, str(SCRIPT)],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    r2 = subprocess.run(
        [sys.executable, str(SCRIPT)],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    assert r1.stdout == r2.stdout
    assert "ALL 6 CHECK GROUPS PASSED" in r1.stdout


def test_lean_compiles_clean_with_standard_axioms() -> None:
    src = LEAN_FILE.read_text()
    assert "sorry" not in src
    assert "admit" not in src
    assert not re.search(r"^\s*(?:private\s+)?axiom\s", src, re.MULTILINE)
    proc = subprocess.run(
        ["lean", LEAN_FILE.name],
        cwd=LEAN_FILE.parent,
        capture_output=True,
        text=True,
        check=True,
    )
    out = proc.stdout + proc.stderr
    assert "error:" not in out
    assert "sorryAx" not in out
    allowed = {"propext", "Classical.choice", "Quot.sound"}
    axiom_lines = [ln for ln in out.splitlines() if "depends on axioms:" in ln or "does not depend on any axioms" in ln]
    public_theorems = set(re.findall(r"^theorem (\w+)", src, re.MULTILINE))
    checked_theorems = {line.split("'")[1].split(".")[-1] for line in axiom_lines}
    assert len(axiom_lines) == 11
    assert checked_theorems == public_theorems
    for ln in axiom_lines:
        if "depends on axioms:" in ln:
            raw = ln.split("[", 1)[1].rsplit("]", 1)[0]
            used = {tok.strip() for tok in raw.split(",") if tok.strip()}
            assert used <= allowed, f"Unexpected axioms in line: {ln}"
