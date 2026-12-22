#!/usr/bin/env python3
"""Write or verify Exp 109 REGISTRATION.json with SHA-256 hashes of all frozen protocol artifacts."""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

EXP = Path(__file__).resolve().parents[1]

FROZEN_FILES = (
    "PROTOCOL.md",
    "DRAFT_REGISTRATION_109.md",
    "manifest/task_manifest.jsonl.gz",
    "manifest/manifest_summary.json",
    "manifest/FRANK_LICENSE_MIT.txt",
    "pilot/model_pins.json",
    "pilot/launch109.sh",
    "scripts/exp109_lib.py",
    "scripts/exp109_pilot_lib.py",
    "scripts/exp109_hf_judge.py",
    "scripts/build_manifest109.py",
    "scripts/preflight_tokens109.py",
    "scripts/run_exp109.py",
)

OPTIONAL_PRE_FREEZE_FILES = ("pilot/token_stats.json",)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def build_registration_payload(exp_dir: Path, reg_commit: str, require_token_stats: bool = True) -> dict:
    hashes: dict[str, str] = {}
    missing: list[str] = []
    for rel in FROZEN_FILES:
        p = exp_dir / rel
        if not p.exists():
            missing.append(rel)
        else:
            hashes[rel] = sha256_file(p)
    for rel in OPTIONAL_PRE_FREEZE_FILES:
        p = exp_dir / rel
        if p.exists():
            hashes[rel] = sha256_file(p)
        elif require_token_stats:
            missing.append(rel)
    if missing:
        raise FileNotFoundError(f"Missing required files for REGISTRATION.json: {missing}")
    return {
        "schema_version": "exp109-registration-v1",
        "experiment": exp_dir.name,
        "registration_commit": reg_commit,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "files_sha256": hashes,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--registration-commit", required=True, help="40-char git SHA or PENDING_FREEZE")
    ap.add_argument("--out", default=str(EXP / "REGISTRATION.json"))
    ap.add_argument("--allow-missing-token-stats", action="store_true")
    args = ap.parse_args()
    payload = build_registration_payload(
        EXP,
        reg_commit=args.registration_commit,
        require_token_stats=not args.allow_missing_token_stats,
    )
    out = Path(args.out)
    out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out} ({len(payload['files_sha256'])} tracked hashes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
