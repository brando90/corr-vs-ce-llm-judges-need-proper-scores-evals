"""Reconstruct the published test results from source ratings and serialized fits."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.stats import rankdata

EXP = Path(__file__).resolve().parents[1]
REPO = EXP.parents[1]
sys.path.insert(0, str(next((REPO / "experiments").glob("57_*/scripts"))))
import frozen as FZ

ATOL = 1e-12
CONTRASTS = (
    ("H1_pearson_minus_scalar_mse_on_mse", "scalar_mse", "pearson_fit", "scalar_mse_fit"),
    ("H2_cov_minus_scalar_mse_on_mse", "scalar_mse", "cov_fit", "scalar_mse_fit"),
    ("H3_scalar_mse_minus_proper_on_primary", "primary", "scalar_mse_fit", "proper_fit"),
    ("H4_indep_mse_minus_proper_on_primary", "primary", "indep_sample_mse_fit", "proper_fit"),
)


def read_json(filename):
    def reject(token):
        raise ValueError(f"Non-JSON number {token}")
    return json.loads((EXP / "results" / filename).read_text(), parse_constant=reject)


def close(actual, expected):
    np.testing.assert_allclose(actual, expected, rtol=0, atol=ATOL)


@pytest.fixture(scope="module")
def evidence():
    data = read_json("real_judges_main.json")
    bundle, sha = FZ.load()
    assert sha == data["bundle_sha256"]
    assert data["bootstrap_draws"] == 2000
    assert data["protocol_commit"] == "139b90b"
    assert [s["dataset"] for s in data["sets"]] == FZ.DATASETS
    return data, bundle


def split_masks(d, seed):
    groups = np.asarray(d["groups"])
    unique = np.unique(groups)
    shuffled = np.random.default_rng(np.random.SeedSequence(seed)).permutation(unique)
    train = np.isin(groups, shuffled[:len(unique) // 2])
    return train, ~train


def test_groups_items_and_prompts_are_disjoint(evidence):
    data, bundle = evidence
    raw, _ = FZ.L.load_bundle()
    context_fields = [("premise",), ("premise",), ("observation_1", "observation_2"), ("conversation",), ("conversation",)]
    path = next((REPO / "experiments").glob("28_*/requests.jsonl"))
    requests = [json.loads(row) for row in path.read_text().splitlines()]
    # A request consists of both the judge instructions and the complete item text.
    prompts = {r["id"]: (r["system"], r["user"]) for r in requests}
    source_ids = [i for d in bundle.values() for i in d["ids"]]
    assert len(source_ids) == len(set(source_ids)) == len({prompts[i] for i in source_ids})
    sensitivity = read_json("real_judges_sensitivity.json")
    assert {(s["dataset"], s["split"]) for s in sensitivity} == {
        (ds, split) for ds in FZ.DATASETS for split in range(1, 11)
    }
    for idx, s in enumerate(data["sets"]):
        name = s["dataset"]
        d = bundle[name]
        ids = np.asarray(d["ids"])
        groups = np.asarray([i.split("#")[0] if name == "chaosnli_snli" else i for i in ids])
        np.testing.assert_array_equal(groups, d["groups"])
        for split in range(11):
            seed = [20261130, 75, idx] + ([split] if split else [])
            tr, te = split_masks(d, seed)
            assert set(groups[tr]).isdisjoint(groups[te])
            assert set(ids[tr]).isdisjoint(ids[te])
            if split == 0:
                context = [
                    tuple(json.dumps(json.loads(prompts[i][1])[field], sort_keys=True) for field in context_fields[idx])
                    for i in ids
                ]
                shared = {c for c, use in zip(context, tr) if use} & {c for c, use in zip(context, te) if use}
                assert (len(shared), sum(c in shared and use for c, use in zip(context, te))) == (
                    (0, 0), (20, 20), (0, 0), (32, 37), (0, 0)
                )[idx]
                raters = raw[name]["rater_ids"]
                if raters is not None:
                    valid = d["ratings"] >= 0
                    shared_raters = set(raters[tr][valid[tr]]) & set(raters[te][valid[te]])
                    assert len(shared_raters) == {"dices350": 123, "dices990": 167}[name]
                assert (tr.sum(), te.sum(), len(set(groups[te]))) == (
                    s["n_train"], s["n_test"], s["n_groups_test"]
                )
        for ratings, counts in zip(d["ratings"], d["counts"]):
            np.testing.assert_array_equal(np.bincount(ratings[ratings >= 0], minlength=d["K"]), counts)


def forecast_on_test(d, train, test, fit):
    k = d["K"]
    if fit is None:
        counts = d["counts"][train].sum(axis=0)
        return np.tile((1 - k * 1e-6) * counts / counts.sum() + 1e-6, (test.sum(), 1))
    weights = np.asarray(fit["weights"])
    close(weights.sum(), 1)
    assert len(fit["start_statuses"]) == 8
    mixed = np.sum(weights[None, :, None] * d["P"][test], axis=1)
    logits = np.log(mixed) / fit["tau"]
    q = np.exp(logits - logits.max(axis=1, keepdims=True))
    return (1 - k * 1e-6) * q / q.sum(axis=1, keepdims=True) + 1e-6


def direct_scores(q, ratings, primary):
    # Evaluate losses against each raw rating (mask padding), independently of
    # the analysis script's count-based risks and moment decompositions.
    mask = ratings >= 0
    labels = np.arange(q.shape[1])
    forecast_mean = q @ labels
    one_hot = ratings[:, :, None] == labels
    brier = ((q[:, None, :] - one_hot) ** 2).sum(axis=2)
    obs_cdf = ratings[:, :, None] <= labels[:-1]
    nrps = ((np.cumsum(q, axis=1)[:, None, :-1] - obs_cdf) ** 2).mean(axis=2)
    sq_dist = (labels - ratings[:, :, None]) ** 2
    rating_weights = mask / mask.sum(axis=1, keepdims=True)
    empirical = np.sum(one_hot * rating_weights[:, :, None], axis=1)
    def avg(rows):
        return np.sum(rows * mask, axis=1) / mask.sum(axis=1)
    return {
        "scalar_mse": avg((forecast_mean[:, None] - ratings) ** 2),
        "indep_sample_mse": avg(np.sum(q[:, None, :] * sq_dist, axis=2)),
        "primary": avg(brier if primary == "brier" else nrps),
        "brier": avg(brier),
        "nrps": avg(nrps),
        "ce": -np.sum(empirical * np.log(q), axis=1),
        "tvd": np.sum(np.abs(empirical - q), axis=1) / 2,
        "mean_sq": np.sum(q * (labels - forecast_mean[:, None])**2, axis=1),
    }


def test_raw_rating_scores_bootstrap_and_holm(evidence):
    data, bundle = evidence
    p_values, published_holm = [], []
    for idx, s in enumerate(data["sets"]):
        d = bundle[s["dataset"]]
        train, test = split_masks(d, [20261130, 75, idx])
        ratings = d["ratings"][test]
        count = (ratings >= 0).sum(axis=1)
        target = np.where(ratings >= 0, ratings, 0).sum(axis=1) / count
        within = np.where(ratings >= 0, (ratings - target[:, None])**2, 0).sum(axis=1) / count
        individual_var = within.mean() + target.var()
        close(s["var_human_ind_test"], individual_var)
        close(s["var_human_mean_test"], target.var())
        close(s["mean_human_vy_test"], within.mean())
        close(s["oracle_r2_ind_ceiling"], 1 - within.mean() / individual_var)
        scores = {}
        for method, metrics in s["methods"].items():
            q = forecast_on_test(d, train, test, s["fitted"].get(method))
            direct = direct_scores(q, d["ratings"][test], s["primary"])
            scores[method] = direct
            for key, per_item in direct.items():
                close(metrics[key], per_item.mean())
            close(metrics["indep_sample_mse"], metrics["scalar_mse"] + metrics["mean_sq"])
            close(metrics["rmse"]**2, metrics["scalar_mse"])
            close(metrics["skill_primary"], 1 - metrics["primary"] / s["methods"]["base_rate"]["primary"])
            forecast_mean = q @ np.arange(d["K"])
            close(metrics["r2_mean"], 1 - np.mean((forecast_mean - target)**2) / target.var())
            close(metrics["r2_ind"], 1 - direct["scalar_mse"].mean() / individual_var)
            close(metrics["offset_pen"], (forecast_mean.mean() - target.mean())**2 / target.var())
            if s["K"] == 2:
                close(metrics["scalar_mse"], 0.5 * metrics["brier"])
            if method == "base_rate":
                assert metrics["pearson"] is None and metrics["spearman"] is None and metrics["decomp_err"] is None
            else:
                # Rank the actual emitted forecast. Numerically equivalent mixtures
                # can differ in their ordering at machine precision.
                fit = s["fitted"][method]
                mixed = np.einsum("j,njk->nk", fit["weights"], d["P"][test])
                emitted_mean = FZ.L.temper(mixed, fit["tau"]) @ np.arange(d["K"])
                close(metrics["spearman"], np.corrcoef(rankdata(emitted_mean), rankdata(target))[0, 1])
                pearson = np.corrcoef(forecast_mean, target)[0, 1]
                close(metrics["pearson"], pearson)
                close(metrics["r_sq"], pearson**2)
                close(metrics["scale_pen"], (forecast_mean.std() / target.std() - pearson)**2)
                close(metrics["r2_mean"], metrics["pearson"]**2 - metrics["offset_pen"] - metrics["scale_pen"])
                assert metrics["decomp_err"] < ATOL

        groups, group_index, sizes = np.unique(np.asarray(d["groups"])[test], return_inverse=True, return_counts=True)
        rng = np.random.default_rng(np.random.SeedSequence([20261130, 75, idx, 7]))
        draws = rng.integers(len(groups), size=(2000, len(groups)))
        for name, metric, a, b in CONTRASTS:
            item_diff = scores[a][metric] - scores[b][metric]
            sums = np.bincount(group_index, weights=item_diff)
            boot = sums[draws].sum(axis=1) / sizes[draws].sum(axis=1)
            row = s["diffs"][name]
            close([row["estimate"], row["lo"], row["hi"]], [item_diff.mean(), *np.quantile(boot, [.025, .975])])
            tails = min(np.count_nonzero(boot <= 0), np.count_nonzero(boot >= 0))
            p = min(1.0, 2 * (1 + tails) / (len(boot) + 1))
            close(row["p"], p)
            p_values.append(p)
            published_holm.append(row["p_holm"])
    assert len(p_values) == 20
    order = np.argsort(p_values)
    adjusted = np.minimum(1, np.maximum.accumulate(np.asarray(p_values)[order] * np.arange(20, 0, -1)))
    close(np.asarray(published_holm)[order], adjusted)
