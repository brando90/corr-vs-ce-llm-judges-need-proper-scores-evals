#!/usr/bin/env python3
"""CPU-only preflight audit of artidoro/frank against DRAFT_REGISTRATION_109.md (Exp 109).

Inspects the downloaded artidoro/frank release files in /tmp/exp109_frank_raw/
(pinned commit SHA, LICENSE, human_annotations_sentence.json, benchmark_data.json)
and cross-checks article-ID overlap with Exp 98 SummEval (100 CNN/DM articles)
and Exp 100 XSumFaith (XSum articles). Preserves DRAFT_REGISTRATION_109.md untouched.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
EXP109_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = Path("/tmp/exp109_frank_raw")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_summeval_article_ids() -> tuple[set[str], int]:
    manifest = (
        REPO_ROOT
        / "experiments/98_confirmatory_h4_model_output_grading_sets_open_weight_judges_snap_start_14Dec2026/manifest/task_manifest.jsonl.gz"
    )
    uniq_gids: set[str] = set()
    ids: set[str] = set()
    with gzip.open(manifest, "rt", encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            if row.get("set") == "summeval_consistency":
                gid = str(row["group_id"])
                uniq_gids.add(gid)
                ids.add(gid)
                # Also store stripped cnn/dm hash suffix if prefixed (e.g. dm-test-<hex>)
                if "-" in gid:
                    ids.add(gid.rsplit("-", 1)[-1])
    return ids, len(uniq_gids)


def load_xsumfaith_article_ids() -> set[str]:
    manifest_dir = (
        REPO_ROOT
        / "experiments/100_confirmatory_h4_xsumfaith_summary_factuality_open_weight_judges_snap_start_19Dec2026/manifest"
    )
    ids: set[str] = set()
    for p in sorted(manifest_dir.glob("*.jsonl*")):
        opener = gzip.open if p.suffix == ".gz" else open
        with opener(p, "rt", encoding="utf-8") as f:
            for line in f:
                row = json.loads(line)
                for k in ("group_id", "article_id", "bbcid", "source_id"):
                    if k in row and row[k] is not None:
                        ids.add(str(row[k]))
    return ids


def main() -> int:
    head_sha = (RAW_DIR / "head_sha.txt").read_text(encoding="utf-8").strip().split()[0]
    lic_path = RAW_DIR / "LICENSE"
    ann_path = RAW_DIR / "human_annotations_sentence.json"
    bench_path = RAW_DIR / "benchmark_data.json"

    ann = json.loads(ann_path.read_text(encoding="utf-8"))
    bench = json.loads(bench_path.read_text(encoding="utf-8"))

    lic_text = lic_path.read_text(encoding="utf-8", errors="replace")
    is_mit = "MIT License" in lic_text

    # Inspect schema of human_annotations_sentence.json
    sample_record = ann[0] if isinstance(ann, list) and ann else {}
    top_keys = sorted(sample_record.keys()) if isinstance(sample_record, dict) else []

    # Check split/dataset breakdown, per-annotator structure, and error labels
    split_counts = Counter()
    dataset_counts = Counter()
    cnndm_articles: set[str] = set()
    xsum_articles: set[str] = set()
    cnndm_systems: set[str] = set()
    cnndm_split_counts = Counter()
    cnndm_per_article_summaries = Counter()

    annotator_counts_per_sentence = Counter()
    annotator_ids_present = False
    error_label_counts = Counter()
    n_sentences_cnndm = 0
    per_annotator_released = False
    annotator_keys_seen: set[str] = set()

    for rec in ann:
        # Determine dataset (CNN/DM vs XSum) from hash/model/split fields
        h = str(rec.get("hash", ""))
        split = str(rec.get("split", "unknown"))
        model = str(rec.get("model_name", "unknown"))
        # In FRANK, CNN/DM hashes are 40-char hex; XSum hashes are 8-digit BBC IDs
        ds = "cnndm" if len(h) == 40 else ("xsum" if h.isdigit() else "other")
        dataset_counts[ds] += 1
        split_counts[(ds, split)] += 1
        if ds == "cnndm":
            cnndm_articles.add(h)
            cnndm_systems.add(model)
            cnndm_split_counts[split] += 1
            cnndm_per_article_summaries[h] += 1
        elif ds == "xsum":
            xsum_articles.add(h)

        sent_anns = rec.get("summary_sentences_annotations", [])
        if ds == "cnndm":
            n_sentences_cnndm += len(sent_anns)
        for sa in sent_anns:
            if isinstance(sa, dict):
                annotator_counts_per_sentence[len(sa)] += 1
                if len(sa) >= 2:
                    per_annotator_released = True
                for ak, labels in sa.items():
                    annotator_keys_seen.add(str(ak))
                    if isinstance(labels, list):
                        for lab in labels:
                            error_label_counts[str(lab)] += 1
                    else:
                        error_label_counts[str(labels)] += 1

    # Check if annotator keys are consistent across sentences within a summary (e.g. "0","1","2")
    annotator_ids_present = len(annotator_keys_seen) >= 2

    # Check benchmark_data.json for article texts
    bench_cnndm_hashes = {str(r.get("hash", "")) for r in bench if len(str(r.get("hash", ""))) == 40}
    bench_has_article = all(bool(r.get("article")) for r in bench if len(str(r.get("hash", ""))) == 40)

    # Overlap checks with Exp 98 (SummEval) and Exp 100 (XSumFaith)
    summeval_ids, summeval_unique_count = load_summeval_article_ids()
    xsumfaith_ids = load_xsumfaith_article_ids()
    overlap_summeval = sorted(cnndm_articles & summeval_ids)
    overlap_xsumfaith = sorted(xsum_articles & xsumfaith_ids)

    n_cnndm_summaries = dataset_counts["cnndm"]
    k_cnndm_articles = len(cnndm_articles)
    m_min = min(cnndm_per_article_summaries.values()) if cnndm_per_article_summaries else 0
    m_max = max(cnndm_per_article_summaries.values()) if cnndm_per_article_summaries else 0
    sec6_floor_value = 0.32 * n_cnndm_summaries
    sec6_floor_pass = sec6_floor_value >= 150.0

    # Check annotator-linking caveat: in FRANK, per-sentence keys "0","1","2" may or may not
    # be same annotator across sentences; verify exact key distribution and sentence-level vs summary-level
    cnndm_valid_n = cnndm_split_counts.get("valid", 0)
    cnndm_test_n = cnndm_split_counts.get("test", 0)

    gates = {
        "license_mit": is_mit,
        "per_annotator_labels_released": per_annotator_released,
        "sec6_n150_floor_pass": sec6_floor_pass,
        "zero_summeval_overlap": len(overlap_summeval) == 0,
        "benchmark_article_texts_present": bench_has_article and len(cnndm_articles - bench_cnndm_hashes) == 0,
    }
    all_gates_pass = all(gates.values())

    report = {
        "audit_date": "12-21-2026",
        "source_repo": "https://github.com/artidoro/frank",
        "pinned_commit_sha": head_sha,
        "raw_files": {
            "LICENSE": {"bytes": lic_path.stat().st_size, "sha256": sha256_file(lic_path), "is_mit": is_mit},
            "human_annotations_sentence.json": {
                "bytes": ann_path.stat().st_size,
                "sha256": sha256_file(ann_path),
                "total_records": len(ann),
                "top_keys": top_keys,
            },
            "benchmark_data.json": {
                "bytes": bench_path.stat().st_size,
                "sha256": sha256_file(bench_path),
                "total_records": len(bench),
                "cnndm_unique_articles": len(bench_cnndm_hashes),
                "all_cnndm_have_article_text": bench_has_article,
            },
        },
        "dataset_counts": dict(dataset_counts),
        "cnndm": {
            "n_summaries": n_cnndm_summaries,
            "k_articles": k_cnndm_articles,
            "m_summaries_per_article_min": m_min,
            "m_summaries_per_article_max": m_max,
            "n_systems": len(cnndm_systems),
            "systems": sorted(cnndm_systems),
            "split_counts": dict(cnndm_split_counts),
            "n_sentences": n_sentences_cnndm,
            "sec6_floor_0p32_times_n": round(sec6_floor_value, 2),
            "sec6_floor_threshold": 150.0,
            "sec6_floor_pass": sec6_floor_pass,
            "cnndm_valid_summaries": cnndm_valid_n,
            "cnndm_test_summaries": cnndm_test_n,
        },
        "xsum": {
            "n_summaries": dataset_counts["xsum"],
            "k_articles": len(xsum_articles),
        },
        "annotations": {
            "per_annotator_labels_released": per_annotator_released,
            "annotator_keys_seen": sorted(annotator_keys_seen),
            "annotator_counts_per_sentence": {str(k): v for k, v in sorted(annotator_counts_per_sentence.items())},
            "error_label_counts": dict(error_label_counts.most_common()),
        },
        "overlap_audit": {
            "summeval_articles_checked": summeval_unique_count,
            "cnndm_overlap_with_summeval": len(overlap_summeval),
            "cnndm_overlap_with_summeval_ids": overlap_summeval[:20],
            "xsumfaith_articles_checked": len(xsumfaith_ids),
            "xsum_overlap_with_xsumfaith": len(overlap_xsumfaith),
        },
        "gates": gates,
        "overall_preflight_verdict": "READY_FOR_FREEZE_PENDING_OWNER_GO" if all_gates_pass else "BLOCKERS_FOUND",
    }

    out_dir = EXP109_DIR / "results"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "preflight_audit_12-21-2026.json"
    out_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
