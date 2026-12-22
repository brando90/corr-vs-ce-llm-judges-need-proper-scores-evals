#!/usr/bin/env python3
"""Exp 109 manifest builder: pinned artidoro/frank CNN/DM half -> exclude 3 SummEval overlaps -> pilot/analysis split.

Reads pinned artidoro/frank @ 80a88fb12cc0bfc17ff6ee2c5ebb0c4f4dd8a5f4:
  - data/human_annotations_sentence.json
  - data/human_annotations.json (for algebraic verification of canonical NoE rule)
  - data/benchmark_data.json (article texts)
  - LICENSE (MIT)

Writes:
  - FULL manifest (outside Git: article texts, summaries, primary counts & ignore-GramE counts):
      <out>/full_manifest.jsonl.gz, <out>/build_provenance.json
  - COMMITTED manifest (zero texts, zero per-item votes):
      <commit-dir>/task_manifest.jsonl.gz, <commit-dir>/manifest_summary.json, <commit-dir>/FRANK_LICENSE_MIT.txt
"""
from __future__ import annotations

import argparse
import collections
import gzip
import hashlib
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import exp109_lib as L

FRANK_REPO = "artidoro/frank"
FRANK_COMMIT = "80a88fb12cc0bfc17ff6ee2c5ebb0c4f4dd8a5f4"
SUMMEVAL_OVERLAP_IDS = frozenset({
    "2c37d44d03ce2e91310339d884d33ee5aabf9abc",
    "3ba3bde4a1440134bb38ec22ba50db59986b544c",
    "6721edf88c95f480a4db2c63649dbb03736aeadf",
})


def sha(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def sha_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def annotator_summary_votes(sent_anns: list[dict], ignore_grame: bool = False) -> list[int]:
    """Compute [n_not_factual, n_factual] over the 3 annotators (annotator_0/1/2).

    Canonical FRANK rule (Pagnoni et al., NAACL 2021; DRAFT_REGISTRATION_109.md §4):
      annotator a votes 1 = not factual if a marks any sentence with any error category != 'NoE'.
      Otherwise a votes 2 = factual.
    With ignore_grame=True (coded descriptive secondary): 'GramE' is ignored alongside 'NoE'.
    """
    ok_tags = {"NoE", "GramE"} if ignore_grame else {"NoE"}
    keys = sorted({ak for sa in sent_anns if isinstance(sa, dict) for ak in sa.keys()})
    n_no, n_yes = 0, 0
    for ak in keys:
        has_err = False
        seen = False
        for sa in sent_anns:
            if not isinstance(sa, dict) or ak not in sa:
                continue
            seen = True
            labs = sa[ak] if isinstance(sa[ak], list) else [sa[ak]]
            if any(str(lab) not in ok_tags for lab in labs):
                has_err = True
        if seen:
            if has_err:
                n_no += 1
            else:
                n_yes += 1
    return [n_no, n_yes]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--raw-dir", required=True, help="Directory holding pinned artidoro/frank raw files")
    ap.add_argument("--out", required=True, help="Directory OUTSIDE git for private full_manifest.jsonl.gz")
    ap.add_argument("--commit-dir", required=True, help="Directory inside repo (manifest/) for committed files")
    args = ap.parse_args()

    raw = Path(args.raw_dir)
    ann_path = raw / "human_annotations_sentence.json"
    bench_path = raw / "benchmark_data.json"
    lic_path = raw / "LICENSE"
    ha_path = raw / "human_annotations.json"

    ann = json.loads(ann_path.read_text(encoding="utf-8"))
    bench = json.loads(bench_path.read_text(encoding="utf-8"))
    art_by_hash = {str(r["hash"]): str(r["article"]) for r in bench if len(str(r.get("hash", ""))) == 40 and r.get("article")}

    # Algebraic verification of Pagnoni et al. Factuality == mean sentence NoE across 3 annotators (if human_annotations.json present)
    factuality_exact_matches = 0
    factuality_checked = 0
    if ha_path.exists():
        ha_map = {(str(r["hash"]), str(r["model_name"])): float(r["Factuality"]) for r in json.loads(ha_path.read_text(encoding="utf-8"))}
        for r in ann:
            key = (str(r.get("hash", "")), str(r.get("model_name", "")))
            if len(key[0]) == 40 and key in ha_map:
                sents = r.get("summary_sentences_annotations", [])
                if sents:
                    # Pagnoni et al.: per-sentence majority NoE averaged over sentences
                    s_scores = []
                    for sa in sents:
                        n_noe = sum(1 for labs in sa.values() if all(str(x) == "NoE" for x in (labs if isinstance(labs, list) else [labs])))
                        s_scores.append(1.0 if n_noe >= 2 else 0.0)
                    mean_s = sum(s_scores) / len(s_scores)
                    factuality_checked += 1
                    if abs(mean_s - ha_map[key]) < 1e-6:
                        factuality_exact_matches += 1

    stats = collections.Counter()
    kept = []
    for r in ann:
        h = str(r.get("hash", ""))
        if len(h) != 40:
            stats["dropped_non_cnndm"] += 1
            continue
        stats["cnndm_total"] += 1
        if h in SUMMEVAL_OVERLAP_IDS:
            stats["dropped_summeval_overlap"] += 1
            continue
        summary = str(r.get("summary", ""))
        if not summary.strip():
            stats["dropped_empty_summary"] += 1
            continue
        article = str(r.get("article") or art_by_hash.get(h, ""))
        if not article.strip():
            stats["dropped_missing_article"] += 1
            continue
        sent_anns = r.get("summary_sentences_annotations", [])
        counts = annotator_summary_votes(sent_anns, ignore_grame=False)
        counts_ig = annotator_summary_votes(sent_anns, ignore_grame=True)
        if sum(counts) < 2:
            stats["dropped_lt2_votes"] += 1
            continue
        kept.append((h, str(r.get("model_name", "")), summary, article, counts, counts_ig))

    stats["kept_summaries"] = len(kept)
    stats["kept_articles"] = len({x[0] for x in kept})
    stats["system_counts"] = dict(collections.Counter(x[1] for x in kept))
    stats["votes_per_summary"] = dict(collections.Counter(sum(x[4]) for x in kept))

    s = L.SETS[0]
    pil, _ = L.pilot_split(s, [x[0] for x in kept])
    full, committed = [], []
    for h, system, summary, article, counts, counts_ig in sorted(
        kept, key=lambda x: (sha(f"exp109-order|{x[0]}|{x[1]}|{x[2]}"), x[0], x[1])
    ):
        tid = "frk/" + sha(f"{h}|{system}|{summary}")[:16]
        split = "pilot" if h in pil else "analysis"
        base = dict(
            task_id=tid,
            set=s,
            group_id=h,
            split=split,
            document_sha256=sha(article),
            summary_sha256=sha(summary),
        )
        committed.append(dict(base, repo=FRANK_REPO, commit=FRANK_COMMIT))
        full.append(
            dict(
                base,
                counts=counts,
                counts_ignore_grame=counts_ig,
                document=article,
                summary=summary,
                system=system,
                document_words=len(article.split()),
            )
        )

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    cd = Path(args.commit_dir)
    cd.mkdir(parents=True, exist_ok=True)
    if lic_path.exists():
        shutil.copy2(lic_path, cd / "FRANK_LICENSE_MIT.txt")

    for path, rows in ((out / "full_manifest.jsonl.gz", full), (cd / "task_manifest.jsonl.gz", committed)):
        with gzip.GzipFile(path, "wb", mtime=0) as fh:
            for row in rows:
                fh.write((json.dumps(row, sort_keys=True, ensure_ascii=False) + "\n").encode("utf-8"))

    n_analysis = sum(1 for r in committed if r["split"] == "analysis")
    summ = dict(
        repo=FRANK_REPO,
        commit=FRANK_COMMIT,
        excluded_summeval_overlap_ids=sorted(SUMMEVAL_OVERLAP_IDS),
        canonical_noe_rule="not_factual if annotator marks any sentence with any tag != 'NoE' (GramE included); ignore_grame saved for descriptive secondary",
        pagnoni_factuality_verification=dict(checked=factuality_checked, exact_matches=factuality_exact_matches),
        filters_stats=dict(stats),
        per_set_split={
            s: dict(
                pilot=sum(1 for r in committed if r["split"] == "pilot"),
                analysis=n_analysis,
            )
        },
        articles_per_split={
            sp: len({r["group_id"] for r in committed if r["split"] == sp}) for sp in ("pilot", "analysis")
        },
        sec6_analysis_floor=dict(
            expected_pool_half=round(0.32 * n_analysis, 2),
            threshold=150.0,
            passes=0.32 * n_analysis >= 150.0,
        ),
        max_document_words=max(r["document_words"] for r in full),
        full_manifest_sha256=sha_file(out / "full_manifest.jsonl.gz"),
        task_manifest_sha256=sha_file(cd / "task_manifest.jsonl.gz"),
    )
    (cd / "manifest_summary.json").write_text(json.dumps(summ, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    raw_hashes = {
        "LICENSE": sha_file(lic_path),
        "human_annotations_sentence.json": sha_file(ann_path),
        "benchmark_data.json": sha_file(bench_path),
    }
    if ha_path.exists():
        raw_hashes["human_annotations.json"] = sha_file(ha_path)
    (out / "build_provenance.json").write_text(
        json.dumps(dict(repo=FRANK_REPO, commit=FRANK_COMMIT, raw_input_sha256=raw_hashes), indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(summ, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
