#!/usr/bin/env python3
"""Build and verify a double-blind anonymized ICML 2027 supplementary code-and-data archive.

Packages anonymized LaTeX paper sources, Lean 4 formal proofs (with sanitized relative
project paths), and license-clean de-identified experiment scripts and results into a
self-contained .zip archive, then scans 100% of archived filenames and uncompressed bytes
for author, institution, cluster, repository, or internal benchmark identifiers.

Usage:
    python3 build_anonymous_supplement.py [--out /tmp/icml2027_anonymous_supplement.zip]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import zipfile
from pathlib import Path

PAPER_DIR = Path(__file__).resolve().parents[1]
REPO_DIR = PAPER_DIR.parents[1]

# Case-insensitive forbidden tokens that must NEVER appear in any archived path or byte.
FORBIDDEN_TOKENS = [
    "brando",
    "miranda",
    "koyejo",
    "sanmi",
    "stanford",
    "_snap_",
    "vals.ai",
    "vals_codex",
    "vals-codex",
    "codex-vals",
    "claude-su",
    "personal-google",
    ".gemini/",
    "valkyrie",
    "brando90",
    "skampere",
    "queued on snap",
    " on snap",
    "c1f0f88",
    "730a2a9",
    "mercury1",
    "mercury2",
    "veribench",
    "cert-judge",
    "trustworthy-theorem-judges",
    "correlation-is-not-trust",
    "corr-vs-ce-llm-judges",
    "judges-dont-need-psychometrics",
    "ub9sc",
    "grokbot",
    "2606.19544",
    "bh388th6008",
    "yawwpiwqti",
    "/users/",
    "/dfs/",
    "/lfs/",
]

# Files inside the paper directory that are strictly internal and excluded from the blind zip.
PAPER_EXCLUDE_PARTS = {
    "qa",
    "STATUS.md",
    "GDOC_COMPANION_UPDATE_12-21-2026.md",
    "verify_numbers.py",
    "build_anonymous_supplement.py",
    "test_anonymous_supplement.py",
    "__pycache__",
    ".pytest_cache",
}
PAPER_ALLOWED_SUFFIXES = {".tex", ".bib", ".sty", ".bst", ".pdf", ".png", ".jpg", ".svg"}

# Curated, double-blind-safe experiment artifacts to include (relative to REPO_DIR).
# Excludes qa/, internal export scripts, raw absolute paths, and non-redistributable texts.
CURATED_EXPT_FILES = [
    # Lean 4 formal proofs (Exps 108, 110)
    "experiments/108_lean_averaged_finite_n_regret_bound_and_exp90_audit_start_20Dec2026/lean/lakefile.toml",
    "experiments/108_lean_averaged_finite_n_regret_bound_and_exp90_audit_start_20Dec2026/lean/lake-manifest.json",
    "experiments/108_lean_averaged_finite_n_regret_bound_and_exp90_audit_start_20Dec2026/lean/lean-toolchain",
    "experiments/108_lean_averaged_finite_n_regret_bound_and_exp90_audit_start_20Dec2026/lean/Regret108.lean",
    "experiments/108_lean_averaged_finite_n_regret_bound_and_exp90_audit_start_20Dec2026/results/lake_build_and_axioms.txt",
    "experiments/110_lean_full_theory_closure_label_noise_invariance_and_monotone_recalibration_start_21Dec2026/lean/lakefile.toml",
    "experiments/110_lean_full_theory_closure_label_noise_invariance_and_monotone_recalibration_start_21Dec2026/lean/lake-manifest.json",
    "experiments/110_lean_full_theory_closure_label_noise_invariance_and_monotone_recalibration_start_21Dec2026/lean/lean-toolchain",
    "experiments/110_lean_full_theory_closure_label_noise_invariance_and_monotone_recalibration_start_21Dec2026/lean/TheoryClosure110.lean",
    "experiments/110_lean_full_theory_closure_label_noise_invariance_and_monotone_recalibration_start_21Dec2026/scripts/numerical_check_exp110.py",
    "experiments/110_lean_full_theory_closure_label_noise_invariance_and_monotone_recalibration_start_21Dec2026/results/lean_check_report.json",
    "experiments/110_lean_full_theory_closure_label_noise_invariance_and_monotone_recalibration_start_21Dec2026/results/numerical_check_report.json",
    # De-identified Exp 111 code-spec selection study (excludes export_deidentified_data.py)
    "experiments/111_multi_frontier_above_base_rate_codespec_human_ratings_selection_start_21Dec2026/scripts/run_exp111.py",
    "experiments/111_multi_frontier_above_base_rate_codespec_human_ratings_selection_start_21Dec2026/data/codespec_items.csv",
    "experiments/111_multi_frontier_above_base_rate_codespec_human_ratings_selection_start_21Dec2026/data/forecasts_11judges.json",
    "experiments/111_multi_frontier_above_base_rate_codespec_human_ratings_selection_start_21Dec2026/results/exp111_results.json",
    "experiments/111_multi_frontier_above_base_rate_codespec_human_ratings_selection_start_21Dec2026/results/exp111_summary.csv",
    # Exp 101 meta-analysis summaries
    "experiments/101_lodo_and_random_effects_meta_analysis_sixteen_sets_start_20Dec2026/results/meta_analysis_16sets.json",
    "experiments/101_lodo_and_random_effects_meta_analysis_sixteen_sets_start_20Dec2026/results/meta_analysis_18sets_sensitivity.json",
    "experiments/101_lodo_and_random_effects_meta_analysis_sixteen_sets_start_20Dec2026/results/meta_analysis_20sets_codespec_sensitivity.json",
    # Exp 102-107 leak-free stress-test summaries
    "experiments/102_downstream_decisions_and_leaderboard_ranking_start_20Dec2026/results/downstream_exp94.csv",
    "experiments/103_recalibration_under_distribution_shift_start_20Dec2026/results/shift_recal_exp103.csv",
    "experiments/104_finite_rater_noise_and_debiased_proper_scores_start_20Dec2026/results/finite_rater_exp104.csv",
    "experiments/105_validation_budget_and_nine_metric_sweep_start_20Dec2026/results/budget_sweep_exp105.json",
    "experiments/106_multi_frontier_non_dominant_pool_and_pool_dependence_start_20Dec2026/results/pool_composition_ablation_exp106.json",
    "experiments/106_multi_frontier_non_dominant_pool_and_pool_dependence_start_20Dec2026/results/two_frontier_ablation_exp106.json",
    "experiments/107_extraction_format_robustness_native_vs_verbalized_selection_start_20Dec2026/results/format_ablation_exp107.csv",
    # Exp 112 preregistered multi-frontier HelpSteer2 study + Exp 112b exploratory Frontier-6 sensitivity
    "experiments/112_preregistered_multi_frontier_helpsteer2_model_output_selection_start_21Dec2026/scripts/run_exp112.py",
    "experiments/112_preregistered_multi_frontier_helpsteer2_model_output_selection_start_21Dec2026/manifest/exp112_sample_manifest.json",
    "experiments/112_preregistered_multi_frontier_helpsteer2_model_output_selection_start_21Dec2026/results/exp112_results.json",
    "experiments/112_preregistered_multi_frontier_helpsteer2_model_output_selection_start_21Dec2026/results/exp112_summary.csv",
    "experiments/112_preregistered_multi_frontier_helpsteer2_model_output_selection_start_21Dec2026/exp112b_frontier6_sensitivity/exp112b_results.json",
    "experiments/112_preregistered_multi_frontier_helpsteer2_model_output_selection_start_21Dec2026/exp112b_frontier6_sensitivity/exp112b_summary.csv",
    "experiments/112_preregistered_multi_frontier_helpsteer2_model_output_selection_start_21Dec2026/exp112b_frontier6_sensitivity/anthropic__claude-opus-5-5_complete.jsonl",
    "experiments/112_preregistered_multi_frontier_helpsteer2_model_output_selection_start_21Dec2026/scripts/run_exp112b_sensitivity.py",
    # Exp 113 preregistered unseen FRANK CNN/DM multi-frontier study + Exp 113B post hoc HS2 audit + Exp 101e
    "experiments/113_preregistered_multi_frontier_frank_cnndm_and_recal_downstream_start_22Dec2026/scripts/run_exp113.py",
    "experiments/113_preregistered_multi_frontier_frank_cnndm_and_recal_downstream_start_22Dec2026/scripts/run_exp113_hs2_recal_downstream.py",
    "experiments/113_preregistered_multi_frontier_frank_cnndm_and_recal_downstream_start_22Dec2026/manifest/exp113_sample_manifest.json",
    "experiments/113_preregistered_multi_frontier_frank_cnndm_and_recal_downstream_start_22Dec2026/results/exp113a_results.json",
    "experiments/113_preregistered_multi_frontier_frank_cnndm_and_recal_downstream_start_22Dec2026/results/exp113b_hs2_recal_downstream.json",
    "experiments/101_lodo_and_random_effects_meta_analysis_sixteen_sets_start_20Dec2026/results/meta_analysis_22sets_sensitivity.json",
    "experiments/101_lodo_and_random_effects_meta_analysis_sixteen_sets_start_20Dec2026/results/meta_analysis_23sets_sensitivity.json",
    # Exp 114 preregistered Arena 140k multi-frontier study + Exp 114b 3-company Frontier-5 sensitivity
    "experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/scripts/run_exp114.py",
    "experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/manifest/exp114_sample_manifest.json",
    "experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/manifest/sample_audit.json",
    "experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/results/exp114_results.json",
    "experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/results/exp114_judge_table.csv",
    "experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/exp114b_frontier5_sensitivity/exp114b_results.json",
    "experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/exp114b_frontier5_sensitivity/anthropic__claude-opus-5-5_complete.jsonl",
    "experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/exp114c_frontier6_sensitivity/exp114c_results.json",
    "experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/exp114c_frontier6_sensitivity/anthropic__claude-sonnet-5-5_complete.jsonl",
    # Exp 115 Lean 4.36.0 K>=3 ordinal shape-blindness proof & empirical synthesis
    "experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/lean/lakefile.toml",
    "experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/lean/lean-toolchain",
    "experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/lean/OrdinalShape115.lean",
    "experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/scripts/numerical_check_115.py",
    "experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/results/lean_check_115_report.json",
    "experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/results/numerical_check_115_report.json",
    "experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/results/exp115b_synthesis.json",
    # Exp 116 prospective validation-only pool diagnostic & Exp 117 preregistered HelpSteer3-Preference + Exp 101g
    "experiments/116_prospective_validation_only_pool_diagnostic_and_lodfo_prediction_start_22Dec2026/scripts/run_exp116_prospective_diagnostic.py",
    "experiments/116_prospective_validation_only_pool_diagnostic_and_lodfo_prediction_start_22Dec2026/results/exp116_results.json",
    "experiments/116_prospective_validation_only_pool_diagnostic_and_lodfo_prediction_start_22Dec2026/results/exp116_locked_prospective_model.json",
    "experiments/117_preregistered_multi_frontier_helpsteer3_preference_and_prospective_diagnostic_start_22Dec2026/scripts/run_exp117.py",
    "experiments/117_preregistered_multi_frontier_helpsteer3_preference_and_prospective_diagnostic_start_22Dec2026/manifest/exp117_sample_manifest.json",
    "experiments/117_preregistered_multi_frontier_helpsteer3_preference_and_prospective_diagnostic_start_22Dec2026/manifest/sample_audit.json",
    "experiments/117_preregistered_multi_frontier_helpsteer3_preference_and_prospective_diagnostic_start_22Dec2026/results/exp117_results.json",
    "experiments/117_preregistered_multi_frontier_helpsteer3_preference_and_prospective_diagnostic_start_22Dec2026/results/exp117_judge_table.csv",
    "experiments/101_lodo_and_random_effects_meta_analysis_sixteen_sets_start_20Dec2026/results/meta_analysis_24sets_sensitivity.json",
    # Exp 118 validation-budget scaling, Top-2 proper simplex ensemble & paired tier-transition synthesis
    "experiments/118_paired_tier_transition_budget_curve_and_top2_proper_ensemble_start_23Dec2026/scripts/run_exp118.py",
    "experiments/118_paired_tier_transition_budget_curve_and_top2_proper_ensemble_start_23Dec2026/results/exp118_results.json",
    # Exp 109 preregistered FRANK CNN/DM OW-7 results + Exp 101h 25-set meta-analysis
    "experiments/109_confirmatory_h4_frank_cnndm_summary_factuality_draft_registration_start_21Dec2026/results/pilot_results.json",
    "experiments/109_confirmatory_h4_frank_cnndm_summary_factuality_draft_registration_start_21Dec2026/results/primary_results.json",
    "experiments/109_confirmatory_h4_frank_cnndm_summary_factuality_draft_registration_start_21Dec2026/results/secondary_ignore_grame_results.json",
    "experiments/109_confirmatory_h4_frank_cnndm_summary_factuality_draft_registration_start_21Dec2026/results/secondary_unanimous_results.json",
    "experiments/101_lodo_and_random_effects_meta_analysis_sixteen_sets_start_20Dec2026/results/meta_analysis_25sets_sensitivity.json",
    # Exp 119 Lean 4.36.0 ambiguity / J-judge regret + convex proper simplex stacking
    "experiments/119_lean_ordinal_ambiguity_j_judge_regret_and_convex_simplex_stacking_start_23Dec2026/lean/lakefile.toml",
    "experiments/119_lean_ordinal_ambiguity_j_judge_regret_and_convex_simplex_stacking_start_23Dec2026/lean/lean-toolchain",
    "experiments/119_lean_ordinal_ambiguity_j_judge_regret_and_convex_simplex_stacking_start_23Dec2026/lean/StackingRegret119.lean",
    "experiments/119_lean_ordinal_ambiguity_j_judge_regret_and_convex_simplex_stacking_start_23Dec2026/scripts/numerical_check_119.py",
    "experiments/119_lean_ordinal_ambiguity_j_judge_regret_and_convex_simplex_stacking_start_23Dec2026/scripts/run_exp119_convex_stacking.py",
    "experiments/119_lean_ordinal_ambiguity_j_judge_regret_and_convex_simplex_stacking_start_23Dec2026/results/lean_check_119_report.json",
    "experiments/119_lean_ordinal_ambiguity_j_judge_regret_and_convex_simplex_stacking_start_23Dec2026/results/numerical_check_119_report.json",
    "experiments/119_lean_ordinal_ambiguity_j_judge_regret_and_convex_simplex_stacking_start_23Dec2026/results/exp119b_stacking_results.json",
    # Exp 120 psychometric & calibration-aware selector shootout + Exp 121 contested/CVaR/OOD stress tests
    "experiments/120_psychometric_and_calibration_selectors_concordance_ece_irt_brier_wasserstein_start_23Dec2026/scripts/run_exp120.py",
    "experiments/120_psychometric_and_calibration_selectors_concordance_ece_irt_brier_wasserstein_start_23Dec2026/results/exp120_results.json",
    "experiments/121_contested_item_subgroup_cvar_tail_risk_minority_dissent_and_cross_domain_transfer_start_23Dec2026/scripts/run_exp121.py",
    "experiments/121_contested_item_subgroup_cvar_tail_risk_minority_dissent_and_cross_domain_transfer_start_23Dec2026/results/exp121_results.json",
    # Exp 122 Lean 4.36.0 J-simplex/argmin + ordinal GRM/kappa/shrinkage + Exp 123 corruption/selective AURC
    "experiments/122_lean_j_simplex_ambiguity_argmin_bridge_ordinal_grm_kappa_and_stacking_budget_start_23Dec2026/lean/lakefile.toml",
    "experiments/122_lean_j_simplex_ambiguity_argmin_bridge_ordinal_grm_kappa_and_stacking_budget_start_23Dec2026/lean/lean-toolchain",
    "experiments/122_lean_j_simplex_ambiguity_argmin_bridge_ordinal_grm_kappa_and_stacking_budget_start_23Dec2026/lean/SimplexArgmin122.lean",
    "experiments/122_lean_j_simplex_ambiguity_argmin_bridge_ordinal_grm_kappa_and_stacking_budget_start_23Dec2026/scripts/numerical_check_122.py",
    "experiments/122_lean_j_simplex_ambiguity_argmin_bridge_ordinal_grm_kappa_and_stacking_budget_start_23Dec2026/scripts/run_exp122.py",
    "experiments/122_lean_j_simplex_ambiguity_argmin_bridge_ordinal_grm_kappa_and_stacking_budget_start_23Dec2026/results/lean_check_122_report.json",
    "experiments/122_lean_j_simplex_ambiguity_argmin_bridge_ordinal_grm_kappa_and_stacking_budget_start_23Dec2026/results/numerical_check_122_report.json",
    "experiments/122_lean_j_simplex_ambiguity_argmin_bridge_ordinal_grm_kappa_and_stacking_budget_start_23Dec2026/results/exp122_results.json",
    "experiments/123_adversarial_rater_corruption_breakdown_and_uncertainty_selective_escalation_aurc_start_23Dec2026/scripts/run_exp123.py",
    "experiments/123_adversarial_rater_corruption_breakdown_and_uncertainty_selective_escalation_aurc_start_23Dec2026/results/exp123_results.json",
]


def _sanitize_bytes(rel_path: str, data: bytes) -> bytes:
    """Sanitize known local filesystem paths and workspace labels before archiving."""
    if rel_path.endswith("lean_check_report.json"):
        obj = json.loads(data.decode("utf-8"))
        if "project" in obj:
            obj["project"] = "code/exp110_lean"
        return (json.dumps(obj, indent=2) + "\n").encode("utf-8")
    if rel_path.endswith("run_exp112b_sensitivity.py"):
        text = (
            data.decode("utf-8")
            .replace("stanford-claude", "profile-1")
            .replace("vals-claude", "profile-2")
            .replace("personal-claude", "profile-3")
            .replace(".claude-su", ".claude-p1")
            .replace(".claude-vals", ".claude-p2")
        )
        return text.encode("utf-8")
    if rel_path.endswith("exp112b_results.json"):
        obj = json.loads(data.decode("utf-8"))
        if "elicitation_completion" in obj and isinstance(obj["elicitation_completion"], dict):
            obj["elicitation_completion"]["profiles_used"] = ["subscription_cli"]
        return (json.dumps(obj, indent=2) + "\n").encode("utf-8")
    if rel_path.endswith("exp112_results.json"):
        obj = json.loads(data.decode("utf-8"))
        if "source_repo" in obj:
            obj["source_repo"] = "anonymous_supplement"
        return (json.dumps(obj, indent=2) + "\n").encode("utf-8")
    if rel_path.endswith("exp112_sample_manifest.json"):
        obj = json.loads(data.decode("utf-8"))
        if "source_manifest" in obj:
            obj["source_manifest"] = "helpsteer2_analysis_manifest"
        if "experiment" in obj:
            obj["experiment"] = "exp112_helpsteer2_multi_frontier"
        return (json.dumps(obj, indent=2) + "\n").encode("utf-8")
    if rel_path.endswith("two_frontier_ablation_exp106.json"):
        text = data.decode("utf-8").replace("vals_codex__", "openai__")
        return text.encode("utf-8")
    if rel_path.endswith("run_exp113_hs2_recal_downstream.py"):
        text = data.decode("utf-8").replace(
            'EXP112_DIR = REPO / "experiments/112_preregistered_multi_frontier_helpsteer2_model_output_selection_start_21Dec2026"',
            'EXP112_DIR = Path(__file__).resolve().parents[2] / "exp112"',
        )
        return text.encode("utf-8")
    if rel_path.endswith("run_exp116_prospective_diagnostic.py") or rel_path.endswith("run_exp118.py") or rel_path.endswith("exp118_results.json"):
        text = (
            data.decode("utf-8")
            .replace("_snap_", "_cluster_")
            .replace("Exp 109 (OW-7; frozen c1f0f88c/730a2a9a, queued on SNAP)", "Exp 109 (OW-7; queued)")
        )
        return text.encode("utf-8")
    if rel_path.endswith("lean_check_119_report.json"):
        obj = json.loads(data.decode("utf-8"))
        obj["project"] = "code/exp119_lean"
        obj["file"] = "code/exp119_lean/StackingRegret119.lean"
        obj["command"] = "lake env lean StackingRegret119.lean (copy with #print axioms appended)"
        return (json.dumps(obj, indent=2) + "\n").encode("utf-8")
    if rel_path.endswith("pilot_results.json") and "109_" in rel_path:
        obj = json.loads(data.decode("utf-8"))
        if "registration_commit" in obj:
            obj["registration_commit"] = "anonymous_frozen_commit"
        return (json.dumps(obj, indent=2) + "\n").encode("utf-8")
    if rel_path.endswith("numerical_check_exp110.py"):
        text = data.decode("utf-8").replace(
            'NUMERIC_CHECK_DIR = Path.home() / ".gemini/config/skills/proof-lean-numeric/scripts"',
            'NUMERIC_CHECK_DIR = Path(__file__).resolve().parent',
        )
        return text.encode("utf-8")
    return data


def _anonymized_arcname(rel_path: str) -> str:
    """Map repo-relative paths to clean, non-identifying archive paths."""
    if rel_path.startswith("paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/"):
        sub = rel_path.split("paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/", 1)[1]
        return f"paper/{sub}"
    if rel_path.startswith("experiments/"):
        parts = Path(rel_path).parts
        exp_num = parts[1].split("_", 1)[0]
        rest = "/".join(parts[2:])
        return f"experiments/exp{exp_num}/{rest}"
    return rel_path


def _readme_bytes(members: list[str]) -> bytes:
    text = (
        "# Anonymous Supplementary Material (ICML 2027)\n\n"
        "This archive contains the double-blind anonymized paper sources, Lean 4.36.0 formal\n"
        "proofs (`experiments/exp108/`, `experiments/exp110/`, `experiments/exp115/`, `experiments/exp119/`, `experiments/exp122/`), and de-identified\n"
        "reproduction scripts and summary tables for Exps 101--123.\n\n"
        "## Verification\n"
        "- Lean 4 proofs: run `lake build` inside `experiments/exp110/lean` (Lean 4.36.0 + Mathlib v4.36.0).\n"
        "- Numerical checks: `python3 experiments/exp110/scripts/numerical_check_exp110.py`.\n"
        "- Selection analyses: `python3 experiments/exp111/scripts/run_exp111.py` and\n"
        "  `python3 experiments/exp112/scripts/run_exp112.py` (when included).\n\n"
        f"Total archived files: {len(members) + 1}\n"
    )
    return text.encode("utf-8")


def build_archive(out_path: Path) -> dict:
    """Build the anonymized zip archive and verify zero identifying strings."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    staged: list[tuple[str, bytes]] = []

    # 1. Paper files
    for p in sorted(PAPER_DIR.rglob("*")):
        if not p.is_file():
            continue
        rel_paper = p.relative_to(PAPER_DIR)
        if any(part in PAPER_EXCLUDE_PARTS for part in rel_paper.parts):
            continue
        if p.suffix.lower() not in PAPER_ALLOWED_SUFFIXES:
            continue
        if p.name.startswith("main.") and p.suffix.lower() not in {".tex", ".pdf"}:
            continue
        rel_repo = p.relative_to(REPO_DIR).as_posix()
        arcname = _anonymized_arcname(rel_repo)
        staged.append((arcname, p.read_bytes()))

    # 2. Curated experiment files (fail hard if any curated path is missing)
    for rel_repo in CURATED_EXPT_FILES:
        src = REPO_DIR / rel_repo
        if not src.exists():
            raise FileNotFoundError(f"Missing curated supplement file: {src}")
        arcname = _anonymized_arcname(rel_repo)
        data = _sanitize_bytes(rel_repo, src.read_bytes())
        staged.append((arcname, data))

    # Bundle helper numeric_check.py alongside Exp 110 script if available locally
    nc_helper = Path.home() / ".gemini/config/skills/proof-lean-numeric/scripts/numeric_check.py"
    if nc_helper.exists():
        staged.append(("experiments/exp110/scripts/numeric_check.py", nc_helper.read_bytes()))

    # 3. Also include Exp 112, Exp 113, Exp 114, and Exp 117 anonymized forecasts if present
    for exp_sub in (
        "experiments/112_preregistered_multi_frontier_helpsteer2_model_output_selection_start_21Dec2026/forecasts",
        "experiments/113_preregistered_multi_frontier_frank_cnndm_and_recal_downstream_start_22Dec2026/forecasts",
        "experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/forecasts",
        "experiments/117_preregistered_multi_frontier_helpsteer3_preference_and_prospective_diagnostic_start_22Dec2026/forecasts",
    ):
        fc_dir = REPO_DIR / exp_sub
        if fc_dir.is_dir():
            for fc in sorted(fc_dir.glob("*.jsonl")):
                rel_repo = fc.relative_to(REPO_DIR).as_posix()
                staged.append((_anonymized_arcname(rel_repo), fc.read_bytes()))

    # 4. README
    readme = ("README_ANONYMOUS_SUPPLEMENT.md", _readme_bytes([a for a, _ in staged]))
    staged.insert(0, readme)

    # Write deterministic zip (fixed timestamp for reproducible sha256)
    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for arcname, data in staged:
            zi = zipfile.ZipInfo(filename=arcname, date_time=(2026, 12, 21, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zf.writestr(zi, data)

    leaks = scan_archive(out_path)
    sha256 = hashlib.sha256(out_path.read_bytes()).hexdigest()
    return {
        "out_path": str(out_path),
        "n_files": len(staged),
        "size_bytes": out_path.stat().st_size,
        "sha256": sha256,
        "leaks": leaks,
    }


def scan_archive(zip_path: Path) -> list[dict]:
    """Scan every filename and every uncompressed byte stream in zip_path for forbidden tokens."""
    leaks: list[dict] = []
    with zipfile.ZipFile(zip_path, "r") as zf:
        for info in zf.infolist():
            name_low = info.filename.lower()
            for tok in FORBIDDEN_TOKENS:
                if tok in name_low:
                    leaks.append({"member": info.filename, "where": "filename", "token": tok})
            raw = zf.read(info.filename)
            # Decode permissively for text/code/JSON/TeX/PDF metadata scan
            text_low = raw.decode("latin-1").lower()
            for tok in FORBIDDEN_TOKENS:
                if tok in text_low:
                    leaks.append({"member": info.filename, "where": "content", "token": tok})
    return leaks


def main() -> int:
    ap = argparse.ArgumentParser(description="Build and audit anonymized ICML 2027 supplement zip.")
    ap.add_argument(
        "--out",
        default="/tmp/icml2027_anonymous_supplement.zip",
        help="Output .zip path (default: /tmp/icml2027_anonymous_supplement.zip)",
    )
    args = ap.parse_args()
    res = build_archive(Path(args.out))
    print(json.dumps(res, indent=2))
    if res["leaks"]:
        print(f"ERROR: Found {len(res['leaks'])} anonymization leak(s)!", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
