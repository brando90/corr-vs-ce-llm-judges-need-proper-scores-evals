"""Quick checks for the independent raw Exp 94 replay."""
import importlib.util
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

spec = importlib.util.spec_from_file_location("replay94", Path(__file__).with_name("replay94.py"))
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)


def test_replay_fixture():
    # A split from the original 100-vote archive, read independently of the replay.
    i, c, p = next(r.load())
    choices, gains = r.replay((i, c, p), reps=49, splits=1)
    assert choices[48, 0].tolist() == [0, 6, 5]
    np.testing.assert_allclose(gains[48, 0], [.4737576957601334, .9789397215242753],
                               rtol=0, atol=r.ATOL)


def test_tie_stream_and_independent_vote_sampling():
    exact, batch = np.random.default_rng(978), np.random.default_rng(978)
    h = exact.integers(1, 6, size=(100, 4))
    batch.integers(1, 6, size=(100, 4))
    h = h / h.sum(axis=1, keepdims=True)
    y = [exact.choice(4, p=p) for p in h]
    cdf = h.cumsum(axis=1)
    cdf /= cdf[:, -1:]
    np.testing.assert_array_equal(y, (batch.random((100, 1)) >= cdf[:, :-1]).sum(axis=1))
    for _ in range(10):
        assert r.choose(np.array([1., 1.-1e-13, 0.]), batch) == exact.choice([0, 1])
        assert r.choose(np.array([0., 0., 2.]), batch) == exact.choice([2])
    assert exact.bit_generator.state == batch.bit_generator.state


def test_selection_against_scalar_reference():
    rng = np.random.default_rng(751)
    p = rng.dirichlet(np.ones(3), size=(100, 7))
    y = rng.integers(3, size=100)
    mu = p @ np.arange(3)
    bank = r.risk(p[:, :, None, :], np.eye(3))
    sp, pe, proper = r.selectors(mu, p.argmax(axis=2), bank, y, rng)
    assert sp == np.argmax([spearmanr(col, y).statistic for col in mu.T])
    assert pe == np.argmax([np.corrcoef(col, y)[0, 1] for col in mu.T])
    direct = ((p.cumsum(axis=-1)[..., :-1] -
               (y[:, None, None] <= np.arange(2)))**2).mean(axis=(0, 2))
    assert proper == direct.argmin()


def test_holm_decision_and_family_coverage():
    p = np.array([.001, .012, .011, .4])
    m = np.ones(4)
    adj, d = r.decision(m, m+1, p)
    np.testing.assert_allclose(adj, [.004, .033, .033, .4], atol=1e-14)
    assert d == "CONFIRMED"
    assert r.decision(m, m+1, p[::-1])[1] == "INCONCLUSIVE"
    assert r.decision(-m, m+1, p)[1] == "REFUTED"
    assert r.decision(m, m*.9, np.ones(4))[1] == "REFUTED"
