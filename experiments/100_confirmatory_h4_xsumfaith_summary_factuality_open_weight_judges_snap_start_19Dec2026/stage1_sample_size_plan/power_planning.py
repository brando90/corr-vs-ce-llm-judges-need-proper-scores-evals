#!/usr/bin/env python3
"""Exp 100 planning (12-19-2026, revised 12-21-2026 after the independent review): what the fixed design can and cannot say about power. CPU only; no data, no judge output.

POWER IS UNKNOWN, roughly 0 to 1. It is driven mainly by how much the 7 judges differ in CALIBRATION (a constant shift in P(factual)), which only RPS sees; the
correlation selectors see ranking only. Nothing below is a bound or a prediction. The sample is fixed by the release (396 analysis articles), not chosen.

Part 1, `normal_approximation_one_arbitrary_scenario`: the earlier normal approximation (396 articles, one Holm family of two, weaker test at raw p <= 0.025) that
transplants the two Exp 98 MT-Bench effects, measured in RPS skill points on MT-Bench (base-rate RPS about 0.24), with SE_new = SE_98 / sqrt(r * 396 / 64).
It is ONE arbitrary scenario, NOT a bound: skill points divide by the base-rate RPS, which is about 0.094 here, so the same absolute regret is about 2.5 times larger
in points, and it ignores calibration heterogeneity entirely.

Part 2, `calibration_scenarios`: synthetic datasets (1,584 synthetic tasks, 4 per article, about 10% factual votes, 7 judges) run through the REGISTERED selector code
(run_exp100.run_selector_bootstrap: the same article bootstrap, article-disjoint splits, one drawn vote per labeled task, n = 100) at a reduced size (100 replicates x 20 splits
instead of 1,000 x 50, 3 synthetic datasets per scenario). Scenarios: judges that differ in calibration offsets only (equal discrimination), with a moderate and a wide spread of
offsets; judges that differ in discrimination only (equal offset); identical judges (null). The effect in RPS skill points grows from about 0 (identical judges) through a few points
(discrimination only) to several times that when the offsets are spread (and more the wider the spread), while the calibration-controlled secondary (intercept-recalibrated selection) removes
most of the calibration-driven gap. So the effect, and with it the power, depends on the calibration spread of the 7 real judges, which nobody knows before the pilot (and the pilot never sees the
analysis votes); power can be anywhere from about 0 to about 1. The synthetic generator is an invention for illustration. At the reduced resolution (20 splits per replicate, 100 replicates) the
intervals are wider than the registered 50 splits x 1,000 replicates would give, so `verdict_at_reduced_resolution` is only a rough indicator and is NOT a power estimate.
Output: power_planning.json. Run: python3 power_planning.py (from this folder; needs numpy and scipy)."""
import json, sys
from math import erf, sqrt
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import exp100_lib as L
import run_exp100 as R

phi = lambda z: 0.5 * (1 + erf(z / sqrt(2)))
z_crit = 2.2414

STATEMENT = ("Power is unknown, roughly 0 to 1. It is driven mainly by calibration heterogeneity among the 7 judges, which only RPS selection can see. "
             "Neither part of this file is a bound or a prediction; INCONCLUSIVE is a possible outcome, not a likely one and not an unlikely one.")


def part1():
    cells = {"MT-Bench vs Pearson": (1.74, 2.08), "MT-Bench vs Spearman": (2.53, 2.74)}
    out = {}
    for name, (eff, se) in cells.items():
        for r in (1.0, 0.2, 0.05):
            for frac in (1.0, 0.5):
                se_new = se / sqrt(r * 396 / 64)
                z = frac * eff / se_new
                out[f"{name} | r={r} | effect x{frac}"] = dict(effect=round(frac * eff, 3), se_new=round(se_new, 3), power=round(phi(z - z_crit) + phi(-z - z_crit), 3))
    return out


# synthetic generator: judge logit P(factual) = b_j + d_j * z_i + article effect + noise; z_i = summary is truly factual (10%); 3 votes, yes with prob 0.85 if z else 0.02
SCENARIOS = {
    "calibration_shift: equal discrimination d=1.5, offsets b spread": dict(b=[-4.5, -4.0, -3.5, -3.0, -2.5, -2.0, -1.0], d=[1.5] * 7),
    "calibration_shift_wide: equal discrimination d=1.5, offsets b spread widely": dict(b=[-6.0, -4.5, -3.5, -3.0, -2.0, -1.0, 0.0], d=[1.5] * 7),
    "equal_offset_different_discrimination: b=-3.2, d spread": dict(b=[-3.2] * 7, d=[0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0]),
    "null_identical_judges: b=-3.2, d=1.5": dict(b=[-3.2] * 7, d=[1.5] * 7),
}
N_ART, PER_ART, P_FACT, REPS, SPLITS, N_DATASETS = 396, 4, 0.10, 100, 20, 3


def synth(b, d, seed):
    rng = np.random.default_rng(seed)
    n = N_ART * PER_ART
    groups = np.repeat([f"a{i:03d}" for i in range(N_ART)], PER_ART)
    z = (rng.random(n) < P_FACT)
    yes = rng.binomial(3, np.where(z, 0.85, 0.02))
    C = np.stack([3 - yes, yes], 1).astype(float)
    art = rng.normal(0, 0.5, N_ART)[np.repeat(np.arange(N_ART), PER_ART)]
    s = np.asarray(b)[None, :] + np.asarray(d)[None, :] * z[:, None] + art[:, None] + rng.normal(0, 1.0, (n, len(b)))
    p1 = 1 / (1 + np.exp(-s))
    P = L.floor_probs(np.stack([1 - p1, p1], -1))
    return R.prepare_set(P, C, groups)


def part2(workers=1):
    out = {}
    for name, par in SCENARIOS.items():
        rows = []
        for k in range(N_DATASETS):
            data = {L.PRIMARY_SET: synth(par["b"], par["d"], 910000 + k)}
            boot = R.run_selector_bootstrap(data, sets=(L.PRIMARY_SET,), reps=REPS, splits=SPLITS, n=100, seed=20261412 + k, workers=workers)
            summ = R.summarize(boot)
            cells = R.primary_cells(summ)
            row = {c: {k2: round(v, 3) for k2, v in cells[(L.PRIMARY_SET, c)].items()} for c in R.COMPARATORS}
            row["verdict_at_reduced_resolution"] = L.verdict(cells)
            sec = summ[L.PRIMARY_SET].get("secondary", {})
            row["recalibrated_diff_mean"] = {c: round(sec["recal_rps"]["diff"][c]["mean"], 3) for c in R.COMPARATORS} if sec else None
            rows.append(row)
        out[name] = dict(judge_offsets_b=par["b"], judge_discrimination_d=par["d"], datasets=rows)
    return out


if __name__ == "__main__":
    res = dict(statement=STATEMENT,
               normal_approximation_one_arbitrary_scenario=dict(note="ONE arbitrary scenario, NOT a bound: Exp 98 MT-Bench effects in skill points (base-rate RPS about 0.24) transplanted to a set whose base-rate RPS is about 0.094; ignores calibration heterogeneity",
                                                               cells=part1()),
               calibration_scenarios=dict(note="synthetic illustration through the registered selector code at reduced size; effect and interval in RPS skill points (positive favors RPS selection); not a prediction",
                                          design=dict(articles=N_ART, tasks_per_article=PER_ART, factual_share=P_FACT, replicates=REPS, splits_per_replicate=SPLITS, n_labeled=100,
                                                      synthetic_datasets_per_scenario=N_DATASETS, margin_points=L.MARGIN_POINTS),
                                          scenarios=part2(workers=int(sys.argv[1]) if len(sys.argv) > 1 else 1)))
    json.dump(res, open(HERE / "power_planning.json", "w"), indent=1)
    print(STATEMENT)
    print("\nPart 1 (one arbitrary scenario, not a bound):")
    for k, v in res["normal_approximation_one_arbitrary_scenario"]["cells"].items():
        print(f"{k:55s} effect {v['effect']:6.2f}  SE {v['se_new']:5.2f}  normal-approximation power {v['power']:.2f}")
    print("\nPart 2 (synthetic calibration scenarios, registered selector code, reduced size):")
    for name, sc in res["calibration_scenarios"]["scenarios"].items():
        print(name)
        for r in sc["datasets"]:
            print("   " + "; ".join(f"{c}: {r[c]['mean']:.2f} [{r[c]['lo']:.2f}, {r[c]['hi']:.2f}]" for c in R.COMPARATORS) + f"; {r['verdict_at_reduced_resolution']}; recalibrated diff {r['recalibrated_diff_mean']}")
