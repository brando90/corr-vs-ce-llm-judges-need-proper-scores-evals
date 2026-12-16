#!/usr/bin/env python3
"""Exp 98 data manifest builder (CPU only, no model calls). Usage: build_manifest.py RAW_DIR OUT_DIR [FULL_DIR]

RAW_DIR holds the downloaded releases (hs2/, mtb/, sum/); the script re-checks every sha256 against the pins below, joins the
tasks, assigns the pilot/analysis split by group, and writes task_manifest.jsonl.gz (task ids, groups, split, vote counts, text
hashes; no raw text) and split_summary.json. Raw text and ratings files are not committed.
SummEval's annotation file carries no data license, so the committed manifest keeps only a sha256 of each SummEval task's expert vote
counts ('counts' = null); the full version with counts is written to FULL_DIR (outside the repository) when given.
"""
import collections, gzip, hashlib, json, sys
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp98_lib as L

RAW, OUT = Path(sys.argv[1]), Path(sys.argv[2])
FULL = Path(sys.argv[3]) if len(sys.argv) > 3 else None
PINS = {
    "hs2/validation.jsonl.gz": "610eeb5289494d613c4c0f70aade2df8df0b499f3a24e76d232f74e6909d010a",
    "hs2/disagreements.jsonl.gz": "53435e0e2926620bf08ce91f278d7368ee6903f416a47764fe8839f3b71b3ab4",
    "mtb/human.parquet": "4877bc46a40929f4082c3c79593700fb897b1d6c7f4c473032694a01322f5769",
    "sum/model_annotations.aligned.jsonl": "f0d4166e0cdeb439b387c4449634b067b7e9f721b9ef4c2b722f6b7550d3d6ab",
    "sum/cnndm_3.0.0_test.parquet": "04e322d2634a96dba76bf9a6294fbbe48e0b36abeae43f13d86ba2c3bebffe4e",
}
for rel, want in PINS.items():
    got = hashlib.sha256((RAW / rel).read_bytes()).hexdigest()
    assert got == want, (rel, got)


def h(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


tasks = []
# ------------------------------------------------ HelpSteer2 helpfulness (K = 5, grades 0..4)
val = [json.loads(l) for l in gzip.open(RAW / "hs2/validation.jsonl.gz", "rt")]
dis = collections.defaultdict(list)
for l in gzip.open(RAW / "hs2/disagreements.jsonl.gz", "rt"):
    r = json.loads(l)
    dis[(r["prompt"], r["response"])].append(tuple(json.loads(r["helpfulness"]) if isinstance(r["helpfulness"], str) else r["helpfulness"]))
assert len({(r["prompt"], r["response"]) for r in val}) == len(val)
hs_missing, hs_dup_conflict, hs_dup_identical = 0, 0, 0
for r in val:
    votes = dis.get((r["prompt"], r["response"]))
    if not votes:
        hs_missing += 1; continue
    if len(votes) > 1:
        if len(set(votes)) > 1: hs_dup_conflict += 1
        else: hs_dup_identical += 1
    v = votes[0]
    counts = [0] * 5
    for g in v:
        counts[int(g)] += 1
    pid = h(r["prompt"])
    tasks.append(dict(set="helpsteer2", task_id="helpsteer2/" + h(r["prompt"] + "\x00" + r["response"])[:24], group_id=pid, counts=counts,
                      n_votes=len(v), prompt_sha256=pid, response_sha256=h(r["response"]), consensus_helpfulness=r["helpfulness"]))
hs_join = dict(validation_rows=len(val), joined=len([t for t in tasks if t["set"] == "helpsteer2"]), missing=hs_missing,
               duplicate_disagreement_rows_conflicting=hs_dup_conflict, duplicate_disagreement_rows_identical=hs_dup_identical)

# ------------------------------------------------ SummEval expert consistency (K = 5, grades 1..5)
ann = [json.loads(l) for l in (RAW / "sum/model_annotations.aligned.jsonl").read_bytes().splitlines()]
cnn = pd.read_parquet(RAW / "sum/cnndm_3.0.0_test.parquet").set_index("id")["article"]
assert len(ann) == 1600 and len({(a["id"], a["model_id"]) for a in ann}) == 1600
sum_missing_article = 0
for a in sorted(ann, key=lambda a: (a["id"], a["model_id"])):
    key = a["id"].split("-test-", 1)[1]
    if key not in cnn.index:
        sum_missing_article += 1; continue
    ex = a["expert_annotations"]
    assert len(ex) == 3
    counts = [0] * 5
    for e in ex:
        g = e["consistency"]; assert type(g) is int and 1 <= g <= 5
        counts[g - 1] += 1
    tasks.append(dict(set="summeval_consistency", task_id=f"summeval/{a['id']}::{a['model_id']}", group_id=a["id"], counts=counts, n_votes=3,
                      system_id=a["model_id"], article_sha256=h(cnn.loc[key]), summary_sha256=h(a["decoded"])))
sum_join = dict(annotation_rows=len(ann), articles=len({a["id"] for a in ann}), systems=len({a["model_id"] for a in ann}), missing_article=sum_missing_article)

# ------------------------------------------------ MT-Bench human preference (K = 3: left wins 0, tie 1, right wins 2)
mt = pd.read_parquet(RAW / "mtb/human.parquet")
by = collections.defaultdict(list)
conv_hash = {}
conv_conflict = 0
for r in mt.itertuples(index=False):
    tid = L.mtb_task_id(r.question_id, r.turn, r.model_a, r.model_b)
    left, right = L.mtb_left_right(tid, r.model_a, r.model_b)
    by[tid].append((L.mtb_remap_vote(r.winner, r.model_a, r.model_b, left, right), r.question_id, r.turn, left, right))
    for model, conv in ((r.model_a, r.conversation_a), (r.model_b, r.conversation_b)):
        ch = h(json.dumps([[m["role"], m["content"]] for m in conv], ensure_ascii=False))
        k = (int(r.question_id), int(r.turn), model)
        if conv_hash.setdefault(k, ch) != ch:
            conv_conflict += 1
for tid in sorted(by):
    rows = by[tid]
    counts = [0, 0, 0]
    for v, *_ in rows:
        counts[v] += 1
    _, q, turn, left, right = rows[0]
    tasks.append(dict(set="mtbench_human", task_id=tid, group_id=str(int(q)), counts=counts, n_votes=len(rows), turn=int(turn), left_model=left, right_model=right,
                      left_output_conv_sha256=conv_hash[(int(q), int(turn), left)], right_output_conv_sha256=conv_hash[(int(q), int(turn), right)]))
mt_join = dict(vote_rows=len(mt), tasks=len(by), questions=int(mt.question_id.nunique()), conversation_hash_conflicts=conv_conflict,
               singleton_tasks=sum(len(v) == 1 for v in by.values()), tasks_with_ge2_votes=sum(len(v) >= 2 for v in by.values()),
               votes_by_task_max=max(len(v) for v in by.values()))

# ------------------------------------------------ split
summary = {}
for s in L.SETS:
    ts = [t for t in tasks if t["set"] == s]
    pilot_g, analysis_g = L.pilot_split(s, [t["group_id"] for t in ts])
    for t in ts:
        t["split"] = "pilot" if t["group_id"] in pilot_g else "analysis"
    assert pilot_g.isdisjoint(analysis_g)
    tot = np.array([t["counts"] for t in ts]).sum(0)
    summary[s] = dict(tasks=len(ts), groups=len({t["group_id"] for t in ts}), pilot_groups=len(pilot_g), analysis_groups=len(analysis_g),
                      pilot_tasks=sum(t["split"] == "pilot" for t in ts), analysis_tasks=sum(t["split"] == "analysis" for t in ts),
                      votes=int(tot.sum()), vote_histogram=tot.tolist(), votes_per_task=dict(sorted(collections.Counter(t["n_votes"] for t in ts).items())))
def write(path, rows):
    with gzip.GzipFile(path, "wb", mtime=0) as fh:  # mtime=0: byte-reproducible
        for t in sorted(rows, key=lambda t: (L.SETS.index(t["set"]), t["task_id"])):
            fh.write((json.dumps(t, sort_keys=True) + "\n").encode())


redacted = []
for t in tasks:
    if t["set"] == "summeval_consistency":
        t = dict(t, counts=None, counts_sha256=hashlib.sha256(json.dumps(t["counts"]).encode()).hexdigest())
    redacted.append(t)
OUT.mkdir(parents=True, exist_ok=True)
write(OUT / "task_manifest.jsonl.gz", redacted)
full_sha = None
if FULL:
    FULL.mkdir(parents=True, exist_ok=True); write(FULL / "task_manifest_full.jsonl.gz", tasks)
    full_sha = hashlib.sha256((FULL / "task_manifest_full.jsonl.gz").read_bytes()).hexdigest()
sha = hashlib.sha256((OUT / "task_manifest.jsonl.gz").read_bytes()).hexdigest()
res = dict(task_manifest_sha256=sha, task_manifest_full_with_summeval_counts_sha256=full_sha, total_tasks=len(tasks),
           joins=dict(helpsteer2=hs_join, summeval=sum_join, mtbench=mt_join), per_set=summary,
           total_forecasts_if_run=len(tasks) * 7, pins_verified=PINS)
(OUT / "split_summary.json").write_text(json.dumps(res, indent=2, sort_keys=True) + "\n")
print(json.dumps(res, indent=2))
