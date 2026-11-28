"""Tests for Experiment 62 (run: python -m pytest experiments/62_*/tests -q). Synthetic tests are code checks of known properties, not evidence about real judges."""
from __future__ import annotations

import csv
import sys
from pathlib import Path

import numpy as np
import pytest

EXP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP / "scripts"))
import run_exp62 as X  # noqa: E402
from judge_scores import floor_probs  # noqa: E402

R = X.R
NAME = X.NAME  # chaosnli_snli


def _synthetic(n=300, r=30, per_group=3, seed=62):
    rng = np.random.default_rng(seed)
    p = rng.dirichlet([1.0, 1.0, 1.0], size=n)
    ratings = np.stack([rng.choice(3, size=r, p=pi) for pi in p])
    counts = np.stack([np.bincount(row, minlength=3) for row in ratings]).astype(float)
    P = np.zeros((n, 5, 3))
    P[:, 0, :] = floor_probs(p)
    for j, conc in zip(range(1, 5), (40.0, 15.0, 6.0, 2.5)):
        P[:, j, :] = floor_probs(np.stack([rng.dirichlet(conc * pi + 1e-3) for pi in p]))
    groups = [f"img{i // per_group}" for i in range(n)]
    return dict(index=0, K=3, counts=counts, P=P, groups=groups, ratings=ratings, ids=[f"i{i}" for i in range(n)])


@pytest.fixture
def synthetic():
    old = R._D
    R._D = {NAME: _synthetic()}
    yield
    R._D = old


def test_grouped_folds_keep_every_group_in_one_fold_and_are_balanced():
    rng = np.random.default_rng(1)
    groups = [f"g{int(k)}" for k in rng.integers(0, 40, size=100)]
    f = X.grouped_folds(groups, np.random.SeedSequence([1, 2, 3]))
    by = {}
    for g, k in zip(groups, f):
        by.setdefault(g, set()).add(int(k))
    assert all(len(s) == 1 for s in by.values())
    assert set(f.tolist()) == {0, 1, 2}
    assert X.shared_image_items(groups, f) == 0
    # distinct groups: fold sizes differ by at most one
    f2 = X.grouped_folds([f"u{i}" for i in range(25)], np.random.SeedSequence([4]))
    sizes = np.bincount(f2, minlength=3)
    assert sizes.max() - sizes.min() <= 1
    # deterministic
    assert np.array_equal(f, X.grouped_folds(groups, np.random.SeedSequence([1, 2, 3])))


def test_shared_image_items_counts_items_whose_group_spans_folds():
    groups = ["a", "a", "b", "b", "c"]
    assert X.shared_image_items(groups, np.array([0, 1, 2, 2, 0])) == 2  # both items of group a
    assert X.shared_image_items(groups, np.array([0, 0, 1, 1, 2])) == 0


def test_replay_matches_experiment_59_one_draw(synthetic):
    # the replayed path A, path B (original folds), path C and the oracle must equal Experiment 59's own one_draw on the same data
    for ni in (0, 1):
        for draw in (0, 1, 2):
            a = R.one_draw(NAME, ni, draw)
            b = X.one_draw(NAME, ni, draw)
            for k in ("pick_A", "pick_B", "pick_C", "pick_oracle", "n_used"):
                assert a[k] == b[k]
            for k in ("regret_A", "regret_B", "regret_C", "oracle_skill"):
                assert abs(a[k] - b[k]) < 1e-12


def test_grouped_assignment_never_shares_an_image_and_original_sometimes_does(synthetic):
    rows = [X.one_draw(NAME, 1, d) for d in range(6)]
    assert all(r["items_sharing_image_across_folds_grouped"] == 0 for r in rows)
    assert any(r["items_sharing_image_across_folds_orig"] > 0 for r in rows)


def test_one_draw_is_deterministic(synthetic):
    assert X.one_draw(NAME, 1, 3) == X.one_draw(NAME, 1, 3)


def test_saved_results_pass_the_integrity_check_and_a_corrupted_copy_fails():
    path = EXP / "results" / "draws_exp62.csv"
    if not path.exists():
        pytest.skip("results not generated yet")
    rows = []
    with open(path) as f:
        for r in csv.DictReader(f):
            rows.append({k: (v if k == "dataset" else float(v)) for k, v in r.items()})
            for k in ("n_grid", "n_used", "draw", "pick_A", "pick_B", "pick_C", "pick_oracle"):
                rows[-1][k] = int(rows[-1][k])
    ok, mx, n, problems = X.integrity(rows)
    assert ok and n == 800 and not problems
    rows[0] = dict(rows[0], regret_B=rows[0]["regret_B"] + 1e-6)
    ok2, _, _, problems2 = X.integrity(rows)
    assert not ok2 and problems2
