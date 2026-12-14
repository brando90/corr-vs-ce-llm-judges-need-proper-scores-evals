#!/usr/bin/env python3
"""Exp 94 data prep: build items.jsonl for the four never-used rating sets (no model calls)."""
import csv, json, ast, collections, sys
from pathlib import Path
D = Path(sys.argv[1]); out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
items = []
# 1 Humicroedit subtask-1 test: 5 grades 0-3 per edited headline
for r in csv.DictReader(open(D / "humicroedit/semeval-2020-task-7-dataset/subtask-1/test.csv")):
    o = r["original"]; a, b = o.index("<"), o.index("/>")
    word = o[a + 1:b]; edited = o[:a] + r["edit"] + o[b + 2:]; orig = o[:a] + word + o[b + 2:]
    c = [0] * 4
    for g in r["grades"].strip():
        c[int(g)] += 1
    if sum(c) >= 3:
        items.append(dict(set="humicroedit", id="humicroedit/" + r["id"], counts=c, fields=dict(original=orig, edited=edited, word=word, edit=r["edit"])))
# 2 SBIC v2 test: offensiveYN per annotator (0, 0.5, 1) -> ordinal 0/1/2; posts with >= 3 ratings
by = collections.OrderedDict()
for r in csv.DictReader(open(D / "sbic/SBIC.v2.tst.csv")):
    if r["offensiveYN"] == "":
        continue
    k = r["post"]
    by.setdefault(k, [0, 0, 0])[{"0.0": 0, "0.5": 1, "1.0": 2}[r["offensiveYN"]]] += 1
for i, (post, c) in enumerate(by.items()):
    if sum(c) >= 3:
        items.append(dict(set="sbic_offensive", id=f"sbic_offensive/{i}", counts=c, fields=dict(post=post)))
# 3,4 DynaSent v1.1 R1 and R2 test: 5 workers; ordinal valence negative < neutral or mixed < positive
for nm, f in (("dynasent_r1", "dynasent-v1.1-round01-yelp-test.jsonl"), ("dynasent_r2", "dynasent-v1.1-round02-dynabench-test.jsonl")):
    for l in open(D / "dynasent/dynasent-v1.1" / f):
        r = json.loads(l); ld = r["label_distribution"]
        if isinstance(ld, str):
            ld = ast.literal_eval(ld)
        c = [len(ld.get("negative", [])), len(ld.get("neutral", [])) + len(ld.get("mixed", [])), len(ld.get("positive", []))]
        c4 = [len(ld.get(k, [])) for k in ("negative", "neutral", "mixed", "positive")]
        if sum(c) >= 3:
            items.append(dict(set=nm, id=f"{nm}/{r['text_id']}", counts=c, counts4=c4, fields=dict(sentence=r["sentence"])))
with open(out / "items.jsonl", "w") as fh:
    for it in items:
        fh.write(json.dumps(it) + "\n")
cnt = collections.Counter(it["set"] for it in items)
rat = collections.defaultdict(list)
for it in items:
    rat[it["set"]].append(sum(it["counts"]))
print({k: (cnt[k], round(sum(rat[k]) / len(rat[k]), 2), min(rat[k])) for k in cnt})
