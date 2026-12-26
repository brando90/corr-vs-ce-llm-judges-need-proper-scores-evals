"""Deterministic protocol and parity checks for Experiment 132A."""
import importlib.util
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

spec = importlib.util.spec_from_file_location("run_a", Path(__file__).with_name("run_a.py"))
a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)


def test_source_clusters_and_coverage():
    c, p, groups, meta = a.load_data()
    assert c.shape == (3024, 4) and p.shape == (3024, 7, 4)
    assert len(meta["input_sha256"]) == 9
    assert len(np.unique(groups)) == 1031
    assert sum(c.sum(1) == 10) == 38 and c.sum() == 15310
    assert np.allclose(p.sum(axis=-1), 1, rtol=0, atol=1e-12)
    size = np.bincount(groups)
    ordered = np.argsort(groups, kind="stable")
    v, t, edits, distinct = a.partition(np.random.default_rng(19), groups, size,
                                        ordered, size.cumsum()-size, 50, 100)
    assert not np.any(v*t)
    assert ((v+t).sum(axis=1) == 1031).all()
    for i in range(50):
        for rows in (edits[i], distinct[i]):
            assert len(set(rows)) == 100
            assert (v[i, groups[rows]] > 0).all()
            assert not t[i, groups[rows]].any()
        assert len(set(groups[distinct[i]])) == 100


def test_batched_correlations_and_ties():
    rng = np.random.default_rng(313)
    x = rng.integers(0, 5, size=(8, 30, 4))
    y = rng.integers(0, 4, size=(8, 30))
    for ranks in (False, True):
        actual = a.corr(x, y, ranks)
        for i in range(len(y)):
            for j in range(4):
                z = x[i, :, j]
                expected = spearmanr(z, y[i]).statistic if ranks else np.corrcoef(z, y[i])[0, 1]
                assert abs(actual[i, j] - expected) < 1e-12
    assert np.isneginf(a.corr(x, y*0)).all()
    winners, ties, undefined = a.pick(np.array([[[1., 1.-5e-13, 0.], [-np.inf]*3]]), rng)
    assert winners[0, 0] in (0, 1) and ties.tolist() == [1, 1]
    assert undefined.tolist() == [0, 1]


def test_single_split_matches_direct_vote_expansion():
    # Multiplicities, unequal group sizes and vote counts all affect the calculation.
    rng = np.random.default_rng(45)
    group = np.repeat(np.arange(120), rng.integers(1, 5, size=120))
    c = rng.integers(1, 6, size=(len(group), 4))
    p = a.floor(rng.dirichlet(np.ones(4), size=(len(group), 7)))
    report = a.run(c, p, group, draws=1, splits=1, n=25)
    rng = np.random.default_rng([a.SEED, 0])
    size = np.bincount(group)
    v, t, edits, distinct = a.partition(rng, group, size, np.argsort(group, kind="stable"),
                                        size.cumsum()-size, 1, 25)
    pool = np.repeat(np.arange(len(group)), v[0, group])
    test = np.repeat(np.arange(len(group)), t[0, group])
    base = a.floor(c[pool].sum(axis=0) / c[pool].sum())
    labels = np.arange(4)
    def point(q, vote):
        return np.mean((q.cumsum()[:-1] - (labels[:-1] >= vote))**2)
    def held_out(forecasts):
        return np.mean([np.mean([point(forecasts[i], y) for y in np.repeat(labels, c[i])])
                        for i in test])
    ref = held_out(np.broadcast_to(base, (len(c), 4)))
    for arm, rows in zip(a.ARMS, (edits[0], distinct[0])):
        u = rng.random(len(rows))
        votes = [np.searchsorted(c[i].cumsum()/c[i].sum(), z, side="right") for i,z in zip(rows,u)]
        scores = [np.mean([point(p[i, j], y) for i, y in zip(rows, votes)]) for j in range(7)]
        mu = p[rows] @ labels
        chosen = [np.argmin(scores), np.argmax([spearmanr(m, votes).statistic for m in mu.T]),
                  np.argmax([np.corrcoef(m, votes)[0, 1] for m in mu.T])]
        rng.random((1, 3, 7))  # Match the tie-breaking stream in a.pick.
        raw = [held_out(p[:, j]) for j in chosen]
        assert abs(report[arm]["risks"]["base"]["mean"] - ref) < 1e-12
        const = a.floor(np.bincount(votes, minlength=4) / len(votes))
        equal = held_out(np.broadcast_to(const, (len(c), 4)))
        matched = report[arm]["matched_budget"]
        assert abs(matched["constant"]["mean"] - equal) < 1e-12
        assert abs(matched["proper_minus_constant"]["mean"] - (raw[0]-equal)) < 1e-12
        assert matched["constant_lower"] == int(equal < raw[0])
        for method, risk in zip(a.POLICIES, raw):
            assert abs(report[arm]["risks"][method]["mean"] - risk) < 1e-12
            if method != "proper":
                gain = report[arm]["contrasts"][method]["mean"]
                assert abs(gain - 100*(risk-raw[0])/ref) < 1e-10


def test_inclusive_tails():
    assert a.summarize(np.ones(1000), True)["p_raw"] == 2/1001
    assert a.summarize(np.array([-1., 0., 1., 2., 3., 4.]), True)["p_raw"] == 6/7
    assert a.summarize(np.zeros(5), True)["p_raw"] == 1.
