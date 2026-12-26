"""Two-stage paired analysis for Experiment 138. No training or model calls."""
import argparse
import hashlib
import json
from pathlib import Path
import re

import numpy as np

HERE = Path(__file__).resolve().parent
SEED, BOOT = 20261226, 10_000
IDS = tuple(f'{i:02}' for i in range(12))
PAIRS = tuple(zip(IDS[::2], IDS[1::2]))
BUDGETS = ('100x1', '50x2')
SELECTORS = ('rps', 'spearman', 'pearson', 'mse')
CORRELATIONS = ('spearman', 'pearson')
POLICIES = (*SELECTORS, 'constant', 'triage_spearman', 'triage_pearson')
GRID = [(1., 0.)] + [(a, b) for a in (.5, 1., 2.) for b in (-.5, 0., .5) if (a, b) != (1., 0.)]
CONTRASTS = [('spearman', 'rps'), ('pearson', 'rps'), ('mse', 'rps'), ('constant', 'rps')]
OTHER = [('constant', s) for s in POLICIES if s not in ('constant', 'rps')]
OTHER += [(s, 'triage_' + c) for c in CORRELATIONS for s in ('rps', c)]


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def canonical(obj):
    return (json.dumps(obj, sort_keys=True, ensure_ascii=True, allow_nan=False, indent=2) + '\n').encode()


def check_keys(pairs):
    require(len(dict(pairs)) == len(pairs), 'Duplicate JSON key')
    return dict(pairs)


def decode(b):
    return json.loads(b, object_pairs_hook=check_keys)


def lines(blob):
    return [decode(row) for row in blob.splitlines()]


def ordered(blob, ids):
    rows = {}
    for r in lines(blob):
        uid = r['id']
        require(uid not in rows, 'Duplicate item in input')
        rows[uid] = r
    require(set(rows) == set(ids), 'Missing or foreign items')
    return [rows[uid] for uid in ids]


def vote_lists(blob, ids):
    rows = ordered(blob, ids)
    for r in rows:
        require(set(r) == {'id', 'votes'} and type(r['votes']) is list and len(r['votes']) >= 2
                and all(type(y) is int and 0 <= y <= 4 for y in r['votes']), 'Invalid vote record')
    return [r['votes'] for r in rows]


def smooth(p):
    q = np.maximum(p, 1e-6)
    return q / q.sum(axis=-1, keepdims=True)


def probabilities(blob, ids):
    vectors = [r['p'] for r in ordered(blob, ids)]
    require(all(type(p) is list and len(p) == 5 and all(type(x) in (int, float) for x in p)
                for p in vectors), 'Invalid forecast shape or type')
    q = np.asarray(vectors, dtype=np.float64)
    require(np.isfinite(q).all() and (q >= 0).all() and (q <= 1).all()
            and np.allclose(q.sum(axis=1), 1., rtol=0., atol=.02), 'Invalid probabilities')
    return smooth(q)


def metadata(blob):
    """Descriptive context and digit-mass checks, never selection filters."""
    rows = lines(blob)
    result = {}
    for key in ('mass', 'tokens'):
        values = [r[key] for r in rows if key in r]
        if values:
            if key == 'mass':
                require(all(type(v) in (float, int) and 0 <= v <= 1 + 1e-12 for v in values),
                        'Invalid digit mass')
            else:
                require(all(type(v) is int and v > 0 for v in values), 'Invalid token count')
            result[key] = {'n': len(values), 'min': min(values), 'median': float(np.median(values)),
                           'max': max(values)}
    return result


def inputs(data, pred):
    """Read forecasts and development labels only. No test or combined votes."""
    manifest = (HERE / 'prep_manifest.json').read_bytes()
    expected = decode(manifest)['output_sha256']
    roster = (HERE / 'roster.json').read_bytes()
    models = decode(roster)
    require(len(models) == len({m['id'] for m in models}) == 12, 'Wrong roster')
    items = (data / 'items.jsonl').read_bytes()
    require(sha(items) == expected['items.jsonl'], 'Wrong item digest')
    rows = lines(items)
    ids = [r['id'] for r in rows]
    require([r['split'] for r in rows] == ['val'] * 100 + ['cal'] * 100 + ['test'] * 400
            and len(set(ids)) == 600, 'Invalid item order or duplicates')
    hashes = (data / 'vote_hashes.json').read_bytes()
    require(hashes == (HERE / 'vote_hashes.json').read_bytes(), 'Vote pins differ from registration')
    pins = decode(hashes)
    require(set(pins) == {'val.jsonl', 'cal.jsonl', 'test.jsonl'}
            and all(re.fullmatch('[a-f0-9]{64}', v) for v in pins.values()), 'Wrong vote pins')
    dev = [(data / name).read_bytes() for name in ('val.jsonl', 'cal.jsonl')]
    require([sha(b) for b in dev] == [pins['val.jsonl'], pins['cal.jsonl']], 'Development vote digest')
    votes = [vote_lists(b, ids[k:k+100]) for b, k in zip(dev, (0, 100))]
    digest = {'analyze.py': sha(Path(__file__).read_bytes()), 'prep_manifest.json': sha(manifest),
              'roster.json': sha(roster), 'items.jsonl': sha(items), 'vote_hashes.json': sha(hashes),
              'vote_files': pins, 'combined_votes': expected['votes.jsonl'], 'forecasts': {}}
    require({p.name for p in pred.glob('*.jsonl')} == {i+'.jsonl' for i in IDS}, 'Wrong forecast roster')
    forecasts, diagnostics = [], {}
    for i in IDS:
        blob = (pred / (i + '.jsonl')).read_bytes()
        digest['forecasts'][i] = sha(blob)
        forecasts.append(probabilities(blob, ids))
        diagnostics[i] = metadata(blob)
    return digest, np.stack(forecasts), votes, ids[200:], b''.join(dev), diagnostics


def histogram(votes):
    return np.stack([np.bincount(y, minlength=5) / len(y) for y in votes])


def rps(q, h):
    """Individual-vote score, averaged within each item."""
    f = np.cumsum(q, axis=-1)[..., :-1]
    g = np.cumsum(h, axis=-1)[..., :-1]
    return ((f - g)**2 + g*(1-g)).mean(axis=-1)


def transform(q, index):
    if index == 0:
        return q
    a, b = GRID[index]
    f = np.cumsum(q, axis=-1)[..., :-1]
    z = a * (np.log(f) - np.log1p(-f)) + b
    mapped = 1 / (1 + np.exp(-z))
    out = np.diff(mapped, axis=-1, prepend=0., append=1.)
    require((out > 0).all(), 'Invalid cumulative transform')
    return out


def average_ranks(x):
    _, index, n = np.unique(x, return_inverse=True, return_counts=True)
    return (np.cumsum(n) - (n - 1)/2)[index]


def corr(x, y, rank):
    if x.std() < 1e-12 or y.std() < 1e-12:
        return None
    if rank:
        x, y = average_ranks(x), average_ranks(y)
    x, y = x - x.mean(), y - y.mean()
    return float(np.sum(x*y) / np.sqrt(np.sum(x*x)*np.sum(y*y)))


def select(q, h):
    """Exhaustive two-model selection. Prioritize lower index for ties."""
    x, y = q @ np.arange(5.), h @ np.arange(5.)
    scores = {'rps': rps(q, h).mean(axis=1).tolist(),
              'mse': ((x-y)**2).mean(axis=1).tolist()}
    for name in CORRELATIONS:
        scores[name] = [corr(v, y, name == 'spearman') for v in x]
    picks = {}
    for s, v in scores.items():
        sign = -1 if s in CORRELATIONS else 1
        costs = [np.inf if x is None else sign*x for x in v]
        picks[s] = int(costs[1] < costs[0] - 1e-12)
    return picks, scores


def triage(q, h, fold):
    """One five-fold estimate from this validation sample, on raw forecasts."""
    losses = rps(q, h)
    norm = float(rps(smooth(h.mean(0)), h).mean())
    require(norm > 0, 'Undefined validation reference')
    totals = dict.fromkeys(('rps', *CORRELATIONS), 0.)
    choices = []
    for k in range(5):
        test = fold == k
        winners, _ = select(q[:, ~test], h[~test])
        choices.append({s: winners[s] for s in totals})
        for s in totals:
            totals[s] += float(losses[winners[s], test].sum())
    gain = {s: 100 * (totals[s] - totals['rps']) / len(h) / norm for s in CORRELATIONS}
    return {'reference_rps': norm, 'fold_picks_local': choices, 'estimated_points': gain,
            'flag': {s: v > 1 for s, v in gain.items()}}


def draw_labels(votes, gen):
    val, cal = votes
    first = [int(gen[0].integers(len(v))) for v in val]
    # Uniform from indices other than the first. Identical vote values may recur.
    other = [int(gen[0].integers(len(v)-1)) for v in val[:50]]
    second = [i + int(i >= j) for i, j in zip(other, first)]
    calibration = [int(gen[1].integers(len(v))) for v in cal]
    indices = {'first': first, 'second': second, 'calibration': calibration}
    one = histogram([[v[i]] for v, i in zip(val, first)])
    two = histogram([[v[i], v[j]] for v, i, j in zip(val[:50], first, second)])
    hc = histogram([[v[i]] for v, i in zip(cal, calibration)])
    return (one, two), hc, sha(canonical(indices))


def streams():
    return [np.random.default_rng(s) for s in np.random.SeedSequence(SEED).spawn(5)]


def decide(q, votes, digest):
    """Only validation and calibration forecasts are passed to this function."""
    require(q.shape == (12, 200, 5), 'Development forecasts only')
    gen = streams()
    samples, hc, draw_digest = draw_labels(votes, gen)
    cost = np.stack([rps(transform(q[:, 100:], j), hc).mean(1) for j in range(len(GRID))], axis=1)
    lock = dict(experiment=138, sha256=digest, seed=SEED, sampled_indices_sha256=draw_digest,
                grid=GRID, calibration={i: {'grid_index': int(c.argmin()), 'cal_rps': c.tolist()}
                                       for i, c in zip(IDS, cost)}, budgets={})
    for budget, h, rng in zip(BUDGETS, samples, gen[2:4]):
        fold = rng.permutation(len(h)) % 5
        constant = dict(raw=smooth(h.mean(0)).tolist(),
                        recalibrated=smooth((h.mean(0) + hc.mean(0))/2).tolist())
        record = {'constant': constant, 'fold_assignment_sha256': sha(canonical(fold.tolist())), 'pairs': {}}
        for k, pair in enumerate(PAIRS):
            p = q[2*k:2*k+2, :len(h)]
            chosen, values = select(p, h)
            diagnostic = triage(p, h, fold)
            for c in CORRELATIONS:
                chosen['triage_'+c] = chosen['rps'] if diagnostic['flag'][c] else chosen[c]
            record['pairs'][str(k)] = dict(roster=pair, selected={s: pair[j] for s, j in chosen.items()},
                                           validation=values, triage=diagnostic)
        lock['budgets'][budget] = record
    return lock


METRICS = ('rps', 'ce_nats', 'tvd', 'pass_rate', 'pass_bias', 'abs_pass_bias')


def weights(n, gen, draws):
    # Row zero is the unresampled test set. Every policy uses the same draws.
    w = np.empty((draws+1, n))
    w[0] = 1
    w[1:] = gen.multinomial(n, np.full(n, 1/n), size=draws)
    return w / n


def metrics(q, h, w):
    """Return bootstrap rows x forecast x metric, and empirical human pass rates."""
    passed = w @ h[:, 3:].sum(-1)
    raw = np.stack([rps(q, h), -(np.log(q)*h).sum(-1),
                    .5*np.abs(q-h).sum(-1), q[..., 3:].sum(-1)], axis=-1)
    means = (w @ raw.transpose(1, 0, 2).reshape(len(h), -1)).reshape(len(w), len(q), 4)
    bias = means[:, :, 3] - passed[:, None]
    return np.concatenate([means, bias[..., None], np.abs(bias)[..., None]], axis=2), passed


def estimate(x):
    lo, hi = np.percentile(x[1:], [2.5, 97.5])
    return {'value': float(x[0]), 'ci95': [float(lo), float(hi)]}


def p_value(x):
    lower = 1 + np.count_nonzero(x[1:] <= 0)
    upper = 1 + np.count_nonzero(x[1:] >= 0)
    return min(1., float(2*min(lower, upper)/len(x)))


def holm(p):
    order = np.argsort(p, kind='stable')
    out = np.empty(len(p))
    out[order] = np.minimum(1, np.maximum.accumulate(np.asarray(p)[order] * np.arange(len(p), 0, -1)))
    return out.tolist()


def summarize(scores):
    # scores is one two-judge roster or the equally weighted mean across rosters.
    ref = scores['constant'][:, 0]
    require((ref > 0).all(), 'Undefined constant risk')
    summary = {'policies': {}, 'paired': {}}
    for name, values in scores.items():
        summary['policies'][name] = {metric: estimate(v) for metric, v in zip(METRICS, values.T)}
    for left, right in CONTRASTS + OTHER:
        delta = scores[left] - scores[right]
        row = {metric: estimate(v) for metric, v in zip(METRICS, delta.T)}
        row['rps_points'] = estimate(100 * delta[:, 0] / ref)
        summary['paired'][left + '_minus_' + right] = row
    return summary


def apply_policies(locked, q, h, w, mode):
    base = np.broadcast_to(locked['constant'][mode], h.shape)
    values, passed = metrics(np.concatenate([q, base[None]]), h, w)
    out = {'human_pass_rate': estimate(passed), 'pairs': {}}
    panels = []
    for k, record in locked['pairs'].items():
        policies = {s: values[:, int(j)] for s, j in record['selected'].items()}
        policies['constant'] = values[:, -1]
        out['pairs'][k] = summarize(policies)
        panels.append(policies)
    # Average paired item losses before inference. No independence across rosters.
    combined = {s: np.mean([p[s] for p in panels], axis=0) for s in POLICIES}
    out['all_pairs'] = summarize(combined)
    return out, combined


def diagnostic(locked, raw):
    result = {}
    for c in CORRELATIONS:
        flags = [pair['triage']['flag'][c] for pair in locked['pairs'].values()]
        actual = [pair['paired'][c+'_minus_rps']['rps_points']['value'] > 1.
                  for pair in raw['pairs'].values()]
        result[c] = {'predicted_gt_one': flags, 'observed_gt_one': actual, 'flagged': sum(flags),
                     'correct': sum(a == b for a, b in zip(flags, actual)),
                     'always_no_correct': actual.count(False), 'pairs': len(flags)}
    return result


def score(lock, q, h, draws=BOOT):
    require(q.shape == (12, 400, 5) and h.shape == (400, 5), 'Wrong test shape')
    w = weights(len(h), streams()[4], draws)
    calibrated = np.stack([transform(p, lock['calibration'][i]['grid_index']) for i, p in zip(IDS, q)])
    output = dict(experiment=138, lock_sha256=sha(canonical(lock)), test_items=len(h),
                  draws=draws, seed=SEED, budgets={}, primary={})
    primary = output['primary']
    for budget in BUDGETS:
        selected = lock['budgets'][budget]
        result = {}
        for mode, forecasts in [('raw', q), ('recalibrated', calibrated)]:
            report, combined = apply_policies(selected, forecasts, h, w, mode)
            result[mode] = report
            if budget == '100x1' and mode == 'raw':
                for left, right in CONTRASTS:
                    key = left + '_minus_' + right
                    row = report['all_pairs']['paired'][key]
                    raw_delta = combined[left][:, 0] - combined[right][:, 0]
                    primary[key] = {'rps': row['rps'], 'rps_points': row['rps_points'],
                                    'p': p_value(raw_delta)}
        result['triage_diagnostic_raw'] = diagnostic(selected, result['raw'])
        output['budgets'][budget] = result
    for record, adjusted in zip(primary.values(), holm([r['p'] for r in primary.values()])):
        record['holm_p'] = adjusted
        record['positive_support'] = adjusted < .05 and record['rps']['value'] > 0.
        record['negative_support'] = adjusted < .05 and record['rps']['value'] < 0.
    return output


def save(path, blob):
    if path.exists():
        require(path.read_bytes() == blob, 'Refusing to replace different ' + path.name)
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('xb') as f:
            f.write(blob)
    print(path.name, sha(blob))


def run(action, data, pred, out):
    require(action in ('lock', 'score'), 'Use lock or score')
    path = out / 'lock.json'
    if action == 'score':
        require(path.is_file(), 'Missing decision lock')
    digest, q, votes, ids, dev, diagnostics = inputs(data, pred)
    lock = decide(q[:, :200], votes, digest)
    lock['elicitation'] = diagnostics
    blob = canonical(lock)
    if action == 'lock':
        save(path, blob)
        return
    require(path.read_bytes() == blob, 'Decision lock mismatch')
    # This is the sole operation that opens any held-out labels.
    test = (data / 'test.jsonl').read_bytes()
    require(sha(test) == digest['vote_files']['test.jsonl']
            and sha(dev + test) == digest['combined_votes'], 'Wrong test file or partition')
    h = histogram(vote_lists(test, ids))
    report = score(lock, q[:, 200:], h)
    save(out / 'scores.json', canonical(report))
    print(json.dumps(report['primary'], indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['lock', 'score'])
    for flag in ('--data', '--pred', '--out'):
        parser.add_argument(flag, required=True, type=Path)
    ns = parser.parse_args()
    run(ns.action, ns.data, ns.pred, ns.out)
