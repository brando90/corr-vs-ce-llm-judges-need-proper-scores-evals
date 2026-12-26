"""Joint article or prompt and batch separation. Only aggregate data are written."""
from collections import Counter, defaultdict
import json
import os
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "exp134"
if not SOURCE.is_dir():
    SOURCE, = HERE.parent.glob("134_*")
sys.path.insert(0, str(SOURCE))
import run134 as r
import numpy as np

SEED, DRAWS, BOOT = 20261230, 2000, 10000
METHODS = ("proper", "spearman", "pearson", "constant")


def records(n, name):
    path = r.sibling(n) / "forecasts" / (name + ".jsonl")
    if n == 114 and name == r.previous.JUDGES[3] and not path.exists():
        return []  # Empty Sonnet file can be omitted in the supplement.
    return [json.loads(x) for x in path.read_text().splitlines() if x]


def inventory(n):
    tasks = json.loads((r.sibling(n)/f"manifest/exp{n}_sample_manifest.json").read_bytes())["tasks"]
    groups = [t["article_hash" if n == 113 else "group_id"] for t in tasks]
    batches = []
    if n == 113:
        for s in range(3):
            rows = [t for t in tasks if int(t["stratum"]) == s]
            assert len(set(t["article_hash"] for t in rows)) == len(rows) == 198
            random.Random(20261222+s).shuffle(rows)
            batches.extend([rows[i:i+18] for i in range(0, len(rows), 18)])
    elif n == 112:
        batches = [tasks[i:i+24] for i in range(0, len(tasks), 24)]
    else:
        batches = [[t for t in tasks if t["batch_id"] == b] for b in sorted({t["batch_id"] for t in tasks})]
    by_id = {t["task_id"]: i for i, rows in enumerate(batches) for t in rows}
    assert len(tasks) == len(by_id) == sum(map(len, batches))
    block = [by_id[t["task_id"]] for t in tasks]
    if n in (114, 117):
        assert block == [t["batch_id"] for t in tasks]
    edges = defaultdict(set)
    for group, b in zip(groups, block):
        edges[group].add(b)
    components = [{b} for b in range(len(batches))]
    for linked in edges.values():
        merged = set.union(*(components[b] for b in linked))
        for b in merged:
            components[b] = merged
    distinct = set(map(frozenset, components))
    report = dict(items=len(tasks), groups=len(edges), batches=len(batches),
                  batch_sizes=dict(Counter(map(len, batches))),
                  batches_per_group=dict(Counter(map(len, edges.values()))),
                  components=len(distinct), largest_component_batches=max(map(len, distinct)),
                  grouping_sha256=r.previous.sha([[t["task_id"], g, b] for t, g, b in zip(tasks, groups, block)]),
                  forecasts={})
    total = logged = mismatch = 0
    for name in r.previous.JUDGES:
        rows = records(n, name)
        ids = [x["task_id"] for x in rows]
        done = set(ids)
        assert done <= set(by_id) and len(done) == len(rows)
        total += len(rows)
        logged += sum("batch_id" in x for x in rows)
        mismatch += sum(x["batch_id"] != by_id[x["task_id"]] for x in rows if "batch_id" in x)
        report["forecasts"][name] = dict(records=len(rows), retries=sum(x["attempt"] > 0 for x in rows),
                                         missing_by_batch=dict(Counter(by_id[t] for t in set(by_id)-done)),
                                         follows_batch_order=ids == [t for t in by_id if t in done])
    assert mismatch == 0 and logged == (total if n in (114, 117) else 0)
    report.update(records=total, logged_batch_ids=logged, mismatches=mismatch)
    return report, tasks, np.asarray(block), np.asarray(groups)


def arena_labels(tasks, folder):
    import pyarrow.parquet as pq

    def text(content):
        if isinstance(content, str):
            return content
        assert all(x["type"] == "text" for x in content)
        return "".join(x["text"] or "" for x in content)

    wanted = {t["task_id"]: t for t in tasks}
    done = {}
    files = sorted((folder/"data").glob("*.parquet"))
    assert len(files) == 7
    for path in files:
        for batch in pq.ParquetFile(path).iter_batches(batch_size=512, use_threads=False,
                columns=["id", "model_a", "model_b", "winner", "conversation_a", "conversation_b"]):
            for i, rid in enumerate(batch.column("id").to_pylist()):
                tid = f"arena140k/{rid}"
                if tid not in wanted:
                    continue
                row, = batch.slice(i, 1).to_pylist()
                assert tid not in done
                names = [row["model_a"], row["model_b"]]
                ordered = sorted(names, reverse=bool(int(r.digest("exp99-order|" + tid)[:2], 16) % 2))
                assert names[0] != names[1]
                for key, model in zip(("conversation_a", "conversation_b"), names):
                    user, answer = row[key]
                    prompt = text(user["content"])
                    assert r.digest(" ".join(prompt.lower().split())) == wanted[tid]["group_id"]
                    conv = [["user", prompt], ["assistant", text(answer["content"])]]
                    side = "left" if model == ordered[0] else "right"
                    assert r.digest(json.dumps(conv, ensure_ascii=False)) == wanted[tid][side+"_output_conv_sha256"]
                winner = row["winner"]
                vote = 1 if winner in ("tie", "both_bad") else 2*ordered.index(row[winner])
                done[tid] = (vote, winner)
    assert len(done) == len(tasks) == 540
    payload, votes = [], []
    for tid in wanted:
        vote, winner = done[tid]
        payload.append(f"{tid}|{vote}|{winner}\n")
        votes.append(vote)
    digest = r.digest("".join(payload))
    assert digest == json.loads((r.sibling(114)/"manifest/sample_audit.json").read_bytes())["labels_sha256"]
    return np.eye(3, dtype=int)[votes], digest


def arena(tasks, folder):
    counts, digest = arena_labels(tasks, folder)
    hashes = {"labels_sha256": digest}
    names = tuple(j for j in r.previous.JUDGES if not j.startswith("anthropic"))
    q = []
    for name in names:
        rows = records(114, name)
        forecasts = {x["task_id"]: x["p"] for x in rows}
        assert len(rows) == len(forecasts) == len(tasks)
        values = [forecasts[t["task_id"]] for t in tasks]
        hashes[name] = r.previous.sha(values)
        q.append(values)
    q = np.array(q).transpose(1, 0, 2)
    assert q.shape == (540, 4, 3) and (q >= 0).all() and (abs(q.sum(2)-1) <= .02).all()
    return r.previous.smooth(q), counts, names, hashes, np.zeros(q.shape[:2], bool)


def choices(q, counts, val, rng):
    items = val[rng.random((DRAWS, len(val))).argsort(1)[:, :100]]
    y = r.ballot(counts[items], rng)
    k = counts.shape[1]
    cdf = q.cumsum(-1)[..., :-1]
    targets = (y[..., None] <= np.arange(k-1))
    score = ((cdf[items]-targets[:, :, None, :])**2).mean((1, 3))
    priority = rng.random((DRAWS, q.shape[1]))
    chosen, ties, fallback = r.selection((q @ np.arange(k))[items], y, score, priority)
    marginal = r.previous.smooth(np.eye(k)[y].mean(1))
    return chosen[:, [0, 2, 3]], marginal, ties[:, [0, 2, 3]], fallback[:, [0, 2, 3]], items, y, priority


def test_losses(q, counts, test, chosen, marginal):
    h = counts[test] / counts[test].sum(-1, keepdims=True)
    g = h.cumsum(-1)[..., :-1]
    f = q[test].cumsum(-1)[..., :-1]
    judge_losses = (f*f + (1-2*f)*g[:, :, None, :]).mean((1, 3))
    selected = judge_losses[:, chosen].mean(1)
    ref = marginal.cumsum(-1)[..., :-1]
    base = ((ref**2).mean(0) + (1 - 2*ref.mean(0))*g.mean(1)).mean(1)
    return np.column_stack((selected, base))


def evaluate(n, s, q, counts, names, block, groups, missing):
    split, selection, boot = [np.random.default_rng(x) for x in np.random.SeedSequence([SEED, n, s]).spawn(3)]
    permutation = split.permutation(np.unique(block))
    rows = np.array([np.flatnonzero(block == b) for b in permutation])
    assert rows.shape == ((11, 18) if n == 113 else (30, 18))
    take = 6 if n == 113 else 15
    val, test = rows[:take].ravel(), rows[take:]
    assert len(set(groups)) == len(groups) and not set(groups[val]).intersection(groups[test.ravel()])
    chosen, marginal, ties, fallback, *_ = choices(q, counts, val, selection)
    losses = test_losses(q, counts, test, chosen, marginal)
    point = losses.mean(0)
    samples = losses[boot.integers(len(test), size=(BOOT, len(test)))].mean(1)
    assert min(samples[:, 3]) > 0
    report = dict(judges=names, missing=missing.sum(0).tolist(), validation_batches=permutation[:take].tolist(),
                  test_batches=permutation[take:].tolist(), validation_items=len(val), test_items=test.size,
                  selection_counts=[np.bincount(x, minlength=len(names)).tolist() for x in chosen.T],
                  tie_counts=ties.sum(0).tolist(), fallback_counts=fallback.sum(0).tolist(),
                  losses={}, skill={}, gain={})
    for i, method in enumerate(METHODS):
        report["losses"][method] = r.interval(point[i], samples[:, i])
        if i < 3:
            report["skill"][method] = r.interval(100*(1-point[i]/point[3]), 100*(1-samples[:, i]/samples[:, 3]))
        if i in (1, 2):
            gain = 100*(samples[:, i]-samples[:, 0])/samples[:, 3]
            tails = min((gain <= 0).sum(), (gain >= 0).sum())
            report["gain"][method] = dict(r.interval(100*(point[i]-point[0])/point[3], gain),
                                          p=float(min(1, 2*(tails+1)/(BOOT+1))))
    return report


def adjust(reports):
    tests = [v for rep in reports for v in rep["gain"].values()]
    for test, p in zip(tests, r.previous.holm([v["p"] for v in tests])):
        test.update(p_holm=float(p), positive=bool(test["estimate"] > 0 and p < .05))


def run():
    data = dict(seed=SEED, draws=DRAWS, votes=100, bootstrap=BOOT, methods=METHODS, inventory={}, frank={})
    for n in (112, 113, 114, 117):
        audit, tasks, block, groups = inventory(n)
        data["inventory"][n] = audit
        if n == 113:
            q, c, articles, names, hashes, missing = r.inputs(n, Path(os.environ["FRANK_RAW_DIR"]))
            assert np.array_equal(groups, articles)
            data["frank_hashes"] = hashes
            for s in range(3):
                keep = np.array([t["stratum"] == s for t in tasks])
                data["frank"][s] = evaluate(n, s, q[keep], c[keep], names, block[keep], groups[keep], missing[keep])
            adjust(data["frank"].values())
        if n == 114 and "ARENA_RAW_DIR" in os.environ:
            q, c, names, hashes, missing = arena(tasks, Path(os.environ["ARENA_RAW_DIR"]))
            data["arena_hashes"] = hashes
            data["arena"] = evaluate(n, 0, q, c, names, block, groups, missing)
            adjust([data["arena"]])
    name = "results136.json" if "arena" in data else "partial136.json"
    (HERE/name).write_text(json.dumps(data, indent=2, sort_keys=True, allow_nan=False)+"\n")
    for panel, report in list(data["frank"].items()) + ([("Arena", data["arena"])] if "arena" in data else []):
        print(panel, [round(report["losses"][m]["estimate"], 5) for m in METHODS], report["gain"])


if __name__ == "__main__":
    run()
