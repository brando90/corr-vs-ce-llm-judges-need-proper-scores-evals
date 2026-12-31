"""Replay the registered pilot or main study without any model calls."""
import argparse
import json
from pathlib import Path
import warnings

import numpy as np
from scipy.special import softmax
from scipy.stats import rankdata, kendalltau, spearmanr
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_limits

from forecast import ROSTER
from prepare import HERE, save, sha

GRADES = np.arange(7)
METHODS = ["nRPS", "MSE", "Pearson", "Spearman", "raw_nRPS", "raw_MSE"]
NAMES = [x[0] for x in ROSTER]


def read_stage(root, stage):
    receipt = json.loads((HERE / f"{stage}_receipt.json").read_text())
    votes = root / f"{stage}_votes.json"
    prompts = root / f"{stage}.jsonl"
    assert sha(votes.read_bytes()) == receipt["votes_sha256"]
    assert sha(prompts.read_bytes()) == receipt["prompts_sha256"]
    labels = json.loads(votes.read_text())
    ids = [json.loads(s)["task_id"] for s in prompts.read_text().splitlines()]
    assert sorted(labels) == ids and len(ids) == sum(receipt["parts"].values())
    counts = np.array([np.bincount([y for w, y in labels[t]], minlength=7) for t in ids])
    assert counts.shape == (len(ids), 7) and counts.sum(1).min() >= 8
    workers = [{w for w, y in labels[t]} for t in ids]
    assert np.array_equal(list(map(len, workers)), counts.sum(1))
    logits = []
    for k, (model, revision) in enumerate(ROSTER):
        base = HERE / "forecasts" / stage / str(k)
        meta = json.loads(base.with_suffix(".json").read_text())
        path = base.with_suffix(".jsonl")
        assert meta["model"] == model and meta["revision"] == revision
        assert meta["input_digest"] == receipt["prompts_sha256"]
        assert meta["sha256"] == sha(path.read_bytes())
        assert meta["records"] == len(ids)
        assert len(set(meta["digit_ids"])) == 7
        assert meta["torch"].split("+")[0] == "2.7.0" and meta["transformers"] == "4.55.4"
        rows = [json.loads(s) for s in path.read_text().splitlines()]
        assert sorted(r["task_id"] for r in rows) == ids
        assert [r["tokens"] for r in rows] == sorted(r["tokens"] for r in rows)
        lookup = {r["task_id"]: r["logits"] for r in rows}
        logits.append([lookup[t] for t in ids])
    x = np.stack(logits, axis=1)
    assert x.shape == (len(ids), 4, 7) and np.isfinite(x).all()
    return x, counts, workers, ids


def hist(count):
    return count / count.sum(axis=-1, keepdims=True)


def calibrate(train, count, other):
    """Features/coefficients depend exclusively on calibration records."""
    fits = []
    for k in range(4):
        def feature(x):
            return x[:, k, 1:] - x[:, k, :1]
        x = feature(train)
        mu, sd = x.mean(0), x.std(0)
        sd[sd == 0] = 1
        row, y = np.nonzero(count)
        # Compress identical (item, grade) rows by summing their sample weights.
        X = np.vstack([((x - mu) / sd)[row], np.zeros((7, 6))])
        weights = np.r_[10 * hist(count)[row, y], np.ones(7)]
        model = LogisticRegression(C=1, solver="lbfgs", tol=1e-10, max_iter=2000)
        with warnings.catch_warnings():
            warnings.simplefilter("error", ConvergenceWarning)
            model.fit(X, np.r_[y, GRADES], sample_weight=weights)
        assert np.array_equal(model.classes_, GRADES)
        fits.append(model.predict_proba((feature(other) - mu) / sd))
    q = np.stack(fits, axis=1)
    assert np.isfinite(q).all() and np.allclose(q.sum(-1), 1)
    return q


def losses(q):
    """Return item x vote x judge losses. No distance to the empirical CDF."""
    f = q.cumsum(-1)[..., :-1]
    truth = GRADES[:, None] <= GRADES[None, :-1]
    rps = ((f[:, None] - truth[None, :, None]) ** 2).mean(-1)
    mse = ((q @ GRADES)[:, None] - GRADES[None, :, None]) ** 2
    return rps, mse


def test_losses(q, count, constant):
    full = np.concatenate([q, np.broadcast_to(constant, (len(q), 1, 7))], axis=1)
    return np.einsum("ij,ijk->ik", hist(count), losses(full)[0])


def panels(rng, slots, count, size):
    idx = np.array([rng.choice(len(slots), 100, replace=False) for _ in range(size)])
    items = slots[idx]
    ends = count.cumsum(1)
    ticket = rng.integers(ends[items, -1])
    y = (ticket[..., None] >= ends[items, :-1]).sum(-1)
    return items, y


def correlations(x, y):
    a = x - x.mean(1, keepdims=True)
    b = y - y.mean(1, keepdims=True)
    den = np.sqrt((a*a).sum(1) * (b*b).sum(1)[:, None])
    return np.divide((a*b[:, :, None]).sum(1), den, out=np.full_like(den, -np.inf), where=den > 0)


def choose(loss, items, y, means=None, raw=None):
    picks = [s[items, y].mean(1).argmin(1) for s in loss]
    if means is not None:
        x = means[items]
        picks.append(correlations(x, y).argmax(1))
        picks.append(correlations(rankdata(x, axis=1), rankdata(y, axis=1)).argmax(1))
        picks.extend(s[items, y].mean(1).argmin(1) for s in raw)
    return np.array(picks)


def gains(pair, risk):
    selected = risk[pair].mean(1)
    return 100 * (np.array([selected[1], risk[-1]]) - selected[0]) / risk[-1]


def joint(q, count, risks, draws, size, seed):
    rng = np.random.default_rng(seed)
    loss = losses(q)
    out = np.empty((draws, 2))
    for j in range(draws):
        slots = rng.integers(len(count), size=len(count))
        test = rng.integers(len(risks), size=len(risks))
        picks = choose(loss, *panels(rng, slots, count, size))
        out[j] = gains(picks, risks[test].mean(0))
    return out


def pilot(data):
    x, c, _, ids = data
    assert len(ids) == 1824
    base = hist(c[:1024]).mean(0)
    q = calibrate(x[:1024], c[:1024], x[1024:])
    risks = test_losses(q, c[1024:], base)
    delta = joint(q[:400], c[1024:1424], risks[400:], 499, 128, 14901)
    s = float(delta[:, 0].std(ddof=1))
    widths = {n: 2.242*s*np.sqrt(400/n) for n in (1536, 2304, 3072)}
    n = next((i for i, w in widths.items() if w <= .5), 3072)
    r = risks.mean(0)
    return dict(n=n, pilot_s=s, projected_half_width=widths,
                constant=base.tolist(), pilot_risk=r.tolist(), models=NAMES,
                pilot_skill=(100*(1-r[:-1]/r[-1])).tolist(),
                positive=int((r[:-1] < r[-1]).sum()), pilot_votes=int(c[1024:].sum()),
                calibration_votes=int(c[:1024].sum()), forecasts=len(ids)*len(NAMES))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("stage", choices=["pilot", "main"])
    parser.add_argument("--out", type=Path)
    a = parser.parse_args()
    with threadpool_limits(limits=1):
        data = read_stage(a.root, "pilot")
        if a.stage == "pilot":
            result = pilot(data)
            name = "pilot.json"
        else:
            result = final(data, read_stage(a.root, "main"))
            name = "results.json"
        save(a.out or HERE / name, result)
        print(json.dumps(result, indent=2))


def inference(point, draws):
    p = (1 + (np.abs(draws - point) >= np.abs(point)).sum(0)) / (len(draws)+1)
    order = np.argsort(p)
    holm = np.empty(2)
    holm[order] = np.maximum.accumulate(np.minimum(1, p[order] * [2, 1]))
    limits = np.quantile(draws, [.0125, .025, .975, .9875], axis=0)
    out = {}
    for i, name in enumerate(["MSE", "constant"]):
        low, a, b, high = limits[:, i]
        verdict = "unresolved"
        if holm[i] < .05 and low < high:
            if low > 0 and point[i] > 0:
                verdict = "win"
            if high < 0 and point[i] < 0:
                verdict = "loss"
        out[name] = dict(gain=point[i], marginal=[a, b], simultaneous=[low, high],
                         p=p[i], p_holm=holm[i], decision=verdict)
    return out


def summary(count, workers):
    n = count.sum(1)
    return dict(items=len(n), votes=int(n.sum()), grades=count.sum(0).tolist(),
                workers=len(workers),
                agreement=float(((count * (count-1)).sum(1)/(n*(n-1))).mean()))


def diagnostics(q, risk, count):
    y = hist(count) @ GRADES
    details = {}
    for k, name in enumerate(NAMES):
        x = q[:, k] @ GRADES
        details[name] = dict(nrps=risk[k], skill=100*(1-risk[k]/risk[-1]),
                             mean=x.mean(), bias=(x-y).mean(), mae=abs(x-y).mean(),
                             pearson=np.corrcoef(x, y)[0, 1],
                             spearman=spearmanr(x, y).statistic,
                             kendall_b=kendalltau(x, y).statistic)
    return details


def useful_advantage(mse_gain, contrast):
    return mse_gain >= 1 and all(contrast[k]["decision"] == "win" for k in ("MSE", "constant"))


def final(first, second):
    x, c, w, ids = first
    z, d, v, other = second
    sizing = json.loads((HERE / "pilot.json").read_text())
    n = sizing["n"]
    assert len(ids) == 1824 and len(other) == 2*n and ids[-1] < other[0]
    assert not set(ids).intersection(other)
    base = hist(c[:1024]).mean(0)
    np.testing.assert_allclose(base, sizing["constant"], rtol=0, atol=1e-14)
    q = calibrate(x[:1024], c[:1024], z)
    raw = softmax(z, axis=-1)
    tr = test_losses(q[n:], d[n:], base)
    risk = tr.mean(0)
    raw_risk = test_losses(raw[n:], d[n:], base).mean(0)
    rng = np.random.default_rng(14902)
    loss, rl = losses(q[:n]), losses(raw[:n])
    picks = np.concatenate([choose(loss, *panels(rng, np.arange(n), d[:n], 200),
                                   q[:n] @ GRADES, rl) for _ in range(100)], axis=1)
    assert picks.shape == (6, 20000)
    selectors = {}
    for j, name in enumerate(METHODS):
        risks = raw_risk if name.startswith("raw") else risk
        r = risks[picks[j]].mean()
        selectors[name] = dict(nrps=r, counts=np.bincount(picks[j], minlength=4).tolist(),
                               skill=100*(1-r/risk[-1]))
    table = np.zeros((4, 4), dtype=int)
    np.add.at(table, (picks[0], picks[1]), 1)
    diff = risk[picks[1]] - risk[picks[0]]
    point = gains(picks[:2], risk)
    dist = joint(q[:n], d[:n], tr, 3999, 256, 14903)
    contrast = inference(point, dist)
    assert np.all(np.isfinite(dist))
    # Pilot competence qualifies the roster description only. See pilot.json.
    passed = useful_advantage(point[0], contrast)
    workers = dict(calibration=set.union(*w[:1024]), pilot=set.union(*w[1024:]),
                   validation=set.union(*v[:n]), test=set.union(*v[n:]))
    splits = {name: summary(ct, workers[name]) for name, ct in
              zip(workers, [c[:1024], c[1024:], d[:n], d[n:]])}
    overlap = {a+"_"+b: len(workers[a] & workers[b]) for i, a in enumerate(workers)
               for b in list(workers)[i+1:]}
    return dict(forecasts=4*(len(x)+len(z)), main_forecasts=4*len(z), models=NAMES,
                splits=splits, worker_overlap=overlap, test_mean=(hist(d[n:]) @ GRADES).mean(),
                models_test=diagnostics(q[n:], risk, d[n:]), raw_test=raw_risk[:-1].tolist(),
                constant=risk[-1], paired_table=table.tolist(), same=int(table.trace()),
                better=int((diff>0).sum()), worse=int((diff<0).sum()),
                selection=selectors, contrast=contrast, useful_advantage=bool(passed))


if __name__ == "__main__":
    main()
