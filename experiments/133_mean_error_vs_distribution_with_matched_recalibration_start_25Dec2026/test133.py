"""Deterministic controls and independent scalar replays for Experiment 133."""
import json
import math

import run133 as r
import numpy as np
import pytest


def scalar(q, y, grid):
    """Reconstruct category probabilities and enumerate cutpoints for one vote."""
    a, shift = r.GRID[grid]
    forecast = [1/(1+math.exp(-shift)*((1-f)/f)**a) for f in np.cumsum(q)[:-1]]
    pmf = np.diff([0, *forecast, 1])
    mu = sum(i * p for i, p in enumerate(pmf))
    score = sum((p-(y <= i))**2 for i, p in enumerate(forecast)) / len(forecast)
    return (mu-y)**2, score


@pytest.mark.parametrize("n", [112, 117])
def test_replay_five_fold_selection(n):
    q, c, blocks, judges, _, _ = r.load(n)
    val = np.random.default_rng(r.SEED).permutation(np.unique(blocks))[:len(np.unique(blocks))//2]
    keep = np.isin(blocks, val)
    q, c, blocks = q[keep], c[keep], blocks[keep]
    ix, y, prio, fold = r.draw(c, blocks, len(judges), np.random.default_rng(101), 1)
    assert np.all(c[ix, y] > 0) and len(set(ix[0])) == 100
    assert len(set(zip(blocks[ix[0]], fold[0]))) == len(set(blocks[ix[0]]))
    chosen, fitted, refs, _, _ = r.validation(q, c, blocks, np.random.default_rng(101), repeats=1)
    votes = np.eye(q.shape[2])[y[0]]
    np.testing.assert_allclose(refs[0], votes.mean(0)*(1-q.shape[2]*1e-6)+1e-6)
    # Independent loops over each judge, vote and grid option. Each fold contributes
    # by item count rather than with equal weight for unequal folds.
    raw, cal = [], []
    for j in range(len(judges)):
        losses = np.array([[scalar(q[i, j], int(label), g) for g in range(9)]
                           for i, label in zip(ix[0], y[0])])
        assert fitted[0, j] == np.argmin(losses[..., 1].mean(0))
        raw.append(losses[:, 0].mean(0))
        held = []
        for f in range(5):
            tr = fold[0] != f
            g = np.argmin(losses[tr, :, 1].mean(0))
            held.extend(losses[~tr, g])
        cal.append(np.mean(held, axis=0))
    assert prio.shape == (1, len(judges))
    np.testing.assert_array_equal(chosen[:, 0], np.argmin(np.array([raw, cal]), axis=1))


@pytest.mark.parametrize("n", [112, 117])
def test_direct_test_votes_and_marginal(n):
    q, c, block, _, _, missing = r.load(n)
    assert missing.sum() == (12 if n == 117 else 0)
    if n == 117:
        np.testing.assert_allclose(q[missing], 1/7)
    refs = r.smooth(c[:2].astype(float))
    risks, base = r.heldout_risk(q, c, block, refs)
    k = q.shape[-1]
    # Direct vote averages for one judge/calibration and both marginal draws.
    for b, label in enumerate(np.unique(block)):
        values, ref = [], []
        for i in np.flatnonzero(block == label):
            votes = np.repeat(np.arange(k), c[i])
            values.append(np.mean([scalar(q[i, 1], int(y), 2) for y in votes], axis=0))
            ref.append(np.mean([scalar(p, int(y), 0)[1] for p in refs for y in votes]))
        np.testing.assert_allclose(risks[b, 1, 2, :2], np.mean(values, axis=0)/[(k-1)**2, 1], atol=1e-13)
        np.testing.assert_allclose(base[b], np.mean(ref), atol=1e-13)


def test_shared_priorities_grid_ties_and_risk_boundaries():
    # Both selectors must pick the same co-winner when the eligible sets agree.
    loss = np.ones((1, 100, 3, 9, 2))
    loss[:, :, 1] += 1e-13
    loss[:, :, 2] += 1e-10
    raw, cal, fitted, ties = r.fit(loss, np.array([[.2, .5, .9]]), np.arange(100)[None] % 5)
    for choice, count in (raw, cal):
        assert choice.tolist() == [[1, 1]] and count.tolist() == [1, 1]
    assert not fitted.any() and ties == (3, 15)
    test = r.by_vote(np.array([[[[1., 1.]]]]))
    assert test[0, 0, 0, 0, 1] == 0 and test[0, 2, 0, 0, 1] == 1


def test_paired_bootstrap_and_holm():
    weights = np.array([[0, 2], [1, 1], [2, 0]])
    x = r.paired(np.array([0., .1]), np.array([.2, .4]), weights)
    np.testing.assert_allclose(x["ci95_sp"], np.percentile([25, 100/6, 0], [2.5, 97.5]))
    assert x["p_unadjusted"] == 1.
    np.testing.assert_allclose(r.holm([.04, .02, .01, .021]), [.06, .06, .04, .06])


def test_result_integrity():
    d = json.loads((r.HERE / "results133.json").read_text())
    cells = []
    for n, name in [(112, "helpsteer2"), (117, "helpsteer3")]:
        a = d[name]
        _, counts, blocks, judges, hashes, _ = r.load(n)
        assert hashes == a["sha256"] and judges == a["judges"]
        val, test = np.split(np.random.default_rng(r.SEED).permutation(np.unique(blocks)), 2)
        assert a["validation_blocks"] == sorted(val) and a["test_blocks"] == sorted(test)
        assert a["test_votes"] == counts[np.isin(blocks, test)].sum()
        assert all(sum(row) == r.DRAWS for row in a["refit_grid_counts_by_judge"])
        for mode in r.MODES:
            cell = a[mode]
            cells.append(cell)
            assert all(sum(cell[s]["selection_counts"]) == r.DRAWS for s in r.SELECTORS)
            assert 0 <= cell["agreement_count"] <= r.DRAWS
            mse, proper = [cell[s] for s in r.SELECTORS]
            np.testing.assert_allclose(cell["gain_sp"], 100*(mse["risk"]-proper["risk"])/a["reference_risk"],
                                       atol=1e-11)
            np.testing.assert_allclose(mse["normalized_vote_mse"] - proper["normalized_vote_mse"],
                                       mse["normalized_item_mean_mse"] - proper["normalized_item_mean_mse"],
                                       atol=1e-12)
    np.testing.assert_allclose(r.holm([x["p_unadjusted"] for x in cells]), [x["p_holm"] for x in cells])
    assert d["consistent_advantage"] == all(x["p_holm"] < .05 and x["gain_sp"] > 0 for x in cells)
