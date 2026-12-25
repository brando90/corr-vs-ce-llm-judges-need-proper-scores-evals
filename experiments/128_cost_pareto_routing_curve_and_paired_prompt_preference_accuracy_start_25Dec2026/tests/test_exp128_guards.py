#!/usr/bin/env python3
"""Deterministic guard tests for Experiment 128."""
from __future__ import annotations

import json
import sys
from pathlib import Path
import numpy as np

EXP128_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP128_DIR / "scripts"))
import run_exp128 as R128  # noqa: E402


def test_routed_risk_endpoints_and_monotonicity():
    rf = np.array([0.4, 0.3, 0.2, 0.1])
    rg = np.array([0.1, 0.1, 0.1, 0.1])
    sc = np.array([0.9, 0.6, 0.3, 0.1])
    assert abs(R128.routed_risk(rf, rg, sc, 0.0) - np.mean(rf)) < 1e-12
    assert abs(R128.routed_risk(rf, rg, sc, 1.0) - np.mean(rg)) < 1e-12
    assert R128.routed_risk(rf, rg, sc, 0.25) < R128.exact_random_risk(rf, rg, 0.25)


def test_within_cluster_metrics_exact():
    # Two clusters of 2 items each, K=3 (values 0, 1, 2)
    h = np.array([
        [0.0, 0.0, 1.0],  # mu=2
        [1.0, 0.0, 0.0],  # mu=0
        [0.0, 1.0, 0.0],  # mu=1
        [0.0, 0.0, 1.0],  # mu=2
    ])
    q_perfect = h.copy()
    cl = np.array(["c1", "c1", "c2", "c2"], dtype=object)
    pa, bok, rmse = R128.within_cluster_metrics(q_perfect, h, cl, 3)
    assert abs(pa - 100.0) < 1e-12
    assert abs(bok - 0.0) < 1e-12
    assert abs(rmse - 0.0) < 1e-12


def test_exp128_artifacts_present_and_consistent():
    d = json.loads((EXP128_DIR / "results/exp128_summary.json").read_text(encoding="utf-8"))
    assert d["part_a_pareto_routing"]["n_pools"] == 8
    diffs_a = d["part_a_pareto_routing"]["aucsc_diffs_across_8"]
    assert diffs_a["proper_urps_minus_spearman_urps"]["ci_lt0_pools"] == 0
    assert diffs_a["proper_urps_minus_pearson_urps"]["ci_lt0_pools"] == 0
    assert diffs_a["proper_urps_minus_proper_exact_random"]["ci_lt0_pools"] == 0

    assert d["part_b_within_cluster_preference"]["n_pools"] == 3
    agg_b = d["part_b_within_cluster_preference"]["aggregate_3"]
    assert agg_b["pair_acc_diff_pr_vs_sp"]["ci_lt0_pools"] == 0
    assert agg_b["pair_acc_diff_shr_vs_sp"]["ci_lt0_pools"] == 0
    assert agg_b["pair_acc_diff_shr_vs_sp"]["pos_pools"] == 3
