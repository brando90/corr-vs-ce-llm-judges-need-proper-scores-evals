"""Tests for the double-blind ICML 2027 anonymized supplementary archive builder."""
from __future__ import annotations

import importlib.util
import zipfile
from pathlib import Path

SCRIPT_PATH = Path(__file__).resolve().parents[1] / "scripts" / "build_anonymous_supplement.py"
spec = importlib.util.spec_from_file_location("build_anonymous_supplement", SCRIPT_PATH)
mod = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(mod)


def test_build_and_zero_leaks(tmp_path: Path):
    out_zip = tmp_path / "icml2027_anonymous_supplement.zip"
    res = mod.build_archive(out_zip)
    assert out_zip.exists()
    assert res["n_files"] >= 15
    assert res["leaks"] == [], f"Unexpected anonymization leaks: {res['leaks']}"

    with zipfile.ZipFile(out_zip, "r") as zf:
        names = set(zf.namelist())
    assert "README_ANONYMOUS_SUPPLEMENT.md" in names
    assert "paper/main.tex" in names
    assert "paper/main.pdf" in names
    assert "experiments/exp108/lean/Regret108.lean" in names
    assert "experiments/exp108/lean/lakefile.toml" in names
    assert "experiments/exp110/lean/TheoryClosure110.lean" in names
    assert "experiments/exp110/lean/lakefile.toml" in names
    assert "experiments/exp110/scripts/numerical_check_exp110.py" in names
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
