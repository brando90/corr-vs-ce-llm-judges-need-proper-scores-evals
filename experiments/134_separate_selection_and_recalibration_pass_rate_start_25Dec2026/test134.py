"""Check single allocations against scalar scores and the saved report."""
import json
import os
from pathlib import Path

import run134 as r
import numpy as np
import pytest
from scipy.stats import spearmanr

RAW = Path(os.environ.get("FRANK_RAW_DIR", "."))


def test_direction_and_annotator_rule():
    # One-hot grade 3 is a HelpSteer2 pass and a HelpSteer3 tie.
    for n, k, cut in [(112, 5, 3), (117, 7, 4), (113, 2, 1)]:
        assert r.PANELS[n][2] == cut
        one = np.eye(k)
        group = np.arange(k)[:, None]
        _, _, result, h = r.metrics(r.previous.smooth(one[:, None]), one, group, cut)
        assert np.array_equal(result[:, 0, 0, 1] > .5, np.arange(k) >= cut)
        assert np.array_equal(h[:, cut:].sum(1), np.arange(k) >= cut)
    assert r.factual_votes([{"a": ["NoE"], "b": "NoE", "c": "GramE"},
                            {"a": ["NoE", "EntE"], "b": ["NoE"]}]) == [2, 1]


def test_cluster_isolation_and_constant_fallback():
    rows = np.arange(480).reshape(20, 24)
    rng = np.random.default_rng(28)
    w, _ = r.resamples(20, 5, rng)
    a, b, t = r.allocate(w, rows, 5, rng)
    for j, (s, c, weights) in enumerate(zip(a, b, t)):
        assert len(set(s)) == len(set(c)) == 100
        g, h = set(s//24), set(c//24)
        assert g.isdisjoint(h)
        expected = w[j].copy()
        expected[list(g | h)] = 0
        np.testing.assert_allclose(weights, expected/expected.sum())
    ids, _, fallback = r.selection(np.ones((1, 10, 2)), np.ones((1, 10)),
                                   np.array([[.12, .12]]), np.array([[.2, .8]]))
    assert fallback.tolist() == [[False, False, True, True]] and ids.tolist() == [[1]*4]


def scalar_loss(cdf, votes):
    return np.mean([np.mean((cdf-(y <= np.arange(len(cdf))))**2) for y in votes])


@pytest.mark.parametrize("n", [112, 117, 113])
def test_allocation_replay(n):
    if n == 113 and not (RAW/"benchmark_data.json").exists():
        pytest.skip("Set FRANK_RAW_DIR for the public FRANK input checks")
    q, cnt, block, judges, _, _ = r.inputs(n, RAW)
    _, take, cut = r.PANELS[n]
    rows = np.stack([np.flatnonzero(block == k) for k in np.unique(block)])
    one = np.ones((1, len(rows)), dtype=int)
    obs, rate, info = r.evaluate(cnt, rows, take, cut, r.metrics(q, cnt, rows, cut), one,
                                 np.random.default_rng(17))
    rng = np.random.default_rng(17)
    a, b, w = r.allocate(one, rows, take, rng)
    x, y = r.ballot(cnt[a], rng)[0], r.ballot(cnt[b], rng)[0]
    assert np.all(cnt[a[0], x] > 0) and np.all(cnt[b[0], y] > 0)
    priority = rng.random(len(judges))
    test = rows[w[0] > 0].ravel()
    assert not set(block[a[0]]) & set(block[b[0]]) and not set(block[test]) & set(block[np.r_[a[0], b[0]]])
    cdf = np.cumsum(q, axis=-1)[..., :-1]
    mu = q[a[0]] @ np.arange(q.shape[2])
    scores = []
    for j in range(len(judges)):
        scores.append([np.mean([scalar_loss(cdf[i, j], [v]) for i, v in zip(a[0], x)]),
                       np.mean((mu[:, j]-x)**2), -spearmanr(mu[:, j], x).statistic,
                       -np.corrcoef(mu[:, j], x)[0, 1]])
    votes = [np.repeat(np.arange(q.shape[2]), cnt[i]) for i in test]
    human = np.mean([np.mean(v >= cut) for v in votes])
    np.testing.assert_allclose(rate, [100*human], atol=1e-11)
    for method, row in enumerate(np.asarray(scores).T):
        j = np.argmax(np.where(row <= row.min()+1e-12, priority, -1))
        assert info["choices"][0, method] == j
        f = cdf[:, j]
        candidates = [1/(1 + ((1-f)/f)**slope * np.exp(-shift)) for slope, shift in r.previous.GRID]
        best = np.argmin([np.mean([scalar_loss(v[i], [z]) for i, z in zip(b[0], y)]) for v in candidates])
        for mode, pred in enumerate((f, candidates[best])):
            expected = np.mean([scalar_loss(pred[i], labels) for i, labels in zip(test, votes)])
            predicted = np.mean(1-pred[test, cut-1])
            np.testing.assert_allclose(obs[0, mode, method],
                                       [expected, 100*predicted, 100*abs(predicted-human)], atol=1e-11)
    for mode, labels in enumerate((x, np.r_[x, y])):
        p = np.bincount(labels, minlength=q.shape[2])/len(labels)
        p = p*(1-q.shape[2]*1e-6)+1e-6
        baseline = np.mean([scalar_loss(p.cumsum()[:-1], v) for v in votes])
        np.testing.assert_allclose(obs[0, mode, -1, 0], baseline, atol=1e-11)


def test_saved_results():
    report = json.loads((r.HERE/"results134.json").read_text())
    p, adjusted = [], []
    for name, take, _ in r.PANELS.values():
        panel = report[name]
        assert panel["test_groups"] == panel["groups"]-2*take
        assert all(sum(c) == r.REPEATS for c in panel["selection"]["selection_counts"])
        for mode in r.MODES:
            rows = panel[mode]
            base = rows["constant"]["risk"]["estimate"]
            for method in r.METHODS[:-1]:
                item = rows[method]
                np.testing.assert_allclose(item["skill_sp"]["estimate"], 100*(1-item["risk"]["estimate"]/base))
                if method != "proper":
                    gain = item["gain_sp"]
                    np.testing.assert_allclose(gain["estimate"], rows["proper"]["skill_sp"]["estimate"]
                                               - item["skill_sp"]["estimate"], atol=1e-10)
                    if mode == "recalibrated":
                        p.append(gain["p_unadjusted"])
                        adjusted.append(gain["p_holm"])
        if name == "frank":
            for mode in r.MODES:
                assert abs(panel[mode]["mean_error"]["gain_sp"]["estimate"]) < 1e-12
    assert len(p) == 9
    np.testing.assert_allclose(adjusted, r.previous.holm(p))
