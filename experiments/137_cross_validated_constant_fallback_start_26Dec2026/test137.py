"""Independent scalar and exact finite-array checks of the deployment analysis."""
import json
import math
import os
from pathlib import Path

import run137 as m
import numpy as np
import pytest
from scipy.stats import pearsonr, spearmanr

RESULT = json.loads((m.HERE/"results137.json").read_text())


def scalar_cdf(q, grid):
    a, b = m.cv.GRID[grid]
    return np.array([1/(1+math.exp(-a*math.log(t/(1-t))-b)) for t in np.cumsum(q)[:-1]])


def risk(f, y):
    return sum((v-float(y <= k))**2 for k, v in enumerate(f))/len(f)


def marginal(y, k):
    counts = np.bincount(y, minlength=k)
    return np.cumsum(counts/len(y)*(1-k*1e-6)+1e-6)[:-1]


@pytest.mark.parametrize("n", list(m.PANELS))
def test_scalar_selection_and_deployment(n):
    name, cut = m.PANELS[n]
    raw = Path(os.environ.get("FRANK_RAW_DIR", "."))
    q, c, groups, names, missing = m.load(n, raw)
    report = RESULT["panels"][name]
    split, seed, boot = np.random.SeedSequence([m.SEED, n]).spawn(3)
    labels = np.random.default_rng(split).permutation(np.unique(groups))
    val = np.isin(groups, labels[:len(labels)//2])
    test = ~val
    assert not set(groups[val]).intersection(groups[test])
    assert report["test_items"] == test.sum() and report["test_votes"] == c[test].sum()
    assert report["missing"] == missing.sum(0).tolist()
    assert report["inputs_sha256"]["validation_mask"] == m.cv.sha(val.tolist())
    ix, y, priority, fold = m.cv.draw(c[val], groups[val], len(names), np.random.default_rng(seed), 1)
    items, votes, folds = ix[0], y[0], fold[0]
    assert len(set(items)) == 100 and np.all(c[val][items, votes] > 0)
    assert len(set(zip(groups[val][items], folds))) == len(set(groups[val][items]))
    data = m.validate(q[val], c[val], groups[val], np.random.default_rng(seed), draws=1)
    selected, keep, refit, ref, _ = data
    summary = m.evaluate(q[test], c[test], groups[test], cut, data, np.random.default_rng(boot), bootstrap=20)
    held = np.empty((100, len(names), q.shape[-1]-1))
    raw_f = np.cumsum(q[val][items], axis=-1)[..., :-1]
    constant = np.zeros_like(held[:, 0])
    for j in range(len(names)):
        all_cdfs = np.array([[scalar_cdf(row, k) for k in range(9)] for row in q[val][items, j]])
        loss = np.array([[risk(f, y) for f in choices] for choices, y in zip(all_cdfs, votes)])
        assert refit[0, j] == loss.mean(0).argmin()
        for i in range(5):
            mask = folds == i
            best = loss[~mask].mean(0).argmin()
            held[mask, j] = all_cdfs[mask, best]
            constant[mask] = marginal(votes[~mask], q.shape[-1])
    np.testing.assert_allclose(ref[0].cumsum()[:-1], marginal(votes, q.shape[-1]), atol=1e-14)
    baseline = np.mean([risk(f, y) for f, y in zip(constant, votes)])
    for mode, f in enumerate((raw_f, held)):
        scores = []
        for j in range(len(names)):
            mu = [sum(1-v for v in row) for row in f[:, j]]
            scores.append([-np.mean([risk(row, y) for row, y in zip(f[:, j], votes)]),
                           -np.mean((votes-mu)**2), spearmanr(mu, votes).statistic, pearsonr(mu, votes).statistic])
        for k, col in enumerate(np.array(scores).T):
            winner = max(np.flatnonzero(col >= max(col)-1e-12), key=lambda j: priority[0, j])
            assert winner == selected[0, mode, k]
            assert keep[0, mode, k] == (-scores[winner][0] < baseline-1e-12)
    j = selected[0, 1, 0]
    chosen = [scalar_cdf(row, refit[0, j]) for row in q[test, j]]
    const = [marginal(votes, q.shape[-1])]*test.sum()
    for key, forecasts in (("constant", const), ("calibrated_proper", chosen),
                           (m.TARGET, chosen if keep[0, 1, 0] else const)):
        direct = [np.average([risk(f, y) for y in range(len(hist))], weights=hist)
                  for f, hist in zip(forecasts, c[test])]
        s = summary["policies"][key]
        assert s["loss"]["estimate"] == pytest.approx(np.mean(direct), abs=1e-12)
        pred = np.mean([1-f[cut-1] for f in forecasts])
        human = np.mean([sum(h[cut:])/sum(h) for h in c[test]])
        assert s["pass_error_pp"] == pytest.approx(100*abs(pred-human), abs=1e-11)


def test_same_group_votes_do_not_fit_their_own_forecasts():
    rng = np.random.default_rng(56)
    folds = np.repeat(np.arange(5), 20)[None, :]
    f = m.cv.grid_cdf(rng.dirichlet(np.ones(4), size=(1, 100, 3)))
    labels = rng.integers(4, size=(1, 100))
    old = m.fold_scores(f, labels, folds)
    labels[:, :20] = (labels[:, :20]+2) % 4
    new = m.fold_scores(f, labels, folds)
    for k in (0, 1):
        np.testing.assert_array_equal(old[k][:, :20], new[k][:, :20])


def test_tie_falls_back_and_undefined_correlation_uses_priorities():
    votes = np.zeros((1, 4), int)
    f = np.full((1, 4, 2, 1), .5)
    chosen, keep, ties, undefined = m.select(f, votes, np.array([[.1, .8]]), f[:, :, 0])
    assert (chosen == 1).all() and not keep.any()
    assert ties.tolist() == [[True, True, False, False]]
    assert undefined.tolist() == [[False, False, True, True]]


def test_auc_fractional_and_tied():
    x = np.array([.3, .8, .3, .9])
    h = np.array([.1, .4, .7, .9])
    total = sum(h[i]*(1-h[j])*(1 if a > b else .5 if a == b else 0)
                for i, a in enumerate(x) for j, b in enumerate(x))
    assert m.auc(x, h) == pytest.approx(total/(h.sum()*(1-h).sum()))
    assert m.auc(x*0, h) == pytest.approx(.5)
    assert math.isnan(m.auc(x, h*0))


def test_group_resampling_preserves_unequal_sizes_and_multiplicity():
    groups = np.array([4, 4, 7, 9, 9, 9, 9])
    x = np.arange(len(groups))
    inv, sizes, weights = m.group_weights(groups, np.random.default_rng(50), draws=30)
    average = m.average_groups(x[:, None], inv, sizes)
    actual = (weights @ average).ravel()
    expected = [x.mean()]
    for multiplicity in np.random.default_rng(50).multinomial(3, [1/3]*3, size=30):
        expected.append(np.repeat(x, multiplicity[inv]).mean())
    np.testing.assert_allclose(actual, expected, rtol=0, atol=1e-14)


def test_recorded_skill_counts_and_holm():
    primary = []
    for panel in RESULT["panels"].values():
        policies = panel["policies"]
        reference = policies["constant"]["loss"]["estimate"]
        for method, row in policies.items():
            assert row["skill_sp"]["estimate"] == pytest.approx(100*(1-row["loss"]["estimate"]/reference))
            assert row["deployed"]+row["fallback"] == 2000
            if method != "constant":
                assert sum(row["selected_by_judge"]) == 2000
                assert sum(row["deployed_by_judge"]) == sum(row["deployed_by_map"]) == row["deployed"]
                assert row["rejected_better_than_constant"] <= row["fallback"]
                assert row["deployed_worse_than_constant"] <= row["deployed"]
                assert row["switching_from_proper_helps"]+row["switching_from_proper_harms"] <= row["action_differs_from_proper"]
        for name in m.PRIMARY:
            result = panel["target_gain_sp"][name]
            delta = policies[m.TARGET]["skill_sp"]["estimate"]-policies[name]["skill_sp"]["estimate"]
            assert result["estimate"] == pytest.approx(delta, abs=1e-11)
            primary.append(result)
    assert len(primary) == 20
    high = 0
    for i, row in enumerate(sorted(primary, key=lambda v: v["p"])):
        high = max(high, min(1, (20-i)*row["p"]))
        assert row["p_holm"] == high and row["positive"] == (high < .05 and row["estimate"] > 0)
