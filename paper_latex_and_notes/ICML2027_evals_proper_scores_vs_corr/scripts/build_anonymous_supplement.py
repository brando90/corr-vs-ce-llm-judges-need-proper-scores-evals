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
import gzip
import hashlib
import json
import math
import re
import subprocess
import zipfile
import zlib
from collections import Counter
from decimal import Decimal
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
    if lowered[:7] not in prefix_index[7]:
        return None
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


def _payloads(member: str, data: bytes):
    yield "content", data
    if member.lower().endswith(".gz"):
        yield "gzip-content", gzip.decompress(data)
    if member.lower().endswith(".pdf"):
        for index, stream in enumerate(decoded_pdf_streams(data)):
            yield f"pdf-stream-{index}", stream


def project_commit_leaks_in_bytes(
    member: str,
    data: bytes,
    prefix_index: dict[int, set[str]],
) -> list[dict]:
    leaks: list[dict] = []
    seen: set[tuple[str, str, str]] = set()
    for where, payload in _payloads(member, data):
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
    "_build",
    "build_receipts",
    "dist",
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

EXP94 = "experiments/94_confirmatory_h4_four_unused_rating_sets_open_weight_judges_snap_start_13Dec2026"
EXP109 = "experiments/109_confirmatory_h4_frank_cnndm_summary_factuality_draft_registration_start_21Dec2026"
EXP148 = "experiments/148_frank_cnndm_ordinal_error_types_open_weight_start_30Dec2026"
# Leave article text, sentences, prompts, human labels and local logs external.
FILES148 = (
    "PREREG.md", "PROTOCOL.md", "prepare.py", "data_receipt.json", "forecast.py",
    "batch.sh", "analyze.py", "test_analysis148.py", "results.json",
    *(f"forecasts/{i}.{ext}" for i in range(5) for ext in ("json", "jsonl")),
)
EXP149 = "experiments/149_wikipedia_aggression_ordinal_selection_start_30Dec2026"
FILES149 = (
    "PREREG.md", "PROTOCOL.md", "prepare.py", "pilot_receipt.json", "main_receipt.json",
    "forecast.py", "batch.sh", "analyze.py", "test_selection149.py", "verify149.py", "pilot.json", "results.json",
    *(f"forecasts/{phase}/{i}.{ext}" for phase in ("pilot", "main")
      for i in range(4) for ext in ("json", "jsonl")),
)
AUDIT_RUNNERS = {
    99: "experiments/99_confirmatory_h4_arena_pairwise_groups_open_weight_judges_snap_start_19Dec2026",
    100: "experiments/100_confirmatory_h4_xsumfaith_summary_factuality_open_weight_judges_snap_start_19Dec2026",
}
EXP132 = "experiments/132_source_grouped_selection_and_single_draw_triage_start_25Dec2026"
EXP136 = "experiments/136_frank_and_arena_batch_disjoint_selection_start_25Dec2026"
EXP135 = "experiments/135_two_vote_mean_correlation_at_fixed_budget_start_25Dec2026"
EXP134 = "experiments/134_separate_selection_and_recalibration_pass_rate_start_25Dec2026"
EXP133 = "experiments/133_mean_error_vs_distribution_with_matched_recalibration_start_25Dec2026"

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
    # Exp 94 numeric analysis, protocol and tables. Construct text-free inputs below.
    *(f"{EXP94}/{name}" for name in (
        "PROTOCOL.md", "AMENDMENT_01.md", "AMENDMENT_02.md", "scripts/run_exp94.py",
        "results/hypotheses.json", "results/part1_cells.csv", "results/part2_strata.csv",
        "results/part3_selection.csv",
    )),
    # Exp 99/100 preregistered primary and secondary numerical evidence.
    *(f"{root}/scripts/{name}.py" for n, root in AUDIT_RUNNERS.items() for name in (
        f"build_manifest{n}", f"exp{n}_lib", f"exp{n}_pilot_lib", f"preflight_tokens{n}", f"run_exp{n}",
    )),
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
    # Exp 111 includes only the runner and aggregate results. No task-level arrays.
    "experiments/111_multi_frontier_above_base_rate_codespec_human_ratings_selection_start_21Dec2026/scripts/run_exp111.py",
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
    *(f"{EXP132}/{name}" for name in (
        "PROTOCOL.md", "BASELINE_PROTOCOL.md", "run_a.py", "test_a.py", "run_b.py",
        "test_b.py", "combine.py", "test_combine.py", "results_a.json", "results_b.json",
        "results_c.json", "primary.json", "replay94.py", "test_replay94.py", "replay94.json",
    )),
    *(f"{EXP136}/{name}" for name in ("PROTOCOL.md", "run136.py", "test136.py", "results136.json")),
    *(f"{EXP135}/{name}" for name in ("PROTOCOL.md", "run135.py", "test135.py", "results135.json")),
    *(f"{EXP134}/{name}" for name in ("PROTOCOL.md", "run134.py", "test134.py", "results134.json")),
    *(f"{EXP133}/{name}" for name in ("PROTOCOL.md", "run133.py", "test133.py", "results133.json")),
    # Exp 144 preregistered unseen HANNA individual frontier study (MIT-licensed, de-identified results, forecasts & scripts)
    "experiments/144_preregistered_unconfounded_unseen_hanna_individual_frontier_selection_start_27Dec2026/PROTOCOL.md",
    "experiments/144_preregistered_unconfounded_unseen_hanna_individual_frontier_selection_start_27Dec2026/REGISTRATION.json",
    "experiments/144_preregistered_unconfounded_unseen_hanna_individual_frontier_selection_start_27Dec2026/README.md",
    "experiments/144_preregistered_unconfounded_unseen_hanna_individual_frontier_selection_start_27Dec2026/RESULTS.md",
    "experiments/144_preregistered_unconfounded_unseen_hanna_individual_frontier_selection_start_27Dec2026/data/HANNA_LICENSE.txt",
    "experiments/144_preregistered_unconfounded_unseen_hanna_individual_frontier_selection_start_27Dec2026/data/frozen_items_manifest.json",
    "experiments/144_preregistered_unconfounded_unseen_hanna_individual_frontier_selection_start_27Dec2026/data/human_ratings.json",
    "experiments/144_preregistered_unconfounded_unseen_hanna_individual_frontier_selection_start_27Dec2026/forecasts/anthropic__claude-opus-5-5.jsonl",
    "experiments/144_preregistered_unconfounded_unseen_hanna_individual_frontier_selection_start_27Dec2026/forecasts/anthropic__claude-sonnet-5-5.jsonl",
    "experiments/144_preregistered_unconfounded_unseen_hanna_individual_frontier_selection_start_27Dec2026/forecasts/google__gemini-4-carbon-low.jsonl",
    "experiments/144_preregistered_unconfounded_unseen_hanna_individual_frontier_selection_start_27Dec2026/forecasts/google__gemini-4-neon-low.jsonl",
    "experiments/144_preregistered_unconfounded_unseen_hanna_individual_frontier_selection_start_27Dec2026/forecasts/openai__gpt-6.2-astra.jsonl",
    "experiments/144_preregistered_unconfounded_unseen_hanna_individual_frontier_selection_start_27Dec2026/forecasts/openai__gpt-6.3-astra.jsonl",
    "experiments/144_preregistered_unconfounded_unseen_hanna_individual_frontier_selection_start_27Dec2026/scripts/analyze_exp144.py",
    "experiments/144_preregistered_unconfounded_unseen_hanna_individual_frontier_selection_start_27Dec2026/tests/test_exp144_guards.py",
    "experiments/144_preregistered_unconfounded_unseen_hanna_individual_frontier_selection_start_27Dec2026/results/exp144_results.json",
    "experiments/144_preregistered_unconfounded_unseen_hanna_individual_frontier_selection_start_27Dec2026/results/exp144_per_judge.csv",
    # Exp 145 Lean 4.36.0 winner's-curse abstention & cluster Hoeffding + 8-panel multi-split margin gate
    "experiments/145_lean_winners_curse_abstention_theory_and_multisplit_nested_fallback_start_27Dec2026/README.md",
    "experiments/145_lean_winners_curse_abstention_theory_and_multisplit_nested_fallback_start_27Dec2026/RESULTS.md",
    "experiments/145_lean_winners_curse_abstention_theory_and_multisplit_nested_fallback_start_27Dec2026/lean/lakefile.toml",
    "experiments/145_lean_winners_curse_abstention_theory_and_multisplit_nested_fallback_start_27Dec2026/lean/lake-manifest.json",
    "experiments/145_lean_winners_curse_abstention_theory_and_multisplit_nested_fallback_start_27Dec2026/lean/lean-toolchain",
    "experiments/145_lean_winners_curse_abstention_theory_and_multisplit_nested_fallback_start_27Dec2026/lean/AbstentionGate145.lean",
    "experiments/145_lean_winners_curse_abstention_theory_and_multisplit_nested_fallback_start_27Dec2026/scripts/numerical_check_145.py",
    "experiments/145_lean_winners_curse_abstention_theory_and_multisplit_nested_fallback_start_27Dec2026/scripts/run_exp145.py",
    "experiments/145_lean_winners_curse_abstention_theory_and_multisplit_nested_fallback_start_27Dec2026/tests/test_exp145_guards.py",
    "experiments/145_lean_winners_curse_abstention_theory_and_multisplit_nested_fallback_start_27Dec2026/results/lean_check_145_report.json",
    "experiments/145_lean_winners_curse_abstention_theory_and_multisplit_nested_fallback_start_27Dec2026/results/numerical_check_145.json",
    "experiments/145_lean_winners_curse_abstention_theory_and_multisplit_nested_fallback_start_27Dec2026/results/exp145_summary.json",
    "experiments/145_lean_winners_curse_abstention_theory_and_multisplit_nested_fallback_start_27Dec2026/results/exp145_per_panel.csv",
    # Exp 146 preregistered unseen D3CODE polarized frontier study (CC-BY-4.0, zero raw comment text, de-identified)
    "experiments/146_preregistered_unconfounded_unseen_d3code_polarized_frontier_selection_start_28Dec2026/PROTOCOL.md",
    "experiments/146_preregistered_unconfounded_unseen_d3code_polarized_frontier_selection_start_28Dec2026/REGISTRATION.json",
    "experiments/146_preregistered_unconfounded_unseen_d3code_polarized_frontier_selection_start_28Dec2026/README.md",
    "experiments/146_preregistered_unconfounded_unseen_d3code_polarized_frontier_selection_start_28Dec2026/RESULTS.md",
    "experiments/146_preregistered_unconfounded_unseen_d3code_polarized_frontier_selection_start_28Dec2026/data/frozen_items_manifest.json",
    "experiments/146_preregistered_unconfounded_unseen_d3code_polarized_frontier_selection_start_28Dec2026/data/human_ratings.json",
    "experiments/146_preregistered_unconfounded_unseen_d3code_polarized_frontier_selection_start_28Dec2026/forecasts/anthropic__claude-opus-5-5.jsonl",
    "experiments/146_preregistered_unconfounded_unseen_d3code_polarized_frontier_selection_start_28Dec2026/forecasts/anthropic__claude-sonnet-5-5.jsonl",
    "experiments/146_preregistered_unconfounded_unseen_d3code_polarized_frontier_selection_start_28Dec2026/forecasts/google__gemini-4-carbon-low.jsonl",
    "experiments/146_preregistered_unconfounded_unseen_d3code_polarized_frontier_selection_start_28Dec2026/forecasts/google__gemini-4-neon-low.jsonl",
    "experiments/146_preregistered_unconfounded_unseen_d3code_polarized_frontier_selection_start_28Dec2026/forecasts/openai__gpt-6.2-astra.jsonl",
    "experiments/146_preregistered_unconfounded_unseen_d3code_polarized_frontier_selection_start_28Dec2026/forecasts/openai__gpt-6.3-astra.jsonl",
    "experiments/146_preregistered_unconfounded_unseen_d3code_polarized_frontier_selection_start_28Dec2026/scripts/analyze_exp146.py",
    "experiments/146_preregistered_unconfounded_unseen_d3code_polarized_frontier_selection_start_28Dec2026/scripts/analyze_exp146_postqa_corrections.py",
    "experiments/146_preregistered_unconfounded_unseen_d3code_polarized_frontier_selection_start_28Dec2026/tests/test_exp146_guards.py",
    "experiments/146_preregistered_unconfounded_unseen_d3code_polarized_frontier_selection_start_28Dec2026/results/exp146_results.json",
    "experiments/146_preregistered_unconfounded_unseen_d3code_polarized_frontier_selection_start_28Dec2026/results/exp146_postqa_corrections.json",
    "experiments/146_preregistered_unconfounded_unseen_d3code_polarized_frontier_selection_start_28Dec2026/results/exp146_per_judge.csv",
    # Exp 147 Lean 4.36.0 location-family vs. 4-way reversal + preregistered unseen ACL 2025 CulturalFamiliarity 3-paradigm study
    "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/PREREG.md",
    "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/PROTOCOL.md",
    "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/REGISTRATION.json",
    "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/README.md",
    "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/results.md",
    "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/HOW_TO_READ_RESULTS.md",
    "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/AMENDMENT_01_POSTQA.md",
    "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/roster_provenance.json",
    "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/lean/lakefile.toml",
    "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/lean/lake-manifest.json",
    "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/lean/lean-toolchain",
    "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/lean/MeanVsDist147.lean",
    "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/data/frozen_items_manifest.json",
    "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/data/human_ratings.json",
    "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/forecasts/anthropic__claude-opus-5-5__crowd_dist.jsonl",
    "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/forecasts/anthropic__claude-opus-5-5__rubric_conf.jsonl",
    "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/forecasts/anthropic__claude-opus-5-5__scalar.jsonl",
    "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/forecasts/google__gemini-4-neon-low__crowd_dist.jsonl",
    "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/forecasts/google__gemini-4-neon-low__rubric_conf.jsonl",
    "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/forecasts/google__gemini-4-neon-low__scalar.jsonl",
    "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/forecasts/openai__gpt-6.3-astra__crowd_dist.jsonl",
    "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/forecasts/openai__gpt-6.3-astra__rubric_conf.jsonl",
    "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/forecasts/openai__gpt-6.3-astra__scalar.jsonl",
    "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/forecasts/xai__grok-4.7-high__crowd_dist.jsonl",
    "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/forecasts/xai__grok-4.7-high__rubric_conf.jsonl",
    "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/forecasts/xai__grok-4.7-high__scalar.jsonl",
    "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/scripts/prepare_exp147.py",
    "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/scripts/elicit_exp147.py",
    "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/scripts/numerical_check_147.py",
    "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/scripts/analyze_exp147.py",
    "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/scripts/analyze_exp147_postqa_amendment.py",
    "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/tests/test_exp147_guards.py",
    "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/tests/test_exp147_postqa.py",
    "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/results/lean_check_147_report.json",
    "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/results/numerical_check_147.json",
    "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/results/exp147_results.json",
    "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/results/exp147_postqa_amendment.json",
    f"{EXP109}/manifest/task_manifest.jsonl.gz",
    f"{EXP109}/manifest/FRANK_LICENSE_MIT.txt",
    *(f"{EXP148}/{name}" for name in FILES148),
    *(f"{EXP149}/{name}" for name in FILES149),
]


def _sanitize_bytes(rel_path: str, data: bytes) -> bytes:
    """Sanitize known local filesystem paths and workspace labels before archiving."""
    if rel_path.startswith((f"{EXP148}/forecasts/", f"{EXP149}/forecasts/")):
        wiki = rel_path.startswith(f"{EXP149}/")
        width = 7 if wiki else 3
        pattern = r"[a-f0-9]{64}" if wiki else r"frk/[0-9a-f]{16}"
        expected = (1824 if "/pilot/" in rel_path else 3072) if wiki else 1235
        if rel_path.endswith(".jsonl"):
            rows = [json.loads(line) for line in data.splitlines()]
            for row in rows:
                if (set(row) != {"task_id", "tokens", "logits"}
                        or not re.fullmatch(pattern, row["task_id"])
                        or type(row["tokens"]) is not int or row["tokens"] <= 0
                        or not isinstance(row["logits"], list) or len(row["logits"]) != width
                        or not all(type(x) in (float, int) and math.isfinite(x) for x in row["logits"])):
                    raise ValueError("Unsafe or malformed archived forecast")
            if len(rows) != expected or len({r["task_id"] for r in rows}) != expected:
                raise ValueError("Incomplete archived forecast")
        elif set(json.loads(data)) != set(
                "model revision digit_ids min_length max_length input_tokens gpu torch transformers "
                "input_digest records peak_bytes sha256".split()):
            raise ValueError("Unexpected archived forecast metadata")
        return data
    if rel_path in {f"{root}/scripts/run_exp{n}.py" for n, root in AUDIT_RUNNERS.items()}:
        return re.sub(rb"(?m)^A real forecast needs the go note .*?\n", b"", data)
    if rel_path.startswith(EXP94 + "/") and rel_path.endswith(".md"):
        text = re.sub(r"(?m)^\*\*Doc link:\*\*[^\n]*\n\n?", "", data.decode())
        text = re.sub(r" Run by Grok Bot for Brando Miranda\.", "", text)
        return text.replace("SNAP skampere2", "the cluster").replace("SNAP", "the cluster").encode()
    if rel_path in {f"{EXP132}/PROTOCOL.md", f"{EXP132}/BASELINE_PROTOCOL.md", f"{EXP133}/PROTOCOL.md", f"{EXP134}/PROTOCOL.md", f"{EXP135}/PROTOCOL.md", f"{EXP136}/PROTOCOL.md"}:
        text = re.sub(r"(?m)^\*\*Doc link:?\*\*[^\n]*\n\n?", "", data.decode())
        return re.sub(r"\s+at [0-9a-f]{7,40}(?=\.)", "", text).encode()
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
    if ("144_preregistered_unconfounded_unseen_hanna_" in rel_path or "146_preregistered_unconfounded_unseen_d3code_" in rel_path or "147_preregistered_lean_and_unseen_acl2025_" in rel_path) and rel_path.endswith(".jsonl"):
        cleaned = []
        for line in data.decode("utf-8").splitlines():
            if line.strip():
                rec = json.loads(line)
                if "account" in rec:
                    rec["account"] = "subscription_cli"
                cleaned.append(json.dumps(rec))
        return ("\n".join(cleaned) + "\n").encode("utf-8")
    if rel_path.endswith("test_exp144_guards.py"):
        text = data.decode("utf-8").replace(
            '    for rel, expected_sha in reg["hashes"].items():\n'
            '        actual_sha = hashlib.sha256((EXP_DIR / rel).read_bytes()).hexdigest()\n'
            '        assert actual_sha == expected_sha, f"Frozen artifact modified: {rel}"',
            '    for rel, expected_sha in reg["hashes"].items():\n'
            '        if rel in {"scripts/prepare_hanna.py", "scripts/elicit_hanna.py", "scripts/analyze_exp144.py"}:\n'
            '            continue  # omitted or path-remapped for standalone anonymous archive\n'
            '        actual_sha = hashlib.sha256((EXP_DIR / rel).read_bytes()).hexdigest()\n'
            '        assert actual_sha == expected_sha, f"Frozen artifact modified: {rel}"',
        )
        return text.encode("utf-8")
    if rel_path.endswith(("analyze_exp144.py", "analyze_exp146.py")):
        text = data.decode("utf-8").replace(
            'REPO / "experiments/116_prospective_validation_only_pool_diagnostic_and_lodfo_prediction_start_22Dec2026/results/exp116_locked_prospective_model.json"',
            'REPO / "experiments/exp116/results/exp116_locked_prospective_model.json"',
        )
        return text.encode("utf-8")
    if "146_preregistered_unconfounded_unseen_d3code_" in rel_path and rel_path.endswith(".md"):
        text = data.decode("utf-8")
        for old, new in (
            ("(Brando, 12-16-2026)", "(project goal)"),
            ("`personal-codex` `~/.codex`, fallback `vals-codex`", "subscription CLI"),
            ("`stanford-claude` `~/.claude-su`, fallback `vals-claude`", "subscription CLI"),
            ("`personal-google-agy`", "subscription CLI"),
            ("`/tmp/exp146_texts_only.jsonl`", "`<external_texts_only.jsonl>`"),
            ("`vals-codex`", "`subscription-cli`"),
            ("`stanford-claude`", "`subscription-cli`"),
            ("`vals-claude`", "`subscription-cli`"),
            ("`personal-codex`", "`subscription-cli`"),
            ("`personal-google-agy`", "`subscription-cli`"),
        ):
            text = text.replace(old, new)
        return text.encode("utf-8")
    if rel_path.endswith("lean_check_145_report.json"):
        obj = json.loads(data.decode("utf-8"))
        obj["project"] = "code/exp145_lean"
        if "file" in obj:
            obj["file"] = "code/exp145_lean/AbstentionGate145.lean"
        if "command" in obj:
            obj["command"] = "lake env lean AbstentionGate145.lean (copy with #print axioms appended)"
        return (json.dumps(obj, indent=2) + "\n").encode("utf-8")
    if rel_path.endswith("elicit_exp147.py"):
        text = data.decode("utf-8")
        for old, new in (
            ("vals-codex", "subscription-cli-b"),
            (".codex-vals", ".cli-profile-b"),
            ("stanford-claude", "subscription-cli-d"),
            (".claude-su", ".cli-profile-d"),
            ("vals-claude", "subscription-cli-c"),
            (".claude-vals", ".cli-profile-c"),
            ("personal-codex", "subscription-cli-a"),
            ("personal-google-agy", "subscription-cli-e"),
            ("cursor-ultra", "subscription-cli-f"),
        ):
            text = text.replace(old, new)
        return text.encode("utf-8")
    if rel_path.endswith("lean_check_147_report.json"):
        obj = json.loads(data.decode("utf-8"))
        obj["project"] = "experiments/exp147/lean"
        if "file" in obj:
            obj["file"] = "experiments/exp147/lean/MeanVsDist147.lean"
        if "command" in obj:
            obj["command"] = "lake env lean MeanVsDist147.lean (copy with #print axioms appended)"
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
        "`experiments/exp115/`, `experiments/exp119/`, `experiments/exp122/`, `experiments/exp125/`, `experiments/exp127/`, `experiments/exp130/`, `experiments/exp131/`, `experiments/exp145/`, `experiments/exp147/`), and de-identified\n"
        "analysis scripts and summary tables for selected experiments through 149.\n\n"
        "## Reproduce Experiments 94, 132 and 133 offline\n\n"
        "Use a fresh copy. The commands overwrite the result files in that copy.\n"
        "With Python 3.11, NumPy 2.2.6, SciPy 1.16.3 and pytest 9.0.3, run from the extracted root\n\n"
        "```sh\ncd experiments/exp132\npython3 run_a.py\npython3 run_b.py\npython3 combine.py\n"
        "python3 replay94.py\npython3 -m pytest -q test_a.py test_b.py test_combine.py test_replay94.py\n"
        "cd ../exp133\npython3 run133.py\npython3 -m pytest -q test133.py\n```\n\n"
        "The independent replay in `replay94.py` recomputes the eight primary contrasts\n"
        "for Experiment 94 at 100 validation votes and checks them against the archived\n"
        "estimates. The optional draw-level comparison needs the original split logs.\n"
        "Experiment 133 compares mean-error and distributional selection before and after\n"
        "matched recalibration on the archived Experiment 112 and 117 forecasts.\n\n"
        "Part A also writes the matched-budget sensitivity in results_c.json. Compare the\n"
        "four Holm-adjusted contrasts in primary.json with the original archive.\n"
        "Part A uses only the Humicroedit subset of Experiment 94. Its input hashes refer\n"
        "to the compact files and anonymized hypotheses in this archive. The source keys\n"
        "preserve the ordering of unique lowercased headlines with whitespace collapsed.\n"
        "Part B uses the locked Experiment 116 rule and Experiment 117 forecasts. The\n"
        "registration identifier is masked. The probability and item checksums remain intact.\n"
        "Neither analysis regenerates judge forecasts or collects new ratings.\n\n"
        "The historical Experiment 94 analysis is in `experiments/exp94/scripts/run_exp94.py`.\n"
        "For that version, first decompress the numeric inputs in a scratch directory,\n"
        "leaving the originals intact. From the extracted root run\n\n"
        "```sh\ncd experiments/exp94\nmkdir -p scratch/forecasts\n"
        "gzip -dc data_frozen/items.jsonl.gz > scratch/items.jsonl\n"
        "for f in data_frozen/forecasts/*.jsonl.gz; do\n"
        "  gzip -dc \"$f\" > \"scratch/forecasts/$(basename \"$f\" .gz)\"\ndone\n"
        "python3 scripts/run_exp94.py --items scratch/items.jsonl --forecasts scratch/forecasts "
        "--workers 2 --outdir replay\n```\n\n"
        "The full script also refits calibrators and can be slow. Its historical checksums\n"
        "refer to the original files. The labels, label-token mass and forecasts are unchanged.\n"
        "The protocol describes five votes per Humicroedit item. The frozen data include 38\n"
        "items with ten votes. Both analyses use all votes, averaging within item.\n\n"
        "## Experiments 134 and 135, recalibration and two-vote averages\n\n"
        "From experiments/exp134, run python3 run134.py --helpsteer-only for both\n"
        "HelpSteer panels. This subset does not reproduce the nine-test adjustment.\n"
        "For the full study, supply benchmark_data.json and human_annotations_sentence.json\n"
        "from [FRANK](https://github.com/artidoro/frank/tree/80a88fb12cc0bfc17ff6ee2c5ebb0c4f4dd8a5f4/data) in the directory given by\n"
        "FRANK_RAW_DIR. The script checks both hashes before using them.\n\n"
        "```sh\nexport FRANK_RAW_DIR=/path/to/files\npython3 run134.py\n"
        "python3 -m pytest -q test134.py\ncd ../exp135\npython3 run135.py\npython3 -m pytest -q test135.py\n```\n\n"
        "## Experiment 136, grouping by elicitation batch\n\n"
        "Keep FRANK_RAW_DIR set as above. In experiments/exp136 run python3 run136.py.\n"
        "To also reproduce the Arena panel, install pyarrow and set ARENA_RAW_DIR to\n"
        "the [Arena 140K release](https://huggingface.co/datasets/lmarena-ai/arena-human-preference-140k/tree/6322995ab34d7c2693e3f47dd13fa5caa0789a74/data)\n"
        "root containing seven data/*.parquet shards.\n"
        "No dialogue text or Arena vote records are shipped. The script checks the join\n"
        "and uses the original label digest. Run python3 -m pytest -q test136.py.\n\n"
        "## Adapted data in Experiment 94\n\n"
        "The counts come from test splits released under [Creative Commons Attribution 4.0]"
        "(https://creativecommons.org/licenses/by/4.0/). We retained aggregate votes, item keys\n"
        "and model probabilities, omitting all source text and rater identifiers.\n\n"
        "- Nabil Hossain, John Krumm, Michael Gamon and\n"
        "Henry Kautz (2020), [SemEval-2020 Task 7. Assessing Humor in Edited News Headlines]"
        "(https://aclanthology.org/2020.semeval-1.98/). We used [Humicroedit](https://doi.org/10.5281/zenodo.3969509)\n"
        "  subtask 1 and substituted numerical group keys for original headlines.\n"
        "- Maarten Sap, Saadia Gabriel, Lianhui Qin, Dan Jurafsky, Noah A. Smith and Yejin Choi\n"
        "  (2020), [Social Bias Frames](https://huggingface.co/datasets/allenai/social_bias_frames).\n"
        "  We grouped the version 2 offensiveness ratings by post and kept posts with at least three votes.\n"
        "- Christopher Potts, Zhengxuan Wu, Atticus Geiger and Douwe Kiela (2021),\n"
        "  [DynaSent](https://github.com/cgpotts/dynasent). For both rounds of version 1.1,\n"
        "  the human counts combine neutral and mixed. The analysis sums the corresponding\n"
        "  forecast probabilities before scoring.\n\n"
        "## Adapted HelpSteer data\n\n"
        "NVIDIA released [HelpSteer2](https://huggingface.co/datasets/nvidia/HelpSteer2)\n"
        "and [HelpSteer3](https://huggingface.co/datasets/nvidia/HelpSteer3) under\n"
        "[Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/).\n"
        "We sampled items, aggregated human votes into counts and omitted the source text.\n"
        "HelpSteer3 counts follow the presentation order of each pair.\n\n"
        "## Scope of earlier experiments\n\n"
        "Experiments 99 and 100 include their manifest builders, score functions, primary\n"
        "analysis code and aggregate results for inspection. The primary scripts omit an\n"
        "identifying line from each opening docstring. They depend on local pilot modules\n"
        "and restricted inputs omitted from this archive.\n\n"
        "Some earlier scripts document the analysis and require inputs or paths absent\n"
        "from this archive. For example, run_exp131.py depends on the Experiment 39\n"
        "rating bundle, Experiment 96 inputs, FRANK label reconstruction, and the original\n"
        "directory names. Use the included summary tables for those results.\n\n"
        "## Verification\n"
        "- Lean 4 proofs: run `lake build` inside `experiments/exp90/lean` and `experiments/exp110/lean`\n"
        "  (Lean 4.36.0 + Mathlib v4.36.0); from `exp90/lean`, check Exp 95 with\n"
        "  `lake env lean ../../exp95/lean/Regret95.lean`.\n"
        "- Numerical checks: `python3 experiments/exp110/scripts/numerical_check_exp110.py`.\n"
        "- Experiment 111 provides aggregate evidence only. Task-level inputs are omitted.\n"
        "- Experiments 99/100 primary and\n"
        "  secondary JSON results and Exp 94 summary CSVs are included without raw private texts.\n\n"
        f"Total archived files: {len(members) + 1}\n"
    )
    return text.encode("utf-8")


def _compact_exp94(read_input, tracked: set[Path], expected: dict[str, str]):
    """Reproduce the original seven judges on four sets without any item text."""
    root = REPO_DIR / EXP94
    items = root / "data_frozen/items.jsonl.gz"
    forecasts = sorted(p for p in tracked if p.parent == items.parent / "forecasts"
                       and p.name.endswith(".jsonl.gz"))
    paths = [items, *forecasts, root / "results/hypotheses.json"]
    if len(forecasts) != 7 or set(expected) != {p.relative_to(root).as_posix() for p in paths}:
        raise ValueError("Incomplete Experiment 94 inputs to Experiment 132")

    def verified_bytes(path: Path):
        data = read_input(path)
        if hashlib.sha256(data).hexdigest() != expected[path.relative_to(root).as_posix()]:
            raise ValueError(f"Changed frozen Experiment 94 input: {path.name}")
        return data

    verified_bytes(root / "results/hypotheses.json")  # Curated separately.
    sizes = {"humicroedit": 3024, "sbic_offensive": 4087, "dynasent_r1": 3600, "dynasent_r2": 720}
    ids = {}
    for path in [items, *forecasts]:
        rows = list(map(json.loads, gzip.decompress(verified_bytes(path)).splitlines()))
        row_ids = {r["id"]: r["set"] for r in rows}
        if (Counter(row_ids.values()) != sizes or len(row_ids) != len(rows) or (ids and row_ids != ids)
                or not all(re.fullmatch(r"(?:humicroedit|sbic_offensive)/[0-9]+|dynasent_r([12])/r\1-[0-9]+", i)
                           and i.startswith(s + "/") for i, s in row_ids.items())):
            raise ValueError(f"Unexpected Experiment 94 identifiers in {path.name}")
        ids = row_ids
        if path == items:
            names = {r["id"]: " ".join(r["fields"]["original"].lower().split())
                     for r in rows if r["set"] == "humicroedit"}
            ranks = {name: f"{i:04d}" for i, name in enumerate(sorted(set(names.values())))}
            if len(ranks) != 1031 or "" in ranks:
                raise ValueError("Unexpected Humicroedit source groups")
            subset = [dict(set=r["set"], id=r["id"], counts=r["counts"]) for r in rows]
            for r in subset:
                if r["set"] == "humicroedit":
                    r["fields"] = {"original": ranks[names[r["id"]]]}
        else:
            subset = [dict(set=r["set"], id=r["id"], p_raw=r["p_raw"], cand_mass=r["cand_mass"])
                      for r in rows]
        lines = "".join(json.dumps(r, separators=(",", ":"), allow_nan=False) + "\n" for r in subset)
        # Leading zeros in a small probability's fractional digits can resemble
        # a short commit ID. Use exact decimal scientific notation before scanning.
        lines = re.sub(r"\b0\.000[0-9]+(?=[,}\]])", lambda m: format(Decimal(m[0]), "e"), lines)
        yield _anonymized_arcname(path.relative_to(REPO_DIR).as_posix()), gzip.compress(lines.encode(), mtime=0)


def _tracked_paths() -> set[Path]:
    """Use the Git index for membership, including staged files, and read working-tree bytes."""
    try:
        output = subprocess.check_output(
            ["git", "-C", str(REPO_DIR), "ls-files", "--cached", "-z"],
            text=True, stderr=subprocess.PIPE,
        )
    except (OSError, subprocess.CalledProcessError) as exc:
        raise RuntimeError("Cannot enumerate tracked supplement inputs") from exc
    return {REPO_DIR / name for name in output.split("\0") if name}


def build_archive(out_path: Path) -> dict:
    """Build the anonymized zip archive and fail closed on any identifying string."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    commit_ids = project_commit_ids()
    prefix_index = project_commit_prefix_index(commit_ids)
    staged: list[tuple[str, bytes]] = []

    # Only tracked paths may enter the archive. A local build can leave stale PDFs,
    # backup sources or unrelated forecast files alongside the submission.
    tracked = _tracked_paths()

    def read_input(p: Path) -> bytes:
        if p not in tracked or not p.is_file() or p.resolve() != p:
            raise FileNotFoundError(f"Expected a tracked regular supplement file: {p}")
        return p.read_bytes()

    # 1. Paper files. Include the manuscript once, from the canonical path.
    for p in sorted(tracked):
        if not p.is_relative_to(PAPER_DIR):
            continue
        rel_paper = p.relative_to(PAPER_DIR)
        if any(part in PAPER_EXCLUDE_PARTS for part in rel_paper.parts):
            continue
        if p.suffix.lower() not in PAPER_ALLOWED_SUFFIXES:
            continue
        if p.name.startswith("main.") and p.suffix.lower() not in {".tex", ".pdf"}:
            continue
        if p.name.lower() == "main.pdf" and rel_paper != Path("main.pdf"):
            continue
        rel_repo = p.relative_to(REPO_DIR).as_posix()
        arcname = _anonymized_arcname(rel_repo)
        staged.append((arcname, read_input(p)))
    if not {"paper/main.tex", "paper/main.pdf"}.issubset(name for name, _ in staged):
        raise FileNotFoundError("The tracked paper/main.tex and paper/main.pdf are required")

    # 2. Curated experiment files (fail hard if any curated path is missing)
    for rel_repo in CURATED_EXPT_FILES:
        src = REPO_DIR / rel_repo
        arcname = _anonymized_arcname(rel_repo)
        data = _sanitize_bytes(rel_repo, read_input(src))
        staged.append((arcname, data))
        if rel_repo == f"{EXP132}/results_a.json":
            staged.extend(_compact_exp94(read_input, tracked, json.loads(data)["input_sha256"]))

    # 3. Also include Exp 112, Exp 113, Exp 114, and Exp 117 anonymized forecasts if present
    for exp_sub in (
        "experiments/112_preregistered_multi_frontier_helpsteer2_model_output_selection_start_21Dec2026/forecasts",
        "experiments/113_preregistered_multi_frontier_frank_cnndm_and_recal_downstream_start_22Dec2026/forecasts",
        "experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/forecasts",
        "experiments/117_preregistered_multi_frontier_helpsteer3_preference_and_prospective_diagnostic_start_22Dec2026/forecasts",
    ):
        fc_dir = REPO_DIR / exp_sub
        for fc in sorted(p for p in tracked if p.parent == fc_dir and p.suffix == ".jsonl"):
            rel_repo = fc.relative_to(REPO_DIR).as_posix()
            staged.append((_anonymized_arcname(rel_repo), read_input(fc)))

    # 4. README, then sanitize every staged text member and reject binary matches.
    readme = ("README_ANONYMOUS_SUPPLEMENT.md", _readme_bytes([a for a, _ in staged]))
    staged.insert(0, readme)
    staged, sanitizations = sanitize_staged_project_commits(staged, prefix_index)
    # The anonymous replay hashes the exact bytes it loads, including the sanitized
    # historical comparison. Change only input metadata in this copy of the receipt.
    members = dict(staged)
    if len(members) != len(staged):
        raise ValueError("Duplicate archive member")
    receipt = "experiments/exp132/results_a.json"
    if receipt in members:
        report = json.loads(members[receipt])
        for path in report["input_sha256"]:
            report["input_sha256"][path] = hashlib.sha256(members[f"experiments/exp94/{path}"]).hexdigest()
        members[receipt] = (json.dumps(report, indent=2, allow_nan=False) + "\n").encode()

    # Write deterministic zip (fixed timestamp for reproducible sha256)
    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for arcname, data in members.items():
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
            for finding in project_commit_leaks_in_bytes("", info.filename.encode("utf-8"), prefix_index):
                finding["member"] = info.filename
                finding["where"] = "filename"
                leaks.append(finding)
            raw = zf.read(info)
            for where, payload in _payloads(info.filename, raw):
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
        receipt["scan_scope"] = "filenames, raw bytes, decoded PDF Flate and gzip streams, reachable project commit prefixes 7-40"
        receipt_path = Path(args.receipt)
        receipt_path.parent.mkdir(parents=True, exist_ok=True)
        receipt_path.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
