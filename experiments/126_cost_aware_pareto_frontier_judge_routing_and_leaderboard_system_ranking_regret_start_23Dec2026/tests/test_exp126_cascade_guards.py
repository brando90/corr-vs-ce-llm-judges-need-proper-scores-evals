"""Guard tests for Experiment 126 (Leaderboard/Cohort Calibration & 20%-Budget Fast->Flagship Cascade)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

EXP126_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP126_DIR / "scripts"))
import run_exp126_cascade as E126  # noqa: E402


def test_cohort_ids_file_is_non_text_and_complete() -> None:
    d = json.loads((EXP126_DIR / "data/exp126_cohort_ids.json").read_text(encoding="utf-8"))
    assert d["no_raw_text"] is True
    assert d["hs2_prompt_len_matched_exact"] is True
    assert len(d["frank_f6_systems"]) == 594
    assert len(set(d["frank_f6_systems"].values())) == 5
    assert len(d["hs3_f6_domain_len"]) == 480
    assert len(set(d["hs3_f6_domain_len"].values())) == 4
    assert len(d["codespec_pools"]) == 159
    assert len(d["hs2_f6_slot_len"]) == 480
    assert len(set(d["hs2_f6_slot_len"].values())) == 4


def test_cohort_metrics_exact_recovery_and_bias_detection() -> None:
    # Two cohorts: g0 true mean = 0.2, g1 true mean = 0.8 (K=2)
    h = np.array([[0.8, 0.2], [0.8, 0.2], [0.2, 0.8], [0.2, 0.8]])
    coh = np.array(["g0", "g0", "g1", "g1"], dtype=object)
    m0, p0, o0 = E126.cohort_metrics(h, h, coh, K=2)
    assert m0 == 0.0 and p0 == 0.0 and o0 == 100.0
    # Shifted judge: predicts [0.5, 0.5] for g0 (+0.3 bias) and [0.1, 0.9] for g1 (+0.1 bias)
    q_shift = np.array([[0.5, 0.5], [0.5, 0.5], [0.1, 0.9], [0.1, 0.9]])
    m1, p1, o1 = E126.cohort_metrics(q_shift, h, coh, K=2)
    assert m1 > 20.0 and p1 > 20.0 and o1 == 100.0


def test_cascade_20_risk_exact_routing_and_budget() -> None:
    # 5 items: budget 0.20 -> k = floor(1.0) = 1 item routed (highest u_fast = item 3)
    rps_fast = np.array([0.1, 0.1, 0.1, 0.9, 0.1])
    rps_flag = np.array([0.1, 0.1, 0.1, 0.0, 0.1])
    u_fast = np.array([0.05, 0.05, 0.05, 0.25, 0.05])
    routed, rand = E126.cascade_20_risk(rps_fast, rps_flag, u_fast, budget=0.20)
    assert abs(routed - 0.08) < 1e-12
    # Random routes 1/5 of items: 0.8 * 0.26 + 0.2 * 0.08 = 0.224
    assert abs(rand - 0.224) < 1e-12
    assert routed < rand


def test_split_fast_flagship_exogenous_and_disjoint() -> None:
    cs = E126.load_codespec_pool()
    fast, flag = E126.split_fast_flagship_indices(cs)
    assert len(fast) == 7 and len(flag) == 4
    assert set(fast).isdisjoint(set(flag))
