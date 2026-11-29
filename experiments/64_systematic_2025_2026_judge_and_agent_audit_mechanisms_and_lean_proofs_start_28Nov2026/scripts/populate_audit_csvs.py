#!/usr/bin/env python3
"""Deterministically builds results/screening_log.csv and results/systematic_census.csv
for Experiment 64 from results/arxiv_raw_queries.json and primary-source full-text audits.

Strata (frozen in PROTOCOL.md):
  - Stratum A: Systematic 2025-2026 LLM-as-a-Judge arXiv corpus, screened sequentially until N = 40
  - Stratum B: Systematic 2024-10..2026-11 Agent-as-a-Judge arXiv corpus (deduped from A), until N = 20
  - Stratum C: Named Late-2026 Anchor & Trilogy Cohort (kept outside Stratum A/B denominators)
"""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
RESULTS.mkdir(parents=True, exist_ok=True)
RAW = json.loads((RESULTS / "arxiv_raw_queries.json").read_text())

# Sequential Stratum A decisions (index -> (include_bool, reason_if_excluded_or_note))
# Coding tuple when included:
#   (judge_kind, scale_encoding, read_depth, C, A, K, R, P_div, P_strict_human, Ps,
#    M1, M2, M3, M4, M5, M6, evidence_quote)
STRATUM_A_DECISIONS: dict[int, tuple] = {
    0: ("INCLUDE", ("llm_judge", "mixed", "full_text", 1, 1, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 1,
        "2611.33065 Sec 3/Table 3: Pearson r between BIASSCOPE factors and human-derived bias factors + agreement shift")),
    1: ("EXCLUDE", "no_human_judge_validation: fault injection against deterministic clinical AgentBench grader"),
    2: ("EXCLUDE", "no_human_judge_validation: GRPO reward-hacking loophole exposure vs synthetic eval accuracy"),
    3: ("INCLUDE", ("llm_judge", "binary_pairwise", "full_text", 0, 1, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 1,
        "2611.26881 Sec 3: directional label bias validated against two-annotator human consensus on 200 items via accuracy & agreement")),
    4: ("EXCLUDE", "no_human_reference: studies internal numerical scoring topology consistency/AUROC without human validation"),
    5: ("INCLUDE", ("critique_or_meta", "mixed", "full_text", 0, 1, 1, 0, 0, 0, 0, 1, 1, 0, 1, 1, 0,
        "2611.26073 Secs 4-5/Fig 8: mixed human-LLM Krippendorff's alpha on real datasets; Fleiss kappa and percent agreement are simulation alternatives; CIFAR-10H has gold-label accuracy")),
    6: ("INCLUDE", ("llm_judge", "ordinal_likert", "full_text", 1, 1, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 1,
        "2611.25588 Sec 4: SummEval and BiGGen-Bench use standard Kendall tau_b against human ratings + reversal agreement")),
    7: ("EXCLUDE", "no_judge_human_benchmark: closed-book QA RL policy memorization; human audit on 93% is appendix QA of grader"),
    8: ("INCLUDE", ("llm_judge", "ordinal_likert", "full_text", 1, 1, 1, 0, 0, 0, 0, 1, 1, 0, 1, 0, 1,
        "2611.24849 Abstract/Sec 4: ordinal Krippendorff's alpha, binary alpha after thresholding relevance at grade >= 1, and TREC NIST rank Kendall's tau 0.87-0.94")),
    9: ("EXCLUDE", "no_human_reference: inorganic synthesis experimental temperature/purity ground truth"),
    10: ("EXCLUDE", "no_human_reference: safety guardrail prompt optimization on attack/benign benchmarks"),
    11: ("INCLUDE", ("llm_judge", "binary_pairwise", "full_text", 0, 1, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0,
        "2611.19840 Table 1/Sec 3: calibrated speech/flavor judges checked against human rater (0.75) and blind human win rate 0.833")),
    12: ("INCLUDE", ("llm_judge", "binary_pairwise", "full_text", 0, 1, 1, 0, 0, 0, 0, 1, 1, 0, 0, 0, 1,
        "2611.14581 Secs 2.3/5, App B: a prompted LLM scores transcripts, with human reference labels and inter-annotator Cohen kappa. ICC 0.457-0.565 belongs to cited work on code quality.")),
    13: ("INCLUDE", ("llm_judge", "rubric_score", "full_text", 0, 1, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0,
        "2611.11030 Abstract/Sec 2: PET chemical extraction LLM-as-a-judge benchmarked against manual evaluation (85.7% agreement)")),
    14: ("EXCLUDE", "no_human_reference: synthetic copied news confirmation test"),
    15: ("INCLUDE", ("llm_judge", "rubric_score", "full_text", 0, 1, 1, 0, 0, 0, 0, 1, 1, 0, 0, 1, 0,
        "2611.07126 Sec 4: soft-prompt-tuned judges evaluated on FairBotBench human policy via Krippendorff's alpha & accuracy (CE used only for SFT token training)")),
    16: ("INCLUDE", ("llm_judge", "ordinal_likert", "full_text", 0, 1, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 1,
        "2611.07123 Abstract/Sec 4: PromptOps iterative judge optimization evaluated via human-alignment MAE and precision on FairBotBench")),
    17: ("INCLUDE", ("llm_judge", "ordinal_likert", "full_text", 1, 1, 0, 1, 0, 0, 0, 1, 1, 0, 0, 1, 1,
        "2611.05556 Secs 3-5/App C.1 Table 9: graded-response IRT judge aggregation evaluated with Spearman, Kendall and pairwise accuracy on WMT22")),
    18: ("INCLUDE", ("llm_judge", "mixed", "full_text", 1, 1, 1, 0, 0, 0, 0, 1, 1, 0, 1, 1, 1,
        "2611.04627 Abstract/Sec 4: counterspeech evaluation uses linear-weighted Cohen's kappa_l=0.19, Spearman rho=0.42 (pointwise), kappa=0.25 (pairwise)")),
    19: ("EXCLUDE", "no_human_labels: explicitly states 'We measure consistency only; no human labels are used'"),
    20: ("INCLUDE", ("llm_judge", "binary_pairwise", "full_text", 1, 1, 1, 0, 0, 0, 0, 1, 1, 1, 1, 0, 1,
        "2611.04090 Abstract/Sec 4: median Cohen's kappa=0.22 with human votes; Kendall tau_b (0.17-0.89) and Spearman rho for system rankings")),
    21: ("EXCLUDE", "no_judge_human_benchmark: checks spurious filename bias on Refine.ink submissions"),
    22: ("EXCLUDE", "no_human_reference: deterministic legal document currency record lookup"),
    23: ("INCLUDE", ("llm_judge", "binary_pairwise", "full_text", 1, 1, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 1,
        "2611.00505 Appendix E.7/Table 24: Jev 1.14 Brier 0.119 and ECE 0.019 pool pairwise items including MT-Bench human preferences and objective references. No human-only Brier estimate is shown.")),
    24: ("INCLUDE", ("llm_judge", "mixed", "full_text", 1, 1, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 1,
        "2611.00491 Secs 5.1/5.3: VoirDire evaluated on SummEval, HelpSteer2, Summarize from Feedback using MAE, Spearman rho, and binary accuracy")),
    25: ("INCLUDE", ("llm_judge", "ordinal_likert", "full_text", 1, 1, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1,
        "2611.00447 Sec 3-5: Streaming Quantile Matching reports marginal 1-Wasserstein (EMD), Spearman/Kendall, MAE and exact match (pooled, not item-level proper)")),
    26: ("INCLUDE", ("llm_judge", "rubric_score", "full_text", 0, 1, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 1,
        "2610.41149 Sec 4: evaluates counterfactual pairwise augmentation on Aegis 2.0/TruthfulQA via criterion-averaged pointwise macro-F1 (90.4)")),
    27: ("INCLUDE", ("llm_judge", "rubric_score", "full_text", 1, 1, 0, 0, 0, 0, 0, 1, 1, 0, 1, 0, 1,
        "2610.38402 Secs 2-4, Tables 2-4: pairwise difficulty accuracy and correlations with difficulty inferred from human exam performance. Rasch estimates reference item difficulty, not judge reliability. Reference differs from direct human difficulty judgments.")),
    28: ("INCLUDE", ("llm_judge", "mixed", "full_text", 1, 1, 1, 0, 0, 0, 0, 1, 1, 0, 1, 1, 1,
        "2610.38076 Sec 3: Prompt Lottery reports Overlap %, Average Pairwise Cohen's kappa, Fleiss kappa, Krippendorff's alpha, and human rank shifts")),
    29: ("INCLUDE", ("llm_judge", "mixed", "full_text", 1, 1, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 1,
        "2610.37868 Sec 4: Human-Residual Steering evaluates annotation-level ordinal RPS and nominal Brier plus JSD and aggregate-score agreement on 14 human sets")),
    30: ("EXCLUDE", "no_human_reference: traffic anomaly VQA benchmark with objective BERTScore/regex F1"),
    31: ("INCLUDE", ("llm_judge", "ordinal_likert", "full_text", 1, 0, 1, 0, 0, 0, 0, 1, 1, 0, 1, 0, 1,
        "2610.31172 Abstract/Sec 4: multilingual study evaluates SSA-MTE/SummEval/WMT-MQM via Spearman rho, Pearson r, and inter-judge Fleiss kappa")),
    32: ("EXCLUDE", "no_human_labels: Arena-Hard judge sensitivity across prompts without human validation"),
    33: ("EXCLUDE", "no_direct_human_eval: automated metamorphic test suite SANE (cites FaithBench Spearman rho only in background)"),
    34: ("INCLUDE", ("llm_judge", "ordinal_likert", "full_text", 1, 1, 1, 0, 0, 0, 0, 1, 1, 0, 1, 1, 1,
        "2610.28826 Abstract/Sec 3: clinical Jev vs LLM judges evaluated on 118 pediatric answers + HealthBench using Gwet's AC2, ICC(3,2), and agreement")),
    35: ("INCLUDE", ("llm_judge", "binary_pairwise", "full_text", 0, 1, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 1,
        "2610.24971 Sec 4: Shapley checklist attribution validated on SummEdits and RAGTruth human labels using balanced accuracy & precision/recall")),
    36: ("EXCLUDE", "no_human_validation_labels: evaluates inter-judge Krippendorff alpha and safety score vs hallucination Spearman without human gold"),
    37: ("EXCLUDE", "no_human_ground_truth: explicitly titled 'Without Ground Truth'; Spearman consistency across hosted judges only"),
    38: ("EXCLUDE", "no_human_reference: synthetic position/verbosity perturbation accuracy benchmark"),
    39: ("EXCLUDE", "no_human_judge_validation: mechanical Lean autoformalization verifier"),
    40: ("EXCLUDE", "no_judge_human_validation: safety alignment of Portuguese 1B model using custom judge"),
    41: ("INCLUDE", ("llm_judge", "ordinal_likert", "full_text", 0, 1, 0, 0, 0, 0, 0, 1, 1, 0, 0, 1, 1,
        "2611.09938 Abstract/Sec 3: DramaGrow audits judges across human-disagreement regimes using preference accuracy (85.1%) and constraint F1 (89.5%)")),
    42: ("INCLUDE", ("llm_judge", "rubric_score", "full_text", 0, 1, 1, 0, 0, 0, 0, 1, 1, 0, 0, 1, 1,
        "2610.19314 Sec 3: PersEvalBench evaluates 5 LLM judges against human annotations (83.5% agreement, weighted kappa=0.709, Cohen kappa=0.72)")),
    43: ("INCLUDE", ("llm_judge", "binary_pairwise", "full_text", 0, 1, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 1,
        "2610.18108 Sec 2/App D: CaLLM multicalibrates pairwise judges on human preference benchmarks and explicitly evaluates accuracy AND strictly proper log loss")),
    44: ("EXCLUDE", "no_human_reference: adversarial robustness benchmark of Jev/LLM safety classifiers"),
    45: ("EXCLUDE", "no_human_labels: explicitly states 'Agreement is measured against UltraFeedback GPT-4 scores, not human labels'"),
    46: ("EXCLUDE", "no_human_labels: synthetic adversarial score-hijacking defense evaluation"),
    47: ("INCLUDE", ("llm_judge", "binary_pairwise", "full_text", 1, 1, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 1,
        "2610.15938 Sec 3/Tables: evaluates source-exposure blind spots on human-annotated RAGTruth & LLM-AggreFact via F1, balanced accuracy, Spearman rho=0.646")),
    48: ("INCLUDE", ("llm_judge", "ordinal_likert", "full_text", 1, 0, 1, 0, 0, 0, 0, 1, 1, 0, 0, 0, 1,
        "2610.13303 Sec 4: label-free rubric repair evaluated on SummEval, HealthBench & USR via inter-judge Krippendorff's alpha and human Kendall's tau (-0.007)")),
    49: ("INCLUDE", ("llm_judge", "binary_pairwise", "full_text", 0, 1, 0, 1, 0, 0, 0, 1, 1, 0, 0, 0, 1,
        "2610.12083 Sec 3/App C: generalizability-theory variance study and accuracy against benchmark/human labels; Sec 5.1/Table 1 reports 82% position-swap flips on JudgeBench for Gemini-2.0-Flash with verdict-first JSON")),
    50: ("INCLUDE", ("llm_judge", "ordinal_likert", "full_text", 1, 1, 1, 0, 0, 0, 0, 1, 1, 0, 1, 0, 1,
        "2610.09554 Sec 4.4: biomedical Entity Alignment LLM judge validated against blinded human gold (102 pairs, kappa=0.902) via Spearman rho, Pearson r, MAE, accuracy")),
    51: ("EXCLUDE", "primarily_synthetic_perturbation_profile: evaluates JUDGEREVA synthetic error-perturbation accuracy profiles plus secondary benchmark table re-aggregation"),
    52: ("INCLUDE", ("llm_judge", "binary_pairwise", "full_text", 0, 1, 1, 0, 0, 0, 0, 1, 1, 0, 0, 0, 1,
        "2610.08923 Sec 4/App A.3: AdaGuard safety guardrail LLM judge validated via human annotations, Gwet's AC1 (0.862), accuracy, and F1")),
    53: ("INCLUDE", ("llm_judge", "ordinal_likert", "full_text", 1, 0, 1, 0, 0, 0, 0, 1, 1, 0, 1, 0, 1,
        "2610.08055 Abstract/Sec 3: counseling-quality LLM judges predict expert ratings across 3 German corpora measured by Spearman rho=0.533 and reference ICC")),
    54: ("INCLUDE", ("llm_judge", "ordinal_likert", "full_text", 1, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1,
        "2610.07109 Sec 4/App Table 28: JudgeMoE distributional pooling uses Spearman correlation with human labels as primary metric + scalar-normalized ECE + accuracy")),
    55: ("EXCLUDE", "no_human_validation: online verdict-reliability adaptation evaluated on synthetic/model-verified feedback without human study"),
    56: ("INCLUDE", ("llm_judge", "mixed", "full_text", 0, 1, 1, 0, 0, 0, 0, 1, 1, 0, 1, 1, 1,
        "2610.05094 Abstract/Sec 3: compares prompts/scales against human ground truth using Krippendorff's alpha (0.86, 0.68), accuracy, and human-level benchmarks")),
    57: ("INCLUDE", ("llm_judge", "ordinal_likert", "full_text", 1, 1, 1, 1, 0, 0, 0, 1, 1, 0, 1, 1, 1,
        "2610.02877 Sec 3-5: Cong et al. fit Many-Facet Rasch IRT model to 17 open judges on human SummEval + report Pearson/Spearman and within-panel chance-corrected agreement contributions (App A.2.2, Table 6)")),
    58: ("INCLUDE", ("llm_judge", "binary_pairwise", "full_text", 0, 1, 1, 0, 0, 0, 0, 1, 1, 0, 0, 1, 1,
        "2610.02622 Abstract/Sec 4: CuBEs evaluates human vs LLM annotator cultural agreement & pairwise win rates across 12 cultures")),
    59: ("INCLUDE", ("llm_judge", "ordinal_likert", "full_text", 1, 1, 1, 0, 0, 0, 0, 1, 1, 1, 1, 0, 1,
        "2610.02492 Abstract/Sec 3: O*NET-BENCH (45,796 worker ratings) shows 33 judge configs agree in Spearman rank order while biased on acceptance scale/macro-F1/ICC")),
    60: ("INCLUDE", ("llm_judge", "mixed", "full_text", 0, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 1, 1,
        "2610.14029 Sec 4: SCUR uses inter-judge cross-entropy as an uncertainty feature, evaluated on 5 human/objective benchmarks by AUROC & human-intervention accuracy")),
    61: ("INCLUDE", ("llm_judge", "binary_pairwise", "full_text", 0, 1, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 1,
        "2610.00406 Sec 5: adapts Ragas for Romanian and validates comparative LLM ranking by 90% pairwise agreement rate with human judgments")),
    62: ("EXCLUDE", "active_policy_learning_not_judge_eval: trains policy via active preference learning using biased LLM judge + held-out human CE policy regret"),
    63: ("INCLUDE", ("llm_judge", "binary_pairwise", "full_text", 0, 1, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 1,
        "2609.38792 Fig 1/Sec 4: trains criterion-selective LLM judges via self-distillation and evaluates on human preference RM-Bench accuracy")),
}

# Stratum B (Agent-as-a-Judge / agentic/multi-agent & agent-evaluation judge corpus, sorted submittedDate desc, deduped against Stratum A)
STRATUM_B_DECISIONS: dict[int, tuple] = {
    0: ("EXCLUDE", "theory_error_transport_only: derives asymptotic bias of trajectory-dependent judge error; no empirical new human judge audit"),
    1: ("EXCLUDE", "no_llm_judge: human-factors air traffic control agent transparency user study"),
    2: ("EXCLUDE", "no_human_judge_validation: 2611.22949 Sec 4 evaluates judges against GPT-6.1-Sol/Claude-Sonnet-5.5 reference judges and undocumented/synthetic labels"),
    3: ("EXCLUDE", "survey_or_position: 'A Survey on Agent-as-a-Judge' (no new empirical human benchmark validation)"),
    4: ("EXCLUDE", "no_human_reference: ALFWorld environment-milestone evaluation of JEV actor/judge without human validation"),
    5: ("EXCLUDE", "no_judge_validation: uses judge signals to synthesize SFT rollouts, no judge-vs-human validation study"),
    6: ("EXCLUDE", "duplicate_of_stratum_A: already coded as A[12] (2611.14581)"),
    7: ("INCLUDE", ("llm_judge", "rubric_score", "full_text", 0, 1, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 1,
        "2611.13254 Secs 3.3-4.2: single Claude annotator per trace; inferred fault origin within one step of human decisive-step label on 52/88 Who&When traces (59%; 66% in the algorithm-generated subgroup)")),
    8: ("INCLUDE", ("agent_judge", "binary_pairwise", "full_text", 0, 1, 1, 0, 0, 0, 0, 1, 1, 0, 0, 0, 1,
        "2611.05662 App P, Table 10: the meta-judge ensemble classifies flip mechanisms against the human majority on 97 examples (74.2% agreement, kappa 0.53); the reported Pearson r relates judge turns to flips, not human ratings")),
    9: ("EXCLUDE", "no_human_reference: formal input-assurance checkers on packet rendering"),
    10: ("EXCLUDE", "no_human_reference: biomedical execution-verified fast controller"),
    11: ("EXCLUDE", "no_judge_validation: privacy enforcement in synthetic MAPLE-Bench"),
    12: ("INCLUDE", ("agent_judge", "binary_pairwise", "full_text", 0, 1, 0, 0, 0, 0, 0, 1, 1, 0, 0, 1, 0,
        "2610.29609 Sec 4: GUI-agent completion trace auditor evaluated against dual human annotators c*, y* using precision, recall, and F1 (0.77-0.81)")),
    13: ("EXCLUDE", "no_human_judge_validation: 2610.26828 Table 6 compares synthesized verifier against agent-as-a-judge model majority (95% inter-judge agreement), not human ratings"),
    14: ("EXCLUDE", "no_human_reference: synthetic agent passive-monitoring privacy leakage bounds"),
    15: ("EXCLUDE", "infrastructure_only: AuditKIT unified software spine without empirical human-judge validation table"),
    16: ("EXCLUDE", "no_human_reference: compaction summary agent evaluation on OfficeBench execution pass3/accuracy"),
    17: ("EXCLUDE", "no_human_reference: already seen as A[39] (2610.20573 mechanical Lean verification)"),
    18: ("EXCLUDE", "no_human_reference: USACO-Judge execution-verified competitive programming verdicts"),
    19: ("EXCLUDE", "no_human_judge_validation: label-free KL distillation for MCQ benchmarks"),
    20: ("EXCLUDE", "no_human_reference: KnowForge RAG QA accuracy/F1 vs answer keys"),
    21: ("EXCLUDE", "no_human_reference: SWEeper-Bench interactive software bug recall"),
    22: ("INCLUDE", ("agent_judge", "binary_pairwise", "full_text", 0, 1, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 1,
        "2610.11050 Sec 3.4: AgentHorizon evaluates agentic judges on OSWorld/human-verified computer-use trajectories via balanced accuracy (80.9%) & precision")),
    23: ("EXCLUDE", "no_human_reference: LongMemEval personal memory retrieval recall"),
    24: ("EXCLUDE", "no_human_reference: Bermudan stopping Monte-Carlo duality bounds"),
    25: ("EXCLUDE", "no_human_reference: MAS security deterministic rules + validator panels"),
    26: ("EXCLUDE", "no_human_reference: stopping decision retrieval benchmark with F1 >= 0.6 oracle"),
    27: ("EXCLUDE", "deterministic_string_grader: 2610.04832 Sec 3.2 directive compliance 'is a literal string test' (kappa=0.70/acc=0.76 is a separate Markdown content classifier)"),
    28: ("EXCLUDE", "no_human_anchors: 2609.39958 Sec 2 explicitly states 'Our retrospective study measures repeated scores during presentation development, without human anchors'"),
    29: ("EXCLUDE", "no_human_judge_benchmark: JEV vs generative trace security classifiers evaluated by positive-class F1 on security datasets"),
    30: ("INCLUDE", ("llm_judge", "binary_pairwise", "full_text", 1, 1, 1, 0, 0, 0, 0, 1, 1, 1, 1, 0, 1,
        "2609.34198 Sec 4-5: evaluates SWE-bench, tau-bench, and 1,106 expert-labeled AgentRewardBench trajectories via Kendall tau (0.71-0.79), Spearman (+0.944), Cohen's kappa (0.667-0.795)")),
    31: ("EXCLUDE", "no_human_reference: test-time trajectory judge optimization evaluated on execution-derived benchmark MAE"),
    32: ("INCLUDE", ("agent_judge", "rubric_score", "full_text", 0, 1, 0, 0, 0, 0, 0, 1, 1, 0, 1, 0, 1,
        "2609.33955 Sec 4/Table 2: system precision/recall against audited human labels; alpha is discussed as a reliability diagnostic, without a reported alpha estimate.")),
    33: ("EXCLUDE", "no_human_reference: open-weight safety judgment vs action internal-probe study"),
    34: ("EXCLUDE", "no_human_reference: multi-agent code judge measured against test-suite accuracy without human ratings"),
    35: ("EXCLUDE", "no_human_reference: closed-loop red teaming framework"),
    36: ("EXCLUDE", "no_human_reference: financial factor mining anytime statistical referee"),
    37: ("EXCLUDE", "no_human_reference: memory-poisoning defense benign utility/accuracy overhead"),
    38: ("INCLUDE", ("llm_judge", "ordinal_likert", "full_text", 1, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 1,
        "2609.13422 Sec 3.3/Table 1: on 22 draft-condition pairs the overall score has Pearson 0.717, Spearman 0.513, MAE 1.85, and bias +1.85 against a patent attorney.")),
    39: ("INCLUDE", ("llm_judge", "ordinal_likert", "full_text", 1, 1, 1, 0, 0, 0, 0, 1, 1, 0, 1, 1, 1,
        "2609.12191 Sec 4.1/4.3: panel alpha 0.79 (150 transcripts x 3 humans); Opus/GPT-5.5 satisfaction versus humans Spearman 0.846/0.827; test-retest ICC 0.87 and rank stability 0.92 describe judge reruns.")),
    40: ("EXCLUDE", "no_human_judge_validation: conformal consensus intervals over judge scores without human rating distribution validation"),
    41: ("EXCLUDE", "no_human_reference: federated graph safety training on MAS communication graphs"),
    42: ("EXCLUDE", "position_and_synthetic_guardrails: argues judges need deterministic guardrails on synthetic mutation cases"),
    43: ("EXCLUDE", "no_human_judge_validation: multi-agent debate T2I safety jailbreak attack"),
    44: ("INCLUDE", ("agent_judge", "ordinal_likert", "full_text", 0, 1, 0, 0, 0, 0, 0, 1, 1, 0, 0, 1, 1,
        "2609.00646 Sec 4.3: DramaChain Bench compares multi-agent drama judge against human annotators (22 models) using bias, MAE & Score Acc")),
    45: ("INCLUDE", ("agent_judge", "ordinal_likert", "full_text", 1, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 1,
        "2608.30373 Abstract/Sec 4: 'measuring human alignment, we use RMSE and Spearman correlation' for Multi-Agent Debate vs single judge")),
    46: ("EXCLUDE", "no_human_reference: deterministic injected-fault benchmark explicitly avoiding human labels ('We avoid this by construction')"),
    47: ("INCLUDE", ("agent_judge", "rubric_score", "full_text", 1, 1, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 1,
        "2608.26623 App G Tables 12-13: 92.7% human-programmatic agreement over 480 metric verdicts, and a separate comparison of LLM judges against human verdicts on 120 records; ranking correlations on programmatic scores.")),
    48: ("EXCLUDE", "no_human_judge_validation: multi-agent candidate supply/selection evaluated on MMLU/medical QA answer accuracy"),
    49: ("INCLUDE", ("llm_judge", "mixed", "full_text", 1, 0, 0, 0, 0, 0, 0, 1, 1, 0, 1, 1, 1,
        "2608.24314 Tables II-III/VII: compares aggregate GPT-4.1/GPT-5 and human metric profiles by ratios and Pearson/Spearman correlations. Weighted kappa 0.17-0.86 comes from prior work.")),
    50: ("INCLUDE", ("agent_judge", "leaderboard", "full_text", 1, 1, 0, 0, 0, 0, 0, 1, 1, 1, 0, 0, 1,
        "2608.22432 Abstract/Sec 4: 'external human-anchor agreement with the public gold preferences rises from 68.7% to 76.6%' alongside pairwise Kendall tau")),
    51: ("INCLUDE", ("agent_judge", "rubric_score", "full_text", 0, 1, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 1,
        "2608.20432 Table 1: proportion of 218 matched proof revisions for which the tool-grounded judge favors the Mathlib-accepted version, a human-review proxy.")),
    52: ("INCLUDE", ("agent_judge", "rubric_score", "full_text", 0, 1, 1, 0, 0, 0, 0, 1, 1, 0, 1, 1, 1,
        "2608.14905 Table 2: 'Agreement with human expert annotation on the 50 validation trajectories' reaches Cohen's kappa=0.75/0.83 vs single LLM 0.53/0.62 + accuracy")),
    53: ("INCLUDE", ("agent_judge", "binary_pairwise", "full_text", 1, 1, 0, 0, 0, 0, 0, 1, 1, 1, 0, 0, 1,
        "2608.11434 Abstract/Sec 3: MobileJudgeBench (931 human-annotated trajectories, 88.4% agreement) validates via Spearman rank fidelity rho_s, MAE, accuracy, precision/recall")),
    54: ("EXCLUDE", "no_human_judge_validation: ECAT code migration discriminator evaluated against compilation/test execution only"),
    55: ("EXCLUDE", "no_judge_validation: CAP browser-agent benchmark without LLM/agent judge evaluation study"),
    56: ("EXCLUDE", "no_human_judge_validation: 2608.05573 SkillTV-Bench uses execution verification artifacts with zero human judge validation ratings"),
    57: ("EXCLUDE", "no_human_judge_validation: 2608.04463 studies peer-context sensitivity on synthetic/multi-agent tasks without new human rating validation"),
    58: ("EXCLUDE", "no_human_judge_validation: CompanionBench simulator fidelity validated via de-identified chats rather than judge-vs-human validation metrics"),
    59: ("INCLUDE", ("agent_judge", "ordinal_likert", "full_text", 0, 1, 1, 0, 0, 0, 0, 1, 1, 0, 1, 0, 1,
        "2608.00785 Sec 5.3/6.1: HIERA 4-agent judge on ESCI/WANDS/Home Depot human labels; 'All results include accuracy, F1-score, and Cohen's kappa metrics'")),
    60: ("EXCLUDE", "survey_or_position: position paper on validation of financial LLM systems with no empirical judge audit"),
    61: ("EXCLUDE", "no_human_judge_validation: theoretical/synthetic analysis of verification-status laundering in safety monitors"),
    62: ("EXCLUDE", "no_human_judge_validation: silent failures in multimodal agentic search evaluated by programmatic answer keys"),
    63: ("EXCLUDE", "no_judge_validation: FinanceComplexQA agent reasoning benchmark without judge validation study"),
    64: ("INCLUDE", ("agent_judge", "ordinal_likert", "full_text", 1, 1, 1, 0, 0, 0, 0, 1, 1, 0, 0, 1, 1,
        "2607.18529 Sec 3.4: evaluates EduPanel with MAE, Pearson correlation, Krippendorff alpha and within-one agreement against expert references.")),
    65: ("EXCLUDE", "formal_prover_not_llm_judge: Ada/SPARK GNATprove formal verification loop ('the prover is the judge')"),
    66: ("INCLUDE", ("llm_judge", "ordinal_likert", "full_text", 1, 1, 1, 0, 0, 0, 0, 1, 1, 0, 1, 1, 1,
        "2607.07985 Abstract/Sec 3: 'validated against three calibrated human raters on 209 stereo sessions... LALM-human Spearman rho... ordinal Krippendorff alpha'")),
    67: ("EXCLUDE", "no_human_judge_validation: corrupted-reward simulation of skill retirement in self-evolving agents"),
    68: ("EXCLUDE", "no_llm_judge: computational adaptive uncertainty regulation study without LLM judge validation"),
    69: ("INCLUDE", ("llm_judge", "ordinal_likert", "full_text", 0, 1, 1, 0, 0, 0, 0, 1, 1, 0, 1, 0, 1,
        "2606.30887 Fig 1/Sec 4: the single TheraJudge evaluator produces the ratings compared with clinicians (ICC 0.87-0.95); TheraAgent is the separate multi-agent response refinement system.")),
}

# Stratum C: Named Late-2026 Anchor & Trilogy Cohort (kept OUTSIDE Stratum A/B denominators)
# Note: auto_arena=2405.20267, dr_arena=2601.10504, prophet_arena=2510.17638, prompt_lottery=2610.38076, drozdov=2610.00609, will_judge_flip=2610.07115
STRATUM_C_SPECS = [
    ("2211.02570", "The 'Problem' of Human Label Variation: On Ground Truth in Data, Modeling and Evaluation", "2022", "2022-11-04", "critique_or_meta", "mixed", "full_text",
     1, 1, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 0,
     "2211.02570 (EMNLP 2022): predates modern LLM-as-a-Judge; surveys soft-label CE/JSD alongside Uma et al. entropy correlation (Pearson r); does not establish proper scoring against LLM judges"),
    ("2410.03775", "Beyond correlation: The Impact of Human Uncertainty in Measuring the Effectiveness of Automatic Evaluation and LLM-as-a-Judge", "2025", "2024-10-03", "critique_or_meta", "mixed", "full_text",
     1, 1, 1, 0, 1, 0, 0, 0, 1, 0, 1, 1, 1,
     "2410.03775 (ICLR 2025): critiques unstratified rho/alpha/kappa & proposes binned JS_b (pooled bin distribution, not item-level proper score) while still recommending kappa/alpha when stratified"),
    ("2510.00263", "Judging with Confidence: Calibrating Autoraters to Preference Distributions", "2026", "2025-09-30", "critique_or_meta", "binary_pairwise", "full_text",
     0, 1, 1, 0, 1, 1, 0, 0, 1, 0, 0, 0, 1,
     "2510.00263 (Findings EMNLP 2026): trains binary pairwise autoraters with Brier/log rewards; PandaLM OOD uses hard majority agreement/F1, App D.5 reports alpha 0.6675 and JSD 0.0816 for the proxy versus humans, and Table 9 human vote MSE 0.1029 for RL-Brier; ordinal evaluation left to future work in Limitations"),
    ("2610.37868", "Human-Residual Steering: Aligning Frozen LLM Judges with Human Judgment Distributions", "2026", "2026-10-27", "llm_judge", "mixed", "full_text",
     1, 1, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 1,
     "2610.37868 (Oct 2026): trains steering with annotation-level ordinal RPS and nominal CE to a smoothed human histogram and evaluates JSD, annotation-level RPS/Brier, and Spearman across 14 sets"),
    ("2606.00093", "Agreement Metrics for LLM-as-Judge Evaluation: What to Report and Why", "2026", "2026-05-25", "critique_or_meta", "mixed", "full_text",
     1, 1, 1, 0, 0, 0, 0, 1, 1, 0, 1, 1, 1,
     "2606.00093 (Rao & Callison-Burch, May 2026): v2 scans 24 papers descriptively (11 graded/continuous, 7 pairwise, 3 binary, 2 ensembles, 1 mixed); binary r=rho=tau_b=phi=MCC and accuracy 0.551-0.899 under protocol changes. Tables 1-3 do not test proper-score adoption"),
    ("2410.10934", "Agent-as-a-Judge: Evaluate Agents with Agents", "2025", "2024-10-14", "agent_judge", "binary_pairwise", "full_text",
     0, 1, 0, 0, 0, 0, 0, 1, 1, 0, 0, 1, 1,
     "2410.10934 (Zhuge et al., DevAI 55 tasks / 365 requirements): validates Agent-as-a-Judge purely by hard alignment rate (Table 3: 86.61%-92.07% gray-box and 83.88%-90.44% black-box, across three systems)"),
    ("2405.20267", "Auto-Arena: Automating LLM Evaluations with Agent Peer Battles and Committee Discussions", "2025", "2024-05-30", "agent_judge", "leaderboard", "full_text",
     1, 0, 0, 0, 0, 0, 0, 1, 1, 1, 0, 0, 1,
     "2405.20267 (ACL 2025, not ACL 2026): validates 15-LLM agent committee leaderboard via 92.14% Spearman correlation with LMSYS human preferences"),
    ("2601.10504", "DR-Arena: an Automated Evaluation Framework for Deep Research Agents", "2026", "2026-01-15", "agent_judge", "leaderboard", "full_text",
     1, 1, 1, 0, 0, 0, 0, 1, 1, 1, 1, 0, 1,
     "2601.10504 (ACL 2026 oral): validates 6-DR-agent arena via LMSYS Search Arena Spearman rho=0.94, Pearson r=0.74 (Table 4), plus % agreement and inter-judge Cohen's kappa (Table 7)"),
    ("2506.22316", "Evaluating Scoring Bias in LLM-as-a-Judge", "2026", "2025-06-27", "llm_judge", "ordinal_likert", "full_text",
     1, 1, 0, 0, 0, 0, 0, 1, 1, 0, 1, 0, 1,
     "2506.22316 (DASFAA 2026): uses GPT-4.1 golden scores. Table 2: Spearman rho 0.6048/0.6401 leads BiGGen/FLASK; Pearson r 0.6360/0.6823 leads only BiGGen (GPT-4 FLASK r 0.6862)"),
    ("2608.29517", "LLM Judges as Raters: A Pre-Registered Audit of Severity, Halo, Reliability, and Version Instability in LLM Essay Scoring on Public Corpora", "2026", "2026-08-30", "llm_judge", "ordinal_likert", "full_text",
     1, 1, 1, 1, 0, 0, 0, 1, 1, 0, 1, 1, 1,
     "2608.29517 (Sunkavalli, Aug 2026): audits essay LLM judges via many-facet Rasch measurement, generalizability theory, Pearson r and quadratic-weighted kappa"),
    ("2610.02877", "Evaluating LLM-as-a-Judge Beyond Score Alignment: A Psychometric Analysis of Residual Judging Difficulty", "2026", "2026-10-02", "llm_judge", "ordinal_likert", "full_text",
     1, 1, 1, 1, 0, 0, 0, 1, 1, 0, 1, 1, 1,
     "2610.02877 (Cong et al., Findings of IJCNLP-AACL 2026): fits Many-Facet Rasch IRT on 17 open judges evaluating residual difficulty alignment with humans using Pearson/Spearman; App A.2.2/Table 6 analyzes local chance-corrected within-panel agreement contributions"),
    ("2611.26073", "AltRA-Test: An Alternative Annotator Test for LLM Judges Without Shared Annotators", "2026", "2026-11-19", "critique_or_meta", "mixed", "full_text",
     0, 1, 1, 0, 0, 0, 0, 1, 1, 0, 1, 1, 0,
     "2611.26073 (Omar et al., Nov 2026): statistical LLM replacement test comparing mixed human-LLM Krippendorff's alpha R_m vs all-human R_h across 18 judges/multimodal tasks"),
    ("2610.38076", "Prompt Lottery in LLM-as-a-Judge: Measuring and Mitigating Sensitivity to Syntactic Rephrasing", "2026", "2026-10-27", "llm_judge", "mixed", "full_text",
     1, 1, 1, 0, 0, 0, 0, 1, 1, 0, 1, 1, 1,
     "2610.38076 (Subasic et al., Oct 2026): evaluates paraphrastic judge instability via Overlap %, pairwise Cohen's kappa, Fleiss' kappa, and Krippendorff's alpha"),
    ("2611.25146", "EverydayBench: Evaluating Satisfactory Completion of Live User-Facing Digital Work", "2026", "2026-11-18", "agent_judge", "rubric_score", "full_text",
     0, 1, 1, 0, 0, 0, 0, 1, 1, 0, 0, 1, 0,
     "2611.25146 (Huang et al., Nov 2026): validates agent grounding & 1/3/5 rubric judges via linearly weighted Cohen's kappa (0.709 vs HH 0.810; 0.628 vs HH 0.642); 92% human agreement on failure-mode labels (App F.3); 87.4% is pairwise ordering stability over time"),
    ("2610.19992", "SoK: Grading Open-Text Legal Answers, from Law School Exams to Trustworthy Rubric Judges", "2026", "2026-10-14", "critique_or_meta", "rubric_score", "full_text",
     1, 1, 1, 0, 0, 0, 0, 1, 1, 0, 1, 1, 1,
     "2610.19992 (Nagl, Oct 2026): documents legal rubric judges & flags non-like-for-like majority vs human-human kappa in Drozdov et al. 2026 (2610.00609: kappa 0.708-0.726 vs HH 0.644)"),
    ("2510.17638", "LLM-as-a-Prophet: Understanding Predictive Intelligence with Prophet Arena", "2026", "2025-10-20", "critique_or_meta", "mixed", "full_text",
     0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
     "2510.17638 (Yang et al., ICLR 2026 Prophet Arena): Secs 3.1.1-3.1.3: Brier score on binary markets averaged within then across events, expected calibration error and market return. Reference is the realized event, not a human rating"),
]


# Decisions are keyed by rank within these specific downloaded versions. A later
# live query can shift ranks, even for an identical search expression.
SCREENED_VERSIONS_SHA256 = {
    "stratum_a": "d5d02c140a5e353ea777b05849cddae443faf802b2effe31089d757f7f470169",
    "stratum_b": "fbe898a08733ceec256a9a97cd4b4776fef8459bd326c1ac1890e259ff0331aa",
}


def check_screened_versions(raw: dict) -> None:
    for stratum, decisions in (("stratum_a", STRATUM_A_DECISIONS), ("stratum_b", STRATUM_B_DECISIONS)):
        entries = raw["queries"][stratum]["entries"]
        if set(decisions) != set(range(len(decisions))):
            raise ValueError(f"Non-contiguous screening ranks in {stratum}")
        ids = "\n".join(e["arxiv_id_ver"] for e in entries[:len(decisions)])
        if hashlib.sha256(ids.encode()).hexdigest() != SCREENED_VERSIONS_SHA256[stratum]:
            raise ValueError(f"{stratum} receipt differs from the screened paper versions/order")


def main() -> int:
    check_screened_versions(RAW)
    a_entries = {i: e for i, e in enumerate(RAW["queries"]["stratum_a"]["entries"])}
    b_entries = {i: e for i, e in enumerate(RAW["queries"]["stratum_b"]["entries"])}

    # Build lookup for named IDs + named searches for Stratum C titles
    c_meta = {}
    for e in RAW["queries"]["named_ids"]["entries"]:
        c_meta[e["arxiv_id"]] = e
    for v in RAW["queries"]["named_searches"].values():
        for e in v["entries"]:
            c_meta[e["arxiv_id"]] = e

    screening_rows = []
    census_rows = []

    a_count = 0
    for idx in sorted(STRATUM_A_DECISIONS):
        e = a_entries[idx]
        dec, payload = STRATUM_A_DECISIONS[idx]
        if dec == "INCLUDE":
            a_count += 1
            screening_rows.append({
                "stratum": "A_LLM_JUDGE",
                "api_rank": idx,
                "arxiv_id": e["arxiv_id"],
                "published_date": e["published"],
                "title": e["title"],
                "decision": "INCLUDED",
                "reason_or_note": f"Included (#A{a_count:02d})",
            })
            (jk, enc, rd, c_f, a_f, k_f, r_f, pdiv_f, pstr_f, ps_f, m1, m2, m3, m4, m5, m6, quote) = payload
            census_rows.append({
                "stratum": "A_LLM_JUDGE",
                "arxiv_id": e["arxiv_id"],
                "title": e["title"],
                "year": e["published"][:4],
                "published_date": e["published"],
                "judge_kind": jk,
                "scale_encoding": enc,
                "read_depth": rd,
                "C": c_f, "A": a_f, "K": k_f, "R": r_f,
                "P_div": pdiv_f, "P_strict_human": pstr_f, "Ps": ps_f,
                "M1_point_estimate_output": m1,
                "M2_sparse_human_labels": m2,
                "M3_system_level_elo": m3,
                "M4_algebraic_redundancy": m4,
                "M5_human_interchangeability_framing": m5,
                "M6_legacy_baseline_reuse": m6,
                "evidence_quote": quote,
            })
        else:
            screening_rows.append({
                "stratum": "A_LLM_JUDGE",
                "api_rank": idx,
                "arxiv_id": e["arxiv_id"],
                "published_date": e["published"],
                "title": e["title"],
                "decision": "EXCLUDED",
                "reason_or_note": payload,
            })

    b_count = 0
    for idx in sorted(STRATUM_B_DECISIONS):
        e = b_entries[idx]
        dec, payload = STRATUM_B_DECISIONS[idx]
        if dec == "INCLUDE":
            b_count += 1
            screening_rows.append({
                "stratum": "B_AGENT_JUDGE",
                "api_rank": idx,
                "arxiv_id": e["arxiv_id"],
                "published_date": e["published"],
                "title": e["title"],
                "decision": "INCLUDED",
                "reason_or_note": f"Included (#B{b_count:02d})",
            })
            (jk, enc, rd, c_f, a_f, k_f, r_f, pdiv_f, pstr_f, ps_f, m1, m2, m3, m4, m5, m6, quote) = payload
            census_rows.append({
                "stratum": "B_AGENT_JUDGE",
                "arxiv_id": e["arxiv_id"],
                "title": e["title"],
                "year": e["published"][:4],
                "published_date": e["published"],
                "judge_kind": jk,
                "scale_encoding": enc,
                "read_depth": rd,
                "C": c_f, "A": a_f, "K": k_f, "R": r_f,
                "P_div": pdiv_f, "P_strict_human": pstr_f, "Ps": ps_f,
                "M1_point_estimate_output": m1,
                "M2_sparse_human_labels": m2,
                "M3_system_level_elo": m3,
                "M4_algebraic_redundancy": m4,
                "M5_human_interchangeability_framing": m5,
                "M6_legacy_baseline_reuse": m6,
                "evidence_quote": quote,
            })
        else:
            screening_rows.append({
                "stratum": "B_AGENT_JUDGE",
                "api_rank": idx,
                "arxiv_id": e["arxiv_id"],
                "published_date": e["published"],
                "title": e["title"],
                "decision": "EXCLUDED",
                "reason_or_note": payload,
            })

    for spec in STRATUM_C_SPECS:
        (aid, title_fallback, yr, pdate, jk, enc, rd, c_f, a_f, k_f, r_f, pdiv_f, pstr_f, ps_f,
         m1, m2, m3, m4, m5, m6, quote) = spec
        meta = c_meta.get(aid, {})
        census_rows.append({
            "stratum": "C_ANCHOR_TRILOGY",
            "arxiv_id": aid,
            "title": meta.get("title", title_fallback),
            "year": yr,
            "published_date": meta.get("published", pdate),
            "judge_kind": jk,
            "scale_encoding": enc,
            "read_depth": rd,
            "C": c_f, "A": a_f, "K": k_f, "R": r_f,
            "P_div": pdiv_f, "P_strict_human": pstr_f, "Ps": ps_f,
            "M1_point_estimate_output": m1,
            "M2_sparse_human_labels": m2,
            "M3_system_level_elo": m3,
            "M4_algebraic_redundancy": m4,
            "M5_human_interchangeability_framing": m5,
            "M6_legacy_baseline_reuse": m6,
            "evidence_quote": quote,
        })

    assert a_count == 40, f"Expected 40 in Stratum A, got {a_count}"
    assert b_count == 20, f"Expected 20 in Stratum B, got {b_count}"

    with (RESULTS / "screening_log.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(screening_rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(screening_rows)

    with (RESULTS / "systematic_census.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(census_rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(census_rows)

    print(f"Wrote screening_log.csv ({len(screening_rows)} screened) and systematic_census.csv (A={a_count}, B={b_count}, C={len(STRATUM_C_SPECS)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
