#!/usr/bin/env python3
"""Guard tests for Exp 144 (Preregistered Unconfounded Unseen HANNA Frontier Study)."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

EXP_DIR = Path(__file__).resolve().parents[1]


def test_exp144_registration_hashes_intact():
    reg = json.loads((EXP_DIR / "REGISTRATION.json").read_text(encoding="utf-8"))
    assert reg["forecasts_exist_at_freeze"] is False
    for rel, expected_sha in reg["hashes"].items():
        actual_sha = hashlib.sha256((EXP_DIR / rel).read_bytes()).hexdigest()
        assert actual_sha == expected_sha, f"Frozen artifact modified: {rel}"


def test_exp144_results_complete_and_valid():
    res = json.loads((EXP_DIR / "results/exp144_results.json").read_text(encoding="utf-8"))
    assert res["n_items"] == 288
    assert res["n_prompt_clusters"] == 96
    assert res["n_splits"] == 200
    assert res["n_usable_judges"] >= 4
    for key in ("vs_spearman_sp", "vs_pearson_sp", "vs_mse_sp", "vs_constant_sp"):
        assert "p_holm" in res["primary_n100_unconditional"][key]
    assert res["verdict_relative_vs_corr"] in {"CONFIRMED", "INCONCLUSIVE", "REFUTED"}
    assert res["verdict_vs_constant"] in {"BEATS_CONSTANT", "DOES_NOT_BEAT_CONSTANT"}
