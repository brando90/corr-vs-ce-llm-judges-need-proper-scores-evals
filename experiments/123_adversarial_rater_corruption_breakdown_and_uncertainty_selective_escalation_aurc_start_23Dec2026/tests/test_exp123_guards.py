from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

EXP123_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP123_DIR / "scripts"))
import run_exp123 as R123  # noqa: E402


def test_corrupt_votes_modes():
    rng = np.random.default_rng(42)
    y = np.array([0, 1, 2, 3, 4] * 20, dtype=np.int64)
    assert np.array_equal(R123.corrupt_votes(y, 5, 0.0, "uniform_spammer", rng), y)
    assert np.all(R123.corrupt_votes(y, 5, 1.0, "midpoint_clicker", rng) == 2)
    assert np.array_equal(R123.corrupt_votes(y, 5, 1.0, "contrarian_flip", rng), 4 - y)


def test_self_uncertainty_identity():
    q = np.array([[1.0, 0.0, 0.0], [0.5, 0.0, 0.5], [0.2, 0.3, 0.5]])
    u = R123.self_uncertainty_vec(q)
    assert abs(u[0] - 0.0) < 1e-12
    assert abs(u[1] - 0.25) < 1e-12
    assert u[2] > 0.0


def test_selective_portfolio_monotone_in_alpha():
    rps = np.array([0.40, 0.10, 0.30, 0.05, 0.25])
    oracle = np.array([0.10, 0.05, 0.10, 0.05, 0.10])
    u = np.array([0.9, 0.1, 0.7, 0.05, 0.5])
    by_a, aurc = R123.selective_portfolio_risks(rps, oracle, u)
    assert by_a[0.50] <= by_a[0.20] <= by_a[0.0]
    assert aurc <= by_a[0.0]


def test_within_judge_uncertainty_beats_random_when_correlated():
    # Higher uncertainty items have larger excess error
    oracle = np.zeros(100)
    u = np.linspace(0.0, 1.0, 100)
    rps = u * 0.5
    by_a, _ = R123.selective_portfolio_risks(rps, oracle, u)
    rand20 = 0.80 * float(np.mean(rps))
    assert by_a[0.20] < rand20
