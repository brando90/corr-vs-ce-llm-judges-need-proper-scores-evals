#!/usr/bin/env python3
"""Check deployment appendix tables and claims against 137, 139 and 141 summaries.

Reads only three aggregate JSON exports and the named LaTeX section. Recomputes
signed gains, Holm corrections and decision flags. Bootstrap intervals and
unadjusted tails are recorded inputs, not a fresh resampling of observations.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import re
import sys

PAPER = Path(__file__).resolve().parents[1]
REPO = PAPER.parents[1]
TEX = PAPER / "sections/C_deployment.tex"
PANELS = {
    137: {
        "humicroedit": "Humicroedit",
        "helpsteer2": "HelpSteer2",
        "helpsteer3": "HelpSteer3",
        "frank": "FRANK",
    },
    139: {"xsumfaith": "XSumFaith", "frank": "FRANK", "arena": "Arena"},
    141: {
        "humicroedit": "Humicroedit",
        "helpsteer2": "HelpSteer2",
        "helpsteer3": "HelpSteer3",
        "frank_frontier": "Frontier FRANK",
        "xsumfaith": "XSumFaith",
        "frank_open": "Open-weight FRANK",
    },
}
TARGET = "calibrated_proper_fallback"
ALWAYS = "calibrated_proper"
SELECTORS = (
    "calibrated_mean_error_fallback",
    "calibrated_spearman_fallback",
    "calibrated_pearson_fallback",
)
SEPARATE = "separate60_40"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load(repo=REPO):
    out = {}
    for n in PANELS:
        choices = [
            p
            for mask in (f"{n}_*", f"exp{n}")
            for p in (repo / "experiments").glob(f"{mask}/results{n}.json")
        ]
        require(len(choices) == 1, f"Expected exactly one results{n}.json, found {len(choices)}")
        out[n] = json.loads(choices[0].read_text(encoding="utf-8"))
    return out


def near(value, expected, key):
    require(
        math.isclose(value, expected, rel_tol=0, abs_tol=1e-10),
        f"{key}: expected {expected}, found {value}",
    )


def loss(panel, key):
    return panel["policies"][key]["loss"]["estimate"]


def gain(panel, key):
    return panel["target_gain_sp"][key]


def interval(record, reverse=False):
    lo, hi = record["ci95"]
    if reverse:
        lo, hi = -hi, -lo
    return f"[{lo:.2f},{hi:.2f}]"


def check_family(data, names, keys, target, reference, count):
    """Rebuild the step-down adjustment within exactly the registered family."""
    rows = []
    for name in names:
        panel = data["panels"][name]
        for k in keys:
            row = gain(panel, k)
            label = f"{name} {k}"
            expected = 100 * (loss(panel, k) - loss(panel, target)) / loss(panel, reference)
            near(row["estimate"], expected, label + " signed gain")
            lo, hi = row["ci95"]
            require(math.isfinite(lo) and math.isfinite(hi) and lo <= hi, label + " invalid interval")
            p = row["p"]
            require(0 < p <= 1, label + " invalid tail probability")
            if p < 1:
                near(p * 10001 / 2, round(p * 10001 / 2), label + " bootstrap resolution")
            rows.append((p, label, row))
    require(len(rows) == count, "Wrong Holm family size")
    adjusted = 0.0
    for rank, (p, label, row) in enumerate(sorted(rows, key=lambda entry: entry[0])):
        adjusted = min(1.0, max(adjusted, (count - rank) * p))
        near(row["p_holm"], adjusted, label + " Holm p")
        require(row["positive"] is (row["estimate"] > 0 and adjusted < 0.05), label + " decision")


def check_aggregates(data):
    for n, panels in PANELS.items():
        d = data[n]
        require(set(panels) == set(d["panels"]), f"{n} panel inventory")
        cfg = d["config"] if n == 141 else d
        require(cfg["draws"] == 2000 and cfg["bootstrap"] == 10000, f"{n} draw counts")
        if n != 141:
            require(cfg["votes_per_draw"] == 100 and cfg["folds"] == 5, f"{n} design")
            require(
                d["target"] == TARGET and d["primary"] == [ALWAYS, "constant", *SELECTORS],
                f"{n} primary policies",
            )
            require(
                d["selectors"] == ["proper", "mean_error", "spearman", "pearson"],
                f"{n} selector count",
            )
            require(
                len(cfg["grid"]) == 9
                and set(map(tuple, cfg["grid"]))
                == {(a, b) for a in (0.5, 1, 2) for b in (-0.5, 0, 0.5)},
                f"{n} grid",
            )
        else:
            require(
                [cfg["choice_votes"], cfg["acceptance_votes"]] == [60, 40]
                and d["holm_tests"] == 18
                and cfg["policies"] == [SEPARATE, "reuse100", "constant100", "always60"],
                "141 design",
            )
        for name, p in d["panels"].items():
            for policy, row in p["policies"].items():
                require(
                    0 <= row["deployed"] <= cfg["draws"]
                    and row["deployed"] + row["fallback"] == cfg["draws"]
                    and 0 <= loss(p, policy) <= 1,
                    f"{n} {name} {policy} counts/loss",
                )
                if "deployed_by_judge" in row:
                    require(
                        sum(row["deployed_by_judge"]) == row["deployed"],
                        f"{n} {name} deployments by judge",
                    )
            if n == 141:
                old = data[139 if name in ("xsumfaith", "frank_open") else 137]["panels"][
                    name.split("_")[0]
                ]
                require(
                    all(
                        old[k] == p[k]
                        for k in ("test_groups", "test_items", "test_votes", "judges", "missing")
                    )
                    and all(
                        old["inputs_sha256"][k] == p["inputs_sha256"][k]
                        for k in ("validation_mask", "forecasts", "counts")
                    ),
                    f"141 {name} altered panel",
                )
                require(p["test_votes"] > p["test_items"], "141 single-vote panel")
    families = data[139]["holm_families"]
    require(
        families == {"multi_vote": ["xsumfaith", "frank"], "single_vote_diagnostic": ["arena"]},
        "139 family assignments",
    )
    for n, names, count in (
        (137, PANELS[137], 20),
        (139, families["multi_vote"], 10),
        (139, families["single_vote_diagnostic"], 5),
    ):
        check_family(data[n], names, data[n]["primary"], TARGET, "constant", count)
    check_family(
        data[141], PANELS[141], data[141]["config"]["policies"][1:], SEPARATE, "constant100", 18
    )


def normalize(text):
    return " ".join(
        text.replace("~", " ").replace("$", "").replace(r"\;", " ").replace(r"\%", "%").split()
    )


def claims(text, *phrases):
    for phrase in phrases:
        needle = normalize(phrase)
        require(text.count(needle) == 1, f"Missing or duplicated deployment claim: {needle}")


def section_and_table(tex, n, data):
    """Scope both row order and prose to the experiment's own numbered paragraph."""
    parts = re.split(r"\\(?:paragraph|section)\{[^{}]*\((\d{3})\)[^{}]*\}", tex)
    require(parts[1::2].count(str(n)) == 1, f"Expected one heading for {n}")
    body = parts[2 + 2 * parts[1::2].index(str(n))]
    body = re.split(r"\\(?:section|subsection)\{", body, maxsplit=1)[0]
    tables = re.findall(r"\\begin\{tabular\}\{[^{}]*\}(.*?)\\end\{tabular\}", body, re.S)
    require(len(tables) == 1, f"{n} table count")
    actual = []
    for row in re.sub(r"\\(?:toprule|midrule|bottomrule)\b", "", tables[0]).split(r"\\"):
        if row.strip():
            actual.append([normalize(c) for c in row.split("&")])
    expected = [
        (
            ["Panel", "Deployments", "Gain over reuse", "Adjusted p"]
            if n == 141
            else [
                "Panel",
                "Test items",
                "Groups",
                "Deployments",
                "With fallback",
                "Always deploy",
                "Constant",
            ]
        )
    ]
    for name, label in PANELS[n].items():
        p = data["panels"][name]
        if n == 141:
            r = gain(p, "reuse100")
            expected.append(
                [
                    label,
                    f"{p['policies'][SEPARATE]['deployed']:,}",
                    f"{r['estimate']:+.2f} {interval(r)}",
                    f"{r['p_holm']:.4f}",
                ]
            )
        else:
            expected.append(
                [
                    label,
                    f"{p['test_items']:,}",
                    f"{p['test_groups']:,}",
                    f"{p['policies'][TARGET]['deployed']:,}",
                    *(f"{loss(p,k):.5f}" for k in (TARGET, ALWAYS, "constant")),
                ]
            )
    require(len(actual) == len(expected), f"{n} table row count")
    for row, ref in zip(actual, expected):
        require(row == ref, f"{n} table expected {ref}, got {row}")
    return normalize(body.replace(tables[0], ""))


def check137(text, d):
    panels = d["panels"]
    hu, hs2, hs3, fr = (panels[k] for k in PANELS[137])
    require([len(p["judges"]) for p in (hu, hs2, hs3, fr)] == [7, 5, 6, 6], "137 roster sizes")
    require([p["threshold"] for p in (hu, hs2, hs3, fr)] == [2, 3, 4, 1], "137 event thresholds")
    maps = hu["validation_diagnostics"]["refit_map_counts_by_judge"]
    require(
        len(maps) == 7
        and all(len(row) == 9 and min(row) >= 0 and sum(row) == d["draws"] for row in maps)
        and len({tuple(row) for row in maps}) == 1
        and max(maps[0]) == d["draws"]
        and d["grid"][maps[0].index(d["draws"])][0] in (0.5, 2.0),
        "Humicroedit boundary claim",
    )
    require(
        all(hu["policies"][key]["fallback"] == d["draws"] for key in (TARGET, *SELECTORS)),
        "Humicroedit universal fallback",
    )
    require(
        all(gain(p, k)["p_holm"] >= 0.05 for p in panels.values() for k in SELECTORS),
        "137 no selector differences after Holm",
    )
    cost = gain(hu, ALWAYS)
    a, b, c = (gain(p, "constant") for p in (hs2, hs3, fr))
    require(all(g["positive"] and g["p_holm"] < 0.01 for g in (a, b, c)), "137 gains over constant")
    require(hs2["test_groups"] == 10, "HelpSteer2 test blocks")
    claims(
        text,
        "2,000 draws from the validation items",
        "one human vote on each of 100 distinct items",
        "groups into five folds",
        "nine cumulative-logit maps on four folds",
        "Slopes were 0.5,1,2 and shifts -0.5,0,0.5",
        "lower than the constant's by more than 10^{-12}",
        "constant on all 100 votes",
        "test RPS (0 to 1, lower is better)",
        "uses of the selected judge out of 2,000",
        "seven open-weight judges on Humicroedit and five, six and six",
        "paired 95% percentile intervals from 10,000 resamples of whole test groups, conditional on each split and the validation draws",
        "two-sided inclusive bootstrap tails and Holm correction over 20 comparisons",
        "Only ten test blocks support the HelpSteer2 interval",
        f"always deploying the chosen judge cost {cost['estimate']:.2f} points more than fallback {interval(cost)} (adjusted p={cost['p_holm']:.4f}), in units of 1% of constant risk",
        "All seven judges reached the same boundary of the recalibration grid in every refit",
        f"the RPS selector saved {a['estimate']:.2f} points over the constant on HelpSteer2 {interval(a)}, {b['estimate']:.2f} on HelpSteer3 {interval(b)} and {c['estimate']:.2f} on FRANK {interval(c)} (all adjusted p<0.01)",
        "None of 12 comparisons against the other selectors with the same fallback passed Holm correction",
        "All four selectors fell back on every Humicroedit draw",
        f"funniness rating of at least two, the area under the receiver operating characteristic curve fell from {hu['policies'][ALWAYS]['auc']:.3f} to {hu['policies'][TARGET]['auc']:.3f} with fallback",
        "The area and the following event-rate errors are descriptive",
        f"On HelpSteer2, mean absolute error in the fraction rating helpfulness at least three was {hs2['policies'][TARGET]['pass_error_pp']:.2f} percentage points for the selected judge and {hs2['policies']['constant']['pass_error_pp']:.2f} for the constant",
        f"On HelpSteer3, mean absolute error in the fraction preferring the second answer was {hs3['policies'][TARGET]['pass_error_pp']:.2f} and {hs3['policies']['constant']['pass_error_pp']:.2f} points respectively",
    )


def check139(text, d):
    x, f, a = (d["panels"][k] for k in PANELS[139])
    require(all(len(p["judges"]) == 7 for p in (x, f, a)), "139 roster size")
    require(
        all(p["test_votes"] > p["test_items"] and not p["single_vote_diagnostic"] for p in (x, f))
        and a["single_vote_diagnostic"]
        and a["test_votes"] == a["test_items"]
        and a["validation_votes"] == a["validation_items"],
        "139 diagnostic scope",
    )
    for p in (x, f):
        require(
            p["threshold"] == 1
            and all(
                p["policies"][k]["selected_judge_differs_from_proper"] == 0
                for k in ("calibrated_mean_error", SELECTORS[0])
            ),
            "139 binary mean-error agreement",
        )
    xp, fp = x["policies"][TARGET], f["policies"][TARGET]
    require(fp["fallback"] == fp["rejected_better_than_constant"], "139 all FRANK rejections")
    xc = gain(x, "constant")
    fa, fc, fs, fr = (gain(f, k) for k in (ALWAYS, "constant", *SELECTORS[1:]))
    aa, ac, asp, ap = (gain(a, k) for k in (ALWAYS, "constant", *SELECTORS[1:]))
    require(xc["estimate"] < 0 and xc["p_holm"] > 0.05 and xc["ci95"][1] < 0, "139 XSumFaith result")
    require(
        fa["estimate"] < 0 and fa["p_holm"] < 0.05 and all(g["positive"] for g in (fc, fs, fr)),
        "139 FRANK directions",
    )
    require(aa["positive"] and all(g["estimate"] < 0 for g in (ac, asp, ap)), "139 Arena directions")
    near(fs["p_holm"], fr["p_holm"], "139 FRANK shared adjusted p")
    for g in (ac, asp, ap):
        near(aa["p_holm"], g["p_holm"], "139 Arena shared adjusted p")
    claims(
        text,
        "same five-fold rule to seven open-weight judges on three other previously studied panels",
        "2,000 validation draws of 100 votes and one fixed test split",
        "whole test articles or prompts 10,000 times for paired pointwise 95% percentile intervals conditional on that split and those draws",
        "lower is better) for the calibrated RPS selector, with and without fallback, and the constant",
        f"On XSumFaith's hallucination-flagged summaries, the retained judge lost to the constant in {xp['deployed_worse_than_constant']:,} of {xp['deployed']:,} deployments",
        f"gain over the constant was {xc['estimate']:.2f} points {interval(xc)} in units of 1% of constant loss (Holm-adjusted p={xc['p_holm']:.4f} across ten multi-vote tests)",
        f"On all {fp['fallback']} FRANK draws that triggered fallback, the rejected judge would have beaten the constant",
        f"Allowing fallback increased loss by {-fa['estimate']:.2f} points {interval(fa,True)} relative to always deploying the selected judge (p={fa['p_holm']:.4f})",
        f"saved {fc['estimate']:.2f} points over the constant {interval(fc)} (p={fc['p_holm']:.4f}) and {fs['estimate']:.2f} and {fr['estimate']:.2f} over Spearman and Pearson selection with fallback (both p={fs['p_holm']:.4f})",
        "On both binary panels, mean squared error and RPS picked the same judges",
        f"On FRANK the mean absolute error in the factual vote rate was {fp['pass_error_pp']:.2f} percentage points with fallback and {f['policies']['constant']['pass_error_pp']:.2f} for the constant",
        "Arena has one vote per battle and serves only as a diagnostic",
        f"Fallback reduced loss by {aa['estimate']:.2f} points over always deploying but still cost {-ac['estimate']:.2f} points against the constant and {-asp['estimate']:.2f} and {-ap['estimate']:.2f} against Spearman and Pearson with fallback (all adjusted p={aa['p_holm']:.4f} in a separate five-test family)",
    )


def check141(text, d):
    panels = d["panels"]
    xp = panels["xsumfaith"]["policies"][SEPARATE]
    h = panels["helpsteer3"]
    require(
        [k for k, p in panels.items() if gain(p, "reuse100")["estimate"] > 0] == ["xsumfaith"]
        and gain(panels["xsumfaith"], "reuse100")["positive"],
        "141 only positive gain over reuse",
    )
    a = h["policies"]["always60"]
    require(
        h["policies"][SEPARATE]["fallback"] == a["action_differs"] == a["target_harms"] == 1
        and a["target_helps"] == 0,
        "141 single HelpSteer3 rejection",
    )
    cost = -gain(h, "always60")["estimate"]
    require(cost > 0, "141 direction of single rejection")
    claims(
        text,
        "same six multi-vote panels and fixed test groups",
        "2,000 draws we assigned validation groups to two disjoint parts before sampling 60 and 40 distinct items respectively, one vote per item",
        "five-fold ranked probability score (RPS) on the first 60 votes",
        "On the other 40 we compared this fixed judge with the constant fitted to the first 60",
        "kept the judge unchanged if it won and otherwise used the marginal of all 100 votes",
        "identical 100 votes for both five-fold selection and acceptance, then refit on all 100",
        "Deployments count uses of the selected judge under separate acceptance",
        "Gain subtracts that policy's mean test RPS from the reuse policy's, in units of 1% of the 100-vote constant's loss",
        "Paired 95% percentile intervals use 10,000 resamples of whole test groups, conditional on the fixed splits and validation draws",
        "Holm correction covers 18 comparisons, including the constant and always deploying the 60-vote choice",
        f"On XSumFaith, the only gain over reuse, {xp['deployed_worse']} of {xp['deployed']} deployments still lost to the constant",
        f"On HelpSteer3, just one rejection accounted for the full {cost:.3f}-point cost relative to always deploying the 60-vote choice",
        "The intervals omit variation in how often such a rejection occurs",
        "exploratory comparison cannot isolate the effect of reuse",
    )


def verify(tex, data):
    check_aggregates(data)
    tex = re.sub(r"(?<!\\)%[^\n]*", "", tex)
    for n, check in ((137, check137), (139, check139), (141, check141)):
        body = section_and_table(tex, n, data[n])
        check(body, data[n])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tex", type=Path, default=TEX)
    parser.add_argument("--repo", type=Path, default=REPO)
    args = parser.parse_args()
    try:
        verify(args.tex.read_text(encoding="utf-8"), load(args.repo))
    except (OSError, ValueError, KeyError, IndexError, ArithmeticError, TypeError) as exc:
        print(f"FAIL deployment: {exc}", file=sys.stderr)
        return 1
    print(
        "PASS deployment 137/139/141: 13 table rows, scoped prose, 53 signed gains and four Holm families."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
