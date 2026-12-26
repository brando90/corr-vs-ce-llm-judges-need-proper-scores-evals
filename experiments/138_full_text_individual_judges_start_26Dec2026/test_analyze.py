"""Deterministic synthetic fixtures only. Never use or open the study inputs."""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

SPEC = importlib.util.spec_from_file_location('analysis138', Path(__file__).with_name('analyze.py'))
a = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(a)


def blob(rows):
    return b''.join(json.dumps(r).encode() + b'\n' for r in rows)


@pytest.fixture
def study(tmp_path, monkeypatch):
    data, pred, out = (tmp_path / n for n in ('data', 'pred', 'out'))
    data.mkdir()
    pred.mkdir()
    monkeypatch.setattr(a, 'HERE', tmp_path)
    ids = [str(i) for i in range(600)]
    folds = ['val']*100 + ['cal']*100 + ['test']*400
    items = blob([{'id': uid, 'split': split} for uid, split in zip(ids, folds)])
    (data / 'items.jsonl').write_bytes(items)
    labels = {k: blob([dict(id=uid, votes=[i % 5, (i + 1) % 5, i % 5])
                       for i, uid in enumerate(ids) if folds[i] == k]) for k in ('val', 'cal', 'test')}
    for k in ('val', 'cal'):
        (data / (k + '.jsonl')).write_bytes(labels[k])
    pins = a.canonical({k+'.jsonl': a.sha(b) for k, b in labels.items()})
    (data / 'vote_hashes.json').write_bytes(pins)
    (tmp_path / 'vote_hashes.json').write_bytes(pins)
    (tmp_path / 'roster.json').write_bytes(a.canonical([{'id': k} for k in a.IDS]))
    (tmp_path / 'prep_manifest.json').write_bytes(a.canonical({'output_sha256': {
        'items.jsonl': a.sha(items), 'votes.jsonl': a.sha(b''.join(labels.values()))}}))
    for j, k in enumerate(a.IDS):
        # The order is intentionally opposite to items.jsonl.
        q = np.random.default_rng(j).dirichlet(np.ones(5), 600)
        rows = [dict(id=uid, p=v.tolist(), mass=.7, tokens=10) for uid, v in zip(ids, q)]
        (pred / (k+'.jsonl')).write_bytes(blob(rows[::-1]))
    return data, pred, out, labels['test']


def test_guarded_lock_and_score(study):
    data, pred, out, test = study
    # Neither a combined vote file nor a test file exists during selection.
    with pytest.raises(ValueError, match='Missing decision lock'):
        a.run('score', data, pred, out)
    a.run('lock', data, pred, out)
    path = out / 'lock.json'
    locked = path.read_bytes()
    a.run('lock', data, pred, out)
    assert path.read_bytes() == locked
    path.write_bytes(locked + b' ')
    with pytest.raises(ValueError, match='lock mismatch'):
        a.run('score', data, pred, out)
    path.write_bytes(locked)
    old = (pred / '02.jsonl').read_bytes()
    (pred / '02.jsonl').write_bytes(old.replace(b'"mass": 0.7', b'"mass": 0.6'))
    with pytest.raises(ValueError, match='lock mismatch'):
        a.run('score', data, pred, out)
    (pred / '02.jsonl').write_bytes(old)
    (data / 'test.jsonl').write_bytes(test + b' ')
    with pytest.raises(ValueError, match='Wrong test'):
        a.run('score', data, pred, out)
    (data / 'test.jsonl').write_bytes(test)
    # Use the registered number of draws in the integration test.
    a.run('score', data, pred, out)
    scores = json.loads((out / 'scores.json').read_bytes())
    assert len(scores['primary']) == 4 and scores['draws'] == 10_000
    assert scores['lock_sha256'] == a.sha(locked)
    assert not (data / 'votes.jsonl').exists()
    lock = json.loads(locked)
    assert lock['elicitation']['00']['mass'] == {'min': .7, 'max': .7, 'median': .7, 'n': 600}
    for key in a.BUDGETS:
        assert len(lock['budgets'][key]['pairs']) == 6
        for mode in ('raw', 'recalibrated'):
            result = scores['budgets'][key][mode]
            for left, right in a.CONTRASTS:
                contrast = left + '_minus_' + right
                def delta(panel):
                    return panel['paired'][contrast]['rps']['value']
                assert delta(result['all_pairs']) == pytest.approx(
                    np.mean([delta(panel) for panel in result['pairs'].values()]), abs=1e-14)
    # Exact repeated writes are allowed. Different results are never overwritten.
    a.run('score', data, pred, out)


def test_forecast_contract(study):
    data, pred, out, _ = study
    with pytest.raises(ValueError, match='Duplicate'):
        a.ordered(blob([{'id': 'a'}, {'id': 'a'}]), ['a', 'b'])
    with pytest.raises(ValueError, match='foreign'):
        a.ordered(blob([{'id': 'x'}]), ['a'])
    for p in ([1, 0, 0, 0], [True, 0, 0, 0, 0], [1., 0, 0, np.nan, 0],
              [0]*5, [-1., .5, .5, .5, .5], [.9, .4, 0, 0, 0]):
        with pytest.raises(ValueError):
            a.probabilities(blob([dict(id='x', p=p)]), ['x'])
    (pred / '12.jsonl').write_bytes(b'')
    with pytest.raises(ValueError, match='Wrong forecast roster'):
        a.run('lock', data, pred, out)


def test_validation_and_calibration_integrity(study):
    data, pred, out, _ = study
    (data / 'cal.jsonl').write_bytes((data / 'val.jsonl').read_bytes())
    with pytest.raises(ValueError, match='Development vote digest'):
        a.run('lock', data, pred, out)
    assert not out.exists()


def test_direct_per_vote_and_pass_rate():
    q = np.array([[.4, .1, .15, .05, .3], [.05, .2, .25, .2, .3]])
    ratings = [[0, 4], [2, 2, 1, 3, 4]]
    h = a.histogram(ratings)
    losses = [np.mean([sum((sum(p[:t+1])-int(y <= t))**2 for t in range(4))/4 for y in votes])
              for p, votes in zip(q, ratings)]
    assert np.allclose(a.rps(q, h), losses, rtol=0, atol=1e-14)
    w = np.array([[.5, .5], [1., 0], [0., 1.]])
    values, passed = a.metrics(q[None], h, w)
    assert np.allclose(values[:, 0, 0], w @ losses)
    assert np.allclose(values[:, 0, 1], w @ [-np.log(p[y]).mean() for p, y in zip(q, ratings)])
    assert np.allclose(values[:, 0, 2], w @ (.5*np.abs(q-h).sum(1)))
    assert np.allclose(passed, [.45, .5, .4])
    assert np.allclose(values[:, 0, 3], [.425, .35, .5])
    assert np.allclose(values[:, 0, 5], [.025, .15, .1])


def test_shared_first_ballot_and_distinct_second():
    records = [[[0, 4]] * 100, [[2, 3, 4]] * 100]
    (one, two), cal, digest = a.draw_labels(records, a.streams())
    assert np.all(two == np.array([.5, 0., 0., 0., .5]))
    assert one.shape == cal.shape == (100, 5)
    assert np.all(one.max(1) == 1.) and np.all(cal.max(1) == 1.)
    assert a.draw_labels(records, a.streams())[2] == digest


def test_grid_is_monotone_and_identity_first():
    q = a.smooth(np.eye(5))
    assert len(set(a.GRID)) == 9 and a.GRID[0] == (1, 0)
    assert np.array_equal(a.transform(q, 0), q)
    for i, (slope, shift) in enumerate(a.GRID):
        out = a.transform(q, i)
        assert (out > 0).all() and np.allclose(out.sum(1), 1)
        f = q.cumsum(1)[:, :-1]
        transformed = np.exp(shift) * (f/(1-f))**slope
        np.testing.assert_allclose(out.cumsum(1)[:, :-1], transformed/(1+transformed), atol=1e-14)


def test_selector_direction_average_ranks_and_tie_rules():
    h = np.eye(5)[[0, 1, 1, 3, 4]]
    correct = a.smooth(h)
    constant = np.full_like(h, .2)
    picks, values = a.select(np.stack([constant, correct]), h)
    assert set(picks.values()) == {1}
    assert values['spearman'][0] is None and values['pearson'][0] is None
    assert np.array_equal(a.average_ranks(np.array([0, 2, 2, 2, 4])), [1, 3, 3, 3, 5])
    for x in [correct, constant]:
        assert set(a.select(np.stack([x, x]), h)[0].values()) == {0}
    assert a.corr(np.arange(5), -np.arange(5), False) == pytest.approx(-1)


def test_triage_obeys_one_point_rule_and_training_folds():
    h = np.eye(5)[np.arange(100) % 5]
    best = a.smooth(h)
    # Both forecasts have perfectly ranked means. The first is badly shrunk.
    q = np.stack([.85/5 + .15*best, best])
    tri = a.triage(q, h, (np.arange(100)//5) % 5)
    assert all(tri['flag'].values())
    assert all(row == {'rps': 1, 'spearman': 0, 'pearson': 0} for row in tri['fold_picks_local'])
    tie = a.triage(np.stack([best, best]), h, np.arange(100) % 5)
    assert not any(tie['flag'].values())


def test_fixed_pairs_shared_bootstrap_and_holm():
    w = a.weights(8, np.random.default_rng(7), 25)
    assert np.all(w.sum(1) == 1) and np.all(w[0] == 1/8)
    assert a.p_value(np.zeros(10001)) == 1
    assert a.p_value(np.ones(10001)) == pytest.approx(2/10001)
    assert a.p_value(np.array([0, 0, 1, 1, 1, 1])) == pytest.approx(4/6)
    assert a.holm([.05, .01, .001, .012]) == pytest.approx([.05, .03, .004, .03])
