"""Deterministic checks of item weighting, label mapping and paired selection."""
from pathlib import Path
import sys
import importlib

import numpy as np
import pytest

# Resolve the local experiment even if a sibling uses the same module names.
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
old = {name: sys.modules.pop(name, None) for name in ["prepare", "forecast", "analyze"]}
a = importlib.import_module("analyze")
prep = importlib.import_module("prepare")
for key, module in old.items():
    if module is not None:
        sys.modules[key] = module
    else:
        sys.modules.pop(key, None)
sys.path.pop(0)


def test_trace():
    assert prep.norm(prep.clean(" aNEWLINE_TOKEN TAB_TOKENb ")) == "a b"
    q = np.eye(7)[None]
    r, m = a.losses(q)
    for y in range(7):
        np.testing.assert_allclose(r[0, y], abs(a.GRADES-y)/6, atol=1e-14)
        np.testing.assert_allclose(m[0, y], (a.GRADES-y)**2, atol=1e-14)
    assert (r[0, 0, 6], m[0, 0, 6]) == (1, 36)


def test_direct_vote_loop():
    rng = np.random.default_rng(17)
    q = rng.dirichlet(np.ones(7), (25, 4))
    base = np.ones(7)/7
    count = rng.integers(1, 8, (25, 7))
    risk = a.test_losses(q, count, base)
    for i, votes in enumerate(count):
        for j, pred in enumerate([*q[i], base]):
            labels = np.repeat(a.GRADES, votes)
            direct = np.mean([(sum(pred[:t+1]) - float(y <= t))**2 for y in labels for t in range(6)])
            assert risk[i, j] == pytest.approx(direct, abs=1e-13)


def test_disjoint_panel_and_vote_mapping():
    idx = np.arange(130)
    c = np.eye(7, dtype=int)[idx % 7] * 8
    items, y = a.panels(np.random.default_rng(42), idx, c, 100)
    assert all(len(set(r)) == 100 for r in items)
    np.testing.assert_array_equal(y, items % 7)


def test_selection():
    rng = np.random.default_rng(199)
    idx = np.arange(100)
    y = (idx % 7)[None]
    q = rng.dirichlet(np.ones(7), (100, 4))
    q[:, 2] = np.eye(7)[y[0]]
    loss = a.losses(q)
    picks = a.choose(loss, idx[None], y, q @ a.GRADES, loss)
    assert (picks == 2).all()
    np.testing.assert_allclose(a.gains(np.array([[0, 0], [0, 1]]), np.array([.1, .2, .4])), [12.5, 75])


def test_equal_means():
    q = np.zeros((1, 2, 7))
    q[0, 0, 3], q[0, 1, 0], q[0, 1, 6] = 1, .5, .5
    r, m = a.losses(q)
    np.testing.assert_array_equal(m[0, :, 0], m[0, :, 1])
    assert r[0, 3, 0] == 0 and r[0, 3, 1] == .25


def test_inference_all_zero_and_holm():
    result = a.inference(np.zeros(2), np.zeros((3999, 2)))
    assert all(row["decision"] == "unresolved" and row["p_holm"] == 1 for row in result.values())
    point = np.array([-.25, 2.0])
    draws = point + np.linspace(-.01, .01, 3999)[:, None]
    res = a.inference(point, draws)
    assert res["MSE"]["decision"] == "loss" and res["constant"]["decision"] == "win"
    assert res["MSE"]["p_holm"] == res["constant"]["p_holm"] == .0005


def test_calibration_leakage():
    rng = np.random.default_rng(1483)
    train = rng.normal(size=(200, 4, 7))
    votes = rng.integers(0, 8, size=(200, 7))
    other = rng.normal(size=(8, 4, 7))
    expected = a.calibrate(train, votes, other)
    other[4:] *= -100
    np.testing.assert_allclose(a.calibrate(train, votes, other)[:4], expected[:4], atol=1e-13)


def test_spearman_ties():
    rng = np.random.default_rng(11)
    x = rng.integers(7, size=(4, 100, 4))
    y = rng.integers(7, size=(4, 100))
    r = a.correlations(a.rankdata(x, axis=1), a.rankdata(y, axis=1))
    for i in range(4):
        for j in range(4):
            assert r[i, j] == pytest.approx(a.spearmanr(x[i, :, j], y[i]).statistic, abs=1e-12)


def test_sha_format():
    assert len(prep.FILES) == 3
    for name, digest in prep.FILES.items():
        raw = next(l.split()[-1] for l in prep.PLAN.splitlines() if l.startswith("- " + name))
        assert len(digest) == 64 and int(digest, 16) == int(raw, 16)


def test_primary_decision_uses_only_final_comparisons():
    wins = {"MSE": {"decision": "win"}, "constant": {"decision": "win"}}
    assert a.useful_advantage(1.0, wins)
    assert not a.useful_advantage(0.9999, wins)
    for name in wins:
        assert not a.useful_advantage(1.5, {**wins, name: {"decision": "unresolved"}})
