"""Experiment 90 unit tests: run with `python -m pytest experiments/90_*/tests -q`."""
from __future__ import annotations

import re
import sys
from fractions import Fraction as F
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import lib90 as L  # noqa: E402
import summarize as SM  # noqa: E402
import toy_exact as T  # noqa: E402
from judge_scores.core import scores_vs_distribution  # noqa: E402

LEAN = (HERE.parent / "lean" / "SelectionSC" / "Basic.lean").read_text()


def test_toy_numbers_match_lean_statements():
    r, Vp, _ = T.rows()
    assert Vp == F(1, 10)
    want = {
        "qCal": (F(1, 100), F(9, 10), F(1, 100)),
        "qAff": (F(91, 1600), F(1), F(0)),
        "qMono": (F(533, 6400), F(1690, 2891), F(1201, 28910)),
    }
    for j, (raw, rho2, aff) in want.items():
        assert r[j]["raw_brier_excess"] == raw and r[j]["rho2"] == rho2 and r[j]["affine_recal_excess"] == aff
    for s in ("excess qCal = 1/100", "excess qAff = 91/1600", "excess qMono = 533/6400", "rho2 qCal = 9/10", "rho2 qMono = 1690/2891",
              "affExcess qMono = 1201/28910", "affExcess qAff = 0"):
        assert s in LEAN, s
    assert r["qMono"]["monotone_recal_excess"] == 0 and r["qAff"]["monotone_recal_excess"] == 0 and r["qCal"]["monotone_recal_excess"] == F(1, 100)
    assert "sorry" not in re.sub(r"--.*", "", LEAN)


def test_pearson_all_matches_numpy():
    rng = np.random.default_rng(0)
    E = rng.random((30, 4))
    y = rng.random(30)
    r = L.pearson_all(E, y)
    for j in range(4):
        assert abs(r[j] - np.corrcoef(E[:, j], y)[0, 1]) < 1e-12
    E[:, 1] = 0.3
    assert np.isnan(L.pearson_all(E, y)[1])


def test_label_scores_match_library():
    rng = np.random.default_rng(1)
    P = rng.dirichlet(np.ones(3), size=(7, 2))
    for rule in ("brier", "nrps", "ce"):
        s = L.label_scores(P, rule)
        for y in range(3):
            h = np.tile(np.eye(3)[y], (7, 1))
            assert np.allclose(s[:, 1, y], scores_vs_distribution(P[:, 1], h, rule))


def test_pick_breaks_ties_uniformly_and_skips_nan():
    rng = np.random.default_rng(2)
    picks = [L.pick(np.array([1.0, 1.0, 0.5, np.nan]), rng, True) for _ in range(2000)]
    assert set(picks) == {0, 1} and 0.4 < np.mean(picks) < 0.6
    assert L.pick(np.array([np.nan, 0.2, 0.1]), rng, False) == 2


def test_sample_ratings_without_replacement_and_valid():
    rng = np.random.default_rng(3)
    rows = np.array([[0, 1, 2, -1, -1], [3, 3, 4, 5, -1]])
    for _ in range(200):
        y = L.sample_ratings(rows, 3, rng)
        assert sorted(y[0].tolist()) == [0, 1, 2]
        assert (y[1] >= 0).all() and sorted(y[1].tolist()) in ([3, 3, 4], [3, 3, 5], [3, 4, 5])


def test_fit_ordinal_valid_probabilities():
    rng = np.random.default_rng(4)
    s = rng.random(40) * 5
    C = np.stack([np.bincount(np.clip(np.round(x + rng.normal(size=4)), 0, 5).astype(int), minlength=6) for x in s]).astype(float)
    p = L.fit_ordinal(s, C)(np.linspace(0, 5, 11))
    assert p.shape == (11, 6) and np.allclose(p.sum(1), 1) and (p > 0).all()
    assert (p @ np.arange(6))[-1] > (p @ np.arange(6))[0]


def test_power_fit_recovers_exponent():
    N = np.array([4, 8, 16, 32, 64, 128, 256], float)
    f = SM.fit(N, 0.2 + 3.0 * N ** -0.8)
    assert abs(f["power"]["b"] - 0.8) < 1e-3 and abs(f["power"]["c"] - 0.2) < 1e-3
