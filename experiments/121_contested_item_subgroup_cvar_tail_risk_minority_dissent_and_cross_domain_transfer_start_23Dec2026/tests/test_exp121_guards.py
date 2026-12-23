"""Unit tests for Exp 121 CVaR_0.20, event Brier, and OOD transfer."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

EXP121_SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(EXP121_SCRIPTS))
import run_exp121 as R121  # noqa: E402


def test_cvar_tail_exact():
    losses = np.array([0.0, 0.1, 0.2, 0.3, 1.0])
    # Worst 20% = 1 item = 1.0
    assert abs(R121.cvar_tail(losses, 0.20) - 1.0) < 1e-12
    # Worst 40% = 2 items = mean(0.3, 1.0) = 0.65
    assert abs(R121.cvar_tail(losses, 0.40) - 0.65) < 1e-12


def test_event_brier_strictly_proper():
    h = np.array([0.2, 0.8, 0.5, 0.1])
    b_true = R121.event_brier(h, h)
    b_shifted = R121.event_brier(np.clip(h + 0.15, 0.0, 1.0), h)
    assert b_true < b_shifted


def test_ood_pair_disjoint_smoke():
    rng = np.random.default_rng(11)
    Q_s = rng.dirichlet([1.0, 1.0, 1.0], size=(3, 60))
    H_s = rng.dirichlet([1.0, 1.0, 1.0], size=60)
    Q_t = rng.dirichlet([1.0, 1.0, 1.0], size=(3, 40))
    H_t = rng.dirichlet([1.0, 1.0, 1.0], size=40)
    out = R121._eval_ood_pair("smoke", Q_s, H_s, Q_t, H_t, 3, n_budget=30, reps=10, splits=3, seed=1)
    assert out["n_source"] == 60 and out["n_target"] == 40
