"""Disjoint 60-vote choice and 40-vote acceptance versus pooled validation, single-threaded."""
import argparse
import json
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "exp139"
if not SOURCE.is_dir():
    SOURCE, = HERE.parent.glob("139_*")
sys.path.insert(0, str(SOURCE))
import run139 as archive
import numpy as np

m = archive.m
SEED = 20261241
PANELS = {94: ("humicroedit", 2), 112: ("helpsteer2", 3), 117: ("helpsteer3", 4),
          113: ("frank_frontier", 1), 100: ("xsumfaith", 1), 109: ("frank_open", 1)}
PARTS = {"local": (94, 112, 117, 113), "remote": (100, 109)}
POLICIES = ("separate60_40", "reuse100", "constant100", "always60")
CONFIG = dict(seed=SEED, split_seed=m.SEED, draws=m.DRAWS, bootstrap=m.BOOT,
              choice_votes=60, acceptance_votes=40, policies=list(POLICIES))


def sample(groups, counts, judges, streams, draws):
    """Assign whole validation groups before sampling items and ballots."""
    rng, votes, folding = streams
    unique, inv = np.unique(groups, return_inverse=True)
    take = 3*len(unique)//5
    rows = np.empty((draws, 100), int)
    rejected = 0
    for row in rows:
        while True:
            assignment = rng.permutation(len(unique))[inv] < take
            a, b = np.flatnonzero(assignment), np.flatnonzero(~assignment)
            if len(a) >= 60 and len(b) >= 40:
                fit = rng.choice(a, 60, replace=False)
                if len(np.unique(inv[fit])) >= 5:
                    row[:60], row[60:] = fit, rng.choice(b, 40, replace=False)
                    break
            rejected += 1
            if rejected > 10*draws:
                raise ValueError("Group allocation repeatedly infeasible")
    votes_y = m.r.ballot(counts[rows], votes)
    priority = votes.random((draws, judges))

    def folds(items):
        out = np.empty_like(items)
        for i, selected in enumerate(items):
            used, local = np.unique(inv[selected], return_inverse=True)
            out[i] = (folding.permutation(len(used)) % 5)[local]
        return out

    return rows, votes_y, priority, folds(rows[:, :60]), folds(rows), rejected


def fit(loss, votes, priority, folds, classes):
    """Pooled five-fold RPS choice and full refit, for either 60 or 100 votes."""
    d, n, j, g = loss.shape
    assert n in (60, 100) and g == len(m.cv.GRID)
    one_hot = np.eye(classes)[votes]
    targets = votes[..., None] <= np.arange(classes-1)
    pooled = np.zeros((d, j))
    base = np.zeros(d)
    fold_ties = 0
    for k in range(5):
        held = folds == k
        assert held.any(1).all() and (~held).any(1).all()
        train = np.einsum("dn,dnjg->djg", ~held, loss)
        best, ties = m.cv.calibrate(train)
        fold_ties += ties
        valid = np.einsum("dn,dnjg->djg", held, loss)
        pooled += np.take_along_axis(valid, best[..., None], axis=-1)[..., 0]
        f = m.cv.smooth(np.einsum("dn,dny->dy", ~held, one_hot)).cumsum(1)[:, :-1]
        base += (((f[:, None]-targets)**2).mean(-1)*held).sum(1)
    scores = pooled/n
    eligible = scores <= scores.min(1, keepdims=True)+m.EPS
    judge = np.where(eligible, priority, -1).argmax(1)
    refit, refit_ties = m.cv.calibrate(loss.sum(1))
    code = judge*g + refit[np.arange(d), judge]
    ok = scores[np.arange(d), judge] < base/n-m.EPS
    diag = np.array([(eligible.sum(1) > 1).sum(), fold_ties, refit_ties])
    return code, ok, diag


def acceptance(code, held_losses, fit_votes, acceptance_votes, classes):
    """The map and both sides of the 40-vote comparison are frozen after 60 votes."""
    d = len(code)
    judge = held_losses.reshape(d, 40, -1)[np.arange(d), :, code].mean(1)
    f = m.cv.smooth(np.eye(classes)[fit_votes].mean(1)).cumsum(1)[:, :-1]
    targets = acceptance_votes[..., None] <= np.arange(classes-1)
    base = ((f[:, None]-targets)**2).mean((1, 2))
    return judge < base-m.EPS, np.abs(judge-base) <= m.EPS


def validate(q, counts, groups, streams, draws=m.DRAWS):
    rows, votes, priority, fold60, fold100, rejected = sample(groups, counts, q.shape[1], streams, draws)
    table = m.cv.by_vote(m.cv.grid_cdf(q))[..., 1].copy()
    code = np.empty((draws, 2), int)
    use = np.empty((draws, 2), bool)
    ties = np.zeros((2, 3), int)
    gate_ties = 0
    for start in range(0, draws, 32):
        s = slice(start, start+32)
        loss = table[rows[s], votes[s]]
        code[s, 0], _, t60 = fit(loss[:, :60], votes[s, :60], priority[s], fold60[s], q.shape[-1])
        use[s, 0], tied = acceptance(code[s, 0], loss[:, 60:], votes[s, :60], votes[s, 60:], q.shape[-1])
        code[s, 1], use[s, 1], t100 = fit(loss, votes[s], priority[s], fold100[s], q.shape[-1])
        ties += np.stack((t60, t100))
        gate_ties += int(tied.sum())
    constant = m.cv.smooth(np.eye(q.shape[-1])[votes].mean(1))
    diagnostics = dict(redraws=rejected, acceptance_ties=gate_ties,
                       selection_ties_60_100=ties[:, 0].tolist(), fold_ties_60_100=ties[:, 1].tolist(),
                       refit_ties_60_100=ties[:, 2].tolist())
    return code, use, constant, diagnostics


def evaluate(q, counts, groups, cut, validation, bootstrap_rng, bootstrap=m.BOOT):
    code, use, ref, diagnostics = validation
    draws = len(code)
    grid = len(m.cv.GRID)
    h = counts/counts.sum(1, keepdims=True)
    human = h[:, cut:].sum(1)
    g = h.cumsum(1)[:, :-1]
    f = m.cv.grid_cdf(q).reshape(len(q), -1, g.shape[-1])
    loss = (f*f+(1-2*f)*g[:, None]).mean(-1)
    item_event = 1-f[:, :, cut-1]
    event = item_event.mean(0)
    auc = np.array([m.auc(col, human) for col in item_event.T])
    inv, sizes, weights = m.group_weights(groups, bootstrap_rng, bootstrap)
    risk = m.average_groups(loss, inv, sizes)
    hist = m.average_groups(g, inv, sizes)
    cdf = ref.cumsum(1)[:, :-1]
    constant = (cdf**2).mean(1)[None, :] + hist @ (1-2*cdf).T/g.shape[-1]
    constant_draw = weights[0] @ constant
    draw_risk = loss.mean(0)
    policies, group_risk = {}, []
    for key, idx in zip(POLICIES, (0, 1, 0, 0)):
        chosen = code[:, idx]
        keep = use[:, idx] if key in POLICIES[:2] else np.full(draws, key == "always60")
        freq = np.bincount(chosen[keep], minlength=risk.shape[1])
        group_risk.append((risk @ freq + constant[:, ~keep].sum(1))/draws)
        chosen_risk = draw_risk[chosen]
        actual = np.where(keep, chosen_risk, constant_draw)
        actions = np.where(keep, chosen, -1)
        if key == POLICIES[0]:
            target, target_actions = actual, actions
        predicted = np.where(keep, event[chosen], 1-cdf[:, cut-1])
        report = dict(deployed=int(keep.sum()), fallback=int((~keep).sum()),
                      action_differs=int((actions != target_actions).sum()),
                      target_helps=int((actual > target+m.EPS).sum()),
                      target_harms=int((actual < target-m.EPS).sum()),
                      auc=float(np.where(keep, auc[chosen], .5).mean()) if 0 < human.mean() < 1 else None,
                      pass_error_pp=float(100*np.abs(predicted-human.mean()).mean()))
        if key != "constant100":
            report.update(selected_by_judge=np.bincount(chosen//grid, minlength=q.shape[1]).tolist(),
                          selected_by_map=np.bincount(chosen%grid, minlength=grid).tolist(),
                          deployed_by_judge=freq.reshape(-1, grid).sum(1).tolist(),
                          deployed_by_map=freq.reshape(-1, grid).sum(0).tolist(),
                          deployed_worse=int((keep & (chosen_risk > constant_draw+m.EPS)).sum()),
                          rejected_better=int((~keep & (chosen_risk < constant_draw-m.EPS)).sum()))
        policies[key] = report
    values = weights @ np.stack(group_risk, axis=1)
    base = values[:, 2]
    assert np.all(base > 0)
    gains = {}
    for i, key in enumerate(POLICIES):
        v = values[:, i]
        skill = 100*(1-v/base)
        policies[key].update(loss=m.r.interval(v[0], v[1:]), skill_sp=m.r.interval(skill[0], skill[1:]))
        if i:
            g = 100*(v-values[:, 0])/base
            tail = min((g[1:] <= 0).sum(), (g[1:] >= 0).sum())
            gains[key] = dict(m.r.interval(g[0], g[1:]), p=float(min(1, 2*(tail+1)/len(g))))
    return dict(policies=policies, target_gain_sp=gains, validation_diagnostics=diagnostics,
                human_event_percent=float(100*human.mean()))


def analyze(n, raw=None, root=None):
    if n in PARTS["local"]:
        q, counts, groups, judges, missing = m.load(n, raw)
        source_digest = m.cv.sha(q.tolist())
    else:
        q, counts, groups, source_digest = archive.load(root, n)
        judges = list(archive.PINS)
        missing = np.zeros(q.shape[:2], bool)
    split, _, boot = [np.random.default_rng(x) for x in np.random.SeedSequence([m.SEED, n]).spawn(3)]
    labels = split.permutation(np.unique(groups))
    val = np.isin(groups, labels[:len(labels)//2])
    test = ~val
    assert not set(groups[val]).intersection(groups[test])
    streams = [np.random.default_rng(x) for x in np.random.SeedSequence([SEED, n]).spawn(3)]
    decisions = validate(q[val], counts[val], groups[val], streams)
    report = evaluate(q[test], counts[test], groups[test], PANELS[n][1], decisions, boot)
    report.update(source=n, judges=judges, missing=missing.sum(0).tolist(), threshold=PANELS[n][1],
                  validation_items=int(val.sum()), test_items=int(test.sum()),
                  validation_votes=int(counts[val].sum()), test_votes=int(counts[test].sum()),
                  validation_groups=len(set(groups[val])), test_groups=len(set(groups[test])),
                  inputs_sha256=dict(validation_mask=m.cv.sha(val.tolist()), counts=m.cv.sha(counts.tolist()),
                                     forecasts=source_digest))
    return report


def component(part, **kwargs):
    return dict(config=CONFIG, part=part, panels={PANELS[n][0]: analyze(n, **kwargs) for n in PARTS[part]})


def join(local, remote):
    panels = {}
    for part, data, prior in (("local", local, 137), ("remote", remote, 139)):
        assert data["config"] == CONFIG and data["part"] == part
        assert set(data["panels"]) == {PANELS[n][0] for n in PARTS[part]}
        original = json.loads((m.sibling(prior)/f"results{prior}.json").read_bytes())["panels"]
        for n in PARTS[part]:
            name = PANELS[n][0]
            report = data["panels"][name]
            before = original["frank" if n in (109, 113) else name]
            assert report["source"] == n
            for key in ("judges", "missing", "threshold", "validation_groups", "test_groups",
                        "validation_items", "test_items", "validation_votes", "test_votes"):
                assert report[key] == before[key], (name, key)
            for key, sha in report["inputs_sha256"].items():
                assert sha == before["inputs_sha256"][key], (name, key)
            assert set(report["target_gain_sp"]) == set(POLICIES[1:])
            assert set(report["policies"]) == set(POLICIES)
            panels[name] = report
    tests = [row["target_gain_sp"][k] for row in panels.values() for k in POLICIES[1:]]
    assert len(tests) == 18 and all(0 < t["p"] <= 1 and "p_holm" not in t for t in tests)
    for row, p in zip(tests, m.cv.holm([t["p"] for t in tests])):
        row.update(p_holm=float(p), positive=bool(row["estimate"] > 0 and p < .05))
    return dict(config=CONFIG, holm_tests=len(tests), panels=panels)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    subs = parser.add_subparsers(dest="part", required=True)
    for part in (*PARTS, "join"):
        cli = subs.add_parser(part)
        cli.add_argument("--output", type=Path, required=True)
        if part == "local":
            cli.add_argument("--frank-dir", type=Path, default=Path(os.environ.get("FRANK_RAW_DIR", ".")))
        elif part == "remote":
            cli.add_argument("--root", type=Path, required=True)
        else:
            cli.add_argument("--local", type=Path, required=True)
            cli.add_argument("--remote", type=Path, required=True)
    args = parser.parse_args()
    os.umask(0o077)
    if not __debug__ or args.output.exists():
        raise ValueError("Run without optimization and choose a fresh output path")
    if args.part == "join":
        result = join(json.loads(args.local.read_bytes()), json.loads(args.remote.read_bytes()))
    elif args.part == "local":
        result = component("local", raw=args.frank_dir)
    else:
        result = component("remote", root=args.root)
    content = json.dumps(result, indent=2, sort_keys=True, allow_nan=False)
    with args.output.open("x") as f:
        f.write(content+"\n")
