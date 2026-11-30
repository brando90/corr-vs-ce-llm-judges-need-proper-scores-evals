#!/usr/bin/env python3
"""Deterministic exact-fraction and seeded finite-N audit of Brando's 3-page handwritten notes (Exp 70)."""
from __future__ import annotations

from fractions import Fraction
import math
import pathlib
import random
import sys
from typing import NamedTuple
import numpy as np
import matplotlib
from scipy.stats import binomtest

matplotlib.use("Agg")
import matplotlib.pyplot as plt

EXP_DIR = pathlib.Path(__file__).resolve().parent.parent
FIG_PATH = EXP_DIR / "results" / "fig1_finite_n_brier_vs_scalar_mse_and_cov.png"
SEED = 20261130
REPEATS = 500
TRIALS = 60
STANDARDIZATION_TOL = 1e-11
DISTANCE_TOL = 1e-12


def _moments(law: list[tuple[Fraction, Fraction, Fraction]]) -> dict[str, Fraction]:
    """Exact moments for weighted pairs (p_k, x_k, y_k) with sum p_k == 1."""
    ex = sum(p * x for p, x, _ in law)
    ey = sum(p * y for p, _, y in law)
    ex2 = sum(p * x * x for p, x, _ in law)
    ey2 = sum(p * y * y for p, _, y in law)
    exy = sum(p * x * y for p, x, y in law)
    vx = ex2 - ex * ex
    vy = ey2 - ey * ey
    cov = exy - ex * ey
    mse = sum(p * (x - y) ** 2 for p, x, y in law)
    centered_mse = sum(p * ((x - ex) - (y - ey)) ** 2 for p, x, y in law)
    return {
        "ex": ex,
        "ey": ey,
        "vx": vx,
        "vy": vy,
        "cov": cov,
        "mse": mse,
        "centered_mse": centered_mse,
    }


def _marginal(law: list[tuple[Fraction, Fraction, Fraction]], idx: int) -> dict[Fraction, Fraction]:
    out: dict[Fraction, Fraction] = {}
    for row in law:
        v = row[idx]
        if row[0] != 0:
            out[v] = out.get(v, Fraction(0)) + row[0]
    return {k: v for k, v in out.items() if v != 0}


def _random_weights(rng: random.Random, m: int) -> list[Fraction]:
    ints = [rng.randint(1, 9) for _ in range(m)]
    s = sum(ints)
    return [Fraction(i, s) for i in ints]


def check_c1_mse_zero_implies_equal_dist(rng: random.Random) -> bool:
    for _ in range(REPEATS):
        m = rng.randint(2, 6)
        w = _random_weights(rng, m)
        xs = [Fraction(rng.randint(-4, 4)) for _ in range(m)]
        law = [(w[k], xs[k], xs[k]) for k in range(m)]
        assert _moments(law)["mse"] == 0
        assert _marginal(law, 1) == _marginal(law, 2)
        mismatched = [*law[:-1], (w[-1], xs[-1] + 1, xs[-1])]
        assert _moments(mismatched)["mse"] == w[-1] > 0
        # Zero-mass rows can disagree off the support.
        assert _moments(law + [(Fraction(0), Fraction(0), Fraction(1))])["mse"] == 0
    # Independent identical Bernoulli marginals still give a positive paired MSE.
    bern_iid = [
        (Fraction(1, 4), Fraction(0), Fraction(0)),
        (Fraction(1, 4), Fraction(0), Fraction(1)),
        (Fraction(1, 4), Fraction(1), Fraction(0)),
        (Fraction(1, 4), Fraction(1), Fraction(1)),
    ]
    assert _marginal(bern_iid, 1) == _marginal(bern_iid, 2)
    assert _moments(bern_iid)["mse"] == Fraction(1, 2) > 0
    return True


def check_c2_c3_noisy_mse_floor_and_collapse(rng: random.Random) -> bool:
    for _ in range(REPEATS):
        n_items = rng.randint(2, 4)
        pi = _random_weights(rng, n_items)
        joint: list[tuple[Fraction, Fraction, Fraction]] = []
        e_var_y_given_i = Fraction(0)
        e_var_x_given_i = Fraction(0)
        e_mu_diff_sq = Fraction(0)
        collapsed_law: list[tuple[Fraction, Fraction, Fraction]] = []
        for idx in range(n_items):
            p_y = _random_weights(rng, 2)
            p_x = _random_weights(rng, 2)
            yv = [Fraction(rng.randint(-3, 0)), Fraction(rng.randint(1, 4))]
            xv = [Fraction(rng.randint(-3, 0)), Fraction(rng.randint(1, 4))]
            muy = p_y[0] * yv[0] + p_y[1] * yv[1]
            mux = p_x[0] * xv[0] + p_x[1] * xv[1]
            vary = sum(p_y[j] * (yv[j] - muy) ** 2 for j in range(2))
            varx = sum(p_x[j] * (xv[j] - mux) ** 2 for j in range(2))
            assert varx > 0 and vary > 0
            # A forecast attains the floor exactly when its support is the target mean.
            for support, masses in ((xv, p_x), ([muy, muy + 1], [1, 0])):
                gap = sum(px * py * (v - y) ** 2
                          for v, px in zip(support, masses) for y, py in zip(yv, p_y)) - vary
                assert (gap == 0) == all(v == muy for v, px in zip(support, masses) if px > 0)
            e_var_y_given_i += pi[idx] * vary
            e_var_x_given_i += pi[idx] * varx
            e_mu_diff_sq += pi[idx] * (mux - muy) ** 2
            for a in range(2):
                for b in range(2):
                    joint.append((pi[idx] * p_x[a] * p_y[b], xv[a], yv[b]))
                collapsed_law.append((pi[idx] * p_y[a], muy, yv[a]))
        mse = _moments(joint)["mse"]
        assert e_var_y_given_i > 0
        assert mse == e_var_y_given_i + e_var_x_given_i + e_mu_diff_sq
        assert mse >= e_var_y_given_i > 0
        # Scalar MSE minimizer X*(i) = E[Y | i]: MSE equals irreducible E[Var(Y | i)] > 0, and Var(X*) < Var(Y)
        cm = _moments(collapsed_law)
        assert cm["mse"] == e_var_y_given_i > 0
        assert cm["vx"] < cm["vy"]
        assert _marginal(collapsed_law, 1) != _marginal(collapsed_law, 2)
    return True


def check_c4_c5_standardized_mse_and_corr_zero(rng: random.Random) -> bool:
    checked = 0
    while checked < REPEATS:
        m = rng.randint(3, 6)
        w = _random_weights(rng, m)
        xs = [Fraction(rng.randint(-5, 5)) for _ in range(m)]
        ys = [Fraction(rng.randint(-5, 5)) for _ in range(m)]
        law = list(zip(w, xs, ys))
        mm = _moments(law)
        if mm["vx"] == 0 or mm["vy"] == 0:
            continue
        checked += 1
        sx = math.sqrt(float(mm["vx"]))
        sy = math.sqrt(float(mm["vy"]))
        corr = float(mm["cov"]) / (sx * sy)
        mse_z = sum(float(p) * (((float(x - mm["ex"]) / sx) - (float(y - mm["ey"]) / sy)) ** 2) for p, x, y in law)
        assert abs(mse_z - 2.0 * (1.0 - corr)) < STANDARDIZATION_TOL
    # A nonzero common scale and an interior correlation instantiate the scaled Lean identity.
    centered = [(Fraction(w, 8), Fraction(x), Fraction(y)) for w, x, y in
                [(3, -3, -3), (1, -3, 3), (1, 3, -3), (3, 3, 3)]]
    cm = _moments(centered)
    assert cm["ex"] == cm["ey"] == 0 and cm["vx"] == cm["vy"] == 9
    assert cm["cov"] == Fraction(9, 2) and cm["mse"] == 2 * (9 - cm["cov"])
    # Common positive variance 2 has no rational standard deviation.
    nonsquare = [(Fraction(1, 5), x, y) for x, y in zip([-2, -1, 0, 1, 2], [-2, 1, 0, -1, 2])]
    ns = _moments(nonsquare)
    assert ns["ex"] == ns["ey"] == 0 and ns["vx"] == ns["vy"] == 2
    assert ns["mse"] / 2 == 2 * (1 - ns["cov"] / 2) == Fraction(4, 5)
    # Counterexample to false slip `Corr = 0 => MSE_Z = 0`
    ortho = [
        (Fraction(1, 4), Fraction(-1), Fraction(-1)),
        (Fraction(1, 4), Fraction(-1), Fraction(1)),
        (Fraction(1, 4), Fraction(1), Fraction(-1)),
        (Fraction(1, 4), Fraction(1), Fraction(1)),
    ]
    om = _moments(ortho)
    assert om["cov"] == 0 and om["vx"] == 1 and om["vy"] == 1
    assert om["mse"] == Fraction(2) != 0  # already standardized: E[(Z_X - Z_Y)^2] = 2(1 - 0) = 2
    # Counterexample to `Corr = 1 => p_X = p_Y`
    affine_shift = [
        (Fraction(1, 2), Fraction(5), Fraction(0)),
        (Fraction(1, 2), Fraction(7), Fraction(1)),
    ]
    am = _moments(affine_shift)
    assert am["cov"] ** 2 == am["vx"] * am["vy"] and am["cov"] > 0
    assert _marginal(affine_shift, 1) != _marginal(affine_shift, 2)
    return True


def check_c6_exact_mse_decomp_and_centered_shift(rng: random.Random) -> bool:
    for _ in range(REPEATS):
        m = rng.randint(2, 6)
        w = _random_weights(rng, m)
        xs = [Fraction(rng.randint(-5, 5)) for _ in range(m)]
        ys = [Fraction(rng.randint(-5, 5)) for _ in range(m)]
        law = list(zip(w, xs, ys))
        mm = _moments(law)
        assert mm["mse"] == mm["vx"] + mm["vy"] - 2 * mm["cov"] + (mm["ex"] - mm["ey"]) ** 2
        assert mm["centered_mse"] == mm["vx"] + mm["vy"] - 2 * mm["cov"]
    shifted = [
        (Fraction(1, 2), Fraction(10), Fraction(0)),
        (Fraction(1, 2), Fraction(12), Fraction(2)),
    ]
    sm = _moments(shifted)
    assert sm["centered_mse"] == 0 and sm["mse"] == Fraction(100) and _marginal(shifted, 1) != _marginal(shifted, 2)
    return True


def check_c7_page2_iid_paradox() -> bool:
    # Claimed false on Page 2: p_X = p_Y => Cov(X,Y) = Var(X) & MSE = 0
    # Refuted cleanly by i.i.d. X, Y ~ Uniform{0, 2}: p_X = p_Y, Cov = 0, Var = 1, MSE = 2
    iid = [
        (Fraction(1, 4), Fraction(0), Fraction(0)),
        (Fraction(1, 4), Fraction(0), Fraction(2)),
        (Fraction(1, 4), Fraction(2), Fraction(0)),
        (Fraction(1, 4), Fraction(2), Fraction(2)),
    ]
    im = _moments(iid)
    assert _marginal(iid, 1) == _marginal(iid, 2)
    assert im["vx"] == Fraction(1) and im["cov"] == Fraction(0) and im["mse"] == Fraction(2)
    assert im["ex"] * im["ey"] == 1  # E[XY] factors but need not vanish.
    # Both marginal variances are positive, so Pearson correlation is defined here.
    different = [(Fraction(1, 4), Fraction(x), Fraction(y)) for x in (0, 1) for y in (10, 20)]
    dm = _moments(different)
    assert dm["cov"] == 0 and min(dm["vx"], dm["vy"]) > 0
    assert _marginal(different, 1) != _marginal(different, 2)
    # Conversely, Y=X² can have zero covariance with X while being determined by X.
    dependent = [(Fraction(1, 3), Fraction(x), Fraction(x * x)) for x in (-1, 0, 1)]
    assert _moments(dependent)["cov"] == 0
    assert Fraction(1, 3) != _marginal(dependent, 1)[0] * _marginal(dependent, 2)[0]
    return True


def _ordinal_mean(probabilities):
    return sum(r * mass for r, mass in enumerate(probabilities))


def _central_moment(probabilities, order):
    mean = _ordinal_mean(probabilities)
    return sum(mass * (r - mean) ** order for r, mass in enumerate(probabilities))


def _mean_readout_law(forecasts, targets):
    """Joint law of forecast mean and true label on equally likely contexts."""
    return [(mass / len(targets), _ordinal_mean(forecast), Fraction(r))
            for forecast, target in zip(forecasts, targets)
            for r, mass in enumerate(target) if mass > 0]


def check_c8_higher_moments_nuance(rng: random.Random) -> bool:
    # Exact magnitude and sign identities avoid extracting irrational roots.
    checked = 0
    while checked <= REPEATS:
        if checked == 0:  # Nonzero skewness in the Lean witness X=2Y+5.
            w, ys = [Fraction(1, 3)] * 3, [0, 0, 3]
            a, b = 2, 5
        else:
            m = rng.randint(3, 6)
            w = _random_weights(rng, m)
            ys = [Fraction(rng.randint(-4, 4)) for _ in range(m)]
            if len(set(ys)) == 1:
                continue
            a, b = rng.randint(1, 5), rng.randint(-4, 4)
        checked += 1
        xs = [a * y + b for y in ys]
        mm = _moments(list(zip(w, xs, ys)))
        vx, vy, cov = mm["vx"], mm["vy"], mm["cov"]
        assert cov > 0 and vy > 0 and cov ** 2 == vx * vy
        dx = [x - mm["ex"] for x in xs]
        dy = [y - mm["ey"] for y in ys]
        assert all(vy * x == cov * y for x, y in zip(dx, dy))
        m3x, m3y = (sum(p * z ** 3 for p, z in zip(w, d)) for d in (dx, dy))
        m4x, m4y = (sum(p * z ** 4 for p, z in zip(w, d)) for d in (dx, dy))
        assert m3x ** 2 * vy ** 3 == m3y ** 2 * vx ** 3 and m3x * m3y >= 0
        assert m4x * vy ** 2 == m4y * vx ** 2
        if checked == 1:
            assert m3x != 0 and m3y != 0

    p = [Fraction(1, 4)] * 4
    other = [Fraction(0), Fraction(0), Fraction(1, 2), Fraction(1, 2)]
    targets = [p, other]
    reference = _moments(_mean_readout_law(targets, targets))
    assert reference["cov"] == reference["vx"] == Fraction(1, 4)
    assert reference["vy"] == 1 and reference["mse"] == Fraction(3, 4)
    for step in range(REPEATS + 1):
        # Include the Lean witness [0,3,0,1]/4 before 500 random mean-matched alternatives.
        t = Fraction(1, 4) if step == 0 else Fraction(rng.randint(1, 24), 100)
        q = [Fraction(0), Fraction(1, 2) + t, Fraction(1, 2) - 2 * t, t]
        assert min(q) >= 0 and sum(q) == 1 and _ordinal_mean(q) == _ordinal_mean(p)
        assert _central_moment(p, 3) == 0 != _central_moment(q, 3)
        assert _central_moment(p, 4) != _central_moment(q, 4)
        alternative = _moments(_mean_readout_law([q, other], targets))
        assert alternative == reference  # same mean readout & target: MSE, covariance and both variances
        if step == 0:
            assert _central_moment(p, 4) / _central_moment(p, 2) ** 2 != _central_moment(q, 4) / _central_moment(q, 2) ** 2
    # K=3 already allows different standardized skewness and kurtosis at fixed mean.
    p3 = [Fraction(1, 2), Fraction(1, 2), Fraction(0)]
    q3 = [Fraction(3, 4), Fraction(0), Fraction(1, 4)]
    assert _ordinal_mean(p3) == _ordinal_mean(q3) == Fraction(1, 2)
    assert _central_moment(p3, 3) == 0 != _central_moment(q3, 3)
    assert _central_moment(p3, 4) / _central_moment(p3, 2) ** 2 != _central_moment(q3, 4) / _central_moment(q3, 2) ** 2
    return True


def check_c9_covariance_maximization_fails_at_limit(rng: random.Random) -> bool:
    for _ in range(REPEATS):
        m = rng.randint(2, 6)
        w = _random_weights(rng, m)
        xs = [Fraction(rng.randint(-5, 5)) for _ in range(m)]
        ys = [Fraction(rng.randint(-5, 5)) for _ in range(m)]
        law = list(zip(w, xs, ys))
        base = _moments(law)["cov"]
        b = Fraction(rng.randint(-7, 7))
        c = Fraction(rng.randint(2, 6))
        shifted = [(p, x + b, y) for p, x, y in law]
        scaled = [(p, c * x, y) for p, x, y in law]
        assert _moments(shifted)["cov"] == base
        assert _moments(scaled)["cov"] == c * base
    # Exact [0, 4] bounded population optimum: bang-bang beats true conditional mean E[Y|x] on Cov!
    # Suppose x in {-1, +1} w.p. 1/2 each; mu*(x=-1)=1, mu*(x=+1)=3 (within [0, 4]).
    # Cov(mu*, Y) = (1/2)*(1 - 2)^2 + (1/2)*(3 - 2)^2 = 1.
    # Bang-bang g(-1)=0, g(+1)=4 gives Cov(g, Y) = (1/2)*(0 - 2)*(1 - 2) + (1/2)*(4 - 2)*(3 - 2) = 2 > 1!
    law_truth = [(Fraction(1, 2), Fraction(1), Fraction(1)), (Fraction(1, 2), Fraction(3), Fraction(3))]
    law_bang = [(Fraction(1, 2), Fraction(0), Fraction(1)), (Fraction(1, 2), Fraction(4), Fraction(3))]
    assert _moments(law_truth)["cov"] == Fraction(1)
    assert _moments(law_bang)["cov"] == Fraction(2) > _moments(law_truth)["cov"]
    assert _moments(law_bang)["mse"] > _moments(law_truth)["mse"]
    for g0 in range(5):
        for g1 in range(5):
            candidate = [(Fraction(1, 2), g0, 1), (Fraction(1, 2), g1, 3)]
            cov = _moments(candidate)["cov"]
            assert cov <= 2 and (cov == 2) == (g0 == 0 and g1 == 4)
    return True


def _brier_risk(q, p, scale=1):
    return sum(mass * sum((q[r] - scale * int(r == c)) ** 2 for r in range(len(q)))
               for c, mass in enumerate(p))


def check_t6_proper_score_vs_k2_boundary(rng: random.Random) -> bool:
    for _ in range(REPEATS):
        k = rng.choice([2, 3, 5])
        p = _random_weights(rng, k)
        q = _random_weights(rng, k)
        exp_brier_qp = _brier_risk(q, p)
        exp_brier_pp = _brier_risk(p, p)
        assert exp_brier_qp == 1 + sum(v*v for v in q) - 2 * sum(a*b for a, b in zip(p, q))
        l2_sq = sum((q[r] - p[r]) ** 2 for r in range(k))
        assert exp_brier_qp >= 0 and exp_brier_pp >= 0
        assert exp_brier_qp - exp_brier_pp == l2_sq
        if q == p:
            assert exp_brier_qp == exp_brier_pp
        else:
            assert exp_brier_qp > exp_brier_pp
        # Strictly positive optimal risk occurs whenever p is not a point mass
        if max(p) < 1:
            assert exp_brier_pp > 0
        # For K = 2, scalar MSE on Y in {0, 1} with mean prediction m in [0, 1] equals (1/2) * Brier([1-m, m], p):
        if k == 2:
            m = q[1]
            scalar_mse = p[0] * (m - 0) ** 2 + p[1] * (m - 1) ** 2
            assert 2 * scalar_mse == exp_brier_qp
        # The direct polynomial expansion also holds before imposing normalization, over integers.
        weights = [rng.randint(-3, 9) for _ in range(k)]
        predictions = [rng.randint(-5, 10) for _ in range(k)]
        scale = rng.randint(-4, 8)
        score = _brier_risk(predictions, weights, scale)
        assert score == sum(weights) * (sum(v*v for v in predictions) + scale**2) - 2*scale*sum(
            a*b for a, b in zip(weights, predictions))
    # Same integer numerator convention and witnesses as the Lean direct-score definition.
    truth, point = [1, 2, 1], [0, 4, 0]
    assert 0 < _brier_risk(truth, truth, 4) == 40 < _brier_risk(point, truth, 4) == 64
    assert _brier_risk([2, 0], [1, 0], 2) == 0 < _brier_risk([1, 0], [1, 0], 2) == 1
    # An independent sample from a true binary forecast has extra variance vs its mean readout.
    fair = [Fraction(1, 2)] * 2
    sample_mse = sum(px * py * (x-y)**2 for x, px in enumerate(fair) for y, py in enumerate(fair))
    mean_mse = sum(py * (Fraction(1, 2)-y)**2 for y, py in enumerate(fair))
    assert sample_mse == Fraction(1, 2) > mean_mse == Fraction(1, 4)
    # One draw of each class exactly recovers this noisy target at finite N.
    observations = [0, 1]
    empirical = [Fraction(observations.count(r), len(observations)) for r in (0, 1)]
    assert empirical == fair and _brier_risk(empirical, fair) == Fraction(1, 2)
    assert _brier_risk(empirical, empirical) == _brier_risk(empirical, fair)
    # A suboptimal predictor can also have positive loss with a correct marginal (swap the two items).
    swapped = [(Fraction(1, 2), Fraction(1), Fraction(0)), (Fraction(1, 2), Fraction(0), Fraction(1))]
    assert _moments(swapped)["mse"] == 1 and _marginal(swapped, 1) == _marginal(swapped, 2)
    # With deterministic labels, finite samples can attain zero training and population MSE.
    noiseless = [(Fraction(1, 2), Fraction(x), Fraction(x)) for x in (0, 2)]
    assert _moments(noiseless)["mse"] == 0 and sum((x-y)**2 for _, x, y in noiseless) == 0
    # Treating an unnormalized target as its own forecast need not minimize the weighted sum.
    p_unnorm = [Fraction(1, 2), Fraction(0)]
    q_cheat = [Fraction(1), Fraction(0)]
    brier_unnorm_pp = _brier_risk(p_unnorm, p_unnorm)
    brier_unnorm_pq = _brier_risk(q_cheat, p_unnorm)
    assert sum(p_unnorm) != 1 and brier_unnorm_pq < brier_unnorm_pp
    return True


def _histogram_w1_normalized(p: np.ndarray, q: np.ndarray) -> float:
    """Average the normalized distance over equally likely contexts on a unit-spaced ordinal grid."""
    cdf_difference = np.cumsum(p - q, axis=1)[:, :-1]
    return float(np.mean(np.abs(cdf_difference)))


def _point_mass_w1_normalized(p_row: np.ndarray, m: float) -> float:
    """Exact normalized 1-Wasserstein distance (1/(K-1)) * int_0^{K-1} |F_{delta_m}(t) - F_p(t)| dt."""
    support = np.arange(len(p_row), dtype=float)
    return float(np.sum(p_row * np.abs(support - m)) / (len(p_row) - 1))


class MonteCarloMean(NamedTuple):
    mean: float
    low: float
    high: float


def _normal_mean_interval(values):
    center = float(np.mean(values))
    half = 1.96 * np.std(values, ddof=1) / np.sqrt(len(values))
    return MonteCarloMean(center, float(center - half), float(center + half))


def _bounded_covariance_fit(counts):
    """Choose endpoint 2 for a positive coefficient, a tie or an unobserved context."""
    context_n = counts.sum(axis=1)
    label_sums = counts @ np.arange(counts.shape[1])
    # Compare conditional and global means using integer cross-products.
    high = counts.sum() * label_sums >= context_n * label_sums.sum()
    return 2 * high.astype(int)


def _two_point_mean_interval(values, low_value, high_value):
    """Exact Clopper–Pearson interval transformed from hit probability to mean distance."""
    hits = np.isclose(values, high_value, rtol=0, atol=DISTANCE_TOL)
    lows = np.isclose(values, low_value, rtol=0, atol=DISTANCE_TOL)
    assert low_value < high_value and np.all(hits ^ lows)
    prop = binomtest(int(hits.sum()), len(values)).proportion_ci(confidence_level=.95, method="exact")
    width = high_value - low_value
    mean = low_value + width * int(hits.sum()) / len(values)
    return MonteCarloMean(mean, low_value + width * prop.low, low_value + width * prop.high)


def run_finite_n_synthetic_demo() -> dict[int, dict[str, MonteCarloMean]]:
    """Compare three fits on paired training samples from the same two-context law."""
    p_true = np.array([[0.25, 0.50, 0.25], [0.10, 0.20, 0.70]])
    k = p_true.shape[1]
    ratings = np.arange(k)
    true_means = p_true @ ratings
    cdf = np.cumsum(p_true, axis=1)[:, :-1]
    lower_endpoint = [_point_mass_w1_normalized(p, 0) for p in p_true]
    upper_endpoint = [_point_mass_w1_normalized(p, k - 1) for p in p_true]
    # Symmetry in context 0 makes both endpoints equally distant. Only the second choice matters.
    assert abs(lower_endpoint[0] - upper_endpoint[0]) < DISTANCE_TOL
    low_value = float(np.mean(upper_endpoint))
    high_value = float(np.mean(lower_endpoint))
    scalar_limit = float(np.mean([_point_mass_w1_normalized(p, m) for p, m in zip(p_true, true_means)]))
    brier_risk = float(np.mean(1 - (p_true**2).sum(axis=1)))
    scalar_risk = float(np.mean(p_true @ (ratings**2) - true_means**2))
    assert np.allclose([scalar_limit, low_value, high_value, brier_risk, scalar_risk],
                       [.265, .35, .65, .5425, .47], atol=DISTANCE_TOL, rtol=0)
    print(f"POPULATION: normalized W1 Brier=0, scalar point mass={scalar_limit:.4f}, covariance endpoints={low_value:.4f}; "
          f"truthful Brier risk={brier_risk:.4f}, optimal scalar MSE={scalar_risk:.4f}")

    rng = np.random.default_rng(SEED)
    ns = [10, 50, 200, 1000, 5000]
    summary = {}
    for n in ns:
        brier_distances, scalar_distances, cov_distances = [], [], []
        for _ in range(TRIALS):
            xs = rng.integers(0, 2, size=n)
            # Inverse-CDF sampling, with independent uniforms for each training pair.
            ys = (rng.random(n)[:, None] >= cdf[xs]).sum(axis=1)
            counts = np.bincount(k * xs + ys, minlength=2*k).reshape(2, k)
            totals = counts.sum(axis=1, keepdims=True)
            q = np.divide(counts, totals, out=np.full((2, k), 1/k), where=totals > 0)
            brier_distances.append(_histogram_w1_normalized(p_true, q))
            means = q @ ratings  # midpoint 1 for an unobserved context
            scalar_distances.append(float(np.mean([_point_mass_w1_normalized(p, m) for p, m in zip(p_true, means)])))
            endpoints = _bounded_covariance_fit(counts)
            cov_distances.append(float(np.mean([_point_mass_w1_normalized(p, m) for p, m in zip(p_true, endpoints)])))

        summary[n] = {"brier": _normal_mean_interval(brier_distances), "mse": _normal_mean_interval(scalar_distances),
                      "cov": _two_point_mean_interval(cov_distances, low_value, high_value)}

    _plot_distances(summary)
    return summary


def _plot_distances(summary: dict[int, dict[str, MonteCarloMean]]) -> None:
    FIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(7.4, 4.3), dpi=150, layout="constrained")
    ns = list(summary)
    styles = [
        ("brier", "Brier fit (conditional frequencies)", "#1b7837", "-o"),
        ("mse", "Mean squared error fit (point mass at conditional mean)", "#8c1515", "--s"),
        ("cov", "Covariance fit (endpoint 0 or 2)", "#4d4d4d", ":^"),
    ]
    for key, label, color, fmt in styles:
        values = [summary[n][key] for n in ns]
        centers = np.array([v.mean for v in values])
        errors = [centers - [v.low for v in values], [v.high for v in values] - centers]
        ax.errorbar(ns, centers, yerr=errors, fmt=fmt, color=color, linewidth=2, capsize=3, label=label)
    ax.set_xscale("log")
    ax.set_xlabel("Synthetic training pairs per fit (log scale)")
    ax.set_ylabel("Normalized 1-Wasserstein distance\nfrom the true conditional rating distribution")
    ax.set_title("Distribution recovery on a synthetic three-category rating task")
    ax.set_ylim(-0.015, 0.49)
    ax.grid(True, alpha=0.45)
    ax.grid(True, which="minor", axis="x", alpha=0.2)
    ax.legend(loc="center right", bbox_to_anchor=(.99,.40), fontsize=8.1, framealpha=.95)
    fig.supxlabel("Mean over 60 training samples per size, with pointwise 95% intervals. "
                  "Distances range from 0 to 1. Lower is better.", fontsize=8)
    fig.savefig(FIG_PATH)
    plt.close(fig)


def main() -> int:
    if not __debug__:
        raise RuntimeError("Run numerical checks with Python assertions enabled.")
    rng = random.Random(SEED)
    checks = [
        ("C1_mse_zero_implies_equal_dist_and_converse_fails", lambda: check_c1_mse_zero_implies_equal_dist(rng)),
        ("C2_C3_noisy_mse_floor_gt_zero_and_collapses_dist", lambda: check_c2_c3_noisy_mse_floor_and_collapse(rng)),
        ("C4_C5_standardized_mse_identity_and_corr_zero_fails", lambda: check_c4_c5_standardized_mse_and_corr_zero(rng)),
        ("C6_exact_mse_decomp_and_centered_shift_counterexample", lambda: check_c6_exact_mse_decomp_and_centered_shift(rng)),
        ("C7_page2_iid_paradox_cov_zero_and_diff_dist", check_c7_page2_iid_paradox),
        ("C8_corr_one_keeps_higher_moments_while_same_mean_differs", lambda: check_c8_higher_moments_nuance(rng)),
        ("C9_cov_max_shift_scale_bang_bang_beats_truth", lambda: check_c9_covariance_maximization_fails_at_limit(rng)),
        ("T6_brier_excess_eq_l2_sq_with_pos_risk_and_k2_boundary", lambda: check_t6_proper_score_vs_k2_boundary(rng)),
    ]
    print(f"SEED={SEED}; random checks={REPEATS} per randomized group; "
          f"standardized MSE tolerance={STANDARDIZATION_TOL:g}, W1 tolerance={DISTANCE_TOL:g}")
    for name, fn in checks:
        try:
            if not fn():
                raise AssertionError(name)
        except AssertionError:
            print(f"CHECK {name}: FAIL")
            raise
        print(f"CHECK {name}: PASS")
    print("WITNESSES: finite counts [1,1]/2 recover the fair binary law; independent fair draws MSE=1/2, "
          "conditional mean MSE=1/4; paired noiseless 0,2 MSE=0.")
    print("WITNESSES: iid Uniform{0,2}: E[X]E[Y]=1, covariance=0, MSE=2; "
          "independent X in {0,1}, Y in {10,20}: correlation=0 with different laws.")
    print("WITNESSES: [1,1,1,1]/4 and [0,3,0,1]/4 share mean 3/2; fixed target, equal contexts "
          "with second law [0,0,2,2]/4: covariance=1/4, correlation=1/2, scalar MSE=3/4. "
          "[1,1,0]/2 and [3,0,1]/4 share mean 1/2. Both pairs differ in standardized skewness and kurtosis.")
    summary = run_finite_n_synthetic_demo()
    print(f"SYNTHETIC: K=3, {TRIALS} paired training samples/N. Mean normalized W1 [pointwise 95% interval]: "
          "normal approximation for Brier and scalar; exact binomial for covariance.")
    for n, estimates in summary.items():
        entries = [f"{name}={v.mean:.4f} [{v.low:.4f}, {v.high:.4f}]" for name, v in estimates.items()]
        print(f"  N={n:4d} | " + " | ".join(entries))
    assert summary[5000]["brier"].mean < 0.02
    assert summary[5000]["mse"].mean > 0.25
    assert summary[5000]["cov"].mean > 0.30
    print(f"FIGURE_SAVED: {FIG_PATH.relative_to(EXP_DIR)}")
    print("ALL_CHECKS: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
