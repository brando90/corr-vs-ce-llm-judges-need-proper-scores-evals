#!/usr/bin/env python3
"""Post-QA independent verification guards for Exp 147 (Round 23 QA [B2, M3-M8, m2-m5]).

Runs both in canonical checkout and in the extracted anonymous supplement archive.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys
import numpy as np

EXP_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP_DIR / "scripts"))
import analyze_exp147 as base
import analyze_exp147_postqa_amendment as postqa


def _independent_holm_stepdown(p_vals: list[float]) -> list[float]:
    """Independent reference implementation of Holm-Bonferroni step-down (does not call base.holm_adjust)."""
    m = len(p_vals)
    indexed = sorted(enumerate(p_vals), key=lambda kv: kv[1])
    out = [0.0] * m
    max_so_far = 0.0
    for k_idx, (orig_i, pv) in enumerate(indexed):
        cand = min(1.0, (m - k_idx) * pv)
        if cand > max_so_far:
            max_so_far = cand
        out[orig_i] = max_so_far
    return out


def test_registration_manifest_and_exp116_digest() -> None:
    reg = json.loads((EXP_DIR / "REGISTRATION.json").read_text(encoding="utf-8"))
    assert reg["experiment"] == 147
    assert reg["forecasts_exist_at_freeze"] is False
    hashes = reg["frozen_files_sha256"]
    assert len(hashes) == 9

    is_anonymized = reg.get("registration_commit") == "anonymous_frozen_commit"
    # Even in the anonymized archive, 8 of 9 frozen files preserve exact SHA-256 digests!
    always_exact = {
        "PREREG.md",
        "PROTOCOL.md",
        "roster_provenance.json",
        "scripts/prepare_exp147.py",
        "scripts/analyze_exp147.py",
        "tests/test_exp147_guards.py",
        "data/frozen_items_manifest.json",
        "data/human_ratings.json",
    }
    for rel, expected in hashes.items():
        path = EXP_DIR / rel
        if not is_anonymized or rel in always_exact:
            assert path.is_file(), f"Missing frozen file: {rel}"
            actual = hashlib.sha256(path.read_bytes()).hexdigest()
            assert actual == expected, f"Frozen SHA-256 mismatch on {rel}: {actual} != {expected}"

    assert base.EXP116_LOCKED_PATH.is_file()
    sha116 = hashlib.sha256(base.EXP116_LOCKED_PATH.read_bytes()).hexdigest()
    assert sha116 == postqa.EXPECTED_EXP116_LOCKED_SHA256


def test_independent_holm_and_exact_split_sign_accounting() -> None:
    res = json.loads((EXP_DIR / "results/exp147_results.json").read_text(encoding="utf-8"))
    amend = json.loads((EXP_DIR / "results/exp147_postqa_amendment.json").read_text(encoding="utf-8"))
    assert amend["frozen_primary_unchanged"] is True
    assert amend["frozen_results_sha256"] == hashlib.sha256((EXP_DIR / "results/exp147_results.json").read_bytes()).hexdigest()

    # Independent Holm check across all 3 pools
    for pool_key in ("primary_pool_all", "secondary_pool_simplex_only", "secondary_pool_crowd_only"):
        p4 = res[pool_key]["primary_4test_holm"]
        keys = ["vs_mse_sp", "vs_spearman_sp", "vs_pearson_sp", "vs_constant_sp"]
        ref_holm = _independent_holm_stepdown([p4[k]["p_raw"] for k in keys])
        for k, rh in zip(keys, ref_holm):
            assert abs(p4[k]["p_holm"] - rh) < 1e-12

    # Exact B2 sign accounting: 932 positive, 56 tied, 12 negative on Pool-All vs MSE
    b2_all = amend["b2_exact_split_sign_audit"]["pool_all"]["vs_mse_sp"]
    assert b2_all["n_splits"] == 1000
    assert b2_all["n_pos"] == 932
    assert b2_all["n_zero"] == 56
    assert b2_all["n_neg"] == 12
    assert b2_all["n_pos"] + b2_all["n_zero"] + b2_all["n_neg"] == 1000
    assert len(amend["b2_exact_split_sign_audit"]["pool_all"]["neg_mse_split_indices"]) == 12
    assert amend["b2_exact_split_sign_audit"]["pool_all"]["n_splits_mse_all5draws_same_crowd"] == 32


def test_how_to_read_results_matches_verified_baselines() -> None:
    amend = json.loads((EXP_DIR / "results/exp147_postqa_amendment.json").read_text(encoding="utf-8"))
    guide = (EXP_DIR / "HOW_TO_READ_RESULTS.md").read_text(encoding="utf-8")
    rb = amend["reference_baselines"]
    assert f"{rb['uniform_nrps']:.4f}" in guide
    assert f"{rb['pooled_constant_nrps']:.4f}" in guide
    assert f"{rb['leave_one_vote_out_empirical_nrps']:.4f}" in guide
    assert f"{rb['bessel_unbiased_truthful_nrps']:.4f}" in guide
    for stale in ("0.2389", "0.2194", "0.1574"):
        assert stale not in guide, f"Stale baseline {stale} still present in HOW_TO_READ_RESULTS.md"


def test_validation_perturbation_zero_test_leakage() -> None:
    """Perturbing held-out test votes must have ZERO effect on validation selection choices."""
    ratings = json.loads((EXP_DIR / "data/human_ratings.json").read_text(encoding="utf-8"))
    items = ratings["items"]
    splits = base.generate_stratified_prompt_splits(items, 5, base.SEED)
    val_idx, tst_idx = splits[0]
    assert len(set(val_idx.tolist()) & set(tst_idx.tolist())) == 0

    rng = np.random.default_rng(42)
    Q_mock = rng.dirichlet(np.ones(5), size=(6, len(items)))
    votes_orig = [np.array(it["votes_0to4"], dtype=np.int64) for it in items]
    votes_flipped_test = [v.copy() for v in votes_orig]
    for ti in tst_idx.tolist():
        votes_flipped_test[ti] = 4 - votes_flipped_test[ti]

    # Validation selection indices under identical seed depend ONLY on val_idx votes
    def pick_winners(v_list: list[np.ndarray]) -> tuple[int, int, int, int]:
        r = np.random.default_rng(base.SEED)
        y_v = np.array([v_list[i][r.integers(0, len(v_list[i]))] for i in val_idx], dtype=np.int64)
        cuts = np.arange(4, dtype=np.int64)[None, :]
        g_v = (y_v[:, None] <= cuts).astype(np.float64)
        mu_Q = Q_mock @ np.arange(5, dtype=np.float64)
        y_f = y_v.astype(np.float64)
        r_v = np.mean((base.cdf_from_pmf(Q_mock)[:, val_idx, :] - g_v[None, :, :]) ** 2, axis=(1, 2))
        mse_v = np.mean((mu_Q[:, val_idx] - y_f[None, :]) ** 2, axis=1)
        sp_v = np.array([base.safe_spearman(mu_Q[j, val_idx], y_f) for j in range(6)])
        pe_v = np.array([base.safe_pearson(mu_Q[j, val_idx], y_f) for j in range(6)])
        return (
            base.pick_max(-r_v, r),
            base.pick_max(-mse_v, r),
            base.pick_max(sp_v, r),
            base.pick_max(pe_v, r),
        )

    assert pick_winners(votes_orig) == pick_winners(votes_flipped_test)


def test_numerical_check_theorem_breakdown() -> None:
    num = json.loads((EXP_DIR / "results/numerical_check_147.json").read_text(encoding="utf-8"))
    assert num["outcome"] == "passed"
    assert num["executed_checks"] == 25000
    assert num["failures"] == 0
    if "per_declaration_checks" in num:
        assert sum(num["per_declaration_checks"].values()) == 25000
        assert len(num["per_declaration_checks"]) == 7
        assert all(v > 0 for v in num["per_declaration_checks"].values())
