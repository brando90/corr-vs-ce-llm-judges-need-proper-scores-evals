"""Deterministic synthetic checks for Experiment 148. Never open the research data."""

import importlib.util
import io
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.stats import pearsonr, spearmanr
from sklearn.exceptions import ConvergenceWarning

spec = importlib.util.spec_from_file_location("analysis148", Path(__file__).with_name("analyze.py"))
a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)
ATOL = 1e-12


def close(actual, expected):
    np.testing.assert_allclose(actual, expected, atol=ATOL, rtol=0)


@pytest.mark.parametrize("field,values", [
    ("votes", [0, 1]), ("votes", [0, -1, 2]), ("votes", [True, 1, 0]),
    ("logits", [0, 0, float("nan")]), ("logits", [0, 1, float("inf")]),
    ("logits", [0, 1, "2"]), ("logits", [0, 1, 1e100]),
])
def test_reject_invalid_row(monkeypatch, field, values):
    text = json.dumps(dict(task_id="a", split="train", group_id="g", **{field: values}))
    monkeypatch.setattr(Path, "open", lambda *args, **kwargs: io.StringIO(text))
    with pytest.raises(ValueError, match="invalid"):
        a.read_rows("fixture", field)


def test_reject_duplicate(monkeypatch):
    row = json.dumps(dict(task_id="a", logits=[1., 2., 3.])) + "\n"
    monkeypatch.setattr(Path, "open", lambda *args, **kwargs: io.StringIO(row * 2))
    with pytest.raises(ValueError, match="duplicate"):
        a.read_rows("fixture", "logits")


def test_join_and_split_checks(monkeypatch):
    monkeypatch.setattr(a, "ARTICLES", {"train": 1, "validation": 1, "test": 1})
    groups = sorted(["alpha", "beta"], key=lambda s: a.sha256(("148split|" + s).encode()).digest())
    labels, forecasts = {}, {}
    for split, group in zip(a.ARTICLES, ["gamma"] + groups):
        for i in reversed(range(5)):
            k = f"{split}-{i}"
            labels[k] = dict(group_id=group, split=split, votes=[i % 3, 0, 1])
            forecasts[k] = dict(logits=[0, i, 1])
    monkeypatch.setattr(a, "read_rows", lambda p, f: labels if f == "votes" else forecasts)
    votes, z = a.load_inputs("labels", "forecasts")
    close(z[:, 2, 1], list(range(5)) * 3)
    close(votes[:, 0], z[:, 2, 1] % 3)
    forecasts.pop("test-0")
    with pytest.raises(ValueError, match="missing"):
        a.load_inputs("labels", "forecasts")
    for r in labels.values():
        if r["split"] == "train":
            r["group_id"] = groups[0]
    with pytest.raises(ValueError, match="crosses"):
        a.load_inputs("labels", "forecasts")
    for r in labels.values():
        r["group_id"] = dict(train="gamma", validation=groups[1], test=groups[0])[r["split"]]
    with pytest.raises(ValueError, match="locked hash split"):
        a.load_inputs("labels", "forecasts")


def test_calibration_uses_only_training_features_and_handles_absent_class():
    rng = np.random.default_rng(178)
    scores = rng.normal(size=(50, 3))
    scores[:, 0] = scores[:, 1]
    train = rng.integers(2, size=(30, 3))
    first = a.calibrate(scores, train)
    scores[31:] *= 100
    second = a.calibrate(scores, train)
    close(first[:31], second[:31])
    close(first.sum(axis=1), np.ones(50))
    assert (first[:, 2] > 0).all()


def test_nonconvergence_stops(monkeypatch):
    def fail(*args):
        a.warnings.warn("fixture", ConvergenceWarning)
    monkeypatch.setattr(a.LogisticRegression, "fit", fail)
    with pytest.raises(ConvergenceWarning):
        a.calibrate(np.zeros((3, 3)), np.zeros((2, 3), dtype=int))


def test_losses_and_cluster_aggregation():
    q = np.tile([[[.25, .5, .25], [1., 0., 0.]]], (10, 1, 1))
    close(a.loss_table(q)[0], [[.3125, 0.], [.0625, .5], [.3125, 1.]])
    votes = np.repeat([[0, 1, 2], [1, 1, 1]], 5, axis=0)
    close(a.article_risks(q, votes), [[.6875 / 3, .5], [.0625, .5]])
    stats = a.split_stats(votes, np.array([1., 0., 0.]))
    assert stats["agreeing_pairs"] == 15 and stats["pairs"] == 30
    binary = a.rounded(a.binary_control(q, votes))
    assert binary["failures"] == 0 and binary["tolerance"] == 1e-12
    assert a.rounded(1.1e-16) == 1.1e-16
    q[0, 0, 1] = .3
    assert a.binary_control(q, votes)["failures"] == 3


def test_shared_panel_rng_and_independent_scalar_selector():
    rng = np.random.default_rng(400)
    votes = rng.integers(3, size=(50, 3))
    q = rng.dirichlet([1, 1, 1], size=(50, 5))
    mu = q[:, :, 1] + 2 * q[:, :, 2]
    items, grades = a.draw_panels(np.random.default_rng(14801), votes, np.arange(10), 20)
    check = np.random.default_rng(14801)
    ix = check.integers(5, size=(20, 10)) + 5 * np.arange(10)
    close(items, ix)
    close(grades, votes[ix, check.integers(3, size=(20, 10))])
    picks, _ = a.select(mu, a.loss_table(q), items, grades)
    for k, (rows, y) in enumerate(zip(items, grades)):
        x, p = mu[rows], q[rows]
        losses = ((p[:, :, 0] - (y[:, None] == 0)) ** 2
                  + (p[:, :, 2] - (y[:, None] == 2)) ** 2) / 2
        expected = [
            np.argmin(losses.mean(axis=0)),
            np.argmin(((x - y[:, None]) ** 2).mean(axis=0)),
            np.argmax([spearmanr(z, y).statistic for z in x.T]),
            np.argmax([pearsonr(z, y).statistic for z in x.T]),
        ]
        close(picks[k], expected)


def test_ties_and_undefined_correlations():
    q = np.tile([[[.5, 0., .5], [0., 1., 0.], [0., 1., 0.]]], (10, 1, 1))
    picks, miss = a.select(a.mean_grade(q), a.loss_table(q), np.arange(10)[None, :],
                           np.ones((1, 10), dtype=int))
    close(picks, [[1, 0, 0, 0]])
    assert miss["spearman"]["all_undefined_panels"] == 1
    assert miss["pearson"]["all_undefined_panels"] == 1
    y = np.arange(10)[None, :]
    x = np.stack([np.full_like(y, .1, dtype=float), -y], axis=1)
    r = a.correlations(x, y)
    assert np.isneginf(r[0, 0]) and r.argmax() == 1


def test_policy_averages_losses_and_joint_resampling_replays():
    risks = np.array([[.1, .4, .3], [.5, .7, .4]])
    picks = np.array([[0, 1], [1, 1]])
    close(a.policy_risks(picks, risks), [[.25, .4, .3], [.6, .7, .4]])
    rng = np.random.default_rng(505)
    q = rng.dirichlet([1., 1., 1.], size=(25, 2))
    votes = rng.integers(3, size=(25, 3))
    means, losses = a.mean_grade(q), a.loss_table(q)
    actual = a.joint_bootstrap(means, losses, votes, risks, reps=33)
    check = np.random.default_rng(14803)
    for r in actual:
        val, test = check.integers(5, size=5), check.integers(2, size=2)
        items, grades = a.draw_panels(check, votes, val, 32)
        selections, _ = a.select(means, losses, items, grades)
        test_risk = risks[test].mean(axis=0)
        close(r, np.r_[test_risk[selections].mean(axis=0), test_risk[-1]])


def test_holm_two_sided_centering_and_decision():
    close(a.holm([.05, .02, .03, .4]), [.1, .08, .09, .4])
    point = np.array([.5, .8, .3, .5, .6])
    draws = np.tile(point, (100, 1))
    draws[0, 4] = .45
    rows = a.compare(point, draws, draws)
    assert rows["mse"]["verdict"] == "gain"
    assert rows["spearman"]["verdict"] == "loss"
    assert rows["pearson"]["verdict"] == "unresolved"
    assert rows["pearson"]["p_raw"] == 1.
    close(rows["constant"]["p_raw"], 2 / 101)
    close(rows["mse"]["skill_points_ci95"], [50., 50.])
    assert "p_raw" not in a.compare(point, draws)["mse"]
