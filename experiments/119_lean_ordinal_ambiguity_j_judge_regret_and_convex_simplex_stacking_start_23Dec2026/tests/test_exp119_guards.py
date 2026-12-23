"""Unit tests and anti-leakage guards for Exp 119B convex proper simplex stacking."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

EXP119_SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(EXP119_SCRIPTS))
import run_exp119_convex_stacking as R119  # noqa: E402


def test_closed_form_weight_collapses_to_one_on_dominant_judge():
    """Verify Theorem ordinalRPS_dominant_no_dilution empirically in closed_form_convex_top2_weight."""
    N, K = 200, 3
    q1 = np.tile([0.9, 0.05, 0.05], (N, 1))
    q2 = np.tile([0.05, 0.05, 0.9], (N, 1))
    Q_val = np.stack([q1, q2], axis=0)
    # Judge 1 has risk 0.02, Judge 2 has risk 0.90 >> D_CDF
    w_star = R119.closed_form_convex_top2_weight(Q_val, np.array([0.02, 0.90]), 0, 1)
    assert w_star == 1.0


def test_closed_form_weight_half_on_equal_risk_diverse_judges():
    N, K = 200, 3
    q1 = np.tile([0.8, 0.1, 0.1], (N, 1))
    q2 = np.tile([0.1, 0.1, 0.8], (N, 1))
    Q_val = np.stack([q1, q2], axis=0)
    w_star = R119.closed_form_convex_top2_weight(Q_val, np.array([0.25, 0.25]), 0, 1)
    assert abs(w_star - 0.5) < 1e-12


def test_simplex_qp_returns_valid_simplex_and_beats_dominant_dilution():
    rng = np.random.default_rng(7)
    N, K = 150, 3
    true_p = rng.dirichlet([2.0, 2.0, 2.0], size=N)
    y = np.array([rng.choice(K, p=true_p[i]) for i in range(N)])
    h_oh = np.eye(K)[y]
    q_good = 0.95 * true_p + 0.05 / K
    q_bad = np.tile([0.9, 0.05, 0.05], (N, 1))
    Q_val = np.stack([q_good, q_bad], axis=0)
    w = R119.solve_simplex_rps(Q_val, h_oh)
    assert np.all(w >= -1e-9) and abs(w.sum() - 1.0) < 1e-6
    assert w[0] > 0.85, f"Expected simplex stacker to put >0.85 weight on dominant judge, got {w}"
