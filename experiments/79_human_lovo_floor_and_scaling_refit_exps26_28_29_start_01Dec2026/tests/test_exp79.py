"""Experiment 79 (12-01-2026) pytest checks (PROTOCOL.md Section 7 item 2).

Run from the experiment folder: .venv-at3747-corrce_h2/bin/python -m pytest -q tests/test_exp79.py
Deterministic: fixed seeds (500 Dirichlet laws from SeedSequence([20261201, 79, 999])), exact fractions where rational.
"""
from __future__ import annotations

import hashlib
import importlib.util
import itertools
import math
import subprocess
import sys
from fractions import Fraction as Fr
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "scripts"))
sys.path.insert(0, str(HERE.parents[1] / "src" / "judge_scores"))
import lib79  # noqa: E402
from judge_scores import core  # noqa: E402

E29 = next(HERE.parent.glob("29_*"))


def multinomial_counts(K, m):
    for cut in itertools.combinations(range(m + K - 1), K - 1):
        prev, c = -1, []
        for x in cut + (m + K - 1,):
            c.append(x - prev - 1)
            prev = x
        yield c


def multinomial_prob(c, p):
    c = [int(x) for x in c]
    coef = math.factorial(sum(c))
    for x in c:
        coef //= math.factorial(x)
    return coef * float(np.prod([q ** x for q, x in zip(p, c)]))


# ------------------------------------------------------------------------------------ floors
def test_ustat_equals_population_floor_500_dirichlet_laws():
    """E[U-statistic] over all vote panels equals the population Bayes floor (nRPS and Brier), 500 Dirichlet laws."""
    rng = np.random.default_rng(np.random.SeedSequence([20261201, 79, 999]))
    worst = 0.0
    for _ in range(500):
        K = int(rng.integers(2, 7))
        m = int(rng.integers(2, 6))
        p = rng.dirichlet(np.ones(K))
        cs = np.array(list(multinomial_counts(K, m)), float)
        pr = np.array([multinomial_prob(c, p) for c in cs])
        fl = lib79.bayes_floors(cs)
        F = np.cumsum(p)[:-1]
        pop_nrps = (F * (1 - F)).sum() / (K - 1)
        pop_brier = 1 - (p ** 2).sum()
        worst = max(worst, abs(pr @ fl["nrps_bayes"] - pop_nrps), abs(pr @ fl["brier_bayes"] - pop_brier))
    assert worst < 1e-12, worst


def test_ustat_closed_form_exact_fractions():
    """Pair average over distinct votes == m/(m-1) x plug-in, exact, both floors (implementation in lib79 uses floats)."""
    rng = np.random.default_rng(20261201)
    for _ in range(200):
        K, m = int(rng.integers(2, 7)), int(rng.integers(2, 30))
        v = rng.integers(0, K, size=m)
        c = np.bincount(v, minlength=K)
        pair = Fr(sum(abs(int(a) - int(b)) for i, a in enumerate(v) for j, b in enumerate(v) if i != j), m * (m - 1) * 2 * (K - 1))
        assert abs(float(pair) - lib79.bayes_floors(c[None])["nrps_bayes"][0]) < 1e-12
        pairb = Fr(sum(int(a != b) for i, a in enumerate(v) for j, b in enumerate(v) if i != j), m * (m - 1))
        assert abs(float(pairb) - lib79.bayes_floors(c[None])["brier_bayes"][0]) < 1e-12


def test_one_rating_floor_estimation_is_impossible():
    """Non-existence witness: with one rating, E f(Y) = f(0)(1-t) + f(1) t is affine in t, the floor 2t(1-t) is not;
    t = 0 and t = 1 force f = 0, but the floor at t = 1/2 is 1/2. lib79 refuses m_i = 1."""
    floor = lambda t: 2 * t * (1 - t)
    f0, f1 = floor(Fr(0)), floor(Fr(1))
    assert (f0, f1) == (0, 0)
    assert (1 - Fr(1, 2)) * f0 + Fr(1, 2) * f1 != floor(Fr(1, 2))
    with pytest.raises(ValueError):
        lib79.bayes_floors(np.array([[1, 0]]))


def test_lovo_upward_bias_and_exp29_formula():
    """LOVO matches Experiment 29's leave_one_vote_out_ceiling and its expectation exceeds the nRPS floor."""
    spec = importlib.util.spec_from_file_location("p29", E29 / "scripts" / "prepare_exp29_bundle.py")
    p29 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(p29)
    rng = np.random.default_rng(5)
    counts = rng.integers(0, 6, size=(40, 4))
    counts[:, 0] += 2
    ref = p29.leave_one_vote_out_ceiling(counts.tolist(), 4)
    lv = lib79.lovo_floors(counts)
    assert abs(lv["nrps"].mean() - ref["rps"]) < 1e-14 and abs(lv["ce"].mean() - ref["ce_nats"]) < 1e-14
    assert abs(lv["ind_acc"].mean() - ref["map_accuracy"]) < 1e-14
    p = np.array([0.2, 0.5, 0.3])
    for m in (2, 3, 5):
        cs = np.array(list(multinomial_counts(3, m)), float)
        pr = np.array([multinomial_prob(c, p) for c in cs])
        F = np.cumsum(p)[:-1]
        assert pr @ lib79.lovo_floors(cs)["nrps"] > (F * (1 - F)).sum() / 2 + 1e-6


# ------------------------------------------------------------------------------------ scores
def test_scores_match_core_py():
    rng = np.random.default_rng(1)
    for K in (2, 3, 5, 6):
        q = rng.dirichlet(np.ones(K), size=50)
        h = rng.dirichlet(np.ones(K), size=50)
        s = lib79.score_all(q, h)
        qf = core.floor_probs(q)
        for j, rule in ((0, "nrps"), (1, "ce"), (3, "brier")):
            assert np.allclose(s[:, j], core.scores_vs_distribution(qf, h, rule), atol=1e-13, rtol=0)
        assert np.allclose(s[:, 2], 0.5 * np.abs(qf - h).sum(1))


def test_scalar_cal_matches_exp29_lbfgs():
    spec = importlib.util.spec_from_file_location("c29", E29 / "scripts" / "calibrate_and_score_exp29.py")
    c = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(c)
    rng = np.random.default_rng(2)
    for K in (2, 3, 5):
        m_tr = rng.normal(size=(3, 20))
        p_tr = rng.dirichlet(np.ones(K), size=(3, 20))
        m_te = rng.normal(size=(3, 5))
        q, gmax = lib79.scalar_cal_batch(m_tr, p_tr, m_te)
        assert gmax < 1e-9
        for r in range(3):
            mu, sd = m_tr[r].mean(), m_tr[r].std()
            th, _ = c.fit_calibrator_single(None, (m_tr[r] - mu) / (sd + 1e-6), p_tr[r], 0.2, False)
            u = c.u_pos_for_k(K)
            a = np.append(th[:K - 1], -th[:K - 1].sum())
            z = (m_te[r] - mu) / (sd + 1e-6)
            lg = a + th[-2] * z[:, None] * u + th[-1] * z[:, None] * u ** 2
            qq = np.exp(lg - lg.max(1, keepdims=True))
            qq /= qq.sum(1, keepdims=True)
            assert np.abs(qq - q[r]).max() < 1e-6


# ------------------------------------------------------------------------------------ power-law fits
def test_power_law_recovery_free_and_human():
    N = np.array([4, 8, 16, 32, 64, 128, 256, 477], float)
    floor, c_irr, a, b = 0.15, 0.05, 0.10, 0.60
    y = floor + c_irr + a * (N / N[0]) ** (-b)
    rng = np.random.default_rng(np.random.SeedSequence([20261201, 79, 1000]))
    yb = y[None] + 1e-5 * rng.standard_normal((400, len(N)))
    fb = floor + 1e-6 * rng.standard_normal(400)
    free = lib79.curve_analysis(N, y, yb)
    hum = lib79.curve_analysis(N, y, yb, floor, fb)
    assert abs(free["L_inf"] - (floor + c_irr)) < 2e-3 and abs(free["b"] - b) / b < 0.05
    assert abs(hum["intercept"] - c_irr) < 2e-3 and abs(hum["b"] - b) / b < 0.05
    assert hum["fits"] and hum["identified"] and free["fits"] and free["identified"]
    flat = lib79.curve_analysis(N, np.full(len(N), 0.3), 0.3 + 1e-3 * rng.standard_normal((400, len(N))))
    assert not flat["fits"]


def test_holm_and_bootstrap_p():
    adj = lib79.holm([0.01, 0.04, 0.03, 0.005])
    assert np.allclose(adj, [0.03, 0.06, 0.06, 0.02])
    assert lib79.boot_p_two_sided(np.ones(999)) == pytest.approx(1 / 1000)
    assert lib79.boot_p_two_sided(np.r_[np.ones(500), -np.ones(500)]) == 1.0


# ------------------------------------------------------------------------------------ determinism
def test_numerics_script_two_runs_byte_identical():
    outs = [subprocess.run([sys.executable, str(HERE / "scripts" / "check_lovo_numerics.py")], capture_output=True, check=True).stdout
            for _ in range(2)]
    assert outs[0] == outs[1] and b"10 of 10 checks PASS" in outs[0]


def test_curve_analysis_two_runs_byte_identical():
    def once():
        rng = np.random.default_rng(np.random.SeedSequence([20261201, 79, 1001]))
        N = np.array([16, 32, 64, 128, 256, 512, 1024, 2048], float)
        y = 0.2 + 0.05 * (N / 16) ** -0.7
        yb = y[None] + 0.002 * rng.standard_normal((300, 8))
        r = lib79.curve_analysis(N, y, yb, 0.18, 0.18 + 0.001 * rng.standard_normal(300))
        return hashlib.sha256(repr({k: v for k, v in r.items() if k != "_boot"}).encode()).hexdigest()
    assert once() == once()
