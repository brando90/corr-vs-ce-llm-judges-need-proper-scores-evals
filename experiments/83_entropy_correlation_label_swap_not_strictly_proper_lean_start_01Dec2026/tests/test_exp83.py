"""pytest for Experiment 83: numeric claims pass, claimed-false statements fail, outputs are deterministic."""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "scripts"))


def run(script):
    return subprocess.run([sys.executable, str(HERE / "scripts" / script)], capture_output=True, text=True)


def test_numeric_checks_pass_and_deterministic():
    a, b = run("numeric_checks.py"), run("numeric_checks.py")
    assert a.returncode == 0 and "FAIL" not in a.stdout
    assert a.stdout == b.stdout
    assert a.stdout == (HERE / "results" / "numeric_checks_output.txt").read_text()


def test_swap_identities_small_instance():
    p = np.array([0.5, 0.9, 0.2])
    hb = lambda x: -(x * np.log(x) + (1 - x) * np.log(1 - x))
    assert np.allclose(hb(1 - p), hb(p))
    assert abs(np.corrcoef(hb(p), hb(1 - p))[0, 1] - 1) < 1e-12
    brier = lambda p, q: p * (1 - q) ** 2 + (1 - p) * q ** 2
    assert np.allclose(brier(p, 1 - p) - brier(p, p), (1 - 2 * p) ** 2)


def test_claimed_false_constant_entropy_is_undefined():
    p = np.array([0.2, 0.8, 0.2, 0.8])
    hb = -(p * np.log(p) + (1 - p) * np.log(1 - p))
    assert np.ptp(hb) < 1e-15  # constant entropies: Pearson is undefined, so the theorem needs non-constant H


def test_real_results_hypotheses_recorded():
    r = json.loads((HERE / "results" / "exp83_real_results.json").read_text())
    assert r["H1_pass"] and r["H2_pass"]
    assert len(r["H2"]) == 24
