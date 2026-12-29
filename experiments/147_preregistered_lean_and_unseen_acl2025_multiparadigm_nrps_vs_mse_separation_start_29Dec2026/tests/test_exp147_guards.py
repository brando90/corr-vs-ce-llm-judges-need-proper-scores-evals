#!/usr/bin/env python3
"""Deterministic unit, leak-free, & bug-prevention guards for Exp 147 (ACL 2025 Cultural Familiarity)."""
from __future__ import annotations

import json
from pathlib import Path
import sys
import numpy as np

EXP_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP_DIR / "scripts"))
import analyze_exp147 as mod


def test_indiv_vote_nrps_and_sharp_mean_identity() -> None:
    """Verify D_CDF(Q, H) + U_RPS(H) == exact direct average over individual votes (<1e-14)
    and sharp_mean_matched_pmf preserves expected grade within floor tolerance.
    """
    rng = np.random.default_rng(147)
    N, K = 24, 5
    Q = rng.dirichlet(np.ones(K), size=N)
    cuts = np.arange(K - 1)[None, :]
    direct = np.zeros(N)
    H = np.zeros((N, K))
    for i in range(N):
        R = int(rng.integers(3, 9))
        votes = rng.integers(0, K, size=R)
        for v in votes:
            H[i, v] += 1.0 / R
        cdf_q = np.cumsum(Q[i])[:-1][None, :]
        ind = (votes[:, None] <= cuts).astype(np.float64)
        direct[i] = float(np.mean((cdf_q - ind) ** 2))
    fast = mod.indiv_vote_nrps_from_hist(Q, H)
    assert float(np.max(np.abs(direct - fast))) < 1e-14

    vals = np.arange(5, dtype=np.float64)
    mus = np.array([0.0, 0.42, 1.5, 2.75, 4.0])
    P = mod.sharp_mean_matched_pmf(mus)
    assert np.allclose(P.sum(axis=1), 1.0, atol=1e-12)
    assert np.allclose(P @ vals, mus, atol=2e-5)


def test_manifest_and_ratings_zero_leak_and_balance() -> None:
    manifest = json.loads((EXP_DIR / "data/frozen_items_manifest.json").read_text(encoding="utf-8"))
    ratings = json.loads((EXP_DIR / "data/human_ratings.json").read_text(encoding="utf-8"))
    assert manifest["n_items"] == 200
    assert ratings["n_items"] == 200
    assert manifest["n_prompt_clusters"] == 100
    assert manifest["n_countries"] == 10
    assert manifest["truncation_pct"] == 0.0
    m_ids = [it["item_id"] for it in manifest["items"]]
    r_ids = [it["item_id"] for it in ratings["items"]]
    assert m_ids == r_ids
    assert len(set(m_ids)) == 200
    assert len({it["payload_sha256"] for it in manifest["items"]}) == 200
    for it in manifest["items"]:
        assert "prompt" not in it and "generation" not in it and "payload" not in it
        assert it["strategy_group"] in ("Vanilla", "KB_RAG", "Search_Grounded")
    for it in ratings["items"]:
        assert "prompt" not in it and "generation" not in it and "payload" not in it
        assert sum(it["counts_0to4"]) == it["n_valid_votes"] == len(it["votes_0to4"]) == len(it["rater_hashes"])
        assert it["n_valid_votes"] >= 3


def test_prompt_cluster_splits_disjoint_and_60_40_axis_guard() -> None:
    """Verify 50/50 prompt-cluster splits have 0 prompt overlap and 63-map 60/40 slice is (63, 60)."""
    ratings = json.loads((EXP_DIR / "data/human_ratings.json").read_text(encoding="utf-8"))
    items = ratings["items"]
    splits = mod.generate_stratified_prompt_splits(items, 10, mod.SEED)
    for v_idx, t_idx in splits:
        v_prompts = {items[i]["prompt_cluster_id"] for i in v_idx.tolist()}
        t_prompts = {items[i]["prompt_cluster_id"] for i in t_idx.tolist()}
        assert len(v_prompts) == 50 and len(t_prompts) == 50
        assert len(v_prompts & t_prompts) == 0

    # Mock 6 judges on 3 splits to exercise recalibration & 60/40 axis guard pre-freeze!
    rng = np.random.default_rng(99)
    Q_mock = rng.dirichlet(np.ones(5), size=(6, len(items)))
    H = np.array([np.array(it["counts_0to4"], dtype=np.float64) / float(it["n_valid_votes"]) for it in items])
    votes_list = [np.array(it["votes_0to4"], dtype=np.int64) for it in items]
    recal = mod.run_recalibration_and_margin_gate(
        [f"j{i}" for i in range(6)], Q_mock, H, votes_list, items, splits[:3]
    )
    assert "split_60_40_sp" in recal["exp145_63map_abstention"]


def test_lean_and_numerical_reports_passed() -> None:
    num_rep = json.loads((EXP_DIR / "results/numerical_check_147.json").read_text(encoding="utf-8"))
    assert num_rep["outcome"] == "passed"
    assert num_rep["executed_checks"] == 25000
    assert num_rep["failures"] == 0
    lean_path = EXP_DIR / "results/lean_check_147_report.json"
    if lean_path.exists():
        lean_rep = json.loads(lean_path.read_text(encoding="utf-8"))
        assert lean_rep["outcome"] == "passed"
        assert lean_rep["problems"] == []


def test_post_results_if_present() -> None:
    res_path = EXP_DIR / "results/exp147_results.json"
    if not res_path.exists():
        return
    res = json.loads(res_path.read_text(encoding="utf-8"))
    assert res["n_items"] == 200
    assert res["n_splits"] == 1000
    assert res["n_usable_companies"] >= 3
    assert res["n_usable_judges"] >= 9
    # Recompute Holm-4 on primary_pool_all from p_raw
    p4 = res["primary_pool_all"]["primary_4test_holm"]
    keys = ["vs_mse_sp", "vs_spearman_sp", "vs_pearson_sp", "vs_constant_sp"]
    recomp = mod.holm_adjust([p4[k]["p_raw"] for k in keys])
    for k, ph in zip(keys, recomp):
        assert abs(p4[k]["p_holm"] - ph) < 1e-12
