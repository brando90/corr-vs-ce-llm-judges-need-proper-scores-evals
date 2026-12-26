"""Experiment 140. Lock raw validation choices before any test-label access."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
BASE, = (p for p in HERE.parent.iterdir() if p.name.startswith('138_') or p.name == 'exp138')
SPEC = importlib.util.spec_from_file_location('exp138_analysis', BASE / 'analyze.py')
a = importlib.util.module_from_spec(SPEC)
previous = sys.dont_write_bytecode
try:
    sys.dont_write_bytecode = True
    SPEC.loader.exec_module(a)
finally:
    sys.dont_write_bytecode = previous
SEED, FIXED, BOOT, BLOCK = 202612260140, 2000, 10_000, 256
RULES = ('rps', 'spearman', 'pearson', 'mse')
GATED = tuple('gated_' + s for s in RULES)
POLICIES = RULES + GATED + ('constant',)
PRIMARY = [('spearman', 'rps'), ('pearson', 'rps'), ('mse', 'rps'),
           ('constant', 'rps'), ('rps', 'gated_rps'), ('constant', 'gated_rps')]
OTHER = [('constant', s) for s in RULES[1:]]
OTHER += [(s, 'gated_' + s) for s in RULES[1:]]
OTHER += [('constant', g) for g in GATED[1:]]
OTHER += [(g, 'gated_rps') for g in GATED[1:]]
TOL = 1e-12


def canonical(obj):
    return (json.dumps(obj, sort_keys=True, allow_nan=False, separators=(',', ':'))+'\n').encode()


def streams():
    return [np.random.default_rng(s) for s in np.random.SeedSequence(SEED).spawn(4)]


def inputs(data, pred):
    """Use only the 100 validation votes file. Never open calibration or combined votes."""
    raw = {f: (BASE / f).read_bytes() for f in
           ('analyze.py', 'prep_manifest.json', 'vote_hashes.json', 'roster.json')}
    roster = a.decode(raw['roster.json'])
    a.require(len(roster) == len(set(r['id'] for r in roster)) == 12, 'Invalid model list')
    prep = a.decode(raw['prep_manifest.json'])
    pins = a.decode(raw['vote_hashes.json'])
    a.require((data / 'vote_hashes.json').read_bytes() == raw['vote_hashes.json'], 'Vote pins')
    items = (data / 'items.jsonl').read_bytes()
    a.require(a.sha(items) == prep['output_sha256']['items.jsonl'], 'Item digest')
    rows = a.lines(items)
    ids = [r['id'] for r in rows]
    a.require(len(set(ids)) == 600 and [r['split'] for r in rows] ==
              ['val']*100 + ['cal']*100 + ['test']*400, 'Item order or duplicates')
    val = (data / 'val.jsonl').read_bytes()
    a.require(a.sha(val) == pins['val.jsonl'], 'Validation digest')
    votes = a.vote_lists(val, ids[:100])
    expected = {name+'.jsonl' for name in a.IDS}
    a.require({p.name for p in pred.glob('*.jsonl')} == expected, 'Forecast roster')
    digest = dict(study138={k: a.sha(v) for k, v in raw.items()},
                  analysis140=a.sha(Path(__file__).read_bytes()), items=a.sha(items),
                  votes=pins, forecasts={})
    forecasts = []
    for name in a.IDS:
        buf = (pred / (name+'.jsonl')).read_bytes()
        digest['forecasts'][name] = a.sha(buf)
        forecasts.append(a.probabilities(buf, ids))
    return np.stack(forecasts), votes, ids[200:], digest


def rank_lookup(x):
    """Left and right endpoints of each tie block in sorted order."""
    order = x.argsort(axis=1)
    ends = [[np.searchsorted(row[perm], row, side=side) for row, perm in zip(x, order)]
            for side in ('left', 'right')]
    return order, np.array(ends[0]), np.array(ends[1])


def weighted_ranks(lookup, w):
    # Every copy of a repeated prompt has the average rank of its tie block.
    order, left, right = lookup
    sums = np.cumsum(w[:, order], axis=2)
    sums = np.concatenate([np.zeros_like(sums[:, :, :1]), sums], axis=2)
    lo = np.take_along_axis(sums, left[None], axis=2)
    hi = np.take_along_axis(sums, right[None], axis=2)
    return (lo+hi+1)*.5


def correlation(x, y, w):
    y, w = y[:, None, :], w[:, None, :] / 100.
    dx = x - (w*x).sum(2, keepdims=True)
    dy = y - (w*y).sum(2, keepdims=True)
    sx = np.sqrt((w*dx*dx).sum(2))
    sy = np.sqrt((w*dy*dy).sum(2))
    return np.divide((w*dx*dy).sum(2), sx*sy, out=np.full_like(sx, -np.inf),
                     where=(sx >= TOL) & (sy >= TOL))


def features(q):
    a.require(q.shape == (12, 100, 5), 'Use only validation forecasts')
    x = q @ np.arange(5.)
    losses = np.stack([a.rps(q, vote).T for vote in np.eye(5)], axis=1)
    return x, rank_lookup(x), losses


def choose(f, y, w):
    """One shared ballot per represented original. w counts cluster copies."""
    x, lookup, loss = f
    index = np.arange(100)
    hist = (np.eye(5, dtype=np.int64)[y]*w[:, :, None]).sum(1)
    ref = a.smooth(hist / 100.)
    base = a.rps(ref[:, None, :], np.eye(5)[y])
    # Use the same summation order for the constant and the candidates.
    per_item = np.concatenate([loss[index, y], base[..., None]], axis=2)
    risks = (w[:, :, None]*per_item).sum(1)/100
    mse = (w[:, None, :] * (x[None] - y[:, None, :])**2).sum(2)/100
    pearson = correlation(x[None], y, w)
    rank_y = (np.cumsum(hist, axis=1) - (hist-1)*.5)[np.arange(len(y))[:, None], y]
    spearman = correlation(weighted_ranks(lookup, w), rank_y, w)
    spearman[~np.isfinite(pearson)] = -np.inf
    obj = np.stack([risks[:, :-1], -spearman, -pearson, mse], axis=1)
    best = obj.min(2, keepdims=True)
    tied = obj <= best+TOL
    selected = np.argmax(tied, axis=2)
    fallback = np.take_along_axis(risks, selected, axis=1) >= risks[:, -1:]
    diagnostics = np.stack([~np.isfinite(best[:, :, 0]),
                            (tied.sum(2) > 1) & np.isfinite(best[:, :, 0])], axis=2)
    return selected, fallback, hist, diagnostics


def selection_draws(q, votes, count, ballot_rng, cluster_rng=None):
    f = features(q)
    lengths = np.array(list(map(len, votes)))
    ballots = np.zeros((len(votes), lengths.max()), dtype=np.int64)
    for i, v in enumerate(votes):
        ballots[i, :len(v)] = v
    first = ballot_rng.integers(lengths, size=(count, 100))
    y = ballots[np.arange(100), first]
    if cluster_rng is None:
        w = np.ones_like(y)
    else:
        w = cluster_rng.multinomial(100, np.full(100, .01), size=count)
    chunks = [choose(f, y[k:k+BLOCK], w[k:k+BLOCK]) for k in range(0, count, BLOCK)]
    picks, gate, hist, diag = (np.concatenate(series) for series in zip(*chunks))
    unique = np.count_nonzero(w, axis=1)
    return dict(draws=count, chosen=picks.tolist(), use_constant=gate.tolist(),
                constant_counts=hist.tolist(), all_undefined=diag[:, :, 0].sum(0).tolist(),
                ties=diag[:, :, 1].sum(0).tolist(),
                distinct_prompt_min_median_max=np.percentile(unique, [0, 50, 100]).tolist(),
                ballot_index_sha256=a.sha(first.astype('<i8').tobytes()),
                prompt_multiplicity_sha256=a.sha(w.astype('<i8').tobytes()))


def decide(q, votes, digest):
    fixed, counts, ballots, _ = streams()
    return dict(experiment=140, seed=SEED, sha256=digest, selector_order=RULES,
                candidate_order=a.IDS,
                fixed=selection_draws(q, votes, FIXED, fixed),
                joint=selection_draws(q, votes, BOOT, ballots, counts))


def arrays(lock):
    return (np.array(lock['chosen']), np.array(lock['use_constant'], dtype=bool),
            a.smooth(np.array(lock['constant_counts'])/100.))


def mixture_counts(picks, gate):
    """Policy weights on the twelve forecasts and on each draw-specific constant."""
    n = len(picks)
    models = np.eye(12)[picks]
    deploy = np.zeros((len(POLICIES), 12))
    deploy[:4] = models.mean(0)
    deploy[4:8] = (models*(~gate[:, :, None])).mean(0)
    base = np.zeros((n, len(POLICIES)))
    base[:, 4:8] = gate
    base[:, -1] = 1
    return deploy, base/n


def constant_items(p, h):
    """Return draw x item x metric for the four linear aggregate metrics."""
    rps = a.rps(p[:, None], h)
    ce = -np.log(p) @ h.T
    tvd = .5*np.abs(p[:, None]-h).sum(-1)
    passed = np.broadcast_to(p[:, 3:].sum(1)[:, None], rps.shape)
    return np.stack([rps, ce, tvd, passed], axis=-1)


def draw_metrics(picks, gate, const, models):
    """Per-draw losses. models has a single row or one row per validation draw."""
    raw = models[np.arange(len(models))[:, None], picks]
    switched = np.where(gate[:, :, None], const[:, None], raw)
    return np.concatenate([raw, switched, const[:, None]], axis=1)


def fixed_metrics(lock, h, w, models, passed):
    """Hold validation draws fixed. Reweight the same test items for all policies."""
    picks, gate, p = arrays(lock)
    deploy, coeff = mixture_counts(picks, gate)
    score = np.einsum('bjk,pj->bpk', models, deploy)
    items = np.concatenate([constant_items(p[i:i+BLOCK], h) for i in range(0, len(p), BLOCK)])
    base = (coeff.T @ items.reshape(len(p), -1)).reshape(len(POLICIES), len(h), 4)
    aggregate = (w @ base.transpose(1, 0, 2).reshape(len(h), -1)).reshape(len(w), len(POLICIES), 4)
    score[:, :, :4] += aggregate
    score[:, :, 4] += aggregate[:, :, 3] - passed[:, None]*coeff.sum(0)
    for i in range(0, len(w), BLOCK):
        delta = p[:, 3:].sum(1) - passed[i:i+BLOCK, None]
        score[i:i+BLOCK, :, 5] += np.abs(delta) @ coeff
    values = items.mean(1)
    bias = values[:, 3:] - passed[0]
    const = np.column_stack([values, bias, np.abs(bias)])
    individual = draw_metrics(picks, gate, const, models[:1])
    a.require(np.allclose(score[0], individual.mean(0), rtol=0, atol=1e-11), 'Averaging mismatch')
    return score, individual


def joint_metrics(lock, h, w, models, passed):
    """Joint resampling. Row i of w is paired only with validation draw i."""
    picks, gate, p = arrays(lock)
    values = np.empty((len(p), 4))
    for i in range(0, len(p), BLOCK):
        sl = slice(i, i+BLOCK)
        values[sl] = np.einsum('bnk,bn->bk', constant_items(p[sl], h), w[sl])
    bias = values[:, 3:] - passed[:, None]
    const = np.column_stack([values, bias, np.abs(bias)])
    return draw_metrics(picks, gate, const, models)


def contrast(values, left, right):
    ref = values[:, -1, 0]
    a.require((ref > 0).all(), 'Zero constant reference')
    delta = values[:, POLICIES.index(left)] - values[:, POLICIES.index(right)]
    # Different aggregation paths can differ in their last floating-point bits.
    delta[np.abs(delta) <= TOL] = 0
    return np.column_stack([delta, 100*delta[:, 0]/ref])


def distribution(x):
    low, middle, high = np.percentile(x, [2.5, 50, 97.5])
    return dict(mean=float(x.mean()), median=float(middle), central95=[float(low), float(high)])


def describe_draws(draw, values):
    picks, gate, _ = arrays(draw)
    deployed = np.where(gate, 12, picks)
    choices, agreement = {}, {}
    for k, name in enumerate(RULES):
        choices[name] = {'counts_by_model': np.bincount(picks[:, k], minlength=12).tolist(),
                         'fallback_fraction': float(gate[:, k].mean())}
        for j in range(k):
            agreement[RULES[j] + '_vs_' + name] = {
                'selected': float((picks[:, j] == picks[:, k]).mean()),
                'deployed': float((deployed[:, j] == deployed[:, k]).mean())}
    return dict(draws=len(values), choices=choices, choice_agreement=agreement,
                **summaries(values, conditional=False))


def summaries(values, conditional):
    a.require(np.isfinite(values).all(), 'Non-finite losses')
    stat = a.estimate if conditional else distribution
    policies = {s: {key: stat(x) for key, x in zip(a.METRICS, values[:, i].T)}
                for i, s in enumerate(POLICIES)}
    paired = {}
    for left, right in PRIMARY + OTHER:
        x = contrast(values, left, right)
        record = {metric: stat(v) for metric, v in zip((*a.METRICS, 'rps_points'), x.T)}
        if not conditional:
            record['rps_fraction'] = dict(
                second_better=float((x[:, 0] > 0).mean()), tie=float((x[:, 0] == 0).mean()),
                second_harmed=float((x[:, 0] < 0).mean()))
        paired[left+'_minus_'+right] = record
    return dict(policies=policies, paired=paired)


def inference(values):
    result = {}
    for left, right in PRIMARY:
        d = contrast(values, left, right)
        result[left+'_minus_'+right] = dict(rps=a.estimate(d[:, 0]), rps_points=a.estimate(d[:, -1]),
                                           p=a.p_value(d[:, 0]))
    for row, adjusted in zip(result.values(), a.holm([r['p'] for r in result.values()])):
        row['holm_p'] = adjusted
        row['positive_support'] = adjusted < .05 and row['rps']['value'] > 0
        row['negative_support'] = adjusted < .05 and row['rps']['value'] < 0
    return result


def score(lock, q, h):
    a.require(q.shape == (12, 400, 5) and h.shape == (400, 5), 'Test shape')
    w = a.weights(400, streams()[3], BOOT)
    models, human = a.metrics(q, h, w)
    conditional, individual = fixed_metrics(lock['fixed'], h, w, models, human)
    joint = joint_metrics(lock['joint'], h, w[1:], models[1:], human[1:])
    fingerprints = {key: a.sha(buf.astype('<f8').tobytes()) for key, buf in
                    [('conditional', conditional), ('fixed_draw_descriptive', individual),
                     ('joint_stability', joint)]}
    return dict(experiment=140, lock_sha256=a.sha(canonical(lock)), seed=SEED, n_test=len(h),
                draw_sha256=fingerprints,
                test_resamples=BOOT, human_pass_rate=a.estimate(human), primary=inference(conditional),
                conditional=summaries(conditional, conditional=True),
                fixed_draw_descriptive=describe_draws(lock['fixed'], individual),
                joint_stability=describe_draws(lock['joint'], joint))


def run(action, data, pred, out):
    path = out / 'lock.json'
    a.require(action in ('lock', 'score'), 'Expected lock or score')
    if action == 'score':
        a.require(path.is_file(), 'Missing decision lock')
    q, votes, test_ids, digest = inputs(data, pred)
    lock = decide(q[:, :100], votes, digest)
    blob = canonical(lock)
    if action == 'lock':
        a.save(path, blob)
        return
    a.require(path.read_bytes() == blob, 'Decision lock mismatch')
    # Only after matching the registered choices and all input fingerprints.
    test = (data / 'test.jsonl').read_bytes()
    a.require(a.sha(test) == digest['votes']['test.jsonl'], 'Test digest mismatch')
    h = a.histogram(a.vote_lists(test, test_ids))
    result = score(lock, q[:, 200:], h)
    a.save(out / 'scores.json', a.canonical(result))
    print(json.dumps(result['primary'], indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['lock', 'score'])
    for option in ('--data', '--pred', '--out'):
        parser.add_argument(option, required=True, type=Path)
    args = parser.parse_args()
    run(args.action, args.data, args.pred, args.out)
