"""Unit tests for Exp 115 (mean-matched simplex construction, correlation invariance, and Lean/numerical reports)."""
from __future__ import annotations

import sys
from pathlib import Path
import numpy as np
import pytest

EXP115_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP115_DIR / "scripts"))
import run_exp115_synthesis as S115  # noqa: E402


def test_mean_matched_twins_preserve_mean_and_corr_exactly():
    rng = np.random.default_rng(7)
    K = 5
    vals = np.arange(K, dtype=np.float64)
    Q = rng.dirichlet(np.ones(K), size=(4, 80))
    mu = np.einsum("jnk,k->jn", Q, vals)
    y = rng.uniform(0, K - 1, size=80)

    Q_adj = S115.mean_matched_adjacent(mu, K)
    Q_me = S115.mean_matched_maxent(mu, K)

    assert np.allclose(Q_adj.sum(axis=-1), 1.0, atol=1e-12)
    assert np.allclose(Q_me.sum(axis=-1), 1.0, atol=1e-12)
    assert np.max(np.abs(np.einsum("jnk,k->jn", Q_adj, vals) - mu)) < 1e-12
    assert np.max(np.abs(np.einsum("jnk,k->jn", Q_me, vals) - mu)) < 1e-8
    for j in range(4):
        assert S115.pearson_1d(Q_adj[j] @ vals, y) == pytest.approx(S115.pearson_1d(mu[j], y), abs=1e-12)
        assert S115.spearman_1d(Q_me[j] @ vals, y) == pytest.approx(S115.spearman_1d(mu[j], y), abs=1e-12)


def test_reports_cover_the_exact_witness_skill_value():
    """Added 12-23-2026: the value quoted in the paper (skill -9/11) is in both saved reports."""
    import json
    from fractions import Fraction

    num = json.loads((EXP115_DIR / "results" / "numerical_check_115_report.json").read_text())
    ew = num["exact_witnesses"]
    assert num["outcome"] == "passed" and ew["all_exact_match"] is True
    assert Fraction(ew["rps_B"]) == Fraction(99, 400)
    assert Fraction(ew["rps_Qpt"]) == Fraction(9, 20)
    assert Fraction(ew["skill_Qpt_exact"]) == Fraction(-9, 11)
    assert 1 - Fraction(ew["rps_Qpt"]) / Fraction(ew["rps_B"]) == Fraction(ew["skill_Qpt_exact"])
    assert ew["skill_Qpt_pct"] == pytest.approx(-81.8182, abs=1e-4)

    lean = json.loads((EXP115_DIR / "results" / "lean_check_115_report.json").read_text())
    assert lean["outcome"] == "passed" and lean["problems"] == [] and lean["exit_code"] == 0
    core = {"propext", "Classical.choice", "Quot.sound"}
    name = "OrdinalShape115.ordinal_k3_witness_skill_value"
    assert name in lean["declarations"] and set(lean["axioms"][name]) <= core
    assert len(lean["declarations"]) == 7 and all(set(a) <= core for a in lean["axioms"].values())
    src = (EXP115_DIR / "lean" / "OrdinalShape115.lean").read_text()
    assert "sorry" not in src and "admit" not in src and "\naxiom " not in src


def test_a_wrong_skill_value_is_rejected():
    """Negative control: the nearby fractions -4/5 and -5/6 are not the witness skill."""
    from fractions import Fraction

    skill = 1 - Fraction(9, 20) / Fraction(99, 400)
    assert skill == Fraction(-9, 11)
    assert skill != Fraction(-4, 5) and skill != Fraction(-5, 6)

