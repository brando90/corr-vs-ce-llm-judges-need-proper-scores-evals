"""Cross-validated choice with a constant fallback. No human-level output."""
import argparse
import json
import os
from pathlib import Path
import sys

for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[key] = "1"

HERE = Path(__file__).resolve().parent


def sibling(n):
    source = HERE.parent/f"exp{n}"
    if not source.is_dir():
        source, = HERE.parent.glob(f"{n}_*")
    return source


sys.path.insert(0, str(sibling(134)))
sys.path.insert(0, str(sibling(132)))
import run_a as headlines
import run134 as r
import numpy as np

cv = r.previous
SEED, DRAWS, BOOT, EPS = 20261231, 2000, 10000, 1e-12
PANELS = {94: ("humicroedit", 2), 112: ("helpsteer2", 3), 117: ("helpsteer3", 4), 113: ("frank", 1)}
SELECTORS = ("proper", "mean_error", "spearman", "pearson")
MODES = ("raw", "calibrated")
TARGET = "calibrated_proper_fallback"
PRIMARY = ("calibrated_proper", "constant", "calibrated_mean_error_fallback",
           "calibrated_spearman_fallback", "calibrated_pearson_fallback")
DESCRIPTIVE = ("raw_proper", "raw_proper_fallback")


def load(n, raw):
    if n == 94:
        c, q, groups, meta = headlines.load_data()
        counts = c.astype(int)
        record = json.loads((sibling(132)/"results_a.json").read_bytes())
        assert meta["input_sha256"] == record["input_sha256"]
        names = meta["judges"]
        missing = np.zeros(q.shape[:2], bool)
    else:
        q, counts, groups, names, hashes, missing = r.inputs(n, raw)
        record = json.loads((sibling(134)/"results134.json").read_bytes())[PANELS[n][0]]
        assert hashes == record["input_sha256"] and list(names) == record["judges"]
    assert q.shape == (len(groups), len(names), counts.shape[1])
    assert (counts.sum(1) > 0).all() and (counts >= 0).all() and np.allclose(q.sum(-1), 1)
    assert len(np.unique(groups)) == {94: 1031, 112: 20, 117: 80, 113: 198}[n]
    return q, counts, groups, names, missing


def fold_scores(f, votes, fold):
    """One chunk of cumulative forecasts, shape draw, item, judge, map, cutpoint."""
    d, n, j, m, k = f.shape
    assert n == cv.BUDGET and m == len(cv.GRID)
    labels = np.eye(k+1)[votes]
    target = votes[..., None] <= np.arange(k)
    losses = ((f-target[:, :, None, None, :])**2).mean(-1)
    refit, refit_ties = cv.calibrate(losses.sum(1))
    best = np.empty((d, 5, j), int)
    base = np.empty((d, 5, k))
    fold_ties = 0
    for i in range(5):
        train = fold != i
        assert 0 < train.sum(1).min() and train.sum(1).max() < n
        best[:, i], ties = cv.calibrate(np.einsum("dn,dnjg->djg", train, losses))
        fold_ties += ties
        base[:, i] = cv.smooth(np.einsum("dn,dny->dy", train, labels)).cumsum(1)[:, :-1]
    draw = np.arange(d)[:, None]
    chosen = best[draw, fold]
    held = np.take_along_axis(f, chosen[..., None, None], axis=3).squeeze(3)
    constant = base[draw, fold]
    return held, constant, refit, refit_ties, fold_ties


def select(f, votes, priority, base):
    """Select first, then compare that winner's pooled loss with the cross-fitted constant."""
    target = votes[..., None] <= np.arange(f.shape[-1])
    baseline = ((base-target)**2).mean((1, 2))
    score = ((f-target[:, :, None, :])**2).mean((1, 3))
    ids, ties, undefined = r.selection((1-f).sum(-1), votes, score, priority)
    keep = np.take_along_axis(score, ids, axis=1) < baseline[:, None]-EPS
    return ids, keep, ties, undefined


def validate(q, counts, groups, rng, draws=DRAWS):
    ix, y, priorities, fold = cv.draw(counts, groups, q.shape[1], rng, draws)
    f = cv.grid_cdf(q)
    winners = np.empty((draws, 2, 4), int)
    keep = np.empty_like(winners, dtype=bool)
    ties, undefined = np.zeros((2, 4), int), np.zeros((2, 4), int)
    refits = np.empty((draws, q.shape[1]), int)
    refit_ties = fold_ties = 0
    for start in range(0, draws, 32):
        s = slice(start, start+32)
        forecasts = f[ix[s]]
        held, base, refits[s], rt, ft = fold_scores(forecasts, y[s], fold[s])
        refit_ties += rt
        fold_ties += ft
        for mode, values in enumerate((forecasts[:, :, :, 0], held)):
            ids, ok, tied, failed = select(values, y[s], priorities[s], base)
            winners[s, mode], keep[s, mode] = ids, ok
            ties[mode] += tied.sum(0)
            undefined[mode] += failed.sum(0)
    reference = cv.smooth(np.eye(q.shape[-1])[y].mean(1))
    diag = dict(selection_ties=ties.tolist(), undefined_correlations=undefined.tolist(),
                refit_ties=refit_ties, fold_fit_ties=fold_ties,
                refit_map_counts_by_judge=[np.bincount(a, minlength=len(cv.GRID)).tolist() for a in refits.T])
    return winners, keep, refits, reference, diag


def auc(score, positive):
    """Fractional vote mass, equal weight per item. Tied pairs contribute half."""
    mass = positive.sum()*(1-positive).sum()
    if mass == 0:
        return float("nan")
    _, inv = np.unique(score, return_inverse=True)
    pos = np.bincount(inv, weights=positive)
    neg = np.bincount(inv, weights=1-positive)
    return float(pos @ (neg.cumsum()-.5*neg)/mass)


def group_weights(groups, rng, draws=BOOT):
    """Sample groups. Return weight on each group mean, proportional to item count."""
    _, inv, sizes = np.unique(groups, return_inverse=True, return_counts=True)
    n = len(sizes)
    weights = rng.multinomial(n, np.full(n, 1/n), size=draws)
    weights = np.vstack((np.ones(n, int), weights))*sizes
    return inv, sizes, weights/weights.sum(1, keepdims=True)


def average_groups(x, inv, sizes):
    out = np.zeros((len(sizes), x.shape[1]))
    np.add.at(out, inv, x)
    return out/sizes[:, None]


def evaluate(q, counts, groups, cut, validation, rng, bootstrap=BOOT):
    """Only this step sees the held-out ballots. All deployment decisions are frozen."""
    winners, keep, refits, reference, diag = validation
    d, m = len(reference), len(cv.GRID)
    h = counts/counts.sum(1, keepdims=True)
    g = h.cumsum(1)[:, :-1]
    human = h[:, cut:].sum(1)
    f = cv.grid_cdf(q).reshape(len(q), -1, g.shape[1])
    unit_risk = (f*f + (1-2*f)*g[:, None, :]).mean(-1)
    probability = 1-f[:, :, cut-1]
    inv, sizes, weights = group_weights(groups, rng, bootstrap)
    risk = average_groups(unit_risk, inv, sizes)
    mean_cdf = average_groups(g, inv, sizes)
    ref = reference.cumsum(1)[:, :-1]
    baseline = ((ref**2).mean(1)[None, :] + mean_cdf @ (1-2*ref).T/g.shape[1])
    risk_per_draw = unit_risk.mean(0)
    base_per_draw = weights[0] @ baseline
    event = probability.mean(0)
    aucs = np.array([auc(col, human) for col in probability.T])
    observed = human.mean()
    baseline_event = 1-ref[:, cut-1]
    n_judges = q.shape[1]
    by_group = {}
    reports = {}

    def policy(key, codes, active):
        # Code is judge index times grid size plus its map index. Fallback uses each draw's own constant.
        freq = np.bincount(codes[active], minlength=risk.shape[1])
        by_group[key] = (risk @ freq + baseline[:, ~active].sum(1))/d
        predicted = np.where(active, event[codes], baseline_event)
        discrimination = np.where(active, aucs[codes], .5)
        summary = dict(deployed=int(active.sum()), fallback=int((~active).sum()),
                       retention=float(active.mean()), event_percent=float(100*predicted.mean()),
                       pass_error_pp=float(100*np.abs(predicted-observed).mean()),
                       auc=float(discrimination.mean()) if 0 < observed < 1 else None)
        if key != "constant":
            summary.update(deployed_by_judge=freq.reshape(n_judges, m).sum(1).tolist(),
                           deployed_by_map=freq.reshape(n_judges, m).sum(0).tolist(),
                           deployed_worse_than_constant=int((active & (risk_per_draw[codes] > base_per_draw+EPS)).sum()),
                           rejected_better_than_constant=int((~active & (risk_per_draw[codes] < base_per_draw-EPS)).sum()))
        reports[key] = summary

    policy("constant", np.zeros(d, int), np.zeros(d, bool))
    for mi, mode in enumerate(MODES):
        ids = winners[:, mi]
        maps = np.take_along_axis(refits, ids, axis=1) if mi else np.zeros_like(ids)
        codes = m*ids + maps
        for i, selector in enumerate(SELECTORS):
            key = mode+"_"+selector
            policy(key, codes[:, i], np.ones(d, bool))
            policy(key+"_fallback", codes[:, i], keep[:, mi, i])
            # Per-draw differences are descriptive. Constant-to-constant is never a switch.
            for guarded in (False, True):
                active = keep[:, mi] if guarded else np.ones_like(ids, bool)
                action = np.where(active, codes, -1)
                actual = np.where(active, risk_per_draw[codes], base_per_draw[:, None])
                delta = actual[:, i]-actual[:, 0]
                reports[key+("_fallback" if guarded else "")].update(
                    selected_by_judge=np.bincount(ids[:, i], minlength=n_judges).tolist(),
                    selected_judge_differs_from_proper=int((ids[:, i] != ids[:, 0]).sum()),
                    action_differs_from_proper=int((action[:, i] != action[:, 0]).sum()),
                    switching_from_proper_helps=int((delta < -EPS).sum()),
                    switching_from_proper_harms=int((delta > EPS).sum()))

    risks = weights @ np.stack(list(by_group.values()), axis=1)
    out = dict(zip(by_group, risks.T))
    base = out["constant"]
    assert np.all(base > 0)
    for key, values in out.items():
        skill = 100*(1-values/base)
        reports[key].update(loss=r.interval(values[0], values[1:]), skill_sp=r.interval(skill[0], skill[1:]))
    gains = {}
    for key in PRIMARY+DESCRIPTIVE:
        delta = 100*(out[key]-out[TARGET])/base
        gains[key] = r.interval(delta[0], delta[1:])
        if key in PRIMARY:
            tails = min((delta[1:] <= 0).sum(), (delta[1:] >= 0).sum())
            gains[key]["p"] = float(min(1, 2*(1+tails)/len(delta)))
    return dict(human_event_percent=float(100*observed), policies=reports, target_gain_sp=gains,
                validation_diagnostics=diag)


def analyze(n, raw):
    name, cut = PANELS[n]
    q, counts, groups, names, missing = load(n, raw)
    split, draws, boot = [np.random.default_rng(x) for x in np.random.SeedSequence([SEED, n]).spawn(3)]
    unique, inverse = np.unique(groups, return_inverse=True)
    labels = split.permutation(unique)
    val = np.isin(groups, labels[:len(labels)//2])
    test = ~val
    assert not set(groups[val]) & set(groups[test])
    validation = validate(q[val], counts[val], groups[val], draws)
    result = evaluate(q[test], counts[test], groups[test], cut, validation, boot)
    result.update(judges=names, missing=missing.sum(0).tolist(), votes=int(counts.sum()),
                  threshold=cut, validation_items=int(val.sum()), test_items=int(test.sum()),
                  validation_groups=len(set(groups[val])), test_groups=len(set(groups[test])),
                  validation_votes=int(counts[val].sum()), test_votes=int(counts[test].sum()),
                  inputs_sha256=dict(ordered_groups=cv.sha(inverse.tolist()), counts=cv.sha(counts.tolist()),
                                     forecasts=cv.sha(q.tolist()), validation_mask=cv.sha(val.tolist())))
    return result


def adjust(reports):
    tests = [panel["target_gain_sp"][key] for panel in reports.values() for key in PRIMARY]
    assert len(tests) == 20
    for row, p in zip(tests, cv.holm([x["p"] for x in tests])):
        row.update(p_holm=float(p), positive=bool(row["estimate"] > 0 and p < .05))


def run(raw):
    output = dict(seed=SEED, draws=DRAWS, votes_per_draw=cv.BUDGET, bootstrap=BOOT, folds=5,
                  grid=cv.GRID, selectors=SELECTORS, modes=MODES, target=TARGET, primary=PRIMARY, panels={})
    for n, (name, _) in PANELS.items():
        panel = output["panels"][name] = analyze(n, raw)
        print(name, panel["validation_items"], panel["test_items"],
              "fallbacks", panel["policies"][TARGET]["fallback"], flush=True)
    adjust(output["panels"])
    for name, panel in output["panels"].items():
        print(name, panel["target_gain_sp"], flush=True)
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--frank-dir", type=Path, default=Path(os.environ.get("FRANK_RAW_DIR", ".")))
    args = parser.parse_args()
    results = run(args.frank_dir)
    (HERE/"results137.json").write_text(json.dumps(results, indent=2, sort_keys=True, allow_nan=False)+"\n")
