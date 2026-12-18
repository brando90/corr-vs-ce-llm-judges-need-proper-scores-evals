"""Independent point estimates from the private, completed CPU run. Prints no task data."""
import argparse
import gzip
import json
from pathlib import Path
import sys

import numpy as np
from scipy.stats import pearsonr, spearmanr

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_aggregates import forecasts, need, pins, read, sha, verify


def load(path):
    with (gzip.open(path, "rb") if path.suffix == ".gz" else path.open("rb")) as f:
        rows = [json.loads(line) for line in f]
    index = {r["id"]: r for r in rows}
    need(len(index) == len(rows) == 3572, "unique items")
    return index


def metrics(q, h):
    # Average squared error of a cumulative forecast for each possible observed rating.
    k = q.shape[1]
    cdf = q.cumsum(axis=1)[:, :-1]
    loss = np.zeros(len(q))
    for y in range(k):
        loss += h[:, y] * ((cdf - (np.arange(k - 1) >= y)) ** 2).mean(axis=1)
    x, y = q @ np.arange(k, dtype=float), h @ np.arange(k, dtype=float)
    return dict(rps=loss.mean(), ce=-np.einsum("ij,ij->i", h, np.log(q)).mean(),
                tvd=(1 - np.minimum(q, h).sum(axis=1)).mean(),
                spearman=spearmanr(x, y).statistic, pearson=pearsonr(x, y).statistic)


def check(folder, work):
    decision = verify(folder)
    v, passed = forecasts(folder)
    need(passed and not decision.startswith("INCONCLUSIVE ("), "elicitation failed")
    report = read(folder / "primary_results.json")
    need("sets" in report and sha(work / "validation.json") == sha(folder / "validation.json"),
         "matching completed run")
    inp = work / "items_inputs_analysis.jsonl.gz"
    labels = work / "human_counts_analysis.jsonl.gz"
    need(sha(inp) == pins.INPUT and sha(labels) == pins.COUNTS, "private files")
    items, counts = load(inp), load(labels)
    need(set(counts) == set(items), "human roster")
    diffs = []
    for model in v["judges"]:
        f = work / "out_analysis" / (model.replace("/", "__") + ".jsonl")
        need(sha(f) == v["sha256"][f.name], "forecast digest")
        pred = load(f)
        need(set(pred) == set(items), "forecast roster")
        for s, n in pins.SIZES.items():
            ids = sorted(i for i in items if items[i]["set"] == s)
            need(len(ids) == n and all(pred[i]["set"] == s for i in ids), "split")
            observed = np.array([counts[i]["counts"] for i in ids], dtype=float)
            p = np.array([pred[i]["p_raw"] for i in ids], dtype=float)
            actual = metrics((1 - 1e-6 * p.shape[1]) * p + 1e-6,
                             observed / observed.sum(axis=1, keepdims=True))
            for key, x in actual.items():
                delta = abs(x - report["sets"][s]["judges"][model][key])
                need(delta < 1e-10, f"{model} {s} {key} difference {delta}")
                diffs.append(delta)
    need(len(diffs) == 105, "metric inventory")
    print(f"Verified {len(diffs)} point estimates, maximum absolute difference {max(diffs):.3g}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    check(args.folder, args.work)
