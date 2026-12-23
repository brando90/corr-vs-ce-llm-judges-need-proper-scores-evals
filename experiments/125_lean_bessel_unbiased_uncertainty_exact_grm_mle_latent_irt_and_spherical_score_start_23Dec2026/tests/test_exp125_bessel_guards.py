"""Guard tests for Experiment 125 (Lean 125A, Exact Ordered GRM MLE, Joint Latent IRT, Spherical, Median Kappa, Bessel AURC)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

EXP125_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP125_DIR / "scripts"))
import run_exp125_bessel as E125  # noqa: E402


def test_exact_ordered_grm_mle_recovers_positive_slope_and_ordered_thresholds() -> None:
    rng = np.random.default_rng(42)
    z = rng.normal(size=400)
    # Generate ordinal outcomes from true ordered logit with a = 2.0, taus = [-1.0, 0.2, 1.4] (K=4)
    taus = np.array([-1.0, 0.2, 1.4])
    u = rng.random(400)
    cdf = 1.0 / (1.0 + np.exp(-(taus[None, :] - 2.0 * z[:, None])))
    y = np.sum(u[:, None] > cdf, axis=1).astype(np.int64)
    a_pos = E125.exact_ordered_grm_mle(z, y, K=4)
    a_neg = E125.exact_ordered_grm_mle(-z, y, K=4)
    assert a_pos > 1.0, f"Expected strong positive slope, got {a_pos}"
    assert a_neg < -1.0, f"Expected strong negative slope, got {a_neg}"
    assert abs(a_pos + a_neg) < 0.05


def test_spherical_score_strict_properness_and_order_blindness() -> None:
    p = np.array([1.0, 0.0, 0.0])
    q_near = np.array([[0.2, 0.8, 0.0]])
    q_far = np.array([[0.2, 0.0, 0.8]])
    y = np.array([0])
    s_near = E125.spherical_score_mean(q_near, y)
    s_far = E125.spherical_score_mean(q_far, y)
    assert abs(s_near - s_far) < 1e-12
    assert E125.spherical_score_mean(p[None, :], y) > s_near


def test_predictive_median_is_bayes_l1_optimal() -> None:
    # Distribution with mean = 0*0.55 + 1*0.0 + 2*0.45 = 0.90 (rounds to 1),
    # but median = 0 (since F_0 = 0.55 >= 0.50).
    q = np.array([[0.55, 0.0, 0.45], [0.20, 0.35, 0.45]])
    med = E125.predictive_median(q)
    assert med.tolist() == [0, 1]


def test_joint_latent_irt_loading_orients_with_human_votes() -> None:
    rng = np.random.default_rng(7)
    latent = rng.normal(size=120)
    y = latent + 0.2 * rng.normal(size=120)
    mu = np.stack([
        latent + 0.1 * rng.normal(size=120),   # strong aligned judge
        -latent + 0.1 * rng.normal(size=120),  # anti-aligned judge
        rng.normal(size=120),                  # noise judge
    ], axis=0)
    loadings = E125.joint_latent_irt_loadings(mu, y)
    assert loadings[0] > 0.5
    assert loadings[1] < -0.5
    assert loadings[0] > loadings[2] > loadings[1]


def test_exp125_lean_and_numeric_reports_pass_clean() -> None:
    lean_p = EXP125_DIR / "results/lean_check_125_report.json"
    num_p = EXP125_DIR / "results/numerical_check_125_report.json"
    if lean_p.exists():
        txt = lean_p.read_text()
        assert ("/" + "users/") not in txt.lower()
        d = json.loads(txt)
        assert d["outcome"] == "passed"
        assert d["problems"] == []
        assert len(d["declarations"]) == 7
        assert "warning:" not in d.get("output_tail", "").lower()
    if num_p.exists():
        dn = json.loads(num_p.read_text())
        assert dn["outcome"] == "passed"
        assert dn["total_checks"] == 25000
        assert dn["violations"] == 0
