"""Tests for the double-blind ICML 2027 anonymized supplementary archive builder."""
from __future__ import annotations

import importlib.util
import json
import zipfile
import zlib
from pathlib import Path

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


def test_build_and_zero_leaks(tmp_path: Path):
    out_zip = tmp_path / "icml2027_anonymous_supplement.zip"
    res = mod.build_archive(out_zip)
    assert out_zip.exists()
    assert res["n_files"] >= 15
    assert res["leaks"] == [], f"Unexpected anonymization leaks: {res['leaks']}"
    assert res["project_commit_ids_checked"] > 0

    with zipfile.ZipFile(out_zip, "r") as zf:
        names = set(zf.namelist())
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
    assert "experiments/exp112/manifest/exp112_sample_manifest.json" in names
    # Internal files must never be packaged
    assert not any("qa/" in n for n in names)
    assert not any("verify_numbers.py" in n for n in names)
    assert not any("export_deidentified_data.py" in n for n in names)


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
