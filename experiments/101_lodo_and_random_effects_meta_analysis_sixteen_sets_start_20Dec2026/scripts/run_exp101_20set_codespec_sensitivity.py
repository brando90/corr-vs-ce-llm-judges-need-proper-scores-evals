#!/usr/bin/env python3
"""Exp 101c (Descriptive 20-Set Sensitivity): Random-Effects Meta-Analysis Adding Exp 111 CodeSpec-A & CodeSpec-B.

Preserves frozen 16-set and 18-set Exp 101 outputs unchanged and computes purely descriptive
DerSimonian-Laird (DL) and HKSJ random-effects sensitivities when appending Exp 111's two
post hoc task-disjoint model-output code-specification human-rating sets (`CodeSpec-A` and
`CodeSpec-B` clean `S20`) under both `All-11` (multi-tier) and `Frontier-4` (3-company frontier) pools.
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


def row_from_exp111(e111: dict, cell_key: str, set_name: str, pool_label: str) -> dict:
    c = e111["within_pool"][cell_key]
    sp = c["vs_spearman_nrps_sp"]
    pe = c["vs_pearson_nrps_sp"]
    return {
        "exp": "Exp111",
        "pool": pool_label,
        "domain": "llm_output",
        "set": set_name,
        "family": "CodeSpec",
        "verdict": "POSTHOC",
        "spearman": {
            "mean": float(sp["mean"]),
            "lo": float(sp["ci95"][0]),
            "hi": float(sp["ci95"][1]),
            "se": float(sp["sd"]),
            "se_source": "exact_bootstrap_sd",
        },
        "pearson": {
            "mean": float(pe["mean"]),
            "lo": float(pe["ci95"][0]),
            "hi": float(pe["ci95"][1]),
            "se": float(pe["sd"]),
            "se_source": "exact_bootstrap_sd",
        },
    }


def run_variant(rows18: list[dict], extra_rows: list[dict]) -> dict:
    rows20 = rows18 + extra_rows
    subgroups = {
        "all_20": rows20,
        "all_19_excl_humicroedit": [r for r in rows20 if r["set"] != "humicroedit"],
        "llm_output_all_7": [r for r in rows20 if r["domain"] == "llm_output"],
    }
    out = {"subgroups": {}, "family_clustered_15": {}}
    for comp in ("spearman", "pearson"):
        out["subgroups"][comp] = {}
        for name, sub in subgroups.items():
            y = np.array([r[comp]["mean"] for r in sub], dtype=float)
            se = np.array([r[comp]["se"] for r in sub], dtype=float)
            res = dl_hksj_meta(y, se)
            res["n_ci_above_0"] = int(sum(1 for r in sub if r[comp]["lo"] > 0))
            res["n_ci_below_0"] = int(sum(1 for r in sub if r[comp]["hi"] < 0))
            out["subgroups"][comp][name] = res
        yf, sef, fams = family_cluster(rows20, comp)
        fres = dl_hksj_meta(yf, sef)
        fres["families"] = fams
        out["family_clustered_15"][comp] = fres
    return out


def main() -> int:
    m18 = json.loads((OUT / "meta_analysis_18sets_sensitivity.json").read_text(encoding="utf-8"))
    rows18 = list(m18["datasets"])
    assert len(rows18) == 18
    e111 = json.loads(E111_PATH.read_text(encoding="utf-8"))

    summary = {
        "note": (
            "Descriptive 20-set sensitivity adding Exp 111 post hoc CodeSpec-A and CodeSpec-B (S20) "
            "model-output human-rating sets under All-11 and Frontier-4 pools to the 18-set sensitivity."
        ),
        "all11_20sets": run_variant(
            rows18,
            [
                row_from_exp111(e111, "A__All11__m12", "codespec_a_all11", "multi_tier_11"),
                row_from_exp111(e111, "B20__All11__m10", "codespec_b_all11", "multi_tier_11"),
            ],
        ),
        "frontier4_20sets": run_variant(
            rows18,
            [
                row_from_exp111(e111, "A__Frontier4__m12", "codespec_a_frontier4", "frontier_4"),
                row_from_exp111(e111, "B20__Frontier4__m10", "codespec_b_frontier4", "frontier_4"),
            ],
        ),
    }
    (OUT / "meta_analysis_20sets_codespec_sensitivity.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    for var in ("all11_20sets", "frontier4_20sets"):
        print(f"=== {var} ===")
        for comp in ("spearman", "pearson"):
            s = summary[var]["subgroups"][comp]["all_20"]
            s7 = summary[var]["subgroups"][comp]["llm_output_all_7"]
            print(
                f"  {comp:8s} all_20: DL={s['mu_re']:+.2f} [{s['ci_dl'][0]:+.2f},{s['ci_dl'][1]:+.2f}] "
                f"HKSJ=[{s['ci_hksj'][0]:+.2f},{s['ci_hksj'][1]:+.2f}] p={s['p_hksj']:.4f} "
                f"pos={s['n_pos']}/{s['k']} ci>0={s['n_ci_above_0']} ci<0={s['n_ci_below_0']} | "
                f"llm7: DL={s7['mu_re']:+.2f} p_hksj={s7['p_hksj']:.4f} pos={s7['n_pos']}/{s7['k']}"
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())
