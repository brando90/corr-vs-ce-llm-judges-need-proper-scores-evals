"""Unit and synthetic dry-run tests for Exp 112 (run before and after elicitation)."""
from __future__ import annotations

import json
import sys
from pathlib import Path
import numpy as np

EXP112_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP112_DIR / "scripts"))
import run_exp112 as mod


def test_metrics_identities():
    # One-hot forecast matching deterministic count -> nRPS == 0, CE near 0, TVD == 0
    p = np.array([[1.0, 0.0, 0.0, 0.0, 0.0], [0.0, 0.0, 0.0, 0.0, 1.0]])
    counts = np.array([[5.0, 0, 0, 0, 0], [0, 0, 0, 0, 3.0]])
    assert np.allclose(mod.expected_rps_from_counts(p, counts), 0.0, atol=1e-12)
    assert np.allclose(mod.tvd_from_counts(p, counts), 0.0, atol=1e-12)
    assert np.all(mod.expected_ce_from_counts(p, counts) < 1e-5)

    # Uniform forecast -> CE == log(5)
    u = np.full((2, 5), 0.2)
    assert np.allclose(mod.expected_ce_from_counts(u, counts), np.log(5.0), atol=1e-5)

    # Hand-computed single-vote RPS: p=[0.5, 0.5, 0, 0, 0], y=0 -> Fp=[0.5, 1, 1, 1], I=[1,1,1,1] -> mean(0.25,0,0,0)=0.0625
    r = mod.single_vote_rps(np.array([[0.5, 0.5, 0.0, 0.0, 0.0]]), np.array([0]))
    assert np.isclose(r[0], 0.0625, atol=1e-12)


def test_holm_and_three_bin_verdict():
    assert mod.holm_adjust([0.01, 0.04]) == [0.02, 0.04]
    pos_sig = {"mean": 10.0, "ci95_lo": 4.0, "ci95_hi": 16.0}
    neg_sig = {"mean": -5.0, "ci95_lo": -9.0, "ci95_hi": -1.0}
    tiny_null = {"mean": 0.2, "ci95_lo": -0.3, "ci95_hi": 0.8}
    wide_null = {"mean": 3.0, "ci95_lo": -1.0, "ci95_hi": 7.0}
    assert mod.three_bin_verdict(pos_sig, pos_sig, 0.004, 0.004) == "CONFIRMED"
    assert mod.three_bin_verdict(neg_sig, pos_sig, 0.01, 0.01) == "REFUTED"
    assert mod.three_bin_verdict(tiny_null, tiny_null, 0.50, 0.50) == "REFUTED"
    assert mod.three_bin_verdict(wide_null, wide_null, 0.20, 0.20) == "INCONCLUSIVE"


def test_synthetic_serial_equals_spawn_and_group_disjoint():
    rng = np.random.default_rng(7)
    G, N, J, K = 40, 80, 4, 5
    groups = np.repeat(np.arange(G), 2)
    counts = rng.multinomial(4, [0.1, 0.15, 0.2, 0.25, 0.3], size=N).astype(float)
    P = rng.dirichlet(np.ones(K), size=(J, N))
    r_ser = mod.run_selection_arm(P, counts, groups, budgets=(20,), n_reps=12, n_splits=5, seed=99, workers=1)
    r_par = mod.run_selection_arm(P, counts, groups, budgets=(20,), n_reps=12, n_splits=5, seed=99, workers=2)
    assert np.isclose(
        r_ser["20"]["vs_spearman_nrps_sp"]["mean"],
        r_par["20"]["vs_spearman_nrps_sp"]["mean"],
        atol=1e-12,
    )
    assert np.isclose(
        r_ser["20"]["vs_pearson_nrps_sp"]["mean"],
        r_par["20"]["vs_pearson_nrps_sp"]["mean"],
        atol=1e-12,
    )


def test_manifest_and_optional_results():
    mpath = EXP112_DIR / "manifest/exp112_sample_manifest.json"
    if mpath.exists():
        m = json.loads(mpath.read_text(encoding="utf-8"))
        assert m["n_prompt_clusters"] == 240
        assert m["n_tasks"] == 480
        assert m["min_half_items_10k_splits"] >= 100
        assert len({t["group_id"] for t in m["tasks"]}) == 240
    rpath = EXP112_DIR / "results/exp112_results.json"
    if rpath.exists():
        r = json.loads(rpath.read_text(encoding="utf-8"))
        assert r["n_reps"] == 1000
        assert r["n_splits"] == 50
        assert r["primary_frontier_all"]["100"]["n_used_min"] == 100
        assert r["headline_verdict_n100"] in {"CONFIRMED", "REFUTED", "INCONCLUSIVE"}
        # Frozen Exp 112 primary remains 5 usable judges (Opus 5.5 excluded at 90.0%)
        assert len(r["usable_judges"]) == 5
        assert r["usability_gate"]["anthropic__claude-opus-5-5"]["n_valid"] == 432
    r112b = EXP112_DIR / "exp112b_frontier6_sensitivity/exp112b_results.json"
    if r112b.exists():
        b = json.loads(r112b.read_text(encoding="utf-8"))
        assert b["exploratory_post_hoc"] is True
        assert len(b["usable_judges"]) == 6
        assert b["usability_gate"]["anthropic__claude-opus-5-5"]["valid_rate"] >= 0.95
        assert b["verdict_n100"] in {"CONFIRMED", "REFUTED", "INCONCLUSIVE"}
