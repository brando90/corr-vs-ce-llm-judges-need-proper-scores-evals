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


def test_verify_freeze_and_pilot_provenance(tmp_path):
    import json
    import pytest

    # Unfrozen / missing REGISTRATION.json must fail closed
    with pytest.raises(ValueError, match="missing"):
        L.verify_freeze(tmp_path, expected_commit="a" * 40)

    # Create valid mini frozen tree (test full required_files enforcement + custom subset)
    (tmp_path / "pilot").mkdir()
    f1 = tmp_path / "pilot/token_stats.json"
    f1.write_text('{"ok": true}\n', encoding="utf-8")
    reg = {
        "registration_commit": "a" * 40,
        "files_sha256": {"pilot/token_stats.json": L.sha256_file(f1)},
    }
    (tmp_path / "REGISTRATION.json").write_text(json.dumps(reg), encoding="utf-8")
    # Default REQUIRED_FROZEN_FILES must reject incomplete manifest
    with pytest.raises(ValueError, match="missing required frozen files"):
        L.verify_freeze(tmp_path, expected_commit="a" * 40)
    assert L.verify_freeze(tmp_path, expected_commit="a" * 40, required_files=("pilot/token_stats.json",))["registration_commit"] == "a" * 40

    # Tampering fails closed
    f1.write_text('{"ok": false}\n', encoding="utf-8")
    with pytest.raises(ValueError, match="hash verification failed"):
        L.verify_freeze(tmp_path, expected_commit="a" * 40, required_files=("pilot/token_stats.json",))

    # Pilot provenance rejects commit mismatch, missing judge, and tampered forecast file
    pf = tmp_path / "j0.jsonl"
    pf.write_text('{"task_id": "t1"}\n', encoding="utf-8")
    pr = {
        "registration_commit": "a" * 40,
        "decision": {"status": "PILOT_PASSED_non_dominant_pooled"},
        "forecast_sha256": {"j0": L.sha256_file(pf)},
    }
    R.verify_pilot_provenance(pr, expected_commit="a" * 40, pilot_forecasts_dir=tmp_path, expected_judges=["j0"])
    with pytest.raises(SystemExit):
        R.verify_pilot_provenance(pr, expected_commit="a" * 40, pilot_forecasts_dir=tmp_path, expected_judges=["j0", "j1"])
    with pytest.raises(SystemExit):
        R.verify_pilot_provenance(pr, expected_commit="b" * 40, pilot_forecasts_dir=tmp_path, expected_judges=["j0"])
    pf.write_text('{"task_id": "tampered"}\n', encoding="utf-8")
    with pytest.raises(SystemExit):
        R.verify_pilot_provenance(pr, expected_commit="a" * 40, pilot_forecasts_dir=tmp_path, expected_judges=["j0"])


def test_launch109_gpu_ledger_fail_closed(tmp_path):
    import subprocess
    launch = (EXP109_DIR / "pilot/launch109.sh").read_text(encoding="utf-8")
    start = launch.index("import datetime, os, sys")
    end = launch.index("PYEOF", start)
    parser_code = launch[start:end]
    def run_parser(ledger_path, only="", mode="allow_missing"):
        return subprocess.run([sys.executable, "-c", parser_code, str(ledger_path), only, mode], capture_output=True, text=True)
    good = tmp_path / "good.tsv"
    good.write_text("START\tpilot\tj1\t2026-12-22T10:00:00-06:00\nEND\tpilot\tj1\t2026-12-22T10:00:00-06:00\t2026-12-22T10:02:00-06:00\t120\n", encoding="utf-8")
    r = run_parser(good, "pilot", "require_exists")
    assert r.returncode == 0 and r.stdout.strip() == "120"
    unmatched = tmp_path / "unmatched.tsv"
    unmatched.write_text("START\tpilot\tj1\t2026-12-22T10:00:00-06:00\n", encoding="utf-8")
    assert run_parser(unmatched).returncode != 0
    neg = tmp_path / "neg.tsv"
    neg.write_text("START\tpilot\tj1\t2026-12-22T10:00:00-06:00\nEND\tpilot\tj1\t2026-12-22T10:00:00-06:00\t2026-12-22T10:02:00-06:00\t-300\n", encoding="utf-8")
    assert run_parser(neg).returncode != 0
    bad = tmp_path / "bad.tsv"
    bad.write_text("BOGUS\tpilot\tj1\t2026-12-22T10:00:00-06:00\n", encoding="utf-8")
    assert run_parser(bad).returncode != 0
    assert run_parser(tmp_path / "missing.tsv", "pilot", "require_exists").returncode != 0
