"""Prepare text-only inputs and separate local vote files from pinned Figshare TSVs."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re

import pandas as pd

HERE = Path(__file__).resolve().parent
PLAN = (HERE / "PREREG.md").read_text()
# The frozen 7038038 digest has an extra leading zero. Compare the
# same integer in canonical 64-digit SHA-256 notation. Never drop bits.
FILES = dict(re.findall(r"^- (\d+) (0?[a-f0-9]{64})$", PLAN, re.M))
assert set(FILES) == {'7038038', '7394506', '7394542'}
FILES = {k: f'{int(v, 16):064x}' for k, v in FILES.items()}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def clean(text):
    return text.replace("NEWLINE_TOKEN", "\n").replace("TAB_TOKEN", " ").strip()


def norm(text):
    return " ".join(text.casefold().split())


def save(path, obj):
    path.write_text(json.dumps(obj, indent=2, sort_keys=True, allow_nan=False) + "\n")


def read(root, key):
    path = root / (key + ".tsv")
    assert sha(path.read_bytes()) == FILES[key], key
    df = pd.read_csv(path, sep="\t", keep_default_na=False)
    assert (df.rev_id.astype("int64") == df.rev_id).all()
    df.rev_id = df.rev_id.astype("int64")
    return df


def construct(root):
    tox = read(root, "7394542")
    old = set(tox.rev_id)
    old_text = {norm(clean(x)) for x in tox.comment}
    comments = read(root, "7038038")
    assert comments.rev_id.is_unique
    votes = read(root, "7394506")
    assert set(votes.rev_id) == set(comments.rev_id)
    grade = votes.aggression_score
    assert grade.isin(range(-3, 4)).all()
    assert (votes.aggression == (grade < 0)).all()
    ratings = defaultdict(list)
    for rid, worker, _, score in votes[["rev_id", "worker_id", "aggression", "aggression_score"]].itertuples(index=False, name=None):
        ratings[rid].append((int(worker), int(score) + 3))
    rows, seen = [], set()
    for rid, raw in zip(comments.rev_id, comments.comment):
        text = clean(raw)
        if rid in old or norm(text) in old_text or not 20 <= len(text) <= 600:
            continue
        if "<|" in text or "|>" in text:
            continue
        rat = ratings[rid]
        if len(rat) < 8 or len({w for w, _ in rat}) != len(rat):
            continue
        rows.append((sha(f"149|{rid}".encode()), text, rat))
    eligible = []
    for row in sorted(rows):
        key = norm(row[1])
        if key not in seen:
            seen.add(key)
            eligible.append(row)
    print("source, excluded revision IDs, eligible unique", len(comments),
          len(set(comments.rev_id) & old), len(eligible))
    return eligible


def prepare(root, stage, out):
    rows = construct(root)
    if stage == "pilot":
        parts = dict(calibration=1024, pilot=800)
    else:
        n = json.loads((HERE / "pilot.json").read_text())["n"]
        assert n in (1536, 2304, 3072)
        parts = dict(validation=n, test=n)
    start = 0 if stage == "pilot" else 1824
    subset = rows[start:start + sum(parts.values())]
    assert len(subset) == len(set(t for t, _, _ in subset)) == sum(parts.values())
    prompts = root / f"{stage}.jsonl"
    prompts.write_text("".join(json.dumps(dict(task_id=t, comment=x)) + "\n" for t, x, _ in subset))
    labels = root / f"{stage}_votes.json"
    save(labels, {t: v for t, _, v in subset})
    receipt = dict(stage=stage, parts=parts, eligible=len(rows), inputs=FILES,
                   prompts_sha256=sha(prompts.read_bytes()), votes_sha256=sha(labels.read_bytes()))
    save(out / f"{stage}_receipt.json", receipt)
    print(receipt)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("stage", choices=["pilot", "main"])
    p.add_argument("--out", type=Path, default=HERE)
    a = p.parse_args()
    prepare(a.root, a.stage, a.out)
