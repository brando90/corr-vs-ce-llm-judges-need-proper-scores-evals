"""Deterministic checks for Experiment 71 (Python counterparts of the Lean theorems + code sanity)."""
import os
import sys

import numpy as np
from scipy.special import expit
from scipy.stats import spearmanr

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from irt_core import _obj, fit, holm, init_params, item_cluster_boot, kl_bern  # noqa: E402
from simulate import gen  # noqa: E402

TOL = 1e-9


def _rand_simplex(rng, k):
    x = rng.random(k) + 0.05
    return x / x.sum()


def test_log_loss_strictly_proper_and_kl_identity():  # logLoss_strictly_proper, expLogLoss_sub_self
    rng = np.random.default_rng(20261130)
    for _ in range(500):
        k = int(rng.integers(2, 7))
        p, q = _rand_simplex(rng, k), _rand_simplex(rng, k)
        ell = lambda f: float(-(p * np.log(f)).sum())
        kl = float((p * np.log(p / q)).sum())
        assert abs((ell(q) - ell(p)) - kl) < TOL
        assert ell(p) < ell(q)


def test_bernoulli_kl_positive_off_truth():  # bernoulli_logLoss_strictly_proper
    p = np.linspace(0.05, 0.95, 19)
    for q in [0.1, 0.5, 0.9]:
        kl = kl_bern(p, np.full_like(p, q))
        assert np.all(kl[np.abs(p - q) > 1e-12] > 0)
        assert np.all(np.abs(kl[np.abs(p - q) <= 1e-12]) < TOL)


def test_affine_invariance_of_2pl_logit():  # logit2PL_affine_invariant, sign_not_identified
    rng = np.random.default_rng(1)
    th, a, b = rng.normal(size=30), rng.lognormal(size=40), rng.normal(size=40)
    z = a[None] * (th[:, None] - b[None])
    for c, d in [(2.0, 1.0), (0.5, -3.0), (-1.0, 0.0), (7.3, 0.2)]:
        z2 = (a / c)[None] * ((c * th + d)[:, None] - (c * b + d)[None])
        assert np.abs(z2 - z).max() < 1e-12
    # claimed-false: without adjusting a, the logits do change
    z3 = a[None] * ((2 * th + 1)[:, None] - (2 * b + 1)[None])
    assert np.abs(z3 - z).max() > 0.1


def test_finite_family_logloss_argmin_is_kl_argmin_and_gap_positive():  # misspecified_projection_gap
    rng = np.random.default_rng(2)
    for _ in range(200):
        k = 4
        p = _rand_simplex(rng, k)
        Q = [_rand_simplex(rng, k) for _ in range(6)]
        ll = [float(-(p * np.log(q)).sum()) for q in Q]
        kl = [float((p * np.log(p / q)).sum()) for q in Q]
        assert int(np.argmin(ll)) == int(np.argmin(kl))
        assert min(kl) > 0


def test_rasch_ruler_complete_matrix_spearman_is_one_even_misspecified():  # rasch_rank_eq_score_rank
    rng = np.random.default_rng(3)
    I, J = 40, 200
    P = gen("S6", I, J, rng)  # far from Rasch
    Y = (rng.random((I, J)) < P).astype(float)
    W = np.ones((I, J))
    m = fit(Y, W, "1pl", seed=0)
    s = Y.sum(1)
    th = m["theta"][:, 0]
    # ranks agree exactly (ties in s give equal theta up to optimizer tolerance)
    for i in range(I):
        for k in range(I):
            if s[i] < s[k]:
                assert th[i] < th[k]
    assert abs(spearmanr(np.round(th, 6), s).statistic - 1.0) < 1e-12  # ties to optimizer tolerance
    # penalized score equation (MAP, lambda = 1): sum_j sigma(theta_i - d_j) + theta_i = s_i
    resid = expit(th[:, None] - m["d"][None]).sum(1) + th - s
    assert np.abs(resid).max() < 1e-3
    # ... while the per-item probabilities are far from the truth
    assert np.abs(m["q"] - P).mean() > 0.05


def test_gradients_match_finite_differences():
    rng = np.random.default_rng(4)
    I, J = 6, 8
    Y = rng.random((I, J))
    W = (rng.random((I, J)) < 0.7).astype(float)
    for fam, k in [("1pl", 1), ("2pl", 1), ("mirt", 3)]:
        x = init_params(Y, W, k, fam, 0) + rng.normal(0, 0.3, size=init_params(Y, W, k, fam, 0).shape)
        _, g = _obj(x, Y, W, I, J, k, fam)
        e = np.eye(len(x)) * 1e-6
        num = np.array([(_obj(x + v, Y, W, I, J, k, fam)[0] - _obj(x - v, Y, W, I, J, k, fam)[0]) / 2e-6 for v in e])
        assert np.abs(num - g).max() < 1e-5


def test_well_specified_1pl_recovers_truth_better_with_more_data():
    errs = []
    for I, J in [(25, 100), (200, 800)]:
        rng = np.random.default_rng(5)
        P = gen("S1", I, J, rng)
        Y = (rng.random((I, J)) < P).astype(float)
        m = fit(Y, np.ones((I, J)), "1pl", seed=0)
        errs.append(float(kl_bern(P, m["q"]).mean()))
    assert errs[1] < errs[0] / 3


def test_fit_is_deterministic():
    rng = np.random.default_rng(6)
    Y = (rng.random((20, 50)) < 0.5).astype(float)
    W = np.ones_like(Y)
    a = fit(Y, W, "mirt", k=2, seed=0)["q"]
    b = fit(Y, W, "mirt", k=2, seed=0)["q"]
    assert np.array_equal(a, b)


def test_bootstrap_and_holm():
    diff = np.r_[np.full(50, 1.0), np.full(50, 0.5)]
    items = np.r_[np.arange(50), np.arange(50)]
    m, lo, hi, p = item_cluster_boot(diff, items, 50, 200, 0)
    assert abs(m - 0.75) < TOL and lo == hi == 0.75 and p == 1 / 200
    assert np.allclose(holm([0.01, 0.04, 0.03]), [0.03, 0.06, 0.06])
