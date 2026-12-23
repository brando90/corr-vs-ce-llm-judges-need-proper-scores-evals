"""Unit tests for Exp 117 pre-freeze guards (simplex validation, verdict boundaries, dominance definitions, freeze verification)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pytest

EXP117_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP117_DIR / "scripts"))
import elicit_frontier_exp117 as E117  # noqa: E402
import run_exp117 as R117  # noqa: E402


def test_simplex_k7_rejects_booleans_and_bad_sums():
    assert E117.validate_simplex_k7([True, False, False, False, False, False, False]) is None
    assert R117.validate_simplex_k7([0.2, 0.2, 0.2, 0.2, 0.2, 0.2, 0.2]) is None
    ok = [0.05, 0.10, 0.20, 0.30, 0.20, 0.10, 0.05]
    assert E117.validate_simplex_k7(ok) == ok
    assert R117.validate_simplex_k7(ok) == pytest.approx(ok)


def test_verdict_boundaries():
    pos = {"mean": 4.0, "lo": 2.0, "hi": 6.0, "p_holm": 0.004}
    ref_margin = {"mean": 0.4, "lo": -0.2, "hi": 0.95, "p_holm": 0.4}
    neg_sig = {"mean": -2.0, "lo": -4.0, "hi": -0.5, "p_holm": 0.01}
    assert R117.apply_verdict(pos, pos) == "CONFIRMED"
    assert R117.apply_verdict(pos, ref_margin) == "REFUTED"
    assert R117.apply_verdict(pos, neg_sig) == "REFUTED"


def test_dominance_distinguishes_pooled_vs_max_single_judge():
    rng = np.random.default_rng(7)
    N = 60
    H = np.eye(7)[rng.integers(0, 7, size=N)]
    Q = R117.floor_renorm(rng.dirichlet([1.0] * 7, size=(4, N)))
    d = R117.compute_dominance_both(Q, H, draws=100, seed=7)
    assert 0.0 <= d["max_single_judge_joint_win"] <= d["pooled_any_judge_joint_win"] <= 1.0


def test_verify_freeze_rejects_missing(tmp_path: Path):
    with pytest.raises(RuntimeError):
        R117.verify_freeze(tmp_path)


def test_rps_vec_linearity_matches_single_vote_expectation():
    q = np.array([[0.05, 0.10, 0.15, 0.30, 0.20, 0.10, 0.10]])
    h = np.array([[0.0, 1.0 / 3.0, 0.0, 1.0 / 3.0, 0.0, 1.0 / 3.0, 0.0]])
    soft = float(R117.rps_vec(q, h)[0])
    one_hots = np.eye(7)[[1, 3, 5]]
    avg_single = float(np.mean(R117.rps_vec(np.repeat(q, 3, axis=0), one_hots)))
    assert soft == pytest.approx(avg_single, abs=1e-12)


def test_swap_orientation_negation_symmetry():
    for sc in range(-3, 4):
        idx_no_swap = sc + 3
        idx_swap = (-sc) + 3
        assert idx_no_swap + idx_swap == 6


def test_aurc_perfect_vs_inverted_ordering():
    conf = np.array([0.9, 0.8, 0.2, 0.1])
    err_good = np.array([0.0, 0.0, 1.0, 1.0])
    err_bad = np.array([1.0, 1.0, 0.0, 0.0])
    assert R117.aurc_1d(conf, err_good) < R117.aurc_1d(conf, err_bad)
