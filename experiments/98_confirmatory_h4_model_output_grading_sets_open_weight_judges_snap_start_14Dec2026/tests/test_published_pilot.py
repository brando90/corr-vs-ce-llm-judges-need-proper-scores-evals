"""Verify the archived pilot and recompute point estimates with committed vote counts."""
import gzip
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import exp98_lib as scoring
import exp98_pilot_lib as pilot


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def test_published_pilot():
    result = json.loads((ROOT / "pilot/results/pilot_results.json").read_bytes())
    audit = json.loads((ROOT / "pilot/forecast_progress_12-16-2026.json").read_bytes())
    assert result["mode"] == "real-pilot" and result["elicitation_gate"]["passes"]
    pilot.validate_results_schema(result)
    for file, expected in result["code_sha256"].items():
        assert digest((ROOT / "scripts" / file).read_bytes()) == expected
    gz = (ROOT / "manifest/task_manifest.jsonl.gz").read_bytes()
    assert digest(gz) == result["frozen_manifest_sha256"]
    tasks = [r for r in map(json.loads, gzip.decompress(gz).splitlines()) if r["split"] == "pilot"]
    ids = {r["task_id"] for r in tasks}
    assert len(ids) == len(tasks) == 880
    judges = result["judges"]
    assert set(judges) == set(audit["models"]) and len(judges) == audit["registered_completed"] == 7
    records = {}
    for name in judges:
        filename = name.replace("/", "__") + ".jsonl.gz"
        raw = gzip.decompress((ROOT / "pilot/forecasts_12-16-2026" / filename).read_bytes())
        assert digest(raw) == audit["models"][name]["sha256"]
        rows = list(map(json.loads, raw.splitlines()))
        records[name] = {row["id"]: row for row in rows}
        assert len(rows) == len(ids) and set(records[name]) == ids
    n_scores = 0
    for dataset, saved in result["sets"].items():
        subset = sorted((t for t in tasks if t["set"] == dataset), key=lambda t: t["task_id"])
        assert len(subset) == saved["n_tasks"]
        assert len({t["group_id"] for t in subset}) == saved["n_groups"]
        probs = []
        for judge in judges:
            rows = [records[judge][t["task_id"]] for t in subset]
            assert all(r["judge"] == judge and r["set"] == dataset for r in rows)
            p = np.asarray([r["p_raw"] for r in rows], float)
            assert p.shape == (len(rows), saved["K"]) and np.isfinite(p).all() and (p >= 0).all()
            np.testing.assert_allclose(p.sum(1), 1, rtol=0, atol=1e-6)
            mass = np.median([r["cand_mass"] for r in rows])
            assert mass == saved["median_cand_mass"][judge] and mass >= pilot.MASS_GATE
            probs.append(p)
        gate = saved["dominance_gate"]
        assert gate["draws"] == 2000 and gate["undefined_draws"] == 0
        assert max(gate["joint_share"]) == gate["top_joint_share"] < gate["threshold"] == 0.9
        assert gate["status"] == "NON-DOMINANT"
        if dataset == "summeval_consistency":
            # Only hashes of these private counts are distributed.
            assert all(t["counts"] is None for t in subset)
            continue
        votes = np.array([t["counts"] for t in subset], float)
        assert votes.sum() == saved["n_votes"]
        np.testing.assert_array_equal(votes.sum(0), saved["human_vote_histogram"])
        h = votes / votes.sum(1, keepdims=True)
        q = scoring.floor_probs(np.stack(probs, axis=1))
        metrics = pilot.per_item_metrics(q, h)
        human_mean = h @ np.arange(h.shape[1], dtype=float)
        # Ties on HelpSteer2 can split differently across BLAS implementations.
        # Verify the local means before using the exact Linux replay for ranking.
        rank_means = human_mean
        if dataset == "helpsteer2":
            stored = json.loads((ROOT / "pilot/results/helpsteer2_mean_replay.json").read_bytes())
            rank_means = np.asarray(stored["means"], float)
            np.testing.assert_allclose(human_mean, rank_means, rtol=0, atol=1e-15)
        for i, judge in enumerate(judges):
            columns = [metrics[k][:, i].mean() for k in ("rps", "ce", "tvd")]
            spearman = scoring.rank_corr(metrics["xm"][:, i], rank_means)
            pearson = scoring.rank_corr(metrics["xm"][:, i], human_mean, pearson=True)
            columns.extend((spearman, pearson))
            reference = [saved["judges"][judge][k] for k in pilot.METRIC_ORDER]
            np.testing.assert_allclose(columns, reference, rtol=0, atol=1e-12)
            n_scores += len(columns)
    assert n_scores == 70
    assert result["decision"]["status"] == "PILOT_PASSED_non_dominant_on_all_three_sets"
