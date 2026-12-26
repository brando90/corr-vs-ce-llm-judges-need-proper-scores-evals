"""132B. Evaluate a frozen selection rule on one batch-disjoint HelpSteer3 split."""
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.stats import rankdata

HERE = Path(__file__).resolve().parent
SEED, DRAWS, BUDGET, BOOT = 20261226, 2000, 100, 10000
JUDGES = ("openai__gpt-6.3-astra", "openai__gpt-6.2-astra", "anthropic__claude-opus-5-5",
          "anthropic__claude-sonnet-5-5", "google__gemini-4-carbon-low", "google__gemini-4-neon-low")
SELECTORS = ("proper", "spearman", "pearson")


def experiment(n):
    anon = HERE.parent / f"exp{n}"
    if anon.is_dir():
        return anon
    path, = HERE.parent.glob(f"{n}_*")
    return path


def floor_renorm(q):
    q = q / q.sum(axis=-1, keepdims=True)
    q = (1 - q.shape[-1] * 1e-6) * q + 1e-6
    return q / q.sum(axis=-1, keepdims=True)


def risk(q, h):
    """Expected normalized ranked probability score of an individual vote."""
    f = q.cumsum(axis=-1)[..., :-1]
    g = h.cumsum(axis=-1)[..., :-1]
    return (f*f - 2*f*g + g).mean(axis=-1)


def load_inputs():
    root = experiment(117)
    manifest = root / "manifest/exp117_sample_manifest.json"
    locked = experiment(116) / "results/exp116_locked_prospective_model.json"
    hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (manifest, locked)}
    assert hashes[manifest.name] == "ddffa1c20f35a80317d52247c52590dae0c62c8a780fdcda85f551fed98d6ed0"
    assert hashes[locked.name] == "b555aaa6da782a3ed5f58b4bda96785e83c984b45c2c20f017d7fd13f4789e15"
    threshold = json.loads(locked.read_bytes())["triage_threshold_sp"]
    assert threshold == 1.0
    tasks = json.loads(manifest.read_bytes())["tasks"]
    lookup = {t["task_id"]: i for i, t in enumerate(tasks)}
    assert all(len({t[key] for t in tasks}) == len(tasks) == 480
               for key in ("task_id", "group_id", "context_sha256"))
    counts = np.array([t["counts"] for t in tasks])
    assert counts.shape == (480, 7) and np.all(counts >= 0) and np.all(counts.sum(1) == 3)
    batch = np.array([t["batch_id"] for t in tasks])
    assert len(np.unique(batch)) == 80 and np.all(np.unique(batch, return_counts=True)[1] == 6)
    q = np.full((480, 6, 7), 1/7)
    absent = np.ones(q.shape[:2], dtype=bool)
    # The anonymous archive removes registration hashes. Hash the actual analysis inputs.
    reg = root / "REGISTRATION.json"
    registration = json.loads(reg.read_bytes())["registration_commit"] if reg.exists() else "anonymous_frozen_commit"
    for j, name in enumerate(JUDGES):
        rows = []
        for line in (root / "forecasts" / f"{name}.jsonl").read_text().splitlines():
            r = json.loads(line)
            i = lookup[r["task_id"]]
            assert r["registration_commit"] == registration and r["judge"] == name
            assert absent[i, j] and batch[i] == r["batch_id"]
            v = np.asarray(r["p"])
            assert v.dtype.kind in "ifu" and v.shape == (7,) and np.all(v >= 0) and .98 <= v.sum() <= 1.02
            q[i, j] = v
            absent[i, j] = False
            rows.append([r["task_id"], name, r["batch_id"], r["p"]])
        hashes[name] = hashlib.sha256(json.dumps(sorted(rows), separators=(",", ":")).encode()).hexdigest()
    return floor_renorm(q), counts, batch, absent, threshold, hashes


def correlation(x):
    """Last row is the outcome. Mark undefined correlations ineligible."""
    d = x - x.mean(-1, keepdims=True)
    sd = np.sqrt(np.mean(d*d, axis=-1))
    denom = sd[:, :-1] * sd[:, -1:]
    return np.divide(np.mean(d[:, :-1]*d[:, -1:], axis=-1), denom,
                     out=np.full_like(denom, -np.inf),
                     where=(sd[:, :-1] >= 1e-12) & (sd[:, -1:] >= 1e-12))


def winners(scores, rng):
    # Per draw and selector, take a uniform choice among all eligible co-winners.
    valid = np.isfinite(scores)
    fallback = ~valid.any(axis=-1)
    best = scores >= scores.max(axis=-1, keepdims=True) - 1e-12
    tied = (best.sum(-1) > 1) & ~fallback
    choice = np.argmax(rng.random(scores.shape) * best, axis=-1)
    diagnostics = np.stack([tied.sum(0), fallback.sum(0), (~valid).sum((0, 2))])
    return choice, diagnostics


def folds(groups, rng):
    ids, inverse = np.unique(groups, return_inverse=True)
    assert len(ids) >= 5
    return (rng.permutation(len(ids)) % 5)[inverse]


def select(q, counts, batch, rng, draws=DRAWS):
    """Validation data only. Within each draw, fit each selector on the same labels."""
    mu = np.einsum("njk,k->nj", q, np.arange(7.))
    ballots = np.array([np.repeat(np.arange(7), c) for c in counts])
    ix = np.array([rng.choice(len(q), BUDGET, replace=False) for _ in range(draws)])
    y = ballots[ix, rng.integers(3, size=ix.shape)]
    inner = np.stack([folds(batch[i], rng) for i in ix])
    votes = np.eye(7)[y]
    marginal = floor_renorm(votes.mean(1))
    base = risk(marginal[:, None], votes).mean(1)
    if np.any(base <= 0):
        raise ValueError("Undefined diagnostic due to zero reference risk")
    # Vectorize across draws. Recompute average ranks on each training fold only.
    loss = risk(q[ix], votes[:, :, None])
    x = np.concatenate((mu[ix], y[:, :, None]), axis=-1).transpose(0, 2, 1)
    oof = np.zeros((draws, 3))
    diagnostics = np.zeros((2, 3, 3), dtype=int)
    for f in range(-1, 5):
        train = inner != f
        # A held-out item ranks last but is masked before centering.
        values = np.where(train[:, None], x, np.inf)
        ranks = rankdata(values, axis=-1, method="average")
        n = train.sum(1)[:, None]
        corr = []
        for features in (ranks, x):
            mask = train[:, None]
            center = (features * mask).sum(-1) / n
            # Replacing excluded features by training means preserves correlation.
            corr.append(correlation(np.where(mask, features, center[..., None])))
        scores = np.stack([-(loss * train[..., None]).sum(1) / n, *corr], axis=1)
        winner, diag = winners(scores, rng)
        diagnostics[int(f >= 0)] += diag
        if f == -1:
            overall = winner
        else:
            held_out = (loss * (~train)[..., None]).sum(1)
            oof += np.take_along_axis(held_out, winner, axis=1)
    gain = 100 * (oof[:, 1:] - oof[:, :1]) / BUDGET / base[:, None]
    assert np.all(np.isfinite(gain))
    return overall, gain, marginal, diagnostics


def paired(first, second, reference, weights):
    """Use paired batch weights. Recompute the ratio of mean losses for each draw."""
    diff = first - second
    gain = 100 * (weights @ diff) / (weights @ reference)
    tails = min(np.count_nonzero(gain <= 0), np.count_nonzero(gain >= 0))
    return {"gain_sp": float(100 * diff.mean() / reference.mean()),
            "ci95_sp": np.percentile(gain, [2.5, 97.5]).tolist(),
            "raw_difference": float(diff.mean()),
            "p_unadjusted": min(1., 2 * (tails + 1) / (len(gain) + 1))}


def evaluate(q, counts, batch, validation, test, threshold):
    vi, ti = np.isin(batch, validation), np.isin(batch, test)
    assert not np.any(vi & ti) and vi.sum() == 6*len(validation) and ti.sum() == 6*len(test)
    rng, boot_rng = map(np.random.default_rng, np.random.SeedSequence(SEED).spawn(2))
    chosen, estimated, marginal, diag = select(q[vi], counts[vi], batch[vi], rng)
    switches = estimated > threshold
    gated = np.where(switches, chosen[:, :1], chosen[:, 1:])
    # All choices are now final. Each test batch contains exactly six pairs.
    h = counts[ti] / 3
    batch_avg = np.equal.outer(test, batch[ti]) / 6
    judge_loss = batch_avg @ risk(q[ti], h[:, None])
    ref = risk(marginal[:, None], h) @ batch_avg.T
    weights = boot_rng.multinomial(len(test), np.full(len(test), 1/len(test)), size=BOOT)
    proper = judge_loss[:, chosen[:, 0]].T
    out = {"validation_batches": validation.tolist(), "test_batches": test.tolist(),
           "validation_items": int(vi.sum()), "test_items": int(ti.sum()), "invalid_draws": 0,
           "selection_counts": {name: np.bincount(idx, minlength=6).tolist()
                                for name, idx in zip(SELECTORS, chosen.T)},
           "selection_diagnostics": {
               stage: {kind: dict(zip(SELECTORS, nums.tolist()))
                       for kind, nums in zip(("tied_maxima", "uniform_fallbacks", "excluded_constants"), a)}
               for stage, a in zip(("full", "inner"), diag)},
           "reference_risk": float(ref.mean()), "proper_risk": float(proper.mean())}
    for i, name in enumerate(SELECTORS[1:]):
        corr = judge_loss[:, chosen[:, i+1]].T
        switch = judge_loss[:, gated[:, i]].T
        actual = 100 * (corr - proper).mean(1) / ref.mean(1)
        material, flag = actual > threshold, switches[:, i]
        out[name] = {
            "correlation_risk": float(corr.mean()), "switch_risk": float(switch.mean()),
            "primary_proper_minus_switch": paired(proper.mean(0), switch.mean(0), ref.mean(0), weights),
            "correlation_minus_switch": paired(corr.mean(0), switch.mean(0), ref.mean(0), weights),
            "correlation_minus_proper": paired(corr.mean(0), proper.mean(0), ref.mean(0), weights),
            "flag_count": int(flag.sum()), "flag_frequency": float(flag.mean()),
            "material_count": int(material.sum()), "true_positive_count": int((flag & material).sum()),
            "agreement_count": int((flag == material).sum()),
            "always_no_flag_agreement_count": int((~material).sum()),
            "mean_validation_estimate_sp": float(estimated[:, i].mean()),
            "mean_individual_draw_gain_sp": float(actual.mean()),
            "same_winner_count": int((chosen[:, 0] == chosen[:, i+1]).sum())}
    return out


def run():
    q, counts, batch, absent, threshold, hashes = load_inputs()
    validation, test = np.split(np.random.default_rng(SEED).permutation(np.unique(batch)), 2)
    incomplete = np.unique(batch[absent.any(1)])
    return {"seed": SEED, "validation_draws": DRAWS, "votes_per_draw": BUDGET,
            "bootstrap_replicates": BOOT, "threshold_sp": threshold, "judges": list(JUDGES),
            "sha256": hashes, "missing_by_judge": dict(zip(JUDGES, absent.sum(0).tolist())),
            "incomplete_batches": incomplete.tolist(),
            "all": evaluate(q, counts, batch, validation, test, threshold),
            "complete_batches": evaluate(q, counts, batch, np.setdiff1d(validation, incomplete),
                                         np.setdiff1d(test, incomplete), threshold)}


if __name__ == "__main__":
    report = run()
    (HERE / "results_b.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    for arm in ("all", "complete_batches"):
        for comparator in SELECTORS[1:]:
            print(arm, comparator, report[arm][comparator])
