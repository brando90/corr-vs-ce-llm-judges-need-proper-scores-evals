"""Synthetic-only software checks for the larger-roster analysis."""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

SPEC = importlib.util.spec_from_file_location('study140', Path(__file__).with_name('analyze.py'))
s = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(s)


def sample():
    rng = np.random.default_rng(731)
    return rng.dirichlet(np.ones(5), size=(12, 100)), [[0, 2, 4], [2, 3], [1, 4]]*33 + [[0, 0]]


def test_half_ties_and_duplicates():
    x = np.array([[1., 2., 2., 3.], [1., 1., 3., 4.]])
    w = np.array([[3, 0, 2, 1], [1, 2, 2, 1]])
    ranks = s.weighted_ranks(s.rank_lookup(x), w)
    for i, counts in enumerate(w):
        ix = np.repeat(np.arange(4), counts)
        for j, row in enumerate(x):
            assert np.array_equal(ranks[i, j, ix], s.a.average_ranks(row[ix]))


def test_selection_against_literal_prompt_replication():
    q, _ = sample()
    q[0] = .2
    q[1, 50:] = q[1, :50]
    rng = np.random.default_rng(12)
    ballots = rng.integers(5, size=(8, 100))
    w = rng.multinomial(100, np.full(100, .01), size=8)
    w[0] = 1
    a, gate, count, _ = s.choose(s.features(q), ballots, w)
    for d in range(len(w)):
        ix = np.repeat(np.arange(100), w[d])
        y = ballots[d, ix]
        c = np.bincount(y, minlength=5)
        assert np.array_equal(c, count[d])
        p = q[:, ix]
        grade = p @ np.arange(5.)
        target = y[:, None] <= np.arange(4)
        losses = ((np.cumsum(p, -1)[:, :, :4] - target)**2).mean((1, 2))
        baseline = ((np.cumsum(s.a.smooth(c/100))[:4] - target)**2).mean()
        mse = ((grade-y)**2).mean(1)
        def best_corr(rank):
            return np.argmax([-np.inf if x.std() < 1e-12 else np.corrcoef(
                s.a.average_ranks(x) if rank else x, s.a.average_ranks(y) if rank else y)[0, 1]
                for x in grade])
        expected = [np.argmin(losses), best_corr(True), best_corr(False), np.argmin(mse)]
        assert np.array_equal(a[d], expected)
        assert np.array_equal(gate[d], losses[expected] >= baseline)


def test_undefined_scores_equal_marginal_and_tie():
    x = np.full((12, 100, 5), .2)
    y = np.tile(np.arange(5), 20)[None, :]
    choices, fallback, _, diag = s.choose(s.features(x), y, np.ones_like(y))
    assert not choices.any()
    assert fallback.all()
    assert diag[0, :, 0].tolist() == [False, True, True, False]


def test_joint_copies_share_original_votes():
    q, _ = sample()
    # Only one item can supply a 4. Every copy of that item must agree.
    votes = [[0, 4]] + [[0, 0]]*99
    sel = s.selection_draws(q, votes, 80, np.random.default_rng(89), np.random.default_rng(91))
    w = np.random.default_rng(91).multinomial(100, np.full(100, .01), size=80)
    n = np.asarray(sel['constant_counts'])[:, 4]
    assert np.all((n == 0) | (n == w[:, 0])) and (n >= 2).any()
    assert sel['distinct_prompt_min_median_max'][-1] < 100


def test_policy_risk_with_constant_and_absolute_pass_error():
    rng = np.random.default_rng(893)
    q = rng.dirichlet(np.ones(5), size=(12, 16))
    h = rng.dirichlet(np.ones(5), size=16)
    w = s.a.weights(16, rng, 11)
    values, passed = s.a.metrics(q, h, w)
    draw = {'chosen': rng.integers(12, size=(11, 4)), 'use_constant': rng.integers(2, size=(11, 4)),
            'constant_counts': rng.multinomial(100, np.full(5, .2), size=11)}
    x, draws = s.fixed_metrics(draw, h, w, values, passed)
    y = s.joint_metrics(draw, h, w[1:], values[1:], passed[1:])
    picks, gate, base = s.arrays(draw)
    literal = []
    for j in range(11):
        raw = q[picks[j]]
        p = np.broadcast_to(base[j], (16, 5))
        blend = np.where(gate[j, :, None, None], p[None], raw)
        predictions = np.concatenate([raw, blend, p[None]])
        literal.append(s.a.metrics(predictions, h, w)[0])
    np.testing.assert_allclose(x, np.mean(literal, axis=0), atol=1e-13, rtol=0)
    for j, ref in enumerate(literal):
        np.testing.assert_allclose(y[j], ref[j+1], atol=1e-13, rtol=0)
        np.testing.assert_allclose(draws[j], ref[0], atol=1e-13, rtol=0)


def test_inclusive_tail_holm_and_harm_direction():
    values = np.ones((10001, 9, 6))
    values[:, 1, 0] = 2.
    values[:, 2, 0] = .5
    result = s.inference(values)
    assert len(result) == 6
    assert result['spearman_minus_rps']['positive_support']
    assert result['pearson_minus_rps']['negative_support']
    assert result['constant_minus_rps']['p'] == 1
    assert result['pearson_minus_rps']['holm_p'] == pytest.approx(12/10001)
    report = s.summaries(values[:20], conditional=False)
    assert report['paired']['pearson_minus_rps']['rps_fraction']['second_harmed'] == 1


def dump(rows):
    return b''.join(json.dumps(r).encode() + b'\n' for r in rows)


def test_lock_before_test_and_digest_guards(tmp_path, monkeypatch):
    base, data, pred, out = [tmp_path / name for name in ('base', 'data', 'pred', 'out')]
    for folder in (base, data, pred):
        folder.mkdir()
    monkeypatch.setattr(s, 'BASE', base)
    monkeypatch.setattr(s, 'BOOT', 20)
    monkeypatch.setattr(s, 'FIXED', 17)
    (base/'analyze.py').write_text('synthetic input pin')
    (base/'roster.json').write_bytes(s.canonical([dict(id=i) for i in range(12)]))
    ids = [str(i) for i in range(600)]
    items = dump([dict(id=u, split=g) for u, g in zip(ids, ['val']*100+['cal']*100+['test']*400)])
    (data/'items.jsonl').write_bytes(items)
    (base/'prep_manifest.json').write_bytes(s.canonical({'output_sha256': {'items.jsonl': s.a.sha(items)}}))
    val = dump([dict(id=u, votes=[0, 1, 3, 4]) for u in ids[:100]])
    test = dump([dict(id=u, votes=[1, 1, 4]) for u in ids[200:]])
    pins = s.canonical({'val.jsonl': s.a.sha(val), 'test.jsonl': s.a.sha(test), 'cal.jsonl': '0'*64})
    for folder in (data, base):
        (folder/'vote_hashes.json').write_bytes(pins)
    (data/'val.jsonl').write_bytes(val)
    for k in s.a.IDS:
        q = np.random.default_rng(int(k)).dirichlet(np.ones(5), size=600)
        (pred/(k+'.jsonl')).write_bytes(dump([dict(id=u, p=p.tolist()) for u, p in zip(ids, q)][::-1]))
    # No calibration, combined votes or test file when the decision lock is made.
    with pytest.raises(ValueError, match='Missing decision lock'):
        s.run('score', data, pred, out)
    s.run('lock', data, pred, out)
    s.run('lock', data, pred, out)
    path = out / 'lock.json'
    valid = path.read_bytes()
    path.write_bytes(valid + b' ')
    with pytest.raises(ValueError, match='Decision lock mismatch'):
        s.run('score', data, pred, out)
    path.write_bytes(valid)
    (data/'test.jsonl').write_bytes(test + b' ')
    with pytest.raises(ValueError, match='Test digest'):
        s.run('score', data, pred, out)
    (data/'test.jsonl').write_bytes(test)
    s.run('score', data, pred, out)
    s.run('score', data, pred, out)
    result = json.loads((out/'scores.json').read_bytes())
    assert result['lock_sha256'] == s.a.sha(valid)
    assert result['joint_stability']['draws'] == 20
    assert result['fixed_draw_descriptive']['draws'] == 17
    assert len(result['primary']) == 6


def test_full_synthetic_replay():
    """Full registered sizes, all generated in memory."""
    q, votes = sample()
    lock = s.decide(q, votes, {})
    assert lock['fixed']['distinct_prompt_min_median_max'] == [100]*3
    assert lock['fixed']['draws'] == 2000 and lock['joint']['draws'] == 10_000
    rng = np.random.default_rng(44)
    test_q = rng.dirichlet(np.ones(5), size=(12, 400))
    h = rng.multinomial(3, np.full(5, .2), size=400) / 3
    result = s.score(lock, test_q, h)
    for contrast, row in result['primary'].items():
        assert row['rps'] == result['conditional']['paired'][contrast]['rps']
    for key in ('fixed_draw_descriptive', 'joint_stability'):
        for row in result[key]['paired'].values():
            assert sum(row['rps_fraction'].values()) == pytest.approx(1.)
        for rule in s.RULES:
            assert sum(result[key]['choices'][rule]['counts_by_model']) == result[key]['draws']
    assert s.a.canonical(result)
