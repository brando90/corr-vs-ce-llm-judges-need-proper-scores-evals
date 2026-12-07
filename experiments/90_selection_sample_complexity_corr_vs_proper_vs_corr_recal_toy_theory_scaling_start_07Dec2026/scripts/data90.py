"""Experiment 90 data: five frozen public sets (Experiment 57 loader) and VeriBench R_v1 with the cert-judge Experiment 39 judge pool.

Every set is returned as dict(name, K, rule, groups [n], ratings [n, R] (-1 padded), counts [n, K], P [n, J, K] floored forecasts,
judges [J]). Item and judge filters for R_v1 are fixed in PROTOCOL.md Section 3.
"""
from __future__ import annotations

import collections
import hashlib
import json
import math
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(next((REPO / "experiments").glob("57_*/scripts"))))
sys.path.insert(0, str(REPO / "src" / "judge_scores"))
import frozen as Z  # noqa: E402
from judge_scores.core import floor_probs  # noqa: E402

RV1_SHA = "ad9ed552fc2ffac6328e6010bf6be82215dd74f1eddd791622d433126877a96c"
CERTJUDGE_REV = "11ab48e4f4597fa5da13d124d7feb56ddc231f04"
RV1_ITEMS = Path(os.environ.get("RV1_ITEMS", "/workspace/corrce_data/rv1_items.jsonl"))
CERTJUDGE_ROOT = Path(os.environ.get("CERTJUDGE_ROOT", "/workspace/cert-judge"))
HARVEST = "experiments/39_label_free_proxy_index_train_val_test_over_judge_families/results/harvest"
SETS = ["chaosnli_snli", "chaosnli_mnli", "chaosnli_alphanli", "dices350", "dices990", "veribench_rv1"]
LABEL = dict(Z.LABELS, veribench_rv1="VeriBench R_v1")


def binned_repeats_to_probs(repeats, alpha=0.5):
    """cert-judge experiments/68_*/scripts/metrics.py: bin s in [0,1] to floor(5s+0.5) in 0..5, add alpha to every bin."""
    c = np.zeros(6)
    for s in repeats:
        c[min(5, max(0, math.floor(5.0 * float(s) + 0.5 + 1e-12)))] += 1.0
    q = c + alpha
    return q / q.sum()


def load_rv1():
    raw = RV1_ITEMS.read_bytes()
    if hashlib.sha256(raw).hexdigest() != RV1_SHA:
        raise RuntimeError("R_v1 items.jsonl checksum mismatch")
    items = [json.loads(x) for x in raw.decode().splitlines() if x.strip()]
    maps = {}
    for f in sorted((CERTJUDGE_ROOT / HARVEST).glob("*.json")):
        d = json.loads(f.read_text())
        m = collections.defaultdict(list)
        for c in d["cells"]:
            if c["kind"] == "crit" and c["status"] in ("measured", "deterministic") and c.get("score") is not None:
                m[c["item"]].append(float(c["score"]))
        maps[d["config"]] = m
    if len(maps) != 60:
        raise RuntimeError(f"expected 60 harvest configs, found {len(maps)}")
    cnt = collections.Counter(i for m in maps.values() for i in m)
    keep = [it for it in sorted(items, key=lambda r: r["item"]) if cnt[it["item"]] >= 57]
    ids = [it["item"] for it in keep]
    judges = sorted(c for c, m in maps.items() if all(i in m for i in ids))
    P = np.array([[binned_repeats_to_probs(maps[j][i]) for j in judges] for i in ids])
    R = 5
    ratings = -np.ones((len(keep), R), dtype=int)
    for a, it in enumerate(keep):
        r = [int(round(float(it[p]))) for p in ("p1", "p2", "p3", "p4", "p5") if it[p] is not None]
        ratings[a, : len(r)] = r
    counts = np.stack([np.bincount(r[r >= 0], minlength=6) for r in ratings]).astype(float)
    return dict(name="veribench_rv1", K=6, rule="nrps", groups=[it["task"] for it in keep], ids=ids, ratings=ratings, counts=counts,
                P=floor_probs(P), judges=judges)


def load_all():
    d, sha = Z.load()
    out = {}
    for name in SETS[:5]:
        x = d[name]
        out[name] = dict(name=name, K=x["K"], rule=Z.PRIMARY[name], groups=x["groups"], ids=x["ids"], ratings=np.asarray(x["ratings"], int),
                         counts=x["counts"], P=x["P"], judges=list(Z.JUDGES))
    out["veribench_rv1"] = load_rv1()
    return out, sha


if __name__ == "__main__":
    D, sha = load_all()
    print("bundle sha256", sha)
    for k, v in D.items():
        nr = (v["ratings"] >= 0).sum(1)
        print(k, v["K"], v["rule"], "items", len(v["ids"]), "groups", len(set(v["groups"])), "judges", len(v["judges"]), "ratings/item", nr.min(), nr.max())
