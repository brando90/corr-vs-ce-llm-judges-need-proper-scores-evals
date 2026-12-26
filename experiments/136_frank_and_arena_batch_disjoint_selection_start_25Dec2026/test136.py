"""Independent scalar scoring and audit checks on the public inputs."""
import json
import os
from pathlib import Path

import pytest
import run136 as m
import numpy as np
from scipy.stats import pearsonr, spearmanr

RESULT = json.loads((m.HERE/"results136.json").read_text())


def test_inventory():
    for n, items, groups, batches, linked, records, logged in (
            (112, 480, 240, 20, 20, 2832, 0), (113, 594, 198, 33, 1, 3546, 0),
            (114, 540, 540, 30, 30, 2519, 2519), (117, 480, 480, 80, 80, 2868, 2868)):
        audit, tasks, block, source = m.inventory(n)
        assert (len(tasks), len(set(source)), len(set(block)), audit["components"],
                audit["records"], audit["logged_batch_ids"]) == (items, groups, batches, linked, records, logged)
        assert json.loads(json.dumps(audit)) == RESULT["inventory"][str(n)]
        if n == 113:
            for s in range(3):
                mask = [t["stratum"] == s for t in tasks]
                assert len(set(block[mask])) == 11
                assert set(source[mask]) == set(source)


def loss(prob, vote):
    return sum((sum(prob[:i+1])-float(vote <= i))**2 for i in range(len(prob)-1))/(len(prob)-1)


@pytest.mark.parametrize("n", [113, 114])
def test_scalar(n):
    _, tasks, block, groups = m.inventory(n)
    if n == 113:
        q, c, _, names, _, _ = m.r.inputs(113, Path(os.environ["FRANK_RAW_DIR"]))
        keep = np.array([t["stratum"] == 2 for t in tasks])
        q, c, block, groups = (x[keep] for x in (q, c, block, groups))
        report = RESULT["frank"]["2"]
    else:
        q, c, names, _, _ = m.arena(tasks, Path(os.environ["ARENA_RAW_DIR"]))
        report = RESULT["arena"]
    val = np.concatenate([np.flatnonzero(block == b) for b in report["validation_batches"]])
    test = np.array([np.flatnonzero(block == b) for b in report["test_batches"]])
    assert set(groups[val]).isdisjoint(groups[test.ravel()]) and len(val)+test.size == len(q)
    rng = np.random.default_rng(np.random.SeedSequence([m.SEED, n, 2 if n == 113 else 0]).spawn(3)[1])
    chosen, ref, ties, fallback, items, y, priority = m.choices(q, c, val, rng)
    assert all(len(set(row)) == 100 for row in items) and np.all(c[items, y] > 0)
    assert [np.bincount(x, minlength=len(names)).tolist() for x in chosen.T] == report["selection_counts"]
    for d in (0, 573, 1999):
        scores = []
        for j in range(len(names)):
            p = q[items[d], j]
            mu = [sum(i*v for i, v in enumerate(row)) for row in p]
            scores.append([-np.mean([loss(row, vote) for row, vote in zip(p, y[d])]),
                           spearmanr(mu, y[d]).statistic, pearsonr(mu, y[d]).statistic])
        for k, values in enumerate(np.array(scores).T):
            winners = np.flatnonzero(values >= max(values)-1e-12)
            assert chosen[d, k] == max(winners, key=lambda j: priority[d, j])
        probs = [q[:, j] for j in chosen[d]] + [np.tile(ref[d], (len(q), 1))]
        direct = [[np.mean([loss(p[i], v) for i in group for v, count in enumerate(c[i])
                            for _ in range(count)]) for p in probs] for group in test]
        np.testing.assert_allclose(m.test_losses(q, c, test, chosen[d:d+1], ref[d:d+1]),
                                   direct, rtol=0, atol=1e-12)
    risks = m.test_losses(q, c, test, chosen, ref).mean(0)
    for i, method in enumerate(m.METHODS):
        assert risks[i] == pytest.approx(report["losses"][method]["estimate"], abs=1e-12)
        if i in (1, 2):
            assert report["gain"][method]["estimate"] == pytest.approx(100*(risks[i]-risks[0])/risks[-1])


def test_holm():
    for panels in (RESULT["frank"].values(), [RESULT["arena"]]):
        tests = sorted([g for panel in panels for g in panel["gain"].values()], key=lambda g: g["p"])
        high = 0
        for i, test in enumerate(tests):
            high = max(high, min(1, (len(tests)-i)*test["p"]))
            assert high == test["p_holm"] and test["positive"] == (high < .05 and test["estimate"] > 0)
