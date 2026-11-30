"""pytest wrapper: the numerical claim checks pass and are deterministic."""
import pathlib
import subprocess
import sys

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / "numerics" / "check_claims.py"


def run():
    return subprocess.run([sys.executable, str(SCRIPT)], capture_output=True, text=True)


def test_all_checks_pass_and_deterministic():
    a, b = run(), run()
    assert a.returncode == 0, a.stdout
    assert a.stdout == b.stdout
    assert not any(line.startswith("FAIL ") for line in a.stdout.splitlines())
    assert "checks=30 failures=0" in a.stdout
