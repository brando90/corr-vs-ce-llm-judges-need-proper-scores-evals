"""Independent selection, calibration and evaluation using frozen human votes and forecasts."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def sibling(n):
    directory = HERE.parent / f"exp{n}"
    if directory.is_dir():
        return directory
    directory, = HERE.parent.glob(f"{n}_*")
    return directory


sys.path.insert(0, str(sibling(133)))
import run133 as previous  # also sets single-thread limits before NumPy loads
import numpy as np
from scipy.stats import rankdata

SEED, REPEATS, BOOT, INNER = 20261228, 2000, 1000, 20
MODES = ("original", "recalibrated")
METHODS = ("proper", "mean_error", "spearman", "pearson", "constant")
PANELS = {112: ("helpsteer2", 5, 3), 117: ("helpsteer3", 17, 4), 113: ("frank", 34, 1)}
SOURCES = {"human_annotations_sentence.json": "a17c6fb1f66b14e3f2d2c11fa9037839a34fa6c3f4ac3932c1da6a4771ec111f",
           "benchmark_data.json": "37b2871cf526cf7726f7cedf017f7abee0e826e709a91501ebbd7f9f644cdc05"}


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def factual_votes(sentences):
    # An annotator passes a summary only if all their sentence tags are NoE.
    failed = {}
    for sentence in sentences:
        for key, tags in sentence.items():
            if not isinstance(tags, list):
                tags = [tags]
            failed[key] = failed.get(key, False) or any(t != "NoE" for t in tags)
    assert len(failed) == 3
    return [sum(failed.values()), 3 - sum(failed.values())]


def frank_inputs(raw):
    root = sibling(113)
    tasks = json.loads((root / "manifest/exp113_sample_manifest.json").read_bytes())["tasks"]
    ids = {t["task_id"]: i for i, t in enumerate(tasks)}
    assert len(ids) == len(tasks) == 594
    for name, expected in SOURCES.items():
        if hashlib.sha256((raw/name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Unexpected FRANK revision for {name}")
    articles = {row["hash"]: digest(row["article"])
                for row in json.loads((raw/"benchmark_data.json").read_bytes()) if row.get("article")}
    counts = np.zeros((594, 2), dtype=int)
    for row in json.loads((raw/"human_annotations_sentence.json").read_bytes()):
        article, summary = row["hash"], row["summary"]
        tid = "frk/" + digest(f"{article}|{row['model_name']}|{summary}")[:16]
        if tid not in ids:
            continue
        i = ids[tid]
        task = tasks[i]
        assert not counts[i].any() and task["article_hash"] == article
        assert task["document_sha256"] == articles[article] and task["summary_sha256"] == digest(summary)
        counts[i] = factual_votes(row["summary_sentences_annotations"])
    assert (counts.sum(1) == 3).all()
    groups = np.array([t["article_hash"] for t in tasks])
    assert len(set(groups)) == 198 and (np.unique(groups, return_counts=True)[1] == 3).all()
    q = np.full((594, 6, 2), .5)
    missing = np.ones((594, 6), dtype=bool)
    hashes = dict(SOURCES, task_counts=previous.sha(counts.tolist()), task_order=previous.sha(list(ids)))
    for j, name in enumerate(previous.JUDGES):
        for line in (root/"forecasts"/f"{name}.jsonl").read_text().splitlines():
            row = json.loads(line)
            i = ids[row["task_id"]]
            p = np.asarray(row["p"])
            assert missing[i, j] and p.shape == (2,) and (p >= 0).all() and 0 < p.sum() < np.inf
            q[i, j], missing[i, j] = p, False
        hashes[name] = previous.sha([None if m else x.tolist() for x, m in zip(q[:, j], missing[:, j])])
    assert missing.sum(0).tolist() == [0, 0, 18, 0, 0, 0]
    return previous.smooth(q), counts, groups, previous.JUDGES, hashes, missing


def inputs(n, raw):
    if n == 113:
        return frank_inputs(raw)
    if n == 117:
        tasks = json.loads((sibling(n)/"manifest/exp117_sample_manifest.json").read_bytes())["tasks"]
        for t in tasks:
            assert t["swap"] == (digest("exp117-ab|" + t["task_id"])[0] in "89abcdef")
        assert sum(t["swap"] for t in tasks) == 255
    return previous.load(n)


def resamples(groups, take, rng):
    weights, rejected = [], 0
    while len(weights) < BOOT:
        block = rng.multinomial(groups, np.full(groups, 1/groups), size=BOOT-len(weights))
        valid = (block > 0).sum(1) > 2*take
        weights.extend(block[valid])
        rejected += int((~valid).sum())
    return np.asarray(weights), rejected


def allocate(multiplicity, rows, take, rng):
    """Each row in multiplicity is a corpus. Keep all copies of a group in one partition."""
    ids = np.argsort(np.where(multiplicity > 0, rng.random(multiplicity.shape), np.inf), axis=1)
    seats = ids[:, :2*take]
    assert np.all(np.take_along_axis(multiplicity, seats, axis=1) > 0)
    test = multiplicity.copy()
    np.put_along_axis(test, seats, 0, axis=1)
    assert np.all(test.sum(1) > 0)

    def sample(groups):
        candidates = rows[groups].reshape(len(groups), -1)
        index = rng.random(candidates.shape).argsort(1)[:, :100]
        assert index.shape[1] == 100
        return np.take_along_axis(candidates, index, axis=1)

    return sample(seats[:, :take]), sample(seats[:, take:]), test / test.sum(1, keepdims=True)


def ballot(counts, rng):
    rank = rng.integers(counts.sum(-1))
    return (rank[..., None] >= counts.cumsum(-1)).sum(-1)


def corr(x, y):
    x = x - x.mean(1, keepdims=True)
    y = y - y.mean(1, keepdims=True)
    den = np.sqrt((x*x).sum(1) * (y*y).sum(1)[:, None])
    ok = (x.std(1) >= 1e-12) & (y.std(1)[:, None] >= 1e-12)
    return np.divide(np.einsum("dnj,dn->dj", x, y), den, out=np.full_like(den, -np.inf), where=ok)


def selection(mu, y, proper, priorities):
    scores = np.stack([-proper, -((mu-y[..., None])**2).mean(1),
                       corr(rankdata(mu, axis=1), rankdata(y, axis=1)), corr(mu, y)], axis=1)
    fallback = ~np.isfinite(scores).any(2)
    winners = scores >= scores.max(2, keepdims=True) - 1e-12
    ties = (winners.sum(2) > 1) & ~fallback
    return np.where(winners, priorities[:, None], -1).argmax(2), ties, fallback


def metrics(q, counts, rows, cut):
    f = previous.grid_cdf(q)
    table = previous.by_vote(f)[..., 1].copy()
    h = counts/counts.sum(1, keepdims=True)
    risk = np.einsum("ny,nyjg->njg", h, table)
    predicted = 1 - f[..., cut-1]
    per_group = np.stack([risk, predicted], axis=-1)[rows].mean(1)
    return table, q @ np.arange(q.shape[-1]), per_group, h[rows].mean(1)


def evaluate(counts, rows, take, cut, prepared, weights, rng):
    table, mu, test_metrics, h = prepared
    a, b, test = allocate(weights, rows, take, rng)
    y, z = ballot(counts[a], rng), ballot(counts[b], rng)
    decision, ties, fallback = selection(mu[a], y, table[a, y, :, 0].mean(1),
                                          rng.random((len(a), mu.shape[1])))
    fitted, fit_ties = previous.calibrate(table[b, z].mean(1))
    maps = np.take_along_axis(fitted, decision, axis=1)
    # Test groups enter only after selection and fitting.
    outcomes = np.einsum("db,bjgc->djgc", test, test_metrics)
    hist = test @ h
    observed = hist[:, cut:].sum(1)
    labels = np.eye(counts.shape[1])
    marginal = previous.smooth(np.stack([labels[y].mean(1),
                                         (labels[y].mean(1)+labels[z].mean(1))/2], axis=1))
    f = marginal.cumsum(-1)[..., :-1]
    g = hist.cumsum(-1)[:, None, :-1]
    reference = np.stack([(f*f - 2*f*g + g).mean(-1), 1-f[..., cut-1]], axis=-1)
    d = np.arange(len(a))[:, None]
    selected = np.stack([outcomes[d, decision, 0], outcomes[d, decision, maps]], axis=1)
    both = np.concatenate([selected, reference[:, :, None]], axis=2)
    error = np.abs(both[..., 1] - observed[:, None, None])
    return np.stack([both[..., 0], 100*both[..., 1], 100*error], axis=-1), 100*observed, {
        "choices": decision, "ties": ties, "fallback": fallback, "grid_ties": fit_ties}


def summarize(mean):
    """Compute skill after pooling risks. Final axis is risk, pass rate, absolute error and skill."""
    skill = 100*(1 - mean[..., 0]/mean[..., -1:, 0])
    return np.concatenate([mean, skill[..., None]], axis=-1)


def interval(point, replicates):
    assert np.isfinite(point) and np.isfinite(replicates).all()
    return {"estimate": float(point), "ci95": np.percentile(replicates, [2.5, 97.5]).tolist()}


def analyze(n, raw):
    name, take, cut = PANELS[n]
    q, counts, block, judges, hashes, missing = inputs(n, raw)
    rows = np.stack([np.flatnonzero(block == label) for label in np.unique(block)])
    prepared = metrics(q, counts, rows, cut)
    main_rng, draw_rng, boot_rng = map(np.random.default_rng, np.random.SeedSequence([SEED, n]).spawn(3))
    boot, rejected = resamples(len(rows), take, draw_rng)
    remaining = (boot > 0).sum(1)-2*take
    details = {"selection_counts": np.zeros((4, len(judges)), dtype=int),
               "ties": np.zeros(4, dtype=int), "fallback": np.zeros(4, dtype=int), "grid_ties": 0}

    def collect(blocks, repeats, rng, record=False):
        result, human = [], []
        for first in range(0, len(blocks)*repeats, 100):
            index = np.arange(first, min(first+100, len(blocks)*repeats))//repeats
            vals, rates, stats = evaluate(counts, rows, take, cut, prepared, blocks[index], rng)
            result.append(vals)
            human.append(rates)
            if record:
                details["selection_counts"] += np.stack([np.bincount(ids, minlength=len(judges))
                                                         for ids in stats["choices"].T])
                for kind in ("ties", "fallback"):
                    details[kind] += stats[kind].sum(0)
                details["grid_ties"] += stats["grid_ties"]
        arr = np.concatenate(result).reshape(len(blocks), repeats, 2, 5, 3)
        return summarize(arr.mean(1)), np.concatenate(human).reshape(len(blocks), repeats).mean(1)

    point, obs = collect(np.ones((1, len(rows)), dtype=int), REPEATS, main_rng, True)
    samples, obs_boot = collect(boot, INNER, boot_rng)
    report = {"input_sha256": hashes, "judges": judges, "missing_by_judge": missing.sum(0).tolist(),
              "cut": cut, "votes": int(counts.sum()), "items": len(counts), "groups": len(rows),
              "groups_per_fit_stage": take, "test_groups": len(rows)-2*take,
              "test_items": (len(rows)-2*take)*rows.shape[1],
              "bootstrap_test_groups_min_median_max": np.percentile(remaining, [0, 50, 100]).tolist(),
              "redrawn_bootstrap_samples": rejected, "human_pass_percent": interval(obs[0], obs_boot),
              "selector_order": list(METHODS[:-1]),
              "selection": {k: v.tolist() if isinstance(v, np.ndarray) else v for k, v in details.items()}}
    for m, mode in enumerate(MODES):
        report[mode] = {}
        for i, method in enumerate(METHODS):
            item = {key: interval(point[0, m, i, j], samples[:, m, i, j]) for j, key in enumerate(
                    ("risk", "predicted_pass_percent", "absolute_pass_error_pp", "skill_sp"))}
            if 0 < i < 4:
                for key, j, sign in (("gain_sp", 3, -1), ("pass_error_reduction_pp", 2, 1)):
                    delta = sign*(samples[:, m, i, j] - samples[:, m, 0, j])
                    item[key] = interval(sign*(point[0, m, i, j]-point[0, m, 0, j]), delta)
                    if m == 1 and j == 3:
                        tail = min((delta <= 0).sum(), (delta >= 0).sum())
                        item[key]["p_unadjusted"] = min(1., float(2*(1+tail)/(BOOT+1)))
            report[mode][method] = item
    return report


def run(raw, partial=False):
    out = {"seed": SEED, "allocations": REPEATS, "bootstrap": BOOT, "splits_per_replicate": INNER,
           "partial": partial, "grid": previous.GRID}
    primary = []
    for n, (name, _, _) in PANELS.items():
        if partial and n == 113:
            continue
        panel = out[name] = analyze(n, raw)
        primary.extend(panel["recalibrated"][k]["gain_sp"] for k in METHODS[1:-1])
        print(name, panel["bootstrap_test_groups_min_median_max"], panel["redrawn_bootstrap_samples"],
              [round(v["estimate"], 4) for v in primary[-3:]], flush=True)
    if not partial:
        assert len(primary) == 9
        for v, p in zip(primary, previous.holm([d["p_unadjusted"] for d in primary])):
            v["p_holm"] = float(p)
            v["positive"] = bool(v["estimate"] > 0 and p < .05)
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--frank-dir", type=Path, default=Path(os.environ.get("FRANK_RAW_DIR", ".")))
    parser.add_argument("--helpsteer-only", action="store_true")
    options = parser.parse_args()
    result = run(options.frank_dir, options.helpsteer_only)
    file = "partial134.json" if options.helpsteer_only else "results134.json"
    (HERE / file).write_text(json.dumps(result, indent=2, allow_nan=False)+"\n")
