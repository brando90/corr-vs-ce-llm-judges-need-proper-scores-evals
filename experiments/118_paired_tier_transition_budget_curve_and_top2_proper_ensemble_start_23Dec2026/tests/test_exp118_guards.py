"""Integrity and anti-leakage unit tests for Exp 118."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

EXP118_SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(EXP118_SCRIPTS))
import run_exp118 as R118  # noqa: E402


def test_pick_top2_distinct_and_ordered():
    rng = np.random.default_rng(42)
    vals = np.array([0.1, 0.9, 0.5, 0.8])
    j1, j2 = R118.pick_top2(vals, rng)
    assert j1 == 1
    assert j2 == 3
    assert j1 != j2


def test_top2_ensemble_jensen_improvement_on_synthetic_pool():
    """On a noisy pool of 3 equally good independent judges, equal-weight Top-2 simplex beats Top-1 on expected RPS."""
    rng = np.random.default_rng(123)
    N, K = 400, 5
    true_p = rng.dirichlet(np.ones(K), size=N)
    Q = []
    for _ in range(4):
        noise = rng.dirichlet(np.ones(K) * 15.0, size=N)
        q = 0.7 * true_p + 0.3 * noise
        Q.append(q / q.sum(axis=-1, keepdims=True))
    Q = np.stack(Q, axis=0)
    ds = {
        "name": "synth_jensen",
        "family": "Synth",
        "pool_type": "frontier",
        "K": K,
        "judges": [f"j{i}" for i in range(4)],
        "Q": Q,
        "C": true_p * 5.0,
        "H": true_p,
        "clusters": [f"c{i}" for i in range(N)],
    }
    out = R118.run_part_b_top2_ensemble([ds], n_budget=100, reps=20, splits=3)
    gain = out["per_pool"][0]["top2_pr_vs_top1_pr"]["mean"]
    assert gain > 0.0, f"Expected positive Jensen gain for Top-2 Proper over Top-1 Proper, got {gain}"


def test_part_a_small_budget_smoke_no_leak():
    rng = np.random.default_rng(7)
    N, K, J = 120, 3, 4
    H = rng.dirichlet(np.ones(K), size=N)
    Q = rng.dirichlet(np.ones(K) * 2.0, size=(J, N))
    ds = {
        "name": "synth_budget",
        "family": "Synth",
        "pool_type": "open_weight",
        "K": K,
        "judges": [f"j{i}" for i in range(J)],
        "Q": Q,
        "C": H * 3.0,
        "H": H,
        "clusters": [f"g{i // 2}" for i in range(N)],
    }
    res = R118.run_part_a_budget_curve([ds], budgets=(25, 50), reps=5, splits=2)
    assert "25" in res and "50" in res
    assert res["25"]["n_pools"] == 1
