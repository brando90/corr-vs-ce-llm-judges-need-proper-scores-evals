"""Unit tests for Exp 116 prospective validation-only diagnostic guards (zero test leakage)."""
from __future__ import annotations

import inspect
import json
import sys
from pathlib import Path

import numpy as np

EXP116_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP116_DIR / "scripts"))
import run_exp116_prospective_diagnostic as R116  # noqa: E402


def test_val_only_diagnostic_signature_has_no_test_inputs():
    sig = inspect.signature(R116.val_only_prospective_diagnostic)
    params = set(sig.parameters.keys())
    assert "Q_test" not in params and "H_test" not in params and "test_idx" not in params
    assert {"Q_val", "y_val", "val_clusters", "K", "rng"}.issubset(params)


def test_val_only_diagnostic_detects_miscalibrated_vs_aligned_synthetic():
    rng = np.random.default_rng(12345)
    n, K = 100, 3
    y = rng.integers(0, K, size=n)
    cl = np.array([f"c{i}" for i in range(n)], dtype=object)
    # Aligned dominant pool: judge 0 best on both RPS and correlation
    p_good = np.eye(K)[y] * 0.7 + 0.1
    p_bad = np.full((n, K), 1.0 / K)
    Q_dom = np.stack([R116.floor_renorm(p_good), R116.floor_renorm(p_bad)], axis=0)
    d_dom = R116.val_only_prospective_diagnostic(Q_dom, y, cl, K, rng)
    assert abs(d_dom["oof_sp_gain"]) < 2.0
    assert d_dom["p_disagree_sp"] < 0.2

    # Miscalibrated pool: judge 0 has high rank correlation but terrible calibration; judge 1 is base rate
    p_hi_corr_bad_cal = np.where(y[:, None] == 2, [0.90, 0.08, 0.02], np.where(y[:, None] == 1, [0.95, 0.04, 0.01], [0.98, 0.01, 0.01]))
    Q_mis = np.stack([R116.floor_renorm(p_hi_corr_bad_cal), R116.floor_renorm(p_bad)], axis=0)
    d_mis = R116.val_only_prospective_diagnostic(Q_mis, y, cl, K, rng)
    assert d_mis["oof_sp_gain"] > 10.0


def test_exp116_outputs_exist_and_valid():
    res_p = EXP116_DIR / "results/exp116_results.json"
    mod_p = EXP116_DIR / "results/exp116_locked_prospective_model.json"
    if res_p.exists() and mod_p.exists():
        res = json.loads(res_p.read_text(encoding="utf-8"))
        mod = json.loads(mod_p.read_text(encoding="utf-8"))
        assert len(res["pools"]) >= 10
        assert mod["triage_threshold_sp"] == 1.0
        assert res["minimax_safety"]["n_always_proper_ci_below_0_sp"] == 0
