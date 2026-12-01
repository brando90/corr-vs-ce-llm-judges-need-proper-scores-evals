"""Deterministic checks for Experiment 76."""
import json
import subprocess
import sys
from fractions import Fraction as Fr
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
from run_exp76 import floor, score_all_labels, temper  # noqa: E402


def test_exact_fraction_checks_pass():
    r = subprocess.run([sys.executable, str(HERE.parent / "scripts" / "exact_checks.py")], capture_output=True, text=True)
    assert r.returncode == 0 and "ALL PASS" in r.stdout


def test_l1_identity_numeric():
    rng = np.random.default_rng(0)
    q = rng.dirichlet(np.ones(3), 500); p = rng.dirichlet(np.ones(3), 500)
    S = score_all_labels(q)
    lhs = (S["l1"] * p).sum(1)
    assert np.abs(lhs - (1 + (floor(q) * (1 - 2 * p)).sum(1))).max() < 1e-12
    assert np.abs(S["l1"] - 2 * (1 - floor(q))).max() < 1e-12  # single-label L1 = 2 (1 - q_y)


def test_temper_limits():
    q = np.array([[0.5, 0.3, 0.2], [0.4, 0.4, 0.2]])
    assert np.allclose(temper(q, 0.0), [[1, 0, 0], [0.5, 0.5, 0]])
    assert np.allclose(temper(q, float("inf")), 1 / 3)
    assert np.allclose(temper(q, 1.0), q)


def test_claimed_false_truthful_minimizes_l1():
    p = np.array([[0.5, 0.3, 0.2]])
    el1 = lambda q: float((score_all_labels(q)["l1"] * p).sum())
    eb = lambda q: float((score_all_labels(q)["brier"] * p).sum())
    assert el1(np.array([[1.0, 0, 0]])) < el1(p)          # L1 prefers the argmax (improper)
    assert eb(p) < eb(np.array([[1.0, 0, 0]]))            # Brier prefers the truth
    assert Fr(31, 25) == 2 * (1 - (Fr(1, 2) ** 2 + Fr(3, 10) ** 2 + Fr(1, 5) ** 2))


def test_results_file_consistent():
    R = json.load(open(HERE.parent / "results" / "exp76_results.json"))
    assert R["meta"]["identity_max_abs_err"] < 1e-12
    assert R["meta"]["n_items"] == 600
