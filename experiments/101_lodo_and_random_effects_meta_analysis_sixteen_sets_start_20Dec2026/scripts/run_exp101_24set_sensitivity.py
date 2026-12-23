#!/usr/bin/env python3
"""Exp 101g (Descriptive 24-Set & Dedup-20 Frontier Sensitivity): Adding Exp 117 HelpSteer3-Preference Frontier Pool.

Preserves all frozen prior Exp 101 outputs unchanged and computes:
  - dedup_20_frontier: 20 distinct datasets (dedup_19_frontier_arena_hs2 + unseen Exp 117 HelpSteer3-Preference Frontier)
  - all_24: all 24 datasets (all_23 + Exp 117 HelpSteer3-Preference Frontier)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from run_exp101_22set_sensitivity import _row_from_ci, run_bundle  # noqa: E402

REPO = HERE.parents[2]
OUT = HERE.parent / "results"
E111_PATH = REPO / "experiments/111_multi_frontier_above_base_rate_codespec_human_ratings_selection_start_21Dec2026/results/exp111_results.json"
E112_PATH = REPO / "experiments/112_preregistered_multi_frontier_helpsteer2_model_output_selection_start_21Dec2026/results/exp112_results.json"
E113_PATH = REPO / "experiments/113_preregistered_multi_frontier_frank_cnndm_and_recal_downstream_start_22Dec2026/results/exp113a_results.json"
E114_PATH = REPO / "experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/results/exp114_results.json"
E117_PATH = REPO / "experiments/117_preregistered_multi_frontier_helpsteer3_preference_and_prospective_diagnostic_start_22Dec2026/results/exp117_results.json"


def main() -> int:
    m18 = json.loads((OUT / "meta_analysis_18sets_sensitivity.json").read_text(encoding="utf-8"))
    rows18 = list(m18["datasets"])
    assert len(rows18) == 18

    e111 = json.loads(E111_PATH.read_text(encoding="utf-8"))
    e112 = json.loads(E112_PATH.read_text(encoding="utf-8"))
    e113 = json.loads(E113_PATH.read_text(encoding="utf-8"))
    e114 = json.loads(E114_PATH.read_text(encoding="utf-8"))
    e117 = json.loads(E117_PATH.read_text(encoding="utf-8"))

    r_cs_a = _row_from_ci(
        "Exp111", "multi_tier_11", "codespec_a_all11", "CodeSpec", "POSTHOC",
        e111["within_pool"]["A__All11__m12"]["vs_spearman_nrps_sp"],
        e111["within_pool"]["A__All11__m12"]["vs_pearson_nrps_sp"],
    )
    r_cs_b = _row_from_ci(
        "Exp111", "multi_tier_11", "codespec_b_all11", "CodeSpec", "POSTHOC",
        e111["within_pool"]["B20__All11__m10"]["vs_spearman_nrps_sp"],
        e111["within_pool"]["B20__All11__m10"]["vs_pearson_nrps_sp"],
    )
    r_hs2_f5 = _row_from_ci(
        "Exp112", "frontier_5", "helpsteer2_frontier5", "HelpSteer2", e112["headline_verdict_n100"],
        e112["primary_frontier_all"]["100"]["vs_spearman_nrps_sp"],
        e112["primary_frontier_all"]["100"]["vs_pearson_nrps_sp"],
    )
    r_frank_f = _row_from_ci(
        "Exp113A", f"frontier_{len(e113['usable_judges'])}", "frank_cnndm_frontier", "FRANK_CNNDM",
        e113["headline_verdict_n100"],
        e113["primary_as_is"]["100"]["vs_spearman_nrps_sp"],
        e113["primary_as_is"]["100"]["vs_pearson_nrps_sp"],
    )
    r_arena_f = _row_from_ci(
        "Exp114", f"frontier_{len(e114['pool_meta']['usable_judges'])}", "arena140k_frontier", "Arena140k",
        e114["headline_verdict_n100"],
        e114["primary_as_is"]["100"]["vs_spearman_nrps_sp"],
        e114["primary_as_is"]["100"]["vs_pearson_nrps_sp"],
    )
    r_hs3_f = _row_from_ci(
        "Exp117", f"frontier_{len(e117['pool_meta']['usable_judges'])}", "helpsteer3_pref_frontier", "HelpSteer3_Pref",
        e117["headline_verdict_n100"],
        e117["primary_as_is"]["100"]["vs_spearman_nrps_sp"],
        e117["primary_as_is"]["100"]["vs_pearson_nrps_sp"],
    )

    dedup_20 = [r for r in rows18 if r["set"] not in ("helpsteer2", "arena_140k")] + [r_hs2_f5, r_arena_f, r_frank_f, r_hs3_f]
    assert len(dedup_20) == 20
    all_24 = rows18 + [r_cs_a, r_cs_b, r_hs2_f5, r_frank_f, r_arena_f, r_hs3_f]
    assert len(all_24) == 24

    summary = {
        "note": (
            "Descriptive 20-set frontier-dedup and 24-set meta-analysis sensitivities adding Exp 117 preregistered "
            "HelpSteer3-Preference multi-frontier study."
        ),
        "dedup_20_frontier": run_bundle(dedup_20, "dedup_20_frontier"),
        "all_24": run_bundle(all_24, "all_24"),
    }
    out_p = OUT / "meta_analysis_24sets_sensitivity.json"
    out_p.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    for key in ("dedup_20_frontier", "all_24"):
        print(f"=== {key} ===")
        for comp in ("spearman", "pearson"):
            s = summary[key]["subgroups"][comp][key]
            print(f"  {comp:8s}: DL={s['mu_re']:+.2f} [{s['ci_dl'][0]:+.2f},{s['ci_dl'][1]:+.2f}] HKSJ p={s['p_hksj']:.4f} pos={s['n_pos']}/{s['k']} ci<0={s['n_ci_below_0']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
