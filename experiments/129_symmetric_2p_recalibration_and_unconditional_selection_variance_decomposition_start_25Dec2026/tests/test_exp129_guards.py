"""Guard tests for Exp 129A (symmetric matched-budget 2p recalibration) and Exp 129B (CR1 variance decomposition)."""
from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np

EXP129_DIR = Path(__file__).resolve().parents[1]
REPO = EXP129_DIR.parents[1]
sys.path.insert(0, str(EXP129_DIR / "scripts"))

import run_exp129 as E129  # noqa: E402


def test_exp124_frozen_directory_untouched():
    out = subprocess.check_output(
        [
            "git",
            "-C",
            str(REPO),
            "status",
            "--porcelain",
            "--",
            "experiments/124_validation_fitted_skill_and_single_rating_escalation_start_23Dec2026",
        ],
        text=True,
    )
    assert out.strip() == "", f"Frozen Exp 124 directory was modified: {out}"


def test_cumlogit_2p_outputs_valid_simplex():
    rng = np.random.default_rng(42)
    q = rng.dirichlet(np.ones(5), size=40)
    y = rng.integers(0, 5, size=40)
    a, d = E129.E127.fit_cumlogit_2p(q, y)
    assert math.isfinite(a) and 0.1 <= a <= 10.0
    assert math.isfinite(d) and -6.0 <= d <= 6.0
    q_cal = E129.E127.apply_cumlogit(q, a, d)
    assert q_cal.shape == q.shape
    assert np.all(np.isfinite(q_cal))
    assert np.all(q_cal >= 1e-6 - 1e-12)
    assert np.allclose(q_cal.sum(axis=-1), 1.0, atol=1e-9)


def test_exp129_summary_artifacts_and_invariants():
    summary_path = EXP129_DIR / "results" / "exp129_summary.json"
    assert summary_path.is_file(), "Run scripts/run_exp129.py before running artifact guard tests"
    data = json.loads(summary_path.read_text(encoding="utf-8"))

    pa = data["part_a_symmetric_2p_shootout"]
    assert pa["protocol"]["n_pools_all_12"] == 12
    assert pa["protocol"]["n_pools_dedup_11"] == 11
    assert pa["protocol"]["n_pools_primary_7"] == 7
    assert pa["protocol"]["budgets"] == [15, 25, 50, 100, 200]
    assert set(pa["protocol"]["methods"]) == set(E129.METHODS)

    for subset in ("all_12", "dedup_11", "primary_7"):
        for nb in ("15", "25", "50", "100", "200"):
            skills = pa[subset][nb]["skills"]
            for m in E129.METHODS:
                assert math.isfinite(skills[m]["mean"])
                assert math.isfinite(skills[m]["median"])
            for k, d in pa[subset][nb]["diffs"].items():
                assert math.isfinite(d["mean"]), f"Non-finite diff {subset} n={nb} {k}"
                assert 0 <= d["ci_gt0_pools"] <= d["n_pools"]
                assert 0 <= d["ci_lt0_pools"] <= d["n_pools"]

    pb = data["part_b_unconditional_cr1_variance_decomp"]
    assert pb["protocol"]["n_corpora"] == 7
    assert pb["protocol"]["n_cells"] == 14
    assert pb["protocol"]["n_splits_per_corpus"] == 200
    assert pb["protocol"]["exp124_read_only"] is True
    assert len(pb["per_cell"]) == 14

    for row in pb["per_cell"]:
        assert row["var_total_single_split"] >= 0.0
        assert row["var_between_uncaptured"] >= 0.0
        assert row["mean_var_cr1_within"] >= 0.0
        assert 0.0 <= row["tie_frac"] <= 1.0
        assert 0.0 <= row["between_share_of_total"] <= 1.0
        assert 0.0 <= row["exp124_percentile_in_200"] <= 100.0
        total = row["var_total_single_split"]
        expected_between = max(0.0, total - row["mean_var_cr1_within"])
        assert math.isclose(row["var_between_uncaptured"], expected_between, rel_tol=1e-9, abs_tol=1e-12)
        if total > 0.0:
            assert math.isclose(row["between_share_of_total"], expected_between / total, rel_tol=1e-9)

    assert (EXP129_DIR / "results" / "exp129a_per_pool.csv").is_file()
    assert (EXP129_DIR / "results" / "exp129b_variance_decomp.csv").is_file()
