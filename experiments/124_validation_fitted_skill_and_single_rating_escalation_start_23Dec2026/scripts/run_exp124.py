#!/usr/bin/env python3
"""Preregistered Experiment 124 analysis; run only after REGISTRATION.json is committed.

Design (23 Dec 2026, revised after parent review):

PRIMARY CONFIRMATORY (per pool, fixed split):
  - One deterministic random permutation of ALL unique clusters, half to validation,
    half to test, cluster-disjoint. No bootstrap multiplicities.
  - Gates: >=100 unique validation items, >=100 unique test items, >=50 test clusters.
  - n=100 validation items sampled without replacement; one actual frozen vote per item.
  - Judge selection (proper/Spearman/Pearson) using validation only.
  - One actual frozen vote per test item, independent across items conditional on counts.
  - Per-item differences d_i = nRPS(corr-selected, y_i) - nRPS(proper-selected, y_i).
  - Uncertainty: 1,000 whole-cluster bootstrap draws on the FIXED test set (percentile 95% CI).
  - Paired test: two-sided cluster-robust t test (CR1 variance, df=G-1).
  - Holm across 14 pool-by-comparator cells. No sign test over outer replicates.

SECONDARY DESCRIPTIVE (per pool):
  - Existing 1,000 full bootstrap/re-split/re-selection runs, reported as stability
    analysis only. No p-values, no Holm, no verdicts. These reuse the same corpora
    and are NOT independent confirmatory draws.

ESCALATION (on fixed split, SECONDARY DESCRIPTIVE):
  - Uncertainty-ranked vs exact random-k-subset expectation.
  - 1,000 whole-cluster bootstrap intervals recomputing the ranking.
  - One actual frozen vote as one-hot escalation forecast; independent actual frozen
    vote for scoring. No Holm verdicts. AURC = six-endpoint descriptive mean.

ACTUAL FROZEN VOTE EQUIVALENCE:
  sample_ratings(H) draws Y ~ Categorical(H) via inverse-CDF. For an item with frozen
  count vector c, H = c/sum(c), so P(Y=r) = c_r/sum(c). This is mathematically
  identical to uniformly selecting one of the sum(c) actual frozen votes and recording
  its category. The sampled rating IS one of the item's actual frozen votes, not a
  synthetic new human rating. See PROTOCOL.md section 3.5 for the proof and
  tests/test_exp124.py::test_actual_vote_equivalence for the numerical check.
"""
from __future__ import annotations

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import argparse
import csv
import json
import math
import platform
import shlex
import subprocess
import sys
import zlib
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import scipy
from scipy.stats import rankdata, t as student_t

EXP124_DIR = Path(__file__).resolve().parents[1]
REPO = EXP124_DIR.parents[1]
sys.path.insert(0, str(EXP124_DIR / "scripts"))
import pool_io

ALPHAS = (0.0, 0.10, 0.20, 0.30, 0.40, 0.50)
COMPARATORS = ("spearman", "pearson")
METRICS = ("nrps", "ce", "tvd")

# Primary confirmatory constants
PRIMARY_N_VAL_ITEMS = 100
PRIMARY_MIN_VAL_ITEMS = 100
PRIMARY_MIN_TEST_ITEMS = 100
PRIMARY_MIN_TEST_CLUSTERS = 50
PRIMARY_N_BOOTSTRAP = 1000

# Secondary descriptive constants (existing bootstrap runs)
SECONDARY_N_REPLICATES = 1000

# Primary items CSV fields
PRIMARY_ITEM_FIELDS = [
    "pool", "comparator", "item_index", "cluster_id",
    "y_test", "d_nrps", "d_ce", "d_tvd",
    "nrps_proper", "nrps_comparator",
    "ce_proper", "ce_comparator",
    "tvd_proper", "tvd_comparator",
]

# Secondary descriptive row fields (existing bootstrap)
ROW_FIELDS = [
    "pool", "replicate", "status", "invalid_reason",
    "n_val_use", "n_val_unique", "n_test_weighted", "n_test_unique", "n_val_clusters", "n_test_clusters",
    "j_proper", "j_spearman", "j_pearson", "base_nrps", "base_ce", "base_tvd",
    *[f"{metric}_{selector}" for metric in METRICS for selector in ("proper", "spearman", "pearson")],
    *[
        f"{metric}_{scale}_{comparator}_minus_proper"
        for metric in METRICS
        for scale in ("raw", "skill")
        for comparator in COMPARATORS
    ],
]

# Escalation fields (fixed split, secondary descriptive)
ESC_FIELDS = [
    "pool", "alpha", "k", "base_nrps", "uncertainty_risk",
    "exact_random_risk", "raw_difference", "skill_difference",
    "boot_lo", "boot_hi",
]


# ---------------------------------------------------------------------------
# Metrics (unchanged from original scaffolding)
# ---------------------------------------------------------------------------

def sample_rps(q: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Normalized ranked probability score for independent single ratings."""
    k = q.shape[-1]
    one_hot = np.eye(k, dtype=np.float64)[y]
    f = np.cumsum(q, axis=-1)[..., :-1]
    g = np.cumsum(one_hot, axis=-1)[..., :-1]
    return np.mean((f - g) ** 2, axis=-1)


def sample_ce(q: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Natural-log cross-entropy for independent single ratings."""
    k = q.shape[-1]
    one_hot = np.eye(k, dtype=np.float64)[y]
    probability = np.sum(q * one_hot, axis=-1)
    return -np.log(np.clip(probability, 1e-12, 1.0))


def expected_tvd(q: np.ndarray, h: np.ndarray) -> np.ndarray:
    """Total variation distance to the empirical item rating distribution.

    This is a sparse empirical-distribution diagnostic, not a per-sample proper loss.
    """
    return 0.5 * np.sum(np.abs(q - h), axis=-1)


def self_uncertainty(q: np.ndarray) -> np.ndarray:
    """Bayes self-expected normalized RPS under the forecast itself."""
    f = np.cumsum(q, axis=-1)[..., :-1]
    return np.mean(f * (1.0 - f), axis=-1)


def sample_ratings(h: np.ndarray, indices: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Draw one actual frozen vote per indexed item via inverse-CDF sampling.

    EQUIVALENCE TO UNIFORM FROZEN-VOTE SELECTION:
    For an item with frozen count vector c (shape K,), H = c/sum(c). The inverse-CDF
    draw Y = min{r : U <= cumsum(H)_r} with U ~ Uniform(0,1) satisfies
    P(Y = r) = H_r = c_r / sum(c). This is exactly the probability of selecting
    category r when one of the sum(c) actual frozen votes is chosen uniformly at
    random (there are c_r votes of category r). The draw therefore returns one of
    the item's actual frozen votes, not a synthetic new rating.
    """
    cumulative = np.cumsum(h[indices], axis=-1)
    uniforms = rng.random(len(indices))
    ratings = np.sum(uniforms[:, None] > cumulative, axis=1)
    return np.clip(ratings, 0, h.shape[-1] - 1).astype(np.int64)


def fit_base(y_val: np.ndarray, k: int) -> np.ndarray:
    """Fit the base forecast using validation ratings only."""
    counts = np.bincount(y_val, minlength=k).astype(np.float64)
    return pool_io.floor_renorm(counts / float(len(y_val)))


def correlation(x: np.ndarray, y: np.ndarray, method: str) -> float:
    if np.std(x) < 1e-12 or np.std(y) < 1e-12:
        return -np.inf
    if method == "spearman":
        x = rankdata(x)
        y = rankdata(y)
    return float(np.corrcoef(x, y)[0, 1])


def pick_max(values: np.ndarray, rng: np.random.Generator) -> int:
    maximum = np.max(values)
    if not np.isfinite(maximum):
        return int(rng.integers(len(values)))
    candidates = np.where(values >= maximum - 1e-12)[0]
    return int(rng.choice(candidates))


def select_judges(q_val: np.ndarray, y_val: np.ndarray, rng: np.random.Generator) -> dict[str, int]:
    k = q_val.shape[-1]
    values = np.arange(k, dtype=np.float64)
    means = np.einsum("jnk,k->jn", q_val, values)
    proper_risks = np.asarray([float(np.mean(sample_rps(q_val[j], y_val))) for j in range(len(q_val))])
    scores = {
        method: np.asarray([correlation(means[j], y_val.astype(np.float64), method) for j in range(len(q_val))])
        for method in COMPARATORS
    }
    return {
        "proper": pick_max(-proper_risks, rng),
        "spearman": pick_max(scores["spearman"], rng),
        "pearson": pick_max(scores["pearson"], rng),
    }


def prepare_pool(pool: dict) -> dict:
    clusters = np.asarray(pool["clusters"], dtype=object)
    unique_clusters = sorted(set(clusters.tolist()))
    cluster_to_indices = defaultdict(list)
    for index, cluster in enumerate(clusters.tolist()):
        cluster_to_indices[cluster].append(index)
    return {
        "name": pool["name"],
        "Q": pool["Q"],
        "H": pool["H"],
        "C": pool["C"],
        "K": pool["K"],
        "clusters": clusters,
        "unique_clusters": unique_clusters,
        "cluster_to_indices": cluster_to_indices,
        "input_report": pool["input_report"],
    }


# ---------------------------------------------------------------------------
# PRIMARY CONFIRMATORY: fixed split, cluster-robust inference
# ---------------------------------------------------------------------------

def fixed_split(
    context: dict,
    rng: np.random.Generator,
    min_val_items: int = PRIMARY_MIN_VAL_ITEMS,
    min_test_items: int = PRIMARY_MIN_TEST_ITEMS,
    min_test_clusters: int = PRIMARY_MIN_TEST_CLUSTERS,
) -> tuple[np.ndarray | None, np.ndarray | None, dict]:
    """One deterministic random permutation of ALL unique clusters, half/half.

    Cluster-disjoint: no cluster appears in both validation and test.
    No bootstrap multiplicities: each item appears at most once per split.
    Returns (val_indices, test_indices, info). If gates fail, returns (None, None, info)
    with info["status"] = "INCONCLUSIVE_LOW_COMPLETENESS".
    """
    unique_clusters = context["unique_clusters"]
    permutation = list(rng.permutation(unique_clusters))
    half = len(permutation) // 2
    val_clusters = permutation[:half]
    test_clusters = permutation[half:]

    val_indices = np.concatenate([
        np.asarray(context["cluster_to_indices"][c], dtype=np.int64) for c in val_clusters
    ]) if val_clusters else np.asarray([], dtype=np.int64)
    test_indices = np.concatenate([
        np.asarray(context["cluster_to_indices"][c], dtype=np.int64) for c in test_clusters
    ]) if test_clusters else np.asarray([], dtype=np.int64)

    n_val_unique = int(len(np.unique(val_indices)))
    n_test_unique = int(len(np.unique(test_indices)))
    n_test_clusters = len(test_clusters)
    n_val_clusters = len(val_clusters)

    info = {
        "n_val_unique": n_val_unique,
        "n_test_unique": n_test_unique,
        "n_val_clusters": n_val_clusters,
        "n_test_clusters": n_test_clusters,
        "min_val_items": min_val_items,
        "min_test_items": min_test_items,
        "min_test_clusters": min_test_clusters,
    }

    # Verify cluster-disjointness
    val_cluster_set = set(val_clusters)
    test_cluster_set = set(test_clusters)
    assert val_cluster_set.isdisjoint(test_cluster_set), "Fixed split must be cluster-disjoint"

    if n_val_unique < min_val_items:
        info["status"] = "INCONCLUSIVE_LOW_COMPLETENESS"
        info["gate_failed"] = f"n_val_unique={n_val_unique} < {min_val_items}"
        return None, None, info
    if n_test_unique < min_test_items:
        info["status"] = "INCONCLUSIVE_LOW_COMPLETENESS"
        info["gate_failed"] = f"n_test_unique={n_test_unique} < {min_test_items}"
        return None, None, info
    if n_test_clusters < min_test_clusters:
        info["status"] = "INCONCLUSIVE_LOW_COMPLETENESS"
        info["gate_failed"] = f"n_test_clusters={n_test_clusters} < {min_test_clusters}"
        return None, None, info

    info["status"] = "valid"
    return val_indices, test_indices, info


def cluster_robust_t_test(d_values: np.ndarray, cluster_ids: np.ndarray) -> dict:
    """Two-sided cluster-robust t test on item differences (CR1 variance).

    Formula (Cameron & Miller 2015, cluster-robust variance for the sample mean):
      N = number of items, G = number of clusters
      mean_d = mean(d_i)
      u_g = sum_{i in cluster g} (d_i - mean_d)
      var(mean_d) = [G/(G-1)] * sum_g u_g^2 / N^2
      t = mean_d / sqrt(var(mean_d)), df = G-1
      p = 2 * P(T_{df} >= |t|)

    The G/(G-1) factor is the CR1 finite-sample correction. This matches the
    standard sandwich estimator with cluster aggregation, as implemented in
    fixest (R), linearmodels (Python), and statsmodels cov_type='cluster'.

    Reference check: experiments/101 uses the same 2*stats.t.sf(|t|, df) pattern
    for the HKSJ adjusted meta-analytic test.

    Returns dict with keys: p, t, var, df, mean, n_items, n_clusters,
    inconclusive_reason (None if the test is valid).
    """
    d = np.asarray(d_values, dtype=np.float64)
    clusters = np.asarray(cluster_ids)
    N = len(d)
    unique_clusters = np.unique(clusters)
    G = len(unique_clusters)

    result = {
        "p": None, "t": None, "var": None, "df": None,
        "mean": None, "n_items": N, "n_clusters": G,
        "inconclusive_reason": None,
    }

    if N == 0:
        result["inconclusive_reason"] = "no_items"
        return result
    if G < 2:
        result["inconclusive_reason"] = "fewer_than_two_clusters"
        return result

    mean_d = float(np.mean(d))
    result["mean"] = mean_d
    result["df"] = G - 1

    # u_g = sum_{i in cluster g} (d_i - mean_d)
    u_sum_sq = 0.0
    for g in unique_clusters:
        mask = clusters == g
        u_g = float(np.sum(d[mask] - mean_d))
        u_sum_sq += u_g * u_g

    var = (G / (G - 1)) * u_sum_sq / (N * N)
    result["var"] = var

    if not math.isfinite(var) or var <= 1e-15:
        result["inconclusive_reason"] = "zero_or_nonfinite_variance"
        return result

    t_stat = mean_d / math.sqrt(var)
    p = float(2.0 * student_t.sf(abs(t_stat), G - 1))
    result["t"] = t_stat
    result["p"] = p
    return result


def cluster_bootstrap_ci(
    d_values: np.ndarray,
    cluster_ids: np.ndarray,
    n_draws: int,
    rng: np.random.Generator,
) -> dict:
    """1,000 item-cluster bootstrap draws on the FIXED test set.

    Resamples whole clusters with replacement (G draws from G unique clusters),
    preserving every item in a drawn cluster. Recomputes the item-weighted mean d
    for each draw. Returns percentile 95% CI. Selection and validation stay fixed.
    """
    d = np.asarray(d_values, dtype=np.float64)
    clusters = np.asarray(cluster_ids)
    unique_clusters = np.unique(clusters)
    G = len(unique_clusters)

    # Precompute item indices per cluster
    cluster_to_item_indices = {}
    for g in unique_clusters:
        cluster_to_item_indices[g] = np.flatnonzero(clusters == g)

    means = np.empty(n_draws, dtype=np.float64)
    for b in range(n_draws):
        drawn = rng.choice(unique_clusters, size=G, replace=True)
        indices = np.concatenate([cluster_to_item_indices[g] for g in drawn])
        means[b] = float(np.mean(d[indices]))

    all_valid = bool(np.all(np.isfinite(means)))
    return {
        "n_draws": n_draws,
        "all_valid": all_valid,
        "mean": float(np.mean(means)) if all_valid else None,
        "lo": float(np.percentile(means, 2.5)) if all_valid else None,
        "hi": float(np.percentile(means, 97.5)) if all_valid else None,
    }


def primary_fixed_split_analysis(context: dict, seed: int) -> dict:
    """Primary confirmatory analysis for one pool on a fixed cluster-disjoint split.

    Returns a dict with:
      status: "valid" or "INCONCLUSIVE_LOW_COMPLETENESS"
      split_info: gates and split sizes
      items: list of per-item dicts for primary_items.csv
      cells: list of per-comparator cell dicts with mean, CI, t-test, verdict inputs
      escalation: escalation results on the fixed test set
    """
    pool_seed = seed + (zlib.crc32(context["name"].encode("utf-8")) % 100000)
    rng = np.random.default_rng(pool_seed)

    val_indices, test_indices, split_info = fixed_split(context, rng)
    if val_indices is None:
        return {
            "name": context["name"],
            "status": "INCONCLUSIVE_LOW_COMPLETENESS",
            "split_info": split_info,
            "items": [],
            "cells": [],
            "escalation": None,
            "input_report": context["input_report"],
        }

    k = context["K"]
    h = context["H"]
    q = context["Q"]
    clusters = context["clusters"]

    # Sample n=100 validation items without replacement; one actual frozen vote each
    n_val_use = min(PRIMARY_N_VAL_ITEMS, len(val_indices))
    val_chosen = rng.choice(val_indices, size=n_val_use, replace=False)
    y_val = sample_ratings(h, val_chosen, rng)

    # Select judges using validation only
    selected = select_judges(q[:, val_chosen, :], y_val, rng)
    base = fit_base(y_val, k)

    # Draw one actual frozen vote per test item, independent across items
    y_test = sample_ratings(h, test_indices, rng)

    # Independent actual frozen vote for escalation scoring
    y_escalation = sample_ratings(h, test_indices, rng)

    # Base risks on test
    base_rows = np.broadcast_to(base, (len(test_indices), k))
    h_test = h[test_indices]
    base_risks = {
        "nrps": float(np.mean(sample_rps(base_rows, y_test))),
        "ce": float(np.mean(sample_ce(base_rows, y_test))),
        "tvd": float(np.mean(expected_tvd(base_rows, h_test))),
    }

    # Per-item risks for each selected judge
    proper_idx = selected["proper"]
    item_rows = []
    cells = []

    for comparator in COMPARATORS:
        comp_idx = selected[comparator]
        d_by_metric = {}
        for metric in METRICS:
            if metric == "nrps":
                r_proper = sample_rps(q[proper_idx, test_indices, :], y_test)
                r_comp = sample_rps(q[comp_idx, test_indices, :], y_test)
            elif metric == "ce":
                r_proper = sample_ce(q[proper_idx, test_indices, :], y_test)
                r_comp = sample_ce(q[comp_idx, test_indices, :], y_test)
            else:  # tvd
                r_proper = expected_tvd(q[proper_idx, test_indices, :], h_test)
                r_comp = expected_tvd(q[comp_idx, test_indices, :], h_test)
            d_by_metric[metric] = (r_comp - r_proper, r_proper, r_comp)

        # Primary endpoint: nRPS per-item differences
        d_nrps, r_proper_nrps, r_comp_nrps = d_by_metric["nrps"]
        d_ce, r_proper_ce, r_comp_ce = d_by_metric["ce"]
        d_tvd, r_proper_tvd, r_comp_tvd = d_by_metric["tvd"]

        test_clusters = clusters[test_indices]

        # Build per-item rows
        for i, item_idx in enumerate(test_indices):
            item_rows.append({
                "pool": context["name"],
                "comparator": comparator,
                "item_index": int(item_idx),
                "cluster_id": str(test_clusters[i]),
                "y_test": int(y_test[i]),
                "d_nrps": float(d_nrps[i]),
                "d_ce": float(d_ce[i]),
                "d_tvd": float(d_tvd[i]),
                "nrps_proper": float(r_proper_nrps[i]),
                "nrps_comparator": float(r_comp_nrps[i]),
                "ce_proper": float(r_proper_ce[i]),
                "ce_comparator": float(r_comp_ce[i]),
                "tvd_proper": float(r_proper_tvd[i]),
                "tvd_comparator": float(r_comp_tvd[i]),
            })

        # Cluster-robust t test on nRPS differences (primary)
        ttest = cluster_robust_t_test(d_nrps, test_clusters)

        # Cluster bootstrap CI on nRPS differences (fixed test set)
        boot_rng = np.random.default_rng(pool_seed + 777 + hash(comparator) % 1000)
        boot = cluster_bootstrap_ci(d_nrps, test_clusters, PRIMARY_N_BOOTSTRAP, boot_rng)

        mean_d = float(np.mean(d_nrps))
        cells.append({
            "pool": context["name"],
            "comparator": comparator,
            "metric": "nrps",
            "n_items": len(d_nrps),
            "n_clusters": len(np.unique(test_clusters)),
            "mean_d": mean_d,
            "ttest": ttest,
            "bootstrap": boot,
            "base_nrps": base_risks["nrps"],
            "skill_points": 100.0 * mean_d / base_risks["nrps"] if base_risks["nrps"] > 1e-12 else None,
            # Secondary descriptive metrics (no inference)
            "ce_mean_d": float(np.mean(d_ce)),
            "tvd_mean_d": float(np.mean(d_tvd)),
        })

    # Escalation on the fixed test set (secondary descriptive)
    escalation = _fixed_split_escalation(
        context, q, h, proper_idx, test_indices, y_test, y_escalation,
        base_risks["nrps"], pool_seed,
    )

    return {
        "name": context["name"],
        "status": "valid",
        "split_info": split_info,
        "items": item_rows,
        "cells": cells,
        "escalation": escalation,
        "selected": selected,
        "base_risks": base_risks,
        "n_val_use": int(n_val_use),
        "input_report": context["input_report"],
    }


def _fixed_split_escalation(
    context: dict,
    q: np.ndarray,
    h: np.ndarray,
    proper_idx: int,
    test_indices: np.ndarray,
    y_test: np.ndarray,
    y_escalation: np.ndarray,
    base_nrps: float,
    pool_seed: int,
) -> dict:
    """Escalation on the fixed test set: secondary descriptive only.

    Uses the exact random-k-subset expectation (not Monte Carlo controls):
      E[random-k mean risk] = (sum(judge_risks) + (k/m)*sum(delta)) / m
    1,000 whole-cluster bootstrap intervals recompute the ranking.
    """
    k_categories = context["K"]
    clusters = context["clusters"]
    test_clusters = clusters[test_indices]
    m = len(test_indices)

    judge_item_risks = sample_rps(q[proper_idx, test_indices, :], y_test)
    escalation_forecasts = np.eye(k_categories, dtype=np.float64)[y_escalation]
    escalation_item_risks = sample_rps(escalation_forecasts, y_test)
    delta = escalation_item_risks - judge_item_risks
    uncertainty = self_uncertainty(q[proper_idx, test_indices, :])

    total_judge = float(np.sum(judge_item_risks))
    total_delta = float(np.sum(delta))

    # Uncertainty ranking (fixed on original test set)
    tie_break = np.random.default_rng(pool_seed + 999).random(m)
    order = np.lexsort((tie_break, -uncertainty))
    cumulative = np.concatenate(([0.0], np.cumsum(delta[order])))

    # Cluster bootstrap for escalation CIs
    unique_test_clusters = np.unique(test_clusters)
    G = len(unique_test_clusters)
    cluster_to_item_indices = {}
    for g in unique_test_clusters:
        cluster_to_item_indices[g] = np.flatnonzero(test_clusters == g)

    boot_rng = np.random.default_rng(pool_seed + 1234)
    n_boot = PRIMARY_N_BOOTSTRAP

    # Pre-generate bootstrap cluster draws (same draws for all alphas)
    boot_draws = [boot_rng.choice(unique_test_clusters, size=G, replace=True) for _ in range(n_boot)]

    rows = []
    for alpha in ALPHAS:
        k_esc = int(math.floor(alpha * m))

        # Uncertainty-ranked risk on original test set
        uncertainty_risk = (total_judge + float(cumulative[k_esc])) / float(m)

        # Exact random-k-subset expectation:
        # E[random total] = total_judge + (k/m) * total_delta
        # E[random mean] = (total_judge + (k/m)*total_delta) / m
        exact_random_risk = (total_judge + (k_esc / m) * total_delta) / float(m)

        raw_diff = exact_random_risk - uncertainty_risk

        # Cluster bootstrap: recompute ranking and risks on each bootstrap draw
        boot_raw_diffs = np.empty(n_boot, dtype=np.float64)
        for b, drawn in enumerate(boot_draws):
            indices = np.concatenate([cluster_to_item_indices[g] for g in drawn])
            m_b = len(indices)
            delta_b = delta[indices]
            uncertainty_b = uncertainty[indices]
            judge_b = judge_item_risks[indices]
            total_judge_b = float(np.sum(judge_b))
            total_delta_b = float(np.sum(delta_b))
            # Recompute ranking on bootstrap sample
            tie_b = boot_rng.random(m_b)
            order_b = np.lexsort((tie_b, -uncertainty_b))
            cum_b = np.concatenate(([0.0], np.cumsum(delta_b[order_b])))
            k_b = int(math.floor(alpha * m_b))
            unc_risk_b = (total_judge_b + float(cum_b[k_b])) / float(m_b)
            exact_rand_b = (total_judge_b + (k_b / m_b) * total_delta_b) / float(m_b)
            boot_raw_diffs[b] = exact_rand_b - unc_risk_b

        boot_lo = float(np.percentile(boot_raw_diffs, 2.5))
        boot_hi = float(np.percentile(boot_raw_diffs, 97.5))

        rows.append({
            "pool": context["name"],
            "alpha": float(alpha),
            "k": k_esc,
            "base_nrps": base_nrps,
            "uncertainty_risk": uncertainty_risk,
            "exact_random_risk": exact_random_risk,
            "raw_difference": raw_diff,
            "skill_difference": 100.0 * raw_diff / base_nrps if base_nrps > 1e-12 else None,
            "boot_lo": boot_lo,
            "boot_hi": boot_hi,
        })

    aurc_raw = float(np.mean([r["raw_difference"] for r in rows]))
    aurc_skill = float(np.mean([r["skill_difference"] for r in rows if r["skill_difference"] is not None]))

    return {
        "rows": rows,
        "aurc_raw": aurc_raw,
        "aurc_skill": aurc_skill,
        "n_test_items": m,
        "n_test_clusters": G,
    }


# ---------------------------------------------------------------------------
# SECONDARY DESCRIPTIVE: existing bootstrap/re-split/re-selection (demoted)
# ---------------------------------------------------------------------------

def expand_clusters(selected: list, multiplicities: Counter, cluster_to_indices: dict) -> np.ndarray:
    if not selected:
        return np.asarray([], dtype=np.int64)
    return np.concatenate([
        np.repeat(cluster_to_indices[cluster], multiplicities[cluster])
        for cluster in selected
    ]).astype(np.int64)


def draw_split(context: dict, rng: np.random.Generator, min_unique_items: int) -> tuple[np.ndarray, np.ndarray, dict]:
    """SECONDARY DESCRIPTIVE only: bootstrap resample with re-split per replicate.

    These are NOT independent confirmatory draws. They reuse the same corpora.
    Reported as stability analysis only: no p-values, no Holm, no verdicts.
    """
    unique_clusters = context["unique_clusters"]
    drawn = rng.choice(unique_clusters, size=len(unique_clusters), replace=True)
    multiplicities = Counter(drawn.tolist())
    distinct = sorted(multiplicities)
    info = {"invalid_reason": None}
    if len(distinct) < 4:
        info["invalid_reason"] = "fewer_than_four_distinct_clusters"
        return np.asarray([], dtype=np.int64), np.asarray([], dtype=np.int64), info
    permutation = list(rng.permutation(distinct))
    half = len(permutation) // 2
    val_clusters = permutation[:half]
    test_clusters = permutation[half:]
    val_indices = expand_clusters(val_clusters, multiplicities, context["cluster_to_indices"])
    test_indices = expand_clusters(test_clusters, multiplicities, context["cluster_to_indices"])
    info.update({
        "n_val_unique": int(len(np.unique(val_indices))),
        "n_test_unique": int(len(np.unique(test_indices))),
        "n_test_weighted": int(len(test_indices)),
        "n_val_clusters": int(len(val_clusters)),
        "n_test_clusters": int(len(test_clusters)),
    })
    if info["n_val_unique"] < min_unique_items or info["n_test_unique"] < min_unique_items:
        info["invalid_reason"] = "too_few_unique_items"
    return val_indices, test_indices, info


def empty_row(pool_name: str, replicate: int) -> dict:
    return {field: None for field in ROW_FIELDS} | {"pool": pool_name, "replicate": replicate}


def evaluate_replicate(
    context: dict,
    replicate: int,
    seed: int,
    n_budget: int,
    min_unique_items: int,
) -> dict:
    """SECONDARY DESCRIPTIVE stability replicate. No inference."""
    pool_seed = seed + (zlib.crc32(context["name"].encode("utf-8")) % 100000) + replicate * 1009
    rng = np.random.default_rng(pool_seed)
    row = empty_row(context["name"], replicate)
    val_indices, test_indices, info = draw_split(context, rng, min_unique_items)
    row.update({key: value for key, value in info.items() if key != "invalid_reason"})
    if info["invalid_reason"]:
        row.update({"status": "invalid", "invalid_reason": info["invalid_reason"]})
        return row
    n_use = min(n_budget, len(val_indices))
    val_chosen = rng.choice(val_indices, size=n_use, replace=False)
    row["n_val_use"] = int(n_use)
    k = context["K"]
    h = context["H"]
    q = context["Q"]
    y_val = sample_ratings(h, val_chosen, rng)
    y_score = sample_ratings(h, test_indices, rng)
    base = fit_base(y_val, k)
    selected = select_judges(q[:, val_chosen, :], y_val, rng)
    selected_q = q[:, test_indices, :]
    h_test = h[test_indices]
    base_rows = np.broadcast_to(base, h_test.shape)
    risks = {
        "nrps": np.mean(sample_rps(selected_q, y_score), axis=1),
        "ce": np.mean(sample_ce(selected_q, y_score), axis=1),
        "tvd": np.mean(expected_tvd(selected_q, h_test), axis=1),
    }
    base_risks = {
        "nrps": float(np.mean(sample_rps(base_rows, y_score))),
        "ce": float(np.mean(sample_ce(base_rows, y_score))),
        "tvd": float(np.mean(expected_tvd(base_rows, h_test))),
    }
    if any(not math.isfinite(value) or value <= 1e-12 for value in base_risks.values()):
        row.update({"status": "invalid", "invalid_reason": "zero_or_invalid_base_risk"})
        return row
    row.update({
        "status": "valid",
        "j_proper": selected["proper"],
        "j_spearman": selected["spearman"],
        "j_pearson": selected["pearson"],
        **{f"base_{metric}": base_risks[metric] for metric in METRICS},
    })
    for metric in METRICS:
        for selector in ("proper", "spearman", "pearson"):
            row[f"{metric}_{selector}"] = float(risks[metric][selected[selector]])
        for comparator in COMPARATORS:
            raw = float(risks[metric][selected[comparator]] - risks[metric][selected["proper"]])
            row[f"{metric}_raw_{comparator}_minus_proper"] = raw
            row[f"{metric}_skill_{comparator}_minus_proper"] = 100.0 * raw / base_risks[metric]
    return row


def evaluate_pool_secondary(task: tuple) -> dict:
    """SECONDARY DESCRIPTIVE: 1,000 bootstrap/re-split/re-selection runs."""
    pool, seed, replicates, n_budget, min_unique_items = task
    context = prepare_pool(pool)
    rows = []
    for replicate in range(replicates):
        row = evaluate_replicate(context, replicate, seed, n_budget, min_unique_items)
        rows.append(row)
    return {"name": pool["name"], "input_report": pool["input_report"], "rows": rows}


# ---------------------------------------------------------------------------
# Summary and inference
# ---------------------------------------------------------------------------

def summarize_values(values: np.ndarray) -> dict:
    if len(values) == 0:
        return {"n": 0, "mean": None, "sd": None, "lo": None, "hi": None}
    return {
        "n": int(len(values)),
        "mean": float(np.mean(values)),
        "sd": float(np.std(values, ddof=1)) if len(values) > 1 else 0.0,
        "lo": float(np.percentile(values, 2.5)),
        "hi": float(np.percentile(values, 97.5)),
    }


def holm_adjust(p_values: list[float | None]) -> list[float | None]:
    finite = [(index, value) for index, value in enumerate(p_values) if value is not None]
    adjusted: list[float | None] = [None] * len(p_values)
    finite.sort(key=lambda item: item[1])
    running = 0.0
    m = len(finite)
    for rank, (index, value) in enumerate(finite):
        running = max(running, (m - rank) * value)
        adjusted[index] = float(min(1.0, running))
    return adjusted


def primary_verdict(cell: dict) -> str:
    """Primary confirmatory verdict. No sign test. Cluster-robust t + bootstrap CI + Holm."""
    if cell.get("status") == "INCONCLUSIVE_LOW_COMPLETENESS":
        return "INCONCLUSIVE_LOW_COMPLETENESS"
    ttest = cell["ttest"]
    boot = cell["bootstrap"]
    if ttest["inconclusive_reason"] is not None:
        return "INCONCLUSIVE_TEST"
    if not boot["all_valid"]:
        return "INCONCLUSIVE_BOOTSTRAP"
    p_holm = cell.get("p_holm")
    mean_d = cell["mean_d"]
    if mean_d is not None and mean_d > 0.0 and boot["lo"] is not None and boot["lo"] > 0.0 and p_holm is not None and p_holm < 0.05:
        return "SUPPORTED"
    return "NOT_SUPPORTED"


def primary_significant_negative(cell: dict) -> bool:
    if cell.get("status") == "INCONCLUSIVE_LOW_COMPLETENESS":
        return False
    ttest = cell["ttest"]
    boot = cell["bootstrap"]
    if ttest["inconclusive_reason"] is not None or not boot["all_valid"]:
        return False
    p_holm = cell.get("p_holm")
    mean_d = cell["mean_d"]
    return bool(
        mean_d is not None and mean_d < 0.0
        and boot["hi"] is not None and boot["hi"] < 0.0
        and p_holm is not None and p_holm < 0.05
    )


def build_summary(
    primary_results: list[dict],
    secondary_results: list[dict],
    registration: dict,
    seed: int,
    min_unique_items: int,
) -> dict:
    """Build the full summary separating PRIMARY confirmatory from SECONDARY descriptive."""
    primary_by_name = {r["name"]: r for r in primary_results}
    secondary_by_name = {r["name"]: r for r in secondary_results}

    # --- PRIMARY CONFIRMATORY CELLS ---
    primary_cells = []
    for name in pool_io.PRIMARY_7_ORDER:
        if name not in primary_by_name:
            continue
        result = primary_by_name[name]
        if result["status"] != "valid":
            for comparator in COMPARATORS:
                primary_cells.append({
                    "pool": name,
                    "comparator": comparator,
                    "metric": "nrps",
                    "status": "INCONCLUSIVE_LOW_COMPLETENESS",
                    "gate_failed": result["split_info"].get("gate_failed", "unknown"),
                    "mean_d": None,
                    "ttest": None,
                    "bootstrap": None,
                    "p_holm": None,
                    "verdict": "INCONCLUSIVE_LOW_COMPLETENESS",
                    "significant_negative": False,
                })
            continue
        for cell in result["cells"]:
            cell["status"] = "valid"
            primary_cells.append(cell)

    # Holm across 14 primary cells
    p_values = [
        cell["ttest"]["p"] if cell.get("ttest") and cell["ttest"].get("p") is not None else None
        for cell in primary_cells
    ]
    adjusted = holm_adjust(p_values)
    for cell, p_holm in zip(primary_cells, adjusted):
        cell["p_holm"] = p_holm
        cell["verdict"] = primary_verdict(cell)
        cell["significant_negative"] = primary_significant_negative(cell)

    # --- SECONDARY DESCRIPTIVE (existing bootstrap, no inference) ---
    secondary_cells = []
    for name in pool_io.PRIMARY_7_ORDER:
        if name not in secondary_by_name:
            continue
        rows = secondary_by_name[name]["rows"]
        valid_rows = [r for r in rows if r.get("status") == "valid"]
        invalid_rows = [r for r in rows if r.get("status") == "invalid"]
        invalid_reasons = dict(Counter(r["invalid_reason"] for r in invalid_rows))
        for comparator in COMPARATORS:
            for metric in METRICS:
                raw_key = f"{metric}_raw_{comparator}_minus_proper"
                skill_key = f"{metric}_skill_{comparator}_minus_proper"
                raw_vals = np.asarray([r[raw_key] for r in valid_rows if r.get(raw_key) is not None], dtype=np.float64)
                skill_vals = np.asarray([r[skill_key] for r in valid_rows if r.get(skill_key) is not None], dtype=np.float64)
                secondary_cells.append({
                    "pool": name,
                    "comparator": comparator,
                    "metric": metric,
                    "analysis_type": "SECONDARY_DESCRIPTIVE_STABILITY",
                    "n_requested": len(rows),
                    "n_valid": len(valid_rows),
                    "n_invalid": len(invalid_rows),
                    "invalid_reasons": invalid_reasons,
                    "raw": summarize_values(raw_vals),
                    "skill_points": summarize_values(skill_vals),
                    "p_val": "n/a; secondary descriptive stability analysis, not confirmatory",
                    "note": "These replicates resample the same corpora and are NOT independent confirmatory draws.",
                })

    # --- ESCALATION (fixed split, secondary descriptive) ---
    escalation_cells = []
    for name in pool_io.PRIMARY_7_ORDER:
        if name not in primary_by_name:
            continue
        result = primary_by_name[name]
        if result["status"] != "valid" or result["escalation"] is None:
            continue
        esc = result["escalation"]
        escalation_cells.append({
            "pool": name,
            "analysis_type": "SECONDARY_DESCRIPTIVE",
            "n_test_items": esc["n_test_items"],
            "n_test_clusters": esc["n_test_clusters"],
            "rows": esc["rows"],
            "aurc_raw": esc["aurc_raw"],
            "aurc_skill": esc["aurc_skill"],
            "p_val": "n/a; secondary descriptive, no Holm verdicts",
            "note": "Exact random-k-subset expectation used (not Monte Carlo). 1,000 whole-cluster bootstrap CIs recompute the ranking.",
        })

    # --- PRIMARY ITEMS (for primary_items.csv) ---
    all_primary_items = []
    for name in pool_io.PRIMARY_7_ORDER:
        if name in primary_by_name and primary_by_name[name]["status"] == "valid":
            all_primary_items.extend(primary_by_name[name]["items"])

    n_supported = sum(c.get("verdict") == "SUPPORTED" for c in primary_cells)
    n_sig_neg = sum(c.get("significant_negative", False) for c in primary_cells)
    n_inconclusive = sum(c.get("verdict", "").startswith("INCONCLUSIVE") for c in primary_cells)

    return {
        "experiment": EXP124_DIR.name,
        "registration": registration,
        "analysis": {
            "design": "primary fixed-split confirmatory + secondary descriptive stability",
            "primary": {
                "split": "one deterministic permutation of all unique clusters, half/half, cluster-disjoint",
                "n_val_items": PRIMARY_N_VAL_ITEMS,
                "min_val_items": PRIMARY_MIN_VAL_ITEMS,
                "min_test_items": PRIMARY_MIN_TEST_ITEMS,
                "min_test_clusters": PRIMARY_MIN_TEST_CLUSTERS,
                "n_bootstrap_draws": PRIMARY_N_BOOTSTRAP,
                "test": "two-sided cluster-robust t test (CR1 variance, df=G-1)",
                "ci": "percentile 95% CI from 1,000 whole-cluster bootstrap draws on fixed test set",
                "holm_family_size": len(primary_cells),
                "supported_cells": n_supported,
                "significant_negative_cells": n_sig_neg,
                "inconclusive_cells": n_inconclusive,
                "primary_metric": "normalized ranked probability score (nRPS) on held-out actual frozen votes; lower is better",
                "primary_difference": "per-item d_i = nRPS(correlation-selected, y_i) - nRPS(proper-selected, y_i); positive favors proper",
            },
            "secondary_descriptive": {
                "n_replicates": SECONDARY_N_REPLICATES,
                "note": "Full bootstrap/re-split/re-selection runs. Stability analysis only. No p-values, no Holm, no verdicts. Not independent confirmatory draws.",
            },
            "escalation": {
                "analysis_type": "SECONDARY_DESCRIPTIVE on fixed split",
                "random_control": "exact random-k-subset expectation (k/m * sum(delta))",
                "n_bootstrap_draws": PRIMARY_N_BOOTSTRAP,
                "alphas": list(ALPHAS),
                "aurc": "six-endpoint descriptive mean",
                "note": "No Holm verdicts. One actual frozen vote as one-hot escalation forecast; independent actual frozen vote for scoring.",
            },
            "actual_vote_equivalence": "sample_ratings(H) draws are mathematically equivalent to uniformly selecting one actual frozen vote per item. P(Y=r) = c_r/sum(c). See PROTOCOL.md section 3.5.",
        },
        "primary_cells": primary_cells,
        "primary_items_count": len(all_primary_items),
        "secondary_descriptive_cells": secondary_cells,
        "escalation_cells": escalation_cells,
        "inputs": [
            primary_by_name[name]["input_report"] | {"name": name}
            for name in pool_io.PRIMARY_7_ORDER
            if name in primary_by_name
        ],
        "limitations": [
            "All seven corpora had prior exposure in earlier project analyses; this is a preregistered reanalysis, not a new unseen-corpus replication.",
            "Sampled ratings are actual frozen votes resampled via inverse-CDF (equivalent to uniform frozen-vote selection), not synthetic new human ratings. The analysis does not know the population rating laws beyond the frozen counts.",
            "Escalation uses one actual frozen vote as a one-hot forecast and an independent actual frozen vote for scoring; it is not consensus escalation.",
            "TVD is computed against the full empirical distribution H (a sparse empirical-distribution diagnostic), while nRPS and CE use single actual frozen votes.",
            "Complete-case exclusions are reported; no missing forecast is uniform-filled.",
            "Secondary descriptive bootstrap replicates reuse the same corpora and are not independent confirmatory draws.",
        ],
        "deviations": "none",
    }, all_primary_items


# ---------------------------------------------------------------------------
# I/O and main
# ---------------------------------------------------------------------------

def write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def verify_registration(repo: Path, registration: dict) -> list[dict]:
    protocol_commit = registration["protocol_commit"]
    subprocess.run(["git", "-C", str(repo), "merge-base", "--is-ancestor", protocol_commit, "HEAD"], check=True)
    pools = pool_io.load_primary_pools(repo)
    pool_io.verify_registered_inputs(repo, registration, pools)
    return pools


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", type=Path, default=REPO)
    parser.add_argument("--registration", type=Path, default=EXP124_DIR / "REGISTRATION.json")
    parser.add_argument("--output-dir", type=Path, default=EXP124_DIR / "results")
    parser.add_argument("--workers", type=int, default=min(8, os.cpu_count() or 1))
    args = parser.parse_args()
    repo = args.repo.resolve()
    registration = json.loads(args.registration.read_text(encoding="utf-8"))
    expected = registration["analysis"]
    seed = int(expected["seed"])
    min_unique_items = int(expected.get("min_unique_items", 10))
    n_budget = int(expected.get("n_budget", 100))
    secondary_replicates = int(expected.get("secondary_replicates", SECONDARY_N_REPLICATES))
    if tuple(expected.get("alphas", ALPHAS)) != ALPHAS:
        raise ValueError("Registered alpha grid differs from the frozen analysis code")

    started = datetime.now(timezone.utc).isoformat()
    pools = verify_registration(repo, registration)

    # PRIMARY: fixed-split confirmatory analysis (sequential, one per pool)
    primary_results = []
    for pool in pools:
        context = prepare_pool(pool)
        result = primary_fixed_split_analysis(context, seed)
        primary_results.append(result)

    # SECONDARY: descriptive bootstrap stability (parallel)
    secondary_tasks = [
        (pool, seed, secondary_replicates, n_budget, min_unique_items)
        for pool in pools
    ]
    with ProcessPoolExecutor(max_workers=args.workers) as executor:
        secondary_results = list(executor.map(evaluate_pool_secondary, secondary_tasks))

    summary, primary_items = build_summary(
        primary_results, secondary_results, registration, seed, min_unique_items,
    )

    args.output_dir.mkdir(parents=True, exist_ok=True)

    # Primary confirmatory outputs
    write_csv(args.output_dir / "primary_items.csv", primary_items, PRIMARY_ITEM_FIELDS)

    # Secondary descriptive outputs
    secondary_rows = [row for result in secondary_results for row in result["rows"]]
    write_csv(args.output_dir / "secondary_replicates.csv", secondary_rows, ROW_FIELDS)

    # Escalation rows (from primary fixed-split results)
    esc_rows = []
    for result in primary_results:
        if result.get("escalation"):
            esc_rows.extend(result["escalation"]["rows"])
    write_csv(args.output_dir / "escalation_fixed_split.csv", esc_rows, ESC_FIELDS)

    (args.output_dir / "exp124_results.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True, default=str) + "\n", encoding="utf-8"
    )

    finished = datetime.now(timezone.utc).isoformat()
    receipt = {
        "started_utc": started,
        "finished_utc": finished,
        "host": platform.node(),
        "platform": platform.platform(),
        "python": platform.python_version(),
        "numpy": np.__version__,
        "scipy": scipy.__version__,
        "workers": args.workers,
        "command": shlex.join([sys.executable, str(Path(__file__).resolve()), *sys.argv[1:]]),
        "head_at_run": subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip(),
        "cash_spend_usd": 0.0,
        "network_access": "none; strict local readers only",
        "primary_items_rows": len(primary_items),
        "secondary_rows": len(secondary_rows),
        "escalation_rows": len(esc_rows),
    }
    (args.output_dir / "run_receipt.json").write_text(
        json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )

    analysis = summary["analysis"]
    print(json.dumps({
        "primary_supported_cells": analysis["primary"]["supported_cells"],
        "primary_holm_family_size": analysis["primary"]["holm_family_size"],
        "primary_significant_negative_cells": analysis["primary"]["significant_negative_cells"],
        "primary_inconclusive_cells": analysis["primary"]["inconclusive_cells"],
        "primary_items_rows": len(primary_items),
        "secondary_rows": len(secondary_rows),
        "escalation_rows": len(esc_rows),
        "output_dir": str(args.output_dir),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
