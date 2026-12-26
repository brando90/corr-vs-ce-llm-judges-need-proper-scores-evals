"""Experiment 132A. Source-disjoint Humicroedit reanalysis, no fitting or model calls.

Run python3 run_a.py alongside PROTOCOL.md. Randomness is local to one
replicate at a time. Both arms share source partitions and held-out risks.
"""
import gzip
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.stats import rankdata

HERE = Path(__file__).resolve().parent
SEED, DRAWS, SPLITS, BUDGET = 20261225, 1000, 50, 100
POLICIES = ("proper", "spearman", "pearson")
ARMS = ("primary", "sensitivity")


def floor(p):
    return (1 - 4e-6) * p + 1e-6


def loss(q, h):
    """Expected normalized ranked probability score under an empirical law."""
    f = np.cumsum(q, axis=-1)[..., :-1]
    g = np.cumsum(h, axis=-1)[..., :-1]
    return (f * f - 2 * f * g + g).mean(axis=-1)


def load_data():
    root = HERE.parent / "exp94"
    if not root.exists():
        root, = HERE.parent.glob("94_*")
    frozen = root / "data_frozen"
    items = frozen / "items.jsonl.gz"
    files = sorted((frozen / "forecasts").glob("*.jsonl.gz"))
    published = root / "results" / "hypotheses.json"
    if len(files) != 7:
        raise ValueError("Expected exactly seven frozen forecasts")
    hashes = {str(f.relative_to(root)): hashlib.sha256(f.read_bytes()).hexdigest()
              for f in [items, *files, published]}
    with gzip.open(items) as stream:
        rows = [r for r in map(json.loads, stream) if r["set"] == "humicroedit"]
    ids = [r["id"] for r in rows]
    names = [" ".join(r["fields"]["original"].lower().split()) for r in rows]
    _, groups = np.unique(names, return_inverse=True)
    c = np.array([r["counts"] for r in rows], float)
    if (len(set(ids)) != 3024 or len(rows) != 3024 or not all(names)
            or c.shape != (3024, 4) or not np.all(c.sum(axis=1) >= 3)
            or (c < 0).any() or not np.array_equal(c, np.floor(c))):
        raise ValueError("Incomplete or invalid Humicroedit inputs")
    forecasts = []
    for f in files:
        with gzip.open(f) as stream:
            records = [r for r in map(json.loads, stream) if r["set"] == "humicroedit"]
        table = {r["id"]: r["p_raw"] for r in records}
        if len(records) != len(ids) or set(table) != set(ids):
            raise ValueError(f"Missing or duplicate predictions in {f.name}")
        forecasts.append([table[i] for i in ids])
    p = np.stack(forecasts, axis=1)
    if (p.shape != (len(ids), 7, 4) or not np.isfinite(p).all()
            or np.min(p) < 0 or not np.allclose(p.sum(axis=-1), 1, atol=1e-12, rtol=0)):
        raise ValueError("Invalid four-label forecasts")
    old = json.loads(published.read_text())["H4_primary"]
    metadata = dict(input_sha256=hashes, judges=[f.name.removesuffix(".jsonl.gz") for f in files],
                    published_edit_level_mean_lo_hi={
                        k: old["vs_" + k]["per_set_points"]["humicroedit"] for k in POLICIES[1:]})
    return c, floor(p), groups, metadata


def corr(x, y, ranks=False):
    """Inputs have shape (split, item, judge) and (split, item)."""
    if ranks:
        x = rankdata(x, axis=1)
        y = rankdata(y, axis=1)
    x = x - x.mean(axis=1, keepdims=True)
    y = y - y.mean(axis=1, keepdims=True)
    xx = np.sum(x*x, axis=1)
    yy = np.sum(y*y, axis=1)[:, None]
    good = (xx >= x.shape[1]*1e-24) & (yy >= x.shape[1]*1e-24)
    return np.divide(np.einsum("sij,si->sj", x, y), np.sqrt(xx*yy),
                     where=good, out=np.full_like(xx, -np.inf))


def pick(scores, rng):
    top = scores.max(axis=-1, keepdims=True)
    tied = scores >= top - 1e-12
    # If all correlations are undefined, every judge is eligible.
    winner = np.argmax(np.where(tied, rng.random(scores.shape), -1), axis=-1)
    return winner, (tied.sum(axis=-1) > 1).sum(axis=0), (~np.isfinite(top[..., 0])).sum(axis=0)


def partition(rng, group, size, ordered, offsets, splits, n):
    """Bootstrap source groups, then draw two paired validation budgets."""
    m = len(size)
    mult = np.bincount(rng.integers(m, size=m), minlength=m)
    uniq = np.flatnonzero(mult)
    shuffled = rng.permuted(np.broadcast_to(uniq, (splits, len(uniq))), axis=1)
    val = shuffled[:, :len(uniq)//2]
    if val.shape[1] < n:
        raise ValueError("Insufficient distinct validation sources")
    in_val = np.zeros((splits, m), dtype=bool)
    np.put_along_axis(in_val, val, True, axis=1)
    w_val = in_val * mult
    w_test = mult - w_val
    # Independent continuous keys sample distinct edits uniformly without replacement.
    keys = np.where(in_val[:, group], rng.random((splits, len(group))), np.inf)
    edits = np.argpartition(keys, n-1, axis=1)[:, :n]
    # Conditional on the validation half, its first n groups are a uniform subset.
    src = val[:, :n]
    distinct = ordered[offsets[src] + rng.integers(size[src])]
    for idx in (edits, distinct):
        if not np.take_along_axis(in_val, group[idx], axis=1).all():
            raise RuntimeError("Validation source outside its partition")
    return w_val, w_test, edits, distinct


def summarize(draws, test=False):
    result = dict(mean=float(draws.mean()), ci95=np.percentile(draws, [2.5, 97.5]).tolist())
    if test:
        tail = min(np.count_nonzero(draws <= 0), np.count_nonzero(draws >= 0))
        result["p_raw"] = min(1., 2*(1+tail)/(1+len(draws)))
    return result


def run(c, p, group, draws=DRAWS, splits=SPLITS, n=BUDGET):
    m, j = int(group.max()) + 1, p.shape[1]
    h = c / c.sum(axis=1, keepdims=True)
    size = np.bincount(group)
    ordered = np.argsort(group, kind="stable")
    offsets = size.cumsum() - size
    # Per-source sums preserve edit weighting even when group sizes differ.
    counts = np.add.reduceat(c[ordered], offsets, axis=0)
    empirical = np.add.reduceat(h[ordered], offsets, axis=0)
    risks = np.add.reduceat(loss(p, h[:, None])[ordered], offsets, axis=0)
    one_vote = loss(p[:, None], np.eye(4)[None, :, None])
    expected = p @ np.arange(4)
    cumulative = np.cumsum(h, axis=1)[:, :-1]
    raw = np.empty((2, draws, 3))
    gains = np.empty((2, draws, 2))
    base = np.empty(draws)
    budget_base = np.empty((2, draws))
    lower = np.zeros(2, dtype=int)
    ties = np.zeros((2, 3), int)
    fallback = np.zeros_like(ties)
    picks = np.zeros((2, 3, j), int)
    n_sources = np.empty((2, draws, splits), int)
    for b in range(draws):
        rng = np.random.default_rng([SEED, b])
        v, t, edits, distinct = partition(rng, group, size, ordered, offsets, splits, n)
        vc = v @ counts
        ht = (t @ empirical) / (t @ size)[:, None]
        # Both the validation marginal and held-out scoring include multiplicities.
        ref = loss(floor(vc / vc.sum(axis=1, keepdims=True)), ht)
        if not np.all(ref > 0):
            raise ValueError("Undefined base-rate normalization")
        base[b] = ref.mean()
        test = (t @ risks) / (t @ size)[:, None]
        for a, idx in enumerate((edits, distinct)):
            n_sources[a, b] = 1 + (np.diff(np.sort(group[idx], axis=1), axis=1) != 0).sum(axis=1)
            y = (rng.random((*idx.shape, 1)) >= cumulative[idx]).sum(axis=-1)
            mu = expected[idx]
            values = np.stack([-one_vote[idx, y].mean(axis=1), corr(mu, y, True), corr(mu, y)], axis=1)
            chosen, tcounts, bad = pick(values, rng)
            ties[a] += tcounts
            fallback[a] += bad
            for k in range(3):
                picks[a, k] += np.bincount(chosen[:, k], minlength=j)
            deployed = np.take_along_axis(test, chosen, axis=1)
            # 132C uses only the exact votes shown to the three selectors.
            constant = floor(np.eye(4)[y].mean(axis=1))
            constant_loss = loss(constant, ht)
            budget_base[a, b] = constant_loss.mean()
            lower[a] += np.sum(constant_loss < deployed[:, 0])
            raw[a, b] = deployed.mean(axis=0)
            gains[a, b] = (100*(deployed[:, 1:] - deployed[:, :1])/ref[:, None]).mean(axis=0)
    output = dict(seed=SEED, draws=draws, splits_per_draw=splits, budget=n, edits=len(c),
                  votes=int(c.sum()), sources=m, votes_per_edit_histogram={
                      str(int(s)): int((c.sum(1) == s).sum()) for s in np.unique(c.sum(1))},
                  edits_per_source_histogram={
                      str(s): int((size == s).sum()) for s in np.unique(size)},
                  pointwise_intervals="95% percentiles of source-bootstrap replicate means")
    for a, arm in enumerate(ARMS):
        summary = dict(
            risks={k: summarize(raw[a, :, i]) for i, k in enumerate(POLICIES)},
            contrasts={}, selection_counts=dict(zip(POLICIES, picks[a].tolist())),
            tie_counts=dict(zip(POLICIES, ties[a].tolist())),
            fallback_counts=dict(zip(POLICIES, fallback[a].tolist())),
            selected_source_count=dict(min=int(n_sources[a].min()), mean=float(n_sources[a].mean()),
                                       max=int(n_sources[a].max())),
            bootstrap_gain_sha256=hashlib.sha256(gains[a].astype("<f8").tobytes()).hexdigest(),
        )
        summary["risks"]["base"] = summarize(base)
        for i, k in enumerate(POLICIES[1:]):
            result = summarize(gains[a, :, i], test=a == 0)
            result["raw_loss_difference"] = summarize(raw[a, :, i+1] - raw[a, :, 0])
            summary["contrasts"][k] = result
        summary["matched_budget"] = {
            "constant": summarize(budget_base[a]),
            "proper_minus_constant": summarize(raw[a, :, 0] - budget_base[a]),
            "constant_lower": int(lower[a]), "splits": draws * splits,
        }
        output[arm] = summary
    return output


if __name__ == "__main__":
    counts, probs, groups, meta = load_data()
    report = {**meta, **run(counts, probs, groups)}
    matched = {arm: report[arm].pop("matched_budget") for arm in ARMS}
    (HERE / "results_c.json").write_text(json.dumps(matched, indent=2, allow_nan=False) + "\n")
    (HERE / "results_a.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    print(json.dumps({arm: report[arm]["contrasts"] for arm in ARMS}, indent=2))
