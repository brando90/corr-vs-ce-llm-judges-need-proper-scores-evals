"""Independent check of the locked four-model decision and its primary test.

From this directory: python3 -B replay142.py --data /path/to/prepared/files
Requires NumPy and SciPy. No model inference or writes. The stability simulation
is outside this replay. It uses neither analysis code nor exported predictions
of the winner to decide which judge to evaluate.
"""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.stats import pearsonr, spearmanr


ROOT = Path(__file__).resolve().parent
MODELS = ("00", "06", "07", "09")
RULES = ("rps", "spearman", "pearson", "mse")
SEED = 202612260142
ATOL = 2e-11
TIE = 1e-12
N_BOOT = 10_000


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def equal(actual, expected, field):
    """No relative tolerance, no broadcasting, and reject NaN even on both sides."""
    x, y = np.asarray(actual, dtype=float), np.asarray(expected, dtype=float)
    require(
        x.shape == y.shape and np.isfinite(x).all() and np.isfinite(y).all(),
        field + " shape or finite",
    )
    if np.any(np.abs(x - y) > ATOL):
        raise ValueError(f"{field}: absolute error {np.max(np.abs(x-y)):.8g} exceeds {ATOL}")


def sha(buf):
    return hashlib.sha256(buf).hexdigest()


def encode(obj):
    return (
        json.dumps(obj, sort_keys=True, ensure_ascii=True, indent=2, allow_nan=False) + "\n"
    ).encode()


def certified(path, expected):
    buf = path.read_bytes()
    require(sha(buf) == expected, "Digest mismatch for " + path.name)
    return buf


def order(blob, ids):
    raw = [json.loads(b) for b in blob.splitlines()]
    by_id = {r["id"]: r for r in raw}
    require(len(raw) == len(by_id) == len(ids) and set(by_id) == set(ids), "Record inventory mismatch")
    return [by_id[x] for x in ids]


def recorded(blob, ids):
    votes = [row["votes"] for row in order(blob, ids)]
    require(
        all(
            isinstance(v, list) and len(v) >= 2 and all(type(y) is int and 0 <= y <= 4 for y in v)
            for v in votes
        ),
        "Bad vote list",
    )
    return votes


def floor(p):
    p = np.clip(p, 1e-6, None)
    return p / p.sum(axis=-1, keepdims=True)


def forecasts(folder, ids, lock):
    require({f.stem for f in folder.glob("*.jsonl")} == set(MODELS), "Model files")
    q = {}
    minima = []
    for model in MODELS:
        blob = certified(folder / (model + ".jsonl"), lock["sha256"]["forecasts"][model])
        rows = order(blob, ids)
        x = np.array([r["p"] for r in rows], dtype=float)
        require(x.shape == (900, 5) and np.all((x >= 0) & (x <= 1)), "Forecast domain")
        equal(x.sum(1), np.ones(900), "Digit normalization")
        q[model] = floor(x)
        mass = np.array([r["mass"] for r in rows])
        tokens = np.array([r["tokens"] for r in rows])
        require(np.all((mass >= 0) & (mass <= 1 + ATOL)) and np.all(tokens > 0), "Metadata")
        meta = lock["elicitation"][model]
        for key, vec in [("mass", mass), ("tokens", tokens)]:
            equal(
                [vec.min(), np.median(vec), vec.max()],
                [meta[key][s] for s in ("min", "median", "max")],
                model + " " + key,
            )
        require(
            meta["mass"]["n"] == 900 and meta["mass"]["below_half"] == int((mass < 0.5).sum()),
            "Mass counts",
        )
        minima.append(np.median(mass))
    require(bool(min(minima) >= 0.8) == lock["digit_mass_gate_pass"], "Digit mass decision")
    return q


def fit(p, votes):
    """100 calibration items put the linear tertiles at order statistics 34 and 67."""
    require(p.shape == (100, 5) and len(votes) == 100, "Calibration size")
    x = p @ np.arange(5.0)
    cuts = np.sort(x)[[33, 66]]
    membership = np.searchsorted(cuts, x, side="left")
    prior = np.bincount(votes, minlength=5) / 100
    sizes = np.bincount(membership, minlength=3)
    rows = []
    for k, n in enumerate(sizes):
        counts = np.bincount(votes[membership == k], minlength=5)
        rows.append((counts + 20 * prior) / (n + 20))
    return cuts, sizes, floor(np.array(rows))


def apply(p, fit_record):
    cuts, _, matrix = fit_record
    return matrix[np.searchsorted(cuts, p @ np.arange(5.0), side="left")]


def vote_rps(p, y):
    """Explicit individual vote loss. Do not score a mean vote or a histogram."""
    require(len(y) == len(p), "Vote alignment")
    return sum((np.sum(p[:, : k + 1], axis=1) - (y <= k)) ** 2 for k in range(4)) / 4


def criteria(q, y):
    values = {k: [] for k in RULES}
    for m in MODELS:
        p = q[m]
        # Match grade order when adding probabilities. A BLAS dot product
        # may change ranks for bins with means separated by roundoff.
        x = sum(p[:, k]*k for k in range(1, 5))
        values["rps"].append(float(np.mean(vote_rps(p, y))))
        values["mse"].append(float(np.mean((x - y) ** 2)))
        valid = x.std() >= TIE and y.std() >= TIE
        for key, fun in [("pearson", pearsonr), ("spearman", spearmanr)]:
            values[key].append(float(fun(x, y).statistic) if valid else None)
    return values


def choose(values):
    selected, ties, invalid = {}, {}, {}
    for k, row in values.items():
        sign = -1 if k in ("spearman", "pearson") else 1
        defined = [(m, sign * v) for m, v in zip(MODELS, row) if v is not None]
        invalid[k] = [m for m, v in zip(MODELS, row) if v is None]
        best = min((v for m, v in defined), default=np.inf)
        winners = [m for m, v in defined if v <= best + TIE]
        ties[k] = winners if len(winners) > 1 else []
        selected[k] = winners[0] if winners else MODELS[0]
    return selected, ties, invalid


def replay_arm(q, ballots, start, receipt):
    train = slice(start, start + 100)
    validation = slice(start + 100, start + 200)
    maps, candidates = {}, {}
    for m in MODELS:
        record = fit(q[m][train], ballots[train])
        cuts, sizes, matrix = record
        published = receipt["calibration"][m]
        equal(cuts, published["thresholds"], m + " tertiles")
        require(sizes.tolist() == published["bin_sizes"], m + " membership counts")
        require(sha(encode(matrix.tolist())) == published["map_sha256"], m + " fitted map digest")
        maps[m] = record
        candidates[m] = apply(q[m][validation], record)
    values = criteria(candidates, ballots[validation])
    chosen, ties, invalid = choose(values)
    require(chosen == receipt["selected"], "Selection decision mismatch")
    require(ties == receipt["ties"] and invalid == receipt["undefined"], "Tie or undefined receipt")
    for key in RULES:
        for m, v, stored in zip(MODELS, values[key], receipt["validation"][key], strict=True):
            if v is None:
                require(stored is None, "Undefined correlation")
            else:
                equal(v, stored, "validation " + key + " " + m)
    constant = floor(np.bincount(ballots[start : start + 200], minlength=5) / 200)
    equal(constant, receipt["constant"], "Pooled constant")
    return maps, chosen, constant


def item_metrics(p, votes):
    lengths = np.array(list(map(len, votes)))
    owners = np.repeat(np.arange(len(votes)), lengths)
    expanded = p[owners]
    y = np.concatenate(votes)

    def reduce(vals):
        return np.bincount(owners, weights=vals, minlength=len(votes)) / lengths

    risk = reduce(vote_rps(expanded, y))
    logloss = reduce(-np.log(expanded[np.arange(len(y)), y]))
    empiric = np.column_stack([reduce(y == grade) for grade in range(5)])
    tv = 0.5 * np.abs(p - empiric).sum(axis=1)
    passed = p[:, 3:].sum(axis=1)
    return risk, logloss, tv, passed, reduce(y >= 3)


def resample(x, counts):
    """Each column represents an independently specified policy or contrast."""
    return np.vstack([x.mean(0), counts @ x / len(x)])


def interval(sample, published, label):
    equal(sample[0], published["value"], label + " mean")
    equal(np.quantile(sample[1:], [0.025, 0.975]), published["ci95"], label + " interval")


def nominal(x):
    b = np.asarray(x)[1:]
    tail = min(np.count_nonzero(b <= 0), np.count_nonzero(b >= 0))
    return min(1.0, 2.0 * (tail + 1) / (len(b) + 1))


def adjusted(p):
    # Direct envelope, including all earlier ranks of any tied probability.
    return {
        key: min(1.0, max((len(p) - j) * u for j, u in enumerate(sorted(p.values())) if u <= v))
        for key, v in p.items()
    }


def primary_checks(means, published):
    expected = {rule + "_minus_rps" for rule in ("pearson", "spearman", "mse", "constant")}
    require(set(published) == expected, "Primary family changed")
    raw, decisions, p = {}, {}, {}
    for key, row in published.items():
        other = key.split("_minus_")[0]
        raw[key] = means[other][:, 0] - means["rps"][:, 0]
        points = 100 * raw[key] / means["constant"][:, 0]
        interval(raw[key], row["rps"], key + " RPS")
        interval(points, row["rps_points"], key + " points")
        p[key] = nominal(raw[key])
        equal(p[key], row["p"], key + " nominal p")
        decisions[key] = float(np.percentile(points[1:], 2.5))
    for key, ph in adjusted(p).items():
        entry = published[key]
        equal(ph, entry["holm_p"], key + " Holm")
        gain = bool(raw[key][0] > 0 and ph < 0.05)
        harm = bool(raw[key][0] < 0 and ph < 0.05)
        material = gain and decisions[key] > 1
        for k, expected_value in [
            ("positive_support", gain),
            ("negative_support", harm),
            ("material_advantage", material),
        ]:
            require(entry[k] is expected_value, key + " " + k)
        print(
            f"{key}: delta={raw[key][0]:+.8f}, Holm={ph:.8f}, gain={gain}, harm={harm}, material={material}"
        )
    return bool(raw["constant_minus_rps"][0] > 0 and adjusted(p)["constant_minus_rps"] < 0.05)


NAMES = ("rps", "ce_nats", "tvd", "pass_rate_percent", "abs_pass_error_pp")


def test_metrics(forecast, votes, counts):
    scores = np.column_stack(item_metrics(forecast, votes))
    estimates = resample(scores, counts)
    estimates[:, 3:] *= 100
    human = estimates[:, 4].copy()
    estimates[:, 4] = abs(estimates[:, 3] - human)
    return estimates, human


def check_policy(metrics, published, prefix):
    require(set(published) == set(NAMES), prefix + " metric inventory")
    for j, metric in enumerate(NAMES):
        interval(metrics[:, j], published[metric], prefix + " " + metric)


def check_arm(name, decisions, q, votes, counts, result):
    maps, selected, constant = decisions
    require(selected == result["selected"], "Scoring stage changed decisions")
    require(set(result["judges"]) == set(MODELS), name + " judge inventory")
    by_model = {}
    for m in MODELS:
        by_model[m], human = test_metrics(apply(q[m][400:], maps[m]), votes, counts)
        check_policy(by_model[m], result["judges"][m], name + " model " + m)
    policies = {key: by_model[chosen] for key, chosen in selected.items()}
    policies["constant"], _ = test_metrics(np.tile(constant, (500, 1)), votes, counts)
    require(set(result["policies"]) == set(policies), name + " policy inventory")
    for key, metrics in policies.items():
        check_policy(metrics, result["policies"][key], name + " " + key)
        if key == "rps":
            continue
        row = result["paired"][key + "_minus_rps"]
        delta = metrics[:, 0] - policies["rps"][:, 0]
        interval(delta, row["rps"], name + " " + key + " difference")
        interval(
            100 * delta / policies["constant"][:, 0], row["rps_points"], name + " " + key + " points"
        )
    return policies, human


def verify(data, pred, lock_file, scores_file):
    score = json.loads(scores_file.read_bytes())
    receipt = json.loads(certified(lock_file, score["lock_sha256"]))
    require(
        score["seed"] == receipt["seed"] == SEED
        and score["experiment"] == receipt["experiment"] == 142,
        "Study identifier or seed",
    )
    require(
        score["draws"] == N_BOOT
        and score["test_items"] == 500
        and list(MODELS) == receipt["model_order"],
        "Bootstrap size or model order",
    )
    pins = receipt["sha256"]
    for filename in (
        "analyze142.py",
        "predict142.py",
        "prepare142.py",
        "prep_manifest.json",
        "roster.json",
    ):
        certified(ROOT / filename, pins[filename])
    files = pins["files"]
    require(
        files == json.loads((ROOT / "prep_manifest.json").read_bytes())["output_sha256"],
        "Data receipts",
    )
    ids = [
        json.loads(row)["id"]
        for row in certified(data / "items.jsonl", files["items.jsonl"]).splitlines()
    ]
    require(len(ids) == len(set(ids)) == 900, "Item inventory")
    q = forecasts(pred, ids, receipt)
    dev = recorded(certified(data / "dev.jsonl", files["dev.jsonl"]), ids[:400])
    streams = np.random.SeedSequence(SEED).spawn(4)
    dev_rng = np.random.default_rng(streams[0])
    sampled = [int(dev_rng.integers(len(row))) for row in dev]
    require(
        sha(encode(sampled)) == receipt["sampled_indices_sha256"], "Sampled validation index digest"
    )
    ballots = np.array([v[i] for v, i in zip(dev, sampled)])
    decisions = {
        arm: replay_arm(q, ballots, start, receipt["arms"][arm])
        for arm, start in [("A", 0), ("B", 200)]
    }
    print("PASS: four frozen forecasts, digit mass, eight calibrated maps and eight choices")
    # The development decisions have already been reproduced without these labels.
    votes = recorded(certified(data / "test.jsonl", files["test.jsonl"]), ids[400:])
    require(sum(map(len, votes)) == score["test_votes"], "Number of held-out votes")
    counts = np.random.default_rng(streams[1]).multinomial(500, np.full(500, 0.002), size=N_BOOT)
    by_arm = {}
    for name, decision in decisions.items():
        by_arm[name], human = check_arm(name, decision, q, votes, counts, score["arms"][name])
        interval(human, score["human_pass_rate_percent"], "Human pass rate")
    aggregate = {}
    for key, first in by_arm["A"].items():
        second = by_arm["B"][key]
        aggregate[key] = (first + second) / 2
        check_policy(aggregate[key], score["policies"][key], key + " pooled")
        check_policy(second - first, score["arm_B_minus_A"][key], key + " arm difference")
    print("PASS: per-vote losses, per-judge and policy intervals, both arms and paired differences")
    supported = primary_checks(aggregate, score["primary"])
    gate = receipt["digit_mass_gate_pass"]
    require(
        score["digit_mass_gate_pass"] is gate and score["gain_over_constant"] is supported,
        "Digit mass gate or baseline conclusion",
    )
    require(score["usable_deployment_support"] is (gate and supported), "Deployment conclusion")
    print(
        f"PASS: four primary comparisons and Holm decisions, {N_BOOT:,} paired draws, atol={ATOL}, rtol=0"
    )
    print("The secondary development-resampling stability simulation is outside this replay.")


def self_test():
    """Deterministic unit checks, including negative controls for the tolerance."""
    equal(np.array([1.0, -1.0]), np.array([1.0 + ATOL / 2, -1.0]), "within tolerance")
    for bad in (1.0 + 2 * ATOL, float("nan"), [1.0]):
        try:
            equal(1.0, bad, "negative control")
        except ValueError:
            continue
        raise RuntimeError("Invalid numerical result was accepted")
    p = np.full((100, 5), 0.2)
    cut, n, table = fit(p, np.arange(100) % 5)
    require(n.tolist() == [100, 0, 0], "Tied boundaries")
    equal(table, p[:3], "Empty bin marginal")
    equal(apply(p, (cut, n, table)), p, "Constant transform")
    q = np.array([[0.25, 0.25, 0.0, 0.25, 0.25], [0.5, 0.125, 0.125, 0.125, 0.125]])
    y = [[0, 4], [2, 2, 3, 1]]
    rps, ce, tvd, _, _ = item_metrics(q, y)
    literal = []
    for row, ballots in zip(q, y):
        literal.append(
            np.mean(
                [sum((sum(row[: k + 1]) - float(k >= v)) ** 2 for k in range(4)) / 4 for v in ballots]
            )
        )
    equal(rps, literal, "Unequal ballot counts")
    equal(ce, [-np.log(0.25), -np.log(0.125)], "Individual log loss")
    equal(tvd, [0.5, 0.625], "Empirical total variation")
    equal(nominal([1, 0, 0, 1, 1, 1, 1]), 6 / 7, "Inclusive plus-one tails")
    equal(
        list(adjusted(dict(a=0.04, b=0.01, c=0.04, d=0.015)).values()),
        [0.08, 0.04, 0.08, 0.045],
        "Holm ties and rank order",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--pred", type=Path, default=ROOT / "predictions")
    parser.add_argument("--lock", type=Path, default=ROOT / "lock.json")
    parser.add_argument("--scores", type=Path, default=ROOT / "scores.json")
    cfg = parser.parse_args()
    self_test()
    verify(cfg.data, cfg.pred, cfg.lock, cfg.scores)
