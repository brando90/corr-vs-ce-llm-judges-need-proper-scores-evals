"""Independent checks for the frozen, single-draw HelpSteer3 rule."""
import json

import numpy as np
from scipy.stats import spearmanr

import run_b as b


def test_risk_individual_votes_and_real_example():
    labels = np.eye(7)
    assert b.risk(labels[0], labels[0]) == 0
    assert b.risk(labels[0], labels[6]) == 1
    q, counts, _, missing, _, _ = b.load_inputs()
    assert counts[0].tolist() == [0, 0, 0, 0, 0, 3, 0]
    assert missing.sum() == 12
    np.testing.assert_allclose(q[missing], 1/7)
    # Enumerate the three votes per pair for each judge instead of using a histogram.
    votes = np.stack([labels[np.repeat(np.arange(7), row)] for row in counts])
    diffs = q[:, :, None].cumsum(-1)[..., :-1] - votes[:, None].cumsum(-1)[..., :-1]
    np.testing.assert_allclose(b.risk(q, counts[:, None]/3), (diffs**2).mean((2, 3)), atol=1e-14)


def test_random_ties_and_constant_fallback():
    x = np.array([[[1., 1., 1.], [1., 2., 3.], [1., 2., 3.]]])
    assert b.correlation(x)[0, 0] == -np.inf
    s = np.tile([[1., 1. - 5e-13, -np.inf], [-np.inf]*3], (100, 1, 1))
    selected, stat = b.winners(s, np.random.default_rng(33))
    assert set(selected[:, 0]) == {0, 1} and set(selected[:, 1]) == {0, 1, 2}
    assert stat.tolist() == [[100, 0], [0, 100], [100, 300]]


def test_independent_single_draw_and_held_out_ranking():
    q, counts, batch, _, _, _ = b.load_inputs()
    val = np.random.default_rng(b.SEED).permutation(np.unique(batch))[:40]
    keep = np.isin(batch, val)
    q, counts, batch = q[keep], counts[keep], batch[keep]
    chosen, gain, ref, _ = b.select(q, counts, batch, np.random.default_rng(91), draws=1)
    rng = np.random.default_rng(91)
    ix = rng.choice(len(q), 100, replace=False)
    y = np.array([np.repeat(np.arange(7), counts[i])[rng.integers(3)] for i in ix])
    fold = b.folds(batch[ix], rng)
    represented = []
    for f in range(5):
        assert not set(batch[ix[fold == f]]) & set(batch[ix[fold != f]])
        represented.append(len(set(batch[ix[fold == f]])))
    assert max(represented) - min(represented) <= 1
    mu = np.einsum("njk,k->nj", q[ix], np.arange(7.))
    indicator = (y[:, None] <= np.arange(6)).astype(float)
    loss = ((q[ix].cumsum(-1)[..., :-1] - indicator[:, None])**2).mean(-1)
    est = np.zeros(3)
    for f in range(-1, 5):
        tr = fold != f
        ids = [np.argmin(loss[tr].mean(0)),
               np.argmax([spearmanr(v, y[tr]).statistic for v in mu[tr].T]),
               np.argmax([np.corrcoef(v, y[tr])[0, 1] for v in mu[tr].T])]
        if f == -1:
            np.testing.assert_array_equal(chosen[0], ids)
        else:
            est += loss[~tr][:, ids].sum(0) / 100
    expected_ref = np.bincount(y, minlength=7) / 100 * (1 - 7e-6) + 1e-6
    np.testing.assert_allclose(ref[0], expected_ref)
    base = ((expected_ref.cumsum()[:-1] - indicator)**2).mean()
    np.testing.assert_allclose(gain[0], 100*(est[1:]-est[0])/base, atol=1e-11)


def test_paired_inclusive_tails_and_recomputed_ratio():
    weights = np.array([[0, 2], [1, 1], [2, 0]])
    a, c, ref = np.array([.2, .3]), np.array([.2, .1]), np.array([.5, .2])
    out = b.paired(a, c, ref, weights)
    assert out["p_unadjusted"] == 1
    np.testing.assert_allclose(out["ci95_sp"], np.percentile([100, 20/.7, 0], [2.5, 97.5]))
    assert b.paired(a, c/2, ref, weights)["p_unadjusted"] == .5


def test_receipt_split_alignment_and_accounting():
    data = json.loads((b.HERE / "results_b.json").read_text())
    _, _, batch, missing, _, hashes = b.load_inputs()
    assert hashes == data["sha256"]
    val, test = np.split(np.random.default_rng(b.SEED).permutation(np.unique(batch)), 2)
    for key in ("all", "complete_batches"):
        arm = data[key]
        excluded = set(batch[missing.any(1)]) if key == "complete_batches" else set()
        assert set(arm["validation_batches"]) == set(val) - excluded
        assert set(arm["test_batches"]) == set(test) - excluded
        assert arm["invalid_draws"] == 0
        assert all(sum(x) == b.DRAWS for x in arm["selection_counts"].values())
        for comparator in ("spearman", "pearson"):
            row = arm[comparator]
            assert row["agreement_count"] == (
                b.DRAWS - row["flag_count"] - row["material_count"] + 2*row["true_positive_count"])
            assert row["always_no_flag_agreement_count"] == b.DRAWS - row["material_count"]
            np.testing.assert_allclose(row["primary_proper_minus_switch"]["gain_sp"],
                                       100*(arm["proper_risk"] - row["switch_risk"])/arm["reference_risk"],
                                       atol=1e-10)
