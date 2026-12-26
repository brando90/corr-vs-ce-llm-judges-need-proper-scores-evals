"""Independent replay of Exp 94 raw n=100 H4 using only counts and forecasts.

The archived estimates are read only after computing the replay. No text,
model calls, training, or post-selection recalibration are needed. Run from
either the repository or the anonymous supplement. Optional --audit-draws
also checks every split against the original repository's full draw log.
"""
import argparse
import gzip
import hashlib
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.stats import rankdata

HERE = Path(__file__).resolve().parent
SETS = ("humicroedit", "sbic_offensive", "dynasent_r1", "dynasent_r2")
FAMILIES = ("Humicroedit", "SBIC", "DynaSent", "DynaSent")
JUDGES = ("meta-llama__Llama-3.1-8B-Instruct", "google__gemma-3-12b-it",
          "Qwen__Qwen2.5-7B-Instruct", "Qwen__Qwen2.5-1.5B-Instruct",
          "microsoft__Phi-3.5-mini-instruct", "mistralai__Mistral-7B-Instruct-v0.3",
          "google__gemma-3-27b-it")
COMPARATORS = ("spearman", "pearson")
SEED, REPS, SPLITS, N = 20261294, 1000, 50, 100
ATOL = 1e-10


def source():
    anon = HERE.parent / "exp94"
    if anon.is_dir():
        return anon
    root, = HERE.parent.glob("94_*")
    return root


def smooth(p):
    return (1.0 - p.shape[-1]*1e-6) * p + 1e-6


def load():
    root = source() / "data_frozen"
    with gzip.open(root / "items.jsonl.gz") as stream:
        rows = list(map(json.loads, stream))
    ids = {r["id"] for r in rows}
    if len(ids) != len(rows) or {r["set"] for r in rows} != set(SETS):
        raise ValueError("Invalid item manifest")
    maps = []
    for name in JUDGES:
        with gzip.open(root / "forecasts" / (name + ".jsonl.gz")) as stream:
            forecasts = list(map(json.loads, stream))
        table = {r["id"]: r["p_raw"] for r in forecasts}
        if set(table) != ids or len(forecasts) != len(ids):
            raise ValueError(f"Missing or duplicate forecasts for {name}")
        maps.append(table)
    for si, dataset in enumerate(SETS):
        items = [r for r in rows if r["set"] == dataset]
        c = np.array([r["counts"] for r in items], dtype=float)
        p = np.array([[m[r["id"]] for m in maps] for r in items], dtype=float)
        if dataset.startswith("dynasent"):
            # Neutral and mixed were pooled in the preregistered ordinal encoding.
            p = np.stack([p[..., 0], p[..., 1] + p[..., 2], p[..., 3]], axis=-1)
        if (p.shape != (len(items), 7, c.shape[-1]) or not np.isfinite(p).all()
                or not np.allclose(p.sum(axis=-1), 1, atol=1e-12, rtol=0) or (p < 0).any()
                or not np.isfinite(c).all() or (c < 0).any() or (c.sum(axis=1) < 1).any()):
            raise ValueError(f"Invalid counts or forecasts in {dataset}")
        yield si, c, smooth(p)


def risk(p, target):
    """Item risk by averaging cutpoint binary scores for each possible vote."""
    k = p.shape[-1]
    forecast = p.cumsum(axis=-1)[..., :-1]
    outcomes = np.arange(k)[:, None] <= np.arange(k-1)
    per_vote = np.square(forecast[..., None, :] - outcomes).mean(axis=-1)
    return (per_vote * target).sum(axis=-1)


def corr(x, y):
    xc = x - x.mean(axis=0)
    yc = y - y.mean()
    xx = (xc * xc).sum(axis=0)
    yy = yc @ yc
    return np.divide(yc @ xc, np.sqrt(yy*xx), out=np.full(len(xx), -np.inf),
                     where=(xx >= len(y)*1e-24) & (yy >= len(y)*1e-24))


def choose(values, rng):
    top = values.max()
    if not np.isfinite(top):
        return rng.integers(len(values))
    tied = np.flatnonzero(values >= top - 1e-12)
    return tied[0] if len(tied) == 1 else rng.choice(tied)


def selectors(mu, hard, losses, votes, rng):
    """Preserve the original tie-breaking order, including unused comparators."""
    k = losses.shape[-1]
    hist = np.bincount(votes, minlength=k)
    yrank = hist.cumsum() - (hist-1)/2
    sp = choose(corr(rankdata(mu, axis=0), yrank[votes]), rng)
    pe = choose(corr(mu, votes), rng)
    acc = (hard == votes[:, None]).mean(axis=0)
    chance = hist[hard].mean(axis=0) / len(votes)
    kappa = np.divide(acc-chance, 1-chance, out=np.full(len(acc), -np.inf),
                      where=1-chance > 1e-12)
    choose(kappa, rng)
    choose(acc, rng)
    pr = choose(-losses[np.arange(len(votes)), :, votes].mean(axis=0), rng)
    # B and B2 had zero ties or undefined selections in the saved 100-vote
    # runs. A choice among one element consumes no generator state.
    return sp, pe, pr


def replay(args, reps=REPS, splits=SPLITS):
    si, c, p = args
    n_items, k = c.shape
    h = c / c.sum(axis=1, keepdims=True)
    cdf = h.cumsum(axis=1)
    cdf /= cdf[:, -1:]
    mu = p @ np.arange(k, dtype=float)
    hard = p.argmax(axis=-1)
    tests = risk(p, h[:, None, :])
    single = risk(p[:, :, None, :], np.eye(k))
    picks = np.empty((reps, splits, 3), dtype=np.int8)
    gain = np.empty((reps, splits, 2))
    for b in range(reps):
        rng = np.random.default_rng([SEED, 92, si, 1, b])
        mult = np.bincount(rng.integers(n_items, size=n_items), minlength=n_items)
        unique = np.flatnonzero(mult)
        half = len(unique)//2
        for s in range(splits):
            order = rng.permutation(unique)
            val, test = np.sort(order[:half]), order[half:]
            idx = rng.choice(val, size=N, replace=False)
            # Scalar choice(p=...) uses a single uniform per item and a normalized CDF.
            y = (rng.random((N, 1)) >= cdf[idx, :-1]).sum(axis=1)
            rng.permutation(N)  # Fold assignment consumed before tie-breaking in Exp 94.
            picks[b, s] = selectors(mu[idx], hard[idx], single[idx], y, rng)
            counts = mult[val] @ c[val]
            ref = smooth(counts / counts.sum())
            total = mult[test] @ tests[test]
            # All items, regardless of vote count, have one unit of test weight.
            denom = risk(ref, mult[test] @ h[test])
            if denom <= 0:
                raise ValueError("Undefined base-rate skill")
            selected = total[picks[b, s]]
            gain[b, s] = (selected[:2] - selected[2]) / denom
    return picks, gain


def decision(means, uppers, p):
    order = np.argsort(p)
    adjusted = np.empty(len(p))
    adjusted[order] = np.minimum(1, np.maximum.accumulate(p[order]*np.arange(len(p), 0, -1)))
    pos = (adjusted < 0.05) & (means > 0)
    neg = (adjusted < 0.05) & (means < 0)
    if pos.sum() >= 3 and len(set(np.array(FAMILIES)[pos])) == 3 and not neg.any():
        outcome = "CONFIRMED"
    elif neg.any() or (uppers < 1).sum() >= 3:
        outcome = "REFUTED"
    else:
        outcome = "INCONCLUSIVE"
    return adjusted, outcome


def summarize(runs):
    out = {}
    for j, comp in enumerate(COMPARATORS):
        samples = 100*np.stack([gain[:, :, j].mean(axis=1) for _, gain in runs])
        m = samples.mean(axis=1)
        lo, hi = np.percentile(samples, [2.5, 97.5], axis=1)
        tails = np.minimum((samples <= 0).sum(axis=1), (samples >= 0).sum(axis=1))
        p = np.minimum(1, 2*(tails+1)/(samples.shape[1]+1))
        adj, verdict = decision(m, hi, p)
        out[comp] = dict(decision=verdict, sets={
            key: dict(mean=m[i], ci95=[lo[i], hi[i]], p_raw=p[i], p_holm=adj[i])
            for i, key in enumerate(SETS)})
    return out


def check_archive(summary):
    old = json.loads((source() / "results/hypotheses.json").read_text())["H4_primary"]
    for comp, data in summary.items():
        frozen = old["vs_" + comp]
        if data["decision"] != frozen["decision"]:
            raise ValueError(f"Decision differs for {comp}")
        for key, cell in data["sets"].items():
            np.testing.assert_allclose([cell["mean"], *cell["ci95"], cell["p_raw"], cell["p_holm"]],
                                       [*frozen["per_set_points"][key], frozen["p_two_sided"][key],
                                        frozen["p_holm"][key]], rtol=0, atol=ATOL,
                                       err_msg=f"{key}, {comp}")


def audit_draws(runs):
    """Compare all choices and split differences to the full archived log."""
    seen = np.zeros((len(SETS), REPS, SPLITS), bool)
    error = 0.
    with gzip.open(source() / "results/part3_draws.jsonl.gz") as stream:
        for r in map(json.loads, stream):
            if r["n_grid"] != N:
                continue
            i, b, s = SETS.index(r["set"]), r["rep"], r["split"]
            choices, gains = runs[i]
            if (seen[i, b, s] or r["tie_B"] or r["tie_B2"] or r["undef_B"] or r["undef_B2"]
                    or choices[b, s].tolist() != [r["pick_A"], r["pick_AP"], r["pick_C"]]):
                raise ValueError(f"Draw mismatch in {SETS[i]}, replicate {b}, split {s}")
            seen[i, b, s] = True
            for j, tag in enumerate(("A", "AP")):
                error = max(error, abs(gains[b, s, j] - (r["regraw_"+tag] - r["regraw_C"])))
    if not seen.all() or error > ATOL:
        raise ValueError("Archived draw count or differences do not match")
    print(f"Matched {seen.sum()} original splits, max absolute error {error:.3g} in risk ratios.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit-draws", action="store_true")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    datasets = list(load())
    with ProcessPoolExecutor(max_workers=min(len(SETS), args.workers)) as pool:
        runs = list(pool.map(replay, datasets))
    summary = summarize(runs)
    check_archive(summary)
    if args.audit_draws:
        audit_draws(runs)
    arm = json.loads((HERE / "results_a.json").read_text())["primary"]
    result = dict(seed=SEED, budget=N, replicates=REPS, splits=SPLITS, judges=JUDGES,
                  meaning="Correlation-selected minus proper-selected held-out normalized ranked probability score, in points of validation-marginal risk.",
                  bootstrap="Item bootstrap, pointwise 95% percentile intervals. Holm over four sets per comparator.",
                  verified_against_archive_atol=ATOL,
                  item_counts={SETS[i]:len(c) for i,c,_ in datasets},
                  choice_sha256={name:hashlib.sha256(picks.tobytes()).hexdigest()
                                 for name,(picks,_) in zip(SETS,runs)},
                  original=summary, source_grouped_132a={
                      comp: {k:arm["contrasts"][comp][k] for k in ("mean","ci95","p_raw")}
                      for comp in COMPARATORS})
    (HERE / "replay94.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
