"""Experiment 88: applies the PROTOCOL.md decision rules to results/contrasts.csv and results/format_interaction.csv; writes hypotheses.json.
Usage: python3 hypotheses88.py RESULTS_DIR"""
import csv, json, sys
from collections import defaultdict
from pathlib import Path


def rows(p):
    return list(csv.DictReader(open(p)))


def main(rdir):
    rdir = Path(rdir)
    con = rows(rdir / "contrasts.csv"); inter = rows(rdir / "format_interaction.csv")
    cells = defaultdict(dict)
    for r in con:
        if r["metric"] == "rps":
            cells[(r["dataset"], r["judge"], int(r["N"]), r["comparator"])][r["format"]] = r
    out = {"cells": {}}
    for comp in ("pearson", "pcal"):
        for N in (16, 64):
            keys = [k for k in cells if k[2] == N and k[3] == comp and len(cells[k]) == 2]
            flips = [k for k in keys if {cells[k]["native"]["verdict"], cells[k]["verbalized"]["verdict"]} == {"ce_better", "comparator_better"}]
            same_sign = [k for k in keys if (float(cells[k]["native"]["mean_comparator_minus_ce"]) > 0) == (float(cells[k]["verbalized"]["mean_comparator_minus_ce"]) > 0)]
            ik = [r for r in inter if r["metric"] == "rps" and r["comparator"] == comp and int(r["N"]) == N]
            sig = [r for r in ik if r["verdict"] != "indeterminate"]
            out["cells"][f"{comp}_N{N}"] = {"n_cells": len(keys), "format_flips_verdict": len(flips), "same_sign_of_mean_gap": len(same_sign),
                                            "interaction_cells": len(ik), "interaction_significant": len(sig)}
    c = out["cells"]
    def frac(a, b):
        return a / b if b else float("nan")
    out["H88-1_format_changes_ce_advantage_vs_pearson_N16"] = frac(c["pearson_N16"]["interaction_significant"], c["pearson_N16"]["interaction_cells"]) >= 0.5
    out["H88-2_same_sign_judge_not_format"] = all(frac(c[f"pearson_N{N}"]["same_sign_of_mean_gap"], c[f"pearson_N{N}"]["n_cells"]) >= 0.75 for N in (16, 64))
    out["H88-3_format_flips_decisive_verdict"] = frac(c["pearson_N16"]["format_flips_verdict"], c["pearson_N16"]["n_cells"]) >= 0.2
    out["claim_D_sign_comes_from_which_judges_not_format"] = ("SUPPORTED" if out["H88-2_same_sign_judge_not_format"] and not out["H88-3_format_flips_decisive_verdict"] and not out["H88-1_format_changes_ce_advantage_vs_pearson_N16"]
        else "REFUTED" if out["H88-3_format_flips_decisive_verdict"] else "MIXED")
    (rdir / "hypotheses.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
