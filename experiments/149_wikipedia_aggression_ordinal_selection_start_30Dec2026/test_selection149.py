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
