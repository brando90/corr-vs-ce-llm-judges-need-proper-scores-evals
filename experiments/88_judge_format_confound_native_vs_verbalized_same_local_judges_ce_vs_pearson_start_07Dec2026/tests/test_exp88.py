"""Exp 88 checks on synthetic inputs: the paired join keeps only items valid in both formats; the interaction has the sign convention
'native larger = positive'; hypotheses88 classifies a planted sign flip as REFUTED. Run: python3 test_exp88.py"""
import csv, json, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import numpy as np
import run88, hypotheses88

nat = {f"a/{i}": {"status": "valid"} for i in range(6)}
ver = {f"a/{i}": {"status": "valid" if i not in (1, 4) else "invalid_uniform"} for i in range(6)}
assert run88.paired_items(nat, ver, [f"a/{i}" for i in range(6)] + ["a/99"]) == ["a/0", "a/2", "a/3", "a/5"]
print("join ok")
d = Path(tempfile.mkdtemp())
hdr = ["dataset", "judge", "format", "items", "N", "metric", "comparator", "mean_comparator_minus_ce", "simultaneous_lower_ce_better", "simultaneous_lower_comparator_better", "verdict"]
with open(d / "contrasts.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(hdr)
    for N in (16, 64):
        for comp in ("pearson", "pcal"):
            w.writerow(["s", "j", "native", 100, N, "rps", comp, 0.05, 0.01, -0.1, "ce_better"])
            w.writerow(["s", "j", "verbalized", 100, N, "rps", comp, -0.05, -0.1, 0.01, "comparator_better"])
with open(d / "format_interaction.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["dataset", "judge", "items", "N", "metric", "comparator", "mean_gap_native_minus_verbalized", "simultaneous_lower_native_larger", "simultaneous_lower_verbalized_larger", "verdict"])
    for N in (16, 64):
        for comp in ("pearson", "pcal"):
            w.writerow(["s", "j", 100, N, "rps", comp, 0.1, 0.02, -0.2, "native_larger"])
hypotheses88.main(d)
h = json.loads((d / "hypotheses.json").read_text())
assert h["claim_D_sign_comes_from_which_judges_not_format"] == "REFUTED" and h["H88-3_format_flips_decisive_verdict"] and h["H88-1_format_changes_ce_advantage_vs_pearson_N16"]
print("PASS")
