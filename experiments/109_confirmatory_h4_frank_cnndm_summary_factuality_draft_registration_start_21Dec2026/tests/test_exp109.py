"""Unit tests for Exp 109 (4-test Holm verdict, article-disjoint splits, canonical NoE & ignore-GramE)."""
from __future__ import annotations

import sys
from pathlib import Path
import numpy as np

EXP109_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP109_DIR / "scripts"))
import exp109_lib as L
import run_exp109 as R
import build_manifest109 as B


def test_four_test_holm_verdict_rules():
    pos = {"mean": 12.0, "lo": 5.0, "hi": 20.0, "p": 0.002}
    wide = {"mean": 3.0, "lo": -1.0, "hi": 7.0, "p": 0.25}
    tiny = {"mean": 0.2, "lo": -0.3, "hi": 0.8, "p": 0.50}
    neg = {"mean": -6.0, "lo": -10.0, "hi": -2.0, "p": 0.002}
    k = [
        (L.PRIMARY_SET, "as_is|spearman"),
        (L.PRIMARY_SET, "as_is|pearson"),
        (L.PRIMARY_SET, "recal|spearman"),
        (L.PRIMARY_SET, "recal|pearson"),
    ]
    assert L.verdict({k[0]: pos, k[1]: pos, k[2]: pos, k[3]: pos}) == ("CONFIRMED", None)
    assert L.verdict({k[0]: pos, k[1]: pos, k[2]: wide, k[3]: wide}) == ("INCONCLUSIVE", "as-is-only")
    assert L.verdict({k[0]: pos, k[1]: pos, k[2]: tiny, k[3]: pos}) == ("REFUTED", None)
    assert L.verdict({k[0]: neg, k[1]: pos, k[2]: pos, k[3]: pos}) == ("REFUTED", None)
    assert L.final_verdict("REFUTED", None, "DOMINATED") == ("INCONCLUSIVE", "REFUTED-but-dominated")


def test_grame_rule_and_synthetic_pipeline():
    sents = [
        {"annotator_0": ["NoE"], "annotator_1": ["GramE"], "annotator_2": ["EntE"]},
        {"annotator_0": ["NoE"], "annotator_1": ["NoE"], "annotator_2": ["NoE"]},
    ]
    assert B.annotator_summary_votes(sents, ignore_grame=False) == [2, 1]
    assert B.annotator_summary_votes(sents, ignore_grame=True) == [1, 2]

    rng = np.random.default_rng(109)
    G, m, J = 40, 5, 4
    N = G * m
    groups = np.repeat(np.arange(G), m)
    P = L.floor_probs(rng.dirichlet([1.0, 1.0], size=(N, J)))
    C = rng.multinomial(3, [0.4, 0.6], size=N).astype(float)
    res = R.run_analysis(P, C, groups, [f"j{i}" for i in range(J)], reps=10, splits=5, n=20, seed=7, workers=1)
    assert res["verdict"] in {"CONFIRMED", "REFUTED", "INCONCLUSIVE"}
    assert set(res["primary_4test_holm"].keys()) == {"as_is|pearson", "as_is|spearman", "recal|pearson", "recal|spearman"}
    assert set(res["secondary_ce"].keys()) == {"as_is|pearson", "as_is|spearman", "recal|pearson", "recal|spearman"}
    assert set(res["secondary_tvd"].keys()) == {"as_is|pearson", "as_is|spearman", "recal|pearson", "recal|spearman"}


def test_constant_forecasts_fail_pilot_dominance_readiness():
    # Constant forecasts -> undefined correlations in all draws -> readiness_failure must NOT pass pilot
    N, J = 20, 4
    groups = np.repeat(np.arange(4), 5)
    P = np.full((N, J, 2), 0.5)
    C = np.tile([2.0, 1.0], (N, 1))
    gate = L.dominance_gate(P, C, groups, draws=20, seed=1)
    assert gate["status"] == "readiness_failure"
