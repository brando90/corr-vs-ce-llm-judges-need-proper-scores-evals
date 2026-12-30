"""Recheck registration, text-free exports and identities against the original manifest."""
import gzip
import hashlib
import json
import numpy as np
from pathlib import Path
import importlib.util

ROOT = Path(__file__).resolve().parent


def module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / f"{name}.py")
    obj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj


def test_locked_plan_and_encoding():
    assert hashlib.sha256((ROOT / "PREREG.md").read_bytes()).hexdigest() == (
        "20bc61ae02e4267d25f73a0c4bd05cda9f9491d1bf08644f3a02e366ad09c532")
    prep, forecast = module("prepare"), module("forecast")
    assert prep.grade(["NoE"]) == 0
    assert prep.grade(["GramE", "GramE"]) == 1
    assert prep.grade(["CorefE", "LinkE", "EntE"]) == 2
    assert len(forecast.ROSTER) == 5
    assert forecast.TEMPLATE.format(article="a", summary="b", sentence="c").endswith(
        "Target sentence:\nc\nReply with exactly one digit: 0, 1, or 2.")


def test_frozen_records():
    manifest = next(ROOT.parent.glob("109_*/manifest/task_manifest.jsonl.gz"))
    receipt = json.loads((ROOT/"data_receipt.json").read_text())
    assert receipt["manifest_sha256"] == hashlib.sha256(manifest.read_bytes()).hexdigest()
    with gzip.open(manifest, "rt") as f:
        ids = {json.loads(line)["task_id"] for line in f}
    assert len(ids) == 1235
    for i, (name, revision) in enumerate(module("forecast").ROSTER):
        data = (ROOT/"forecasts"/f"{i}.jsonl").read_bytes()
        meta = json.loads((ROOT/"forecasts"/f"{i}.json").read_text())
        assert (meta["model"], meta["revision"]) == (name, revision)
        assert meta["input_digest"] == receipt["prompts_sha256"]
        assert meta["sha256"] == hashlib.sha256(data).hexdigest()
        rows = [json.loads(line) for line in data.splitlines()]
        assert len(rows) == meta["records"] == len(ids)
        assert {row["task_id"] for row in rows} == ids
        assert all(set(row) == {"logits", "tokens", "task_id"} for row in rows)
        assert sum(row["tokens"] for row in rows) == meta["input_tokens"]
        assert [(r["tokens"], r["task_id"]) for r in rows] == sorted(
            (r["tokens"], r["task_id"]) for r in rows)
        z = np.asarray([row["logits"] for row in rows])
        assert z.shape == (len(ids), 3) and np.isfinite(z).all()


def test_report_reconciles():
    data = json.loads((ROOT/"results.json").read_text())
    assert data["valid_forecasts"] == 6175
    assert data["models"] == [m[0] for m in module("forecast").ROSTER]
    for s, n in (("train", 49), ("validation", 100), ("test", 98)):
        row = data["splits"][s]
        assert row["articles"] == n and row["items"] == n * 5
        assert row["votes"] == sum(row["grade_counts"]) == n * 15
    for pool in ("raw", "calibrated"):
        p = data[pool]
        assert p["binary_control"]["failures"] == 0 and p["binary_control"]["checks"] == 18525
        risks = np.asarray([r["test_nrps"] for r in p["candidates"]])
        policies = p["selectors"]
        for name, row in policies.items():
            if name != "constant":
                picks = [int(x) for x in row["picks_zero_based"]]
                assert len(picks) == 2000
                assert np.bincount(picks, minlength=5).tolist() == row["selection_counts"]
                assert abs(risks[picks].mean() - row["test_nrps"]) < 2e-10
            if name != "nrps":
                contrast = p["contrasts"][name]
                d = row["test_nrps"] - policies["nrps"]["test_nrps"]
                assert abs(d - contrast["delta_nrps"]) < 2e-10
                assert abs(100*d/policies["constant"]["test_nrps"]-contrast["skill_points"]) < 1e-6
    tests = sorted(data["calibrated"]["contrasts"].values(), key=lambda x: x["p_raw"])
    last = 0.
    for i, r in enumerate(tests):
        last = min(1., max(last, (4-i)*r["p_raw"]))
        assert abs(last-r["p_holm"]) < 3e-10


def test_malformed_unselected_sentence_is_rejected():
    import pytest
    check = module("prepare").check_annotations
    ok = {f"annotator_{i}": ["NoE"] for i in range(3)}
    check(["A.", "B."], [ok, ok])
    for broken in [None, {}, {"annotator_0": ["NoE"]}, {**ok, "annotator_1": []}]:
        with pytest.raises(ValueError):
            check(["A.", "B."], [ok, broken])
    with pytest.raises(ValueError):
        check(["A.", "B."], [ok])
