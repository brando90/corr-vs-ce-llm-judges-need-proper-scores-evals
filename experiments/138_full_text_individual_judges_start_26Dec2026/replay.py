"""Independent post-lock replay using explicit per-vote losses and SciPy ranks.

Run only after scores.json exists. This file never imports analyze.py. All
validation choices, maps, test losses, and primary paired intervals must agree.
"""
import argparse
from pathlib import Path
import hashlib
import json
import numpy as np
from scipy.stats import rankdata
from scipy.special import logit, expit

HERE = Path(__file__).resolve().parent
TOL = 2e-11


def check(actual, expected):
    np.testing.assert_allclose(actual, expected, atol=TOL, rtol=0)


def direct(forecasts, votes):
    """One mean of score evaluations over the ballots belonging to each item."""
    ids = np.repeat(np.arange(len(votes)), list(map(len, votes)))
    ballots = np.concatenate(votes)
    cdf = forecasts.cumsum(-1)[..., :-1]
    # Direct cumulative one-hot votes, no plug-in histogram loss.
    target = np.eye(5)[ballots].cumsum(1)[:, :-1]
    loss = np.square(cdf[:, ids]-target).mean(2)
    offsets = np.r_[0, np.cumsum(list(map(len, votes)))[:-1]]
    return np.add.reduceat(loss, offsets, axis=1) / np.array(list(map(len, votes)))


def mass(values):
    result = np.where(values < 1e-6, 1e-6, values)
    return result / result.sum(-1, keepdims=True)


def constant(votes):
    return mass(np.mean(np.eye(5)[np.concatenate(votes)], axis=0))


def pick(values):
    return int(values[0] > values[1]+1e-12)


def choose(p, votes):
    forecast = p @ np.arange(5)
    y = np.array([np.mean(x) for x in votes])
    selected = {'rps': pick(direct(p, votes).mean(1)),
                'mse': pick(np.mean((forecast-y)**2, axis=1))}
    for key in ['pearson','spearman']:
        costs = []
        for x in forecast:
            if min(x.std(), y.std()) < 1e-12:
                costs.append(np.inf)
            else:
                features = [rankdata(x), rankdata(y)] if key=='spearman' else [x,y]
                costs.append(-np.corrcoef(*features)[0, 1])
        selected[key] = pick(costs)
    return selected


def fit(p, votes):
    maps = [(1.,0.)]+[(a,b) for a in (.5,1.,2.) for b in (-.5,0.,.5) if (a,b)!=(1.,0.)]
    candidates = [p]
    for a,b in maps[1:]:
        c = expit(a * logit(p.cumsum(-1)[..., :-1])+b)
        candidates.append(np.diff(c, axis=-1, prepend=0.,append=1.))
    scores = np.stack([direct(v[:,100:200],votes).mean(1) for v in candidates])
    idx = scores.argmin(0)
    return idx, np.stack([candidates[j][i] for i,j in enumerate(idx)])


def replay(folder, pred, out):
    assert __debug__, 'Run without -O'
    scores = json.loads((out/'scores.json').read_bytes())
    raw = (out/'lock.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest() == scores['lock_sha256']
    lock = json.loads(raw)
    source = (folder/'votes.jsonl').read_bytes()
    assert hashlib.sha256(source).hexdigest() == lock['sha256']['combined_votes']
    labels = [json.loads(row) for row in source.splitlines()]
    votes = [row['votes'] for row in labels]
    arrays = []
    for i in range(12):
        key = f'{i:02}'
        blob = (pred/(key+'.jsonl')).read_bytes()
        assert hashlib.sha256(blob).hexdigest() == lock['sha256']['forecasts'][key]
        records = [json.loads(row) for row in blob.splitlines()]
        lookup = {x['id']: x['p'] for x in records}
        assert len(lookup) == len(records) == len(labels) == 600
        arrays.append([lookup[x['id']] for x in labels])
    p = mass(np.asarray(arrays))
    g1,g2,_,_,bs = [np.random.default_rng(s) for s in np.random.SeedSequence(20261226).spawn(5)]
    idx = [g1.choice(len(v)) for v in votes[:100]]
    single = [[v[i]] for v,i in zip(votes,idx)]
    double = [[v[i],g1.choice(v[:i]+v[i+1:])] for v,i in zip(votes[:50],idx)]
    cal = [[g2.choice(v)] for v in votes[100:200]]
    fitted, maps = fit(p, cal)
    assert list(fitted) == [lock['calibration'][f'{i:02d}']['grid_index'] for i in range(12)]
    counts = bs.multinomial(400, np.full(400,.0025), size=10000)
    checked = comparisons = 0
    for budget,v in [('100x1',single),('50x2',double)]:
        actions = []
        for a in range(0,12,2):
            expect = choose(p[a:a+2,:len(v)],v)
            stored = lock['budgets'][budget]['pairs'][str(a//2)]['selected']
            assert all(a+j==int(stored[k]) for k,j in expect.items())
            actions.append(stored)
        for mode, q in [('raw',p),('recalibrated',maps)]:
            c = constant(v if mode=='raw' else v+cal)
            check(c,lock['budgets'][budget]['constant'][mode])
            loss = direct(np.vstack([q[:,200:],np.broadcast_to(c,(1,400,5))]),votes[200:])
            choices = {s:np.array([int(x[s]) for x in actions]) for s in actions[0]}
            choices['constant'] = np.repeat(12,6)
            avg = {}
            for key, rows in choices.items():
                report = scores['budgets'][budget][mode]
                data = loss[rows]
                for j,row in enumerate(data):
                    check(row.mean(),report['pairs'][str(j)]['policies'][key]['rps']['value'])
                    checked += 1
                avg[key] = data.mean(0)
                check(avg[key].mean(),report['all_pairs']['policies'][key]['rps']['value'])
            if budget=='100x1' and mode=='raw':
                for name in ['spearman','pearson','mse','constant']:
                    ref = scores['primary'][name+'_minus_rps']
                    delta = avg[name]-avg['rps']
                    check(delta.mean(),ref['rps']['value'])
                    sim = counts @ delta / 400
                    check(np.quantile(sim,[.025,.975]),ref['rps']['ci95'])
                    pval = min(1.,2*(1+min((sim>=0).sum(),(sim<=0).sum()))/10001)
                    check(pval,ref['p'])
                    comparisons += 1
    print(json.dumps(dict(test_items=len(votes[200:]),test_votes=sum(map(len,votes[200:])),
                          validation_selections=48,calibration_maps=len(fitted),
                          paired_intervals=comparisons,pair_policy_losses=checked,
                          tolerance=TOL,status='PASS'), sort_keys=True))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--data',type=Path,required=True)
    parser.add_argument('--pred',type=Path,default=HERE/'predictions')
    parser.add_argument('--out',type=Path,default=HERE)
    args=parser.parse_args()
    replay(args.data,args.pred,args.out)
