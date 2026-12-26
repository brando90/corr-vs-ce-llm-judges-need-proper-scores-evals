"""Without-replacement controls, independent single-allocation scoring and report checks."""
import json
import os
from pathlib import Path

import run135 as e
import numpy as np
import pytest
from scipy.stats import spearmanr

r = e.r
RAW = Path(os.environ.get("FRANK_RAW_DIR", "."))


def test_second_vote_without_replacement():
    # A compulsory other category, a repeated grade, then one each of two remaining grades.
    counts = np.array([[1, 1, 0], [0, 2, 0], [1, 1, 1]])
    observed = np.array([1, 1, 1])
    second = e.second_vote(np.tile(counts, (2000, 1, 1)), np.tile(observed, (2000, 1)),
                           np.random.default_rng(1))
    assert np.all(second[:, 0] == 0) and np.all(second[:, 1] == 1)
    assert set(second[:, 2]) == {0, 2}
    assert abs(np.mean(second[:, 2] == 0) - .5) < .04


def score(p, y):
    return sum((sum(p[:j+1])-int(y <= j))**2 for j in range(len(p)-1))/(len(p)-1)


@pytest.mark.parametrize("n", [112, 117, 113])
def test_scalar_replay(n):
    if n == 113 and not (RAW/"benchmark_data.json").exists():
        pytest.skip("Supply FRANK_RAW_DIR to run the FRANK scalar replay")
    _, take, cut = r.PANELS[n]
    q, c, groups, judges, _, _ = r.inputs(n, RAW)
    rows = np.stack([np.flatnonzero(groups == g) for g in np.unique(groups)])
    table, mu, risk, hist = r.metrics(q, c, rows, cut)
    prepared = table[..., 0], mu, risk[:, :, 0, 0], hist
    # Include nonuniform test multiplicities to check weighting and shared test support.
    w = np.ones((1, len(rows)), dtype=int)
    w[:, ::3] = 2
    loss, base, ids, _, _, equal = e.evaluate(c, rows, take, prepared, w,
                                             np.random.default_rng(41), np.random.default_rng(45))
    rng = np.random.default_rng(41)
    items, reserved, test = r.allocate(w, rows, take, rng)
    a = items[0]
    assert len(set(a)) == 100
    assert not set(groups[a]) & set(groups[reserved[0]])
    assert not set(groups[a]) & set(groups[rows[test[0] > 0].ravel()])
    votes = [list(np.repeat(np.arange(len(row)), row)) for row in c[a]]
    rank = rng.integers(c[a].sum(1))
    first = np.array([v.pop(int(i)) for v, i in zip(votes, rank)])
    second_rank = np.random.default_rng(45).integers(c[a[:50]].sum(1)-1)
    second = np.array([v[int(i)] for v, i in zip(votes[:50], second_rank)])
    assert equal == np.sum(second == first[:50])
    rng.integers(c[reserved].sum(-1))
    priority = rng.random(len(judges))

    def heldout(pred):
        by_item = []
        for i, group in enumerate(rows):
            if test[0, i] > 0:
                errors = [np.mean([score(pred[t], y) for y in np.repeat(np.arange(q.shape[-1]), c[t])])
                          for t in group]
                by_item.append(test[0, i]*np.mean(errors))
        return sum(by_item)

    marginal = np.bincount(first, minlength=q.shape[-1])/100
    ref = marginal*(1-q.shape[-1]*1e-6)+1e-6
    np.testing.assert_allclose(base, heldout(np.tile(ref, (len(c), 1))), atol=1e-12)
    for plan, ys in enumerate([first[:, None], np.stack([first[:50], second], axis=1)]):
        chosen = a[:len(ys)]
        target = ys.mean(1)
        means = q[chosen] @ np.arange(q.shape[-1])
        scores = np.array([[-np.mean([score(q[i, j], y) for i, votes in zip(chosen, ys) for y in votes]),
                            spearmanr(values, target).statistic, np.corrcoef(values, target)[0, 1]]
                           for j, values in enumerate(means.T)])
        for m, x in enumerate(scores.T):
            j = np.where(x >= x.max()-1e-12, priority, -1).argmax()
            assert ids[0, plan, m] == j
            np.testing.assert_allclose(loss[0, plan, m], heldout(q[:, j]), atol=1e-12)


def test_decomposition_and_control_hashes():
    saved = json.loads((e.HERE/"results135.json").read_bytes())
    prior = json.loads((e.SOURCE/"results134.json").read_bytes())
    tests = []
    for key, _, _ in r.PANELS.values():
        panel = saved[key]
        assert sum(panel["rating_histogram"].values()) == prior[key]["items"]
        assert min(map(int, panel["rating_histogram"])) >= 2
        assert panel["input_sha256"] == prior[key]["input_sha256"]
        for method in e.NAMES:
            assert all(sum(panel[plan][method]["selection_counts"]) == 2000 for plan in e.PLANS)
            old = prior[key]["original"][method]["risk"]
            np.testing.assert_allclose(panel["100x1"][method]["risk"]["estimate"], old["estimate"],
                                       atol=1e-12, rtol=0)
        for method in ("spearman", "pearson"):
            cross = panel["cross_budget"][method]
            tests.append(cross)
            for label, other in (("100x1", method), ("50x2", "proper")):
                direct = panel[label][method]["minus_proper"]["estimate"]
                allocation = panel["allocation_50x2_minus_100x1"][other]["estimate"]
                np.testing.assert_allclose(cross["estimate"], direct+allocation, atol=1e-12)
            direct = 100*(panel["50x2"][method]["risk"]["estimate"] -
                          panel["100x1"]["proper"]["risk"]["estimate"])/panel["reference_risk"]["estimate"]
            np.testing.assert_allclose(cross["estimate"], direct, atol=1e-12)
    assert len(tests) == 6
    np.testing.assert_allclose(r.previous.holm([v["p_unadjusted"] for v in tests]),
                               [v["p_holm"] for v in tests])
