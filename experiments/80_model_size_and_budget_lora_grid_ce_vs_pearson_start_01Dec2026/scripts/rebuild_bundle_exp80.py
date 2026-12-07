#!/usr/bin/env python3
"""Experiment 80: rebuild the pinned Experiment 29 bundle byte-for-byte and verify its SHA-256 pins (PROTOCOL.md Section 3.2).

Runs Experiment 29's own `prepare_exp29_bundle.py` unchanged, except that the manifest is written into this experiment's
results/ folder (so the frozen Experiment 29 manifest is never touched). The raw files and the bundle go to
/tmp/exp29_public_raw/ exactly as in Experiment 29, so the manifest's `prepared_bundle_path` string and hence its bytes match.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
from pathlib import Path

EXP_DIR = Path(__file__).resolve().parent.parent
REPO = EXP_DIR.parent.parent
EXP29 = next((REPO / "experiments").glob("29_four_objectives_lora_*"))
BUNDLE_SHA = "301869bba02cc7194dfc645a374322bd5cd53e7b4ee4455cd9640d69815d6e89"
MANIFEST_SHA = "b143cbf3e1627286be082bc3878adb74cd53e454c4665384c353f43b68fa2864"
CACHE_COPY = Path("/lfs/skampere1/0/brando9/exp80_cache/exp29_bundle.json")


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> None:
    spec = importlib.util.spec_from_file_location("prep29", EXP29 / "scripts" / "prepare_exp29_bundle.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.MANIFEST_PATH = EXP_DIR / "results" / "data_manifest.json"
    mod.main()
    b_sha, m_sha = sha(mod.BUNDLE_PATH), sha(mod.MANIFEST_PATH)
    ok = b_sha == BUNDLE_SHA and m_sha == MANIFEST_SHA
    shutil.copyfile(mod.BUNDLE_PATH, CACHE_COPY)
    rec = {"bundle_path": str(mod.BUNDLE_PATH), "bundle_sha256": b_sha, "bundle_sha256_expected": BUNDLE_SHA,
           "manifest_sha256": m_sha, "manifest_sha256_expected": MANIFEST_SHA, "cache_copy": str(CACHE_COPY),
           "cache_copy_sha256": sha(CACHE_COPY), "verified": ok}
    (EXP_DIR / "results" / "bundle_verification.json").write_text(json.dumps(rec, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(rec, indent=2))
    assert ok, "bundle or manifest SHA-256 mismatch"


if __name__ == "__main__":
    main()
