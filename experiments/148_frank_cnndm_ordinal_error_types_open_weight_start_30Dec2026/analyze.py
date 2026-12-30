"""Replay the 12-30-2026 FRANK judge-selection plan from labels and bare-digit logits.

Usage: python analyze.py --labels LABELS.jsonl --forecasts FORECASTS --out results.json
The inputs and all decisions are specified in PREREG.md. No raw text is required.
"""

import argparse
from collections import Counter
from hashlib import sha256
import json
import math
from pathlib import Path
import warnings

import numpy as np
from scipy.special import softmax
from scipy.stats import kendalltau, pearsonr, rankdata, spearmanr
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_limits

MODELS = (
    "Qwen/Qwen2.5-1.5B-Instruct",
    "HuggingFaceTB/SmolLM2-1.7B-Instruct",
    "Qwen/Qwen3-0.6B",
    "Qwen/Qwen3-1.7B",
    "Qwen/Qwen3-4B-Instruct-2507",
)
SELECTORS = ("nrps", "mse", "spearman", "pearson", "constant")
ARTICLES = {"train": 49, "validation": 100, "test": 98}


def read_rows(path, field):
    """Reject partial rosters and ambiguous joins before any analysis."""
    rows = {}
    with Path(path).open(encoding="utf-8") as stream:
        for line_no, line in enumerate(stream, 1):
            obj = json.loads(line)
            key = obj.get("task_id") if isinstance(obj, dict) else None
            if not isinstance(key, str) or not key.strip() or key in rows:
                raise ValueError(f"{path}:{line_no}: missing or duplicate task ID")
            values = obj.get(field)
            valid = isinstance(values, list) and len(values) == 3
            if field == "votes":
                valid = (valid and all(type(x) is int and 0 <= x <= 2 for x in values)
                         and isinstance(obj.get("group_id"), str) and obj["group_id"].strip()
                         and obj.get("split") in ARTICLES)
            else:
                valid = valid and all(type(x) in (float, int) and math.isfinite(x)
                                      and abs(x) <= float(np.finfo(np.float32).max)
                                      for x in values)
            if not valid:
                raise ValueError(f"{path}:{line_no}: invalid {field} or metadata")
            rows[key] = obj
    return rows


def load_inputs(labels, forecasts):
    by_id = read_rows(labels, "votes")
    groups = {}
    for name, n in ARTICLES.items():
        count = Counter(r["group_id"] for r in by_id.values() if r["split"] == name)
        if len(count) != n or set(count.values()) != {5}:
            raise ValueError(f"Expected {n} {name} articles of five summaries each")
        groups[name] = set(count)
    if len(set.union(*groups.values())) != sum(ARTICLES.values()):
        raise ValueError("An article crosses splits")
    ordered = sorted(groups["validation"] | groups["test"],
                     key=lambda g: sha256(("148split|" + g).encode()).hexdigest())
    if set(ordered[:ARTICLES["validation"]]) != groups["validation"]:
        raise ValueError("Analysis articles do not match the locked hash split")

    keys = sorted(by_id, key=lambda k: (tuple(ARTICLES).index(by_id[k]["split"]),
                                        by_id[k]["group_id"], k))
    votes = np.array([by_id[k]["votes"] for k in keys])
    logits = []
    for j in range(len(MODELS)):
        rows = read_rows(Path(forecasts) / f"{j}.jsonl", "logits")
        if rows.keys() != by_id.keys():
            raise ValueError(f"Model {j}: {len(by_id.keys() - rows.keys())} missing, "
                             f"{len(rows.keys() - by_id.keys())} extra forecasts")
        logits.append([rows[k]["logits"] for k in keys])
    z = np.asarray(logits, dtype=np.float32).astype(np.float64).transpose(1, 0, 2)
    return votes, z


def calibrate(z, train_votes):
    """Fit a single judge on training rows only, then apply the fixed map to all rows."""
    diffs = z[:, 1:] - z[:, :1]
    train = diffs[:len(train_votes)]
    scale = train.std(axis=0)
    x = (diffs - train.mean(axis=0)) / np.where(scale == 0, 1., scale)
    # Anchor one observation per class at the training feature mean.
    features = np.vstack([np.repeat(x[:len(train_votes)], 3, axis=0), np.zeros((3, 2))])
    target = np.r_[train_votes.ravel(), 0, 1, 2]
    with warnings.catch_warnings():
        warnings.simplefilter("error", ConvergenceWarning)
        model = LogisticRegression(C=1., solver="lbfgs", tol=1e-10, max_iter=2000,
                                   fit_intercept=True).fit(features, target)
    return model.predict_proba(x)


def mean_grade(q):
    return q[..., 1] + 2 * q[..., 2]


def loss_table(q):
    """Individual nRPS indexed by item, observed grade, candidate."""
    cdf = q[..., :2].cumsum(axis=-1)
    indicator = np.arange(3)[:, None] <= np.arange(2)
    return ((cdf[:, None, :, :] - indicator[None, :, None, :]) ** 2).mean(axis=-1)


def article_risks(q, votes):
    n = len(votes)
    item_losses = loss_table(q)[np.arange(n)[:, None], votes].mean(axis=1)
    return item_losses.reshape(n // 5, 5, -1).mean(axis=1)


def draw_panels(rng, votes, groups, draws):
    """Sample one summary and one slot per article. groups is one article resample."""
    shape = (draws, len(groups))
    items = 5 * np.asarray(groups)[None, :] + rng.integers(5, size=shape)
    grades = votes[items, rng.integers(3, size=shape)]
    return items, grades


def correlations(x, y):
    """Correlate each panel and candidate over the last axis. A constant ranks last."""
    u = x - x.mean(axis=-1, keepdims=True)
    v = y - y.mean(axis=-1, keepdims=True)
    num = np.einsum("pji,pi->pj", u, v)
    den = np.sqrt(np.einsum("pji,pji->pj", u, u) * np.einsum("pi,pi->p", v, v)[:, None])
    valid = (np.ptp(x, axis=-1) > 0) & (np.ptp(y, axis=-1)[:, None] > 0) & (den > 0)
    return np.divide(num, den, out=np.full(num.shape, -np.inf), where=valid)


def select(means, losses, items, grades):
    """Exhaustive selection per panel. NumPy argmin/argmax break ties by roster order."""
    x = means[items].transpose(0, 2, 1)
    sp = correlations(rankdata(x, axis=-1), rankdata(grades, axis=-1))
    pe = correlations(x, grades)
    picks = np.column_stack([
        losses[items, grades].mean(axis=1).argmin(axis=1),
        ((x - grades[:, None, :]) ** 2).mean(axis=-1).argmin(axis=1),
        sp.argmax(axis=1), pe.argmax(axis=1),
    ])
    undefined = {}
    for name, corr in (("spearman", sp), ("pearson", pe)):
        miss = ~np.isfinite(corr)
        undefined[name] = {"undefined_by_candidate": miss.sum(axis=0),
                           "all_undefined_panels": miss.all(axis=1).sum()}
    return picks, undefined


def policy_risks(picks, candidate_risks):
    """Average the *risk* of the selected judge over panels. Last column is constant."""
    freq = (picks[..., None] == np.arange(candidate_risks.shape[1] - 1)).mean(axis=0)
    return np.column_stack([candidate_risks[:, :-1] @ freq.T, candidate_risks[:, -1]])


def joint_bootstrap(means, losses, votes, risks, reps=2000):
    """Redo selection within each validation resample. Block ranks to bound memory."""
    rng = np.random.default_rng(14803)
    out = np.empty((reps, len(SELECTORS)))
    n_val, n_test = len(votes) // 5, len(risks)
    for start in range(0, reps, 32):
        panels, test_means = [], []
        for _ in range(start, min(start + 32, reps)):
            val = rng.integers(n_val, size=n_val)
            test = rng.integers(n_test, size=n_test)
            panels.append(draw_panels(rng, votes, val, 32))
            test_means.append(risks[test].mean(axis=0))
        items, grades = (np.concatenate(a) for a in zip(*panels))
        picks, _ = select(means, losses, items, grades)
        for k, (p, r) in enumerate(zip(picks.reshape(len(panels), 32, -1), test_means)):
            out[start + k] = policy_risks(p, r[None, :])[0]
    return out


def holm(p):
    order = np.argsort(p)
    adjusted = np.empty(len(p))
    adjusted[order] = np.minimum(1, np.maximum.accumulate(
        np.asarray(p)[order] * np.arange(len(p), 0, -1)))
    return adjusted


def interval(x):
    return np.percentile(x, [2.5, 97.5])


def compare(point, boot, joint=None):
    """Only calibrated comparisons (with joint sensitivity) belong to the test family."""
    rows = {}
    for i, name in enumerate(SELECTORS[1:], 1):
        delta = point[i] - point[0]
        draws = boot[:, i] - boot[:, 0]
        row = dict(delta_nrps=delta, delta_nrps_ci95=interval(draws),
                   skill_points=100 * delta / point[-1],
                   skill_points_ci95=interval(100 * draws / boot[:, -1]))
        if joint is not None:
            resampled = joint[:, i] - joint[:, 0]
            extreme = np.count_nonzero(np.abs(draws - delta) >= abs(delta))
            row.update(p_raw=(1 + extreme) / (1 + len(boot)),
                       joint_delta_nrps_ci95=interval(resampled),
                       joint_skill_points_ci95=interval(100 * resampled / joint[:, -1]))
        rows[name] = row
    if joint is not None:
        adjusted = holm([r["p_raw"] for r in rows.values()])
        for row, p in zip(rows.values(), adjusted):
            lo, hi = row["delta_nrps_ci95"]
            row["p_holm"] = p
            row["verdict"] = "unresolved"
            if p < .05 and row["delta_nrps"] > 0 and lo > 0:
                row["verdict"] = "gain"
            if p < .05 and row["delta_nrps"] < 0 and hi < 0:
                row["verdict"] = "loss"
    return rows


def split_stats(votes, constant):
    pairs = votes[:, [0, 0, 1]] == votes[:, [1, 2, 2]]
    return dict(articles=len(votes) // 5, items=len(votes), votes=votes.size,
                grade_counts=np.bincount(votes.ravel(), minlength=3),
                agreeing_pairs=pairs.sum(), pairs=pairs.size, pairwise_agreement=pairs.mean(),
                constant_nrps=article_risks(np.tile(constant, (len(votes), 1, 1)), votes).mean())


def diagnostics(x, y):
    vary = np.ptp(x) > 0 and np.ptp(y) > 0
    return dict(mean_error=(x - y).mean(), mean_absolute_error=np.abs(x - y).mean(),
                pearson=pearsonr(x, y).statistic if vary else None,
                spearman=spearmanr(x, y).statistic if vary else None,
                kendall_tau_b=kendalltau(x, y, variant="b").statistic if vary else None)


def binary_control(q, votes):
    nrps = (q[:, :, 0, None] - (votes[:, None, :] == 0)) ** 2
    mse = (q[:, :, 1:].sum(axis=-1)[:, :, None] - (votes[:, None, :] >= 1)) ** 2
    err = np.abs(nrps - mse)
    return dict(checks=err.size, max_abs_error=err.max(), tolerance=1e-12,
                failures=np.count_nonzero(err > 1e-12))


def pool_results(q, votes, slices, constant, panels, test_samples, calibrated):
    if not (np.isfinite(q).all() and (q >= 0).all()
            and np.allclose(q.sum(axis=-1), 1, rtol=0, atol=1e-12)):
        raise ValueError("Invalid prediction probabilities")
    val, test = slices["validation"], slices["test"]
    means, losses = mean_grade(q[val]), loss_table(q[val])
    picks, undefined = select(means, losses, *panels)
    full = np.concatenate([q[test], np.tile(constant, (len(q[test]), 1, 1))], axis=1)
    risks = article_risks(full, votes[test])
    by_article = policy_risks(picks, risks)
    point = by_article.mean(axis=0)
    boot = by_article[test_samples].mean(axis=1)
    joint = joint_bootstrap(means, losses, votes[val], risks) if calibrated else None
    candidates = []
    for j, name in enumerate(MODELS):
        diag = diagnostics(mean_grade(q[test, j]), votes[test].mean(axis=1))
        candidates.append(dict(model=name, test_nrps=risks[:, j].mean(),
                               test_nrps_ci95=interval(risks[test_samples, j].mean(axis=1)), **diag))
    selectors = {}
    for i, name in enumerate(SELECTORS):
        row = dict(test_nrps=point[i], test_nrps_ci95=interval(boot[:, i]))
        if name != "constant":
            counts = np.bincount(picks[:, i], minlength=len(MODELS))
            row.update(selection_counts=counts, selection_frequencies=counts / len(picks),
                       same_as_nrps=np.count_nonzero(picks[:, i] == picks[:, 0]),
                       picks_zero_based="".join(map(str, picks[:, i])), **undefined.get(name, {}))
        selectors[name] = row
    return dict(binary_control=binary_control(q, votes), candidates=candidates, selectors=selectors,
                contrasts=compare(point, boot, joint))


def summarize(votes, logits):
    slices = {}
    begin = 0
    for name, n in ARTICLES.items():
        slices[name] = slice(begin, begin + 5 * n)
        begin += 5 * n
    train = votes[slices["train"]]
    constant = np.bincount(train.ravel(), minlength=3) / train.size
    calibrated = np.stack([calibrate(z, train) for z in logits.transpose(1, 0, 2)], axis=1)
    panels = draw_panels(np.random.default_rng(14801), votes[slices["validation"]],
                         np.arange(ARTICLES["validation"]), 2000)
    test_samples = np.random.default_rng(14802).integers(ARTICLES["test"],
                                                        size=(10000, ARTICLES["test"]))
    args = (votes, slices, constant, panels, test_samples)
    results = dict(models=MODELS, valid_forecasts=len(votes) * len(MODELS),
                   constant_probabilities=constant,
                   splits={s: split_stats(votes[i], constant) for s, i in slices.items()},
                   design=dict(panels=2000, votes_per_panel=100, test_bootstrap=10000,
                               joint_bootstrap=2000, joint_panels=32, seeds=[14801, 14802, 14803],
                               difference="comparator test nRPS minus nRPS selector test nRPS",
                               family="Four calibrated conditional contrasts, two-sided Holm 0.05"),
                   calibrated=pool_results(calibrated, *args, calibrated=True),
                   raw=pool_results(softmax(logits, axis=-1), *args, calibrated=False))
    contrasts = results["calibrated"]["contrasts"]
    results["useful_advantage"] = all(contrasts[k]["verdict"] == "gain"
                                      for k in ("mse", "constant"))
    return results


def rounded(obj):
    if isinstance(obj, dict):
        return {k: rounded(v) for k, v in obj.items()}
    if isinstance(obj, (tuple, list, np.ndarray)):
        return [rounded(v) for v in obj]
    if isinstance(obj, np.generic):
        obj = obj.item()
    # Retain sub-1e-10 tolerances and residuals for the binary negative control.
    return round(obj, 10) if isinstance(obj, float) and abs(obj) >= 1e-10 else obj


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--labels", type=Path, required=True)
    parser.add_argument("--forecasts", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    votes, logits = load_inputs(args.labels, args.forecasts)
    with threadpool_limits(limits=1):
        report = rounded(summarize(votes, logits))
    args.out.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    if any(report[p]["binary_control"]["failures"] for p in ("calibrated", "raw")):
        raise SystemExit("Binary negative control failed. See output for counts and discrepancy.")


if __name__ == "__main__":
    main()
