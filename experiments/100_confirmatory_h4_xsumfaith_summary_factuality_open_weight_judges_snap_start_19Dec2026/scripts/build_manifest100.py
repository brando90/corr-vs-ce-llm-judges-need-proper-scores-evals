#!/usr/bin/env python3
"""Exp 100 manifest builder: pinned XSumFaith annotations + pinned XSum articles -> frozen filters -> pilot/analysis split by article.

Reads
  google-research-datasets/xsum_hallucination_annotations (git commit pinned in REGISTRATION.md), file factuality_annotations_xsum_summaries.csv:
    one row per (BBC article id, summarizer system, summary, rater); is_factual in {yes, no, NULL}; 3 raters per summary (a few have 2 valid votes),
  EdinburghNLP/xsum (hub revision pinned in REGISTRATION.md), the three parquet splits, to look up each article's text by its id.
and writes
  FULL manifest  (outside Git: article texts, summaries and votes)   <out>/full_manifest.jsonl.gz
  COMMITTED manifest (no votes, no vote hashes, no text)              <commit-dir>/task_manifest.jsonl.gz and manifest_summary.json
Filters (registered in REGISTRATION.md, metadata only, applied before any judge output exists):
  votes: 'yes' and 'no' are counted, 'NULL' is ignored; a summary with no valid vote is dropped;
  the article id must be found in the pinned XSum release; the summary text must be non-empty.
Task = one (article, system, summary). Group = the article (BBC id): all summaries of one article stay on one side of every split and bootstrap draw.
Pilot: exp100_lib.pilot_split over articles (20%). Human counts are [number of 'no' votes (not factual), number of 'yes' votes (factual)].
Task id = 'xsf/' + first 16 hex characters of SHA-256('<bbcid>|<system>|<summary>'); the judge never sees the system name.
Usage: python3 build_manifest100.py --annotations <csv> --annotations-commit <git sha> --xsum-snapshot <dir with data/*.parquet> --xsum-revision <hub sha> --out <dir outside the repo> --commit-dir <manifest dir in the repo>
"""
from __future__ import annotations
import argparse, collections, csv, glob, gzip, hashlib, json, sys
from pathlib import Path
import pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import exp100_lib as L

ANNOTATIONS = "google-research-datasets/xsum_hallucination_annotations (factuality_annotations_xsum_summaries.csv)"
XSUM = "EdinburghNLP/xsum"


def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def load_articles(snapshot, wanted):
    """{bbcid: article text} for the wanted ids from the three parquet splits of the pinned XSum release."""
    found = {}
    for f in sorted(glob.glob(str(Path(snapshot) / "data" / "*.parquet"))):
        for b in pq.ParquetFile(f).iter_batches(batch_size=5000, columns=["id", "document"]):
            for r in b.to_pylist():
                if r["id"] in wanted:
                    found[r["id"]] = r["document"]
    return found


def load_votes(csv_path):
    """{(bbcid, system, summary): [no, yes]} counting yes and no votes, NULL ignored. Also returns row statistics."""
    votes = collections.OrderedDict(); stats = collections.Counter()
    for r in csv.DictReader(open(csv_path, newline="", encoding="utf-8")):
        stats["rows_total"] += 1
        key = (r["bbcid"], r["system"], r["summary"])
        c = votes.setdefault(key, [0, 0])
        if r["is_factual"] == "no":
            c[0] += 1
        elif r["is_factual"] == "yes":
            c[1] += 1
        else:
            stats["null_votes"] += 1
    return votes, stats


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--annotations", required=True); ap.add_argument("--annotations-commit", required=True)
    ap.add_argument("--xsum-snapshot", required=True); ap.add_argument("--xsum-revision", required=True)
    ap.add_argument("--out", required=True); ap.add_argument("--commit-dir", required=True)
    a = ap.parse_args()
    votes, stats = load_votes(a.annotations)
    stats["summaries_total"] = len(votes)
    votes = {k: c for k, c in votes.items() if sum(c) > 0}
    stats["after_at_least_one_valid_vote"] = len(votes)
    votes = {k: c for k, c in votes.items() if k[2].strip()}
    stats["after_nonempty_summary"] = len(votes)
    arts = load_articles(a.xsum_snapshot, {k[0] for k in votes})
    votes = {k: c for k, c in votes.items() if k[0] in arts and arts[k[0]].strip()}
    stats["after_article_found"] = len(votes)
    stats["distinct_articles"] = len({k[0] for k in votes})
    stats["system_counts"] = dict(collections.Counter(k[1] for k in votes))
    stats["votes_per_summary"] = dict(collections.Counter(sum(c) for c in votes.values()))
    s = L.SETS[0]
    pil, _ = L.pilot_split(s, [k[0] for k in votes])
    full, committed = [], []
    for k in sorted(votes, key=lambda k: (sha(f"exp100-order|{k[0]}|{k[1]}|{k[2]}"), k)):
        bbc, system, summary = k
        tid = "xsf/" + sha(f"{bbc}|{system}|{summary}")[:16]
        split = "pilot" if bbc in pil else "analysis"
        base = dict(task_id=tid, set=s, group_id=bbc, split=split, document_sha256=sha(arts[bbc]), summary_sha256=sha(summary))
        committed.append(dict(base, annotations=ANNOTATIONS, annotations_commit=a.annotations_commit, release=XSUM, release_revision=a.xsum_revision))   # no vote information of any kind (not even a hash of it)
        full.append(dict(base, counts=votes[k], document=arts[bbc], summary=summary, system=system, document_words=len(arts[bbc].split())))
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    cd = Path(a.commit_dir); cd.mkdir(parents=True, exist_ok=True)
    for path, rows in ((out / "full_manifest.jsonl.gz", full), (cd / "task_manifest.jsonl.gz", committed)):
        with gzip.GzipFile(path, "wb", mtime=0) as fh:
            for r in rows:
                fh.write((json.dumps(r, sort_keys=True, ensure_ascii=False) + "\n").encode("utf-8"))
    summ = dict(annotations=ANNOTATIONS, annotations_commit=a.annotations_commit, release=XSUM, release_revision=a.xsum_revision, filters_stats=stats,
                per_set_split={s: dict(pilot=sum(1 for r in committed if r["split"] == "pilot"), analysis=sum(1 for r in committed if r["split"] == "analysis"))},
                articles_per_split={sp: len({r["group_id"] for r in committed if r["split"] == sp}) for sp in ("pilot", "analysis")},
                vote_totals_by_split={sp: dict(no=sum(r["counts"][0] for r in full if r["split"] == sp), yes=sum(r["counts"][1] for r in full if r["split"] == sp)) for sp in ("pilot", "analysis")},
                max_document_words=max(r["document_words"] for r in full),
                full_manifest_sha256=hashlib.sha256((out / "full_manifest.jsonl.gz").read_bytes()).hexdigest(),
                task_manifest_sha256=hashlib.sha256((cd / "task_manifest.jsonl.gz").read_bytes()).hexdigest())
    (cd / "manifest_summary.json").write_text(json.dumps(summ, indent=1, sort_keys=True) + "\n")
    # provenance of the raw inputs, kept OUTSIDE git beside the full manifest (the committed manifest_summary.json carries no raw-file hashes); added 12-21-2026 for any future rebuild
    raw = {"annotations_csv": hashlib.sha256(Path(a.annotations).read_bytes()).hexdigest()}
    for f in sorted(glob.glob(str(Path(a.xsum_snapshot) / "data" / "*.parquet"))):
        raw["xsum_parquet/" + Path(f).name] = hashlib.sha256(Path(f).read_bytes()).hexdigest()
    (out / "build_provenance.json").write_text(json.dumps(dict(raw_input_sha256=raw, annotations_commit=a.annotations_commit, xsum_revision=a.xsum_revision), indent=1, sort_keys=True) + "\n")
    print(json.dumps(summ, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
