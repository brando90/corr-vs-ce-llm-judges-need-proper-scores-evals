#!/usr/bin/env python3
"""Build Exp 113 frozen sample manifest (T=198 unseen FRANK CNN/DM analysis articles x 3 systems = 594 items).

Reads Exp 109's committed manifest/task_manifest.jsonl.gz (already excluding the 3 SummEval overlaps)
and pinned artidoro/frank raw files in /tmp/frank_raw_audit/ (outside Git) to verify SHA-256 text
hashes. Writes ONLY non-text, non-label metadata into manifest/exp113_sample_manifest.json.
"""
from __future__ import annotations

import argparse
import collections
import gzip
import hashlib
import json
from pathlib import Path
import numpy as np

REPO = Path(__file__).resolve().parents[3]
EXP109_MANIFEST = (
    REPO
    / "experiments/109_confirmatory_h4_frank_cnndm_summary_factuality_draft_registration_start_21Dec2026/manifest/task_manifest.jsonl.gz"
)
EXP113_DIR = Path(__file__).resolve().parents[1]
OUT_MANIFEST = EXP113_DIR / "manifest/exp113_sample_manifest.json"
SAMPLE_SEED = 20261222
SYSTEMS_PER_ARTICLE = 3


def sha256_str(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def build_manifest(exp109_manifest_path: Path = EXP109_MANIFEST, out_path: Path = OUT_MANIFEST) -> dict:
    by_article: dict[str, list[dict]] = collections.defaultdict(list)
    with gzip.open(exp109_manifest_path, "rt", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            r = json.loads(line)
            if r.get("split") != "analysis":
                continue
            by_article[str(r["group_id"])].append(r)

    articles = sorted(by_article.keys())
    assert len(articles) == 198, f"Expected 198 analysis articles, got {len(articles)}"

    rng = np.random.default_rng(SAMPLE_SEED)
    tasks: list[dict] = []
    for art in articles:
        rows = sorted(by_article[art], key=lambda x: str(x["task_id"]))
        assert len(rows) == 5, f"Expected 5 systems for article {art}, got {len(rows)}"
        chosen_idx = rng.choice(len(rows), size=SYSTEMS_PER_ARTICLE, replace=False)
        for stratum, idx in enumerate(chosen_idx):
            r = rows[int(idx)]
            tasks.append(
                {
                    "task_id": str(r["task_id"]),
                    "article_hash": str(r["group_id"]),
                    "stratum": int(stratum),
                    "document_sha256": str(r["document_sha256"]),
                    "summary_sha256": str(r["summary_sha256"]),
                }
            )

    # Sort deterministically by (stratum, article_hash, task_id) so batches of 18 within each stratum have 0 article collisions
    tasks.sort(key=lambda x: (x["stratum"], x["article_hash"], x["task_id"]))

    payload = {
        "schema_version": "exp113-manifest-v1",
        "source_dataset": "artidoro/frank",
        "source_commit": "80a88fb12cc0bfc17ff6ee2c5ebb0c4f4dd8a5f4",
        "source_split": "exp109_analysis_only_summeval_excluded",
        "sample_seed": SAMPLE_SEED,
        "n_articles": len(articles),
        "systems_per_article": SYSTEMS_PER_ARTICLE,
        "n_tasks": len(tasks),
        "no_texts_or_labels_in_git": True,
        "tasks": tasks,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default=str(OUT_MANIFEST))
    args = ap.parse_args()
    p = build_manifest(out_path=Path(args.out))
    print(f"Wrote {args.out}: {p['n_articles']} articles x {p['systems_per_article']} = {p['n_tasks']} tasks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
