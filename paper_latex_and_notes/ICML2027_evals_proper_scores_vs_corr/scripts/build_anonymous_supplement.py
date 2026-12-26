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
import re
import subprocess
import zipfile
import zlib
from pathlib import Path

PAPER_DIR = Path(__file__).resolve().parents[1]
REPO_DIR = PAPER_DIR.parents[1]

ANONYMOUS_COMMIT_TOKEN = "anonymous_frozen_commit"
HEX_RUN_BYTES_RE = re.compile(rb"(?i)[0-9a-f]{7,}")
HEX_RUN_TEXT_RE = re.compile(r"(?i)[0-9a-f]{7,}")
BINARY_SUFFIXES = {".pdf", ".png", ".jpg", ".jpeg", ".zip", ".gz", ".pyc", ".so", ".dylib"}


def project_commit_ids(repo_dir: Path = REPO_DIR) -> list[str]:
    """Return every reachable project commit; anonymization fails closed without Git history."""
    try:
        output = subprocess.check_output(
            ["git", "-C", str(repo_dir), "rev-list", "--all"],
            text=True,
            stderr=subprocess.STDOUT,
        )
    except (OSError, subprocess.CalledProcessError) as exc:
        raise RuntimeError(f"Cannot enumerate project commit IDs for anonymization: {exc}") from exc
    ids = sorted({line.strip().lower() for line in output.splitlines() if re.fullmatch(r"[0-9a-f]{40}", line.strip())})
    if not ids:
        raise RuntimeError("Cannot enumerate project commit IDs: Git returned no commits")
    return ids


def project_commit_prefix_index(commit_ids: list[str]) -> dict[int, set[str]]:
    return {length: {commit[:length] for commit in commit_ids} for length in range(7, 41)}


def matching_project_commit_prefix(run: str, prefix_index: dict[int, set[str]]) -> str | None:
    lowered = run.lower()
    for length in range(min(40, len(lowered)), 6, -1):
        if lowered[:length] in prefix_index[length]:
            return lowered[:length]
    return None


def sanitize_project_commits_in_text(text: str, prefix_index: dict[int, set[str]]) -> tuple[str, int]:
    """Replace full or abbreviated project commit IDs in any hexadecimal run."""
    replacements = 0

    def replace(match: re.Match[str]) -> str:
        nonlocal replacements
        if matching_project_commit_prefix(match.group(0), prefix_index) is not None:
            replacements += 1
            return ANONYMOUS_COMMIT_TOKEN
        return match.group(0)

    return HEX_RUN_TEXT_RE.sub(replace, text), replacements


def decoded_pdf_streams(data: bytes) -> list[bytes]:
    """Decode Flate streams so metadata/text checks are not limited to raw PDF bytes."""
    decoded: list[bytes] = []
    for match in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", data, flags=re.DOTALL):
        stream = match.group(1)
        try:
            decoded.append(zlib.decompress(stream))
        except zlib.error:
            continue
    return decoded


def project_commit_leaks_in_bytes(
    member: str,
    data: bytes,
    prefix_index: dict[int, set[str]],
) -> list[dict]:
    payloads = [("content", data)]
    if member.lower().endswith(".pdf"):
        payloads.extend((f"pdf-stream-{index}", stream) for index, stream in enumerate(decoded_pdf_streams(data)))
    leaks: list[dict] = []
    seen: set[tuple[str, str, str]] = set()
    for where, payload in payloads:
        for match in HEX_RUN_BYTES_RE.finditer(payload):
            run = match.group(0).decode("ascii")
            prefix = matching_project_commit_prefix(run, prefix_index)
            if prefix is None:
                continue
            key = (where, prefix, run.lower())
            if key in seen:
                continue
            seen.add(key)
            leaks.append({"member": member, "where": where, "token": prefix, "kind": "project-commit"})
    return leaks


def sanitize_staged_project_commits(
    staged: list[tuple[str, bytes]],
    prefix_index: dict[int, set[str]],
) -> tuple[list[tuple[str, bytes]], list[dict]]:
    """Sanitize text; reject binary matches rather than corrupting binary documents."""
    sanitized: list[tuple[str, bytes]] = []
    report: list[dict] = []
    for member, data in staged:
        if Path(member).suffix.lower() in BINARY_SUFFIXES:
            leaks = project_commit_leaks_in_bytes(member, data, prefix_index)
            if leaks:
                raise RuntimeError(f"Binary member {member} contains project commit IDs; rebuild or redact it: {leaks[:3]}")
            sanitized.append((member, data))
            continue
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise RuntimeError(f"Non-UTF-8 member {member} requires explicit binary review") from exc
        clean_text, count = sanitize_project_commits_in_text(text, prefix_index)
        if count:
            report.append({"member": member, "replacements": count})
            data = clean_text.encode("utf-8")
        sanitized.append((member, data))
    return sanitized, report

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
    # Required tracked numerical-check helper; archived beside the Exp 110 check.
    "src/numeric_check.py",
    # Central Exp 90/95 Lean proofs and deterministic numerical evidence.
    "experiments/90_selection_sample_complexity_corr_vs_proper_vs_corr_recal_toy_theory_scaling_start_07Dec2026/lean/SelectionSC.lean",
    "experiments/90_selection_sample_complexity_corr_vs_proper_vs_corr_recal_toy_theory_scaling_start_07Dec2026/lean/SelectionSC/Basic.lean",
    "experiments/90_selection_sample_complexity_corr_vs_proper_vs_corr_recal_toy_theory_scaling_start_07Dec2026/lean/SelectionSC/Hoeffding.lean",
    "experiments/90_selection_sample_complexity_corr_vs_proper_vs_corr_recal_toy_theory_scaling_start_07Dec2026/lean/lakefile.toml",
    "experiments/90_selection_sample_complexity_corr_vs_proper_vs_corr_recal_toy_theory_scaling_start_07Dec2026/lean/lake-manifest.json",
    "experiments/90_selection_sample_complexity_corr_vs_proper_vs_corr_recal_toy_theory_scaling_start_07Dec2026/lean/lean-toolchain",
    "experiments/90_selection_sample_complexity_corr_vs_proper_vs_corr_recal_toy_theory_scaling_start_07Dec2026/lean/build_output_07Dec2026.txt",
    "experiments/90_selection_sample_complexity_corr_vs_proper_vs_corr_recal_toy_theory_scaling_start_07Dec2026/lean/axioms_output_07Dec2026.txt",
    "experiments/90_selection_sample_complexity_corr_vs_proper_vs_corr_recal_toy_theory_scaling_start_07Dec2026/results/theory_numerics.json",
    "experiments/90_selection_sample_complexity_corr_vs_proper_vs_corr_recal_toy_theory_scaling_start_07Dec2026/results/toy_exact.json",
    "experiments/95_lean_finite_n_regret_bound_raw_proper_selection_exp90_followup_start_14Dec2026/lean/Regret95.lean",
    "experiments/95_lean_finite_n_regret_bound_raw_proper_selection_exp90_followup_start_14Dec2026/lean/axioms_output_14Dec2026.txt",
    "experiments/95_lean_finite_n_regret_bound_raw_proper_selection_exp90_followup_start_14Dec2026/results/numerical_checks.json",
    # Exp 94 real multi-annotator summary tables (raw texts and internal QA excluded).
    "experiments/94_confirmatory_h4_four_unused_rating_sets_open_weight_judges_snap_start_13Dec2026/results/hypotheses.json",
    "experiments/94_confirmatory_h4_four_unused_rating_sets_open_weight_judges_snap_start_13Dec2026/results/part1_cells.csv",
    "experiments/94_confirmatory_h4_four_unused_rating_sets_open_weight_judges_snap_start_13Dec2026/results/part2_strata.csv",
    "experiments/94_confirmatory_h4_four_unused_rating_sets_open_weight_judges_snap_start_13Dec2026/results/part3_selection.csv",
    # Exp 99/100 preregistered primary and secondary numerical evidence.
    "experiments/99_confirmatory_h4_arena_pairwise_groups_open_weight_judges_snap_start_19Dec2026/primary_analysis/primary_results.json",
    "experiments/99_confirmatory_h4_arena_pairwise_groups_open_weight_judges_snap_start_19Dec2026/primary_analysis/PRIMARY_TABLE.md",
    "experiments/99_confirmatory_h4_arena_pairwise_groups_open_weight_judges_snap_start_19Dec2026/secondary_no_both_bad/primary_results.json",
    "experiments/99_confirmatory_h4_arena_pairwise_groups_open_weight_judges_snap_start_19Dec2026/secondary_no_both_bad/PRIMARY_TABLE.md",
    "experiments/99_confirmatory_h4_arena_pairwise_groups_open_weight_judges_snap_start_19Dec2026/manifest/manifest_summary.json",
    "experiments/99_confirmatory_h4_arena_pairwise_groups_open_weight_judges_snap_start_19Dec2026/stage1_sample_size_plan/sample_size_plan.json",
    "experiments/100_confirmatory_h4_xsumfaith_summary_factuality_open_weight_judges_snap_start_19Dec2026/primary_analysis/primary_results.json",
    "experiments/100_confirmatory_h4_xsumfaith_summary_factuality_open_weight_judges_snap_start_19Dec2026/primary_analysis/PRIMARY_TABLE.md",
    "experiments/100_confirmatory_h4_xsumfaith_summary_factuality_open_weight_judges_snap_start_19Dec2026/secondary_unanimous/primary_results.json",
    "experiments/100_confirmatory_h4_xsumfaith_summary_factuality_open_weight_judges_snap_start_19Dec2026/secondary_unanimous/PRIMARY_TABLE.md",
    "experiments/100_confirmatory_h4_xsumfaith_summary_factuality_open_weight_judges_snap_start_19Dec2026/manifest/manifest_summary.json",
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
    "experiments/122_lean_j_simplex_ambiguity_argmin_bridge_ordinal_grm_kappa_and_stacking_budget_start_23Dec2026/results/lean_check_122_report_round14_2026-12-23.json",
    "experiments/122_lean_j_simplex_ambiguity_argmin_bridge_ordinal_grm_kappa_and_stacking_budget_start_23Dec2026/results/numerical_check_122_report_round13_frozen.json",
    "experiments/122_lean_j_simplex_ambiguity_argmin_bridge_ordinal_grm_kappa_and_stacking_budget_start_23Dec2026/results/numerical_check_122_report_round14_2026-12-23.json",
    "experiments/122_lean_j_simplex_ambiguity_argmin_bridge_ordinal_grm_kappa_and_stacking_budget_start_23Dec2026/results/exp122_results.json",
    "experiments/123_adversarial_rater_corruption_breakdown_and_uncertainty_selective_escalation_aurc_start_23Dec2026/scripts/run_exp123.py",
    "experiments/123_adversarial_rater_corruption_breakdown_and_uncertainty_selective_escalation_aurc_start_23Dec2026/results/exp123_results.json",
    # Exp 125 Lean 4.36.0 Bessel-unbiased uncertainty & Spherical + exact GRM MLE / joint IRT / Bessel AURC
    "experiments/125_lean_bessel_unbiased_uncertainty_exact_grm_mle_latent_irt_and_spherical_score_start_23Dec2026/lean/lakefile.toml",
    "experiments/125_lean_bessel_unbiased_uncertainty_exact_grm_mle_latent_irt_and_spherical_score_start_23Dec2026/lean/lean-toolchain",
    "experiments/125_lean_bessel_unbiased_uncertainty_exact_grm_mle_latent_irt_and_spherical_score_start_23Dec2026/lean/BesselSpherical125.lean",
    "experiments/125_lean_bessel_unbiased_uncertainty_exact_grm_mle_latent_irt_and_spherical_score_start_23Dec2026/scripts/numerical_check_125.py",
    "experiments/125_lean_bessel_unbiased_uncertainty_exact_grm_mle_latent_irt_and_spherical_score_start_23Dec2026/scripts/run_exp125_bessel.py",
    "experiments/125_lean_bessel_unbiased_uncertainty_exact_grm_mle_latent_irt_and_spherical_score_start_23Dec2026/tests/test_exp125_bessel_guards.py",
    "experiments/125_lean_bessel_unbiased_uncertainty_exact_grm_mle_latent_irt_and_spherical_score_start_23Dec2026/results/lean_check_125_report.json",
    "experiments/125_lean_bessel_unbiased_uncertainty_exact_grm_mle_latent_irt_and_spherical_score_start_23Dec2026/results/numerical_check_125_report.json",
    "experiments/125_lean_bessel_unbiased_uncertainty_exact_grm_mle_latent_irt_and_spherical_score_start_23Dec2026/results/exp125_results.json",
    "experiments/125_lean_bessel_unbiased_uncertainty_exact_grm_mle_latent_irt_and_spherical_score_start_23Dec2026/PROTOCOL.md",
    "experiments/125_lean_bessel_unbiased_uncertainty_exact_grm_mle_latent_irt_and_spherical_score_start_23Dec2026/RESULTS.md",
    # Exp 126 multi-system leaderboard calibration & 20%-budget fast->flagship cascade
    "experiments/126_cost_aware_pareto_frontier_judge_routing_and_leaderboard_system_ranking_regret_start_23Dec2026/data/exp126_cohort_ids.json",
    "experiments/126_cost_aware_pareto_frontier_judge_routing_and_leaderboard_system_ranking_regret_start_23Dec2026/scripts/run_exp126_cascade.py",
    "experiments/126_cost_aware_pareto_frontier_judge_routing_and_leaderboard_system_ranking_regret_start_23Dec2026/tests/test_exp126_cascade_guards.py",
    "experiments/126_cost_aware_pareto_frontier_judge_routing_and_leaderboard_system_ranking_regret_start_23Dec2026/results/exp126_results.json",
    "experiments/126_cost_aware_pareto_frontier_judge_routing_and_leaderboard_system_ranking_regret_start_23Dec2026/PROTOCOL.md",
    "experiments/126_cost_aware_pareto_frontier_judge_routing_and_leaderboard_system_ranking_regret_start_23Dec2026/RESULTS.md",
    # Exp 124 preregistered fixed-split CR1 reanalysis & real single-human-vote escalation
    "experiments/124_validation_fitted_skill_and_single_rating_escalation_start_23Dec2026/PROTOCOL.md",
    "experiments/124_validation_fitted_skill_and_single_rating_escalation_start_23Dec2026/REGISTRATION.json",
    "experiments/124_validation_fitted_skill_and_single_rating_escalation_start_23Dec2026/results.md",
    "experiments/124_validation_fitted_skill_and_single_rating_escalation_start_23Dec2026/manifest/input_manifest.json",
    "experiments/124_validation_fitted_skill_and_single_rating_escalation_start_23Dec2026/scripts/pool_io.py",
    "experiments/124_validation_fitted_skill_and_single_rating_escalation_start_23Dec2026/scripts/preflight_inputs.py",
    "experiments/124_validation_fitted_skill_and_single_rating_escalation_start_23Dec2026/scripts/run_exp124.py",
    "experiments/124_validation_fitted_skill_and_single_rating_escalation_start_23Dec2026/tests/test_exp124.py",
    "experiments/124_validation_fitted_skill_and_single_rating_escalation_start_23Dec2026/results/exp124_results.json",
    "experiments/124_validation_fitted_skill_and_single_rating_escalation_start_23Dec2026/results/escalation_fixed_split.csv",
    # Exp 127 Lean 4 single-rating & pair-L1 RPS + matched-budget shootout
    "experiments/127_lean_single_rating_unbiasedness_pair_rps_and_recal_vs_stacking_crossover_start_25Dec2026/README.md",
    "experiments/127_lean_single_rating_unbiasedness_pair_rps_and_recal_vs_stacking_crossover_start_25Dec2026/RESULTS.md",
    "experiments/127_lean_single_rating_unbiasedness_pair_rps_and_recal_vs_stacking_crossover_start_25Dec2026/lean/lakefile.toml",
    "experiments/127_lean_single_rating_unbiasedness_pair_rps_and_recal_vs_stacking_crossover_start_25Dec2026/lean/lake-manifest.json",
    "experiments/127_lean_single_rating_unbiasedness_pair_rps_and_recal_vs_stacking_crossover_start_25Dec2026/lean/lean-toolchain",
    "experiments/127_lean_single_rating_unbiasedness_pair_rps_and_recal_vs_stacking_crossover_start_25Dec2026/lean/SingleRatingPairRPS127.lean",
    "experiments/127_lean_single_rating_unbiasedness_pair_rps_and_recal_vs_stacking_crossover_start_25Dec2026/scripts/numerical_check_127.py",
    "experiments/127_lean_single_rating_unbiasedness_pair_rps_and_recal_vs_stacking_crossover_start_25Dec2026/scripts/run_exp127.py",
    "experiments/127_lean_single_rating_unbiasedness_pair_rps_and_recal_vs_stacking_crossover_start_25Dec2026/tests/test_exp127_guards.py",
    "experiments/127_lean_single_rating_unbiasedness_pair_rps_and_recal_vs_stacking_crossover_start_25Dec2026/results/lean_check_127_report.json",
    "experiments/127_lean_single_rating_unbiasedness_pair_rps_and_recal_vs_stacking_crossover_start_25Dec2026/results/numerical_check_127.json",
    "experiments/127_lean_single_rating_unbiasedness_pair_rps_and_recal_vs_stacking_crossover_start_25Dec2026/results/exp127_summary.json",
    "experiments/127_lean_single_rating_unbiasedness_pair_rps_and_recal_vs_stacking_crossover_start_25Dec2026/results/exp127_per_pool.csv",
    # Exp 128 full cost-Pareto routing curve & within-cluster multi-response preference
    "experiments/128_cost_pareto_routing_curve_and_paired_prompt_preference_accuracy_start_25Dec2026/README.md",
    "experiments/128_cost_pareto_routing_curve_and_paired_prompt_preference_accuracy_start_25Dec2026/RESULTS.md",
    "experiments/128_cost_pareto_routing_curve_and_paired_prompt_preference_accuracy_start_25Dec2026/scripts/run_exp128.py",
    "experiments/128_cost_pareto_routing_curve_and_paired_prompt_preference_accuracy_start_25Dec2026/tests/test_exp128_guards.py",
    "experiments/128_cost_pareto_routing_curve_and_paired_prompt_preference_accuracy_start_25Dec2026/results/exp128_summary.json",
    "experiments/128_cost_pareto_routing_curve_and_paired_prompt_preference_accuracy_start_25Dec2026/results/exp128a_pareto_per_pool.csv",
    "experiments/128_cost_pareto_routing_curve_and_paired_prompt_preference_accuracy_start_25Dec2026/results/exp128b_within_cluster_per_pool.csv",
    # Exp 64 2025-2026 systematic arXiv literature audit (de-identified census tables & summary)
    "experiments/64_systematic_2025_2026_judge_and_agent_audit_mechanisms_and_lean_proofs_start_28Nov2026/results/audit_summary.json",
    "experiments/64_systematic_2025_2026_judge_and_agent_audit_mechanisms_and_lean_proofs_start_28Nov2026/results/systematic_census.csv",
    "experiments/64_systematic_2025_2026_judge_and_agent_audit_mechanisms_and_lean_proofs_start_28Nov2026/results/screening_log.csv",
    # Exp 129 symmetric matched-budget 2p recalibration & 200-split CR1 variance decomposition
    "experiments/129_symmetric_2p_recalibration_and_unconditional_selection_variance_decomposition_start_25Dec2026/README.md",
    "experiments/129_symmetric_2p_recalibration_and_unconditional_selection_variance_decomposition_start_25Dec2026/RESULTS.md",
    "experiments/129_symmetric_2p_recalibration_and_unconditional_selection_variance_decomposition_start_25Dec2026/scripts/run_exp129.py",
    "experiments/129_symmetric_2p_recalibration_and_unconditional_selection_variance_decomposition_start_25Dec2026/tests/test_exp129_guards.py",
    "experiments/129_symmetric_2p_recalibration_and_unconditional_selection_variance_decomposition_start_25Dec2026/results/exp129_summary.json",
    "experiments/129_symmetric_2p_recalibration_and_unconditional_selection_variance_decomposition_start_25Dec2026/results/exp129a_per_pool.csv",
    "experiments/129_symmetric_2p_recalibration_and_unconditional_selection_variance_decomposition_start_25Dec2026/results/exp129b_variance_decomp.csv",
    # Exp 130 Lean 4 general-K ordinal cutpoint-recal theory + CV3-Pr+2p + exact LTV variance decomposition
    "experiments/130_lean_general_k_ordinal_cutpoint_recal_cv2p_and_exact_variance_start_25Dec2026/README.md",
    "experiments/130_lean_general_k_ordinal_cutpoint_recal_cv2p_and_exact_variance_start_25Dec2026/RESULTS.md",
    "experiments/130_lean_general_k_ordinal_cutpoint_recal_cv2p_and_exact_variance_start_25Dec2026/lean/lakefile.toml",
    "experiments/130_lean_general_k_ordinal_cutpoint_recal_cv2p_and_exact_variance_start_25Dec2026/lean/lake-manifest.json",
    "experiments/130_lean_general_k_ordinal_cutpoint_recal_cv2p_and_exact_variance_start_25Dec2026/lean/lean-toolchain",
    "experiments/130_lean_general_k_ordinal_cutpoint_recal_cv2p_and_exact_variance_start_25Dec2026/lean/OrdinalCutpoint130.lean",
    "experiments/130_lean_general_k_ordinal_cutpoint_recal_cv2p_and_exact_variance_start_25Dec2026/scripts/numerical_check_130.py",
    "experiments/130_lean_general_k_ordinal_cutpoint_recal_cv2p_and_exact_variance_start_25Dec2026/scripts/run_exp130.py",
    "experiments/130_lean_general_k_ordinal_cutpoint_recal_cv2p_and_exact_variance_start_25Dec2026/tests/test_exp130_guards.py",
    "experiments/130_lean_general_k_ordinal_cutpoint_recal_cv2p_and_exact_variance_start_25Dec2026/results/lean_check_130_report.json",
    "experiments/130_lean_general_k_ordinal_cutpoint_recal_cv2p_and_exact_variance_start_25Dec2026/results/numerical_check_130.json",
    "experiments/130_lean_general_k_ordinal_cutpoint_recal_cv2p_and_exact_variance_start_25Dec2026/results/exp130_summary.json",
    "experiments/130_lean_general_k_ordinal_cutpoint_recal_cv2p_and_exact_variance_start_25Dec2026/results/exp130b_cv2p_per_pool.csv",
    "experiments/130_lean_general_k_ordinal_cutpoint_recal_cv2p_and_exact_variance_start_25Dec2026/results/exp130c_exact_variance_decomp.csv",
    # Exp 131 Lean 4 simplex-constrained cutpoint recalibration & infinite-N separation + OOS diagnostic & Cluster-CV3 2p
    "experiments/131_lean_simplex_constrained_recal_infinite_n_separation_and_out_of_sample_diagnostic_start_25Dec2026/README.md",
    "experiments/131_lean_simplex_constrained_recal_infinite_n_separation_and_out_of_sample_diagnostic_start_25Dec2026/RESULTS.md",
    "experiments/131_lean_simplex_constrained_recal_infinite_n_separation_and_out_of_sample_diagnostic_start_25Dec2026/lean/lakefile.toml",
    "experiments/131_lean_simplex_constrained_recal_infinite_n_separation_and_out_of_sample_diagnostic_start_25Dec2026/lean/lake-manifest.json",
    "experiments/131_lean_simplex_constrained_recal_infinite_n_separation_and_out_of_sample_diagnostic_start_25Dec2026/lean/lean-toolchain",
    "experiments/131_lean_simplex_constrained_recal_infinite_n_separation_and_out_of_sample_diagnostic_start_25Dec2026/lean/SimplexMonotoneSeparation131.lean",
    "experiments/131_lean_simplex_constrained_recal_infinite_n_separation_and_out_of_sample_diagnostic_start_25Dec2026/scripts/numerical_check_131.py",
    "experiments/131_lean_simplex_constrained_recal_infinite_n_separation_and_out_of_sample_diagnostic_start_25Dec2026/scripts/run_exp131.py",
    "experiments/131_lean_simplex_constrained_recal_infinite_n_separation_and_out_of_sample_diagnostic_start_25Dec2026/tests/test_exp131_guards.py",
    "experiments/131_lean_simplex_constrained_recal_infinite_n_separation_and_out_of_sample_diagnostic_start_25Dec2026/results/lean_check_131_report.json",
    "experiments/131_lean_simplex_constrained_recal_infinite_n_separation_and_out_of_sample_diagnostic_start_25Dec2026/results/numerical_check_131.json",
    "experiments/131_lean_simplex_constrained_recal_infinite_n_separation_and_out_of_sample_diagnostic_start_25Dec2026/results/exp131_summary.json",
    "experiments/131_lean_simplex_constrained_recal_infinite_n_separation_and_out_of_sample_diagnostic_start_25Dec2026/results/exp131b_oos_diagnostic.csv",
    "experiments/131_lean_simplex_constrained_recal_infinite_n_separation_and_out_of_sample_diagnostic_start_25Dec2026/results/exp131c_cluster_cv2p_per_pool.csv",
]


def _sanitize_bytes(rel_path: str, data: bytes) -> bytes:
    """Sanitize known local filesystem paths and workspace labels before archiving."""
    if "100_confirmatory_h4_" in rel_path and rel_path.endswith("primary_results.json"):
        obj = json.loads(data.decode("utf-8"))
        if isinstance(obj.get("argv"), list):
            obj["argv"] = ["anonymous_analysis_command"]
        return (json.dumps(obj, indent=2) + "\n").encode("utf-8")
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
    if "124_validation_fitted_skill_and_single_rating_escalation_" in rel_path and rel_path.endswith((".json", ".py", ".md")):
        return data.decode("utf-8").replace("_snap_", "_cluster_").encode("utf-8")
    if rel_path.endswith("lean_check_127_report.json"):
        obj = json.loads(data.decode("utf-8"))
        obj["project"] = "code/exp127_lean"
        return (json.dumps(obj, indent=2) + "\n").encode("utf-8")
    if rel_path.endswith("lean_check_130_report.json"):
        obj = json.loads(data.decode("utf-8"))
        obj["project"] = "code/exp130_lean"
        return (json.dumps(obj, indent=2) + "\n").encode("utf-8")
    if rel_path.endswith("lean_check_131_report.json"):
        obj = json.loads(data.decode("utf-8"))
        obj["project"] = "code/exp131_lean"
        if "file" in obj:
            obj["file"] = "code/exp131_lean/SimplexMonotoneSeparation131.lean"
        if "command" in obj:
            obj["command"] = "lake env lean SimplexMonotoneSeparation131.lean (copy with #print axioms appended)"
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
    if rel_path == "src/numeric_check.py":
        return "experiments/exp110/scripts/numeric_check.py"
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
        "proofs (`experiments/exp90/`, `experiments/exp95/`, `experiments/exp108/`, `experiments/exp110/`,\n"
        "`experiments/exp115/`, `experiments/exp119/`, `experiments/exp122/`, `experiments/exp125/`, `experiments/exp127/`, `experiments/exp130/`, `experiments/exp131/`), and de-identified\n"
        "reproduction scripts and summary tables for the central Exps 90--131 evidence.\n\n"
        "## Verification\n"
        "- Lean 4 proofs: run `lake build` inside `experiments/exp90/lean` and `experiments/exp110/lean`\n"
        "  (Lean 4.36.0 + Mathlib v4.36.0); from `exp90/lean`, check Exp 95 with\n"
        "  `lake env lean ../../exp95/lean/Regret95.lean`.\n"
        "- Numerical checks: `python3 experiments/exp110/scripts/numerical_check_exp110.py`.\n"
        "- Selection analyses: `python3 experiments/exp111/scripts/run_exp111.py` and\n"
        "  `python3 experiments/exp112/scripts/run_exp112.py` (when included). Exp 99/100 primary and\n"
        "  secondary JSON results and Exp 94 summary CSVs are included without raw private texts.\n\n"
        f"Total archived files: {len(members) + 1}\n"
    )
    return text.encode("utf-8")


def build_archive(out_path: Path) -> dict:
    """Build the anonymized zip archive and fail closed on any identifying string."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    commit_ids = project_commit_ids()
    prefix_index = project_commit_prefix_index(commit_ids)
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

    # 4. README, then sanitize every staged text member and reject binary matches.
    readme = ("README_ANONYMOUS_SUPPLEMENT.md", _readme_bytes([a for a, _ in staged]))
    staged.insert(0, readme)
    staged, sanitizations = sanitize_staged_project_commits(staged, prefix_index)

    # Write deterministic zip (fixed timestamp for reproducible sha256)
    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for arcname, data in staged:
            zi = zipfile.ZipInfo(filename=arcname, date_time=(2026, 12, 21, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zf.writestr(zi, data)

    leaks = scan_archive(out_path, prefix_index=prefix_index)
    if leaks:
        out_path.unlink(missing_ok=True)
        raise RuntimeError(f"Anonymization scan failed closed with {len(leaks)} finding(s): {leaks[:5]}")
    sha256 = hashlib.sha256(out_path.read_bytes()).hexdigest()
    return {
        "out_path": str(out_path),
        "n_files": len(staged),
        "size_bytes": out_path.stat().st_size,
        "sha256": sha256,
        "leaks": leaks,
        "project_commit_ids_checked": len(commit_ids),
        "project_commit_sanitizations": sanitizations,
    }


def scan_archive(
    zip_path: Path,
    forbidden_tokens: list[str] | None = None,
    prefix_index: dict[int, set[str]] | None = None,
) -> list[dict]:
    """Scan filenames, raw bytes, and decoded PDF streams for identities and project commits."""
    tokens = FORBIDDEN_TOKENS if forbidden_tokens is None else forbidden_tokens
    if prefix_index is None:
        prefix_index = project_commit_prefix_index(project_commit_ids())
    leaks: list[dict] = []
    with zipfile.ZipFile(zip_path, "r") as zf:
        for info in zf.infolist():
            name_low = info.filename.lower()
            for tok in tokens:
                if tok in name_low:
                    leaks.append({"member": info.filename, "where": "filename", "token": tok})
            for finding in project_commit_leaks_in_bytes(info.filename, info.filename.encode("utf-8"), prefix_index):
                finding["where"] = "filename"
                leaks.append(finding)
            raw = zf.read(info.filename)
            payloads = [("content", raw)]
            if info.filename.lower().endswith(".pdf"):
                payloads.extend(
                    (f"pdf-stream-{index}", stream)
                    for index, stream in enumerate(decoded_pdf_streams(raw))
                )
            for where, payload in payloads:
                text_low = payload.decode("latin-1").lower()
                for tok in tokens:
                    if tok in text_low:
                        leaks.append({"member": info.filename, "where": where, "token": tok})
            leaks.extend(project_commit_leaks_in_bytes(info.filename, raw, prefix_index))
    unique: dict[str, dict] = {}
    for finding in leaks:
        unique[json.dumps(finding, sort_keys=True)] = finding
    return list(unique.values())


def main() -> int:
    ap = argparse.ArgumentParser(description="Build and audit anonymized ICML 2027 supplement zip.")
    ap.add_argument(
        "--out",
        default="/tmp/icml2027_anonymous_supplement.zip",
        help="Output .zip path (default: /tmp/icml2027_anonymous_supplement.zip)",
    )
    ap.add_argument("--receipt", help="Optional JSON build receipt path; absolute local paths are omitted")
    args = ap.parse_args()
    res = build_archive(Path(args.out))
    if args.receipt:
        receipt = {key: value for key, value in res.items() if key != "out_path"}
        receipt["archive"] = Path(args.out).name
        receipt["scan_scope"] = "all filenames/raw bytes/decoded PDF Flate streams; reachable project commit prefixes 7-40"
        receipt_path = Path(args.receipt)
        receipt_path.parent.mkdir(parents=True, exist_ok=True)
        receipt_path.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
