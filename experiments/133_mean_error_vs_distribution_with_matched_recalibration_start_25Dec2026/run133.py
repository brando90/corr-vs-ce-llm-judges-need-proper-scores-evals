"""Compare judge selection by mean error and ranked probability score. No fitting on test items."""
import hashlib
import json
import os
from pathlib import Path

for key in ("OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[key] = "1"

import numpy as np

HERE = Path(__file__).resolve().parent
SEED, DRAWS, BUDGET, BOOT = 20261227, 2000, 100, 10000
GRID = [(1., 0.)] + [(a, b) for a in (.5, 1., 2.) for b in (-.5, 0., .5) if (a, b) != (1., 0.)]
JUDGES = ("openai__gpt-6.3-astra", "openai__gpt-6.2-astra", "anthropic__claude-opus-5-5",
          "anthropic__claude-sonnet-5-5", "google__gemini-4-carbon-low", "google__gemini-4-neon-low")
MODES = ("as_is", "recalibrated")
SELECTORS = ("mean_error", "distribution")


def sha(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def smooth(q):
    q = q / q.sum(-1, keepdims=True)
    q = (1 - q.shape[-1]*1e-6)*q + 1e-6
    return q / q.sum(-1, keepdims=True)


def load(n):
    root = HERE.parent / f"exp{n}"
    if not root.is_dir():
        root, = HERE.parent.glob(f"{n}_*")
    tasks = json.loads((root / f"manifest/exp{n}_sample_manifest.json").read_bytes())["tasks"]
    ids = {t["task_id"]: i for i, t in enumerate(tasks)}
    assert len(ids) == len(tasks) == 480
    size, k = (24, 5) if n == 112 else (6, 7)
    judges = [j for j in JUDGES if n == 117 or j != "anthropic__claude-opus-5-5"]
    counts = np.array([t["counts"] for t in tasks])
    assert counts.shape == (480, k) and counts.dtype.kind in "iu"
    assert (counts >= 0).all() and (counts.sum(1) >= 2).all()
    block = np.array([i//24 if n == 112 else t["batch_id"] for i, t in enumerate(tasks)])
    groups = [t["group_id"] for t in tasks]
    assert all(groups) and len(set(groups)) == (240 if n == 112 else 480)
    assert len(set(zip(groups, block))) == len(set(groups)), "prompt split across blocks"
    assert np.all(np.unique(block, return_counts=True)[1] == size)
    if n == 117:
        assert len({t["context_sha256"] for t in tasks}) == 480
    # Only hash analysis inputs. Registration identifiers and extra manifest fields are irrelevant.
    hashes = {"items": sha([[t["task_id"], t["group_id"], t["counts"], int(b)] for t, b in zip(tasks, block)])}
    q = np.full((480, len(judges), k), 1/k)
    missing = np.ones(q.shape[:2], dtype=bool)
    for j, judge in enumerate(judges):
        for line in (root / "forecasts" / f"{judge}.jsonl").read_text().splitlines():
            row = json.loads(line)
            i = ids[row["task_id"]]
            assert missing[i, j] and row.get("judge", judge) == judge
            if n == 117:
                assert row["batch_id"] == block[i]
            p = np.asarray(row["p"])
            assert p.shape == (k,) and p.dtype.kind in "fiu" and min(p) >= 0 and .98 <= sum(p) <= 1.02
            q[i, j], missing[i, j] = p, False
        hashes[judge] = sha([None if miss else v.tolist() for v, miss in zip(q[:, j], missing[:, j])])
    assert missing.sum(0).tolist() == ([0]*5 if n == 112 else [0, 0, 6, 6, 0, 0])
    return smooth(q), counts, block, judges, hashes, missing


def grid_cdf(q):
    f = q.cumsum(-1)[..., :-1]
    logits = np.log(f) - np.log1p(-f)
    return np.stack([f] + [1/(1+np.exp(-a*logits-b)) for a, b in GRID[1:]], axis=-2)


def by_vote(f):
    """Return losses indexed by item, vote, judge, calibration, then criterion."""
    scale = f.shape[-1]
    mu = (1-f).sum(-1)
    rows = []
    for y in range(scale+1):
        squared_error = (mu-y)**2
        ranked_score = ((f - (y <= np.arange(scale)))**2).mean(-1)
        rows.append(np.stack([squared_error, ranked_score], axis=-1))
    return np.stack(rows, axis=1)


def draw(counts, block, judges, rng, repeats):
    ix = np.stack([rng.choice(len(block), BUDGET, replace=False) for _ in range(repeats)])
    c = counts[ix]
    vote_index = rng.integers(c.sum(-1))
    y = (vote_index[..., None] >= c.cumsum(-1)).sum(-1)
    priority = rng.random((repeats, judges))
    fold = np.empty(ix.shape, dtype=int)
    for i, rows in enumerate(ix):
        labels, inv = np.unique(block[rows], return_inverse=True)
        assert len(labels) >= 5
        fold[i] = (rng.permutation(len(labels)) % 5)[inv]
    return ix, y, priority, fold


def choose(scores, priority):
    eligible = scores <= scores.min(1, keepdims=True) + 1e-12
    return (np.where(eligible, priority[..., None], -1).argmax(1),
            (eligible.sum(1) > 1).sum(0))


def calibrate(rps):
    return rps.argmin(-1), int(((rps == rps.min(-1, keepdims=True)).sum(-1) > 1).sum())


def fit(loss, priority, fold):
    # Each fold uses its own training items to calibrate every judge before scoring.
    total = loss.sum(1)
    refit, refit_ties = calibrate(total[..., 1])
    pooled = np.zeros_like(total[:, :, 0])
    fold_ties = 0
    for f in range(5):
        mask = fold == f
        train = np.einsum("dn,dnjg->djg", ~mask, loss[..., 1])
        held = np.einsum("dn,dnjgc->djgc", mask, loss)
        best, ties = calibrate(train)
        fold_ties += ties
        pooled += np.take_along_axis(held, best[..., None, None], axis=2).squeeze(2)
    raw = choose(total[:, :, 0]/BUDGET, priority)
    calibrated = choose(pooled/BUDGET, priority)
    return raw, calibrated, refit, (refit_ties, fold_ties)


def validation(q, counts, block, rng, repeats=DRAWS):
    """Return all judge decisions and marginal forecasts using only validation inputs."""
    table = by_vote(grid_cdf(q))
    ix, y, priority, fold = draw(counts, block, q.shape[1], rng, repeats)
    refs = smooth(np.eye(q.shape[2])[y].mean(1))
    chosen = np.empty((2, repeats, 2), dtype=int)
    refit = np.empty((repeats, q.shape[1]), dtype=int)
    ties = np.zeros((2, 2), dtype=int)
    grid_ties = np.zeros(2, dtype=int)
    for start in range(0, repeats, 32):
        s = slice(start, start+32)
        raw, cal, refit[s], calibration_ties = fit(table[ix[s], y[s]], priority[s], fold[s])
        grid_ties += calibration_ties
        for i, (ids, num) in enumerate((raw, cal)):
            chosen[i, s] = ids
            ties[i] += num
    return chosen, refit, refs, ties, grid_ties


def heldout_risk(q, counts, block, refs):
    """Average individual losses within item, then equally across test items of each block."""
    h = counts / counts.sum(1, keepdims=True)
    f = grid_cdf(q)
    loss = np.einsum("ny,nyjgc->njgc", h, by_vote(f))
    scale = h.shape[-1]-1
    loss[..., 0] /= scale**2
    empirical = ((1-f).sum(-1) - (h @ np.arange(scale+1))[:, None, None])**2 / scale**2
    both = np.concatenate([loss, empirical[..., None]], axis=-1)
    g = h.cumsum(1)[:, :-1]
    ref = refs.cumsum(1)[:, :-1]
    risks, marginal = [], []
    for b in np.unique(block):
        m = block == b
        risks.append(both[m].mean(0))
        average = g[m].mean(0)
        marginal.append((ref**2 - 2*ref*average + average).mean(-1).mean())
    return np.stack(risks), np.array(marginal)


def paired(delta, reference, weights):
    assert np.all(reference > 0)
    values = 100*(weights @ delta)/(weights @ reference)
    tail = min(np.count_nonzero(values <= 0), np.count_nonzero(values >= 0))
    return {"gain_sp": float(100*delta.mean()/reference.mean()),
            "ci95_sp": np.percentile(values, [2.5, 97.5]).tolist(),
            "p_unadjusted": min(1., 2*(tail+1)/(len(values)+1))}


def analyze(n):
    q, counts, block, judges, hashes, missing = load(n)
    val, test = np.split(np.random.default_rng(SEED).permutation(np.unique(block)), 2)
    vi, ti = np.isin(block, val), np.isin(block, test)
    assert not (vi & ti).any() and vi.sum() == ti.sum() == 240
    rng, boot = map(np.random.default_rng, np.random.SeedSequence(SEED).spawn(2))
    chosen, refit, refs, ties, grid_ties = validation(q[vi], counts[vi], block[vi], rng)
    risks, base = heldout_risk(q[ti], counts[ti], block[ti], refs)
    weights = boot.multinomial(len(test), np.full(len(test), 1/len(test)), size=BOOT)
    out = {"judges": judges, "sha256": hashes, "validation_blocks": sorted(val.tolist()),
           "test_blocks": sorted(test.tolist()), "validation_votes": int(counts[vi].sum()),
           "test_votes": int(counts[ti].sum()), "items_per_half": int(ti.sum()),
           "missing_validation": missing[vi].sum(0).tolist(), "missing_test": missing[ti].sum(0).tolist(),
           "grid_ties_refit_and_inner": grid_ties.tolist(),
           "refit_grid_counts_by_judge": [np.bincount(v, minlength=len(GRID)).tolist() for v in refit.T],
           "reference_risk": float(base.mean()), "invalid_draws": 0}
    for m, mode in enumerate(MODES):
        reports, losses = {}, []
        for s, method in enumerate(SELECTORS):
            ids = chosen[m, :, s]
            params = refit[np.arange(DRAWS), ids] if m else np.zeros_like(ids)
            selected = risks[:, ids, params, :].mean(1)
            losses.append(selected[:, 1])
            reports[method] = {"selection_counts": np.bincount(ids, minlength=len(judges)).tolist(),
                               "selection_ties": int(ties[m, s]), "risk": float(selected[:, 1].mean()),
                               "normalized_vote_mse": float(selected[:, 0].mean()),
                               "normalized_item_mean_mse": float(selected[:, 2].mean())}
        diff = losses[0] - losses[1]
        out[mode] = {**reports, **paired(diff, base, weights),
                     "raw_difference": float(diff.mean()),
                     "agreement_count": int(np.sum(chosen[m, :, 0] == chosen[m, :, 1]))}
    return out


def holm(p):
    order = np.argsort(p)
    adjusted = np.empty(len(p))
    adjusted[order] = np.minimum(1, np.maximum.accumulate(np.asarray(p)[order] * np.arange(len(p), 0, -1)))
    return adjusted


def run():
    data = {"seed": SEED, "validation_draws": DRAWS, "votes_per_draw": BUDGET, "grid": GRID,
            "test_block_resamples": BOOT, "helpsteer2": analyze(112), "helpsteer3": analyze(117)}
    cells = [data[name][m] for name in ("helpsteer2", "helpsteer3") for m in MODES]
    for cell, p in zip(cells, holm([c["p_unadjusted"] for c in cells])):
        cell["p_holm"] = float(p)
        cell["positive"] = bool(cell["gain_sp"] > 0 and p < .05)
    data["consistent_advantage"] = all(c["positive"] for c in cells)
    return data


if __name__ == "__main__":
    data = run()
    (HERE / "results133.json").write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    for key in ("helpsteer2", "helpsteer3"):
        for mode in MODES:
            print(key, mode, data[key][mode])
