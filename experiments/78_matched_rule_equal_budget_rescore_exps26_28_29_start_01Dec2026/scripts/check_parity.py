#!/usr/bin/env python3
"""Experiment 78 (12-01-2026): parity of the re-implemented S1/S2 pipeline with the committed Experiment 26 and 28 numbers.

Compares results/parity_prior_experiments.csv (unfloored rps/ce/tvd, the convention of Exps 26/28) with
experiments/26_*/results/new5/scores.csv, experiments/26_*/results/exp21_recheck/scores.csv (full precision) and
experiments/28_*/results/scores_absolute.csv (6 decimals). Writes results/parity_check.json.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

EXP = Path(__file__).resolve().parents[1]
ROOT = EXP.parents[1]
E26 = next((ROOT / "experiments").glob("26_five_new_frontier_judges_*"))
E28 = next((ROOT / "experiments").glob("28_public_rating_sets_*"))
M26 = {"ce_fit": "ce_fit", "pearson_fit": "pearson_fit", "raw_judge": "identity", "uniform": "uniform", "train_hist": "train_hist"}
M28 = {"ce_fit": "ce", "pearson_fit": "pearson", "uniform": "uniform", "train_hist": "hist", "pearson_4bin_cal": "pcal"}


def main():
    mine = list(csv.DictReader(open(EXP / "results" / "parity_prior_experiments.csv")))
    ref26 = {}
    for sub in ("new5", "exp21_recheck"):
        for r in csv.DictReader(open(E26 / "results" / sub / "scores.csv")):
            ref26[(r["judge"], r["ratings_per_answer"], r["training_ratings"], r["method"], r["metric"])] = float(r["mean"])
    ref28 = {(r["dataset"], r["judge"], r["d"], r["B"], r["method"]): r for r in csv.DictReader(open(E28 / "results" / "scores_absolute.csv"))}
    out = {}
    for r in mine:
        for metric in ("rps", "ce", "tvd"):
            v = float(r[f"{metric}_unfloored"])
            if r["suite"] == "S1" and r["method"] in M26:
                k = (r["judge"], r["d"], r["B"], M26[r["method"]], metric)
                if k not in ref26:
                    continue
                key = f"Exp26|{r['method']}"
                diff = abs(v - ref26[k])
            elif r["suite"] == "S2" and r["method"] in M28:
                k = (r["dataset"], r["judge"], r["d"], r["B"], M28[r["method"]])
                key = f"Exp28|{r['method']}"
                diff = abs(v - float(ref28[k][metric]))
            else:
                continue
            s = out.setdefault(key, {"values_compared": 0, "max_abs_difference": 0.0, "above_5e-7": 0})
            s["values_compared"] += 1
            s["max_abs_difference"] = max(s["max_abs_difference"], diff)
            s["above_5e-7"] += diff > 5e-7
    note = ("Exp 28's file has 6 decimals, so differences up to 5e-7 are rounding. pearson_4bin_cal (Exp 28 'pcal') differs by up "
            "to about 5e-5 at small budgets; Exp 28's own lib28.run_set run on this host (numpy 2.5.5) reproduces the same value as "
            "this experiment (dices350, glm-5.3, d=5, B=10: 0.2630393 vs committed 0.263041), so the gap is a host/library "
            "difference in Exp 28's code path, not a difference between the two implementations.")
    rep = {"comparisons": dict(sorted(out.items())), "note": note}
    (EXP / "results" / "parity_check.json").write_text(json.dumps(rep, indent=1) + "\n")
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()
