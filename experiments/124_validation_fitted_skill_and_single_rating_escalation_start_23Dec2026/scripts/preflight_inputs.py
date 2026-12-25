#!/usr/bin/env python3
"""Hash and validate Experiment 124 inputs without computing outcome analyses."""
from __future__ import annotations

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import argparse
import json
import platform
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

EXP124_DIR = Path(__file__).resolve().parents[1]
REPO = EXP124_DIR.parents[1]
import sys
sys.path.insert(0, str(EXP124_DIR / "scripts"))
import pool_io


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", type=Path, default=REPO)
    parser.add_argument("--out", type=Path, default=EXP124_DIR / "manifest/input_manifest.json")
    args = parser.parse_args()
    if args.out.exists():
        raise FileExistsError(f"Refusing to overwrite a frozen input manifest: {args.out}")
    pools = pool_io.load_primary_pools(args.repo.resolve())
    manifest = {
        "schema_version": 1,
        "experiment": EXP124_DIR.name,
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "analysis_outcomes_computed": False,
        "network_access": "none; strict local readers only",
        "complete_case_rule": "Exclude items with invalid counts, empty clusters, or any missing/invalid/duplicate judge forecast; report all counts; never uniform-fill.",
        "primary_order": pool_io.PRIMARY_7_ORDER,
        "python": platform.python_version(),
        "numpy": np.__version__,
        "pools": [pool["input_report"] | {"name": pool["name"], "family": pool["family"], "K": pool["K"], "J": len(pool["judges"])} for pool in pools],
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    for pool in pools:
        report = pool["input_report"]
        print(
            f"{pool['name']}: complete={report['complete_items']}/{report['input_total_items']} "
            f"excluded={report['excluded_items']} clusters={report['unique_clusters']} "
            f"fingerprint={report['fingerprint']}"
        )
    print(f"manifest={args.out}")
    print(f"manifest_sha256={pool_io.sha256_file(args.out)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
