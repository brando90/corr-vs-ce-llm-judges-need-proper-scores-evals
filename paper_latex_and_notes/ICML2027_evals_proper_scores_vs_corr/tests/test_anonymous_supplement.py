"""Tests for the double-blind ICML 2027 anonymized supplementary archive builder."""
from __future__ import annotations

import gzip
import importlib.util
import json
import re
import subprocess
import zipfile
import zlib
from collections import Counter
from pathlib import Path

import numpy as np
import pytest

SCRIPT_PATH = Path(__file__).resolve().parents[1] / "scripts" / "build_anonymous_supplement.py"
spec = importlib.util.spec_from_file_location("build_anonymous_supplement", SCRIPT_PATH)
mod = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(mod)


def registration_commit() -> str:
    commit = next(
        (value for value in mod.project_commit_ids() if value.startswith("21a64203")),
        None,
    )
    assert commit is not None, "Exp 114 registration commit must be reachable from project history"
    return commit


@pytest.fixture(scope="module")
def supplement(tmp_path_factory):
    out_zip = tmp_path_factory.mktemp("supplement") / "icml2027_anonymous_supplement.zip"
    res = mod.build_archive(out_zip)
    return out_zip, res


def test_build_and_zero_leaks(supplement):
    out_zip, res = supplement
    assert out_zip.exists()
    assert res["n_files"] >= 15
    assert res["leaks"] == [], f"Unexpected anonymization leaks: {res['leaks']}"
    assert res["project_commit_ids_checked"] > 0

    with zipfile.ZipFile(out_zip, "r") as zf:
        names = set(zf.namelist())
        assert [n for n in zf.namelist() if Path(n).name == "main.pdf"] == ["paper/main.pdf"]
        assert zf.read("paper/main.pdf") == (mod.PAPER_DIR / "main.pdf").read_bytes()
        assert not any("_build" in Path(n).parts for n in names)
        exp100 = json.loads(zf.read("experiments/exp100/primary_analysis/primary_results.json"))
    assert "README_ANONYMOUS_SUPPLEMENT.md" in names
    assert "paper/main.tex" in names
    assert "paper/main.pdf" in names
    assert "experiments/exp90/lean/SelectionSC.lean" in names
    assert "experiments/exp95/lean/Regret95.lean" in names
    assert "experiments/exp94/results/part1_cells.csv" in names
    assert "experiments/exp99/primary_analysis/primary_results.json" in names
    assert "experiments/exp100/primary_analysis/primary_results.json" in names
    assert exp100["argv"] == ["anonymous_analysis_command"]
    assert "experiments/exp108/lean/Regret108.lean" in names
    assert "experiments/exp108/lean/lakefile.toml" in names
    assert "experiments/exp110/lean/TheoryClosure110.lean" in names
    assert "experiments/exp110/lean/lakefile.toml" in names
    assert "experiments/exp110/scripts/numerical_check_exp110.py" in names
    assert "experiments/exp110/scripts/numeric_check.py" in names
    assert "experiments/exp111/scripts/run_exp111.py" in names
    assert not any(n.startswith("experiments/exp111/data/") for n in names)
    assert "experiments/exp112/manifest/exp112_sample_manifest.json" in names
    # Internal files must never be packaged
    assert not any("qa/" in n for n in names)
    assert not any("verify_numbers.py" in n for n in names)
    assert not any("export_deidentified_data.py" in n for n in names)


def load(script):
    spec = importlib.util.spec_from_file_location(script.stem, script)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_exp94_all_sets_preserve_order_and_numeric_inputs_only(supplement, tmp_path):
    out_zip, _ = supplement
    with zipfile.ZipFile(out_zip) as z:
        frozen = [n for n in z.namelist() if n.startswith("experiments/exp94/data_frozen/")]
        assert len(frozen) == 8
        sizes = {"humicroedit": 3024, "sbic_offensive": 4087, "dynasent_r1": 3600, "dynasent_r2": 720}
        for name in frozen:
            rel = Path(name).relative_to("experiments/exp94")
            src = mod.REPO_DIR / mod.EXP94 / rel
            raw = gzip.decompress(Path(z.extract(name, tmp_path)).read_bytes())
            dest = tmp_path / rel.with_suffix("")
            dest.parent.mkdir(exist_ok=True, parents=True)
            dest.write_bytes(raw)
            rows = list(map(json.loads, raw.splitlines()))
            assert Counter(r["set"] for r in rows) == sizes
            keys = ("set", "id", "counts") if name.endswith("/items.jsonl.gz") else ("set", "id", "p_raw", "cand_mass")
            with gzip.open(src) as f:
                for r, original in zip(rows, map(json.loads, f), strict=True):
                    assert {k: r[k] for k in keys} == {k: original[k] for k in keys}
                    if "counts" not in keys or r["set"] != "humicroedit":
                        assert set(r) == set(keys)
                        continue
                    assert set(r) == {*keys, "fields"}
                    assert set(r["fields"]) == {"original"}
                    assert re.fullmatch(r"[0-9]{4}", r["fields"]["original"])
        readme = z.read("README_ANONYMOUS_SUPPLEMENT.md").decode()
        assert all(link in readme for link in ("zenodo.3969509", "allenai/social_bias_frames", "cgpotts/dynasent"))
        archived = load(Path(z.extract("experiments/exp94/scripts/run_exp94.py", tmp_path)))
        inputs = tmp_path / "data_frozen"
        loaded, gate = archived.load(inputs / "items.jsonl", inputs / "forecasts", False)
        assert not gate["gate_failures"]
        assert {s: len(d["C"]) for s, d in loaded.items()} == sizes
        assert all(d["P"].shape == (sizes[s], 7, d["K"]) for s, d in loaded.items())
        z.extract("experiments/exp94/results/hypotheses.json", tmp_path)
        replay = load(Path(z.extract("experiments/exp132/replay94.py", tmp_path)))
        for si, counts, forecasts in replay.load():
            original = loaded[replay.SETS[si]]
            np.testing.assert_array_equal(counts, original["C"])
            np.testing.assert_array_equal(forecasts, original["P"])
        replay.check_archive(json.loads(z.read("experiments/exp132/replay94.json"))["original"])


def test_historical_runner_copies_preserve_analysis(supplement):
    with zipfile.ZipFile(supplement[0]) as z:
        for n, root in mod.AUDIT_RUNNERS.items():
            prefix = f"experiments/exp{n}/scripts/"
            files = [name for name in z.namelist() if name.startswith(prefix)]
            assert len(files) == 5
            for name in files:
                original = (mod.REPO_DIR / root / "scripts" / Path(name).name).read_bytes()
                data = z.read(name)
                assert b"sure do them" not in data
                if name == prefix + f"run_exp{n}.py":
                    assert data.split(b'"""', 2)[2] == original.split(b'"""', 2)[2]
                else:
                    assert data == original


def test_exp133_anonymous_analysis_hashes(supplement, tmp_path):
    with zipfile.ZipFile(supplement[0]) as z:
        for name in z.namelist():
            if name.startswith(("experiments/exp112/", "experiments/exp117/", "experiments/exp133/")):
                z.extract(name, tmp_path)
    exp = tmp_path / "experiments/exp133"
    assert "github.com" not in (exp / "PROTOCOL.md").read_text()
    model = load(exp / "run133.py")
    results = json.loads((exp / "results133.json").read_text())
    for n, name in ((112, "helpsteer2"), (117, "helpsteer3")):
        _, _, _, _, hashes, _ = model.load(n)
        assert hashes == results[name]["sha256"]


def test_exp132_anonymous_inputs_reproduce_original_arrays(supplement, tmp_path):
    out_zip, _ = supplement
    with zipfile.ZipFile(out_zip) as z:
        for name in z.namelist():
            if name.startswith(("experiments/exp94/", "experiments/exp116/",
                                "experiments/exp117/", "experiments/exp132/")):
                z.extract(name, tmp_path)

    exp = tmp_path / "experiments/exp132"
    for name in ("PROTOCOL.md", "BASELINE_PROTOCOL.md"):
        text = (exp / name).read_text()
        assert "github.com" not in text and "8f32ddd" not in text
    for name in ("combine.py", "test_combine.py", "test_a.py", "test_b.py",
                 "results_b.json", "results_c.json", "primary.json"):
        assert (exp / name).read_bytes() == (mod.REPO_DIR / mod.EXP132 / name).read_bytes()

    # Equality includes source ranks and item order, both of which affect seeded draws.
    c, p, groups, meta = load(exp / "run_a.py").load_data()
    originals = load(mod.REPO_DIR / mod.EXP132 / "run_a.py").load_data()
    for packed, original in zip((c, p, groups), originals):
        np.testing.assert_array_equal(packed, original)
    saved = json.loads((exp / "results_a.json").read_text())
    assert all(saved[key] == value for key, value in meta.items())
    original = json.loads((mod.REPO_DIR / mod.EXP132 / "results_a.json").read_text())
    assert saved == {**original, "input_sha256": meta["input_sha256"]}
    # load_inputs verifies the masked registration on every forecast row.
    *_, hashes = load(exp / "run_b.py").load_inputs()
    assert hashes == json.loads((exp / "results_b.json").read_text())["sha256"]


def test_archive_uses_tracked_inputs_and_current_pdf(tmp_path: Path, monkeypatch):
    repo = tmp_path.resolve()
    paper = repo / mod.PAPER_DIR.relative_to(mod.REPO_DIR)
    forecasts = repo / "experiments/112_preregistered_multi_frontier_helpsteer2_model_output_selection_start_21Dec2026/forecasts"
    (paper / "_build").mkdir(parents=True)
    forecasts.mkdir(parents=True)
    monkeypatch.setattr(mod, "REPO_DIR", repo)
    monkeypatch.setattr(mod, "PAPER_DIR", paper)
    monkeypatch.setattr(mod, "CURATED_EXPT_FILES", [])
    monkeypatch.setattr(mod, "project_commit_ids", lambda: ["f" * 40])
    subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
    (paper / "main.tex").write_text("submission")
    (paper / "main.pdf").write_bytes(b"first draft")
    (paper / "_build/main.pdf").write_bytes(b"stale")
    (paper / "_build/old.tex").write_text("old")
    (forecasts / "frozen.jsonl").write_text("{}\n")
    subprocess.run(["git", "add", "-f", "."], cwd=repo, check=True)

    # Keep an ignored PDF and untracked draft beside the tracked manuscript.
    (repo / ".gitignore").write_text("*.pdf\n")
    (paper / "extra.pdf").write_bytes(b"local")
    (paper / "notes.tex").write_text("draft")
    (forecasts / "local.jsonl").write_text("{}\n")
    (paper / "main.pdf").write_bytes(b"rebuilt")
    out = repo / "submission.zip"
    mod.build_archive(out)
    with zipfile.ZipFile(out) as archive:
        assert set(archive.namelist()) == {
            "paper/main.tex", "paper/main.pdf", "README_ANONYMOUS_SUPPLEMENT.md",
            "experiments/exp112/forecasts/frozen.jsonl",
        }
        assert archive.read("paper/main.pdf") == b"rebuilt"

    (paper / "main.pdf").unlink()
    with pytest.raises(FileNotFoundError, match=r"main\.pdf"):
        mod.build_archive(repo / "missing.zip")
    (paper / "main.pdf").write_bytes(b"untracked draft")
    subprocess.run(["git", "rm", "-q", "-f", "--cached", str(paper / "main.pdf")], cwd=repo, check=True)
    with pytest.raises(FileNotFoundError, match=r"main\.pdf"):
        mod.build_archive(repo / "untracked.zip")


def test_scanner_checks_decompressed_forecasts(tmp_path):
    path = tmp_path / "compressed.zip"
    commit = registration_commit()
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("forecasts.jsonl.gz", gzip.compress(f"Stanford {commit}".encode()))
    leaks = mod.scan_archive(path)
    assert {"stanford", commit} <= {r["token"] for r in leaks if r["where"] == "gzip-content"}


def test_scanner_catches_injected_leak(tmp_path: Path):
    bad_zip = tmp_path / "bad.zip"
    with zipfile.ZipFile(bad_zip, "w") as zf:
        zf.writestr("paper/notes.txt", "Prepared at Stanford by Brando Miranda.\n")
    leaks = mod.scan_archive(bad_zip)
    tokens = {x["token"] for x in leaks}
    assert {"stanford", "brando", "miranda"}.issubset(tokens)


def test_scanner_catches_full_and_abbreviated_registration_commits(tmp_path: Path):
    commit = registration_commit()
    bad_zip = tmp_path / "registration-leak.zip"
    with zipfile.ZipFile(bad_zip, "w") as zf:
        zf.writestr(
            "experiments/exp114/results/exp114_results.json",
            json.dumps({"registration_commit": commit}),
        )
        zf.writestr(
            "experiments/exp114/forecasts/optional.jsonl",
            json.dumps({"registration_commit": commit[:7]}) + "\n",
        )
    leaks = mod.scan_archive(bad_zip)
    project_leaks = [item for item in leaks if item.get("kind") == "project-commit"]
    tokens = {item["token"] for item in project_leaks}
    assert {commit, commit[:7]}.issubset(tokens)


def test_text_sanitizer_rewrites_full_and_abbreviated_commits():
    commit = registration_commit()
    prefix_index = mod.project_commit_prefix_index(mod.project_commit_ids())
    source = (
        json.dumps({"registration_commit": commit})
        + "\n"
        + json.dumps({"freeze_pointer": commit[:7]})
        + "\n"
    )
    clean, count = mod.sanitize_project_commits_in_text(source, prefix_index)
    assert count == 2
    assert commit not in clean
    assert commit[:7] not in clean
    assert clean.count(mod.ANONYMOUS_COMMIT_TOKEN) == 2
    assert mod.project_commit_leaks_in_bytes("member.jsonl", clean.encode(), prefix_index) == []


def test_binary_project_commit_match_is_rejected():
    commit = registration_commit()
    prefix_index = mod.project_commit_prefix_index(mod.project_commit_ids())
    with pytest.raises(RuntimeError, match="Binary member"):
        mod.sanitize_staged_project_commits(
            [("paper/main.pdf", b"%PDF-1.7\n" + commit.encode("ascii") + b"\n%%EOF")],
            prefix_index,
        )


def test_pdf_flate_stream_project_commit_match_is_detected():
    commit = registration_commit()
    prefix_index = mod.project_commit_prefix_index(mod.project_commit_ids())
    pdf = (
        b"%PDF-1.7\nstream\n"
        + zlib.compress(b"/RegistrationCommit (" + commit.encode("ascii") + b")")
        + b"\nendstream\n%%EOF"
    )
    leaks = mod.project_commit_leaks_in_bytes("paper/main.pdf", pdf, prefix_index)
    assert any(item["where"] == "pdf-stream-0" for item in leaks)
