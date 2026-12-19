#!/usr/bin/env python3
"""Exp 99 manifest builder: pinned Arena release -> frozen filters -> dedup -> hash sample -> 3 random thirds -> pilot/analysis split.

Reads lmarena-ai/arena-human-preference-140k (pinned revision) from a local snapshot directory and writes
  FULL manifest  (outside Git: texts and votes)   <out>/full_manifest.jsonl.gz
  COMMITTED manifest (no votes, no vote hashes, no text; raw winner counts per stratum appear only in manifest_summary.json)           <out>/task_manifest.jsonl.gz and <out>/manifest_summary.json
Filters (registered in REGISTRATION.md, metadata only, applied before any judge output exists):
  evaluation_order == 1; both conversations exactly [user, assistant] (single turn); language == 'en'; text parts only; non-empty prompt and both replies;
  model_a != model_b; winner in {model_a, model_b, tie, both_bad};
  sum_assistant_a_tokens <= 2000 and sum_assistant_b_tokens <= 2000 and context_a_tokens <= 2000 (the release's own token counts).
Dedup: group = normalized first user prompt (exp99_lib.normalize_prompt, SHA-256); among qualifying rows of a group keep the row with the smallest
SHA-256 of 'exp99-dedup|<row id>'. Sample: exp99_lib.assign_sample_and_strata (6,000 groups, stratum = rank mod 3). Pilot: exp99_lib.pilot_split per stratum (20%).
Usage: python3 build_manifest99.py --snapshot <dir> --revision <hub sha> --out <dir outside the repo> --commit-dir <manifest dir in the repo>
"""
from __future__ import annotations
import argparse, ast, collections, glob, gzip, hashlib, json, sys
from pathlib import Path
import pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import exp99_lib as L

TOKEN_FILTER = 2000
RELEASE = "lmarena-ai/arena-human-preference-140k"


def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def text_of(content):
    """Text of a message whose content is a string or a list of parts; None if any non-text part is present."""
    if isinstance(content, str):
        return content
    parts = []
    for p in content:
        if p.get("type") != "text":
            return None
        parts.append(p.get("text") or "")
    return "".join(parts)


def qualifying_rows(snapshot):
    stats = collections.Counter()
    for f in sorted(glob.glob(str(Path(snapshot) / "data" / "*.parquet"))):
        for b in pq.ParquetFile(f).iter_batches(batch_size=2000):
            for r in b.to_pylist():
                stats["rows_total"] += 1
                if r["evaluation_order"] != 1:
                    continue
                stats["after_evaluation_order_1"] += 1
                ca, cb = r["conversation_a"], r["conversation_b"]
                if len(ca) != 2 or len(cb) != 2 or ca[0]["role"] != "user" or ca[1]["role"] != "assistant" or cb[0]["role"] != "user" or cb[1]["role"] != "assistant":
                    continue
                stats["after_single_turn"] += 1
                if r["language"] != "en":
                    continue
                stats["after_english"] += 1
                ta = [text_of(m["content"]) for m in ca]; tb = [text_of(m["content"]) for m in cb]
                if None in ta or None in tb:
                    continue
                stats["after_text_only"] += 1
                if not ta[0].strip() or not ta[1].strip() or not tb[1].strip() or ta[0] != tb[0]:
                    continue
                stats["after_nonempty_same_prompt"] += 1
                if r["model_a"] == r["model_b"] or r["winner"] not in ("model_a", "model_b", "tie", "both_bad"):
                    continue
                stats["after_distinct_models_valid_winner"] += 1
                md = r["conv_metadata"]; md = md if isinstance(md, dict) else ast.literal_eval(md)
                if md["sum_assistant_a_tokens"] > TOKEN_FILTER or md["sum_assistant_b_tokens"] > TOKEN_FILTER or md["context_a_tokens"] > TOKEN_FILTER:
                    continue
                stats["after_token_filter"] += 1
                yield dict(id=r["id"], model_a=r["model_a"], model_b=r["model_b"], winner=r["winner"], prompt=ta[0], reply_a=ta[1], reply_b=tb[1],
                           tokens=[md["sum_assistant_a_tokens"], md["sum_assistant_b_tokens"], md["context_a_tokens"]]), stats
    yield None, stats


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--snapshot", required=True); ap.add_argument("--revision", required=True); ap.add_argument("--out", required=True); ap.add_argument("--commit-dir", required=True)
    a = ap.parse_args()
    keep = {}; stats = None
    for row, stats in qualifying_rows(a.snapshot):
        if row is None:
            break
        g = L.group_id_of(row["prompt"])
        row["group_id"] = g
        prev = keep.get(g)
        if prev is None or sha(f"exp99-dedup|{row['id']}") < sha(f"exp99-dedup|{prev['id']}"):
            keep[g] = row
    stats = dict(stats); stats["distinct_groups_after_dedup"] = len(keep)
    strata = L.assign_sample_and_strata(keep.keys())
    stats["sampled_groups"] = len(strata)
    full, committed = [], []
    pilot_ids = {}
    for si, s in enumerate(L.SETS):
        gs = [g for g, k in strata.items() if k == si]
        pil, ana = L.pilot_split(s, gs)
        pilot_ids[s] = pil
    for g in sorted(strata, key=lambda g: (L.sha256_hex(f"{L.SAMPLE_TAG}|{g}"), g)):
        row = keep[g]; s = L.SETS[strata[g]]
        tid = L.arena_task_id(row["id"])
        left, right = L.arena_left_right(tid, row["model_a"], row["model_b"])
        reply = {row["model_a"]: row["reply_a"], row["model_b"]: row["reply_b"]}
        conv_left = [["user", row["prompt"]], ["assistant", reply[left]]]; conv_right = [["user", row["prompt"]], ["assistant", reply[right]]]
        y = L.arena_remap_vote(row["winner"], row["model_a"], row["model_b"], left, right)
        counts = [0, 0, 0]; counts[y] = 1
        h = lambda c: sha(json.dumps(c, ensure_ascii=False))
        split = "pilot" if g in pilot_ids[s] else "analysis"
        base = dict(task_id=tid, set=s, group_id=g, split=split, left_output_conv_sha256=h(conv_left), right_output_conv_sha256=h(conv_right))
        committed.append(dict(base, release_row_id=row["id"], release=RELEASE, release_revision=a.revision))   # no vote information of any kind (not even a hash of it)
        full.append(dict(base, counts=counts, conv_left=conv_left, conv_right=conv_right, left_model=left, right_model=right, raw_winner=row["winner"], tokens=row["tokens"]))
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    cd = Path(a.commit_dir); cd.mkdir(parents=True, exist_ok=True)
    for path, rows in ((out / "full_manifest.jsonl.gz", full), (cd / "task_manifest.jsonl.gz", committed)):
        with gzip.GzipFile(path, "wb", mtime=0) as fh:
            for r in rows:
                fh.write((json.dumps(r, sort_keys=True, ensure_ascii=False) + "\n").encode("utf-8"))
    summ = dict(release=RELEASE, revision=a.revision, filters_stats=stats, token_filter=TOKEN_FILTER,
                per_set_split={s: dict(pilot=sum(1 for r in committed if r["set"] == s and r["split"] == "pilot"), analysis=sum(1 for r in committed if r["set"] == s and r["split"] == "analysis")) for s in L.SETS},
                raw_winner_by_set={s: dict(collections.Counter(r["raw_winner"] for r in full if r["set"] == s)) for s in L.SETS},
                label_counts_by_split={sp: dict(collections.Counter(("left", "tie", "right")[r["counts"].index(1)] for r in full if r["split"] == sp)) for sp in ("pilot", "analysis")},
                max_tokens_seen=dict(assistant_a_or_b=max(max(r["tokens"][:2]) for r in full), context=max(r["tokens"][2] for r in full)),
                full_manifest_sha256=hashlib.sha256((out / "full_manifest.jsonl.gz").read_bytes()).hexdigest(),
                task_manifest_sha256=hashlib.sha256((cd / "task_manifest.jsonl.gz").read_bytes()).hexdigest())
    (cd / "manifest_summary.json").write_text(json.dumps(summ, indent=1, sort_keys=True) + "\n")
    print(json.dumps(summ, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
