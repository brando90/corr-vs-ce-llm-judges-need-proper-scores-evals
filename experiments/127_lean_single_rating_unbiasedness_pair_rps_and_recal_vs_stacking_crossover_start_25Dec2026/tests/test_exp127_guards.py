#!/usr/bin/env python3
"""Deterministic guard tests for Experiment 127."""
from __future__ import annotations

import json
import sys
from pathlib import Path
import numpy as np

EXP127_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP127_DIR / "scripts"))
import run_exp127 as R127  # noqa: E402


def test_cumlogit_monotone_and_valid_simplex():
    rng = np.random.default_rng(7)
    q = rng.dirichlet(np.ones(5), size=40)
    for a in (0.2, 1.0, 3.5):
        for d in (-3.0, 0.0, 2.5):
            qc = R127.apply_cumlogit(q, a, d)
            assert qc.shape == q.shape
            assert np.all(np.isfinite(qc))
            assert np.all(qc > 0.0)
            assert np.allclose(qc.sum(axis=-1), 1.0, atol=1e-12)


def test_cumlogit_1p_improves_shifted_synthetic():
    rng = np.random.default_rng(42)
    q_true = rng.dirichlet(np.ones(4), size=200)
    y = np.array([rng.choice(4, p=p) for p in q_true], dtype=np.int64)
    q_biased = R127.apply_cumlogit(q_true, 1.0, -2.0)
    d_hat = R127.fit_cumlogit_1p(q_biased, y)
    assert d_hat > 1.0


def test_exp127_artifacts_present_and_clean():
    lean_rep = json.loads((EXP127_DIR / "results/lean_check_127_report.json").read_text(encoding="utf-8"))
    assert lean_rep["outcome"] == "passed"
    assert len(lean_rep["axioms"]) == 7
    assert "warning:" not in lean_rep["output_tail"].lower()
    for ax in lean_rep["axioms"].values():
        assert set(ax).issubset({"propext", "Classical.choice", "Quot.sound"})

    num_rep = json.loads((EXP127_DIR / "results/numerical_check_127.json").read_text(encoding="utf-8"))
    assert num_rep["all_passed"] is True
    assert num_rep["total_checks"] == 25000
    assert num_rep["violations"] == 0

    summ = json.loads((EXP127_DIR / "results/exp127_summary.json").read_text(encoding="utf-8"))
    assert summ["protocol"]["n_pools_all"] == 12
    assert summ["protocol"]["n_pools_primary_7"] == 7
    for nb in ("25", "50", "100", "200"):
        assert summ["all_12"][nb]["diffs"]["simplex_j_shrink_asis_minus_spearman_insample_1p"]["ci_lt0_pools"] == 0
        assert summ["all_12"][nb]["diffs"]["proper_insample_1p_minus_spearman_insample_1p"]["ci_lt0_pools"] == 0
