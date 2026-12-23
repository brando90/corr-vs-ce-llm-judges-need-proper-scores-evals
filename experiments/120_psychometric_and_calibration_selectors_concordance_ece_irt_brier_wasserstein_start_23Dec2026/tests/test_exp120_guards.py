"""Unit tests for Exp 120 psychometric & calibration-aware selectors."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

EXP120_SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(EXP120_SCRIPTS))
import run_exp120 as R120  # noqa: E402


def test_lins_concordance_penalizes_location_shift():
    y = np.array([0.0, 1.0, 2.0, 3.0, 4.0])
    assert abs(R120.lins_concordance(y, y) - 1.0) < 1e-12
    # Adding +2 shift keeps Pearson = 1.0 but strictly drops Lin's rho_c
    shifted = y + 2.0
    assert R120.lins_concordance(shifted, y) < 0.6


def test_ece10_bounds_and_perfect_calibration():
    # Always predict class 0 with 0.5 confidence and 50% accuracy -> ECE = 0
    q = np.tile([0.5, 0.5], (100, 1))
    y = np.array([0] * 50 + [1] * 50)
    assert abs(R120.argmax_ece(q, y) - 0.0) < 1e-12
    # Overconfident wrong predictor -> ECE = 1.0
    q_bad = np.tile([1.0, 0.0], (100, 1))
    y_bad = np.ones(100, dtype=int)
    assert abs(R120.argmax_ece(q_bad, y_bad) - 1.0) < 1e-12


def test_w1_binary_equals_abs_prob_diff():
    q = np.array([[0.7, 0.3], [0.2, 0.8]])
    h = np.array([[0.5, 0.5], [0.9, 0.1]])
    w1 = R120.w1_vec(q, h)
    assert np.allclose(w1, [0.2, 0.7])
