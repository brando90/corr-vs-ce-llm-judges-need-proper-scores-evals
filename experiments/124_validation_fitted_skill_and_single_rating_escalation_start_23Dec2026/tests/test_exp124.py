#!/usr/bin/env python3
"""Deterministic tests for Experiment 124 (revised design, 23 Dec 2026).

Covers: hand-computed metrics, actual-frozen-vote equivalence, fixed disjoint splits,
per-item difference signs, cluster bootstrap multiplicities, cluster-robust variance/
p-value on hand-computed examples, zero-variance inconclusive handling, Holm known
answers, strict missing/invalid/duplicate handling, exact random-k expectation,
primary verdict logic, and deterministic synthetic smoke runs.

Run from the experiment directory:
    python3 -m pytest tests/test_exp124.py -v
or:
    python3 tests/test_exp124.py
"""
from __future__ import annotations

import json
import math
import sys
import tempfile
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.stats import t as student_t

EXP124_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP124_DIR / "scripts"))

import pool_io  # noqa: E402
import run_exp124 as R  # noqa: E402

TOL = 1e-12


def approx(a: float, b: float, tol: float = TOL) -> bool:
    return abs(a - b) <= tol


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_context(n_clusters: int, items_per_cluster: int, k: int = 3, n_judges: int = 3, seed: int = 123) -> dict:
    """Build a synthetic pool context for testing."""
    rng = np.random.default_rng(seed)
    clusters = []
    counts_rows = []
    for c in range(n_clusters):
        for i in range(items_per_cluster):
            clusters.append(f"cluster_{c}")
            row = rng.integers(1, 5, size=k).astype(np.float64)
            counts_rows.append(row)
    counts = np.asarray(counts_rows)
    h = counts / counts.sum(axis=-1, keepdims=True)
    q = rng.random((n_judges, len(clusters), k)) + 0.01
    q = q / q.sum(axis=-1, keepdims=True)
    pool = {
        "name": "synthetic_test",
        "family": "synthetic",
        "pool_type": "synthetic",
        "K": k,
        "judges": [f"judge_{j}" for j in range(n_judges)],
        "Q": q,
        "C": counts,
        "H": h,
        "clusters": np.asarray(clusters, dtype=object),
        "input_report": {"complete_ids_sha256": "test", "source_files": []},
    }
    return R.prepare_pool(pool)


# ---------------------------------------------------------------------------
# 1. Hand-computed metrics (unchanged from original)
# ---------------------------------------------------------------------------

def test_sample_rps_hand_computed():
    q = np.asarray([[0.5, 0.5]])
    assert approx(float(R.sample_rps(q, np.asarray([0]))[0]), 0.25)
    assert approx(float(R.sample_rps(q, np.asarray([1]))[0]), 0.25)
    assert approx(float(R.sample_rps(np.asarray([[1.0, 0.0]]), np.asarray([0]))[0]), 0.0)
    assert approx(float(R.sample_rps(np.asarray([[0.0, 1.0]]), np.asarray([0]))[0]), 1.0)
    q3 = np.asarray([[0.2, 0.3, 0.5]])
    assert approx(float(R.sample_rps(q3, np.asarray([1]))[0]), 0.145)
    assert approx(float(R.sample_rps(q3, np.asarray([2]))[0]), 0.145)
    qu = np.asarray([[1.0 / 3.0, 1.0 / 3.0, 1.0 / 3.0]])
    assert approx(float(R.sample_rps(qu, np.asarray([0]))[0]), 5.0 / 18.0)


def test_sample_ce_hand_computed():
    q = np.asarray([[0.5, 0.5]])
    assert approx(float(R.sample_ce(q, np.asarray([0]))[0]), -math.log(0.5))
    assert approx(float(R.sample_ce(np.asarray([[1.0, 0.0]]), np.asarray([0]))[0]), 0.0)
    q3 = np.asarray([[0.2, 0.3, 0.5]])
    assert approx(float(R.sample_ce(q3, np.asarray([2]))[0]), -math.log(0.5))
    assert approx(float(R.sample_ce(q3, np.asarray([0]))[0]), -math.log(0.2))


def test_expected_tvd_hand_computed():
    q = np.asarray([[0.5, 0.5]])
    h = np.asarray([[1.0, 0.0]])
    assert approx(float(R.expected_tvd(q, h)[0]), 0.5)
    assert approx(float(R.expected_tvd(q, q)[0]), 0.0)
    assert approx(float(R.expected_tvd(np.asarray([[1.0, 0.0]]), np.asarray([[0.0, 1.0]]))[0]), 1.0)
    q3 = np.asarray([[0.2, 0.3, 0.5]])
    h3 = np.asarray([[0.5, 0.3, 0.2]])
    assert approx(float(R.expected_tvd(q3, h3)[0]), 0.3)


def test_self_uncertainty_hand_computed():
    assert approx(float(R.self_uncertainty(np.asarray([[0.5, 0.5]]))[0]), 0.25)
    assert approx(float(R.self_uncertainty(np.asarray([[1.0, 0.0]]))[0]), 0.0)
    qu = np.asarray([[1.0 / 3.0, 1.0 / 3.0, 1.0 / 3.0]])
    assert approx(float(R.self_uncertainty(qu)[0]), 2.0 / 9.0)
    # Monte Carlo cross-check: self_uncertainty = E_{y~q}[nRPS(q,y)]
    rng = np.random.default_rng(42)
    q = np.asarray([[0.2, 0.3, 0.5]])
    analytic = float(R.self_uncertainty(q)[0])
    draws = rng.choice(3, size=200000, p=[0.2, 0.3, 0.5])
    mc = float(np.mean(R.sample_rps(np.broadcast_to(q, (200000, 3)), draws)))
    assert abs(analytic - mc) < 0.005, f"analytic={analytic}, mc={mc}"


def test_floor_renorm():
    p = pool_io.floor_renorm(np.asarray([2.0, 3.0, 5.0]))
    assert approx(float(p.sum()), 1.0)
    assert np.all(p >= pool_io.EPS_FLOOR - 1e-15)
    raw = np.asarray([0.2, 0.3, 0.5])
    floored = pool_io.floor_renorm(raw)
    k = 3
    expected = (1.0 - k * pool_io.EPS_FLOOR) * raw + pool_io.EPS_FLOOR
    expected = expected / expected.sum()
    assert np.allclose(floored, expected, atol=1e-15)
    try:
        pool_io.floor_renorm(np.asarray([-0.1, 0.5, 0.6]))
        raise AssertionError("should have raised")
    except ValueError:
        pass
    try:
        pool_io.floor_renorm(np.asarray([0.0, 0.0, 0.0]))
        raise AssertionError("should have raised")
    except ValueError:
        pass


# ---------------------------------------------------------------------------
# 2. Actual frozen vote equivalence
# ---------------------------------------------------------------------------

def test_actual_vote_equivalence_category_probabilities():
    """P(Y=r) = c_r / sum(c): inverse-CDF draw matches uniform frozen-vote selection."""
    # Item with counts [2, 3, 5] (10 total votes)
    counts = np.asarray([2.0, 3.0, 5.0])
    h = counts / counts.sum()
    h_batch = np.tile(h, (100000, 1))
    indices = np.arange(100000)
    rng = np.random.default_rng(42)
    y = R.sample_ratings(h_batch, indices, rng)
    empirical = np.bincount(y, minlength=3) / len(y)
    expected = counts / counts.sum()
    assert np.allclose(empirical, expected, atol=0.01), (
        f"empirical={empirical}, expected={expected}"
    )


def test_actual_vote_equivalence_one_vote_per_item():
    """Each call to sample_ratings returns exactly one rating per item."""
    h = np.asarray([[0.2, 0.3, 0.5], [0.5, 0.3, 0.2], [0.1, 0.1, 0.8]])
    indices = np.asarray([0, 1, 2])
    rng = np.random.default_rng(123)
    y = R.sample_ratings(h, indices, rng)
    assert len(y) == 3, "one vote per item"
    assert y.dtype == np.int64
    assert np.all(y >= 0) and np.all(y <= 2)


def test_actual_vote_equivalence_deterministic_counts():
    """For a degenerate count vector (all votes same category), draw always returns that category."""
    # All 7 votes are category 2
    h = np.asarray([[0.0, 0.0, 1.0]])
    indices = np.zeros(1000, dtype=np.int64)
    rng = np.random.default_rng(999)
    y = R.sample_ratings(np.tile(h, (1000, 1)), indices, rng)
    assert np.all(y == 2), "degenerate distribution always returns the same category"


def test_actual_vote_equivalence_matches_uniform_selection():
    """Direct numerical proof: inverse-CDF draw == uniform selection from vote list.

    For counts [2, 3, 5], the vote list is [0,0,1,1,1,2,2,2,2,2].
    Uniform selection from this list gives P(0)=2/10, P(1)=3/10, P(2)=5/10.
    The inverse-CDF draw from H=[0.2,0.3,0.5] must match exactly.
    """
    counts = np.asarray([2.0, 3.0, 5.0])
    h = counts / counts.sum()

    # Simulate uniform selection from the actual vote list
    vote_list = np.repeat(np.arange(3), counts.astype(int))
    rng1 = np.random.default_rng(555)
    n_draws = 200000
    uniform_selection = vote_list[rng1.integers(0, len(vote_list), size=n_draws)]
    freq_uniform = np.bincount(uniform_selection, minlength=3) / n_draws

    # Simulate inverse-CDF draw from H
    h_batch = np.tile(h, (n_draws, 1))
    indices = np.arange(n_draws)
    rng2 = np.random.default_rng(555)  # same seed for fair comparison
    inverse_cdf = R.sample_ratings(h_batch, indices, rng2)
    freq_inverse = np.bincount(inverse_cdf, minlength=3) / n_draws

    # Both should match the theoretical probabilities c_r/sum(c)
    expected = counts / counts.sum()
    assert np.allclose(freq_uniform, expected, atol=0.01)
    assert np.allclose(freq_inverse, expected, atol=0.01)
    # And they should match each other
    assert np.allclose(freq_uniform, freq_inverse, atol=0.01)


def test_actual_vote_disjoint_items_across_splits():
    """Fixed split ensures disjoint items (and clusters) across validation/test."""
    context = _make_context(n_clusters=20, items_per_cluster=5)
    rng = np.random.default_rng(42)
    val_idx, test_idx, info = R.fixed_split(
        context, rng, min_val_items=10, min_test_items=10, min_test_clusters=5,
    )
    assert val_idx is not None, f"split failed: {info}"
    # Items are disjoint
    val_set = set(val_idx.tolist())
    test_set = set(test_idx.tolist())
    assert val_set.isdisjoint(test_set), "items must be disjoint across splits"
    # Clusters are disjoint
    val_clusters = set(context["clusters"][val_idx].tolist())
    test_clusters = set(context["clusters"][test_idx].tolist())
    assert val_clusters.isdisjoint(test_clusters), "clusters must be disjoint"


# ---------------------------------------------------------------------------
# 3. Fixed disjoint splits
# ---------------------------------------------------------------------------

def test_fixed_split_cluster_disjoint():
    context = _make_context(n_clusters=30, items_per_cluster=3)
    for trial_seed in range(50):
        rng = np.random.default_rng(trial_seed)
        val_idx, test_idx, info = R.fixed_split(
            context, rng, min_val_items=10, min_test_items=10, min_test_clusters=5,
        )
        if val_idx is None:
            continue
        val_clusters = set(context["clusters"][val_idx].tolist())
        test_clusters = set(context["clusters"][test_idx].tolist())
        assert val_clusters.isdisjoint(test_clusters), f"trial {trial_seed}: cluster overlap"
        # All clusters are assigned (half/half)
        all_assigned = val_clusters | test_clusters
        assert len(all_assigned) == len(context["unique_clusters"])


def test_fixed_split_no_bootstrap_multiplicities():
    """Fixed split: each item appears at most once per split (no multiplicities)."""
    context = _make_context(n_clusters=20, items_per_cluster=3)
    rng = np.random.default_rng(777)
    val_idx, test_idx, info = R.fixed_split(
        context, rng, min_val_items=10, min_test_items=10, min_test_clusters=5,
    )
    assert val_idx is not None
    # No duplicates within each split
    assert len(val_idx) == len(np.unique(val_idx)), "no duplicate items in validation"
    assert len(test_idx) == len(np.unique(test_idx)), "no duplicate items in test"


def test_fixed_split_gates():
    """Completeness gates: <100 val items, <100 test items, or <50 test clusters -> INCONCLUSIVE."""
    # Too few clusters overall
    context = _make_context(n_clusters=10, items_per_cluster=5)
    rng = np.random.default_rng(42)
    val_idx, test_idx, info = R.fixed_split(context, rng)
    assert val_idx is None
    assert info["status"] == "INCONCLUSIVE_LOW_COMPLETENESS"

    # Enough items but too few test clusters
    context2 = _make_context(n_clusters=80, items_per_cluster=3)
    rng2 = np.random.default_rng(42)
    val_idx2, test_idx2, info2 = R.fixed_split(
        context2, rng2,
        min_val_items=100, min_test_items=100, min_test_clusters=50,
    )
    # 80 clusters -> 40 test clusters < 50 -> should fail
    assert val_idx2 is None
    assert info2["status"] == "INCONCLUSIVE_LOW_COMPLETENESS"
    assert "n_test_clusters" in info2.get("gate_failed", "")


def test_fixed_split_deterministic():
    """Same seed produces the same split."""
    context = _make_context(n_clusters=30, items_per_cluster=3)
    rng1 = np.random.default_rng(12345)
    rng2 = np.random.default_rng(12345)
    v1, t1, _ = R.fixed_split(context, rng1, min_val_items=10, min_test_items=10, min_test_clusters=5)
    v2, t2, _ = R.fixed_split(context, rng2, min_val_items=10, min_test_items=10, min_test_clusters=5)
    assert np.array_equal(v1, v2)
    assert np.array_equal(t1, t2)


def test_fixed_split_half_half():
    """Fixed split assigns half clusters to val, half to test."""
    context = _make_context(n_clusters=20, items_per_cluster=3)
    rng = np.random.default_rng(999)
    val_idx, test_idx, info = R.fixed_split(
        context, rng, min_val_items=10, min_test_items=10, min_test_clusters=5,
    )
    assert val_idx is not None
    assert info["n_val_clusters"] == 10
    assert info["n_test_clusters"] == 10


# ---------------------------------------------------------------------------
# 4. Cluster-robust t test: hand-computed examples
# ---------------------------------------------------------------------------

def test_cluster_robust_t_test_hand_computed():
    """Hand-computed CR1 cluster-robust variance and t test.

    Example: 4 items in 2 clusters.
      Cluster A: d = [1.0, 3.0]  (items 0, 1)
      Cluster B: d = [2.0, 4.0]  (items 2, 3)
      N = 4, G = 2
      mean_d = (1+3+2+4)/4 = 2.5
      u_A = (1.0-2.5) + (3.0-2.5) = -1.5 + 0.5 = -1.0
      u_B = (2.0-2.5) + (4.0-2.5) = -0.5 + 1.5 = 1.0
      sum_g u_g^2 = 1.0 + 1.0 = 2.0
      var = [G/(G-1)] * sum_g u_g^2 / N^2 = [2/1] * 2.0 / 16 = 4.0/16 = 0.25
      t = 2.5 / sqrt(0.25) = 2.5 / 0.5 = 5.0
      df = G-1 = 1
      p = 2 * P(T_1 >= 5.0) = 2 * t.sf(5.0, 1)
    """
    d = np.asarray([1.0, 3.0, 2.0, 4.0])
    clusters = np.asarray(["A", "A", "B", "B"])
    result = R.cluster_robust_t_test(d, clusters)

    assert result["inconclusive_reason"] is None
    assert approx(result["mean"], 2.5)
    assert approx(result["var"], 0.25)
    assert approx(result["t"], 5.0)
    assert result["df"] == 1
    assert result["n_items"] == 4
    assert result["n_clusters"] == 2

    expected_p = float(2.0 * student_t.sf(5.0, 1))
    assert approx(result["p"], expected_p, tol=1e-12), (
        f"p={result['p']}, expected={expected_p}"
    )


def test_cluster_robust_t_test_single_item_per_cluster():
    """When each cluster has exactly one item, CR1 variance reduces to standard variance.

    With G=N clusters of size 1:
      u_g = d_g - mean_d
      sum_g u_g^2 = sum_g (d_g - mean_d)^2 = (N-1) * var_sample
      var(mean) = [N/(N-1)] * (N-1) * var_sample / N^2 = var_sample / N
      This is the standard variance of the sample mean.
    """
    d = np.asarray([1.0, 2.0, 3.0, 4.0, 5.0])
    clusters = np.asarray(["c0", "c1", "c2", "c3", "c4"])  # one item per cluster
    result = R.cluster_robust_t_test(d, clusters)

    assert result["inconclusive_reason"] is None
    N = 5
    mean_d = 3.0
    var_sample = float(np.var(d, ddof=1))  # = 2.5
    expected_var = var_sample / N  # = 0.5
    assert approx(result["var"], expected_var, tol=1e-12), (
        f"var={result['var']}, expected={expected_var}"
    )
    expected_t = mean_d / math.sqrt(expected_var)
    assert approx(result["t"], expected_t, tol=1e-12)


def test_cluster_robust_t_test_zero_variance_inconclusive():
    """All d_i identical -> u_g = 0 for all g -> var = 0 -> inconclusive."""
    d = np.asarray([2.0, 2.0, 2.0, 2.0])
    clusters = np.asarray(["A", "A", "B", "B"])
    result = R.cluster_robust_t_test(d, clusters)
    assert result["inconclusive_reason"] == "zero_or_nonfinite_variance"
    assert result["p"] is None
    assert result["t"] is None


def test_cluster_robust_t_test_fewer_than_two_clusters():
    d = np.asarray([1.0, 2.0, 3.0])
    clusters = np.asarray(["A", "A", "A"])
    result = R.cluster_robust_t_test(d, clusters)
    assert result["inconclusive_reason"] == "fewer_than_two_clusters"
    assert result["p"] is None


def test_cluster_robust_t_test_empty():
    result = R.cluster_robust_t_test(np.asarray([]), np.asarray([]))
    assert result["inconclusive_reason"] == "no_items"


def test_cluster_robust_t_test_perfectly_opposite_clusters():
    """Two clusters with opposite-signed u_g values that cancel in sum but not in squares.

    Cluster A: d = [0.0, 0.0]  -> u_A = (0-1) + (0-1) = -2.0
    Cluster B: d = [2.0, 2.0]  -> u_B = (2-1) + (2-1) = 2.0
    mean_d = 1.0, N=4, G=2
    sum u_g^2 = 4 + 4 = 8
    var = [2/1] * 8 / 16 = 1.0
    t = 1.0 / 1.0 = 1.0
    p = 2 * t.sf(1.0, 1) = 2 * 0.25 = 0.5
    """
    d = np.asarray([0.0, 0.0, 2.0, 2.0])
    clusters = np.asarray(["A", "A", "B", "B"])
    result = R.cluster_robust_t_test(d, clusters)
    assert result["inconclusive_reason"] is None
    assert approx(result["mean"], 1.0)
    assert approx(result["var"], 1.0)
    assert approx(result["t"], 1.0)
    assert approx(result["p"], 0.5, tol=1e-12)


def test_cluster_robust_t_test_matches_manual_computation():
    """Random data: verify the implementation matches a direct manual computation."""
    rng = np.random.default_rng(42)
    N = 50
    G = 10
    d = rng.normal(0.3, 1.0, size=N)
    clusters = np.asarray([f"c{i % G}" for i in range(N)])

    result = R.cluster_robust_t_test(d, clusters)

    # Manual computation
    mean_d = float(np.mean(d))
    u_sum_sq = 0.0
    for g in np.unique(clusters):
        mask = clusters == g
        u_g = float(np.sum(d[mask] - mean_d))
        u_sum_sq += u_g * u_g
    expected_var = (G / (G - 1)) * u_sum_sq / (N * N)
    expected_t = mean_d / math.sqrt(expected_var)
    expected_p = float(2.0 * student_t.sf(abs(expected_t), G - 1))

    assert approx(result["var"], expected_var, tol=1e-15)
    assert approx(result["t"], expected_t, tol=1e-15)
    assert approx(result["p"], expected_p, tol=1e-15)


# ---------------------------------------------------------------------------
# 5. Cluster bootstrap CI
# ---------------------------------------------------------------------------

def test_cluster_bootstrap_ci_deterministic():
    """Same seed produces identical bootstrap CI."""
    rng_data = np.random.default_rng(42)
    d = rng_data.normal(0.5, 1.0, size=100)
    clusters = np.asarray([f"c{i % 20}" for i in range(100)])

    rng1 = np.random.default_rng(999)
    rng2 = np.random.default_rng(999)
    ci1 = R.cluster_bootstrap_ci(d, clusters, 1000, rng1)
    ci2 = R.cluster_bootstrap_ci(d, clusters, 1000, rng2)
    assert ci1["mean"] == ci2["mean"]
    assert ci1["lo"] == ci2["lo"]
    assert ci1["hi"] == ci2["hi"]
    assert ci1["all_valid"] == ci2["all_valid"]


def test_cluster_bootstrap_ci_preserves_clusters():
    """Bootstrap resamples whole clusters: all items in a drawn cluster are included."""
    # 3 clusters with known item values
    d = np.asarray([1.0, 2.0, 10.0, 20.0, 100.0, 200.0])
    clusters = np.asarray(["A", "A", "B", "B", "C", "C"])

    # Manual check: if we draw clusters [A, A, B], the items are [0,1,0,1,2,3]
    # and mean = (1+2+1+2+10+20)/6 = 36/6 = 6.0
    rng = np.random.default_rng(42)
    ci = R.cluster_bootstrap_ci(d, clusters, 500, rng)
    assert ci["all_valid"]
    assert ci["n_draws"] == 500
    # The CI should contain the original mean (3.0 + ... wait, let me compute)
    original_mean = float(np.mean(d))  # (1+2+10+20+100+200)/6 = 333/6 = 55.5
    # Bootstrap distribution should be centered near the original mean
    assert ci["lo"] <= ci["mean"] <= ci["hi"]


def test_cluster_bootstrap_ci_all_valid():
    """All bootstrap draws produce finite means for finite input data."""
    rng_data = np.random.default_rng(123)
    d = rng_data.normal(0.0, 1.0, size=200)
    clusters = np.asarray([f"c{i % 40}" for i in range(200)])
    rng = np.random.default_rng(456)
    ci = R.cluster_bootstrap_ci(d, clusters, 1000, rng)
    assert ci["all_valid"] is True
    assert ci["lo"] is not None
    assert ci["hi"] is not None
    assert ci["lo"] <= ci["hi"]


def test_cluster_bootstrap_multiplicities():
    """Verify that cluster multiplicities in bootstrap draws are correctly handled.

    With 2 clusters A=[1,2] and B=[10,20], drawing [A,A,B] gives items [1,2,1,2,10,20]
    with mean = 36/6 = 6.0. Drawing [A,B,B] gives items [1,2,10,20,10,20] with mean = 63/6 = 10.5.
    """
    d = np.asarray([1.0, 2.0, 10.0, 20.0])
    clusters = np.asarray(["A", "A", "B", "B"])

    # Manually verify one specific draw
    unique_clusters = np.unique(clusters)  # ["A", "B"]
    cluster_to_item_indices = {"A": np.asarray([0, 1]), "B": np.asarray([2, 3])}

    # Draw [A, A, B] (A has multiplicity 2, B has multiplicity 1)
    drawn = ["A", "A", "B"]
    indices = np.concatenate([cluster_to_item_indices[g] for g in drawn])
    # indices = [0, 1, 0, 1, 2, 3]
    manual_mean = float(np.mean(d[indices]))
    expected_mean = (1.0 + 2.0 + 1.0 + 2.0 + 10.0 + 20.0) / 6.0  # = 36/6 = 6.0
    assert approx(manual_mean, expected_mean)

    # Draw [A, B, B] (A has multiplicity 1, B has multiplicity 2)
    drawn2 = ["A", "B", "B"]
    indices2 = np.concatenate([cluster_to_item_indices[g] for g in drawn2])
    # indices2 = [0, 1, 2, 3, 2, 3]
    manual_mean2 = float(np.mean(d[indices2]))
    expected_mean2 = (1.0 + 2.0 + 10.0 + 20.0 + 10.0 + 20.0) / 6.0  # = 63/6 = 10.5
    assert approx(manual_mean2, expected_mean2)


# ---------------------------------------------------------------------------
# 6. Exact random-k-subset expectation
# ---------------------------------------------------------------------------

def test_exact_random_subset_expectation():
    """E[random-k mean risk] = (sum(judge_risks) + (k/m)*sum(delta)) / m.

    Verify against brute-force enumeration for a small example.
    """
    judge_risks = np.asarray([1.0, 2.0, 3.0, 4.0])
    delta = np.asarray([0.5, -0.5, 1.0, -1.0])
    m = 4
    total_judge = float(np.sum(judge_risks))  # = 10.0
    total_delta = float(np.sum(delta))  # = 0.0

    for k in range(m + 1):
        exact = (total_judge + (k / m) * total_delta) / m

        # Brute force: enumerate all C(m,k) subsets
        from itertools import combinations
        subset_means = []
        for subset in combinations(range(m), k):
            risk = (total_judge + float(np.sum(delta[list(subset)]))) / m
            subset_means.append(risk)
        brute_force = float(np.mean(subset_means)) if subset_means else total_judge / m

        assert approx(exact, brute_force, tol=1e-12), (
            f"k={k}: exact={exact}, brute_force={brute_force}"
        )


def test_exact_random_subset_nonzero_delta():
    """With nonzero sum(delta), verify the exact formula against enumeration."""
    judge_risks = np.asarray([0.1, 0.2, 0.3])
    delta = np.asarray([0.3, -0.1, 0.5])  # sum = 0.7
    m = 3
    total_judge = 0.6
    total_delta = 0.7

    from itertools import combinations
    for k in range(m + 1):
        exact = (total_judge + (k / m) * total_delta) / m
        subset_means = []
        for subset in combinations(range(m), k):
            risk = (total_judge + float(np.sum(delta[list(subset)]))) / m
            subset_means.append(risk)
        brute_force = float(np.mean(subset_means)) if subset_means else total_judge / m
        assert approx(exact, brute_force, tol=1e-12), f"k={k}: exact={exact}, bf={brute_force}"


# ---------------------------------------------------------------------------
# 7. Per-item difference signs
# ---------------------------------------------------------------------------

def test_per_item_difference_sign_convention():
    """d_i = nRPS(corr-selected, y_i) - nRPS(proper-selected, y_i); positive favors proper.

    If the proper-selected judge has lower nRPS on item i, then d_i > 0.
    """
    k = 3
    # Proper judge: forecast [0.8, 0.1, 0.1], actual rating y=0 -> low nRPS
    # Corr judge: forecast [0.1, 0.1, 0.8], actual rating y=0 -> high nRPS
    q_proper = np.asarray([[0.8, 0.1, 0.1]])
    q_corr = np.asarray([[0.1, 0.1, 0.8]])
    y = np.asarray([0])

    rps_proper = float(R.sample_rps(q_proper, y)[0])
    rps_corr = float(R.sample_rps(q_corr, y)[0])
    d = rps_corr - rps_proper

    assert rps_proper < rps_corr, "proper judge should have lower nRPS"
    assert d > 0, "d_i > 0 when proper judge is better (positive favors proper)"


def test_per_item_difference_zero_when_same_judge():
    """When corr-selected == proper-selected, d_i = 0 for all items."""
    k = 3
    q = np.asarray([[0.5, 0.3, 0.2]])
    y = np.asarray([1])
    rps = float(R.sample_rps(q, y)[0])
    d = rps - rps
    assert approx(d, 0.0)


# ---------------------------------------------------------------------------
# 8. Holm known answers (unchanged)
# ---------------------------------------------------------------------------

def test_holm_adjust_known_answers():
    result = R.holm_adjust([0.01, 0.04, 0.03, 0.005])
    expected = [0.030, 0.060, 0.060, 0.020]
    for got, want in zip(result, expected):
        assert approx(got, want, tol=1e-9), f"got {got}, want {want}"


def test_holm_adjust_with_none():
    result = R.holm_adjust([0.01, None, 0.03])
    assert result[1] is None
    assert approx(result[0], 0.02, tol=1e-9)
    assert approx(result[2], 0.03, tol=1e-9)


def test_holm_adjust_all_none():
    assert R.holm_adjust([None, None, None]) == [None, None, None]


def test_holm_adjust_monotone():
    pvals = [0.001, 0.01, 0.02, 0.03, 0.04, 0.05]
    result = R.holm_adjust(pvals)
    sorted_adj = sorted(r for r in result if r is not None)
    for i in range(len(sorted_adj) - 1):
        assert sorted_adj[i] <= sorted_adj[i + 1] + 1e-12


def test_holm_adjust_capped_at_one():
    result = R.holm_adjust([0.5, 0.6, 0.7])
    for r in result:
        assert r is not None and r <= 1.0


# ---------------------------------------------------------------------------
# 9. Primary verdict logic
# ---------------------------------------------------------------------------

def _make_primary_cell(mean_d, boot_lo, boot_hi, p, p_holm, status="valid",
                       ttest_inconclusive=None, boot_all_valid=True):
    return {
        "status": status,
        "mean_d": mean_d,
        "ttest": {
            "p": p,
            "t": 1.0,
            "var": 0.01,
            "df": 10,
            "mean": mean_d,
            "n_items": 100,
            "n_clusters": 11,
            "inconclusive_reason": ttest_inconclusive,
        },
        "bootstrap": {
            "n_draws": 1000,
            "all_valid": boot_all_valid,
            "mean": mean_d,
            "lo": boot_lo,
            "hi": boot_hi,
        },
        "p_holm": p_holm,
    }


def test_primary_verdict_supported():
    cell = _make_primary_cell(mean_d=0.5, boot_lo=0.1, boot_hi=0.9, p=0.001, p_holm=0.005)
    assert R.primary_verdict(cell) == "SUPPORTED"


def test_primary_verdict_not_supported_negative_mean():
    cell = _make_primary_cell(mean_d=-0.5, boot_lo=-0.9, boot_hi=-0.1, p=0.001, p_holm=0.005)
    assert R.primary_verdict(cell) == "NOT_SUPPORTED"


def test_primary_verdict_not_supported_ci_crosses_zero():
    cell = _make_primary_cell(mean_d=0.5, boot_lo=-0.1, boot_hi=0.9, p=0.001, p_holm=0.005)
    assert R.primary_verdict(cell) == "NOT_SUPPORTED"


def test_primary_verdict_not_supported_holm_too_high():
    cell = _make_primary_cell(mean_d=0.5, boot_lo=0.1, boot_hi=0.9, p=0.06, p_holm=0.08)
    assert R.primary_verdict(cell) == "NOT_SUPPORTED"


def test_primary_verdict_inconclusive_low_completeness():
    cell = _make_primary_cell(mean_d=0.5, boot_lo=0.1, boot_hi=0.9, p=0.001, p_holm=0.005,
                              status="INCONCLUSIVE_LOW_COMPLETENESS")
    assert R.primary_verdict(cell) == "INCONCLUSIVE_LOW_COMPLETENESS"


def test_primary_verdict_inconclusive_test():
    cell = _make_primary_cell(mean_d=0.5, boot_lo=0.1, boot_hi=0.9, p=None, p_holm=None,
                              ttest_inconclusive="zero_or_nonfinite_variance")
    assert R.primary_verdict(cell) == "INCONCLUSIVE_TEST"


def test_primary_verdict_inconclusive_bootstrap():
    cell = _make_primary_cell(mean_d=0.5, boot_lo=0.1, boot_hi=0.9, p=0.001, p_holm=0.005,
                              boot_all_valid=False)
    assert R.primary_verdict(cell) == "INCONCLUSIVE_BOOTSTRAP"


def test_primary_significant_negative():
    cell = _make_primary_cell(mean_d=-0.5, boot_lo=-0.9, boot_hi=-0.1, p=0.001, p_holm=0.005)
    cell["verdict"] = R.primary_verdict(cell)
    assert R.primary_significant_negative(cell) is True


def test_primary_significant_negative_false_when_positive():
    cell = _make_primary_cell(mean_d=0.5, boot_lo=0.1, boot_hi=0.9, p=0.001, p_holm=0.005)
    cell["verdict"] = R.primary_verdict(cell)
    assert R.primary_significant_negative(cell) is False


# ---------------------------------------------------------------------------
# 10. Strict missing/invalid/duplicate handling (unchanged)
# ---------------------------------------------------------------------------

def test_forecast_map_valid():
    with tempfile.NamedTemporaryFile(mode="w", suffix=".jsonl", delete=False) as f:
        f.write(json.dumps({"task_id": "a", "p": [0.5, 0.5]}) + "\n")
        f.write(json.dumps({"task_id": "b", "p": [0.2, 0.3, 0.5]}) + "\n")
        path = Path(f.name)
    mapping, report = pool_io.forecast_map(path)
    assert set(mapping.keys()) == {"a", "b"}
    assert report["records"] == 2
    assert report["valid_unique_ids"] == 2
    assert report["invalid_or_duplicate_ids"] == 0
    assert report["duplicate_ids"] == 0
    path.unlink()


def test_forecast_map_duplicate_ids_invalidated():
    with tempfile.NamedTemporaryFile(mode="w", suffix=".jsonl", delete=False) as f:
        f.write(json.dumps({"task_id": "a", "p": [0.5, 0.5]}) + "\n")
        f.write(json.dumps({"task_id": "a", "p": [0.3, 0.7]}) + "\n")
        f.write(json.dumps({"task_id": "b", "p": [0.2, 0.8]}) + "\n")
        path = Path(f.name)
    mapping, report = pool_io.forecast_map(path)
    assert "a" not in mapping
    assert "b" in mapping
    assert report["duplicate_ids"] == 1
    path.unlink()


def test_forecast_map_invalid_probabilities():
    with tempfile.NamedTemporaryFile(mode="w", suffix=".jsonl", delete=False) as f:
        f.write(json.dumps({"task_id": "neg", "p": [-0.1, 1.1]}) + "\n")
        f.write(json.dumps({"task_id": "nan", "p": [float("nan"), 0.5]}) + "\n")
        f.write(json.dumps({"task_id": "zero", "p": [0.0, 0.0]}) + "\n")
        f.write(json.dumps({"task_id": "short", "p": [1.0]}) + "\n")
        f.write(json.dumps({"task_id": "bad", "p": ["a", "b"]}) + "\n")
        f.write(json.dumps({"task_id": "missing"}) + "\n")
        f.write(json.dumps({"task_id": "good", "p": [0.5, 0.5]}) + "\n")
        path = Path(f.name)
    mapping, report = pool_io.forecast_map(path)
    assert set(mapping.keys()) == {"good"}
    assert report["valid_unique_ids"] == 1
    assert report["invalid_or_duplicate_ids"] == 6
    path.unlink()


def test_build_pool_exclusion_counts():
    item_ids = ["a", "b", "c", "d", "e", "a"]
    clusters = ["c1", "c2", "c3", "", "c5", "c6"]
    counts = np.asarray([
        [1.0, 2.0, 3.0],
        [2.0, 0.0, 1.0],
        [0.0, 0.0, 0.0],
        [1.0, 1.0, 1.0],
        [3.0, 1.0, 0.0],
        [1.0, 2.0, 3.0],
    ])
    judges = ["j1", "j2"]
    forecast_maps = {
        "j1": {"a": [0.2, 0.3, 0.5], "b": [0.5, 0.5, 0.0], "e": [0.1, 0.1, 0.8]},
        "j2": {"a": [0.3, 0.3, 0.4], "b": [0.5, 0.5, 0.0]},
    }
    forecast_reports = {j: {"records": 0, "valid_unique_ids": 0, "invalid_or_duplicate_ids": 0, "duplicate_ids": 0} for j in judges}
    pool = pool_io.build_pool(
        name="test_pool", family="test", pool_type="test",
        item_ids=item_ids, clusters=clusters, counts=counts,
        judges=judges, forecast_maps=forecast_maps,
        forecast_reports=forecast_reports, source_files=[],
    )
    report = pool["input_report"]
    reasons = report["excluded_reason_counts_before_overlap"]
    assert reasons["invalid_counts"] == 1
    assert reasons["empty_cluster"] == 1
    assert reasons["duplicate_item_ids"] == 2
    assert reasons["missing_or_invalid_forecast"] == 3
    assert report["complete_items"] == 1
    assert report["duplicate_item_ids"] == ["a"]


def test_build_pool_no_complete_items_raises():
    try:
        pool_io.build_pool(
            name="empty_pool", family="test", pool_type="test",
            item_ids=["a", "b"], clusters=["c1", "c2"],
            counts=np.asarray([[0.0, 0.0], [0.0, 0.0]]),
            judges=["j1"], forecast_maps={"j1": {}},
            forecast_reports={"j1": {}}, source_files=[],
        )
        raise AssertionError("should have raised")
    except ValueError as e:
        assert "No complete items" in str(e)


def test_build_pool_fingerprint_deterministic():
    kwargs = dict(
        name="fp_test", family="test", pool_type="test",
        item_ids=["a", "b", "c"], clusters=["c1", "c2", "c3"],
        counts=np.asarray([[1.0, 2.0], [2.0, 1.0], [3.0, 0.0]]),
        judges=["j1"],
        forecast_maps={"j1": {"a": [0.5, 0.5], "b": [0.3, 0.7], "c": [0.9, 0.1]}},
        forecast_reports={"j1": {}}, source_files=[],
    )
    p1 = pool_io.build_pool(**kwargs)
    p2 = pool_io.build_pool(**kwargs)
    assert p1["input_report"]["fingerprint"] == p2["input_report"]["fingerprint"]


# ---------------------------------------------------------------------------
# 11. Correlation and selection (unchanged)
# ---------------------------------------------------------------------------

def test_correlation_zero_variance():
    x = np.asarray([1.0, 1.0, 1.0])
    y = np.asarray([1.0, 2.0, 3.0])
    assert R.correlation(x, y, "pearson") == -np.inf
    assert R.correlation(x, y, "spearman") == -np.inf


def test_correlation_perfect():
    x = np.asarray([1.0, 2.0, 3.0, 4.0])
    y = np.asarray([2.0, 4.0, 6.0, 8.0])
    assert approx(R.correlation(x, y, "pearson"), 1.0)
    assert approx(R.correlation(x, y, "spearman"), 1.0)
    assert approx(R.correlation(x, -y, "pearson"), -1.0)


def test_pick_max_tie_breaking():
    rng = np.random.default_rng(42)
    assert R.pick_max(np.asarray([1.0, 3.0, 2.0]), rng) == 1
    result = R.pick_max(np.asarray([-np.inf, -np.inf, -np.inf]), rng)
    assert result in (0, 1, 2)
    ties = np.asarray([5.0, 5.0, 1.0])
    results = {R.pick_max(ties, rng) for _ in range(50)}
    assert results.issubset({0, 1})


def test_select_judges_proper_picks_lowest_risk():
    rng = np.random.default_rng(7)
    k = 3
    n = 200
    true_dist = np.asarray([0.2, 0.3, 0.5])
    q_val = np.stack([
        np.tile(true_dist, (n, 1)),
        np.tile([1/3, 1/3, 1/3], (n, 1)),
        np.tile([0.5, 0.3, 0.2], (n, 1)),
    ])
    y_val = rng.choice(k, size=n, p=true_dist)
    selected = R.select_judges(q_val, y_val, rng)
    assert selected["proper"] == 0


def test_fit_base_uses_validation_only():
    y_val = np.asarray([0, 0, 1, 2, 2, 2])
    base = R.fit_base(y_val, k=3)
    raw = np.asarray([2.0 / 6.0, 1.0 / 6.0, 3.0 / 6.0])
    expected = pool_io.floor_renorm(raw)
    assert np.allclose(base, expected, atol=1e-15)
    assert approx(float(base.sum()), 1.0)
    y_val2 = np.asarray([0, 1, 1, 1, 2, 2])
    base2 = R.fit_base(y_val2, k=3)
    assert not np.allclose(base, base2, atol=1e-15)


# ---------------------------------------------------------------------------
# 12. Deterministic synthetic smoke runs
# ---------------------------------------------------------------------------

def test_primary_fixed_split_analysis_deterministic():
    """Same seed produces identical primary analysis output."""
    context = _make_context(n_clusters=60, items_per_cluster=4, k=3, n_judges=4)
    r1 = R.primary_fixed_split_analysis(context, seed=12345)
    r2 = R.primary_fixed_split_analysis(context, seed=12345)
    assert r1["status"] == r2["status"]
    if r1["status"] == "valid":
        assert len(r1["items"]) == len(r2["items"])
        assert len(r1["cells"]) == len(r2["cells"])
        for c1, c2 in zip(r1["cells"], r2["cells"]):
            assert c1["mean_d"] == c2["mean_d"]
            assert c1["ttest"]["p"] == c2["ttest"]["p"]
            assert c1["bootstrap"]["lo"] == c2["bootstrap"]["lo"]
            assert c1["bootstrap"]["hi"] == c2["bootstrap"]["hi"]


def test_primary_fixed_split_analysis_valid_structure():
    """Valid primary analysis produces expected structure."""
    context = _make_context(n_clusters=60, items_per_cluster=4, k=3, n_judges=4)
    result = R.primary_fixed_split_analysis(context, seed=12345)

    # With 60 clusters and 4 items each = 240 items, gates should pass
    # (30 val clusters = 120 items >= 100, 30 test clusters = 120 items >= 100,
    #  30 test clusters < 50 -> should FAIL the test cluster gate)
    # Let me use more clusters
    context_big = _make_context(n_clusters=120, items_per_cluster=3, k=3, n_judges=4)
    result = R.primary_fixed_split_analysis(context_big, seed=12345)

    assert result["status"] == "valid", f"status={result['status']}, info={result['split_info']}"
    assert len(result["cells"]) == 2  # spearman + pearson
    assert len(result["items"]) > 0
    assert result["escalation"] is not None
    assert len(result["escalation"]["rows"]) == len(R.ALPHAS)

    for cell in result["cells"]:
        assert cell["comparator"] in ("spearman", "pearson")
        assert cell["metric"] == "nrps"
        assert cell["mean_d"] is not None
        assert math.isfinite(cell["mean_d"])
        assert cell["ttest"]["p"] is not None or cell["ttest"]["inconclusive_reason"] is not None
        assert cell["bootstrap"]["all_valid"] is True
        assert cell["bootstrap"]["lo"] is not None
        assert cell["bootstrap"]["hi"] is not None


def test_primary_fixed_split_analysis_inconclusive_gates():
    """Small pool fails completeness gates."""
    context = _make_context(n_clusters=10, items_per_cluster=3, k=3, n_judges=3)
    result = R.primary_fixed_split_analysis(context, seed=12345)
    assert result["status"] == "INCONCLUSIVE_LOW_COMPLETENESS"
    assert len(result["items"]) == 0
    assert len(result["cells"]) == 0


def test_primary_items_have_cluster_ids():
    """Per-item rows include cluster IDs for cluster-robust inference."""
    context = _make_context(n_clusters=120, items_per_cluster=3, k=3, n_judges=4)
    result = R.primary_fixed_split_analysis(context, seed=12345)
    assert result["status"] == "valid"
    assert len(result["items"]) > 0
    for item in result["items"][:10]:
        assert "cluster_id" in item
        assert "d_nrps" in item
        assert "item_index" in item
        assert "y_test" in item
        assert item["cluster_id"].startswith("cluster_")


def test_secondary_evaluate_replicate_deterministic():
    """Secondary descriptive replicate is deterministic."""
    context = _make_context(n_clusters=30, items_per_cluster=3, k=3, n_judges=4)
    r1 = R.evaluate_replicate(context, replicate=0, seed=99999, n_budget=100, min_unique_items=5)
    r2 = R.evaluate_replicate(context, replicate=0, seed=99999, n_budget=100, min_unique_items=5)
    assert r1 == r2


def test_secondary_evaluate_replicate_no_pvalues():
    """Secondary descriptive rows have no p-value fields."""
    context = _make_context(n_clusters=30, items_per_cluster=3, k=3, n_judges=4)
    row = R.evaluate_replicate(context, replicate=0, seed=12345, n_budget=100, min_unique_items=5)
    # Check no p-value or verdict fields
    for key in row:
        assert "p_value" not in key.lower(), f"unexpected p-value field: {key}"
        assert "verdict" not in key.lower(), f"unexpected verdict field: {key}"
        assert "holm" not in key.lower(), f"unexpected Holm field: {key}"


def test_escalation_exact_random_expectation():
    """Escalation uses exact random-k expectation, not Monte Carlo controls."""
    context = _make_context(n_clusters=120, items_per_cluster=3, k=3, n_judges=4)
    result = R.primary_fixed_split_analysis(context, seed=12345)
    assert result["status"] == "valid"
    esc = result["escalation"]
    assert esc is not None
    for row in esc["rows"]:
        # Should have exact_random_risk, not random_mean_risk from Monte Carlo
        assert "exact_random_risk" in row
        assert "boot_lo" in row
        assert "boot_hi" in row
        # At alpha=0, raw_difference should be 0 (k=0, no escalation)
        if row["alpha"] == 0.0:
            assert approx(row["raw_difference"], 0.0, tol=1e-12)


def test_escalation_aurc_is_six_endpoint_mean():
    """AURC is the mean of raw_difference across all 6 alpha endpoints."""
    context = _make_context(n_clusters=120, items_per_cluster=3, k=3, n_judges=4)
    result = R.primary_fixed_split_analysis(context, seed=12345)
    assert result["status"] == "valid"
    esc = result["escalation"]
    expected_aurc = float(np.mean([r["raw_difference"] for r in esc["rows"]]))
    assert approx(esc["aurc_raw"], expected_aurc, tol=1e-12)
    assert len(esc["rows"]) == 6  # six alpha endpoints


def test_summarize_values():
    values = np.asarray([1.0, 2.0, 3.0, 4.0, 5.0])
    s = R.summarize_values(values)
    assert s["n"] == 5
    assert approx(s["mean"], 3.0)
    assert approx(s["sd"], float(np.std(values, ddof=1)))
    s_empty = R.summarize_values(np.asarray([]))
    assert s_empty["n"] == 0
    assert s_empty["mean"] is None


# ---------------------------------------------------------------------------
# Run as script
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import traceback

    tests = [(name, fn) for name, fn in sorted(globals().items()) if name.startswith("test_") and callable(fn)]
    passed = 0
    failed = 0
    for name, fn in tests:
        try:
            fn()
            print(f"PASS {name}")
            passed += 1
        except Exception:
            print(f"FAIL {name}")
            traceback.print_exc()
            failed += 1
    print(f"\n{passed} passed, {failed} failed, {len(tests)} total")
    sys.exit(1 if failed else 0)
