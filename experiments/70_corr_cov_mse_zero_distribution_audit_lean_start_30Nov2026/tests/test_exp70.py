"""Deterministic pytest suite for Experiment 70 (Brando's 2026-11-30 handwritten notes)."""
from __future__ import annotations

import hashlib
import importlib.util
import pathlib
from itertools import product
import random
import subprocess
import sys

EXP_DIR = pathlib.Path(__file__).resolve().parent.parent
SCRIPT_PATH = EXP_DIR / "scripts" / "check_math_numerics.py"
SOURCES_DIR = EXP_DIR / "sources"
SHA_FILE = SOURCES_DIR / "SHA256SUMS.txt"

spec = importlib.util.spec_from_file_location("check_math_numerics", SCRIPT_PATH)
assert spec is not None and spec.loader is not None
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def test_source_images_match_sha256sums() -> None:
    lines = [ln.strip() for ln in SHA_FILE.read_text(encoding="utf-8").splitlines() if ln.strip()]
    assert len(lines) == 3
    assert {line.split(None, 1)[1] for line in lines} == {path.name for path in SOURCES_DIR.glob("*.jpg")}
    for line in lines:
        expected_sha, filename = line.split(None, 1)
        actual_sha = hashlib.sha256((SOURCES_DIR / filename).read_bytes()).hexdigest()
        assert actual_sha == expected_sha


def test_all_eight_math_check_groups() -> None:
    rng = random.Random(mod.SEED)
    assert mod.check_c1_mse_zero_implies_equal_dist(rng)
    assert mod.check_c2_c3_noisy_mse_floor_and_collapse(rng)
    assert mod.check_c4_c5_standardized_mse_and_corr_zero(rng)
    assert mod.check_c6_exact_mse_decomp_and_centered_shift(rng)
    assert mod.check_c7_page2_iid_paradox()
    assert mod.check_c8_higher_moments_nuance(rng)
    assert mod.check_c9_covariance_maximization_fails_at_limit(rng)
    assert mod.check_t6_proper_score_vs_k2_boundary(rng)


def test_claimed_false_statements_explicitly_fail() -> None:
    from fractions import Fraction

    # False slip 1: Corr = 0 => MSE_Z = 0 (actually MSE_Z = 2)
    ortho = [
        (Fraction(1, 4), Fraction(-1), Fraction(-1)),
        (Fraction(1, 4), Fraction(-1), Fraction(1)),
        (Fraction(1, 4), Fraction(1), Fraction(-1)),
        (Fraction(1, 4), Fraction(1), Fraction(1)),
    ]
    om = mod._moments(ortho)
    assert om["cov"] == 0 and om["mse"] == 2

    # False slip 2: p_X = p_Y => Cov(X, Y) = Var(X) & MSE = 0 (refuted by i.i.d. draws)
    iid = [
        (Fraction(1, 4), Fraction(0), Fraction(0)),
        (Fraction(1, 4), Fraction(0), Fraction(2)),
        (Fraction(1, 4), Fraction(2), Fraction(0)),
        (Fraction(1, 4), Fraction(2), Fraction(2)),
    ]
    im = mod._moments(iid)
    assert mod._marginal(iid, 1) == mod._marginal(iid, 2)
    assert im["cov"] == 0 != im["vx"] and im["mse"] == 2 != 0

    # False conjecture: noisy scalar MSE can reach 0 as N -> infinity with perfect optimizer
    noisy_opt = [
        (Fraction(1, 4), Fraction(1, 2), Fraction(0)),
        (Fraction(1, 4), Fraction(1, 2), Fraction(1)),
        (Fraction(1, 4), Fraction(3, 2), Fraction(1)),
        (Fraction(1, 4), Fraction(3, 2), Fraction(2)),
    ]
    nm = mod._moments(noisy_opt)
    assert nm["mse"] == Fraction(1, 4) > 0
    assert nm["vx"] == Fraction(1, 4) < nm["vy"] == Fraction(1, 2)

    # False conjecture: Corr = 1 => p_X = p_Y
    affine = [(Fraction(1, 2), Fraction(10), Fraction(0)), (Fraction(1, 2), Fraction(14), Fraction(2))]
    am = mod._moments(affine)
    assert am["cov"] > 0 and am["cov"] ** 2 == am["vx"] * am["vy"]
    assert mod._marginal(affine, 1) != mod._marginal(affine, 2)

    # False conjecture: unnormalized p still makes expected Brier score proper
    p_unnorm = [Fraction(1, 2), Fraction(0)]
    q_cheat = [Fraction(1), Fraction(0)]
    b_pp = sum(p_unnorm[c] * sum((p_unnorm[r] - (1 if r == c else 0)) ** 2 for r in range(2)) for c in range(2))
    b_pq = sum(p_unnorm[c] * sum((q_cheat[r] - (1 if r == c else 0)) ** 2 for r in range(2)) for c in range(2))
    assert sum(p_unnorm) != 1 and b_pq < b_pp


def test_population_limits_and_finite_sample_distances() -> None:
    import numpy as np

    p_true = np.array([[0.25, 0.50, 0.25], [0.10, 0.20, 0.70]])
    mu_true = p_true @ np.array([0.0, 1.0, 2.0])
    pop_mse_w1 = 0.5 * (
        mod._point_mass_w1_normalized(p_true[0], float(mu_true[0]))
        + mod._point_mass_w1_normalized(p_true[1], float(mu_true[1]))
    )
    pop_cov_w1 = 0.5 * (
        mod._point_mass_w1_normalized(p_true[0], 0.0)
        + mod._point_mass_w1_normalized(p_true[1], 2.0)
    )
    assert abs(pop_mse_w1 - 0.265) < 1e-12
    assert abs(pop_cov_w1 - 0.35) < 1e-12

    summary = mod.run_finite_n_synthetic_demo()
    assert abs(summary[5000]["mse"].mean - 0.265) < 0.005
    assert summary[5000]["mse"].high - summary[5000]["mse"].low < 0.005
    assert summary[5000]["brier"].mean < summary[10]["brier"].mean
    assert summary[5000]["cov"].high > summary[5000]["cov"].mean
    assert abs(summary[5000]["cov"].mean - 0.35) < 1e-12


def test_w1_matches_independent_transport_implementation() -> None:
    from scipy.stats import wasserstein_distance
    import numpy as np

    rng = np.random.default_rng(mod.SEED)
    for k in (2, 3, 5):
        grid = np.arange(k)
        for _ in range(25):
            p, q = rng.dirichlet(np.ones(k), size=2)
            point = rng.uniform(0, k - 1)  # includes genuinely off-grid scalar forecasts
            scalar_oracle = wasserstein_distance(grid, [point], p, [1]) / (k - 1)
            categorical_oracle = wasserstein_distance(grid, grid, p, q) / (k - 1)
            assert abs(mod._point_mass_w1_normalized(p, point) - scalar_oracle) < mod.DISTANCE_TOL
            assert abs(mod._histogram_w1_normalized(p[None, :], q[None, :]) - categorical_oracle) < mod.DISTANCE_TOL


def test_covariance_fit_maximizes_training_covariance_with_ties_and_empty_contexts() -> None:
    import numpy as np

    samples = [
        ([[1, 0, 0], [0, 1, 2]], (0, 2)),  # unequal counts; higher mean in the second context
        ([[0, 0, 2], [1, 0, 1]], (2, 0)),
        ([[1, 0, 1], [0, 3, 0]], (2, 2)),  # both coefficients vanish
        ([[0, 0, 0], [1, 0, 2]], (2, 2)),  # empty first context
    ]
    for rows, expected in samples:
        counts = np.array(rows)
        contexts, ratings = np.nonzero(counts)
        xs = np.repeat(contexts, counts[contexts, ratings])
        ys = np.repeat(ratings, counts[contexts, ratings])
        endpoints = mod._bounded_covariance_fit(counts)
        assert tuple(endpoints) == expected
        optimum = np.cov(endpoints[xs], ys, ddof=0)[0, 1]
        for pair in product((0., .25, 1., 1.75, 2.), repeat=2):
            candidate = np.cov(np.array(pair)[xs], ys, ddof=0)[0, 1]
            assert optimum >= candidate - mod.DISTANCE_TOL


def test_covariance_monte_carlo_interval_with_no_observed_reversals() -> None:
    interval = mod._two_point_mean_interval([.35] * 60, .35, .65)
    # For zero successes the two-sided 95% exact upper limit is 1 - .025**(1/n).
    expected_upper = .35 + .30 * (1 - .025 ** (1 / 60))
    assert abs(interval.mean - .35) < mod.DISTANCE_TOL
    assert interval.low == .35 and abs(interval.high - expected_upper) < mod.DISTANCE_TOL


def test_script_runs_deterministically_twice() -> None:
    runs = []
    for _ in range(2):
        result = subprocess.run([sys.executable, str(SCRIPT_PATH)], capture_output=True, check=True)
        runs.append((result.stdout, result.stderr, mod.FIG_PATH.read_bytes()))
    assert runs[0] == runs[1]
    assert b"ALL_CHECKS: PASS" in runs[0][0]


def test_script_cannot_skip_checks_under_python_optimization() -> None:
    result = subprocess.run([sys.executable, "-O", str(SCRIPT_PATH)], capture_output=True)
    assert result.returncode != 0
    assert b"assertions enabled" in result.stderr and b"PASS" not in result.stdout
