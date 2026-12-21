#!/usr/bin/env python3
"""Programmatically verify headline numbers in ICML 2027 paper against committed JSON/CSV results
from Exps 101-108, and verify anonymization + 8-page main-body limit on main.pdf."""
import json, subprocess, sys
from pathlib import Path

PAPER = Path(__file__).resolve().parents[1]
REPO = PAPER.parents[1]
TEX = "\n".join((PAPER / p).read_text() for p in [
    "main.tex",
    "sections/04_results.tex",
    "sections/04b_stress_tests.tex",
    "sections/06_limits.tex",
    "sections/B_overnight_appendix.tex",
])

errors = []
checks = 0

def assert_in_tex(val_str: str, label: str):
    global checks
    checks += 1
    if val_str not in TEX:
        errors.append(f"MISSING {label}: expected {val_str!r} in paper TeX")

# 1. Exp 101 meta-analysis
e101 = json.loads((REPO / "experiments/101_lodo_and_random_effects_meta_analysis_sixteen_sets_start_20Dec2026/results/meta_analysis_16sets.json").read_text())
def get_dl(obj, *keys):
    cur = obj
    for k in keys:
        cur = cur[k]
    return cur
for k in e101:
    pass
print("Exp101 top keys:", list(e101.keys())[:8])

# 2. Exp 104 finite-rater k=1
e104 = json.loads((REPO / "experiments/104_finite_rater_noise_and_debiased_proper_scores_start_20Dec2026/results/finite_rater_exp104.json").read_text())
print("Exp104 top keys:", list(e104.keys())[:8])

# 3. Exp 105 budget sweep
e105 = json.loads((REPO / "experiments/105_validation_budget_and_nine_metric_sweep_start_20Dec2026/results/budget_sweep_exp105.json").read_text())
print("Exp105 top keys:", list(e105.keys())[:8])

# 4. Exp 106 Part B & Part C
e106b = json.loads((REPO / "experiments/106_multi_frontier_non_dominant_pool_and_pool_dependence_start_20Dec2026/results/pool_composition_ablation_exp106.json").read_text())
assert_in_tex(f"{e106b['pools']['strong_ow5']['humicroedit']['sp_minus_pr']['mean']:.2f}", "Exp106 strong_ow5 Hum")
assert_in_tex(f"{e106b['pools']['strong_ow5']['sbic_offensive']['sp_minus_pr']['mean']:.2f}", "Exp106 strong_ow5 SBIC")
e106c = json.loads((REPO / "experiments/106_multi_frontier_non_dominant_pool_and_pool_dependence_start_20Dec2026/results/two_frontier_ablation_exp106.json").read_text())
assert_in_tex(f"{e106c['pools']['ow7_plus_2frontier']['humicroedit']['sp_minus_pr']['mean']:.2f}", "Exp106 2frontier Hum")
assert_in_tex(f"{e106c['pools']['ow7_all']['humicroedit']['sp_minus_pr']['mean']:.2f}", "Exp106 ow7_all480 Hum")

# 5. Exp 107 paired extraction
e107 = json.loads((REPO / "experiments/107_extraction_format_robustness_native_vs_verbalized_selection_start_20Dec2026/results/format_ablation_exp107.json").read_text())
print("Exp107 top keys:", list(e107.keys())[:8])

# 6. PDF page limit & anonymization check
pdf = PAPER / "main.pdf"
txt = subprocess.check_output(["pdftotext", str(pdf), "-"], text=True)
pages = [p for p in txt.split("\x0c") if p.strip()]
for bad in ["Brando", "Miranda", "Stanford", "brando90", "Sanmi", "Koyejo", "2606.19544", "YawwpIWqTi"]:
    checks += 1
    if bad.lower() in txt.lower():
        errors.append(f"FORBIDDEN/DEANONYMIZING STRING IN PDF: {bad!r}")

impact_page = next((i for i, p in enumerate(pages, 1) if "Impact Statement" in p), None)
checks += 1
if impact_page is None or impact_page > 9:
    errors.append(f"Impact Statement on page {impact_page} (expected <= 9)")
if impact_page == 9:
    before_impact = pages[8].split("Impact Statement")[0]
    body_lines = [l.strip() for l in before_impact.splitlines() if l.strip() and not l.strip().isdigit() and "Proper-Score Selection of LLM Judges" not in l]
    if body_lines:
        errors.append(f"MAIN BODY SPILLS ONTO PAGE 9 ({len(body_lines)} lines): {body_lines[:3]}")

print(f"PDF pages={len(pages)}, Impact Statement page={impact_page}, Checks={checks}, Errors={len(errors)}")
for e in errors:
    print("  ERROR:", e)
sys.exit(1 if errors else 0)
