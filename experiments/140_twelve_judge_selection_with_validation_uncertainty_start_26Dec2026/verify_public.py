"""Check publicly available receipts of Experiments 138 and 140 without vote files.

Run using Python 3.11 and NumPy 2.2.6. Reads only the two experiments' published metadata,
forecast arrays, source hashes, locks and summary JSON. Does not import either
study program. This is a consistency audit, not a full replay of private votes.
"""

from pathlib import Path
from hashlib import sha256
import itertools
import json
import numpy as np

if not __debug__:
    raise RuntimeError("Use ordinary Python, without optimization, to run all assertions.")
E = Path(__file__).resolve().parent
(P,) = (
    p
    for p in E.parent.iterdir()
    if p.is_dir() and (p.name.startswith("138_") or p.name == "exp138")
)


def read(f):
    return json.loads(f.read_bytes())


def digest(f):
    return sha256(f.read_bytes()).hexdigest()


def check(x, y):
    np.testing.assert_allclose(x, y, atol=2e-11, rtol=0)


def near(x):
    return np.abs(x) <= 1e-12


def verify_inputs():
    left, right = read(P / "lock.json"), read(E / "lock.json")
    old, new = read(P / "scores.json"), read(E / "scores.json")
    assert (
        digest(E / "scores.json")
        == "b84d1e3f12e7907060b9d8dd3d583a7db6ccc369ebe1e40cb8bfd886d69bf2fa"
    )
    assert old["lock_sha256"] == digest(P / "lock.json")
    assert new["lock_sha256"] == digest(E / "lock.json")
    l, r = left["sha256"], right["sha256"]
    assert digest(E / "analyze.py") == r["analysis140"]
    for k in ["analyze.py", "roster.json", "prep_manifest.json", "vote_hashes.json"]:
        assert digest(P / k) == l[k] == r["study138"][k]
    assert r["votes"] == l["vote_files"] == read(P / "vote_hashes.json")
    inputs = read(P / "prep_manifest.json")["output_sha256"]
    assert l["items.jsonl"] == r["items"] == inputs["items.jsonl"]
    assert l["combined_votes"] == inputs["votes.jsonl"]
    assert r["forecasts"] == l["forecasts"]
    assert right["selector_order"] == ["rps", "spearman", "pearson", "mse"]
    assert right["candidate_order"] == [f"{i:02}" for i in range(12)]
    assert right["seed"] == new["seed"] == 202612260140
    roster = read(P / "roster.json")
    assert len(roster) == len(set(row["id"] for row in roster)) == 12
    assert roster == sorted(
        roster, key=lambda row: sha256(("exp138|" + row["id"]).encode()).hexdigest()
    )
    preds = []
    for j, pin in enumerate(roster):
        k = f"{j:02}"
        f = P / "predictions" / (k + ".jsonl")
        meta = read(f.with_suffix(".json"))
        assert digest(f) == r["forecasts"][k] == meta["output_sha256"]
        assert (
            meta["pin"] == pin
            and meta["model_index"] == j
            and meta["prompt_sha256"] == r["items"]
        )
        rows = [json.loads(row) for row in f.read_bytes().splitlines()]
        assert len(rows) == len(set(row["id"] for row in rows)) == 600
        if j == 0:
            ids = [row["id"] for row in rows]
        assert [row["id"] for row in rows] == ids
        assert all(
            0 < row["tokens"] <= meta["context"] and 0 <= row["mass"] <= 1 + 1e-12
            for row in rows
        )
        p = np.array([row["p"] for row in rows])
        assert p.shape == (600, 5) and np.all((p >= 0) & (p <= 1))
        check(p.sum(axis=1), 1)
        p[p < 1e-6] = 1e-6
        preds.append(p / p.sum(axis=1)[:, None])
    return left, right, old, new, np.stack(preds)


def constant_losses(prev, old, forecasts):
    # Build the per-grade loss vectors for all published 138 constant references.
    # Express each new constant's loss vector as a linear combination of these
    # vectors. Apply the same weights to published aggregate scores only.
    def vectors(q):
        predictions = q.cumsum(-1)[..., :4]
        actual = np.arange(5)[:, None] <= np.arange(4)
        return {
            "rps": np.mean((predictions[..., None, :] - actual) ** 2, axis=-1),
            "ce_nats": -np.log(q),
        }

    basis = [np.ones(5), np.array([0, 0, 0, 1, 1])]
    scores = [1.0, old["budgets"]["100x1"]["raw"]["human_pass_rate"]["value"]]
    for b, m in itertools.product(("100x1", "50x2"), ("raw", "recalibrated")):
        p = prev["budgets"][b]["constant"][m]
        c = old["budgets"][b][m]["all_pairs"]["policies"]["constant"]
        for name, v in vectors(np.array(p)).items():
            scores.append(c[name]["value"])
            basis.append(v)
    basis = np.array(basis)
    out = {}
    for name, vec in vectors(forecasts).items():
        weights = vec @ np.linalg.pinv(basis)
        check(weights @ basis, vec)
        out[name] = weights @ scores
    return out


def empirical(rec, x):
    check(rec["central95"], np.percentile(x, [2.5, 97.5]))
    check(rec["mean"], np.mean(x))
    check(rec["median"], np.median(x))


def fractions(rec, x):
    x = np.where(near(x), 0.0, x)
    check(
        [rec[k] for k in ("second_better", "tie", "second_harmed")],
        [np.mean(x > 0), np.mean(x == 0), np.mean(x < 0)],
    )


def audit():
    l, r, old, new, q = verify_inputs()
    model_scores = {}
    for b in old["budgets"]:
        for k, pair in l["budgets"][b]["pairs"].items():
            for rule, idx in pair["selected"].items():
                scores = old["budgets"][b]["raw"]["pairs"][k]["policies"][rule]
                values = {key: entry["value"] for key, entry in scores.items()}
                j = int(idx)
                check(values["pass_rate"], q[j, -400:, 3:].sum(1).mean())
                if j in model_scores:
                    for key, v in values.items():
                        check(v, model_scores[j][key])
                model_scores[j] = values
    assert set(model_scores) == set(range(12)) - {1, 2}
    print("Matched both locks, score/analysis hashes, all 7200 forecasts, 10 reference models")
    gen = np.random.SeedSequence(202612260140).spawn(4)
    wt = np.random.default_rng(gen[3]).multinomial(400, [1 / 400] * 400, size=10000)
    pred_pass = q[:, -400:, 3:].sum(-1).T
    resampled = wt @ pred_pass / 400.0
    human = new["human_pass_rate"]["value"]
    check(human, old["budgets"]["100x1"]["raw"]["human_pass_rate"]["value"])
    estimates = new["conditional"]["policies"]
    for mode, key in [("fixed", "fixed_draw_descriptive"), ("joint", "joint_stability")]:
        data = r[mode]
        scores = new[key]
        n = data["draws"]
        ix, fb, ct = map(
            np.asarray, (data["chosen"], data["use_constant"], data["constant_counts"])
        )
        assert n == scores["draws"] == (2000 if mode == "fixed" else 10000)
        assert ix.shape == fb.shape == (n, 4) and ct.shape == (n, 5)
        assert fb.dtype.kind == "b" and ix.dtype.kind == "i" and ct.dtype.kind == "i"
        assert np.all((ix >= 0) & (ix < 12)) and np.all(ct >= 0) and np.all(ct.sum(1) == 100)
        assert np.all(~fb[:, 0] | fb.all(1))
        assert not np.any(data["all_undefined"]) and not np.any(data["ties"])
        w = (
            np.ones((2000, 100), dtype=np.int64)
            if mode == "fixed"
            else np.random.default_rng(gen[1]).multinomial(100, [0.01] * 100, size=n)
        )
        assert (
            sha256(w.astype("<i8").tobytes()).hexdigest() == data["prompt_multiplicity_sha256"]
        )
        check(
            np.percentile(np.count_nonzero(w, axis=1), [0, 50, 100]),
            data["distinct_prompt_min_median_max"],
        )
        base = np.clip(ct / 100.0, 1e-6, 1)
        base /= base.sum(1, keepdims=True)
        base_rate = base[:, 3:].sum(1)
        choices = {}
        display = {"constant": np.full(n, 12)}
        for i, rule in enumerate(r["selector_order"]):
            verify = scores["choices"][rule]
            check(np.bincount(ix[:, i], minlength=12), verify["counts_by_model"])
            check(fb[:, i].mean(), verify["fallback_fraction"])
            choices[rule] = ix[:, i]
            display[rule] = ix[:, i]
            display["gated_" + rule] = np.where(fb[:, i], 12, ix[:, i])
        for entry, reported in scores["choice_agreement"].items():
            a, b = entry.split("_vs_")
            check((choices[a] == choices[b]).mean(), reported["selected"])
            check((display["gated_" + a] == display["gated_" + b]).mean(), reported["deployed"])
        rates = {}
        for name, js in display.items():
            if mode == "fixed":
                rates[name] = np.column_stack(
                    [np.broadcast_to(pred_pass.mean(0), (n, 12)), base_rate]
                )[np.arange(n), js]
                avgpred = (
                    np.column_stack([pred_pass, np.full(400, base_rate.mean())])
                    @ np.bincount(js, minlength=13)
                    / n
                )
                check(estimates[name]["pass_rate"]["value"], avgpred.mean())
                check(
                    estimates[name]["pass_rate"]["ci95"],
                    np.percentile(wt @ avgpred / 400, [2.5, 97.5]),
                )
                check(estimates[name]["pass_bias"]["value"], rates[name].mean() - human)
                check(
                    estimates[name]["abs_pass_bias"]["value"], np.abs(rates[name] - human).mean()
                )
            else:
                rates[name] = np.column_stack([resampled, base_rate])[np.arange(n), js]
            empirical(scores["policies"][name]["pass_rate"], rates[name])
        for comp, row in scores["paired"].items():
            a, b = comp.split("_minus_")
            empirical(row["pass_rate"], rates[a] - rates[b])
            for metric in scores["policies"][a]:
                check(
                    row[metric]["mean"],
                    scores["policies"][a][metric]["mean"]
                    - scores["policies"][b][metric]["mean"],
                )
            check(sum(row["rps_fraction"].values()), 1.0)
            assert row["rps_fraction"]["tie"] + 1e-10 >= np.mean(display[a] == display[b])
        print(mode, "choice counts, gates, agreement, pass rates and all paired means match")
        if mode == "joint":
            continue
        assert fb.all()
        const = constant_losses(l, old, base)
        for metric in ["rps", "ce_nats", "tvd"]:
            table = np.array([model_scores.get(i, {}).get(metric, np.nan) for i in range(12)])
            ref = {"constant": const[metric]} if metric in const else {}
            for rule, js in choices.items():
                ys = table[js]
                if not np.isfinite(ys).all():
                    assert rule == "spearman" and np.isnan(ys).sum() == 4
                    if metric == "rps":
                        lo = np.nansum(ys) / n
                        assert lo <= estimates[rule]["rps"]["value"] <= lo + 0.002
                        print(
                            "Spearman unavailable in 4 draws, independent RPS bounds",
                            lo,
                            lo + 0.002,
                        )
                    continue
                ref[rule] = ys
            if metric in const:
                ref.update({"gated_" + rule: const[metric] for rule in choices})
            for name, ys in ref.items():
                check(ys.mean(), estimates[name][metric]["value"])
                empirical(scores["policies"][name][metric], ys)
            for comp, row in scores["paired"].items():
                a, b = comp.split("_minus_")
                if a not in ref or b not in ref:
                    continue
                delta = ref[a] - ref[b]
                empirical(row[metric], delta)
                if metric == "rps":
                    fractions(row["rps_fraction"], delta)
                    empirical(row["rps_points"], 100 * delta / const["rps"])
        print(
            "Cross-study loss check passed for RPS, Pearson, mean error, and aggregate constant RPS/CE"
        )
    ps = []
    adj = []
    for contrast, row in new["primary"].items():
        a, b = contrast.split("_minus_")
        raw = estimates[a]["rps"]["value"] - estimates[b]["rps"]["value"]
        check(raw, row["rps"]["value"])
        check(100 * raw / estimates["constant"]["rps"]["value"], row["rps_points"]["value"])
        for metric in ["rps", "rps_points"]:
            assert row[metric] == new["conditional"]["paired"][contrast][metric]
        if row["p"] < 1:
            step = row["p"] * (new["test_resamples"] + 1) / 2
            check(step, round(step))
            assert step >= 1
        ps.append(row["p"])
        adj.append(row["holm_p"])
        assert row["positive_support"] == (raw > 0 and row["holm_p"] < 0.05)
        assert row["negative_support"] == (raw < 0 and row["holm_p"] < 0.05)
    for p, observed in zip(ps, adj):
        expected = min(1, max([u * (len(ps) - i) for i, u in enumerate(sorted(ps)) if u <= p]))
        check(expected, observed)
    primary = new["primary"]
    for m in ["rps", "rps_points"]:
        check(
            primary["constant_minus_rps"][m]["ci95"],
            -np.array(primary["rps_minus_gated_rps"][m]["ci95"])[::-1],
        )
        check(primary["constant_minus_gated_rps"][m]["ci95"], [0, 0])
    print(
        "All six raw differences, point gains, Holm values, signs and exact reverse contrasts verified"
    )
    print("Scope: numeric consistency only. The validation draws, human-vote losses,")
    print(
        "paired test loss resamples and nominal p-values require the original ballots for a full replay."
    )


if __name__ == "__main__":
    audit()
