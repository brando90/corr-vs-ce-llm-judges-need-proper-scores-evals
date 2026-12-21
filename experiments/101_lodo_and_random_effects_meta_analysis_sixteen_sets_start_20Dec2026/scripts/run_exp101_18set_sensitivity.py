#!/usr/bin/env python3
"""Exp 101b (Descriptive 18-Set Sensitivity): Random-Effects Meta-Analysis Adding Confirmed Exps 99 & 100.

Preserves the frozen 16-set Exp 101 outputs unchanged and adds a descriptive 18-set sensitivity
combining the 16 datasets (Exps 93 + 94 + 98) with the two newly completed preregistered
confirmatory LLM-output grading studies:
  - Exp 99 (Arena 140k human preference, 4,800 battles, CONFIRMED; qualifier: all judges below uniform base rate)
  - Exp 100 (XSumFaith summary factuality, 1,494 summaries / 396 articles, CONFIRMED; qualifier: all judges below in-sample base rate)

Note: Exp 98 remains INCONCLUSIVE and is NOT pooled into Exp 99 or Exp 100's standalone confirmatory verdicts.
This script computes purely descriptive random-effects (DL & HKSJ) sensitivity summaries across all 18 sets,
17 sets excluding Humicroedit, 14 analytic families, and the 5 LLM-output grading sets (Exps 98+99+100).
"""
from __future__ import annotations
import csv
import glob
import json
import math
from pathlib import Path
import numpy as np

from run_exp101 import dl_hksj_meta, family_cluster

REPO = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "results"
Z975 = 1.959963984540054


def load_confirmatory_row(exp: str, set_name: str, family: str, json_glob: str, key: str) -> dict:
    matches = sorted(glob.glob(str(REPO / json_glob)))
    assert len(matches) == 1, f"Expected 1 match for {json_glob}, got {matches}"
    d = json.load(open(matches[0]))
    assert d["decision"]["verdict"] == "CONFIRMED", f"{exp} verdict is not CONFIRMED"
    sp = d["selector_summary"][key]["diff"]["rps|spearman"]
    pe = d["selector_summary"][key]["diff"]["rps|pearson"]
    return {
        "exp": exp,
        "pool": "open_weight",
        "domain": "llm_output",
        "set": set_name,
        "family": family,
        "spearman": {
            "mean": float(sp["mean"]),
            "lo": float(sp["lo"]),
            "hi": float(sp["hi"]),
            "se": float((sp["hi"] - sp["lo"]) / (2.0 * Z975)),
            "se_source": "percentile_ci_width_over_2z975",
        },
        "pearson": {
            "mean": float(pe["mean"]),
            "lo": float(pe["lo"]),
            "hi": float(pe["hi"]),
            "se": float((pe["hi"] - pe["lo"]) / (2.0 * Z975)),
            "se_source": "percentile_ci_width_over_2z975",
        },
    }


def main() -> None:
    m16 = json.load(open(OUT / "meta_analysis_16sets.json"))
    rows16 = list(m16["datasets"])
    assert len(rows16) == 16

    row99 = load_confirmatory_row(
        "Exp99",
        "arena_140k",
        "Arena140k",
        "experiments/99_*/primary_analysis/primary_results.json",
        "arena",
    )
    row100 = load_confirmatory_row(
        "Exp100",
        "xsumfaith",
        "XSumFaith",
        "experiments/100_*/primary_analysis/primary_results.json",
        "xsumfaith",
    )
    rows18 = rows16 + [row99, row100]

    subgroups = {
        "all_18": rows18,
        "all_17_excl_humicroedit": [r for r in rows18 if r["set"] != "humicroedit"],
        "all_16_excl_humicroedit_summeval": [
            r for r in rows18 if r["set"] not in ("humicroedit", "summeval_consistency")
        ],
        "llm_output_all_5": [r for r in rows18 if r["domain"] == "llm_output"],
        "open_weight_all_9": [r for r in rows18 if r["pool"] == "open_weight"],
    }

    summary = {
        "note": (
            "Descriptive 18-set sensitivity pooling frozen Exp 101 (16 sets) with standalone "
            "preregistered confirmatory Exp 99 (Arena 140k) and Exp 100 (XSumFaith). "
            "Exp 98 remains INCONCLUSIVE and is never pooled into Exp 99/100 confirmatory verdicts."
        ),
        "datasets": rows18,
        "subgroups": {},
        "family_clustered_14": {},
    }

    for comp in ["spearman", "pearson"]:
        summary["subgroups"][comp] = {}
        for name, sub in subgroups.items():
            y = np.array([r[comp]["mean"] for r in sub], dtype=float)
            se = np.array([r[comp]["se"] for r in sub], dtype=float)
            res = dl_hksj_meta(y, se)
            res["n_ci_above_0"] = int(sum(1 for r in sub if r[comp]["lo"] > 0))
            res["n_ci_below_0"] = int(sum(1 for r in sub if r[comp]["hi"] < 0))
            summary["subgroups"][comp][name] = res

        yf, sef, fams = family_cluster(rows18, comp)
        fres = dl_hksj_meta(yf, sef)
        fres["families"] = fams
        summary["family_clustered_14"][comp] = fres

    (OUT / "meta_analysis_18sets_sensitivity.json").write_text(json.dumps(summary, indent=2))

    with open(OUT / "per_dataset_18sets.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["exp", "pool", "domain", "family", "set", "sp_mean", "sp_lo", "sp_hi", "sp_se", "pe_mean", "pe_lo", "pe_hi", "pe_se"])
        for r in rows18:
            w.writerow([
                r["exp"], r["pool"], r["domain"], r["family"], r["set"],
                f"{r['spearman']['mean']:.3f}", f"{r['spearman']['lo']:.3f}", f"{r['spearman']['hi']:.3f}", f"{r['spearman']['se']:.3f}",
                f"{r['pearson']['mean']:.3f}", f"{r['pearson']['lo']:.3f}", f"{r['pearson']['hi']:.3f}", f"{r['pearson']['se']:.3f}",
            ])

    for comp in ["spearman", "pearson"]:
        print(f"\n=== {comp.upper()} 18-SET DESCRIPTIVE SENSITIVITY ===")
        for name, res in summary["subgroups"][comp].items():
            print(
                f"  {name:34s} k={res['k']:2d} eq={res['eq_mean']:6.2f} med={res['eq_median']:5.2f} "
                f"DL={res['mu_re']:5.2f} [{res['ci_dl'][0]:5.2f},{res['ci_dl'][1]:5.2f}] p={res['p_dl']:.3g} "
                f"HKSJ=[{res['ci_hksj'][0]:5.2f},{res['ci_hksj'][1]:5.2f}] p={res['p_hksj']:.4f} "
                f"PI=[{res['pi95'][0]:5.2f},{res['pi95'][1]:5.2f}] pos={res['n_pos']}/{res['k']} CI>0:{res['n_ci_above_0']} CI<0:{res['n_ci_below_0']}"
            )
        fc = summary["family_clustered_14"][comp]
        print(
            f"  {'FAMILY_CLUSTERED (14 families)':34s} k={fc['k']:2d} eq={fc['eq_mean']:6.2f} med={fc['eq_median']:5.2f} "
            f"DL={fc['mu_re']:5.2f} [{fc['ci_dl'][0]:5.2f},{fc['ci_dl'][1]:5.2f}] p={fc['p_dl']:.3g} "
            f"HKSJ=[{fc['ci_hksj'][0]:5.2f},{fc['ci_hksj'][1]:5.2f}] p={fc['p_hksj']:.4f}"
        )


if __name__ == "__main__":
    main()
