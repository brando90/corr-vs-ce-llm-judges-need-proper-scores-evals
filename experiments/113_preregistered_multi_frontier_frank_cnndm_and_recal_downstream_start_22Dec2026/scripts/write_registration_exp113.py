#!/usr/bin/env python3
"""Write Exp 113A REGISTRATION.json with SHA-256 hashes of all frozen pre-forecast artifacts."""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

EXP = Path(__file__).resolve().parents[1]
FROZEN_FILES = (
    "PROTOCOL.md",
    "manifest/exp113_sample_manifest.json",
    "scripts/build_manifest_exp113.py",
    "scripts/elicit_frontier_exp113.py",
    "scripts/run_exp113.py",
)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--registration-commit", required=True)
    args = ap.parse_args()
    hashes = {rel: sha256_file(EXP / rel) for rel in FROZEN_FILES}
    payload = {
        "schema_version": "exp113-registration-v1",
        "experiment": EXP.name,
        "registration_commit": args.registration_commit,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "files_sha256": hashes,
    }
    out = EXP / "REGISTRATION.json"
    out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out} ({len(hashes)} hashes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
