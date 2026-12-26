"""Fixed-budget choice using individual votes or two-vote means. Raw forecasts only."""
import argparse
import json
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "exp134"
if not SOURCE.is_dir():
    SOURCE, = HERE.parent.glob("134_*")
sys.path.insert(0, str(SOURCE))
import run134 as r
import numpy as np

SECOND_SEED = 20261229
NAMES = ("proper", "spearman", "pearson")
PLANS = ("100x1", "50x2")


def second_vote(counts, first, rng):
    remaining = counts - np.eye(counts.shape[-1], dtype=int)[first]
    assert (remaining >= 0).all() and (remaining.sum(-1) >= 1).all()
    return r.ballot(remaining, rng)


def choose(mu, table, items, votes, priorities):
    # Table contains only the original forecasts. Score each ballot before averaging.
    proper = np.mean([table[items, y] for y in votes], axis=0).mean(1)
    target = np.mean(votes, axis=0)
    # Use exactly the Experiment 134 selection, retaining only the three prespecified columns.
    return tuple(x[:, [0, 2, 3]] for x in r.selection(mu[items], target, proper, priorities))


def evaluate(counts, rows, take, prepared, weights, rng, extra):
    table, mu, risks, hist = prepared
    a, reserved, test = r.allocate(weights, rows, take, rng)
    first = r.ballot(counts[a], rng)
    # Match the 134 random stream without using any reserved grade. Only vote totals matter.
    rng.integers(counts.sum(-1)[reserved])
    priorities = rng.random((len(a), mu.shape[1]))
    short, initial = a[:, :50], first[:, :50]
    second = second_vote(counts[short], initial, extra)
    wide = choose(mu, table, a, [first], priorities)
    deep = choose(mu, table, short, [initial, second], priorities)
    ids, ties, fallback = (np.stack([x, y], axis=1) for x, y in zip(wide, deep))

    # Neither the evaluation votes nor the normalizing constant participate in selection.
    h = test @ hist
    q = r.previous.smooth(np.eye(counts.shape[1])[first].mean(1))
    f, g = q.cumsum(1)[:, :-1], h.cumsum(1)[:, :-1]
    base = (f*f - 2*f*g + g).mean(1)
    loss = (test @ risks)[np.arange(len(a))[:, None, None], ids]
    return loss, base, ids, ties, fallback, int((initial == second).sum())


def paired(delta, denominator, primary=False):
    values = 100*delta/denominator
    out = r.interval(values[0], values[1:])
    if primary:
        tails = min((values[1:] <= 0).sum(), (values[1:] >= 0).sum())
        out["p_unadjusted"] = min(1., float(2*(1+tails)/len(values)))
    return out


def analyze(n, raw):
    name, take, cut = r.PANELS[n]
    q, counts, block, judges, hashes, missing = r.inputs(n, raw)
    prior = json.loads((SOURCE/"results134.json").read_bytes())[name]
    assert hashes == prior["input_sha256"] and (counts.sum(1) >= 2).all()
    rows = np.stack([np.flatnonzero(block == b) for b in np.unique(block)])
    table, mu, risks, hist = r.metrics(q, counts, rows, cut)
    prepared = table[..., 0].copy(), mu, risks[:, :, 0, 0].copy(), hist
    del table, risks
    main, draw, resample = map(np.random.default_rng, np.random.SeedSequence([r.SEED, n]).spawn(3))
    extra_main, extra_boot = map(np.random.default_rng, np.random.SeedSequence([SECOND_SEED, n]).spawn(2))
    weights, rejected = r.resamples(len(rows), take, draw)
    assert rejected == prior["redrawn_bootstrap_samples"]
    picks = np.zeros((2, 3, len(judges)), dtype=int)
    ties, fallback = np.zeros((2, 3), dtype=int), np.zeros((2, 3), dtype=int)
    same = 0

    def collect(blocks, reps, rng, extra, record=False):
        nonlocal same
        losses, refs = [], []
        for pos in range(0, len(blocks)*reps, 100):
            ix = np.arange(pos, min(pos+100, len(blocks)*reps))//reps
            loss, ref, ids, tied, undefined, equal = evaluate(
                counts, rows, take, prepared, blocks[ix], rng, extra)
            losses.append(loss)
            refs.append(ref)
            if record:
                for j in range(len(judges)):
                    picks[:, :, j] += (ids == j).sum(0)
                same += equal
                ties[:] += tied.sum(0)
                fallback[:] += undefined.sum(0)
        return (np.concatenate(losses).reshape(len(blocks), reps, 2, 3).mean(1),
                np.concatenate(refs).reshape(len(blocks), reps).mean(1))

    point, ref = collect(np.ones((1, len(rows)), dtype=int), r.REPEATS, main, extra_main, True)
    boot, boot_base = collect(weights, r.INNER, resample, extra_boot)
    loss = np.concatenate([point, boot])
    base = np.concatenate([ref, boot_base])
    assert np.isfinite(loss).all() and (base > 0).all()
    assert np.isclose(base[0], prior["original"]["constant"]["risk"]["estimate"], atol=1e-12, rtol=0)
    support = np.percentile((weights > 0).sum(1)-2*take, [0, 50, 100]).tolist()
    assert support == prior["bootstrap_test_groups_min_median_max"]
    values, freq = np.unique(counts.sum(1), return_counts=True)
    report = {"input_sha256": hashes, "judges": judges, "missing_by_judge": missing.sum(0).tolist(),
              "rating_histogram": dict(zip(map(str, values), freq.tolist())),
              "test_groups": len(rows)-2*take, "test_items": (len(rows)-2*take)*rows.shape[1],
              "bootstrap_test_groups_min_median_max": support, "redrawn_bootstrap_samples": rejected,
              "same_grade_pairs": same, "total_pairs": 50*r.REPEATS,
              "reference_risk": r.interval(ref[0], boot_base), "cross_budget": {},
              "allocation_50x2_minus_100x1": {}}
    for j, method in enumerate(NAMES):
        old = prior["original"][method]["risk"]
        np.testing.assert_allclose([loss[0, 0, j], *np.percentile(loss[1:, 0, j], [2.5, 97.5])],
                                   [old["estimate"], *old["ci95"]], atol=1e-12, rtol=0)
        old_idx = prior["selector_order"].index(method)
        assert picks[0, j].tolist() == prior["selection"]["selection_counts"][old_idx]
        report["allocation_50x2_minus_100x1"][method] = paired(loss[:, 1, j] - loss[:, 0, j], base)
        if j:
            report["cross_budget"][method] = paired(loss[:, 1, j] - loss[:, 0, 0], base, True)
        for plan, label in enumerate(PLANS):
            entry = {"selection_counts": picks[plan, j].tolist(), "ties": int(ties[plan, j]),
                     "undefined_fallback": int(fallback[plan, j]),
                     "risk": r.interval(loss[0, plan, j], loss[1:, plan, j])}
            if j:
                entry["minus_proper"] = paired(loss[:, plan, j] - loss[:, plan, 0], base)
            report.setdefault(label, {})[method] = entry
    return report


def run(raw, partial=False):
    data = {"seed": r.SEED, "second_vote_seed": SECOND_SEED, "allocations": r.REPEATS,
            "bootstrap": r.BOOT, "splits_per_replicate": r.INNER, "partial": partial}
    primary = []
    for n, (name, _, _) in r.PANELS.items():
        if partial and n == 113:
            continue
        panel = data[name] = analyze(n, raw)
        primary.extend(panel["cross_budget"].values())
        print(name, panel["cross_budget"], flush=True)
    if not partial:
        assert len(primary) == 6
        for cell, p in zip(primary, r.previous.holm([row["p_unadjusted"] for row in primary])):
            cell["p_holm"] = float(p)
            cell["positive"] = bool(cell["estimate"] > 0 and p < .05)
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--frank-dir", type=Path, default=Path(os.environ.get("FRANK_RAW_DIR", ".")))
    parser.add_argument("--helpsteer-only", action="store_true")
    args = parser.parse_args()
    result = run(args.frank_dir, args.helpsteer_only)
    output = "partial135.json" if args.helpsteer_only else "results135.json"
    (HERE/output).write_text(json.dumps(result, indent=2, allow_nan=False)+"\n")
