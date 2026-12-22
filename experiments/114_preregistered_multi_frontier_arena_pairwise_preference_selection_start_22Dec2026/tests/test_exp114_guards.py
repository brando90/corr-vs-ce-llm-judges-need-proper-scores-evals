"""Unit tests for Exp 114 guards covering all pre-freeze review findings."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pytest

EXP114_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP114_DIR / "scripts"))

import elicit_frontier_exp114 as E114  # noqa: E402
import run_exp114 as R114  # noqa: E402


def test_verdict_boundaries_and_mutual_exclusivity():
    pos = {"mean": 4.0, "lo": 2.0, "hi": 6.0, "p_holm": 0.004}
    exact_margin = {"mean": 0.6, "lo": 0.1, "hi": 1.0, "p_holm": 0.049}
    exact_p05 = {"mean": 2.0, "lo": 0.1, "hi": 4.0, "p_holm": 0.05}
    neg_sig = {"mean": -2.0, "lo": -4.0, "hi": -0.5, "p_holm": 0.01}
    below_margin = {"mean": 0.5, "lo": 0.1, "hi": 0.999, "p_holm": 0.02}
    nonfin = {"mean": float("nan"), "lo": 0.0, "hi": 2.0, "p_holm": 0.01}

    assert R114.apply_verdict(pos, pos) == "CONFIRMED"
    assert R114.apply_verdict(pos, exact_margin) == "CONFIRMED"
    assert R114.apply_verdict(pos, exact_p05) == "INCONCLUSIVE"
    assert R114.apply_verdict(pos, neg_sig) == "REFUTED"
    assert R114.apply_verdict(pos, below_margin) == "REFUTED"
    assert R114.apply_verdict(pos, nonfin) == "INCONCLUSIVE"


def test_strict_simplex_rejects_booleans_and_duplicates():
    assert E114.validate_simplex_k3([True, False, False]) is None
    assert R114.validate_simplex_k3([True, False, False]) is None
    assert E114.validate_simplex_k3([0.5, 0.25, 0.25]) == [0.5, 0.25, 0.25]
    raw = '[{"id":"a","p":[true,false,false]},{"id":"b","p":[0.5,0.2,0.3]},{"id":"b","p":[0.1,0.1,0.8]}]'
    got = E114.parse_json_batch(raw, {"a", "b"})
    assert list(got.keys()) == ["b"]
    assert got["b"] == [0.5, 0.2, 0.3]


def test_expanded_aurc_matches_replicated_observations():
    q = np.array([[0.9, 0.05, 0.05], [0.6, 0.2, 0.2]])
    y = np.array([0, 2])  # first correct (err=0), second wrong (err=1)
    mult = np.array([2, 1])
    # Expanded sorted errors: [0, 0, 1] -> cum risks [0/1, 0/2, 1/3] -> mean = 1/9
    assert R114.expanded_aurc(q, y, mult) == pytest.approx(1.0 / 9.0)


def test_linear_kappa_and_cv5_recal():
    y = np.array([0, 0, 1, 1, 2, 2])
    assert R114.linear_cohen_kappa(y, y, k=3) == pytest.approx(1.0)
    rng = np.random.default_rng(42)
    yv = rng.integers(0, 3, size=100)
    hv = np.eye(3)[yv]
    log_q = np.log(R114.floor_renorm(rng.dirichlet([1.0, 1.0, 1.0], size=100)))
    for mode in ("1p", "2p"):
        v = R114.cv_oof_recal_nrps(log_q, yv, hv, mode=mode, n_folds=5)
        assert 0.0 <= v <= 1.0


def test_verify_freeze_rejects_uncommitted_files(tmp_path: Path):
    with pytest.raises(RuntimeError):
        R114.verify_freeze(tmp_path)
    (tmp_path / "REGISTRATION.json").write_text(json.dumps({"registration_commit": "0" * 40}), encoding="utf-8")
    with pytest.raises(RuntimeError):
        R114.verify_freeze(tmp_path)


def test_exp114c_frontier6_preserves_frozen_exp114():
    reg = R114.verify_freeze(EXP114_DIR)
    p = EXP114_DIR / "exp114c_frontier6_sensitivity/exp114c_results.json"
    assert p.exists()
    d = json.loads(p.read_text(encoding="utf-8"))
    assert d["frozen_exp114_intact"] is True
    assert d["frozen_exp114_registration_commit"] == reg["registration_commit"]
    assert d["headline_verdict_n100"] == "REFUTED"
    assert len(d["valid_counts"]) == 6
    assert all(v == 540 for v in d["valid_counts"].values())
