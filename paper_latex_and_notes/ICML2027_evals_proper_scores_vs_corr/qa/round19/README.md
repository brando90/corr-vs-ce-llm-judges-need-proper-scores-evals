# Judge selection evidence review, 12-25-2026

**Doc link** [Review and responses](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/qa/round19/README.md)

**TLDR** Hold for author review. The case against correlation as a certificate of forecast quality is strong. The case for preferring any one selection rule across new judge pools is weak. I would pursue a narrowly framed evaluation paper. The evidence falls short of an award case.

## What changed my assessment

An accurate ranking and an accurate probability forecast answer different questions. The paper's useful contribution is measuring what a choice of validation criterion costs on future ratings under specified conditions. [Guerdan and colleagues](https://proceedings.neurips.cc/paper_files/paper/2025/file/a309239c11a28c597d050bd4a1752d32-Paper-Conference.pdf) already studied judge selection through downstream regret. The paper should claim the controlled comparison of individual-vote scoring, correlation, grouped resampling and calibration, with a worked ordinal example. The general case for proper scoring is established literature.

The eleven original tests have varying decision rules and reuse data. Six confirmed their stated advantages, four were inconclusive and one refuted a material advantage. Only two of the four frontier-only tests confirmed. The new analyses below use previously studied ratings. They cannot increase the count of independent confirmations. Earlier reviewer scores have no validated mapping to acceptance probabilities.

## Independent review of the original draft

Each completed reviewer received the same prompt on a separate clean export of [8f32ddd](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/commit/8f32ddd82436bb1d5fedb07c23003cfc4382f893). The runner verified the revision before export. Reviewers could inspect the files but had no Git history inside the export. These are votes on the original paper only. Subsequent checks are deterministic.

| Reviewer | Configuration recorded by the runner | Original verdict |
|---|---|---|
| [Vals Codex](codex.md) | GPT-6 Astra, ultra, Vals Codex profile | Hold |
| [Claude](claude.md) | Fable 5.1 max, completed on retry after first timeout | Hold |
| [Cursor with Grok](grok.md) | Grok 4.7, xhigh requested, effective effort unverified, native launcher failed before review | Hold |
| Gemini | Neon xhigh, review in progress | Pending |

## Findings and disposition

| Finding | Response and evidence | Remaining limit |
|---|---|---|
| Codex identified original-headline overlap and Grok challenged deployment of the relative winner. | [132A and C](../../../../experiments/132_source_grouped_selection_and_single_draw_triage_start_25Dec2026/results.md) grouped all edits by original source. The advantage persisted. A constant using the identical 100 votes still scored lower than the selected judge in every paired split. | Historical estimates retain their original units. The splits reuse observations. |
| Codex, Grok and Claude questioned the diagnostic's 8/8 headline. | [132B](../../../../experiments/132_source_grouped_selection_and_single_draw_triage_start_25Dec2026/results.md) tests the switching decision on one validation draw at a time. Predicting no material gain more often classified the realized gains correctly. | Only one of the original pool predictions preceded outcomes. A new pool is necessary for independent validation. |
| Codex requested a mean-error control. | [133](../../../../experiments/133_mean_error_vs_distribution_with_matched_recalibration_start_25Dec2026/results.md) searches the same judges and calibration maps for both criteria. All four intervals include zero. | Inference conditions on the chosen split. A null result cannot establish equivalence. |
| Grok requested a separate budget for fitting and a decision metric. | [134](../../../../experiments/134_separate_selection_and_recalibration_pass_rate_start_25Dec2026/results.md) pairs the same selected judges before and after calibration on disjoint groups. All nine adjusted comparisons after fitting were inconclusive. The constant had lower mean pass-rate error on two panels. | The median feasible HelpSteer2 bootstrap sample retained three test blocks. The pass-rate comparisons are descriptive. |
| Claude requested comparison with human means at fixed annotation cost. | [135](../../../../experiments/135_two_vote_mean_correlation_at_fixed_budget_start_25Dec2026/results.md) compares 100 single ratings with 50 two-vote averages. Three of six comparisons passed Holm correction. At matched coverage, outcomes still varied by dataset. | Two ballots do not establish different identities on HelpSteer. More ratings per item might change this result. |
| Claude and Codex questioned the number of independent studies. | The abstract now reports prediction intervals. The [roster audit](../../../../experiments/132_source_grouped_selection_and_single_draw_triage_start_25Dec2026/POOL_AUDIT.md) checked every judge identifier and all 32 panel estimates. The text distinguishes 25 evaluations from 17 families, and 16 datasets from two judge rosters. | Two rosters tested on different datasets provide too little information for a credible random effect for new judge pools. Family grouping does not solve this. |
| Grok identified fixed-split sensitivity, review-coding limitations and excess detail. | The results distinguish the fixed-split reanalysis from the original repeated-split decisions. The introduction dates the single-coder convenience sample. The main text gives the practical comparisons and refers to the appendix for secondary results. | The appendix is still long. Original failure cases remain in the record. |
| Claude raised truncation, attrition, clipping, formal scope and citations. | The text or Table 1 now notes the five of six eligible HelpSteer2 models, four of six Arena models, truncated inputs, the FRANK prompt mismatch and 50.5% intercept clipping. The formal description separates the finite rational witness from its algebraic rate comparison. We corrected an author name against the [published byline](https://aclanthology.org/2026.findings-emnlp.2093.pdf). | A rounded zero in Experiment 96 is not exact equality of all selections. We retained its numerical estimate. |
| Codex and Grok challenged the audit trail. | The [replay record](../../../../experiments/132_source_grouped_selection_and_single_draw_triage_start_25Dec2026/REPLAY.md) distinguishes independent code for 94 from execution of the original registered programs on 99 and 100. The reviewer archive includes the numerical inputs for 94 and the new studies. FRANK requires the two hash-checked public inputs. | Arena and XSumFaith need restricted records. The archive does not recreate every historical analysis, including the full Experiment 131 pool diagnostics. |

## What would change the decision

1. **Resolve the human-data record.** For CodeSpec, evidence of consent checks in collection materials does not establish the scope for both cohorts, institutional review or exemption eligibility. We removed the claim about consenting adults and excluded task-level data from the archive. Confirm the source determinations and permitted uses for both cohorts, or remove the affected analyses and recompute any dependent summaries. The [research ethics guidance](https://icml.cc/Conferences/2027/ResearchEthics) and [author instructions](https://icml.cc/Conferences/2027/AuthorInstructions) apply. The original supplement becomes public upon acceptance.
2. **Limit inference to the observed settings.** New, independently defined rosters across shared tasks could support a stronger claim. Eligibility must be decided without test risk. The prospective test needs a new outcome, a common comparison against the constant and mean error, and separate raw and recalibrated endpoints. Reusing these panels cannot provide it.
3. **Finish author review.** Check the AI-use disclosure, scientific scope, acknowledgments and author list, disclosure of related work, and the exact package before submission. This review does not constitute author attestation or permission to submit.

## Deterministic checks

The [compiler output](lean131.txt) records all seven Experiment 131 declarations under Lean 4.36.0. We used the pinned project with the source and a line of the form \`#print axioms SimplexMonotoneSeparation131.<declaration>\` for each declaration, piped to \`lake env lean -j1 --stdin\`. The only dependencies were propext, Classical.choice and Quot.sound. Two runs of the original seeded numerical script agreed with the archived 25,000 checks. The supported scope is the four-item rational witness and the algebraic comparison with a vanishing bound. The other historical Lean modules were checked against their saved receipts in this round.

From the repository root, run the manuscript checks in the paper directory using \`latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex\`, \`python3 scripts/verify_numbers.py\` and \`python3 scripts/audit_font_sizes.py\` (pdfplumber required). The verifier includes the results of Experiments 132–135 and tests deliberately altering a confidence limit and an adjusted probability. Most older checks cover recorded numbers and metadata, and do not by themselves establish the scientific interpretation. The technical report uses its repository-local builder to preserve earlier LaTeX formatting. Its 47 historical overfull-box warnings remain. The paper itself compiled without overfull boxes.

The manuscript and technical report remain drafts. No conference submission, public release of new human-level records or communication to coauthors was made by this review.
