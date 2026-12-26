"""Recompute the secondary Experiment 142 stability simulation independently.

python3 -B verify_stability.py --data PATH
python3 -B verify_stability.py --data PATH --root batch_one

Only published summaries and prepared data are read. Nothing is written.
Uses the scalar fitter from replay142.py, never the original analysis.
"""

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.stats import rankdata

import replay142 as r

N = 2000
NAMES = (*r.RULES, "constant")
ARMS = ("A", "B")


def sample_plan(votes, n=N):
    rng = [np.random.default_rng(x) for x in np.random.SeedSequence(r.SEED).spawn(4)]
    first = [int(rng[0].integers(len(v))) for v in votes]
    observed = np.array([v[i] for v, i in zip(votes, first, strict=True)])
    local = rng[2].integers(100, size=(n, 4, 100))
    dev = local + np.arange(4)[None, :, None] * 100
    test = rng[3].multinomial(500, np.full(500, 1 / 500), size=n)
    return observed, dev, test, r.sha(r.encode(first))


def corr(x, y):
    """Pearson correlations along the last axis for each judge and draw."""
    x = x - np.mean(x, axis=-1, keepdims=True)
    y = y - np.mean(y, axis=-1, keepdims=True)
    norm = np.sqrt(np.sum(x * x, axis=-1) * np.sum(y * y, axis=-1))
    return np.divide(np.sum(x * y, axis=-1), norm, where=norm > 0, out=np.full(norm.shape, np.nan))


def select(predictions, y):
    """Use the expanded sample with duplicate prompts left in place."""
    count = len(y)
    target = np.broadcast_to(y[:, None, :], (count, 4, 100))
    losses = r.vote_rps(predictions.reshape(-1, 5), target.reshape(-1)).reshape(target.shape)
    # Use the registered left-to-right reduction for expected grades. BLAS
    # dot products can break an exact rank tie by one floating-point unit.
    grade = sum(predictions[..., k] * k for k in range(1,5))
    undef = (grade.std(-1) < r.TIE) | (y.std(-1)[:, None] < r.TIE)
    raw = corr(grade, y[:, None])
    ranks = corr(rankdata(grade, axis=-1), rankdata(y, axis=-1)[:, None])
    table = {
        "rps": np.mean(losses, axis=-1),
        "mse": np.mean((grade - target) ** 2, axis=-1),
        "pearson": np.where(undef, np.nan, raw),
        "spearman": np.where(undef, np.nan, ranks),
    }
    picks = np.zeros((count, 4), dtype=int)
    diagnostics = {}
    for i, key in enumerate(r.RULES):
        scores = table[key]
        missing = np.isnan(scores)
        sign = -1 if key in ("pearson", "spearman") else 1
        objective = np.where(missing, np.inf, sign * scores)
        best = objective.min(1)
        top = (~missing) & (objective <= best[:, None] + r.TIE)
        picks[:, i] = top.argmax(axis=1)
        diagnostics[key] = dict(
            choices={name: int(np.count_nonzero(picks[:, i] == k)) for k, name in enumerate(r.MODELS)},
            ties=int(np.count_nonzero(top.sum(1) > 1)),
            all_undefined=int(np.count_nonzero(missing.all(axis=1))),
            undefined_by_judge={name: int(missing[:, k].sum()) for k, name in enumerate(r.MODELS)},
        )
    # Spot-check the vectorized ranks, correlations, and decisions against SciPy's
    # scalar implementations in replay142 on fixed rows, even under ties.
    for index in range(0, count, 127):
        q = dict(zip(r.MODELS, predictions[index]))
        ref = r.criteria(q, y[index])
        selected, _, _ = r.choose(ref)
        for i, key in enumerate(r.RULES):
            r.require(r.MODELS[picks[index, i]] == selected[key], "Scalar decision differs for " + key)
            for k, val in enumerate(ref[key]):
                if val is None:
                    r.require(np.isnan(table[key][index, k]), "Undefined correlation mismatch")
                else:
                    r.equal(table[key][index, k], val, "Scalar selection criterion " + key)
    # Paired diagnostic. Alter only the grade arithmetic before ranking.
    alt = predictions @ np.arange(5.0)
    other = corr(rankdata(alt, axis=-1), rankdata(y, axis=-1)[:, None])
    other = np.where(undef | ~np.isfinite(other), -np.inf, other)
    alternative = (other >= other.max(1)[:, None]-r.TIE).argmax(1)
    changes = int(np.count_nonzero(alternative != picks[:,r.RULES.index('spearman')]))
    print(f"Spearman decisions changed by matrix-product arithmetic: {changes}/{count}")
    return picks, diagnostics


def per_vote_matrix(table):
    """Score each of a fitted map's three probabilities against each possible vote."""
    ballots = np.tile(np.arange(5), len(table))
    return r.vote_rps(np.repeat(table, 5, axis=0), ballots).reshape(-1, 5)


def arm(q, observed, dev, test, votes):
    n = len(dev)
    fitted = []
    validation = np.empty((n, 4, 100, 5))
    for i, (train, val) in enumerate(dev):
        panel = []
        for j, m in enumerate(r.MODELS):
            fit = r.fit(q[m][train], observed[train])
            validation[i, j] = r.apply(q[m][val], fit)
            panel.append(fit)
        fitted.append(panel)
    picks, report = select(validation, observed[dev[:, 1]])
    del validation
    # Every observed test vote gets its prompt's bootstrap multiplicity divided
    # by the number of ratings on that prompt. The same draw is used in both arms.
    lengths = np.array(list(map(len, votes)))
    owner = np.repeat(np.arange(500), lengths)
    y = np.concatenate(votes)
    mu = [q[k][400:] @ np.arange(5.0) for k in r.MODELS]
    risks = np.empty((n, len(NAMES)))
    for i in range(n):
        w = (test[i] / lengths)[owner] / 500.0
        selected = {}
        for j in set(picks[i]):
            cuts, _, table = fitted[i][j]
            which = (mu[j] > cuts[0]).astype(int) + (mu[j] > cuts[1]).astype(int)
            selected[j] = w @ per_vote_matrix(table)[which[owner], y]
        risks[i, :4] = [selected[j] for j in picks[i]]
        marginal = r.floor(np.bincount(observed[dev[i]].ravel(), minlength=5) / 200.0)
        risks[i, -1] = w @ per_vote_matrix(marginal[None])[0, y]
    return risks, report


def simulate(q, observed, dev, test, votes):
    outcomes, diagnostics = [], {}
    for i, name in enumerate(ARMS):
        costs, diagnostics[name] = arm(q, observed, dev[:, 2 * i : 2 * i + 2], test, votes)
        outcomes.append(costs)
    pooled = np.mean(outcomes, axis=0)
    r.require(np.isfinite(pooled).all() and (pooled[:, -1] > 0).all(), "Invalid test loss")
    return pooled, diagnostics


def compare(risks, diagnostics, expected):
    n = len(risks)
    r.require(n == expected["draws"], "Draw count")
    r.require(set(expected["arms"]) == set(ARMS), "Development arm inventory")
    for arm_name in ARMS:
        r.require(set(expected["arms"][arm_name]) == set(r.RULES), "Selector inventory")
        for rule in r.RULES:
            got = diagnostics[arm_name][rule]
            want = expected["arms"][arm_name][rule]
            r.require(got == want, f"{arm_name} {rule}: replay {got}, published {want}")
    r.require(
        set(expected["contrasts"]) == {s + "_minus_rps" for s in NAMES[1:]}, "Contrast inventory"
    )
    for j, rule in enumerate(NAMES[1:], 1):
        key = rule + "_minus_rps"
        archived = expected["contrasts"][key]
        delta = risks[:, j] - risks[:, 0]
        points = 100 * delta / risks[:, -1]
        # Count literal sign differences. Numerical tolerance is for the reported
        # decimals only, never for changing a near-zero draw into a tie.
        counts = {
            kind: int(mask.sum())
            for kind, mask in [("negative", delta < 0), ("zero", delta == 0), ("positive", delta > 0)]
        }
        r.require(sum(counts.values()) == n, "Incomplete signs")
        for sign, count in counts.items():
            r.require(
                round(archived[sign] * n) == count,
                f"{key} {sign}: expected {archived[sign]*n} draws, observed {count}",
            )
            r.equal(archived[sign], count / n, key + " " + sign + " fraction")
        for metric, values in [("rps", delta), ("rps_points", points)]:
            lo, med, hi = np.quantile(values, [0.025, 0.5, 0.975], method="linear")
            r.equal([lo, hi], archived[metric]["central95"], key + " " + metric + " range")
            r.equal(med, archived[metric]["median"], key + " " + metric + " median")
        print(f"{key}: {counts}; point quantiles {np.percentile(points,[2.5,50,97.5])}")


def verify(data, root):
    published = json.loads((root / "scores.json").read_bytes())
    decision = json.loads(r.certified(root / "lock.json", published["lock_sha256"]))
    r.require(
        decision["experiment"] == published["experiment"] == 142
        and published["seed"] == decision["seed"] == r.SEED,
        "Study or seed",
    )
    r.require(decision["model_order"] == list(r.MODELS), "Roster order")
    pins = decision["sha256"]
    for f in ("analyze142.py", "predict142.py", "prepare142.py", "roster.json", "prep_manifest.json"):
        r.certified(r.ROOT / f, pins[f])
    files = pins["files"]
    r.require(
        files == json.loads((r.ROOT / "prep_manifest.json").read_bytes())["output_sha256"],
        "Input pins differ",
    )
    ids = [
        json.loads(row)["id"]
        for row in r.certified(data / "items.jsonl", files["items.jsonl"]).splitlines()
    ]
    r.require(len(set(ids)) == len(ids) == 900, "Expected 900 unique IDs")
    q = r.forecasts(root / "predictions", ids, decision)
    dev = r.recorded(r.certified(data / "dev.jsonl", files["dev.jsonl"]), ids[:400])
    observed, indices, test, digest = sample_plan(dev)
    r.require(digest == decision["sampled_indices_sha256"], "Wrong observed development votes")
    votes = r.recorded(r.certified(data / "test.jsonl", files["test.jsonl"]), ids[400:])
    r.require(
        len(votes) == published["test_items"] and sum(map(len, votes)) == published["test_votes"],
        "Wrong test population",
    )
    risks, diagnostics = simulate(q, observed, indices, test, votes)
    compare(risks, diagnostics, published["stability"])
    print(
        f"PASS: {N} joint replicates, both arms, all choices and tie diagnostics, "
        f"four signed contrasts and 8 ranges with medians. atol={r.ATOL}, rtol=0."
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data", type=Path, required=True)
    ap.add_argument("--root", type=Path, default=r.ROOT)
    args = ap.parse_args()
    r.self_test()
    verify(args.data, args.root)
