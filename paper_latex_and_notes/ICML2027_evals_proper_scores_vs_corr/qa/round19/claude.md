**Model/effort:** Claude Fable 5.1 (claude-fable-5-1), reasoning effort max, one reviewer, one pass, read-only on the snapshot at 8f32ddd (no `.git` present, so commit claims were not verifiable).

**What I verified before judging.** The paper's own check script passed when run read-only from outside the tree (`scripts/verify_numbers.py`: 688/688 checks, 0 errors, main body ends page 8, Impact Statement page 9). Anonymity grep over tex, bib and PDF text is clean. All eleven Lean files cited by the [L] tags exist, pin `leanprover/lean4:v4.36.0`, and their saved reports list only `propext`, `Classical.choice`, `Quot.sound` with `problems: []`. I re-derived every exact-rational witness in exact arithmetic: skill −9/11 (risk 9/20 vs 99/400), Brier skill −3/5, raw excess 3/320 and 7/128, cutpoint-affine 1/52, simplex-constrained 77/3952 attained at the stated a and b, 2307/320000, floor 29/640, and the Exp 90 toy values 1/100, 91/1600, 533/6400; a 200k random search over simplex-valid maps found nothing below 77/3952. Preregistration file hashes in `REGISTRATION.json` match the frozen files for Exp 109 (14/14), 113 (5/5), 114 (6/6), 117 (7/7), and the PROTOCOL hashes match for Exps 99 and 100. The Exp 94 analysis code (`experiments/94_confirmatory_h4_four_unused_rating_sets_open_weight_judges_snap_start_13Dec2026/scripts/run_exp94.py`) splits distinct items into validation and test halves with no overlap, takes the base rate from the validation half, and implements the stated p floor and Holm rule. No fabricated or unreproducible number was found. The problems below are problems of inference and framing, not of arithmetic.

## Findings

**Blocker:** none.

**Major 1. The meta-analysis treats dependent cells as independent studies.** The 16 "sets" come from two judge pools: 9 cells share one 5-judge frontier pool and 7 cells share one 7-judge open-weight pool (`experiments/101_lodo_and_random_effects_meta_analysis_sixteen_sets_start_20Dec2026/scripts/run_exp101.py`, `load_all_16`). The effects are driven by the same judges: in Exp 93's `results/part1_cells.csv`, DeepSeek, GLM, GPT and Kimi are each below the base rate on the same three sets while Claude Opus 5.5 is above on all nine. The DerSimonian–Laird (DL) and Hartung–Knapp–Sidik–Jonkman (HKSJ) intervals assume independent effects; the family clustering of 12 or 17 families handles the corpus but not the pool. The 25-set sensitivity adds the same corpora twice (FRANK, Arena, HelpSteer2, CodeSpec) and two post hoc CodeSpec rows. With I² of 95–96% and prediction intervals spanning zero ([−7.55, 29.29] vs Spearman, [−5.04, 19.16] vs Pearson, `sections/04b_stress_tests.tex` line 9), the abstract's "+10.87 (95% CI [1.84, 19.89])" (`main.tex` line 73) is not a transportable effect. Fix: use the pool or pool × family as the unit, or crossed random effects, and put the prediction interval in the abstract.

**Major 2. Most confirmations come from pools where no judge is deployable, and the paper's reversal ledger is selective.** Four of the six CONFIRMED tests sit in pools where every judge trails the constant base-rate forecast: Exp 99 (uniform 0.234 vs best judge 0.280), Exp 100 (0.094 vs 0.105), Exp 109 (0.2500 vs 0.2540), and Exp 94's Humicroedit (skill −65 to −199 sp; 15 of 28 Exp 94 cells have a skill CI entirely below zero). Exp 99's own `results.md` line 25 says the verdict "must travel with" the qualifier that the proper score "picks the least harmful forecaster, not a judge that tracks human votes" (Spearman −0.018); Table 1 (`generated/tab_prereg.tex`) and the abstract carry no such qualifier. Declared secondaries reverse with Holm significance in those same pools: Exp 99 TVD −9.16 (p_Holm 0.004), Exp 98 MT-Bench TVD −4.10 (p_Holm 0.012), Exp 109 AUC −5.80 and Spearman −11.65 (p 0.002), Exp 113A pass-rate MAE −1.37 (p 0.032). Yet `04b_stress_tests.tex` line 41 bolds "0/40 Holm reversals", which refers only to Exp 102 on Exp 94's four sets. In deployable pools the as-is gain is +2.8 to +7.1 sp (Exps 112, 113A), about zero in Exps 114 and 117, and recalibration removes 82.5–88.4% of the HelpSteer2 gap (Exp 113B: +1.25 [+0.05, +2.57] / +0.55 [−0.27, +1.49]). Fix: split the headline by "any judge above base rate", add that column and a full secondary-reversal column to Table 1, and delete the "0/40" claim or scope it.

**Major 3. Exp 116's "13/13 (100%)" and "prospective error 0.05 sp" are split-half agreement, not predictive validation.** The validation-only out-of-fold (OOF) gain and the test gain estimate the same population quantity for the same judges on the same dataset, averaged over 400 splits, so pool-level r≈0.99 is close to guaranteed (`experiments/116_prospective_validation_only_pool_diagnostic_and_lodfo_prediction_start_22Dec2026/RESULTS.md`). The number a practitioner faces is the single-split flag rate, which is 55.8–60.3% on pools with true gains of +4 to +7 sp (DynaSent R1, FRANK frontier, Humicroedit+Codex), i.e., roughly 40% false negatives. The intro, limitations and Section 4b use the 13/13, 7/7 and 8/8 counts as evidence that the phase diagram is not post hoc. Fix: report single-split sensitivity and specificity at the +1 sp threshold as the headline of Exp 116.

**Minor 1.** Intro line 3 describes "a systematic arXiv sample of 60 ... papers from 2025–2026", but `experiments/64_systematic_2025_2026_judge_and_agent_audit_mechanisms_and_lean_proofs_start_28Nov2026/results/systematic_census.csv` shows Stratum A spans 2026-09-30 to 2026-11-24 and Stratum B 2026-06-29 to 2026-11-09, single coder, with all four registered hypotheses `NOT_TESTED_AS_REGISTERED` (Appendix A line 17). The 37/40 and 20/20 counts reproduce; say "posted June–November 2026" and drop "systematic".

**Minor 2.** Exp 109's two recalibrated primary rows rest on a saturated calibrator: 50.46% (176,593/350,000) of logit-intercept fits hit the ±10 clip (`109_.../RESULTS.md` line 32). Flag or recompute those rows.

**Minor 3.** Exp 114's preregistered verdict used 4 of 6 registered judges from 2 companies; both Anthropic judges were dropped for quota and context failures (`114_.../RESULTS.md` line 5). Table 1 should say "4 of 6 registered".

**Minor 4.** Exp 112 capped judge inputs at 900/1,200 characters while humans rated full responses, and excluded claude-opus-5-5 at 90% usability (`112_.../results.md` lines 16, 49); no `REGISTRATION.json`, only the markdown.

**Minor 5.** Appendix A line 100 claims "0 warnings"; the saved Exp 108 build log shows two module-system warnings (`108_.../results/lake_build_and_axioms.txt`). Write "0 errors".

**Minor 6.** The "unbounded Ω(√N) asymptotic separation" (`02_theory.tex` line 51; `asymptotic_regret_ratio_unbounded`) is the algebraic fact that a constant exceeds C/√N for large N, comparing an exact floor on a 4-item witness with an upper bound on empirical-risk minimization; on that finite witness the ERM regret decays exponentially. Rephrase as "constant versus vanishing".

**Minor 7.** `generated/tab_exp96.tex` prints SBIC "+0.00 [+0.00, +0.00]"; both selectors pick Codex in 99.7% of draws. Print "identical picks".

**Minor 8.** Exp 109 inherits Exp 100's prompt asking about a "one-sentence summary" for multi-sentence FRANK summaries (`109_.../PROTOCOL.md`); disclosed, but it bears on the 7/7-below-base-rate result.

**Minor 9.** Bibliography entries not verifiable offline and worth checking: `li2025judging` (key year 2025, entry "Findings of EMNLP 2026", pages 44582–44610, DOI lacks the ACL `v1/` segment used by `bavaresco2025llms`), `lyu2026human`, `guerdan2025validating`.

## Counterexample to the strongest overstatement

The strongest overstatement is the closing recommendation to "select deployed judges by the proper score" (`main.tex` line 76; `06_limits.tex` line 5) read together with "six confirm the advantage". Two counterexamples from the paper's own artifacts:

- Theory, exact: the Lean-checked Exp 90 toy. Raw excess is 1/100 for Cal and 91/1600 for Aff, so the proper score picks Cal; ρ² is 1 for Aff, so correlation picks Aff; after the best affine recalibration Aff has excess 0 and Cal keeps 1/100. Whenever the deployment pipeline includes affine recalibration, the paper's own Prop. pearson says the proper-score-selected judge is strictly worse.
- Data: on Humicroedit, the set supplying 76–84% of the headline Exp 94 gain, correlation-then-recalibrate beats raw-proper-then-recalibrate by 2.34 sp with CI [−3.35, −1.42] in the paper's sign convention (`04_results.tex` line 45). In Exp 99 the CONFIRMED +34.67 sp selects a judge with Spearman −0.018 to human votes because it is closest to uniform, and TVD to the human histogram is significantly worse.

## Decisive experiments and judgment

1. [p 9/10] A preregistered confirmatory study with the judge pool as the unit, at least six new pools each containing a judge above base rate, with both the as-is and the recalibrate-then-deploy pipelines declared as primary targets.
2. [p 8/10] Re-run the meta-analysis with crossed random effects for dataset family and judge pool, headline the prediction interval, and show per-judge contributions.
3. [p 7/10] An equal-annotation-budget comparison in which correlation uses multi-rater means, the field's actual practice, against the proper score on single ratings.
4. [p 6/10] Single-split operating characteristics for the Exp 116 rule on genuinely new pools.

Readiness: the theory is correct and machine-checked but is Murphy (1988) and Gneiting–Raftery material, which the paper cites; the empirical advantage is real in miscalibrated pools and near zero elsewhere, and the headline inference rests on dependent units. Regular submission is reachable after the Major revisions. Not award caliber. Not cleared as-is.

**TLDR-end:** [corr-vs-ce paper QA: ICML 2027 reviewer audit of 8f32ddd] Numbers, Lean proofs and preregistration hashes verified; no Blocker; three Majors (dependent meta-analytic units, confirmations dominated by non-deployable pools with selective reversal reporting, split-half diagnostic sold as prediction) and nine Minors; not cleared as-is.

VERDICT: DO-NOT-MERGE
