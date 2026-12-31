#!/usr/bin/env python3
"""Comprehensive verification of ICML 2027 paper numbers against Exps 99-108 JSON/CSV results,
plus ICML 2027 compliance checks (<= 8p main body, Impact Statement, AI Disclosure Statement, anonymization)."""
import csv, glob, hashlib, json, os, re, subprocess, sys
from pathlib import Path

PAPER = Path(__file__).resolve().parents[1]
REPO = Path(os.environ.get("VERIFY_NUMBERS_REPO", str(PAPER.parents[1])))
EXPECTED_CHECKS = int(os.environ.get("VERIFY_NUMBERS_EXPECTED_CHECKS", "847"))

tex_files = [
    PAPER / "main.tex",
    *sorted((PAPER / "sections").glob("*.tex")),
    *sorted((PAPER / "generated").glob("*.tex")),
]
TEX_SOURCES = {p.relative_to(PAPER).as_posix(): p.read_text() for p in tex_files}
TEX = "\n".join(TEX_SOURCES.values())

errors = []
checks = 0


def source_text(source: str | None) -> str:
    if source is None:
        return TEX
    if source not in TEX_SOURCES:
        raise KeyError(f"Unknown TeX scope {source!r}; available: {sorted(TEX_SOURCES)}")
    return TEX_SOURCES[source]


def check_in(val: str, label: str, source: str | None = None):
    global checks
    checks += 1
    if val not in source_text(source):
        errors.append(f"MISSING {label} in {source or 'global TeX'}: {val!r}")


def check_not_in(val: str, label: str, source: str | None = None):
    global checks
    checks += 1
    if val in source_text(source):
        errors.append(f"FORBIDDEN {label} in {source or 'global TeX'}: {val!r}")


# Every historically optional artifact is required now: existence conditionals must not skip checks.
REQUIRED_ARTIFACTS = [
    "experiments/136_frank_and_arena_batch_disjoint_selection_start_25Dec2026/results136.json",
    "experiments/135_two_vote_mean_correlation_at_fixed_budget_start_25Dec2026/results135.json",
    "experiments/134_separate_selection_and_recalibration_pass_rate_start_25Dec2026/results134.json",
    "experiments/132_source_grouped_selection_and_single_draw_triage_start_25Dec2026/primary.json",
    "experiments/132_source_grouped_selection_and_single_draw_triage_start_25Dec2026/results_b.json",
    "experiments/132_source_grouped_selection_and_single_draw_triage_start_25Dec2026/results_c.json",
    "experiments/133_mean_error_vs_distribution_with_matched_recalibration_start_25Dec2026/results133.json",
    "experiments/112_preregistered_multi_frontier_helpsteer2_model_output_selection_start_21Dec2026/exp112b_frontier6_sensitivity/exp112b_results.json",
    "experiments/113_preregistered_multi_frontier_frank_cnndm_and_recal_downstream_start_22Dec2026/results/exp113a_results.json",
    "experiments/113_preregistered_multi_frontier_frank_cnndm_and_recal_downstream_start_22Dec2026/results/exp113b_hs2_recal_downstream.json",
    "experiments/101_lodo_and_random_effects_meta_analysis_sixteen_sets_start_20Dec2026/results/meta_analysis_22sets_sensitivity.json",
    "experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/results/lean_check_115_report.json",
    "experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/results/numerical_check_115_report.json",
    "experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/results/exp114_results.json",
    "experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/exp114b_frontier5_sensitivity/exp114b_results.json",
    "experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/exp114c_frontier6_sensitivity/exp114c_results.json",
    "experiments/101_lodo_and_random_effects_meta_analysis_sixteen_sets_start_20Dec2026/results/meta_analysis_23sets_sensitivity.json",
    "experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/results/exp115b_synthesis.json",
    "experiments/116_prospective_validation_only_pool_diagnostic_and_lodfo_prediction_start_22Dec2026/results/exp116_results.json",
    "experiments/117_preregistered_multi_frontier_helpsteer3_preference_and_prospective_diagnostic_start_22Dec2026/results/exp117_results.json",
    "experiments/101_lodo_and_random_effects_meta_analysis_sixteen_sets_start_20Dec2026/results/meta_analysis_24sets_sensitivity.json",
    "experiments/118_paired_tier_transition_budget_curve_and_top2_proper_ensemble_start_23Dec2026/results/exp118_results.json",
    "experiments/109_confirmatory_h4_frank_cnndm_summary_factuality_draft_registration_start_21Dec2026/results/primary_results.json",
    "experiments/101_lodo_and_random_effects_meta_analysis_sixteen_sets_start_20Dec2026/results/meta_analysis_25sets_sensitivity.json",
    "experiments/119_lean_ordinal_ambiguity_j_judge_regret_and_convex_simplex_stacking_start_23Dec2026/results/lean_check_119_report.json",
    "experiments/119_lean_ordinal_ambiguity_j_judge_regret_and_convex_simplex_stacking_start_23Dec2026/results/numerical_check_119_report.json",
    "experiments/119_lean_ordinal_ambiguity_j_judge_regret_and_convex_simplex_stacking_start_23Dec2026/results/exp119b_stacking_results.json",
    "experiments/120_psychometric_and_calibration_selectors_concordance_ece_irt_brier_wasserstein_start_23Dec2026/results/exp120_results.json",
    "experiments/121_contested_item_subgroup_cvar_tail_risk_minority_dissent_and_cross_domain_transfer_start_23Dec2026/results/exp121_results.json",
    "experiments/122_lean_j_simplex_ambiguity_argmin_bridge_ordinal_grm_kappa_and_stacking_budget_start_23Dec2026/results/lean_check_122_report_round14_2026-12-23.json",
    "experiments/122_lean_j_simplex_ambiguity_argmin_bridge_ordinal_grm_kappa_and_stacking_budget_start_23Dec2026/results/numerical_check_122_report_round14_2026-12-23.json",
    "experiments/122_lean_j_simplex_ambiguity_argmin_bridge_ordinal_grm_kappa_and_stacking_budget_start_23Dec2026/results/exp122_results.json",
    "experiments/123_adversarial_rater_corruption_breakdown_and_uncertainty_selective_escalation_aurc_start_23Dec2026/results/exp123_results.json",
    "experiments/125_lean_bessel_unbiased_uncertainty_exact_grm_mle_latent_irt_and_spherical_score_start_23Dec2026/results/lean_check_125_report.json",
    "experiments/125_lean_bessel_unbiased_uncertainty_exact_grm_mle_latent_irt_and_spherical_score_start_23Dec2026/results/numerical_check_125_report.json",
    "experiments/125_lean_bessel_unbiased_uncertainty_exact_grm_mle_latent_irt_and_spherical_score_start_23Dec2026/results/exp125_results.json",
    "experiments/126_cost_aware_pareto_frontier_judge_routing_and_leaderboard_system_ranking_regret_start_23Dec2026/data/exp126_cohort_ids.json",
    "experiments/126_cost_aware_pareto_frontier_judge_routing_and_leaderboard_system_ranking_regret_start_23Dec2026/results/exp126_results.json",
    # Readability pass (12-25-2026): verdict tally and shift-reversal checks read these.
    "experiments/92_main_hypothesis_verdict_nine_sets_strata_selection_h3_exp59_pathB_rerun_start_13Dec2026/results/hypotheses.json",
    "experiments/94_confirmatory_h4_four_unused_rating_sets_open_weight_judges_snap_start_13Dec2026/results/hypotheses.json",
    "experiments/96_frontier_judge_confirmatory_extension_cli_verbalized_and_base_rate_restricted_start_14Dec2026/results_h4f_ow7_codex/hypotheses.json",
    "experiments/98_confirmatory_h4_model_output_grading_sets_open_weight_judges_snap_start_14Dec2026/primary_cpu/results_12-17-2026/primary_results.json",
    "experiments/103_recalibration_under_distribution_shift_start_20Dec2026/results/shift_recal_exp103.json",
    "experiments/124_validation_fitted_skill_and_single_rating_escalation_start_23Dec2026/REGISTRATION.json",
    "experiments/124_validation_fitted_skill_and_single_rating_escalation_start_23Dec2026/results/exp124_results.json",
    "experiments/127_lean_single_rating_unbiasedness_pair_rps_and_recal_vs_stacking_crossover_start_25Dec2026/results/lean_check_127_report.json",
    "experiments/127_lean_single_rating_unbiasedness_pair_rps_and_recal_vs_stacking_crossover_start_25Dec2026/results/numerical_check_127.json",
    "experiments/127_lean_single_rating_unbiasedness_pair_rps_and_recal_vs_stacking_crossover_start_25Dec2026/results/exp127_summary.json",
    "experiments/128_cost_pareto_routing_curve_and_paired_prompt_preference_accuracy_start_25Dec2026/results/exp128_summary.json",
    "experiments/64_systematic_2025_2026_judge_and_agent_audit_mechanisms_and_lean_proofs_start_28Nov2026/results/audit_summary.json",
    "experiments/129_symmetric_2p_recalibration_and_unconditional_selection_variance_decomposition_start_25Dec2026/results/exp129_summary.json",
    "experiments/130_lean_general_k_ordinal_cutpoint_recal_cv2p_and_exact_variance_start_25Dec2026/results/lean_check_130_report.json",
    "experiments/130_lean_general_k_ordinal_cutpoint_recal_cv2p_and_exact_variance_start_25Dec2026/results/numerical_check_130.json",
    "experiments/130_lean_general_k_ordinal_cutpoint_recal_cv2p_and_exact_variance_start_25Dec2026/results/exp130_summary.json",
    "experiments/131_lean_simplex_constrained_recal_infinite_n_separation_and_out_of_sample_diagnostic_start_25Dec2026/results/lean_check_131_report.json",
    "experiments/131_lean_simplex_constrained_recal_infinite_n_separation_and_out_of_sample_diagnostic_start_25Dec2026/results/numerical_check_131.json",
    "experiments/131_lean_simplex_constrained_recal_infinite_n_separation_and_out_of_sample_diagnostic_start_25Dec2026/results/exp131_summary.json",
    "experiments/144_preregistered_unconfounded_unseen_hanna_individual_frontier_selection_start_27Dec2026/results/exp144_results.json",
    "experiments/145_lean_winners_curse_abstention_theory_and_multisplit_nested_fallback_start_27Dec2026/results/lean_check_145_report.json",
    "experiments/145_lean_winners_curse_abstention_theory_and_multisplit_nested_fallback_start_27Dec2026/results/numerical_check_145.json",
    "experiments/145_lean_winners_curse_abstention_theory_and_multisplit_nested_fallback_start_27Dec2026/results/exp145_summary.json",
    "experiments/146_preregistered_unconfounded_unseen_d3code_polarized_frontier_selection_start_28Dec2026/results/exp146_results.json",
    "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/results/lean_check_147_report.json",
    "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/results/numerical_check_147.json",
    "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/results/exp147_results.json",
    "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/results/exp147_postqa_amendment.json",
    "experiments/148_frank_cnndm_ordinal_error_types_open_weight_start_30Dec2026/results.json",
    "experiments/149_wikipedia_aggression_ordinal_selection_start_30Dec2026/results.json",
    "experiments/149_wikipedia_aggression_ordinal_selection_start_30Dec2026/pilot.json",
]
missing_artifacts = [rel for rel in REQUIRED_ARTIFACTS if not (REPO / rel).is_file()]
if missing_artifacts:
    print(f"Missing required artifacts ({len(missing_artifacts)}):")
    for rel in missing_artifacts:
        print(f"  {rel}")
    sys.exit(2)

# Exp 99 (Arena 140k)
e99 = json.loads(Path(sorted(glob.glob(str(REPO / "experiments/99_*/primary_analysis/primary_results.json")))[0]).read_text())
for comp in ("spearman", "pearson"):
    d = e99["selector_summary"]["arena"]["diff"][f"rps|{comp}"]
    check_in(f"{d['mean']:.2f}", f"Exp99 primary RPS {comp}")
    check_in(f"{d['lo']:.2f}", f"Exp99 primary RPS {comp} lo")
    check_in(f"{d['hi']:.2f}", f"Exp99 primary RPS {comp} hi")
    ce = e99["selector_summary"]["arena"]["diff"][f"ce|{comp}"]
    check_in(f"{ce['mean']:.2f}", f"Exp99 CE {comp}")
    tvd = e99["selector_summary"]["arena"]["diff"][f"tvd|{comp}"]
    check_in(f"{abs(tvd['mean']):.2f}", f"Exp99 TVD {comp}")
e99_sec = json.loads(Path(sorted(glob.glob(str(REPO / "experiments/99_*/secondary_no_both_bad/primary_results.json")))[0]).read_text())
for comp in ("spearman", "pearson"):
    d = e99_sec["selector_summary"]["arena"]["diff"][f"rps|{comp}"]
    check_in(f"{d['mean']:.2f}", f"Exp99 no_both_bad RPS {comp}")

# Exp 100 (XSumFaith)
e100 = json.loads(Path(sorted(glob.glob(str(REPO / "experiments/100_*/primary_analysis/primary_results.json")))[0]).read_text())
for comp in ("spearman", "pearson"):
    d = e100["selector_summary"]["xsumfaith"]["diff"][f"rps|{comp}"]
    check_in(f"{d['mean']:.2f}", f"Exp100 primary RPS {comp}")
    check_in(f"{d['lo']:.2f}", f"Exp100 primary RPS {comp} lo")
    check_in(f"{d['hi']:.2f}", f"Exp100 primary RPS {comp} hi")
    ce = e100["selector_summary"]["xsumfaith"]["diff"][f"ce|{comp}"]
    check_in(f"{ce['mean']:.2f}", f"Exp100 CE {comp}")
    tvd = e100["selector_summary"]["xsumfaith"]["diff"][f"tvd|{comp}"]
    check_in(f"{tvd['mean']:.2f}", f"Exp100 TVD {comp}")
    for sk in ("recal_rps", "disc_auc", "disc_spearman"):
        sd = e100["selector_summary"]["xsumfaith"]["secondary"][sk]["diff"][comp]
        check_in(f"{abs(sd['mean']):.2f}", f"Exp100 {sk} {comp}")
        check_in(f"{abs(sd['lo']):.2f}", f"Exp100 {sk} {comp} lo")
        check_in(f"{abs(sd['hi']):.2f}", f"Exp100 {sk} {comp} hi")
e100_sec = json.loads(Path(sorted(glob.glob(str(REPO / "experiments/100_*/secondary_unanimous/primary_results.json")))[0]).read_text())
for comp in ("spearman", "pearson"):
    d = e100_sec["selector_summary"]["xsumfaith"]["diff"][f"rps|{comp}"]
    check_in(f"{d['mean']:.2f}", f"Exp100 unanimous RPS {comp}")

# Exp 101 (16-set baseline + 18-set descriptive sensitivity)
e101 = json.loads((REPO / "experiments/101_lodo_and_random_effects_meta_analysis_sixteen_sets_start_20Dec2026/results/meta_analysis_16sets.json").read_text())
check_in(f"{e101['subgroups']['spearman']['all_16']['mu_re']:.2f}", "Exp101 all16 Sp DL")
check_in(f"{e101['subgroups']['pearson']['all_16']['mu_re']:.2f}", "Exp101 all16 Pe DL")
check_in(f"{e101['subgroups']['spearman']['all_16']['p_hksj']:.4f}".lstrip("0"), "Exp101 all16 Sp HKSJ p")
check_in(f"{e101['subgroups']['pearson']['all_16']['p_hksj']:.4f}".lstrip("0"), "Exp101 all16 Pe HKSJ p")
check_in(f"{e101['subgroups']['spearman']['frontier_exp93_9']['p_hksj']:.4f}".lstrip("0"), "Exp101 frontier9 Sp HKSJ p")

e101b = json.loads((REPO / "experiments/101_lodo_and_random_effects_meta_analysis_sixteen_sets_start_20Dec2026/results/meta_analysis_18sets_sensitivity.json").read_text())
for comp in ("spearman", "pearson"):
    s18 = e101b["subgroups"][comp]["all_18"]
    check_in(f"{s18['mu_re']:.2f}", f"Exp101b all18 {comp} DL")
    check_in(f"{s18['ci_hksj'][0]:.2f}", f"Exp101b all18 {comp} HKSJ lo")
    check_in(f"{s18['ci_hksj'][1]:.2f}", f"Exp101b all18 {comp} HKSJ hi")
    check_in(f"{s18['p_hksj']:.4f}".lstrip("0"), f"Exp101b all18 {comp} HKSJ p")
    check_in(f"{s18['pi95'][0]:.2f}", f"Exp101b all18 {comp} PI lo")
    check_in(f"{s18['pi95'][1]:.2f}", f"Exp101b all18 {comp} PI hi")
    fc14 = e101b["family_clustered_14"][comp]
    check_in(f"{fc14['mu_re']:.2f}", f"Exp101b fam14 {comp} DL")
    check_in(f"{fc14['p_hksj']:.4f}".lstrip("0"), f"Exp101b fam14 {comp} HKSJ p")

# Exp 102
with open(REPO / "experiments/102_downstream_decisions_and_leaderboard_ranking_start_20Dec2026/results/downstream_exp94.csv") as f:
    r102 = {(r["set"], r["metric"], r["comparator"]): float(r["mean_diff"]) for r in csv.DictReader(f)}
for key in [("humicroedit", "mean_err", "spearman"), ("humicroedit", "pass_err", "spearman"), ("sbic_offensive", "cs_cost", "spearman")]:
    check_in(f"{r102[key]:.2f}", f"Exp102 {key}")

# Exp 103
with open(REPO / "experiments/103_recalibration_under_distribution_shift_start_20Dec2026/results/shift_recal_exp103.csv") as f:
    r103 = {r["shift"]: r for r in csv.DictReader(f)}
s103 = r103["agreement|sbic_offensive:low->high"]
check_in(f"{abs(float(s103['raw_sp_minus_pr_mean'])):.2f}", "Exp103 sbic:low->high raw reversal")
check_in(f"{abs(float(s103['recal_sp_minus_pr_mean'])):.2f}", "Exp103 sbic:low->high recal Spearman")

# Exp 104
with open(REPO / "experiments/104_finite_rater_noise_and_debiased_proper_scores_start_20Dec2026/results/finite_rater_exp104.csv") as f:
    for r in csv.DictReader(f):
        if r["k"] in ("1", "5"):
            sp_val = r["sp_minus_nrpsu"].split()[0].lstrip("+-")
            check_in(sp_val, f"Exp104 {r['set']} k={r['k']}")

# Exp 105
e105 = json.loads((REPO / "experiments/105_validation_budget_and_nine_metric_sweep_start_20Dec2026/results/budget_sweep_exp105.json").read_text())
for n in ("25", "50", "100", "200", "400"):
    for m in ("nrps", "ce_1e2", "ce_1e6", "spearman", "pearson"):
        check_in(f"{e105['pooled_by_n'][n][m]:.2f}", f"Exp105 n={n} {m}")

# Exp 106B & 106C
e106b = json.loads((REPO / "experiments/106_multi_frontier_non_dominant_pool_and_pool_dependence_start_20Dec2026/results/pool_composition_ablation_exp106.json").read_text())
check_in(f"{e106b['pools']['strong_ow5']['humicroedit']['sp_minus_pr']['mean']:.2f}", "Exp106B strong_ow5 Hum")
check_in(f"{e106b['pools']['strong_ow5']['sbic_offensive']['sp_minus_pr']['mean']:.2f}", "Exp106B strong_ow5 SBIC")
e106c = json.loads((REPO / "experiments/106_multi_frontier_non_dominant_pool_and_pool_dependence_start_20Dec2026/results/two_frontier_ablation_exp106.json").read_text())
check_in(f"{e106c['pools']['ow7_plus_2frontier']['humicroedit']['sp_minus_pr']['mean']:.2f}", "Exp106C 2frontier Hum")
check_in(f"{e106c['pools']['ow7_all']['humicroedit']['sp_minus_pr']['mean']:.2f}", "Exp106C ow7_all Hum")

# Exp 107
with open(REPO / "experiments/107_extraction_format_robustness_native_vs_verbalized_selection_start_20Dec2026/results/format_ablation_exp107.csv") as f:
    for r in csv.DictReader(f):
        sp_val = r["sp_minus_pr"].split()[0].lstrip("+-")
        check_in(sp_val, f"Exp107 {r['regime']} {r['set']}")

# Exp 108 Lean axiom log
ax108 = (REPO / "experiments/108_lean_averaged_finite_n_regret_bound_and_exp90_audit_start_20Dec2026/results/lake_build_and_axioms.txt").read_text()
checks += 1
if "sorryAx" in ax108 or "averaged_regret_le" not in ax108:
    errors.append("Exp108 axiom log invalid")

# Exp 110 Lean + numerical closure
e110_lean = json.loads((REPO / "experiments/110_lean_full_theory_closure_label_noise_invariance_and_monotone_recalibration_start_21Dec2026/results/lean_check_report.json").read_text())
e110_num = json.loads((REPO / "experiments/110_lean_full_theory_closure_label_noise_invariance_and_monotone_recalibration_start_21Dec2026/results/numerical_check_report.json").read_text())
checks += 2
if e110_lean.get("outcome") != "passed" or e110_lean.get("problems"):
    errors.append("Exp110 lean_check_report did not pass")
if e110_num.get("outcome") != "passed" or not e110_num.get("exact_witnesses", {}).get("all_exact_match"):
    errors.append("Exp110 numerical_check_report did not pass")
core_axioms = {"propext", "Classical.choice", "Quot.sound"}
for decl in (
    "TheoryClosure110.label_noise_cov_eq",
    "TheoryClosure110.label_noise_corr_scale",
    "TheoryClosure110.pearson_pos_affine_inv",
    "TheoryClosure110.deployed_sq_risk_unbounded",
    "TheoryClosure110.simplex_rho_one_neg_skill_witness",
    "TheoryClosure110.toy_best_mono_orders",
    "TheoryClosure110.averaged_regret_Ici_le",
):
    checks += 1
    if decl not in e110_lean.get("axioms", {}) or not set(e110_lean["axioms"][decl]).issubset(core_axioms):
        errors.append(f"Exp110 axiom check failed for {decl}")

# Exp 111 multi-frontier & above-base-rate CodeSpec-A/B + Exp 101c 20-set sensitivity
e111 = json.loads((REPO / "experiments/111_multi_frontier_above_base_rate_codespec_human_ratings_selection_start_21Dec2026/results/exp111_results.json").read_text())
def check_signed_in(val: float, label: str, source: str | None = None):
    global checks
    checks += 1
    s_pos = f"+{val:.2f}"
    s_neg_tex = f"$-${abs(val):.2f}"
    s_neg_ascii = f"-{abs(val):.2f}"
    haystack = source_text(source)
    ok = (s_pos in haystack) if val >= 0 else (s_neg_tex in haystack or s_neg_ascii in haystack)
    if not ok:
        errors.append(f"MISSING SIGNED {label} in {source or 'global TeX'}: {val:+.2f}")

for key in (
    "S45__All11__m28",
    "S45__All11__m22",
    "A__All11__m12",
    "B20__All11__m10",
    "S45__Frontier4__m28",
    "A__Frontier4__m12",
    "B20__Frontier4__m10",
    "S45__AboveBase__m28",
    "A__AboveBase__m12",
):
    c = e111["within_pool"][key]
    check_signed_in(c["vs_spearman_nrps_sp"]["mean"], f"Exp111 {key} Sp mean")
    check_signed_in(c["vs_pearson_nrps_sp"]["mean"], f"Exp111 {key} Pe mean")
for tk in ("A_to_B20__All11", "B20_to_A__All11"):
    c = e111["cross_pool_transfer"][tk]
    check_signed_in(c["vs_spearman_nrps_sp"]["mean"], f"Exp111 {tk} Sp mean")
    check_signed_in(c["vs_pearson_nrps_sp"]["mean"], f"Exp111 {tk} Pe mean")
    check_signed_in(c["vs_spearman_ce_nats"]["mean"], f"Exp111 {tk} Sp CE")
    check_signed_in(c["vs_spearman_tvd_x100"]["mean"], f"Exp111 {tk} Sp TVD")

e101c = json.loads((REPO / "experiments/101_lodo_and_random_effects_meta_analysis_sixteen_sets_start_20Dec2026/results/meta_analysis_20sets_codespec_sensitivity.json").read_text())
for comp in ("spearman", "pearson"):
    s20 = e101c["all11_20sets"]["subgroups"][comp]["all_20"]
    check_signed_in(s20["mu_re"], f"Exp101c all20 {comp} DL")
    check_in(f"{s20['p_hksj']:.4f}".lstrip("0"), f"Exp101c all20 {comp} HKSJ p")

# Exp 112 preregistered multi-frontier (3-company) HelpSteer2 study
e112 = json.loads((REPO / "experiments/112_preregistered_multi_frontier_helpsteer2_model_output_selection_start_21Dec2026/results/exp112_results.json").read_text())
checks += 1
if e112.get("headline_verdict_n100") != "CONFIRMED":
    errors.append(f"Exp112 unexpected verdict: {e112.get('headline_verdict_n100')}")
for arm_key, budget in [
    ("primary_frontier_all", "100"),
    ("primary_frontier_all", "25"),
    ("primary_frontier_all", "200"),
    ("secondary_val_filtered_above_base", "100"),
]:
    c = e112[arm_key][budget]
    check_signed_in(c["vs_spearman_nrps_sp"]["mean"], f"Exp112 {arm_key} n={budget} Sp mean")
    check_signed_in(c["vs_pearson_nrps_sp"]["mean"], f"Exp112 {arm_key} n={budget} Pe mean")
    check_in(f"{c['vs_spearman_nrps_sp']['p_holm']:.4f}".lstrip("0"), f"Exp112 {arm_key} n={budget} Sp p_holm")
    check_in(f"{c['vs_spearman_ce_nats']['mean']:.3f}", f"Exp112 {arm_key} n={budget} Sp CE")
    check_in(f"{c['vs_spearman_tvd_x100']['mean']:.2f}", f"Exp112 {arm_key} n={budget} Sp TVD")

# Exp 112b exploratory Frontier-6 sensitivity
e112b_p = REPO / "experiments/112_preregistered_multi_frontier_helpsteer2_model_output_selection_start_21Dec2026/exp112b_frontier6_sensitivity/exp112b_results.json"
if e112b_p.exists():
    e112b = json.loads(e112b_p.read_text())
    for arm_key in ("frontier6_all", "frontier6_val_filtered_above_base"):
        c = e112b[arm_key]["100"]
        check_signed_in(c["vs_spearman_nrps_sp"]["mean"], f"Exp112b {arm_key} Sp mean")
        check_signed_in(c["vs_pearson_nrps_sp"]["mean"], f"Exp112b {arm_key} Pe mean")
        check_in(f"{c['vs_spearman_ce_nats']['mean']:.3f}", f"Exp112b {arm_key} Sp CE")
        check_in(f"{c['vs_spearman_tvd_x100']['mean']:.2f}", f"Exp112b {arm_key} Sp TVD")

# Exp 113A preregistered unseen FRANK CNN/DM multi-frontier study + Exp 113B post hoc HS2 audit + Exp 101e
e113a_p = REPO / "experiments/113_preregistered_multi_frontier_frank_cnndm_and_recal_downstream_start_22Dec2026/results/exp113a_results.json"
if e113a_p.exists():
    e113a = json.loads(e113a_p.read_text())
    checks += 1
    if e113a.get("headline_verdict_n100") != "CONFIRMED":
        errors.append(f"Exp113A unexpected verdict: {e113a.get('headline_verdict_n100')}")
    p100 = e113a["primary_as_is"]["100"]
    check_signed_in(p100["vs_spearman_nrps_sp"]["mean"], "Exp113A primary n=100 Sp mean")
    check_signed_in(p100["vs_pearson_nrps_sp"]["mean"], "Exp113A primary n=100 Pe mean")
    check_in(f"{p100['vs_spearman_ce_nats']['mean']:.3f}", "Exp113A primary Sp CE")
    check_in(f"{p100['vs_pearson_ce_nats']['mean']:.3f}", "Exp113A primary Pe CE")
    rc = e113a["secondary_recal_n100"]
    check_signed_in(rc["vs_spearman_nrps_sp"]["mean"], "Exp113A recal Sp mean")
    check_signed_in(rc["vs_pearson_nrps_sp"]["mean"], "Exp113A recal Pe mean")
    vp = e113a["val_filtered_above_base"]["100"]
    check_signed_in(vp["vs_spearman_nrps_sp"]["mean"], "Exp113A val_pos Sp mean")
    check_signed_in(vp["vs_pearson_nrps_sp"]["mean"], "Exp113A val_pos Pe mean")

e113b_p = REPO / "experiments/113_preregistered_multi_frontier_frank_cnndm_and_recal_downstream_start_22Dec2026/results/exp113b_hs2_recal_downstream.json"
if e113b_p.exists():
    e113b = json.loads(e113b_p.read_text())
    f5 = e113b["frontier5"]
    check_signed_in(f5["recal_nrps_sp"]["vs_spearman"]["mean"], "Exp113B F5 recal Sp")
    check_signed_in(f5["recal_nrps_sp"]["vs_pearson"]["mean"], "Exp113B F5 recal Pe")
    check_in(f"{f5['mean_grade_mae']['vs_spearman']['mean']:.3f}", "Exp113B F5 mean_grade_mae Sp")
    check_in(f"{100.0 * f5['pass_rate_ge3_mae']['vs_spearman']['mean']:.2f}", "Exp113B F5 pass_rate_ge3_mae Sp")

e101e_p = REPO / "experiments/101_lodo_and_random_effects_meta_analysis_sixteen_sets_start_20Dec2026/results/meta_analysis_22sets_sensitivity.json"
if e101e_p.exists():
    e101e = json.loads(e101e_p.read_text())
    for comp in ("spearman", "pearson"):
        u19 = e101e["unseen_19"]["subgroups"][comp]["unseen_19"]
        check_signed_in(u19["mu_re"], f"Exp101e unseen_19 {comp} DL")
        check_in(f"{u19['p_hksj']:.4f}".lstrip("0"), f"Exp101e unseen_19 {comp} HKSJ p")

# Exp 115A Lean 4.36.0 K>=3 ordinal shape blindness + numerical witness
e115_lean_p = REPO / "experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/results/lean_check_115_report.json"
e115_num_p = REPO / "experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/results/numerical_check_115_report.json"
if e115_lean_p.exists() and e115_num_p.exists():
    e115_lean = json.loads(e115_lean_p.read_text())
    e115_num = json.loads(e115_num_p.read_text())
    checks += 2
    if e115_lean.get("outcome") != "passed" or e115_lean.get("problems"):
        errors.append("Exp115A lean_check_115_report did not pass")
    if e115_num.get("outcome") != "passed" or not e115_num.get("exact_witnesses", {}).get("all_exact_match"):
        errors.append("Exp115A numerical_check_115_report did not pass")
    for decl in (
        "OrdinalShape115.ordinalRPS_proper_decomp",
        "OrdinalShape115.ordinalRPS_strictly_proper",
        "OrdinalShape115.cdf_eq_imp_pmf_eq",
        "OrdinalShape115.mean_equiv_corr_and_scalar_recal_blind",
        "OrdinalShape115.ordinal_k3_mean_matched_neg_skill_witness",
        "OrdinalShape115.ordinal_k3_any_mean_recal_lower_bound",
    ):
        checks += 1
        if decl not in e115_lean.get("axioms", {}) or not set(e115_lean["axioms"][decl]).issubset(core_axioms):
            errors.append(f"Exp115A axiom check failed for {decl}")
    check_in("81.82", "Exp115A K=3 mean-exact witness neg skill")
    check_in("1/16", "Exp115A K=3 mean-recal lower bound")

# Exp 114 preregistered Arena 140k frontier study + Exp 114b + Exp 101f + Exp 115B
e114_p = REPO / "experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/results/exp114_results.json"
if e114_p.exists():
    e114 = json.loads(e114_p.read_text())
    checks += 1
    if e114.get("headline_verdict_n100") != "REFUTED":
        errors.append(f"Exp114 unexpected verdict: {e114.get('headline_verdict_n100')}")
    p100 = e114["primary_as_is"]["100"]
    check_signed_in(p100["vs_spearman_nrps_sp"]["mean"], "Exp114 primary n=100 Sp mean")
    check_in(f"{p100['vs_spearman_nrps_sp']['hi']:.6f}", "Exp114 primary n=100 Sp hi 6dp", "sections/B_overnight_appendix.tex")
    check_signed_in(p100["vs_pearson_nrps_sp"]["mean"], "Exp114 primary n=100 Pe mean")
    check_in(f"{100.0 * e114['joint_dominance_frac']:.2f}", "Exp114 joint dominance")

e114b_p = REPO / "experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/exp114b_frontier5_sensitivity/exp114b_results.json"
if e114b_p.exists():
    e114b = json.loads(e114b_p.read_text())
    p100b = e114b["primary_as_is"]["100"]
    check_signed_in(p100b["vs_spearman_nrps_sp"]["mean"], "Exp114b F5 Sp mean")
    check_signed_in(p100b["vs_pearson_nrps_sp"]["mean"], "Exp114b F5 Pe mean")

e114c_p = REPO / "experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/exp114c_frontier6_sensitivity/exp114c_results.json"
if e114c_p.exists():
    e114c = json.loads(e114c_p.read_text())
    p100c = e114c["primary_as_is"]["100"]
    checks += 2
    if e114c.get("headline_verdict_n100") != "REFUTED":
        errors.append(f"Exp114c unexpected verdict: {e114c.get('headline_verdict_n100')}")
    if len(e114c.get("valid_counts", {})) != 6 or any(v != 540 for v in e114c["valid_counts"].values()):
        errors.append(f"Exp114c valid_counts not 6x540: {e114c.get('valid_counts')}")
    check_signed_in(p100c["vs_spearman_nrps_sp"]["mean"], "Exp114c F6 Sp mean")
    check_signed_in(p100c["vs_pearson_nrps_sp"]["mean"], "Exp114c F6 Pe mean")
    check_in(f"{100.0 * e114c['joint_dominance_frac']:.2f}", "Exp114c F6 joint dominance")
    check_in(r"\label{fig:phase}", "Figure 2 phase diagram label")

e101f_p = REPO / "experiments/101_lodo_and_random_effects_meta_analysis_sixteen_sets_start_20Dec2026/results/meta_analysis_23sets_sensitivity.json"
if e101f_p.exists():
    e101f = json.loads(e101f_p.read_text())
    for comp in ("spearman", "pearson"):
        a23 = e101f["all_23"]["subgroups"][comp]["all_23"]
        check_signed_in(a23["mu_re"], f"Exp101f all_23 {comp} DL")
        check_in(f"{a23['p_hksj']:.4f}".lstrip("0"), f"Exp101f all_23 {comp} HKSJ p")

e115b_p = REPO / "experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/results/exp115b_synthesis.json"
if e115b_p.exists():
    e115b = json.loads(e115b_p.read_text())
    by_ds_a = {r["dataset"]: r for r in e115b["audit_a_dispersion"]}
    check_signed_in(by_ds_a["helpsteer2_frontier6"]["mean_full_minus_adj_sp"], "Exp115B HS2 full-adj")
    check_signed_in(by_ds_a["arena140k_frontier6"]["mean_full_minus_adj_sp"], "Exp115B Arena full-adj")
    by_ds_b = {r["dataset"]: r for r in e115b["audit_b_recal_phase"]}
    check_signed_in(by_ds_b["frank_cnndm_frontier6"]["by_n"]["100"]["cv1p_sp_gain"]["mean"], "Exp115B FRANK cv1p Sp")
    check_signed_in(by_ds_b["frank_cnndm_frontier6"]["by_n"]["100"]["cv2p_sp_gain"]["mean"], "Exp115B FRANK cv2p Sp")

# Exp 116 prospective validation-only pool diagnostic
e116_p = REPO / "experiments/116_prospective_validation_only_pool_diagnostic_and_lodfo_prediction_start_22Dec2026/results/exp116_results.json"
if e116_p.exists():
    e116 = json.loads(e116_p.read_text())
    sp116 = e116["summary_vs_spearman"]["direct_val_oof_vs_test"]
    pe116 = e116["summary_vs_pearson"]["direct_val_oof_vs_test"]
    checks += 2
    if sp116["n_correct_regime"] != 13 or pe116["n_correct_regime"] != 13:
        errors.append("Exp116 regime accuracy not 13/13")
    if e116["minimax_safety"]["n_always_proper_ci_below_0_sp"] != 0:
        errors.append("Exp116 minimax safety CI<0 != 0")
    check_in(f"{sp116['pearson_r']:.3f}", "Exp116 Sp Pearson r")
    check_in(f"{pe116['pearson_r']:.3f}", "Exp116 Pe Pearson r")
    check_in(f"{sp116['spearman_r']:.3f}", "Exp116 Sp Spearman r")
    check_in(f"{sp116['mae_sp']:.2f}", "Exp116 Sp MAE")
    check_in(f"{pe116['mae_sp']:.2f}", "Exp116 Pe MAE")

# Exp 117 preregistered K=7 HelpSteer3-Preference & prospective Exp 116 test + Exp 101g
e117_p = REPO / "experiments/117_preregistered_multi_frontier_helpsteer3_preference_and_prospective_diagnostic_start_22Dec2026/results/exp117_results.json"
if e117_p.exists():
    e117 = json.loads(e117_p.read_text())
    checks += 3
    if e117.get("headline_verdict_n100") != "INCONCLUSIVE":
        errors.append(f"Exp117 unexpected verdict: {e117.get('headline_verdict_n100')}")
    if not (e117["h117_prospective_exp116_test"]["prospective_regime_match_sp"] and e117["h117_prospective_exp116_test"]["prospective_regime_match_pe"]):
        errors.append("Exp117 prospective regime match failed")
    if e117["h117_dispersion_k7"]["n_judges_full_beats_adj"] != 6 or e117["h117_dispersion_k7"]["n_judges_full_beats_maxent"] != 6:
        errors.append("Exp117 dispersion not 6/6")
    p117 = e117["primary_n100"]
    check_signed_in(p117["vs_spearman_nrps_sp"]["mean"], "Exp117 primary Sp mean")
    check_signed_in(p117["vs_pearson_nrps_sp"]["mean"], "Exp117 primary Pe mean")
    check_in(f"{p117['vs_spearman_nrps_sp']['p_holm']:.4f}", "Exp117 p_Holm")
    check_in(f"{100.0 * e117['dominance']['pooled_any_judge_joint_win']:.2f}", "Exp117 pooled dominance")
    check_in(f"{100.0 * e117['dominance']['max_single_judge_joint_win']:.2f}", "Exp117 max-judge dominance")
    check_signed_in(e117["h117_prospective_exp116_test"]["val_only_oof_sp_gain_mean"], "Exp117 prospective OOF Sp")
    check_signed_in(e117["h117_prospective_exp116_test"]["val_only_oof_pe_gain_mean"], "Exp117 prospective OOF Pe")
    check_signed_in(e117["h117_dispersion_k7"]["mean_full_minus_adj_sp"], "Exp117 dispersion Full-Adj")
    check_signed_in(e117["h117_dispersion_k7"]["mean_full_minus_maxent_sp"], "Exp117 dispersion Full-MaxEnt")

e101g_p = REPO / "experiments/101_lodo_and_random_effects_meta_analysis_sixteen_sets_start_20Dec2026/results/meta_analysis_24sets_sensitivity.json"
if e101g_p.exists():
    e101g = json.loads(e101g_p.read_text())
    for comp in ("spearman", "pearson"):
        a24 = e101g["all_24"]["subgroups"][comp]["all_24"]
        d20 = e101g["dedup_20_frontier"]["subgroups"][comp]["dedup_20_frontier"]
        check_signed_in(a24["mu_re"], f"Exp101g all_24 {comp} DL")
        check_in(f"{a24['p_hksj']:.4f}".lstrip("0"), f"Exp101g all_24 {comp} HKSJ p")
        check_signed_in(d20["mu_re"], f"Exp101g dedup_20 {comp} DL")
        check_in(f"{d20['p_hksj']:.4f}".lstrip("0"), f"Exp101g dedup_20 {comp} HKSJ p")

# Exp 118 validation-budget scaling, Top-2 proper simplex ensemble & paired tier-transition synthesis
e118_p = REPO / "experiments/118_paired_tier_transition_budget_curve_and_top2_proper_ensemble_start_23Dec2026/results/exp118_results.json"
if e118_p.exists():
    e118 = json.loads(e118_p.read_text())
    checks += 2
    pa = e118["part_a_budget_curve"]
    if any(pa[b]["n_ci_below_0_sp"] != 0 or pa[b]["n_ci_below_0_pe"] != 0 for b in ("25", "50", "100", "150", "200")):
        errors.append("Exp118 Part A Always-Proper CI<0 != 0 at some budget")
    pb = e118["part_b_top2_ensemble"]["summary"]
    if pb["top2_pr_vs_top2_sp"]["all_n_ci_below_0"] != 0 or pb["top2_pr_vs_top2_pe"]["all_n_ci_below_0"] != 0:
        errors.append("Exp118 Part B Top-2 Proper vs Top-2 Corr CI<0 != 0")
    check_in(f"{pa['25']['mean_single_split_oof_sp_sd']:.2f}", "Exp118 Part A n=25 1-split SD")
    check_in(f"{pa['200']['mean_single_split_oof_sp_sd']:.2f}", "Exp118 Part A n=200 1-split SD")
    check_signed_in(pb["top2_pr_vs_top2_sp"]["all_mean"], "Exp118 Top-2 Pr vs Top-2 Sp")
    check_signed_in(pb["top2_pr_vs_top2_pe"]["all_mean"], "Exp118 Top-2 Pr vs Top-2 Pe")
    check_signed_in(pb["top2_pr_vs_top1_pr"]["frontier_mean"], "Exp118 Top-2 vs Top-1 Frontier")
    check_signed_in(pb["top2_pr_vs_top1_pr"]["ow_mean"], "Exp118 Top-2 vs Top-1 OW")
    check_signed_in(pb["top2_pr_vs_top1_pr"]["dom_mean"], "Exp118 Top-2 vs Top-1 Dom")
    pc = {p["benchmark"]: p for p in e118["part_c_tier_transition"]["pairs"]}
    check_signed_in(pc["HelpSteer2 (K=5, helpfulness)"]["delta_sp_frontier_minus_ow"], "Exp118 Part C HS2 delta Sp")
    check_signed_in(pc["Arena 140k (K=3, pairwise preference)"]["delta_pe_frontier_minus_ow"], "Exp118 Part C Arena delta Pe")

# Exp 109 preregistered FRANK CNN/DM OW-7 + Exp 101h 25-set meta-analysis
e109_p = REPO / "experiments/109_confirmatory_h4_frank_cnndm_summary_factuality_draft_registration_start_21Dec2026/results/primary_results.json"
if e109_p.exists():
    e109 = json.loads(e109_p.read_text())
    checks += 1
    if e109.get("verdict") != "CONFIRMED":
        errors.append(f"Exp109 unexpected verdict: {e109.get('verdict')}")
    for k in ("as_is|spearman", "as_is|pearson", "recal|spearman", "recal|pearson"):
        check_signed_in(e109["primary_4test_holm"][k]["mean"], f"Exp109 primary {k}")
    check_in(f"{e109['secondary_ce']['as_is|spearman']['mean']:.3f}", "Exp109 CE as_is Sp")

e101h_p = REPO / "experiments/101_lodo_and_random_effects_meta_analysis_sixteen_sets_start_20Dec2026/results/meta_analysis_25sets_sensitivity.json"
if e101h_p.exists():
    e101h = json.loads(e101h_p.read_text())
    for comp in ("spearman", "pearson"):
        a25 = e101h["all_25"]["subgroups"][comp]["all_25"]
        check_signed_in(a25["mu_re"], f"Exp101h all_25 {comp} DL")
        check_in(f"{a25['p_hksj']:.4f}".lstrip("0"), f"Exp101h all_25 {comp} HKSJ p")

# Exp 119A Lean 4.36.0 + Exp 119B Convex Proper Simplex Stacking
e119_lean_p = REPO / "experiments/119_lean_ordinal_ambiguity_j_judge_regret_and_convex_simplex_stacking_start_23Dec2026/results/lean_check_119_report.json"
e119_num_p = REPO / "experiments/119_lean_ordinal_ambiguity_j_judge_regret_and_convex_simplex_stacking_start_23Dec2026/results/numerical_check_119_report.json"
if e119_lean_p.exists() and e119_num_p.exists():
    e119_l = json.loads(e119_lean_p.read_text())
    e119_n = json.loads(e119_num_p.read_text())
    checks += 2
    if e119_l.get("outcome") != "passed" or e119_l.get("problems"):
        errors.append("Exp119A lean_check_119_report did not pass")
    if e119_n.get("outcome") != "passed" or e119_n.get("multi_judge_regret_violations", 1) != 0:
        errors.append("Exp119A numerical_check_119_report did not pass")
    for decl in (
        "StackingRegret119.cdf_affine_comb",
        "StackingRegret119.ordinalRPS_ambiguity_decomp",
        "StackingRegret119.ordinalRPS_jensen_two",
        "StackingRegret119.ordinalRPS_dominant_no_dilution",
        "StackingRegret119.ordinalRPS_equal_risk_half_gain",
        "StackingRegret119.multi_judge_regret_bound",
        "StackingRegret119.stacking_regret_witness",
    ):
        checks += 1
        if decl not in e119_l.get("axioms", {}) or not set(e119_l["axioms"][decl]).issubset(core_axioms):
            errors.append(f"Exp119A axiom check failed for {decl}")

e119b_p = REPO / "experiments/119_lean_ordinal_ambiguity_j_judge_regret_and_convex_simplex_stacking_start_23Dec2026/results/exp119b_stacking_results.json"
if e119b_p.exists():
    e119b = json.loads(e119b_p.read_text())
    s119 = e119b["summary"]
    checks += 2
    if s119["convex2_vs_top1_pr"]["all_n_ci_below_0"] != 0 or s119["simplex_vs_top1_pr"]["all_n_ci_below_0"] != 0:
        errors.append("Exp119B stacking CI<0 vs Top-1 Proper != 0")
    if s119["simplex_vs_top1_sp"]["all_n_ci_below_0"] != 0:
        errors.append("Exp119B Simplex-J vs Top-1 Sp CI<0 != 0")
    check_signed_in(s119["convex2_vs_top1_pr"]["all_mean"], "Exp119B Convex-Top2 vs Top-1 Pr")
    check_signed_in(s119["simplex_vs_top1_pr"]["all_mean"], "Exp119B Simplex-J vs Top-1 Pr")
    check_signed_in(s119["simplex_vs_equal2_pr"]["dom_mean"], "Exp119B Simplex-J vs Eq-Top2 Dom")
    check_signed_in(s119["simplex_vs_top1_sp"]["all_mean"], "Exp119B Simplex-J vs Top-1 Sp")
    check_signed_in(s119["simplex_vs_corr_ens"]["all_mean"], "Exp119B Simplex-J vs Corr Ens")

# Exp 120 Psychometric & calibration-aware selector shootout
e120_p = REPO / "experiments/120_psychometric_and_calibration_selectors_concordance_ece_irt_brier_wasserstein_start_23Dec2026/results/exp120_results.json"
if e120_p.exists():
    e120 = json.loads(e120_p.read_text())
    s120r = e120["summary_nrps_sp"]
    s120w = e120["summary_w1_x100"]
    checks += 1
    if any(s120r[k]["all12_n_ci_below_0"] != 0 for k in ("concordance", "mean_mse", "ece10", "irt_disc", "brier")):
        errors.append("Exp120 nRPS CI<0 != 0")
    for k in ("irt_disc", "concordance", "ece10", "brier", "mean_mse"):
        check_signed_in(s120r[k]["all12_mean"], f"Exp120 nRPS vs {k}")
        check_signed_in(s120w[k]["all12_mean"], f"Exp120 W1 vs {k}")

# Exp 121 Contested-item subgroup, CVaR_0.20, dissent Brier & OOD transfer
e121_p = REPO / "experiments/121_contested_item_subgroup_cvar_tail_risk_minority_dissent_and_cross_domain_transfer_start_23Dec2026/results/exp121_results.json"
if e121_p.exists():
    e121 = json.loads(e121_p.read_text())
    sa = e121["part_a_summary"]
    sb = e121["part_b_summary"]
    checks += 2
    if any(sa[k]["n_ci_below_0"] != 0 for k in ("contested_sp", "contested_pe", "cvar20_sp", "cvar20_pe", "event_brier_sp", "event_brier_pe")):
        errors.append("Exp121 Part A CI<0 != 0")
    if sb["sp_n_ci_below_0"] != 0 or sb["pe_n_ci_below_0"] != 0:
        errors.append("Exp121 Part B OOD CI<0 != 0")
    check_signed_in(sa["contested_sp"]["mean"], "Exp121 contested Sp")
    check_signed_in(sa["contested_pe"]["mean"], "Exp121 contested Pe")
    check_signed_in(sa["cvar20_sp"]["mean"], "Exp121 CVaR20 Sp")
    check_signed_in(sa["cvar20_pe"]["mean"], "Exp121 CVaR20 Pe")
    check_signed_in(sa["event_brier_sp"]["mean"], "Exp121 event Brier Sp")
    check_signed_in(sb["sp_mean"], "Exp121 OOD Sp mean")

# Exp 122A Lean 4.36.0 + Exp 122B/C Ordinal GRM, Kappa, Shrinkage
e122_lean_p = REPO / "experiments/122_lean_j_simplex_ambiguity_argmin_bridge_ordinal_grm_kappa_and_stacking_budget_start_23Dec2026/results/lean_check_122_report_round14_2026-12-23.json"
e122_num_p = REPO / "experiments/122_lean_j_simplex_ambiguity_argmin_bridge_ordinal_grm_kappa_and_stacking_budget_start_23Dec2026/results/numerical_check_122_report_round14_2026-12-23.json"
if e122_lean_p.exists() and e122_num_p.exists():
    e122_l = json.loads(e122_lean_p.read_text())
    e122_n = json.loads(e122_num_p.read_text())
    checks += 2
    if e122_l.get("outcome") != "passed" or e122_l.get("problems") or e122_l.get("warnings"):
        errors.append("Exp122A Round 14 Lean report did not pass with zero problems/warnings")
    exact122 = e122_n.get("exact_fraction_j3_k3", {})
    exact_ok = all(exact122.get(key) is True for key in ("krogh_vedelsby_identity_holds", "expected_values_match", "jensen_exact_holds", "exact_match"))
    if (
        e122_n.get("outcome") != "passed"
        or e122_n.get("argmin_erm_violations", 1) != 0
        or e122_n.get("argmin_regret_bound_violations_on_hpair_subset", 1) != 0
        or e122_n.get("argmin_hpair_holds") != 249
        or not exact_ok
    ):
        errors.append("Exp122A Round 14 numerical report, exact witnesses, or hpair-subset check did not pass")
    for decl in (
        "SimplexArgmin122.cdf_simplex_comb",
        "SimplexArgmin122.ordinalRPS_j_simplex_ambiguity",
        "SimplexArgmin122.ordinalRPS_j_simplex_jensen",
        "SimplexArgmin122.ordinalRPS_self_uncertainty_eq",
        "SimplexArgmin122.argmin_suboptimal_probs_valid",
        "SimplexArgmin122.end_to_end_argmin_regret_bound",
        "SimplexArgmin122.simplex_argmin_witness",
    ):
        checks += 1
        if decl not in e122_l.get("axioms", {}) or not set(e122_l["axioms"][decl]).issubset(core_axioms):
            errors.append(f"Exp122A axiom check failed for {decl}")

e122_p = REPO / "experiments/122_lean_j_simplex_ambiguity_argmin_bridge_ordinal_grm_kappa_and_stacking_budget_start_23Dec2026/results/exp122_results.json"
if e122_p.exists():
    e122 = json.loads(e122_p.read_text())
    s122b = e122["part_b_summary_nrps_sp"]
    s122c = e122["part_c_summary"]
    checks += 2
    if any(s122b[k]["all_12"]["n_ci_below_0"] != 0 for k in ("ordinal_grm_disc", "kappa_quad", "kappa_lin", "krippendorff_alpha", "reg_ce_1e2")):
        errors.append("Exp122B nRPS CI<0 != 0")
    if any(s122c[str(nb)]["shrink_vs_top1_pr"]["all12_n_ci_below_0"] != 0 for nb in (15, 25, 50, 100, 200)):
        errors.append("Exp122C Simplex-J-Shrink CI<0 != 0")
    s122b_w = e122["part_b_summary_w1_x100"]
    for k in ("ordinal_grm_disc", "kappa_quad", "kappa_lin", "krippendorff_alpha", "reg_ce_1e2"):
        check_signed_in(s122b[k]["all_12"]["mean"], f"Exp122B nRPS vs {k}")
        check_signed_in(s122b[k]["dedup_11"]["mean"], f"Exp122B dedup11 vs {k}")
        check_signed_in(s122b[k]["primary_7"]["mean"], f"Exp122B primary7 vs {k}")
        check_signed_in(s122b_w[k]["all_12"]["mean"], f"Exp122B W1 vs {k}")
    for nb in (15, 25, 50, 100, 200):
        check_signed_in(s122c[str(nb)]["shrink_vs_top1_pr"]["all12_mean"], f"Exp122C n={nb} Shrink")

# Exp 123 Crowd corruption & selective escalation AURC
e123_p = REPO / "experiments/123_adversarial_rater_corruption_breakdown_and_uncertainty_selective_escalation_aurc_start_23Dec2026/results/exp123_results.json"
if e123_p.exists():
    e123 = json.loads(e123_p.read_text())
    s123a = e123["part_a_summary"]
    s123b = e123["part_b_summary"]
    checks += 2
    if any(s123a[m]["0.30"]["shrink_vs_sp"]["n_ci_below_0"] != 0 for m in ("uniform_spammer", "midpoint_clicker", "contrarian_flip")):
        errors.append("Exp123A 30% Shrink CI<0 != 0")
    if s123b["aurc_simplex_vs_sp"]["n_ci_above_0"] != 7 or s123b["aurc_pr_vs_sp"]["n_ci_below_0"] != 0:
        errors.append("Exp123B AURC check failed")
    check_signed_in(s123a["uniform_spammer"]["0.30"]["top1_pr_vs_sp"]["mean"], "Exp123A 30% spammer")
    check_signed_in(s123a["midpoint_clicker"]["0.30"]["top1_pr_vs_sp"]["mean"], "Exp123A 30% midpoint")
    check_signed_in(s123a["contrarian_flip"]["0.30"]["top1_pr_vs_sp"]["mean"], "Exp123A 30% contrarian Sp")
    check_signed_in(s123a["contrarian_flip"]["0.30"]["top1_pr_vs_pe"]["mean"], "Exp123A 30% contrarian Pe")
    check_signed_in(s123a["contrarian_flip"]["0.30"]["shrink_vs_sp"]["mean"], "Exp123A 30% contrarian Shrink")
    check_signed_in(s123b["aurc_pr_vs_sp"]["mean"], "Exp123B AURC Top-1 vs Sp")
    check_signed_in(s123b["aurc_simplex_vs_sp"]["mean"], "Exp123B AURC Simplex vs Sp")
    check_signed_in(s123b["esc20_urps_vs_random_within_pr"]["mean"], "Exp123B U_RPS vs random")

# Exp 125A Lean + numerical checks
e125_l = json.loads((REPO / "experiments/125_lean_bessel_unbiased_uncertainty_exact_grm_mle_latent_irt_and_spherical_score_start_23Dec2026/results/lean_check_125_report.json").read_text())
e125_n = json.loads((REPO / "experiments/125_lean_bessel_unbiased_uncertainty_exact_grm_mle_latent_irt_and_spherical_score_start_23Dec2026/results/numerical_check_125_report.json").read_text())
checks += 2
if e125_l.get("outcome") != "passed" or e125_l.get("problems") or "warning:" in e125_l.get("output_tail", "").lower():
    errors.append("Exp125A Lean check failed or had warnings")
if e125_n.get("outcome") != "passed" or e125_n.get("total_checks") != 25000 or e125_n.get("violations") != 0:
    errors.append("Exp125A numerical check failed")
for decl in (
    "BesselSpherical125.cdf_empHist2",
    "BesselSpherical125.two_rater_bessel_unbiased",
    "BesselSpherical125.general_r_bessel_unbiased",
    "BesselSpherical125.bessel_excess_risk_unbiased",
    "BesselSpherical125.cauchy_schwarz_fin",
    "BesselSpherical125.spherical_score_proper",
    "BesselSpherical125.spherical_and_brier_order_blind_k3_witness",
):
    checks += 1
    if decl not in e125_l.get("axioms", {}) or not set(e125_l["axioms"][decl]).issubset(core_axioms):
        errors.append(f"Exp125A axiom check failed for {decl}")

# Exp 125B-C Exact GRM MLE, Joint Latent IRT, Spherical, Median Kappa, Bessel AURC
e125 = json.loads((REPO / "experiments/125_lean_bessel_unbiased_uncertainty_exact_grm_mle_latent_irt_and_spherical_score_start_23Dec2026/results/exp125_results.json").read_text())
s125b_12 = e125["part_b_exact_grm_irt_spherical_median_kappa"]["summary_all_12"]
s125b_7 = e125["part_b_exact_grm_irt_spherical_median_kappa"]["summary_primary_7"]
checks += 1
if any(s125b_12["vs_nrps_target_nrps_sp"][k]["n_sig_neg"] != 0 for k in ("exact_ordered_grm_mle", "joint_latent_irt_loading", "median_kappa_lin", "spherical_proper")):
    errors.append("Exp125B nRPS CI<0 != 0")
for k in ("exact_ordered_grm_mle", "joint_latent_irt_loading", "median_kappa_lin", "spherical_proper"):
    check_signed_in(s125b_12["vs_nrps_target_nrps_sp"][k]["mean"], f"Exp125B all12 nRPS vs {k}")
    check_signed_in(s125b_7["vs_nrps_target_nrps_sp"][k]["mean"], f"Exp125B prim7 nRPS vs {k}")
    check_signed_in(s125b_12["vs_nrps_target_w1_x100"][k]["mean"], f"Exp125B all12 W1 vs {k}")
    check_signed_in(s125b_12["vs_nrps_target_brier_sp"][k]["mean"], f"Exp125B all12 Brier vs {k}")

s125c_7 = e125["part_c_bessel_unbiased_selective_aurc"]["summary_primary_7"]
s125c_f = e125["part_c_bessel_unbiased_selective_aurc"]["summary_frontier_3"]
checks += 1
if any(r["min_raters"] < 2.0 for r in e125["part_c_bessel_unbiased_selective_aurc"]["pools"]) or s125c_7["bessel_aurc_simplex_vs_sp"]["n_sig_pos"] != 7 or s125c_7["bessel_aurc_pr_vs_sp"]["n_sig_neg"] != 0:
    errors.append("Exp125C Bessel AURC check failed")
check_signed_in(s125c_7["bessel_aurc_pr_vs_sp"]["mean"], "Exp125C Bessel AURC Top-1 vs Sp")
check_signed_in(s125c_7["bessel_aurc_pr_vs_pe"]["mean"], "Exp125C Bessel AURC Top-1 vs Pe")
check_signed_in(s125c_7["bessel_aurc_simplex_vs_sp"]["mean"], "Exp125C Bessel AURC Simplex vs Sp")
check_signed_in(s125c_7["bessel_esc20_urps_vs_exact_rand20"]["mean"], "Exp125C Bessel U_RPS vs exact rand")
check_signed_in(s125c_f["bessel_esc20_urps_vs_exact_rand20"]["mean"], "Exp125C Frontier-3 Bessel U_RPS vs exact rand")
check_signed_in(s125c_7["plugin_esc20_urps_vs_exact_rand20"]["mean"], "Exp125C Plugin U_RPS vs exact rand")

# Exp 126A-B Leaderboard/cohort calibration & 20%-budget fast->flagship cascade
e126 = json.loads((REPO / "experiments/126_cost_aware_pareto_frontier_judge_routing_and_leaderboard_system_ranking_regret_start_23Dec2026/results/exp126_results.json").read_text())
s126a = e126["part_a_leaderboard_cohort_calibration"]["summary_4_benchmarks"]
checks += 1
if any(s126a[k]["n_sig_neg"] != 0 for k in ("mean_rmse_red_top1_vs_sp", "pass_rmse_red_top1_vs_sp", "mean_rmse_red_shrink_vs_sp", "pass_rmse_red_shrink_vs_sp")):
    errors.append("Exp126A cohort RMSE CI<0 != 0")
for k in ("mean_rmse_red_top1_vs_sp", "mean_rmse_red_shrink_vs_sp", "pass_rmse_red_top1_vs_sp", "pass_rmse_red_shrink_vs_sp", "order_acc_diff_top1_vs_sp", "order_acc_diff_shrink_vs_sp"):
    check_signed_in(s126a[k]["mean"], f"Exp126A {k}")

s126b = e126["part_b_fast_to_flagship_cascade"]["summary_8_pools"]
checks += 1
if any(s126b[k]["n_sig_neg"] != 0 for k in ("cascade20_pr_vs_sp", "cascade20_pr_vs_pe", "cascade20_urps_vs_rand_within_pr")):
    errors.append("Exp126B cascade CI<0 != 0")
check_signed_in(s126b["cascade20_pr_vs_sp"]["mean"], "Exp126B C20 Pr vs Sp")
check_signed_in(s126b["cascade20_pr_vs_pe"]["mean"], "Exp126B C20 Pr vs Pe")
check_signed_in(s126b["cascade20_urps_vs_rand_within_pr"]["mean"], "Exp126B U_RPS vs rand")
check_in(f"{100.0 * e126['part_b_fast_to_flagship_cascade']['mean_frac_flagship_gain_recovered_at_20pct']:.1f}", "Exp126B mean rec@20%")
for subk in ("summary_ow_to_flagship_5", "summary_frontier_3"):
    sub = e126["part_b_fast_to_flagship_cascade"][subk]
    check_signed_in(sub["cascade20_pr_vs_sp"]["mean"], f"Exp126B {subk} C20 Sp")
    check_signed_in(sub["cascade20_pr_vs_pe"]["mean"], f"Exp126B {subk} C20 Pe")
    check_signed_in(sub["cascade20_urps_vs_rand_within_pr"]["mean"], f"Exp126B {subk} U_RPS")

# PDF + TeX anonymization & compliance checks
pdf = PAPER / "main.pdf"
txt = subprocess.check_output(["pdftotext", str(pdf), "-"], text=True)
pages = [p for p in txt.split("\x0c") if p.strip()]
all_tex_bib = TEX + "\n" + (PAPER / "refs.bib").read_text()
FORBIDDEN_BLIND = [
    "Brando", "Miranda", "Stanford", "brando90", "Sanmi", "Koyejo",
    "VeriBench", "cert-judge", "trustworthy-theorem-judges",
    "correlation-is-not-trust", "2606.19544", "bh388th6008", "YawwpIWqTi", "Seoul",
]
for bad in FORBIDDEN_BLIND:
    checks += 2
    if bad.lower() in txt.lower():
        errors.append(f"FORBIDDEN/DEANONYMIZING/STALE STRING IN PDF: {bad!r}")
    if bad.lower() in all_tex_bib.lower():
        errors.append(f"FORBIDDEN/DEANONYMIZING/STALE STRING IN TEX/BIB: {bad!r}")

impact_page = next((i for i, p in enumerate(pages, 1) if "Impact Statement" in p), None)
ai_page = next((i for i, p in enumerate(pages, 1) if "AI Disclosure Statement" in p), None)
checks += 3
# The compiled PDF is authoritative even if an older main.aux was left in the source tree.
sec6_page = next((i for i, page in enumerate(pages, 1)
                  if re.search(r"^6\.\s+Limitations and Conclusion\s*$", page, flags=re.M)), None)
if sec6_page != 8:
    errors.append(f"Section 6 heading is on page {sec6_page} of main.pdf, not page 8")
if impact_page is None or impact_page > 9:
    errors.append(f"Impact Statement on page {impact_page}")
if ai_page is None or ai_page > 9:
    errors.append(f"AI Disclosure Statement missing or on page {ai_page}")
if impact_page == 9:
    layout_p9 = subprocess.check_output(["pdftotext", "-layout", "-f", "9", "-l", "9", str(pdf), "-"], text=True)
    if "Limitations and Conclusion" in layout_p9 or "6. Limitations" in layout_p9:
        errors.append("Section 6 spills onto page 9 (pdftotext -layout)")
    before_impact = layout_p9.split("Impact Statement")[0]
    body_lines = [l.strip() for l in before_impact.splitlines() if l.strip() and not l.strip().isdigit() and "Proper-Score Selection of LLM Judges" not in l]
    if body_lines:
        errors.append(f"MAIN BODY SPILLS ONTO PAGE 9 ({len(body_lines)} lines): {body_lines[:3]}")

# ---------------------------------------------------------------------------
# Readability pass (12-25-2026). The abstract, the verdict tally, the Limitations and
# Conclusion paragraphs and the Exp 115A witness value are checked against artifacts,
# each scoped to the file that states it (the checks above search all TeX at once).
# When a new preregistered test lands: add its verdict to PREREG_VERDICTS, then update
# the tally sentences in the abstract (main.tex), sections/01_intro.tex and
# sections/06_limits.tex until these checks pass again.
# ---------------------------------------------------------------------------
from fractions import Fraction


def _load_one(pattern: str):
    hits = sorted(glob.glob(str(REPO / pattern)))
    if len(hits) != 1:
        raise FileNotFoundError(f"expected exactly one match for {pattern}, found {len(hits)}")
    return json.loads(Path(hits[0]).read_text())


def _scoped(val: str, label: str, text: str, where: str):
    global checks
    checks += 1
    if val not in text:
        errors.append(f"MISSING {label} in {where}: {val!r}")


_abstract_src = TEX_SOURCES["main.tex"].split("\\begin{abstract}", 1)[1].split("\\end{abstract}", 1)[0]
ABSTRACT_TEXT = "\n".join(l for l in _abstract_src.splitlines() if not l.lstrip().startswith("%"))
_INTRO, _LIMITS = TEX_SOURCES["sections/01_intro.tex"], TEX_SOURCES["sections/06_limits.tex"]
_APP_A, _APP_B = TEX_SOURCES["sections/A_appendix.tex"], TEX_SOURCES["sections/B_overnight_appendix.tex"]

# ICML: "single paragraph, ideally 4-6 sentences". We use short sentences (one claim each) and cap the total.
# Guard against the abstract growing back into a ledger of results.
_abs_sentences = [l for l in ABSTRACT_TEXT.splitlines() if l.strip()]
_abs_words = len(ABSTRACT_TEXT.split())
checks += 2
if len(_abs_sentences) > 10 or max(len(l.split()) for l in _abs_sentences) > 35:
    errors.append(f"Abstract has {len(_abs_sentences)} sentences (one per source line), longest "
                  f"{max(len(l.split()) for l in _abs_sentences)} words; keep it at 10 sentences of at most 35 words")
if _abs_words > 240:
    errors.append(f"Abstract has {_abs_words} words; keep it at 240 or fewer and move detail to the body")

PREREG_VERDICTS = {
    "92": _load_one("experiments/92_*/results/hypotheses.json")["main_verdict"],
    "94": _load_one("experiments/94_*/results/hypotheses.json")["H4_primary"]["verdict"],
    "96": _load_one("experiments/96_*/results_h4f_ow7_codex/hypotheses.json")["H4_primary"]["verdict"],
    "98": _load_one("experiments/98_*/primary_cpu/results_12-17-2026/primary_results.json")["decision"]["verdict"],
    "99": _load_one("experiments/99_*/primary_analysis/primary_results.json")["decision"]["verdict"],
    "100": _load_one("experiments/100_*/primary_analysis/primary_results.json")["decision"]["verdict"],
    "109": _load_one("experiments/109_*/results/primary_results.json")["verdict"],
    "112": _load_one("experiments/112_*/results/exp112_results.json")["headline_verdict_n100"],
    "113A": _load_one("experiments/113_*/results/exp113a_results.json")["headline_verdict_n100"],
    "114": _load_one("experiments/114_*/results/exp114_results.json")["headline_verdict_n100"],
    "117": _load_one("experiments/117_*/results/exp117_results.json")["headline_verdict_n100"],
    "144": _load_one("experiments/144_*/results/exp144_results.json")["verdict_relative_vs_corr"],
    "146": _load_one("experiments/146_*/results/exp146_results.json")["verdict_relative_vs_corr"],
    "147": _load_one("experiments/147_*/results/exp147_results.json")["verdict_relative_vs_corr"],
}
_tally = {v: sum(1 for x in PREREG_VERDICTS.values() if x.split()[0] == v) for v in ("CONFIRMED", "INCONCLUSIVE", "REFUTED")}
_n, _c, _i, _r = len(PREREG_VERDICTS), _tally["CONFIRMED"], _tally["INCONCLUSIVE"], _tally["REFUTED"]
_fc = sum(1 for k in ("112", "113A", "114", "117", "144", "146", "147") if PREREG_VERDICTS[k] == "CONFIRMED")  # frontier-only pools
_W = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
      "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen"]
checks += 2
if _c + _i + _r != _n:
    errors.append(f"Unrecognized preregistered verdict among {PREREG_VERDICTS}")
if _r != 1:
    errors.append(f"{_r} preregistered refutations: the tally sentences are written for exactly one; rewrite them")
_scoped(f"Of {_W[_n]} preregistered tests, {_W[_c]} confirm lower regret relative to correlation ({_W[_fc]} with pools of frontier judges), "
        f"{_W[_i]} are inconclusive, and {_W[_r]} refutes it", "verdict tally", ABSTRACT_TEXT, "abstract")
_scoped(f"{_W[_n - 1].capitalize()} other preregistered tests", "number of other preregistered tests", _INTRO, "sections/01_intro.tex")
_scoped(f"across all {_W[_n]}, the frozen rules return CONFIRMED {_W[_c]} times, INCONCLUSIVE {_W[_i]} times and REFUTED once",
        "verdict tally", _INTRO, "sections/01_intro.tex")
_scoped(f"{_W[_c].capitalize()} of {_W[_n]} preregistered tests confirm, {_W[_i]} are inconclusive, and {_W[_r]} refutes",
        "verdict tally", _LIMITS, "sections/06_limits.tex")

_m16 = _load_one("experiments/101_*/results/meta_analysis_16sets.json")["subgroups"]
_sp16, _pe16 = _m16["spearman"]["all_16"], _m16["pearson"]["all_16"]
_scoped(f"{_sp16['k']} multi-annotator datasets", "Exp101 number of sets", ABSTRACT_TEXT, "abstract")
_scoped(f"lowers regret by {_sp16['mu_re']:.2f} points against Spearman correlation "
        f"(95\\% CI $[{_sp16['ci_hksj'][0]:.2f}, {_sp16['ci_hksj'][1]:.2f}]$)", "Exp101 DL estimate and HKSJ CI vs Spearman", ABSTRACT_TEXT, "abstract")
_scoped(f"and {_pe16['mu_re']:.2f} against Pearson ($[{_pe16['ci_hksj'][0]:.2f}, {_pe16['ci_hksj'][1]:.2f}]$)",
        "Exp101 DL estimate and HKSJ CI vs Pearson", ABSTRACT_TEXT, "abstract")
_scoped("($[%.2f,%.2f]$ and $[%.2f,%.2f]$)" % (*_sp16["pi95"], *_pe16["pi95"]),
        "Exp101 prediction intervals", ABSTRACT_TEXT, "abstract")
for _key, _label in [("frontier_exp93_9", "frontier"), ("open_weight_all_7", "open-weight")]:
    _scoped("+%.2f/+%.2f~sp for the %s pool" % (_m16["spearman"][_key]["eq_mean"],
            _m16["pearson"][_key]["eq_mean"], _label), "Exp101 fixed pool " + _label, _APP_B, "appendix")
_x15s, _x15p = _m16["spearman"]["all_15_excl_humicroedit"], _m16["pearson"]["all_15_excl_humicroedit"]
_scoped(f"+{_sp16['mu_re']:.2f}~sp over Spearman (HKSJ $p{{=}}{_sp16['p_hksj']:.4f}$) and +{_pe16['mu_re']:.2f} over Pearson "
        f"($p{{=}}{_pe16['p_hksj']:.4f}$; excl.\\ Humicroedit $p{{=}}{_x15s['p_hksj']:.4f}/{_x15p['p_hksj']:.4f}$",
        "Exp101 16-set and excl.-Humicroedit values", _LIMITS, "sections/06_limits.tex")
_m25 = _load_one("experiments/101_*/results/meta_analysis_25sets_sensitivity.json")["all_25"]["subgroups"]
_sp25, _pe25 = _m25["spearman"]["all_25"], _m25["pearson"]["all_25"]
# Repeated datasets in the broader synthesis. Keep checking the 25-set
# estimate where it appears, and distinguish it from the family estimate.
_fam = _load_one("experiments/101_*/results/meta_analysis_25sets_sensitivity.json")["all_25"]["family_clustered"]
_fs, _fp = _fam["spearman"], _fam["pearson"]
_scoped(f"Grouping the broader analysis into {_fs['k']} families gives +{_fs['mu_re']:.2f}/+{_fp['mu_re']:.2f}~sp",
        "Exp101h family summary", _LIMITS, "sections/06_limits.tex")


def _appendix(value, label):
    _scoped(value, label, _APP_B, "sections/B_overnight_appendix.tex")


for _side, _all, _grouped in [("Sp", _sp25, _fs), ("Pe", _pe25, _fp)]:
    _appendix(r"\textbf{+%.2f} $[+%.2f,+%.2f]$~sp ($p_{\text{HKSJ}}{=}%.4f$, %d/%d pos"
              % (_all["mu_re"], *_all["ci_dl"], _all["p_hksj"], _all["n_pos"], _all["k"]),
              "Exp101h full " + _side)
    _appendix("+%.2f $[%.2f,%.2f]$" % (_grouped["mu_re"], *_grouped["ci_hksj"]),
              "Exp101h family HKSJ " + _side)
    _appendix("$[%.2f,%.2f]$" % tuple(_grouped["pi95"]), "Exp101h prediction interval " + _side)

_new132 = _load_one("experiments/132_*/primary.json")
_b132 = _load_one("experiments/132_*/results_b.json")["all"]
_c132 = _load_one("experiments/132_*/results_c.json")["primary"]
for _row in _new132:
    _pat = "+%.2f $[%.2f,%.2f]$" if _row["arm"] == "A" else "$%.2f$ $[%.2f,%.2f]$"
    _appendix(_pat % (_row["points"], *_row["pointwise_95"]), "Exp132 " + _row["order"])
    _appendix((r"$p_{\mathrm{Holm}}=%.4f$ each" if _row["arm"] == "A" else r"both adjusted $p=%g$")
              % _row["p_holm"], "Exp132 Holm " + _row["order"])
for _field in ["agreement_count", "always_no_flag_agreement_count"]:
    _appendix(f"{_b132['spearman'][_field]:,} and {_b132['pearson'][_field]:,}", "Exp132B " + _field)
for _name in ["constant", "proper_minus_constant"]:
    _entry = _c132[_name]
    _appendix("%.5f $[%.5f,%.5f]$" % (_entry["mean"], *_entry["ci95"]), "Exp132C " + _name)

_new133 = _load_one("experiments/133_*/results133.json")
for _data in ["HelpSteer2", "HelpSteer3"]:
    for _key, _mode in [("as_is", "Raw"), ("recalibrated", "Recalibrated")]:
        _cell = _new133[_data.lower()][_key]
        _appendix("%s & %s & %.5f / %.5f & $%+.3f~[%+.3f,%+.3f]$ & %.4f & %s"
                  % (_data, _mode, _cell["mean_error"]["risk"], _cell["distribution"]["risk"],
                     _cell["gain_sp"], *_cell["ci95_sp"], _cell["p_holm"], f"{_cell['agreement_count']:,}"),
                  f"Exp133 {_data} {_mode}")

_new134 = _load_one("experiments/134_*/results134.json")
_passing, _constant, _adjusted = [], [], []
for _dataset in ["HelpSteer2", "HelpSteer3", "FRANK"]:
    _panel = _new134[_dataset.lower()]
    _rec = _panel["recalibrated"]
    _row = [_dataset, f"{_rec['proper']['skill_sp']['estimate']:.2f}"]
    for _other in ("spearman", "pearson", "mean_error"):
        _gain = _rec[_other]["gain_sp"]
        _row.append("$%+.2f~[%.2f,%.2f]$" % (_gain["estimate"] + 0., *(v + 0. for v in _gain["ci95"])))
        _adjusted.append(_gain["p_holm"])
    _appendix(" & ".join(_row), "Exp134 " + _dataset)
    _passing.append(_rec["proper"]["absolute_pass_error_pp"]["estimate"])
    _constant.append(_rec["constant"]["absolute_pass_error_pp"]["estimate"])
_appendix("%.2f, %.2f and %.2f percentage points against %.2f, %.2f and %.2f" % (*_passing, *_constant),
          "Exp134 pass-rate error")
_appendix("We redrew %d infeasible HelpSteer2" % _new134["helpsteer2"]["redrawn_bootstrap_samples"],
          "Exp134 infeasible bootstrap draws")
checks += 1
if (_new134["partial"] or _adjusted != [1.] * 9
        or "All nine Holm-adjusted $p$-values equal 1." not in _APP_B):
    errors.append("Exp134 nine-test family or stated adjusted p-values need review")

_new135 = _load_one("experiments/135_*/results135.json")
for _dataset in ["HelpSteer2", "HelpSteer3", "FRANK"]:
    _panel = _new135[_dataset.lower()]
    _row = [_dataset]
    for _side in ("spearman", "pearson"):
        _c = _panel["cross_budget"][_side]
        _row.extend(["$%+.2f~[%.2f,%.2f]$" % (_c["estimate"], *_c["ci95"]), f"{_c['p_holm']:.4f}"])
    _row.append("$%+.2f/%+.2f$" % tuple(_panel["50x2"][side]["minus_proper"]["estimate"]
                                         for side in ("spearman", "pearson")))
    _appendix(" & ".join(_row), "Exp135 " + _dataset)

_new136 = _load_one("experiments/136_*/results136.json")
for _name, _panel in [(f"FRANK {i}", _new136["frank"][str(i)]) for i in range(3)] + [("Arena", _new136["arena"])]:
    _row = [_name]
    for _side in ("spearman", "pearson"):
        _c = _panel["gain"][_side]
        _row.extend(["$%+.2f~[%.2f,%.2f]$" % (_c["estimate"], *_c["ci95"]), f"{_c['p_holm']:.4f}"])
    _appendix(" & ".join(_row), "Exp136 " + _name)

_e114 = _load_one("experiments/114_*/results/exp114_results.json")
_g114 = _e114["primary_as_is"]["100"]
_scoped(f"(gain {_g114['vs_spearman_nrps_sp']['mean']:.2f} points)", "Exp114 gain vs Spearman", ABSTRACT_TEXT, "abstract")
_scoped(f"in {100 * _e114['joint_dominance_frac']:.0f}\\% of resamples", "Exp114 joint-win share", _INTRO, "sections/01_intro.tex")
_scoped(f"the gain is $+{_g114['vs_spearman_nrps_sp']['mean']:.2f}$ skill points", "Exp114 gain vs Spearman", _INTRO, "sections/01_intro.tex")
_scoped(f"\\textbf{{REFUTED}} ${{+}}{_g114['vs_spearman_nrps_sp']['mean']:.2f}/{{+}}{_g114['vs_pearson_nrps_sp']['mean']:.2f}$~sp",
        "Exp114 gains", _LIMITS, "sections/06_limits.tex")
_g117 = _load_one("experiments/117_*/results/exp117_results.json")
_scoped(f"\\textbf{{INCONCLUSIVE}} ${{+}}{_g117['primary_n100']['vs_spearman_nrps_sp']['mean']:.2f}/{{+}}{_g117['primary_n100']['vs_pearson_nrps_sp']['mean']:.2f}$~sp",
        "Exp117 gains", _LIMITS, "sections/06_limits.tex")
_e116 = _load_one("experiments/116_*/results/exp116_results.json")
_k116 = min(_e116[f"summary_vs_{c}"]["direct_val_oof_vs_test"]["n_correct_regime"] for c in ("spearman", "pearson"))
_p117 = _g117["h117_prospective_exp116_test"]
checks += 1
if not (_p117["prospective_regime_match_sp"] and _p117["prospective_regime_match_pe"]):
    errors.append("Exp117 prospective regime match is not true for both comparators")
_scoped(f"classified {_k116}/{len(_e116['pools'])} train, 1 prospective (117)",
        "Exp116 diagnostic accuracy", _LIMITS, "sections/06_limits.tex")
_s103 = _load_one("experiments/103_*/results/shift_recal_exp103.json")["shifts"]["agreement|sbic_offensive:low->high"]
checks += 1
if not (_s103["raw_sp_minus_pr"]["mean"] < 0 and _s103["recal_sp_minus_pr"]["mean"] < 0):
    errors.append("Exp103 sbic low->high shift values are not both negative")
_scoped(f"$-{abs(_s103['raw_sp_minus_pr']['mean']):.2f}$~sp; $-{abs(_s103['recal_sp_minus_pr']['mean']):.2f}$~sp recalibrated",
        "Exp103 shift reversal", _LIMITS, "sections/06_limits.tex")

_w115 = _load_one("experiments/115_*/results/numerical_check_115_report.json")["exact_witnesses"]
_l115 = _load_one("experiments/115_*/results/lean_check_115_report.json")
checks += 2
if (Fraction(_w115["rps_Qpt"]) / Fraction(_w115["rps_B"]) - 1 != -Fraction(_w115["skill_Qpt_exact"])
        or Fraction(_w115["skill_Qpt_exact"]) != Fraction(-9, 11) or not _w115.get("base_rate_is_pooled_mean")):
    errors.append("Exp115A exact witness values are inconsistent (risk ratio, skill -9/11, pooled base rate)")
if (_l115.get("outcome") != "passed"
        or set(_l115.get("axioms", {}).get("OrdinalShape115.ordinal_k3_witness_skill_value", ["missing"]))
        - {"propext", "Classical.choice", "Quot.sound"}):
    errors.append("Exp115A axiom check failed for OrdinalShape115.ordinal_k3_witness_skill_value")
_scoped(f"{-_w115['skill_Qpt_pct']:.2f}\\% higher risk than a constant base-rate forecast", "Exp115A witness risk ratio", ABSTRACT_TEXT, "abstract")
_scoped(f"whose risk is ${_w115['rps_Qpt']}$ against ${_w115['rps_B']}$ for the pooled base-rate forecast", "Exp115A exact risks", _APP_A, "sections/A_appendix.tex")
_scoped(f"skill ${_w115['skill_Qpt_exact']}\\approx-{-_w115['skill_Qpt_pct']:.2f}\\%$ (\\texttt{{ordinal\\_k3\\_witness\\_skill\\_value}})",
        "Exp115A exact skill and theorem name", _APP_A, "sections/A_appendix.tex")

_d113 = _load_one("experiments/113_*/results/exp113a_results.json")["dominance_gate"]
_scoped(f"the largest single-judge joint-win share is only {100 * _d113['top_joint_share']:.1f}\\% "
        f"(pooled over judges: {100 * sum(_d113['joint_share']):.2f}\\%)", "Exp113A joint-win shares", _APP_B, "sections/B_overnight_appendix.tex")

# Exp 124 Preregistered fixed-split CR1 reanalysis & with-replacement 1-vote escalation
e124 = json.loads((REPO / "experiments/124_validation_fitted_skill_and_single_rating_escalation_start_23Dec2026/results/exp124_results.json").read_text())
p124 = e124["analysis"]["primary"]
checks += 1
if p124["supported_cells"] != 8 or p124["holm_family_size"] != 14 or p124["significant_negative_cells"] != 0 or p124["inconclusive_cells"] != 4:
    errors.append(f"Exp124 primary counts mismatch: {p124}")
unique_test_124 = sum(e["n_test_items"] for e in e124["escalation_cells"])
checks += 1
if unique_test_124 != 6480:
    errors.append(f"Exp124 unique test items mismatch: {unique_test_124}")
check_in("6{,}480", "Exp124 unique test items")
for cell in e124["primary_cells"]:
    if cell["pool"] in ("exp94_humicroedit", "exp94_sbic_offensive", "exp94_dynasent_r1", "exp112b_helpsteer2_f6", "exp117_helpsteer3_f6"):
        check_signed_in(cell["skill_points"], f"Exp124 {cell['pool']} {cell['comparator']}")
esc124 = e124["escalation_cells"]
mean_aurc124 = sum(e["aurc_skill"] for e in esc124) / len(esc124)
r20_124 = [next(r for r in e["rows"] if abs(r["alpha"] - 0.2) < 1e-9) for e in esc124]
mean_r20_124 = sum(r["skill_difference"] for r in r20_124) / len(r20_124)
checks += 1
if sum(1 for r in r20_124 if r["boot_hi"] < 0.0) != 0:
    errors.append("Exp124 1-vote escalation alpha=0.20 CI<0 != 0")
check_signed_in(mean_aurc124, "Exp124 1-vote AURC mean")
check_signed_in(mean_r20_124, "Exp124 1-vote alpha=0.20 mean")

# Exp 127A Lean + numerical checks
e127_l = json.loads((REPO / "experiments/127_lean_single_rating_unbiasedness_pair_rps_and_recal_vs_stacking_crossover_start_25Dec2026/results/lean_check_127_report.json").read_text())
e127_n = json.loads((REPO / "experiments/127_lean_single_rating_unbiasedness_pair_rps_and_recal_vs_stacking_crossover_start_25Dec2026/results/numerical_check_127.json").read_text())
checks += 2
if e127_l.get("outcome") != "passed" or e127_l.get("problems") or "warning:" in e127_l.get("output_tail", "").lower():
    errors.append("Exp127A Lean check failed or had warnings")
if not e127_n.get("all_passed") or e127_n.get("total_checks") != 25000 or e127_n.get("violations") != 0:
    errors.append("Exp127A numerical check failed")
for decl in (
    "SingleRatingPairRPS127.single_rating_emp_risk_unbiased",
    "SingleRatingPairRPS127.abs_sub_eq_sum_indCdf_xor",
    "SingleRatingPairRPS127.pair_l1_gap_unbiased_for_self_uncertainty",
    "SingleRatingPairRPS127.pair_l1_eq_two_rater_bessel",
    "SingleRatingPairRPS127.single_rating_expectation_affine",
    "SingleRatingPairRPS127.no_single_rating_unbiased_rps_uncertainty",
    "SingleRatingPairRPS127.pair_rps_witness_k4",
):
    checks += 1
    if decl not in e127_l.get("axioms", {}) or not set(e127_l["axioms"][decl]).issubset(core_axioms):
        errors.append(f"Exp127A axiom check failed for {decl}")

# Exp 127B Matched-budget shootout
e127 = json.loads((REPO / "experiments/127_lean_single_rating_unbiasedness_pair_rps_and_recal_vs_stacking_crossover_start_25Dec2026/results/exp127_summary.json").read_text())
for nb in ("25", "50", "100", "200"):
    d_sh = e127["all_12"][nb]["diffs"]["simplex_j_shrink_asis_minus_spearman_insample_1p"]
    d_2p = e127["all_12"][nb]["diffs"]["proper_insample_1p_minus_spearman_insample_2p"]
    checks += 1
    if d_sh["ci_lt0_pools"] != 0:
        errors.append(f"Exp127B n={nb} Shrink vs Sp+1p CI<0 != 0")
    check_signed_in(d_sh["mean"], f"Exp127B n={nb} Shrink-Sp1p")
    check_signed_in(d_2p["mean"], f"Exp127B n={nb} Pr1p-Sp2p")

# Exp 128A-B Full Pareto routing & within-cluster preference
e128 = json.loads((REPO / "experiments/128_cost_pareto_routing_curve_and_paired_prompt_preference_accuracy_start_25Dec2026/results/exp128_summary.json").read_text())
a128 = e128["part_a_pareto_routing"]
checks += 1
if any(a128["aucsc_diffs_across_8"][k]["ci_lt0_pools"] != 0 for k in ("proper_urps_minus_spearman_urps", "proper_urps_minus_pearson_urps", "proper_urps_minus_proper_exact_random")):
    errors.append("Exp128A Pareto AUCSC CI<0 != 0")
check_signed_in(a128["aucsc_mean_across_8"]["proper_urps"]["mean"], "Exp128A Proper+U_RPS AUCSC")
for k in ("proper_urps_minus_spearman_urps", "proper_urps_minus_pearson_urps", "proper_urps_minus_proper_exact_random", "proper_urps_minus_proper_entropy"):
    check_signed_in(a128["aucsc_diffs_across_8"][k]["mean"], f"Exp128A {k}")

b128 = e128["part_b_within_cluster_preference"]["aggregate_3"]
checks += 1
if b128["pair_acc_diff_pr_vs_sp"]["ci_lt0_pools"] != 0 or b128["pair_acc_diff_shr_vs_sp"]["ci_lt0_pools"] != 0:
    errors.append("Exp128B within-cluster pair acc CI<0 != 0")
for k in ("pair_acc_diff_pr_vs_sp", "pair_acc_diff_shr_vs_sp", "bok_reg_red_pr_vs_sp", "bok_reg_red_shr_vs_sp", "cal_rmse_red_pr_vs_sp", "cal_rmse_red_shr_vs_sp", "nrps_gain_pr_vs_sp", "nrps_gain_shr_vs_sp"):
    check_signed_in(b128[k]["mean"], f"Exp128B {k}")
for row_b in e128["part_b_within_cluster_preference"]["per_pool"]:
    for k in ("pair_acc_diff_pr_vs_sp", "pair_acc_diff_shr_vs_sp", "nrps_gain_pr_vs_sp", "nrps_gain_shr_vs_sp"):
        check_signed_in(row_b["metrics"][k]["mean"], f"Exp128B {row_b['pool']} {k}")

# Exp 64 2025-2026 systematic literature audit
e64 = json.loads((REPO / "experiments/64_systematic_2025_2026_judge_and_agent_audit_mechanisms_and_lean_proofs_start_28Nov2026/results/audit_summary.json").read_text())
ab64 = e64["combined_ab_systematic"]["CAK_without_P_strict_human"]
checks += 1
if ab64["k"] != 57 or ab64["n"] != 60:
    errors.append(f"Exp64 literature audit unexpected count: {ab64}")
check_in(f"{ab64['k']} of {ab64['n']} ({100.0 * ab64['rate']:.1f}\\%)", "Exp64 intro audit rate", "sections/01_intro.tex")
check_in(f"{e64['stratum_a_llm_judge']['CAK_without_P_strict_human']['k']}/{e64['stratum_a_llm_judge']['n']}", "Exp64 stratum A", "sections/A_appendix.tex")
check_in(f"{e64['stratum_b_agent_judge']['CAK_without_P_strict_human']['k']}/{e64['stratum_b_agent_judge']['n']}", "Exp64 stratum B", "sections/A_appendix.tex")

# Exp 129A-B Symmetric matched-budget 2p recalibration & 200-split CR1 variance decomposition
e129 = json.loads((REPO / "experiments/129_symmetric_2p_recalibration_and_unconditional_selection_variance_decomposition_start_25Dec2026/results/exp129_summary.json").read_text())
pa129 = e129["part_a_symmetric_2p_shootout"]["all_12"]
for nb in ("15", "25", "50", "100", "200"):
    d_pr_sp = pa129[nb]["diffs"]["proper_insample_2p_minus_spearman_insample_2p"]
    d_pr_pe = pa129[nb]["diffs"]["proper_insample_2p_minus_pearson_insample_2p"]
    d_sh_sp = pa129[nb]["diffs"]["simplex_j_shrink_2p_minus_spearman_insample_2p"]
    checks += 1
    if d_pr_sp["ci_lt0_pools"] != 0 or d_pr_pe["ci_lt0_pools"] != 0:
        errors.append(f"Exp129A n={nb} Pr+2p CI<0 != 0")
    check_signed_in(pa129[nb]["skills"]["proper_insample_2p"]["mean"], f"Exp129A n={nb} Pr+2p")
    check_signed_in(pa129[nb]["skills"]["simplex_j_shrink_2p"]["mean"], f"Exp129A n={nb} Shr+2p")
    check_signed_in(d_pr_sp["mean"], f"Exp129A n={nb} Pr2p-Sp2p")
    check_signed_in(d_sh_sp["mean"], f"Exp129A n={nb} Shr2p-Sp2p")

pb129 = e129["part_b_unconditional_cr1_variance_decomp"]
checks += 1
if len(pb129["per_cell"]) != 14 or not pb129["protocol"].get("exp124_read_only"):
    errors.append("Exp129B protocol/cell-count check failed")
agg129 = pb129["aggregate_14_cells"]
check_in(f"{100.0 * agg129['mean_between_share_of_total']:.1f}\\%", "Exp129B mean between share")
check_in(f"{100.0 * agg129['median_between_share_of_total']:.1f}\\%", "Exp129B median between share")
for r129 in pb129["per_cell"]:
    if r129["pool"] in ("exp113a_frank_f6", "exp117_helpsteer3_f6"):
        check_signed_in(r129["uncond_mean_sp"], f"Exp129B {r129['pool']} {r129['comparator']} mean")
        check_in(f"{r129['exp124_percentile_in_200']:.1f}", f"Exp129B {r129['pool']} {r129['comparator']} pct")

# Native ICML list spacing guard (no enumitem / nosep compression in main.tex)
check_not_in(r"\usepackage{enumitem}", "enumitem package in main.tex", "main.tex")
check_not_in(r"\setlist{nosep", "compressed list spacing in main.tex", "main.tex")

# Exp 130A Lean + numerical checks (General-K cutpoint-affine nRPS + K>=3 witness)
e130_l = json.loads((REPO / "experiments/130_lean_general_k_ordinal_cutpoint_recal_cv2p_and_exact_variance_start_25Dec2026/results/lean_check_130_report.json").read_text())
e130_n = json.loads((REPO / "experiments/130_lean_general_k_ordinal_cutpoint_recal_cv2p_and_exact_variance_start_25Dec2026/results/numerical_check_130.json").read_text())
checks += 2
if e130_l.get("outcome") != "passed" or e130_l.get("problems"):
    errors.append("Exp130A Lean check failed or had problems")
if not e130_n.get("all_passed") or e130_n.get("total_checks") != 25000 or e130_n.get("violations") != 0:
    errors.append("Exp130A numerical check failed")
for decl in (
    "OrdinalCutpoint130.ordinal_excess_rps_eq_cutpoint_mse",
    "OrdinalCutpoint130.cutpoint_affine_excess_ge",
    "OrdinalCutpoint130.cutpoint_affine_excess_ols",
    "OrdinalCutpoint130.expected_score_eq_k_sub_sum_cdf",
    "OrdinalCutpoint130.binary_mean_corr_sq_eq_cutpoint_corr_sq",
    "OrdinalCutpoint130.k3_reversal_simplex_valid",
    "OrdinalCutpoint130.k3_scalar_corr_recal_reversal_witness",
):
    checks += 1
    if decl not in e130_l.get("axioms", {}) or not set(e130_l["axioms"][decl]).issubset(core_axioms):
        errors.append(f"Exp130A axiom check failed for {decl}")
check_in("1/52", "Exp130A witness cut_aff_excess_qMean", "sections/02_theory.tex")
check_in("3/320", "Exp130A witness raw_excess_qCut", "sections/02_theory.tex")

# Exp 130B-C CV3-Pr+2p (K=2 vs K>=3) & exact non-subtracted LTV variance decomposition
e130 = json.loads((REPO / "experiments/130_lean_general_k_ordinal_cutpoint_recal_cv2p_and_exact_variance_start_25Dec2026/results/exp130_summary.json").read_text())
pb130 = e130["part_b_cv3_proper_2p_and_k_strat"]
for nb in ("25", "50", "100", "200"):
    d_all = pb130["all_12"][nb]["diffs"]["cv3_proper_2p_minus_spearman_insample_2p"]
    d_ord = pb130["ordinal_k_ge_3"][nb]["diffs"]["cv3_proper_2p_minus_spearman_insample_2p"]
    checks += 1
    if d_all["ci_lt0_pools"] != 0 or d_ord["ci_lt0_pools"] != 0:
        errors.append(f"Exp130B n={nb} CV3-2p vs Sp+2p CI<0 != 0")
    check_signed_in(d_all["mean"], f"Exp130B all_12 n={nb} CV3-Sp2p")
check_signed_in(pb130["ordinal_k_ge_3"]["100"]["diffs"]["cv3_proper_2p_minus_spearman_insample_2p"]["mean"], "Exp130B ordinal n=100 CV3-Sp2p")
check_signed_in(pb130["ordinal_k_ge_3"]["200"]["diffs"]["cv3_proper_2p_minus_spearman_insample_2p"]["mean"], "Exp130B ordinal n=200 CV3-Sp2p")
check_signed_in(pb130["primary_6_k_ge_3"]["100"]["diffs"]["cv3_proper_2p_minus_spearman_insample_2p"]["mean"], "Exp130B primary6 n=100 CV3-Sp2p")
check_signed_in(pb130["primary_6_k_ge_3"]["200"]["diffs"]["cv3_proper_2p_minus_spearman_insample_2p"]["mean"], "Exp130B primary6 n=200 CV3-Sp2p")
check_signed_in(pb130["binary_k2"]["100"]["diffs"]["cv3_proper_2p_minus_spearman_insample_2p"]["mean"], "Exp130B binary n=100 CV3-Sp2p")
check_signed_in(pb130["binary_k2"]["200"]["diffs"]["cv3_proper_2p_minus_spearman_insample_2p"]["mean"], "Exp130B binary n=200 CV3-Sp2p")

pc130 = e130["part_c_exact_ltv_variance_decomp"]
checks += 1
if len(pc130["per_cell"]) != 14 or not pc130["protocol"].get("exp124_read_only"):
    errors.append("Exp130C protocol/cell-count check failed")
agg130c = pc130["aggregate_14_cells"]
check_in(f"{100.0 * agg130c['mean_exact_non_sub_share_sp']:.1f}\\%", "Exp130C mean exact non-sub share sp")
check_in(f"{100.0 * agg130c['median_exact_non_sub_share_sp']:.1f}\\%", "Exp130C median exact non-sub share sp")
check_in(f"{100.0 * agg130c['mean_exact_ltv_share_nrps']:.1f}\\%", "Exp130C mean exact LTV share nRPS")
check_in(f"{100.0 * agg130c['median_exact_ltv_share_nrps']:.1f}\\%", "Exp130C median exact LTV share nRPS")

# Exp 131A Lean + numerical checks (Simplex-constrained cutpoint recalibration, non-parametric collision LB, infinite-N separation)
e131_l = json.loads((REPO / "experiments/131_lean_simplex_constrained_recal_infinite_n_separation_and_out_of_sample_diagnostic_start_25Dec2026/results/lean_check_131_report.json").read_text())
e131_n = json.loads((REPO / "experiments/131_lean_simplex_constrained_recal_infinite_n_separation_and_out_of_sample_diagnostic_start_25Dec2026/results/numerical_check_131.json").read_text())
checks += 3
if e131_l.get("outcome") != "passed" or e131_l.get("problems") or e131_l.get("sorry_count", 0) != 0 or e131_l.get("exit_code") != 0:
    errors.append("Exp131A Lean check failed or had problems")
if "warning:" in e131_l.get("output_tail", "").lower():
    errors.append("Exp131A Lean check had compiler warnings")
if e131_n.get("outcome") != "passed" or e131_n.get("total_checks") != 25000 or e131_n.get("failures") != 0:
    errors.append("Exp131A numerical check failed")
_e131_app_tex = TEX_SOURCES["sections/A_appendix.tex"].replace("\\allowbreak ", "").replace("\\allowbreak", "").replace("\\_", "_")
for decl in (
    "SimplexMonotoneSeparation131.pmfFromCdf_simplex_valid_and_cdf_eq",
    "SimplexMonotoneSeparation131.k3_simplex_constrained_cutpoint_affine_qMean_ge",
    "SimplexMonotoneSeparation131.k3_simplex_constrained_cutpoint_affine_attainment_and_reversal",
    "SimplexMonotoneSeparation131.nonparametric_summary_collision_excess_ge",
    "SimplexMonotoneSeparation131.proper_erm_sample_complexity_eps",
    "SimplexMonotoneSeparation131.oracle_corr_selector_infinite_sample_regret_floor",
    "SimplexMonotoneSeparation131.asymptotic_regret_ratio_unbounded",
):
    checks += 2
    if decl not in e131_l.get("axioms", {}) or not set(e131_l["axioms"][decl]).issubset(core_axioms):
        errors.append(f"Exp131A axiom check failed for {decl}")
    short_decl = decl.split(".", 1)[1]
    if short_decl not in _e131_app_tex:
        errors.append(f"Exp131A Lean decl {short_decl} missing from sections/A_appendix.tex")
ew131 = e131_n["exact_rational_witness"]
check_in(ew131["qMeanW_simplex_constrained_min_excess"], "Exp131A simplex-constrained min qMeanW", "sections/02_theory.tex")
check_in(ew131["qCutW_simplex_witness_excess"], "Exp131A simplex-valid witness qCutW", "sections/02_theory.tex")
check_in(ew131["oracle_corr_raw_regret_floor"], "Exp131A infinite-N raw regret floor", "sections/02_theory.tex")
check_in(ew131["oracle_corr_simplex_recal_regret_floor_vs_raw_qCutW"], "Exp131A infinite-N simplex-recal regret floor", "sections/02_theory.tex")
check_in(ew131["oracle_corr_simplex_recal_regret_floor_vs_witness_qCutW"], "Exp131A infinite-N simplex-recal floor vs witness", "sections/A_appendix.tex")

# Exp 131B-C Out-of-Exp-116 diagnostic expansion & Cluster-CV3-Pr+2p across 17 pools
e131 = json.loads((REPO / "experiments/131_lean_simplex_constrained_recal_infinite_n_separation_and_out_of_sample_diagnostic_start_25Dec2026/results/exp131_summary.json").read_text())
pb131 = e131["part_b_oos_diagnostic"]
_exp116_model_path = REPO / "experiments/116_prospective_validation_only_pool_diagnostic_and_lodfo_prediction_start_22Dec2026/results/exp116_locked_prospective_model.json"
_exp116_live_sha = hashlib.sha256(_exp116_model_path.read_bytes()).hexdigest()
checks += 4
if pb131.get("exp116_locked_model_sha256") != _exp116_live_sha:
    errors.append("Exp131B locked Exp116 model SHA-256 mismatch")
if pb131["all_oos_8"]["spearman"]["regime_acc_count"] != 8 or pb131["all_oos_8"]["pearson"]["regime_acc_count"] != 8:
    errors.append("Exp131B all_oos_8 regime acc != 8/8")
if pb131["all_oos_8"]["spearman"]["n_ci_lt0"] != 0 or pb131["all_oos_8"]["pearson"]["n_ci_lt0"] != 0:
    errors.append("Exp131B all_oos_8 n_ci_lt0 != 0")
if pb131["archive_oos_7"]["spearman"]["regime_acc_count"] != 7 or pb131["archive_oos_7"]["pearson"]["regime_acc_count"] != 7:
    errors.append("Exp131B archive_oos_7 regime acc != 7/7")
check_in(f"{pb131['all_oos_8']['spearman']['pearson_r']:.3f}", "Exp131B OOS Sp r_Pe", "sections/B_overnight_appendix.tex")
check_in(f"{pb131['all_oos_8']['pearson']['pearson_r']:.3f}", "Exp131B OOS Pe r_Pe", "sections/B_overnight_appendix.tex")
check_in(f"{pb131['all_oos_8']['spearman']['oof_mae']:.2f}", "Exp131B OOS Sp MAE", "sections/B_overnight_appendix.tex")
check_in(f"{pb131['all_oos_8']['pearson']['oof_mae']:.2f}", "Exp131B OOS Pe MAE", "sections/B_overnight_appendix.tex")
check_in(f"{pb131['archive_oos_7']['spearman']['pearson_r']:.3f}", "Exp131B archive_oos_7 Sp r_Pe", "sections/B_overnight_appendix.tex")
check_in(f"{pb131['archive_oos_7']['pearson']['pearson_r']:.3f}", "Exp131B archive_oos_7 Pe r_Pe", "sections/B_overnight_appendix.tex")
check_in(f"{pb131['archive_oos_7']['spearman']['oof_mae']:.2f}", "Exp131B archive_oos_7 Sp MAE", "sections/B_overnight_appendix.tex")
check_in(f"{pb131['archive_oos_7']['pearson']['oof_mae']:.2f}", "Exp131B archive_oos_7 Pe MAE", "sections/B_overnight_appendix.tex")

pc131 = e131["part_c_cluster_cv2p"]
check_signed_in(
    pc131["ordinal_k_ge_3_15"]["25"]["diffs"]["cluster_cv3_proper_2p_minus_spearman_insample_2p"]["mean"],
    "Exp131C ord_15 n=25 CCV3-Sp2p",
    "sections/B_overnight_appendix.tex",
)
for nb in ("100", "200"):
    d_all17 = pc131["all_17"][nb]["diffs"]["cluster_cv3_proper_2p_minus_spearman_insample_2p"]
    d_ord15 = pc131["ordinal_k_ge_3_15"][nb]["diffs"]["cluster_cv3_proper_2p_minus_spearman_insample_2p"]
    d_bin2 = pc131["binary_k2_2"][nb]["diffs"]["cluster_cv3_proper_2p_minus_spearman_insample_2p"]
    d_o12 = pc131["orig_12"][nb]["diffs"]["cluster_cv3_proper_2p_minus_item_cv3_proper_2p"]
    checks += 1
    if d_all17["n_ci_lt0"] != 0 or d_ord15["n_ci_lt0"] != 0:
        errors.append(f"Exp131C n={nb} Cluster-CV3 CI<0 != 0")
    check_signed_in(d_all17["mean"], f"Exp131C all_17 n={nb} CCV3-Sp2p", "sections/B_overnight_appendix.tex")
    check_signed_in(d_ord15["mean"], f"Exp131C ord_15 n={nb} CCV3-Sp2p", "sections/B_overnight_appendix.tex")
    check_signed_in(d_bin2["mean"], f"Exp131C bin_2 n={nb} CCV3-Sp2p", "sections/B_overnight_appendix.tex")
    check_signed_in(d_o12["mean"], f"Exp131C orig_12 n={nb} CCV3-ICV3", "sections/B_overnight_appendix.tex")
check_in("\\label{tab:practitioner}", "Practitioner summary table in Section 4.6", "sections/04b_stress_tests.tex")
check_in("\\label{tab:lean2}", "Split Lean continuation table in Appendix A", "sections/A_appendix.tex")

# Appendix scaling ban: zero \resizebox / \scalebox anywhere in Appendices A-D
for _app in ("sections/A_appendix.tex", "sections/B_overnight_appendix.tex"):
    _acode = "\n".join(re.sub(r"(?<!\\)%.*", "", l) for l in TEX_SOURCES[_app].splitlines())
    checks += 1
    if re.search(r"\\resizebox\b|\\scalebox\b", _acode):
        errors.append(f"SCALED FLOAT IN APPENDIX {_app}: \\resizebox/\\scalebox is forbidden across the entire PDF")

# Vertical float overflow ban: zero 'Float too large for page' in main.log
checks += 1
_main_log = PAPER / "main.log"
if _main_log.is_file() and "Float too large for page" in _main_log.read_text(errors="replace"):
    errors.append("VERTICAL FLOAT OVERFLOW in main.log: 'Float too large for page' detected")
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# Legibility pass (12-25-2026). ICML asks for legible tables and figures and forbids compressing the format.
# Before this pass the body floats were scaled to 2.3-5.4 pt by \resizebox. Rules now checked:
#   1. No body section and no body figure scales a float (\resizebox, \scalebox), uses \tiny,
#      a \fontsize below 7 pt, or a negative \vspace.
#   2. Table 1 (generated/tab_prereg.tex, written by scripts/make_tables.py) has one row per
#      preregistered test, with the verdict stored in that test's result file.
#   3. The full status ledger (tab:status) and the full Exp 94 / Exp 96 / Exp 101 tables stay in the appendix.
# If a float no longer fits: shorten it or move rows and columns to the appendix. Do not shrink it.
# For a rendered check of the PDF run scripts/audit_font_sizes.py (needs pdfplumber).
# ---------------------------------------------------------------------------
import re

_BODY_FILES = sorted(k for k in TEX_SOURCES if re.match(r"sections/0\d", k))
_BODY_FIGURES = ["figures/fig_forest_h4.tex", "figures/fig_phase_diagram.tex"]
_FORBIDDEN_IN_BODY = [(r"\\resizebox\b", r"\resizebox"), (r"\\scalebox\b", r"\scalebox"), (r"\\tiny\b", r"\tiny"),
                      (r"\\vspace\*?\{\s*-", "negative \\vspace")]
for _name in _BODY_FILES + _BODY_FIGURES:
    _src = TEX_SOURCES[_name] if _name in TEX_SOURCES else (PAPER / _name).read_text()
    _code = "\n".join(re.sub(r"(?<!\\)%.*", "", l) for l in _src.splitlines())
    _bad = [shown for pat, shown in _FORBIDDEN_IN_BODY if re.search(pat, _code)]
    _bad += [f"\\fontsize{{{m}}}" for m in re.findall(r"\\fontsize\{([0-9.]+)", _code) if float(m) < 7.0]
    checks += 1
    if _bad:
        errors.append(f"ILLEGIBLE OR COMPRESSED FLOAT in {_name}: {_bad}. Body floats are set at 7 pt or larger and "
                      "are not scaled; shorten the float or move rows and columns to the appendix")

_PREREG_ROWS = [l for l in TEX_SOURCES["generated/tab_prereg.tex"].splitlines() if l.strip()]
checks += 1
if len(_PREREG_ROWS) != _n:
    errors.append(f"Table 1 has {len(_PREREG_ROWS)} rows for {_n} preregistered tests; rerun scripts/make_tables.py")
for _exp, _verdict in PREREG_VERDICTS.items():
    _word = _verdict.split()[0].capitalize()
    checks += 1
    if not any(re.match(rf"{re.escape(_exp)} & [^&]+ & {_word} & ", l) for l in _PREREG_ROWS):
        errors.append(f"Table 1 row for Exp {_exp} does not show its stored verdict {_word!r}; rerun scripts/make_tables.py")
_scoped("\\tabinput{generated/tab_prereg.tex}", "Table 1 input (preregistered tests)", _INTRO, "sections/01_intro.tex")
_scoped("\\label{tab:status}", "full status ledger (appendix)", _APP_A, "sections/A_appendix.tex")
_scoped("\\label{tab:exp94full}", "full Exp 94 table (appendix)", _APP_A, "sections/A_appendix.tex")
_scoped("\\label{tab:exp96full}", "full Exp 96 table (appendix)", _APP_A, "sections/A_appendix.tex")
_scoped("\\label{tab:meta16full}", "full Exp 101 meta-analysis table (appendix)", _APP_B, "sections/B_overnight_appendix.tex")

# Exp 144 preregistered unseen HANNA frontier study
e144 = json.loads((REPO / "experiments/144_preregistered_unconfounded_unseen_hanna_individual_frontier_selection_start_27Dec2026/results/exp144_results.json").read_text())
checks += 2
if e144.get("n_usable_judges") != 6 or e144.get("n_above_base_rate") != 2:
    errors.append(f"Exp144 usable/above_base mismatch: {e144.get('n_usable_judges')}/{e144.get('n_above_base_rate')}")
if e144.get("verdict_relative_vs_corr") != "INCONCLUSIVE":
    errors.append(f"Exp144 unexpected verdict: {e144.get('verdict_relative_vs_corr')}")
p144 = e144["primary_n100_unconditional"]
for k in ("vs_spearman_sp", "vs_pearson_sp", "vs_mse_sp", "vs_constant_sp"):
    check_signed_in(p144[k]["mean"], f"Exp144 {k} mean", "sections/D_individual.tex")
check_signed_in(e144["secondary_recalibrated_n100"]["ccv3_minus_const"]["mean"], "Exp144 recal vs const", "sections/D_individual.tex")

# Exp 145A Lean + numerical checks + Exp 145B 8-panel multi-split abstention
e145_l = json.loads((REPO / "experiments/145_lean_winners_curse_abstention_theory_and_multisplit_nested_fallback_start_27Dec2026/results/lean_check_145_report.json").read_text())
e145_n = json.loads((REPO / "experiments/145_lean_winners_curse_abstention_theory_and_multisplit_nested_fallback_start_27Dec2026/results/numerical_check_145.json").read_text())
e145_b = json.loads((REPO / "experiments/145_lean_winners_curse_abstention_theory_and_multisplit_nested_fallback_start_27Dec2026/results/exp145_summary.json").read_text())
checks += 3
if e145_l.get("outcome") != "passed" or e145_l.get("problems") or e145_l.get("exit_code") != 0:
    errors.append("Exp145A Lean check failed")
if e145_n.get("outcome") != "passed" or e145_n.get("total_checks") != 25000 or e145_n.get("failures") != 0:
    errors.append("Exp145A numerical check failed")
if e145_b["aggregate"]["n_panels"] != 8 or e145_b["aggregate"]["n_panels_margin_ci_lt0_vs_const"] != 0:
    errors.append(f"Exp145B aggregate check failed: {e145_b['aggregate']}")
for decl in (
    "AbstentionGate145.winners_curse_zero_margin_false_deploy_gt",
    "AbstentionGate145.margin_gate_false_deploy_union_le",
    "AbstentionGate145.margin_gate_hoeffding_threshold_suff",
    "AbstentionGate145.abstention_oracle_excess_regret_le",
    "AbstentionGate145.sample_split_vs_margin_width_ratio",
    "AbstentionGate145.cluster_average_hoeffding_effective_g",
    "AbstentionGate145.shared_label_n100_counterexample",
):
    checks += 1
    if decl not in e145_l.get("axioms", {}) or not set(e145_l["axioms"][decl]).issubset(core_axioms):
        errors.append(f"Exp145A axiom check failed for {decl}")
for row145 in e145_b["panels"]:
    check_signed_in(row145["skill_vs_const_margin_gate"]["mean"], f"Exp145B {row145['panel']} margin", "sections/C_deployment.tex")

# Exp 146 preregistered unseen D3CODE polarized frontier study
e146 = json.loads((REPO / "experiments/146_preregistered_unconfounded_unseen_d3code_polarized_frontier_selection_start_28Dec2026/results/exp146_results.json").read_text())
checks += 3
if e146.get("n_usable_judges") != 6 or e146.get("n_above_base_rate") != 5:
    errors.append(f"Exp146 usable/above_base mismatch: {e146.get('n_usable_judges')}/{e146.get('n_above_base_rate')}")
if e146.get("verdict_relative_vs_corr") != "INCONCLUSIVE" or e146.get("verdict_beyond_mean_mse") != "NOT_SUPPORTED":
    errors.append(f"Exp146 unexpected corr/mse verdict: {e146.get('verdict_relative_vs_corr')}/{e146.get('verdict_beyond_mean_mse')}")
if e146.get("verdict_vs_constant") != "BEATS_CONSTANT":
    errors.append(f"Exp146 unexpected const verdict: {e146.get('verdict_vs_constant')}")
p146 = e146["primary_n100_unconditional"]
for k in ("vs_spearman_sp", "vs_pearson_sp", "vs_mse_sp", "vs_constant_sp"):
    check_signed_in(p146[k]["mean"], f"Exp146 {k} mean", "sections/D_individual.tex")
check_signed_in(e146["secondary_rater_disjoint"]["vs_constant_sp"]["mean"], "Exp146 rater-disjoint vs const", "sections/D_individual.tex")
check_signed_in(e146["secondary_subgroups"]["polarized"]["const"]["mean"], "Exp146 polarized vs const", "sections/D_individual.tex")
check_signed_in(e146["secondary_subgroups"]["nonpolarized"]["const"]["mean"], "Exp146 nonpolarized vs const", "sections/D_individual.tex")
check_signed_in(e146["secondary_recalibrated_n100"]["ccv3_minus_const"]["mean"], "Exp146 recal vs const", "sections/D_individual.tex")

# Exp 147A Lean + numerical checks + Exp 147B preregistered unseen ACL 2025 CulturalFamiliarity 3-paradigm study
e147_l = json.loads((REPO / "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/results/lean_check_147_report.json").read_text())
e147_n = json.loads((REPO / "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/results/numerical_check_147.json").read_text())
e147 = json.loads((REPO / "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/results/exp147_results.json").read_text())
checks += 4
if e147_l.get("outcome") != "passed" or e147_l.get("problems") or e147_l.get("exit_code") != 0:
    errors.append("Exp147A Lean check failed")
if "warning:" in e147_l.get("output_tail", "").lower():
    errors.append("Exp147A Lean check had compiler/linter warnings")
if e147_n.get("outcome") != "passed" or e147_n.get("executed_checks") != 25000 or e147_n.get("failures") != 0:
    errors.append("Exp147A numerical check failed")
if e147.get("n_items") != 200 or e147.get("n_splits") != 1000 or e147.get("n_usable_judges") != 12:
    errors.append(f"Exp147B metadata mismatch: {e147.get('n_items')}/{e147.get('n_splits')}/{e147.get('n_usable_judges')}")
for decl in (
    "MeanVsDist147.homoscedastic_affine_cdf_excess_eq_const_mul_mse",
    "MeanVsDist147.homoscedastic_location_family_same_strict_order",
    "MeanVsDist147.polarized_k5_sharp_midpoint_worse_than_uniform_and_double_bayes",
    "MeanVsDist147.strict_four_way_reversal_with_deployment_sign_flip",
    "MeanVsDist147.finite_n_mse_vs_nrps_opposite_deployment_convergence",
    "MeanVsDist147.matched_mean_k5_consensus_vs_polarized_any_mean_recal_lb",
    "MeanVsDist147.mean_vs_dist_witness_satisfiable",
):
    checks += 2
    if decl not in e147_l.get("axioms", {}) or not set(e147_l["axioms"][decl]).issubset(core_axioms):
        errors.append(f"Exp147A axiom check failed for {decl}")
    if decl.split(".", 1)[1] not in _e131_app_tex:
        errors.append(f"Exp147A Lean decl {decl} missing from sections/A_appendix.tex")
check_in("111/320", "Exp147A witness sharp loss", "sections/02_theory.tex")
check_in("23/100", "Exp147A witness dist loss", "sections/02_theory.tex")
p147_all = e147["primary_pool_all"]["primary_4test_holm"]
p147_sim = e147["secondary_pool_simplex_only"]["primary_4test_holm"]
p147_crd = e147["secondary_pool_crowd_only"]["primary_4test_holm"]
for k in ("vs_mse_sp", "vs_spearman_sp", "vs_pearson_sp", "vs_constant_sp"):
    check_signed_in(p147_all[k]["mean"], f"Exp147 Pool-All {k}", "sections/D_individual.tex")
    check_signed_in(p147_sim[k]["mean"], f"Exp147 Pool-SimplexOnly {k}", "sections/D_individual.tex")
    check_signed_in(p147_crd[k]["mean"], f"Exp147 Pool-CrowdOnly {k}", "sections/D_individual.tex")
check_signed_in(p147_all["vs_mse_sp"]["mean"], "Exp147 Pool-All vs_mse in 04b", "sections/04b_stress_tests.tex")
check_signed_in(p147_sim["vs_mse_sp"]["mean"], "Exp147 Pool-Simplex vs_mse in 04b", "sections/04b_stress_tests.tex")
check_signed_in(p147_crd["vs_mse_sp"]["mean"], "Exp147 Pool-Crowd vs_mse in 04b", "sections/04b_stress_tests.tex")
e147_a = json.loads((REPO / "experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/results/exp147_postqa_amendment.json").read_text())
b2_147 = e147_a["b2_exact_split_sign_audit"]["pool_all"]["vs_mse_sp"]
checks += 2
if sum(e147_n.get("per_declaration_checks", {}).values()) != 25000 or len(e147_n.get("per_declaration_checks", {})) != 7:
    errors.append("Exp147A per_declaration_checks missing or != 25000 across 7 declarations")
if (b2_147["n_pos"], b2_147["n_zero"], b2_147["n_neg"]) != (932, 56, 12):
    errors.append(f"Exp147B B2 split sign counts unexpected: {b2_147}")
check_in(f"{b2_147['n_pos']} pos, {b2_147['n_zero']} tied, {b2_147['n_neg']} neg", "Exp147B exact split signs in 04b", "sections/04b_stress_tests.tex")
check_in(f"{b2_147['n_pos']} favor $\\nRPS$, {b2_147['n_zero']} tie at $0.00$, and {b2_147['n_neg']} favor MSE", "Exp147B exact split signs in App F.4", "sections/D_individual.tex")
check_not_in("68 tied", "Stale Exp147B 68-tie wording in 04b", "sections/04b_stress_tests.tex")
check_not_in("68/1,000 tied", "Stale Exp147B 68-tie wording in App F.4", "sections/D_individual.tex")
m5_j4 = e147_a["m5_identical_vote_and_size_matched_ablation"]["size_matched_36_mixed_j4_pools"]["mean_mse_gain_across_36_pools_sp"]
m6_tpl = e147_a["m6_overlap_and_template_disjoint_252splits"]["template_disjoint_252_results"]["pool_all"]["vs_mse_sp"]["mean"]
check_signed_in(m5_j4, "Exp147B 36 size-matched J=4 pools mean in 04b", "sections/04b_stress_tests.tex")
check_signed_in(m5_j4, "Exp147B 36 size-matched J=4 pools mean in App F.4", "sections/D_individual.tex")
check_signed_in(m6_tpl, "Exp147B 252 template-disjoint splits mean in App F.4", "sections/D_individual.tex")
# ---------------------------------------------------------------------------



# A separate, pre-specified mean-error study on reused articles. Keep the historical
# 14-test panel unchanged. Compare full rows inside this appendix subsection.
r148 = json.loads((REPO / "experiments/148_frank_cnndm_ordinal_error_types_open_weight_start_30Dec2026/results.json").read_text())
scope148 = source_text("sections/D_individual.tex").partition(r"\label{app:franktypes}")[2]
meta148 = r148["splits"]["test"]
checks += 1
if (r148["valid_forecasts"], meta148["articles"], meta148["items"], meta148["votes"]) != (6175, 98, 490, 1470):
    errors.append("Exp148 coverage changed")
for label148, key148 in [("Mean squared error", "mse"), ("Spearman", "spearman"),
                          ("Pearson", "pearson"), ("Training constant", "constant")]:
    c148 = r148["calibrated"]["contrasts"][key148]
    lo148, hi148 = c148["skill_points_ci95"]
    jl148, jh148 = c148["joint_skill_points_ci95"]
    row148 = (f"{label148} & {r148['calibrated']['selectors'][key148]['test_nrps']:.6f} & "
              f"${c148['skill_points']:+.3f}$ & $[{lo148:+.3f},{hi148:+.3f}]$ & "
              f"{c148['p_holm']:.4f} & $[{jl148:+.3f},{jh148:+.3f}]$")
    checks += 1
    if row148 not in scope148:
        errors.append(f"Exp148 appendix mismatch: {row148}")
for k148 in ("mse", "spearman", "pearson", "constant"):
    v148 = r148["calibrated"]["contrasts"][k148]["skill_points"]
    check_in(f"${v148:+.3f}$~sp", f"Exp148 main {k148}", "sections/04b_stress_tests.tex")
checks += 1
if f"score selection & {r148['calibrated']['selectors']['nrps']['test_nrps']:.6f} &" not in scope148:
    errors.append("Exp148 reference risk is missing")


# Check the two new contrasts in their own subsection and in the main text.
folder149 = REPO / "experiments/149_wikipedia_aggression_ordinal_selection_start_30Dec2026"
r149 = json.loads((folder149 / "results.json").read_text())
pilot149 = json.loads((folder149 / "pilot.json").read_text())
scope149 = source_text("sections/D_individual.tex").partition(r"\label{app:aggression}")[2]
sel149 = r149["selection"]
checks += 1
if (r149["forecasts"], pilot149["n"], pilot149["positive"], r149["useful_advantage"]) != (19584, 1536, 4, False):
    errors.append("Exp149 coverage, pilot or primary decision changed")
for name149, label149, risk149 in [("MSE", "MSE", sel149["MSE"]["nrps"]),
                                    ("constant", "Constant", r149["constant"])]:
    contrast149 = r149["contrast"][name149]
    gain149 = 100 * (risk149 - sel149["nRPS"]["nrps"]) / r149["constant"]
    lo149, hi149 = contrast149["simultaneous"]
    row149 = (f"{label149} & {risk149:.6f} & ${gain149:+.3f}$ & "
              f"$[{lo149:+.3f},{hi149:+.3f}]$ & {contrast149['p_holm']:.4f}")
    checks += 1
    if row149 not in scope149 or abs(gain149 - contrast149["gain"]) > 1e-10:
        errors.append(f"Exp149 appendix mismatch: {row149}")
    check_in(f"${gain149:+.3f}$~sp", f"Exp149 main {name149}", "sections/04b_stress_tests.tex")
    check_in(f"${gain149:+.3f}$~sp", f"Exp149 status {name149}", "sections/A_appendix.tex")
a149, b149 = r149["contrast"]["MSE"]["simultaneous"]
check_in(f"$[{a149:+.3f},{b149:+.3f}]$~sp", "Exp149 simultaneous MSE interval", "sections/04b_stress_tests.tex")
test149 = r149["splits"]["test"]
check_in(f"{100*(1-r149['same']/20000):.0f}\\% of panels", "Exp149 disagreement", "sections/06_limits.tex")
diff149 = 100*(r149["models_test"][r149["models"][2]]["nrps"] -
               r149["models_test"][r149["models"][0]]["nrps"]) / r149["constant"]
for token149 in [f"by {diff149:.2f} skill points", f"observed {(b149-a149)/2:.3f} points",
                 f"projected half-width of {pilot149['projected_half_width'][str(pilot149['n'])]:.3f} points",
                 f"$\\nRPS$ & {sel149['nRPS']['nrps']:.6f} &",
                 f"{r149['paired_table'][0][2]:,} panels, and the reverse occurred on {r149['paired_table'][2][0]:,}",
                 f"{r149['same']:,} of 20,000", f"{r149['better']:,} panels", f"{r149['worse']:,}.",
                 f"{test149['grades'][3]:,} of {test149['votes']:,} test votes",
                 f"{r149['worker_overlap']['validation_test']:,} raters",
                 f"{r149['forecasts']:,} forecasts", f"{pilot149['pilot_s']:.3f} skill points",
                 f"{test149['votes']:,} votes from {test149['items']:,} comments",
                 *(f"{sel149[m]['nrps']:.6f}" for m in ("Pearson", "Spearman", "raw_nRPS", "raw_MSE")),
                 *(f"{r149['models_test'][r149['models'][i]]['nrps']:.6f}" for i in (0, 2))]:
    checks += 1
    if token149 not in scope149:
        errors.append(f"Exp149 missing scoped number: {token149}")

if checks != EXPECTED_CHECKS:
    errors.append(f"Check-count drift: executed {checks}, expected {EXPECTED_CHECKS}; missing artifacts or edited checks must be reviewed")

print(f"PDF pages={len(pages)}, Impact={impact_page}, AI_Disclosure={ai_page}, Checks={checks}, Expected={EXPECTED_CHECKS}, Errors={len(errors)}")
for e in errors:
    print("  ERROR:", e)
sys.exit(1 if errors else 0)
