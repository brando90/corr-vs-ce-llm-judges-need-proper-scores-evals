#!/usr/bin/env python3
"""Deterministic unit & leak-free guards for Exp 146 (D3CODE)."""
from __future__ import annotations

import json
from pathlib import Path
import sys
import numpy as np

EXP_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP_DIR / "scripts"))
import analyze_exp146 as mod


def test_indiv_vote_nrps_identity() -> None:
    """Verify D_CDF(Q, H) + U_RPS(H) == exact direct average over individual votes (<1e-14)."""
    rng = np.random.default_rng(42)
    N, K = 20, 5
    Q = rng.dirichlet(np.ones(K), size=N)
    cuts = np.arange(K - 1)[None, :]
    direct = np.zeros(N)
    H = np.zeros((N, K))
    for i in range(N):
        R = int(rng.integers(10, 40))
        votes = rng.integers(0, K, size=R)
        for v in votes:
            H[i, v] += 1.0 / R
        cdf_q = np.cumsum(Q[i])[:-1][None, :]
        ind = (votes[:, None] <= cuts).astype(np.float64)
        direct[i] = float(np.mean((cdf_q - ind) ** 2))
    fast = mod.indiv_vote_nrps_from_hist(Q, H)
    assert float(np.max(np.abs(direct - fast))) < 1e-14


def test_sharp_mean_matched_exact_mean_and_holm() -> None:
    """Verify sharp_mean_matched_pmf preserves expected grade and Holm adjustment matches exact values."""
    vals = np.arange(5, dtype=np.float64)
    mus = np.array([0.0, 0.37, 1.5, 2.83, 4.0])
    P = mod.sharp_mean_matched_pmf(mus)
    assert np.allclose(P.sum(axis=1), 1.0, atol=1e-12)
    # Within floor_renorm tolerance (5e-6)
    assert np.allclose(P @ vals, mus, atol=1e-4)
    p_adj = mod.holm_adjust([0.002, 0.010, 0.020, 0.500])
    assert np.allclose(p_adj, [0.008, 0.030, 0.040, 0.500], atol=1e-12)


def test_manifest_and_ratings_integrity() -> None:
    manifest = json.loads((EXP_DIR / "data/frozen_items_manifest.json").read_text(encoding="utf-8"))
    ratings = json.loads((EXP_DIR / "data/human_ratings.json").read_text(encoding="utf-8"))
    assert manifest["n_items"] == 300
    assert ratings["n_items"] == 300
    assert manifest["truncation_pct"] == 0.0
    m_ids = [it["item_id"] for it in manifest["items"]]
    r_ids = [it["item_id"] for it in ratings["items"]]
    assert m_ids == r_ids
    assert len(set(m_ids)) == 300
    assert len({it["text_sha256"] for it in manifest["items"]}) == 300
    # Zero raw text inside committed manifest or ratings
    for it in manifest["items"]:
        assert "text" not in it
    for it in ratings["items"]:
        assert "text" not in it
        assert sum(it["counts_0to4"]) == it["n_valid_votes"] == len(it["votes_0to4"]) == len(it["rater_hashes"])
        assert it["n_valid_votes"] >= 10


def test_post_results_if_present() -> None:
    res_path = EXP_DIR / "results/exp146_results.json"
    if not res_path.exists():
        return
    res = json.loads(res_path.read_text(encoding="utf-8"))
    assert res["n_items"] == 300
    assert res["n_splits"] == 1000
    assert res["n_usable_judges"] >= 4
    assert res["secondary_rater_disjoint"]["mean_test_votes_retained_frac"] > 0.90
