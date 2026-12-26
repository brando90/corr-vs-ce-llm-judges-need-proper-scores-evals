"""Experiment 142, Python 3.11 and NumPy 2.2.6. Use one of these commands.

python3 -B analyze142.py lock  --data DIR --pred DIR --out DIR
python3 -B analyze142.py score --data DIR --pred DIR --out DIR

DIR for data contains items.jsonl and dev.jsonl, plus test.jsonl only at scoring.
The predictions directory contains 00, 06, 07 and 09.jsonl, keyed by item id.
lock.json binds the input and script digests, sampled-index digest, digit mass,
calibration boundaries, map digests and both selector decisions. No ballots,
item texts, row predictions or resample vectors are exported. scores.json
reports paired test estimates and descriptive resampling sensitivity. Pass
rates and errors are percentage points. The shared test bootstrap holds the
two decisions fixed. The stability check refits and reselects every time.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re

for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[key] = "1"

import numpy as np

HERE = Path(__file__).resolve().parent
IDS = ("00", "06", "07", "09")
ARMS = ("A", "B")
SELECTORS = ("rps", "spearman", "pearson", "mse")
COMPARATORS = ("spearman", "pearson", "mse", "constant")
POLICIES = (*SELECTORS, "constant")
METRICS = ("rps", "ce_nats", "tvd", "pass_rate_percent", "abs_pass_error_pp")
SEED, BOOT, STABILITY = 202612260142, 10_000, 2_000
GRADES = np.arange(5, dtype=float)
TOL = 1e-12


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def canonical(obj):
    return (json.dumps(obj, sort_keys=True, ensure_ascii=True, indent=2, allow_nan=False)+"\n").encode()


def decode(blob):
    def unique(pairs):
        require(len(dict(pairs)) == len(pairs), "Duplicate JSON key")
        return dict(pairs)
    return json.loads(blob, object_pairs_hook=unique)


def ordered(blob, ids):
    seen = {}
    for line in blob.splitlines():
        row = decode(line)
        require(row["id"] not in seen, "Duplicate item")
        seen[row["id"]] = row
    require(set(ids) == set(seen), "Missing or foreign item")
    return [seen[i] for i in ids]


def vote_lists(blob, ids):
    rows = ordered(blob, ids)
    for r in rows:
        require(set(r) == {"id", "votes"} and type(r["votes"]) is list and len(r["votes"]) >= 2
                and all(type(y) is int and 0 <= y <= 4 for y in r["votes"]), "Invalid vote record")
    return [r["votes"] for r in rows]


def smooth(p):
    q = np.maximum(p, 1e-6)
    return q/q.sum(-1, keepdims=True)


def forecasts(blob, ids):
    rows = ordered(blob, ids)
    for r in rows:
        require(set(r) == {"id", "p", "mass", "tokens"} and type(r["p"]) is list and len(r["p"]) == 5
                and all(type(x) in (float, int) for x in r["p"]), "Invalid forecast schema")
        require(type(r["tokens"]) is int and r["tokens"] > 0, "Invalid token count")
        require(type(r["mass"]) in (float, int) and 0 <= r["mass"] <= 1+TOL, "Invalid digit mass")
    p = np.asarray([r["p"] for r in rows], float)
    require(np.isfinite(p).all() and (p >= 0).all() and (p <= 1).all()
            and np.allclose(p.sum(1), 1., rtol=0., atol=1e-8), "Invalid forecast probabilities")
    mass = np.asarray([r["mass"] for r in rows], float)
    tokens = [r["tokens"] for r in rows]
    meta = dict(mass=dict(n=len(mass), min=float(mass.min()), median=float(np.median(mass)),
                         max=float(mass.max()), below_half=int((mass < .5).sum())),
                tokens=dict(min=min(tokens), median=float(np.median(tokens)), max=max(tokens)))
    return smooth(p), meta


def inputs(data, pred):
    """Deliberately read no test ballot file, including for hashing."""
    files = {name: (HERE/name).read_bytes() for name in
             ("prep_manifest.json", "roster.json", "prepare142.py", "predict142.py")}
    digest = {k: sha(v) for k, v in files.items()}
    digest["analyze142.py"] = sha(Path(__file__).read_bytes())
    manifest = decode(files["prep_manifest.json"])
    require(manifest["experiment"] == 142 and manifest["unique_prompts"] == manifest["unique_responses"] == 900
            and manifest["prior_prompt_overlap"] == manifest["prior_answer_overlap"] == 0, "Wrong manifest")
    pins = manifest["output_sha256"]
    require(set(pins) == {"items.jsonl", "dev.jsonl", "test.jsonl"}
            and all(re.fullmatch("[a-f0-9]{64}", s) for s in pins.values()), "Invalid file pins")
    models = decode(files["roster.json"])
    require(len(models) == len({x["id"] for x in models}) == 12, "Wrong roster")
    items = (data/"items.jsonl").read_bytes()
    dev = (data/"dev.jsonl").read_bytes()
    require(sha(items) == pins["items.jsonl"], "Item digest mismatch")
    require(sha(dev) == pins["dev.jsonl"], "Development digest mismatch")
    ids = []
    for line in items.splitlines():
        row = decode(line)
        require(set(row) == {"id", "prompt", "response"} and type(row["id"]) is str, "Invalid item schema")
        ids.append(row["id"])
    require(len(set(ids)) == len(ids) == 900, "Wrong item count or duplicates")
    require({p.name for p in pred.glob("*.jsonl")} == {i+".jsonl" for i in IDS}, "Wrong forecast roster")
    digest.update(files=pins, forecasts={})
    diagnostics, q = {}, []
    for index in IDS:
        b = (pred/(index+".jsonl")).read_bytes()
        digest["forecasts"][index] = sha(b)
        x, diagnostics[index] = forecasts(b, ids)
        q.append(x)
    return digest, np.stack(q), vote_lists(dev, ids[:400]), ids[400:], diagnostics


def streams():
    return [np.random.default_rng(seed) for seed in np.random.SeedSequence(SEED).spawn(4)]


def draw(votes, rng):
    indices = [int(rng.integers(len(row))) for row in votes]
    return np.array([v[i] for v, i in zip(votes, indices)]), sha(canonical(indices))


def mean_grade(q):
    return np.sum(q*GRADES, axis=-1)


def bins(means, cuts):
    return (means[..., None] > cuts[:, None, :]).sum(-1)


def fit(means, labels):
    """Four judges, three bins per judge. Threshold equality goes to the lower bin."""
    cuts = np.quantile(means, [1/3, 2/3], axis=1, method="linear").T
    idx = bins(means, cuts)
    membership = idx[:, :, None] == np.arange(3)
    counts = np.einsum("jnb,ny->jby", membership, np.eye(5)[labels])
    sizes = membership.sum(1)
    prior = np.bincount(labels, minlength=5)/len(labels)
    probs = smooth((counts+20*prior)/(sizes[..., None]+20))
    return cuts, probs, sizes


def apply(means, model):
    cuts, probs, _ = model
    return probs[np.arange(len(means))[:, None], bins(means, cuts)]


def rps(q, h):
    f = q.cumsum(-1)[..., :-1]
    g = h.cumsum(-1)[..., :-1]
    return ((f-g)**2+g*(1-g)).mean(-1)


def ranks(x):
    _, index, count = np.unique(x, return_inverse=True, return_counts=True)
    return (np.cumsum(count)-(count-1)/2)[index]


def corr(x, y, ranked):
    if np.ptp(x) == 0 or np.ptp(y) == 0:
        return None
    if ranked:
        x, y = ranks(x), ranks(y)
    x = x-x.mean()
    y = y-y.mean()
    return float(np.sum(x*y)/np.sqrt(np.sum(x*x)*np.sum(y*y)))


def select(q, labels):
    x = mean_grade(q)
    values = dict(rps=rps(q, np.eye(5)[labels]).mean(1).tolist(),
                  mse=((x-labels)**2).mean(1).tolist())
    for name in ("spearman", "pearson"):
        values[name] = [corr(v, labels, name == "spearman") for v in x]
    picks, tied, undefined = {}, {}, {}
    for name, v in values.items():
        sign = -1 if name in ("spearman", "pearson") else 1
        loss = np.array([np.inf if t is None else sign*t for t in v])
        ok = np.isfinite(loss)
        top = np.flatnonzero(loss <= loss.min()+TOL) if ok.any() else np.arange(len(v))
        picks[name] = int(top[0])
        tied[name] = [IDS[k] for k in top] if ok.any() and len(top) > 1 else []
        undefined[name] = [IDS[k] for k in np.flatnonzero(~ok)]
    return picks, values, tied, undefined


def arm(x, y):
    model = fit(x[:, :100], y[:100])
    choice = select(apply(x[:, 100:], model), y[100:])
    constant = smooth(np.bincount(y, minlength=5)/len(y))
    return model, choice, constant


def decide(q, votes, digest, diagnostics):
    require(q.shape == (4, 400, 5) and len(votes) == 400, "Development observations only")
    y, index_hash = draw(votes, streams()[0])
    passing = all(diagnostics[i]["mass"]["median"] >= .8 for i in IDS)
    lock = dict(experiment=142, sha256=digest, seed=SEED, sampled_indices_sha256=index_hash,
                model_order=list(IDS), elicitation=diagnostics, digit_mass_gate_pass=passing, arms={})
    fitted = {}
    for start, name in zip((0, 200), ARMS):
        s = slice(start, start+200)
        model, decision, constant = arm(mean_grade(q[:, s]), y[s])
        picks, values, ties, undefined = decision
        cuts, table, sizes = model
        lock["arms"][name] = dict(selected={k: IDS[j] for k, j in picks.items()}, validation=values,
                                  ties=ties, undefined=undefined, constant=constant.tolist(),
                                  calibration={key: dict(thresholds=cuts[j].tolist(), bin_sizes=sizes[j].tolist(),
                                                         map_sha256=sha(canonical(table[j].tolist())))
                                               for j, key in enumerate(IDS)})
        fitted[name] = model, picks, constant
    return lock, fitted, y


def estimate(x):
    return dict(value=float(x[0]), ci95=np.percentile(x[1:], [2.5, 97.5]).tolist())


def metrics(q, h, weights):
    human = weights @ h[:, 3:].sum(1)
    item = np.stack([rps(q, h), -(np.log(q)*h).sum(-1), .5*np.abs(q-h).sum(-1),
                     q[..., 3:].sum(-1)], axis=-1)
    out = (weights @ item.transpose(1, 0, 2).reshape(len(h), -1)).reshape(len(weights), len(q), 4)
    error = 100*np.abs(out[:, :, 3]-human[:, None])
    out[:, :, 3] *= 100
    return np.concatenate([out, error[:, :, None]], axis=-1), 100*human


def summary(values):
    return {key: estimate(x) for key, x in zip(METRICS, values.T)}


def contrasts(policy):
    ref = policy["constant"][:, 0]
    require(np.all(ref > 0), "Nonpositive baseline")
    out = {}
    for key in COMPARATORS:
        diff = policy[key][:, 0]-policy["rps"][:, 0]
        out[key+"_minus_rps"] = dict(rps=estimate(diff), rps_points=estimate(100*diff/ref))
    return out


def holm(p):
    order = np.argsort(p, kind="stable")
    result = np.empty(len(p))
    result[order] = np.minimum(1, np.maximum.accumulate(np.asarray(p)[order]*np.arange(len(p), 0, -1)))
    return result.tolist()


def infer(policy):
    primary = contrasts(policy)
    for key in COMPARATORS:
        x = policy[key][1:, 0]-policy["rps"][1:, 0]
        tail = min(np.count_nonzero(x <= 0), np.count_nonzero(x >= 0))
        primary[key+"_minus_rps"]["p"] = min(1., 2*(tail+1)/(len(x)+1))
    for row, p in zip(primary.values(), holm([v["p"] for v in primary.values()])):
        delta = row["rps"]["value"]
        row.update(holm_p=p, positive_support=delta > 0 and p < .05, negative_support=delta < 0 and p < .05,
                   material_advantage=delta > 0 and p < .05 and row["rps_points"]["ci95"][0] > 1.)
    return primary


def central(x):
    return dict(median=float(np.median(x)), central95=np.percentile(x, [2.5, 97.5]).tolist())


def stability(dev, y, test, h, dev_rng, test_rng, draws):
    """Redraw each block separately, preserving its ballots. Both arms share each test draw."""
    index = dev_rng.integers(100, size=(draws, 4, 100))+np.arange(4)[None, :, None]*100
    weights = test_rng.multinomial(len(h), np.full(len(h), 1/len(h)), size=draws)/len(h)
    risks = np.empty((draws, 2, 5))
    diag = {name: {s: dict(choices=dict.fromkeys(IDS, 0), ties=0, all_undefined=0,
                           undefined_by_judge=dict.fromkeys(IDS, 0)) for s in SELECTORS} for name in ARMS}
    for b in range(draws):
        for i, name in enumerate(ARMS):
            ix = index[b, 2*i:2*i+2].reshape(-1)
            model, (picks, _, ties, undefined), constant = arm(dev[:, ix], y[ix])
            loss = rps(apply(test, model), h) @ weights[b]
            for j, s in enumerate(SELECTORS):
                risks[b, i, j] = loss[picks[s]]
                entry = diag[name][s]
                entry["choices"][IDS[picks[s]]] += 1
                entry["ties"] += int(bool(ties[s]))
                entry["all_undefined"] += int(len(undefined[s]) == 4)
                for judge in undefined[s]:
                    entry["undefined_by_judge"][judge] += 1
            risks[b, i, -1] = rps(constant, h) @ weights[b]
    mean = risks.mean(1)
    require(np.all(mean[:, -1] > 0), "Undefined stability reference")
    out = {}
    for i, key in enumerate(COMPARATORS, start=1):
        diff = mean[:, i]-mean[:, 0]
        out[key+"_minus_rps"] = dict(rps=central(diff), rps_points=central(100*diff/mean[:, -1]),
                                      positive=float(np.mean(diff > 0)), negative=float(np.mean(diff < 0)),
                                      zero=float(np.mean(diff == 0)))
    return dict(draws=draws, arms=diag, contrasts=out)


def score(lock, fitted, y, q, votes, draws=BOOT, stability_draws=STABILITY):
    require(q.shape == (4, 900, 5) and len(votes) == 500, "Wrong test shape")
    h = np.array([np.bincount(v, minlength=5)/len(v) for v in votes])
    _, bootstrap, dev_rng, test_rng = streams()
    weights = np.empty((draws+1, 500))
    weights[0] = 1
    weights[1:] = bootstrap.multinomial(500, np.full(500, 1/500), size=draws)
    weights /= 500
    means = mean_grade(q)
    policies, arms = {}, {}
    for name in ARMS:
        model, picks, baseline = fitted[name]
        forecast = apply(means[:, 400:], model)
        forecasts_all = np.concatenate([forecast, np.broadcast_to(baseline, (1, 500, 5))])
        values, human = metrics(forecasts_all, h, weights)
        choices = {key: values[:, picks[key]] for key in SELECTORS}
        choices["constant"] = values[:, -1]
        policies[name] = choices
        arms[name] = dict(selected=lock["arms"][name]["selected"],
                          judges={k: summary(values[:, j]) for j, k in enumerate(IDS)},
                          policies={k: summary(v) for k, v in choices.items()}, paired=contrasts(choices))
    # Average absolute errors after taking the absolute value separately per arm and resample.
    combined = {k: (policies["A"][k]+policies["B"][k])/2 for k in POLICIES}
    primary = infer(combined)
    supported = primary["constant_minus_rps"]["positive_support"]
    return dict(experiment=142, lock_sha256=sha(canonical(lock)), test_items=len(h),
                test_votes=sum(map(len, votes)), draws=draws, seed=SEED, arms=arms,
                human_pass_rate_percent=estimate(human), digit_mass_gate_pass=lock["digit_mass_gate_pass"],
                gain_over_constant=supported,
                usable_deployment_support=supported and lock["digit_mass_gate_pass"],
                primary=primary, policies={k: summary(v) for k, v in combined.items()},
                arm_B_minus_A={k: summary(policies["B"][k]-policies["A"][k]) for k in POLICIES},
                stability=stability(means[:, :400], y, means[:, 400:], h, dev_rng, test_rng, stability_draws))


def save(path, contents):
    if path.exists():
        require(path.read_bytes() == contents, "Refusing to replace different "+path.name)
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as f:
            f.write(contents)
    print(path.name, sha(contents))


def run(action, data, pred, out):
    require(action in ("lock", "score"), "Use lock or score")
    path = out/"lock.json"
    if action == "score":
        require(path.is_file(), "Missing decision lock")
    digest, q, votes, ids, diagnostics = inputs(data, pred)
    lock, fitted, y = decide(q[:, :400], votes, digest, diagnostics)
    encoded = canonical(lock)
    if action == "lock":
        save(path, encoded)
        return
    require(path.read_bytes() == encoded, "Decision lock mismatch")
    # Sole access to the test ballots. Reconstruct and verify all prior decisions first.
    test = (data/"test.jsonl").read_bytes()
    require(sha(test) == digest["files"]["test.jsonl"], "Wrong test digest")
    result = score(lock, fitted, y, q, vote_lists(test, ids))
    save(out/"scores.json", canonical(result))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("action", choices=("lock", "score"))
    for option in ("--data", "--pred", "--out"):
        ap.add_argument(option, type=Path, required=True)
    args = ap.parse_args()
    run(args.action, args.data, args.pred, args.out)
