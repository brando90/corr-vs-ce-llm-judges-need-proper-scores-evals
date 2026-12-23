from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

EXP122_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP122_DIR / "scripts"))
import run_exp122 as R122  # noqa: E402


def test_ordinal_grm_sign_on_monotone_data():
    rng = np.random.default_rng(7)
    y = rng.integers(0, 5, size=200)
    mu_pos = y.astype(np.float64) + rng.normal(0.0, 0.3, size=200)
    mu_neg = -mu_pos
    a_pos = R122.ordinal_grm_discrimination(mu_pos, y, K=5)
    a_neg = R122.ordinal_grm_discrimination(mu_neg, y, K=5)
    assert a_pos > 1.0
    assert a_neg < -1.0


def test_kappa_and_alpha_exact_match():
    y = np.array([0, 1, 2, 3, 4, 0, 2, 4, 1, 3], dtype=np.int64)
    mu = y.astype(np.float64)
    assert abs(R122.weighted_cohen_kappa(mu, y, K=5, power=2) - 1.0) < 1e-12
    assert abs(R122.weighted_cohen_kappa(mu, y, K=5, power=1) - 1.0) < 1e-12
    assert abs(R122.krippendorff_alpha_interval(mu, y.astype(np.float64)) - 1.0) < 1e-12


def test_reg_ce_prefers_truth():
    y = np.array([0, 1, 2, 0, 1, 2], dtype=np.int64)
    q_good = np.eye(3)[y] * 0.9 + 0.1 / 3.0
    q_unif = np.full((6, 3), 1.0 / 3.0)
    assert R122.neg_reg_ce(q_good, y, K=3) > R122.neg_reg_ce(q_unif, y, K=3)


def test_lean_and_numerical_122_passed():
    lean_p = EXP122_DIR / "results/lean_check_122_report.json"
    num_p = EXP122_DIR / "results/numerical_check_122_report.json"
    if lean_p.exists():
        d = json.loads(lean_p.read_text(encoding="utf-8"))
        assert d["outcome"] == "passed"
        assert d["problems"] == []
        assert len(d["axioms"]) == 7
    if num_p.exists():
        d = json.loads(num_p.read_text(encoding="utf-8"))
        assert d["outcome"] == "passed"
        assert d["jensen_violations"] == 0
        # Round 14 schema: ERM-provable structural facts and regret bound on hpair subset
        if "argmin_erm_violations" in d:
            assert d["argmin_erm_violations"] == 0
            assert d["argmin_regret_bound_violations_on_hpair_subset"] == 0
        else:
            # Round 13 frozen schema
            assert d["argmin_bridge_violations"] == 0
