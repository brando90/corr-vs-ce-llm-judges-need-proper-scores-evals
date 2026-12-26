"""Exercise synthetic judge forecasts and public aggregate reports. Never read study labels."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
import pytest

PAPER = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PAPER / "scripts"))
import build_review_supplement as review
sys.path.pop(0)


def line(**row):
    return (json.dumps(row)+"\n").encode()


def forecasts(tmp, rng, ids, items, models):
    roster = review.decode((tmp/"roster.json").read_bytes())
    (tmp/"predictions").mkdir()
    for i in models:
        p = rng.dirichlet(np.ones(5), size=len(ids))
        data = b"".join(line(id=key, p=v.tolist(), mass=.1 if k == 0 else .85, tokens=42)
                        for k, (key, v) in enumerate(zip(ids, p)))
        (tmp/f"predictions/{i}.jsonl").write_bytes(data)
        meta = dict(pin=roster[int(i)], model_index=int(i), prompt_sha256=review.digest(items),
                    weights_manifest_sha256=review.digest(b"fixture"), torch="2.1", transformers="4", python="3",
                    device="cuda", accelerator="fixture", threads=1, peak_bytes=None, batch=1, template=True,
                    digit_ids=list(range(5)), context=400, dtype="bfloat16", seconds=1., output_sha256=review.digest(data))
        (tmp/f"predictions/{i}.json").write_bytes(line(**meta))


def fixtures(tmp):
    """Create disposable, synthetic forecast and score records under a test directory."""
    src = review.base.REPO_DIR / review.NEW[138]
    tmp.mkdir(exist_ok=True)
    for name in review.ADD[138]:
        if not name.startswith("predictions/") and name not in ("lock.json", "scores.json"):
            (tmp/name).write_bytes((src/name).read_bytes())
    spec = importlib.util.spec_from_file_location("synthetic", tmp/"analyze.py")
    a = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(a)
    manifest = review.decode((tmp/"prep_manifest.json").read_bytes())
    ids = [a.sha(f"test item {i}".encode()) for i in range(600)]
    rng = np.random.default_rng(5)
    external = tmp/"external"
    external.mkdir()
    splits = ["val"]*100+["cal"]*100+["test"]*400
    items = b"".join(line(id=k, split=s) for k, s in zip(ids, splits))
    votes = [line(id=k, votes=v) for k,v in zip(ids, rng.integers(5, size=(600,3)).tolist())]
    (external/"items.jsonl").write_bytes(items)
    (external/"votes.jsonl").write_bytes(b"".join(votes))
    manifest["output_sha256"] = {"items.jsonl": a.sha(items), "votes.jsonl": a.sha(b"".join(votes))}
    pins = {}
    for n, rows in [("val.jsonl", votes[:100]), ("cal.jsonl", votes[100:200]), ("test.jsonl", votes[200:])]:
        blob = b"".join(rows)
        pins[n] = a.sha(blob)
        (external/n).write_bytes(blob)
    (external/"vote_hashes.json").write_bytes(a.canonical(pins))
    (tmp/"vote_hashes.json").write_bytes(a.canonical(pins))
    (tmp/"prep_manifest.json").write_bytes(a.canonical(manifest))
    forecasts(tmp, rng, ids, items, review.MODELS)
    for action in ("lock", "score"):
        a.run(action, external, tmp/"predictions", tmp)
    return {n:(tmp/n).read_bytes() for n in review.ADD[138]}


def test_prediction_hashes_and_scoring(tmp_path):
    files = fixtures(tmp_path)
    review.audit138(files)
    for key in ("analyze.py", "predictions/11.jsonl", "lock.json"):
        with pytest.raises(ValueError):
            review.audit138({**files, key:files[key]+b" "})
    scores = json.loads(files["scores.json"])
    scores["primary"]["constant_minus_rps"]["rps_points"]["value"] += 1
    with pytest.raises(ValueError, match="contrast"):
        review.audit138({**files, "scores.json":json.dumps(scores).encode()})


def test_no_nonforecast_or_private_payloads():
    row = dict(p=[.2]*5, id="a"*64, mass=1., tokens=8)
    for extra in ({"label":4}, {"prompt":"stub"}, {"mass":-1}, {"p":[.5]*5}, {"tokens":[1]}):
        with pytest.raises(ValueError):
            review.prediction_rows(json.dumps({**row, **extra}).encode(), 1)
    for extra in ({"hostname":"stub"}, {"votes":[1,2]}, {"records":list(range(400))}):
        with pytest.raises(ValueError):
            review.reject_private({"outer":extra})


def test_mixed_results_and_links():
    names = [review.base._anonymized_arcname(p) for p in review.base.CURATED_EXPT_FILES]
    retained = [n for n in names if review.retained(n)]
    assert not any("/exp111/" in n or "/exp126/" in n or "/exp128/" in n for n in retained)
    assert [n.split("/")[-1] for n in retained if "/exp101/" in n] == [
        "meta_analysis_16sets.json", "meta_analysis_18sets_sensitivity.json"]
    assert any("/exp131/lean/" in n for n in retained)
    assert not any(n.endswith("exp131_summary.json") for n in retained)
    for link in (b"**Doc link:** <https://example.test/a>", b"**Doc link** [source](https://example.test)"):
        assert review.sanitize("PROTOCOL.md", b"# Title\n"+link+b"\n\nBody") == b"# Title\nBody"


def test_missing_input_preserves_existing_output(tmp_path, monkeypatch):
    monkeypatch.setattr(review.base, "_tracked_paths", lambda: set())
    out = tmp_path/"old.zip"
    out.write_bytes(b"previous")
    with pytest.raises(FileNotFoundError):
        review.build(tmp_path, out)
    assert out.read_bytes() == b"previous"


def test_139_inventory_and_protocol_links():
    assert set(review.ADD[139]) == {"PROTOCOL.md", "results139.json", "run139.py"}
    root = review.base.REPO_DIR / review.NEW[139]
    p = root / "PROTOCOL.md"
    data = review.sanitize(review.NEW[139]+"/PROTOCOL.md", p.read_bytes())
    assert b"../exp137/PROTOCOL.md" in data and b"](run139.py)" in data
    assert b"github.com" not in data and b"](README.md)" not in data


def test_139_separate_holm_families(monkeypatch):
    source = review.base.REPO_DIR / review.NEW[139] / "results139.json"
    report = review.decode(source.read_bytes())
    calls = []
    original = review.check_holm

    def count(rows, *args):
        calls.append(len(rows))
        original(rows, *args)

    monkeypatch.setattr(review, "check_holm", count)
    review.audit_fallback(report, 139)
    assert calls == [10, 5]
    for name in ("xsumfaith", "frank", "arena"):
        row = report["panels"][name]["target_gain_sp"]["constant"]
        before = row["p_holm"]
        row["p_holm"] = 1 if before < .5 else 0
        with pytest.raises(ValueError, match="Holm decision"):
            review.audit_fallback(report, 139)
        row["p_holm"] = before
    report["holm_families"]["multi_vote"].append("arena")
    with pytest.raises(ValueError, match="Holm families"):
        review.audit_fallback(report, 139)


@pytest.mark.parametrize("bad", [{"votes": [0, 1]}, {"id": 43}, {"predictions": [1, 0]}, {"source": "raw"}])
def test_139_raw_data_rejected(bad):
    with pytest.raises(ValueError):
        review.check_aggregate({"panels": {"arena": bad}})


def test_new_protocol_links_and_inventories():
    assert "replay.py" in review.ADD[138]
    assert {"replay142.py", "check_batch.py", "batch_check.json"} <= set(review.ADD[142])
    assert set(review.ADD[140]) == {"PROTOCOL.md", "analyze.py", "test_analyze.py", "scores.json",
                                    "lock_receipt.json", "verify_public.py"}
    assert set(review.ADD[141]) == {"PROTOCOL.md", "run141.py", "test141.py", "test_results141.py",
                                    "results141.json"}
    for n, expected in [(140, (138,)), (141, (137, 139))]:
        path = review.NEW[n]+"/PROTOCOL.md"
        data = review.sanitize(path, (review.base.REPO_DIR/path).read_bytes())
        assert b"github.com" not in data
        for source in expected:
            assert f"../exp{source}/".encode() in data
            assert Path(review.NEW[source]).name.encode() not in data


def test_synthetic_replay_and_lock_receipt(tmp_path):
    prior, folder = tmp_path/"exp138", tmp_path/"exp140"
    pins = review.decode(fixtures(prior)["lock.json"])["sha256"]
    command = [sys.executable, "-B", "replay.py", "--data", "external", "--pred", "predictions", "--out", "."]
    check = review.decode(subprocess.check_output(command, cwd=prior))
    assert check["status"] == "PASS" and check["validation_selections"] == 48 and check["paired_intervals"] == 4
    folder.mkdir()
    program = (review.base.REPO_DIR/review.NEW[140]/"analyze.py").read_bytes()
    (folder/"analyze.py").write_bytes(program)
    for action in ("lock", "score"):
        subprocess.run([sys.executable, "-B", "analyze.py", action, "--data", "../exp138/external",
                        "--pred", "../exp138/predictions", "--out", "."], cwd=folder, check=True)
    raw = (folder/"lock.json").read_bytes()
    receipt = review.receipt140(raw)
    assert all(word not in receipt for word in (b"constant_counts", b"chosen", b"use_constant"))
    files = {"analyze.py": program, "lock_receipt.json": receipt, "scores.json": (folder/"scores.json").read_bytes()}
    review.audit140(files, pins)
    with pytest.raises(ValueError, match="fingerprints"):
        review.audit140({**files, "analyze.py":program+b" "}, pins)
    lock = review.decode(raw)
    lock["fixed"]["constant_counts"][10][0] += 1
    with pytest.raises(ValueError, match="lock rows"):
        review.receipt140(json.dumps(lock).encode())
    scores = review.decode(files["scores.json"])
    scores["primary"]["constant_minus_rps"]["holm_p"] = .25
    with pytest.raises(ValueError):
        review.audit140({**files, "scores.json":json.dumps(scores).encode()}, pins)


def test_141_holm_and_source_panels():
    def report(n):
        return review.decode((review.base.REPO_DIR/review.NEW[n]/f"results{n}.json").read_bytes())
    priors = {n: report(n) for n in (137, 139)}
    data = report(141)
    review.audit141(data, priors)
    target = data["panels"]["frank_open"]
    target["inputs_sha256"]["counts"] = "0"*64
    with pytest.raises(ValueError, match="split or inputs"):
        review.audit141(data, priors)
    data = report(141)
    data["panels"]["xsumfaith"]["target_gain_sp"]["reuse100"]["p_holm"] = 1.
    with pytest.raises(ValueError, match="Holm decision"):
        review.audit141(data, priors)
    with pytest.raises(ValueError, match="item data"):
        review.check_aggregate({"panels": {"xsumfaith": {"inventory": {}}}})


def fixtures142(tmp):
    tmp.mkdir(exist_ok=True)
    for name in review.ADD[142]:
        if name not in ("lock.json", "scores.json", "batch_check.json") and not name.startswith("predictions/"):
            (tmp/name).write_bytes((review.base.REPO_DIR/review.NEW[142]/name).read_bytes())
    manifest = review.decode((tmp/"prep_manifest.json").read_bytes())
    rng = np.random.default_rng(142)
    ids = [review.digest(f"test 142 item {i}".encode()) for i in range(900)]
    items = b"".join(line(id=k, prompt="synthetic", response="fixture") for k in ids)
    votes = [line(id=k, votes=v) for k, v in zip(ids, rng.integers(5, size=(900,3)).tolist())]
    inputs = {"items.jsonl": items, "dev.jsonl": b"".join(votes[:400]), "test.jsonl": b"".join(votes[400:])}
    manifest["output_sha256"] = {k: review.digest(v) for k, v in inputs.items()}
    (tmp/"prep_manifest.json").write_bytes(line(**manifest))
    external = tmp/"external"
    external.mkdir()
    for name, blob in inputs.items():
        (external/name).write_bytes(blob)
    forecasts(tmp, rng, ids, items, review.MODELS142)
    rows = [dict(row=i, argmax_change=False, tvd=.01, max_abs=.005, mass_abs=.002) for i in range(0, 900, 45)]
    batch = [dict(model=i, n=len(rows), saved_batch=1, argmax_changes=0, median_tvd=.01, max_tvd=.01,
                  max_abs=.005, input_digest=review.digest((tmp/f"predictions/{i}.jsonl").read_bytes()), rows=rows)
             for i in review.MODELS142]
    (tmp/"batch_check.json").write_text(json.dumps(batch))
    for action in ("lock", "score"):
        subprocess.run([sys.executable, "-B", "analyze142.py", action, "--data", "external",
                        "--pred", "predictions", "--out", "."], cwd=tmp, check=True)
    return {n: (tmp/n).read_bytes() for n in review.ADD[142]}


def test_142_manifest_and_arms(tmp_path):
    files = fixtures142(tmp_path)
    replay = subprocess.check_output([sys.executable, "-B", "replay142.py", "--data", "external"], cwd=tmp_path)
    assert b"PASS" in replay and replay.count(b"_minus_rps:") == 4
    checks = review.decode(files["batch_check.json"])
    files["batch_check.json"] = review.compact_batch142(files["batch_check.json"], files)
    assert b'"rows"' not in files["batch_check.json"]
    checks[0]["rows"][1]["tvd"] += .1
    with pytest.raises(ValueError, match="batch check summary"):
        review.compact_batch142(json.dumps(checks).encode(), files)
    previous = {name: (review.base.REPO_DIR/review.NEW[138]/name).read_bytes()
                for name in ("roster.json", "prep_manifest.json")}
    previous.update({f"predictions/{i}.json":files[f"predictions/{i}.json"] for i in review.MODELS142})
    assert {k for k in files if k.endswith(".jsonl")} == {f"predictions/{i}.jsonl" for i in review.MODELS142}
    for key, value in files.items():
        if key.endswith(".json"):
            review.reject_private(review.decode(value))
    review.audit142(files, previous)
    with pytest.raises(ValueError, match="manifest"):
        review.audit142(files, {**previous, "prep_manifest.json":b"{}"})
    meta = review.decode(files["predictions/07.json"])
    meta["digit_ids"] = [5, 6, 7, 8, 9]
    with pytest.raises(ValueError, match="tokenization"):
        review.audit142(files, {**previous, "predictions/07.json":line(**meta)})
    for key in ("prepare142.py", "predict142.py", "analyze142.py", "lock.json"):
        with pytest.raises(ValueError, match="digest"):
            review.audit142({**files, key: files[key]+b" "}, previous)
    scores = review.decode(files["scores.json"])
    scores["arms"]["A"]["policies"]["rps"]["rps"]["value"] += .001
    with pytest.raises(ValueError, match="selected policy"):
        review.audit142({**files, "scores.json": line(**scores)}, previous)
    with pytest.raises(ValueError, match="private field"):
        review.reject_private({"test_votes":[0, 1, 2]})
