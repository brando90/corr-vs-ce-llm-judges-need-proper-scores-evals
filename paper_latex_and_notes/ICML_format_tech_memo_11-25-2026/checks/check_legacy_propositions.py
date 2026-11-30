"""Deterministic numerical checks supplementing Experiments 27 and 33 (11-30-2026)."""

from fractions import Fraction

import numpy as np
from scipy.special import softmax

SEED = 20261130
RANDOM_CASES = 400
PROB_TOLERANCE = 1e-12
HESSIAN_STEP = 1e-5
HESSIAN_TOLERANCE = 2e-8
EIGENVALUE_TOLERANCE = 1e-10


def total_variation(p, q):
    return np.abs(p - q).sum() / 2


def kl_divergence(p, q):
    return p @ (np.log(p) - np.log(q))


def rps_excess(p, q):
    cdf_difference = np.cumsum(p - q)[:-1]
    return np.mean(cdf_difference**2)


def check_two_law_bounds(rng, categories):
    nodes = np.arange(categories)
    p = rng.dirichlet(np.ones(categories))
    q = rng.dirichlet(np.ones(categories))
    other = p.copy()
    # Moving mass from the middle category equally to its neighbors preserves the mean.
    other[:3] += (p[1] / 4) * np.array([1, -2, 1])
    assert np.min(other) >= 0 and abs(other.sum() - 1) < PROB_TOLERANCE
    assert abs(other @ nodes - p @ nodes) < PROB_TOLERANCE
    separation = total_variation(p, other)
    assert max(total_variation(p, q), total_variation(other, q)) + PROB_TOLERANCE >= separation / 2
    assert max(kl_divergence(p, q), kl_divergence(other, q)) + PROB_TOLERANCE >= separation**2 / 2
    assert (rps_excess(p, q) + rps_excess(other, q)) / 2 + PROB_TOLERANCE >= rps_excess(p, other) / 4
    cross_entropy = -(p @ np.log(q))
    entropy = -(p @ np.log(p))
    assert abs(kl_divergence(p, q) - (cross_entropy - entropy)) < PROB_TOLERANCE


def check_affine_dimension(items, categories):
    nodes = np.arange(categories)
    target_means = np.linspace(0.2, categories - 1.2, items)
    # Unknowns are one probability vector per item and a common offset and slope.
    # Each item contributes one mass equation and one affine mean equation.
    variables = items * categories + 2
    constraints = np.zeros((2 * items, variables))
    for i, target in enumerate(target_means):
        columns = slice(i * categories, (i + 1) * categories)
        constraints[2 * i, columns] = 1
        constraints[2 * i + 1, columns] = nodes
        constraints[2 * i + 1, -2:] = [-1, -target]
    dimension = variables - np.linalg.matrix_rank(constraints)
    assert dimension == items * (categories - 2) + 2


def check_hessian(rng, categories):
    features = rng.normal(size=(categories, 3))
    theta = rng.normal(size=3)
    probabilities = softmax(features @ theta)
    centered = features - probabilities @ features
    covariance = centered.T @ (centered * probabilities[:, None])

    def expected_features(parameters):
        return softmax(features @ parameters) @ features

    columns = []
    for direction in np.eye(len(theta)):
        step = HESSIAN_STEP * direction
        columns.append((expected_features(theta + step) - expected_features(theta - step)) / (2 * HESSIAN_STEP))
    numerical_hessian = np.column_stack(columns)
    assert np.max(np.abs(covariance - numerical_hessian)) < HESSIAN_TOLERANCE
    assert np.min(np.linalg.eigvalsh(covariance)) >= -EIGENVALUE_TOLERANCE


def check_thresholds():
    cases = 0
    for low_tenths in range(1, 9):
        low = Fraction(low_tenths, 10)
        for high_tenths in range(low_tenths + 1, 10):
            high = Fraction(high_tenths, 10)
            lower_threshold = low / (low + high)
            upper_threshold = (1 - low) / (2 - low - high)
            for numerator in range(1, 20):
                prior = Fraction(numerator, 20)
                likelihood_error = (1 - prior) * low + prior * (1 - high)
                assert (likelihood_error < prior) == (prior > lower_threshold)
                assert (likelihood_error < min(prior, 1 - prior)) == (lower_threshold < prior < upper_threshold)
                cases += 1
    return cases


def main():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled.")
    rng = np.random.default_rng(SEED)
    print(f"Seed {SEED}, {RANDOM_CASES} random cases per group")
    for _ in range(RANDOM_CASES):
        categories = int(rng.integers(3, 8))
        items = int(rng.integers(2, 8))
        check_two_law_bounds(rng, categories)
        check_affine_dimension(items, categories)
        check_hessian(rng, categories)
    print(f"PASS 3.3, 3.5 and B.2: equal-mean lower bounds and cross-entropy identity (tolerance {PROB_TOLERANCE:g})")
    print("PASS 3.2: numerical dimension of the affine-correlation constraints")
    print(f"PASS B.6: Hessian finite differences (tolerance {HESSIAN_TOLERANCE:g}) and eigenvalues (tolerance {EIGENVALUE_TOLERANCE:g})")
    print(f"PASS B.9: {check_thresholds()} exact rational comparisons under each tie policy")
    categories = 6
    variance_constant = Fraction((categories - 1)**4, 2)
    assert variance_constant == Fraction(625, 2)
    print(f"PASS B.4: variance bound constant for K={categories} is {variance_constant} = {float(variance_constant)}")


if __name__ == "__main__":
    main()
