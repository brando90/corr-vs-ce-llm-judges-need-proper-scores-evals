#!/usr/bin/env python3
"""Exp 101e (Descriptive 19/21/22-Set Sensitivity): Random-Effects Meta-Analysis Adding Exp 113A Unseen FRANK CNN/DM Frontier.

Preserves frozen 16-set, 18-set, 20-set, and 21-set Exp 101 outputs unchanged and computes:
  - unseen_19: 16 baseline sets + Exp 99 Arena 140k + Exp 100 XSumFaith + Exp 113A FRANK CNN/DM Frontier
               (19 strictly distinct datasets with ZERO seen-corpus reuse!)
  - dedup_21_frontier_hs2: unseen_19 + Exp 111 CodeSpec-A/B (All-11), replacing Exp 98 OW HelpSteer2 with Exp 112 Frontier-5 HelpSteer2
  - all_22: all 22 sets (18 + CodeSpec-A/B + Exp 112 Frontier-5 HelpSteer2 + Exp 113A FRANK CNN/DM Frontier)
"""
from __future__ import annotations

import json
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from run_exp101 import dl_hksj_meta, family_cluster  # noqa: E402

REPO = HERE.parents[2]
OUT = HERE.parent / "results"
E111_PATH = REPO / "experiments/111_multi_frontier_above_base_rate_codespec_human_ratings_selection_start_21Dec2026/results/exp111_results.json"
E112_PATH = REPO / "experiments/112_preregistered_multi_frontier_helpsteer2_model_output_selection_start_21Dec2026/results/exp112_results.json"
E113_PATH = REPO / "experiments/113_preregistered_multi_frontier_frank_cnndm_and_recal_downstream_start_22Dec2026/results/exp113a_results.json"


def _row_from_ci(exp: str, pool: str, set_name: str, family: str, verdict: str, sp: dict, pe: dict, lo_k="lo", hi_k="hi") -> dict:
    def mk(d):
        if lo_k in d and hi_k in d:
            lo, hi = float(d[lo_k]), float(d[hi_k])
        elif "ci95_lo" in d and "ci95_hi" in d:
            lo, hi = float(d["ci95_lo"]), float(d["ci95_hi"])
        else:
            lo, hi = float(d["ci95"][0]), float(d["ci95"][1])
        se = float(d["sd"]) if "sd" in d else (hi - lo) / (2.0 * 1.96)
        return {
            "mean": float(d["mean"]),
            "lo": lo,
            "hi": hi,
            "se": se,
            "se_source": "exact_bootstrap_sd" if "sd" in d else "ci95_width_div_3.92",
        }

    return {
        "exp": exp,
        "pool": pool,
        "domain": "llm_output",
        "set": set_name,
        "family": family,
        "verdict": verdict,
        "spearman": mk(sp),
        "pearson": mk(pe),
    }


def run_bundle(rows: list[dict], label: str) -> dict:
    out = {"k": len(rows), "subgroups": {}, "family_clustered": {}}
    subgroups = {
        label: rows,
        f"{label}_excl_humicroedit": [r for r in rows if r["set"] != "humicroedit"],
        "llm_output_only": [r for r in rows if r["domain"] == "llm_output"],
    }
    for comp in ("spearman", "pearson"):
        out["subgroups"][comp] = {}
        for name, sub in subgroups.items():
            y = np.array([r[comp]["mean"] for r in sub], dtype=float)
            se = np.array([r[comp]["se"] for r in sub], dtype=float)
            res = dl_hksj_meta(y, se)
            res["n_ci_above_0"] = int(sum(1 for r in sub if r[comp]["lo"] > 0))
            res["n_ci_below_0"] = int(sum(1 for r in sub if r[comp]["hi"] < 0))
            out["subgroups"][comp][name] = res
        yf, sef, fams = family_cluster(rows, comp)
        fres = dl_hksj_meta(yf, sef)
        fres["families"] = fams
        out["family_clustered"][comp] = fres
    return out


def main() -> int:
    m18 = json.loads((OUT / "meta_analysis_18sets_sensitivity.json").read_text(encoding="utf-8"))
    rows18 = list(m18["datasets"])
    assert len(rows18) == 18

    e111 = json.loads(E111_PATH.read_text(encoding="utf-8"))
    e112 = json.loads(E112_PATH.read_text(encoding="utf-8"))
    e113 = json.loads(E113_PATH.read_text(encoding="utf-8"))

    r_cs_a = _row_from_ci("Exp111", "multi_tier_11", "codespec_a_all11", "CodeSpec", "POSTHOC",
                          e111["within_pool"]["A__All11__m12"]["vs_spearman_nrps_sp"],
                          e111["within_pool"]["A__All11__m12"]["vs_pearson_nrps_sp"])
    r_cs_b = _row_from_ci("Exp111", "multi_tier_11", "codespec_b_all11", "CodeSpec", "POSTHOC",
                          e111["within_pool"]["B20__All11__m10"]["vs_spearman_nrps_sp"],
                          e111["within_pool"]["B20__All11__m10"]["vs_pearson_nrps_sp"])
    r_hs2_f5 = _row_from_ci("Exp112", "frontier_5", "helpsteer2_frontier5", "HelpSteer2", e112["headline_verdict_n100"],
                            e112["primary_frontier_all"]["100"]["vs_spearman_nrps_sp"],
                            e112["primary_frontier_all"]["100"]["vs_pearson_nrps_sp"])
    r_frank_f = _row_from_ci("Exp113A", f"frontier_{len(e113['usable_judges'])}", "frank_cnndm_frontier", "FRANK_CNNDM",
                             e113["headline_verdict_n100"],
                             e113["primary_as_is"]["100"]["vs_spearman_nrps_sp"],
                             e113["primary_as_is"]["100"]["vs_pearson_nrps_sp"])

    unseen_19 = rows18 + [r_frank_f]
    dedup_21 = [r for r in rows18 if r["set"] != "helpsteer2"] + [r_hs2_f5, r_cs_a, r_cs_b, r_frank_f]
    all_22 = rows18 + [r_cs_a, r_cs_b, r_hs2_f5, r_frank_f]

    summary = {
        "note": (
            "Descriptive 19/21/22-set meta-analysis sensitivities adding Exp 113A preregistered unseen FRANK CNN/DM "
            "multi-frontier study. unseen_19 has 19 strictly distinct datasets with zero seen-corpus reuse."
        ),
        "unseen_19": run_bundle(unseen_19, "unseen_19"),
        "dedup_21_frontier_hs2": run_bundle(dedup_21, "dedup_21_frontier_hs2"),
        "all_22": run_bundle(all_22, "all_22"),
    }
    out_p = OUT / "meta_analysis_22sets_sensitivity.json"
    out_p.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    for key in ("unseen_19", "dedup_21_frontier_hs2", "all_22"):
        print(f"=== {key} ===")
        for comp in ("spearman", "pearson"):
            s = summary[key]["subgroups"][comp][key]
            print(
                f"  {comp:8s}: DL={s['mu_re']:+.2f} [{s['ci_dl'][0]:+.2f},{s['ci_dl'][1]:+.2f}] "
                f"HKSJ=[{s['ci_hksj'][0]:+.2f},{s['ci_hksj'][1]:+.2f}] p={s['p_hksj']:.4f} "
                f"pos={s['n_pos']}/{s['k']} ci>0={s['n_ci_above_0']} ci<0={s['n_ci_below_0']}"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
