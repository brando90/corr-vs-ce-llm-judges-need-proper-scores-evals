# judges-psychometrics-corr-slides.pptx — slide text

**TLDR:** Auto-generated slide-by-slide text outline of the deck next to this file,
so the deck is readable, greppable and diffable inside Cursor. **Do not edit by hand**
— edit the deck and re-run `~/agents-config/scripts/sync_slide_decks.py`.

- source: `judges-psychometrics-corr-slides.pptx`
- source-sha256: `c0e8d86033cf4cec61bcdb3efe849f26fdf26df7ab13d4ae0da4fa29ca6e2435`
- slides: 17
- rendered PDF: `judges-psychometrics-corr-slides.pptx.pdf`
- freshness gate: `.slide-sync.json` at the repo root (authoritative)
- generator: `~/agents-config/scripts/sync_slide_decks.py`

---

## Slide 1

- Correlation Alone Does Not
- Identify a Judge's
- Conditional Rating Distribution

- Brando Miranda, Sanmi Koyejo
- Stanford University · November 29, 2026

- AAAI-27 workshop draft · Evaluating large language model judges

- 1

- github.com/brando90/judges-dont-need-psychometrics-or-corr

_(3 images on this slide)_

> **Speaker notes:** Title: Correlation Alone Does Not Identify a Judge's Conditional Rating Distribution (exact \title in 00_main_aaai_2027.tex; the anonymous venue-format manuscript is an unsubmitted draft).
> Authors on slide: Brando Miranda and Sanmi Koyejo (Stanford). The paper-directory README asks to confirm the final author roster with Brando Miranda and Sanmi Koyejo (plus any additional contributors) before submission; the ICML-format tech memo lists Brando Miranda as sole author.
> AAAI stands for the Association for the Advancement of Artificial Intelligence. This talk uses the first 17 slides of the original presentation; the manuscript byline and submission status are described above.
> Sources at the reviewed revision:
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/paper_latex_and_notes/AAAI_2027_EvalAIScientists_JudgesKL/00_main_aaai_2027.tex
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/paper_latex_and_notes/AAAI_2027_EvalAIScientists_JudgesKL/README.md

## Slide 2

- 2

- Most audited works report correlation or agreement
- without a strictly proper score for human-rating forecasts

- Separate coded sample: 57/60 papers from 2026 (95.0%) lacked an item-level strictly proper score against human ratings.

- Direct-score and benchmark works reporting correlation
- 29 / 30
- Among the 43 without a broad distributional comparison, all 13 pairwise works also reported an agreement measure.

- Works using an item-level strictly proper score
- 5 / 49
- Four scored against human ratings in the frozen audit. Counting Li et al.’s proceedings version raises that to five.

- Data filters use score levels: AlpaGasus keeps scores ≥ 4.5/5. FineWeb-Edu keeps rounded classifier scores ≥ 3/5.

- 49 purposively selected works (Exps. 43, 54, 67). The separate 60-paper count is descriptive (Exp. 64).  ·  Source revision f63bc83.

- MOTIVATION

> **Speaker notes:** Practice gap (Introduction, contribution 1): in a purposive audit of 49 works (including the AlpacaEval repository and leaderboard), 43 do not meet a broad distributional-comparison code; the six that do are 2025–2026 distribution-aware papers, five of them with an item-level strictly proper score (44 works report none) and four of those five against human ratings under the frozen preprint coding (45 report none, or 44 with the Li et al. proceedings paper). Of the other 43, 29 of 30 direct-score and benchmark papers report correlation and all 13 pairwise papers report agreement, accuracy or kappa.
> Level matters: AlpaGasus keeps data at LLM-judge scores of at least 4.5 of 5; FineWeb-Edu thresholds the rounded 0–5 scores at 3 from a classifier trained on LLM-judge scores (Chen et al., 2024; Penedo et al., 2024). A mean judge score keeps model order under shift/positive rescaling but not its value; correlation is blind to such shifts.
> Experiment 64 searched a 2025–2026 window. All 60 coded papers were from 2026. The counts are 37/40 large language model judge papers and 20/20 agentic or agent-output papers, or 57/60 (95.0%, Wilson 95% reference interval 86.3–98.3%). Codes include human–human reliability or system rankings, so reporting a metric need not mean using it directly for judge validation. The audit included empirical exam difficulty and single-model evaluators of agent outputs. One coder marked 54/60 as giving point verdicts, 59/60 as using sparse or aggregated labels, and 57/57 of the works without a strict human score as meeting at least one condition. All four literature hypotheses are NOT_TESTED_AS_REGISTERED because of eligibility and coding deviations. The counts describe the recorded sample.
> Sources at the reviewed revision:
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/paper_latex_and_notes/AAAI_2027_EvalAIScientists_JudgesKL/2-introduction.tex
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/experiments/43_llm_judge_validation_practice_survey_start_27Nov2026/README.md
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/experiments/54_exp43_audit_strictly_proper_item_level_recode_start_27Nov2026/README.md
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/experiments/64_systematic_2025_2026_judge_and_agent_audit_mechanisms_and_lean_proofs_start_28Nov2026/README.md
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/experiments/67_audit_item_level_strict_scores_against_human_ratings_counts_start_28Nov2026/README.md

## Slide 3

- 3

- Target vs. ruler: the target is a rating distribution;
- the question is which ruler can certify a judge

- Fix the rater pool P and rubric ρ first; the judge forecasts q(r | x); score it on held-out human ratings.

- 1 · Define the target
- p*(r | x, P, ρ): distribution of a rating of item x from rater pool P under rubric ρ (the construct).

- ►

- 2 · Judge forecasts q(r | x)
- Its mean μq(x) = Σ r·q(r | x) drives correlation; its mode is the hard verdict.

- ►

- 3 · Score with a proper rule
- The true distribution p* uniquely minimizes expected Brier score, ranked probability score (RPS) and cross-entropy (CE).

| Validation ruler | What the criterion measures | Forecasts it cannot separate |
| --- | --- | --- |
| Pearson / Spearman / Kendall correlation | Linear association / rank association | Any that share item means |
| Mean squared error (MSE) | Conditional mean E[R \| x] | Any that share item means |
| Agreement, accuracy, kappa (hard verdict) | Hard labels (κ adjusts for chance) | Same hard verdict on every item |
| Strictly proper score (Brier, RPS, CE) | Full law via lowest expected loss | Different wrong forecasts can tie |

- Pearson correlation is unchanged by offsets and positive rescaling.
- Paper, “What Scalar Criteria Identify.” κ denotes Cohen’s kappa. Correlations here use forecast means.  ·  Source revision f63bc83.

- FRAMEWORK

> **Speaker notes:** Target vs. ruler (Introduction; What Scalar Criteria Identify). The target p*(r | x, P, rho) is set by a stated rater pool and rubric; changing them can change p*, so the choice is the construct and is fixed before any score is computed. That the target is a distribution is the established human-label-variation point (Pavlick & Kwiatkowski, 2019; Plank, 2022), adopted, not claimed. Our subject is the ruler.
> A distinction throughout the talk is between a forecast’s mean readout and a sampled readout. For mean readouts, Pearson measures linear association, whereas Spearman and Kendall measure rank association. Point2.FinLaw.same_mean_tie gives the finite-law tie, including scalar mean squared error (MSE). Two different forecasts can share an item mean on scales with at least three distinct rating values. Two-category forecasts are fixed by their means. Expected squared error is minimized at the conditional mean. With a fixed tie rule, forecasts issuing the same hard labels tie on accuracy and Cohen’s kappa. Accuracy against an individual rating is maximized by a population mode (Point1.agrees_iff_mode covers the strict-mode case). Kappa also uses marginal label frequencies. A strictly proper loss uniquely minimizes expected loss at p*; two incorrect forecasts may have equal risk. Finite-category Brier and ordinal RPS strict propriety are Lean-checked per item in Point2/Encodings.lean. Log-score propriety is cited to Gibbs’ inequality (Gneiting and Raftery, 2007).
> Here p* denotes the conditional human-rating law. Strictly lower expected loss concerns forecasts that differ on items of positive probability. Finite held-out losses can tie or rank the oracle second.
> Sources at the reviewed revision:
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/paper_latex_and_notes/AAAI_2027_EvalAIScientists_JudgesKL/3-problem.tex
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/docs/notes/point2_support_27Nov2026/lean/Point2/Ranks.lean
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/docs/notes/point2_support_27Nov2026/lean/Point2/Encodings.lean
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/docs/notes/point1_support_27Nov2026/Point1Checks.lean

## Slide 4

- 4

- Forecasts with the same item means tie on correlation
- and scalar error. Strict propriety identifies the true law.

- The following statements concern finite laws and real-valued scores. The two Pearson results are Lean-checked.

- Distinct forecasts with the same mean (≥ 3 categories)
- Equal forecast means on every item give identical correlations and mean squared errors. The true law alone minimizes expected strictly proper loss.

- Sampled-score theorem
- A judge whose score is one draw from p* (independent of the human rating given the item) has lower Pearson correlation than a judge that outputs the item mean, whenever item means differ and ratings vary within items.

- Best affine refit of a scalar score
- r² = 1 − mina,b E[(Y − a − bS)²] / Var(Y)
- S is the score and Y the human rating. Both variances must be positive.
- Adding an offset or multiplying by a positive scale leaves Pearson r unchanged.

- Source: “Correlation Alone Does Not Identify a Judge's Conditional Rating Distribution” (AAAI-27 workshop draft), github.com/brando90/judges-dont-need-psychometrics-or-corr @ f63bc83, Introduction (contribution 2), “What Scalar Criteria Identify”, calibration appendix.

- A sampled rating and a forecast mean are different readouts of the same law.

- CORE THESIS

> **Speaker notes:** Identification result (Introduction, contribution 2). With positive variances, squared Pearson correlation is one minus the error of the best affine refit over the rating variance (classical; Murphy, 1988). Forecasts that share a conditional mean tie on Pearson, Spearman, Kendall and scalar MSE whatever the human distribution is, while every strictly proper score ranks the true distribution strictly ahead of any other forecast that shares its mean. Non-identification in general, not a claim that correlation is always misleading; with two categories the mean fixes the distribution, so the tie needs three or more.
> Point2.Sampled.Model.anti_proper (SampledReadout.lean) is Lean-checked for finite laws. The judge draws independently of the human given the item. When between-item mean variance and mean within-item variance are both positive, Pearson correlation favors outputting the item mean. The comparison is classical (Kumar and Hoerling, 2000; Lord and Novick, 1968). Experiment 66 is numerically checked, Lean pending. Its finite counterexample gives Spearman +0.0357 for a draw vs −0.1890 for the item mean, and Kendall tau-b +0.0323 vs −0.1796. It rules out the analogous universal ordering for those rank correlations.
> Point2.FinLaw.r_sq_identity proves the affine minimum exists and equals Var(Y)(1−r²); Point2.FinLaw.r_sq_eq_one_sub_min gives the normalized identity. An affine slope below zero flips signed r but leaves r² unchanged. Point2.FinLaw.same_mean_tie checks the finite-law mean-readout result. Point2.brier_strictly_proper and Point2.rps_strictly_proper check finite-scale per-item claims; the averaging argument is analytical, and log-score propriety is cited. Separately, Experiment 64’s AgreementKappaAudit.lean checks nine integer identities, inequalities and witnesses. These cover the binary covariance–determinant identity, equal-marginal kappa numerator and denominator, a skewed-table counterexample, threshold-invariant verdicts and one separated Brier pair, the per-item mode agreement inequality, fivefold human–human kappa with negative hard Brier skill, and perfect system rankings with negative item skill. Full binary correlation-ratio equivalences were checked with exact fractions in Python. The compiled file used Lean 4.36.0, no sorry and standard axioms only.
> Sources at the reviewed revision:
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/docs/notes/point2_support_27Nov2026/lean/Point2/Moments.lean
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/docs/notes/point2_support_27Nov2026/lean/Point2/SampledReadout.lean
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/experiments/64_systematic_2025_2026_judge_and_agent_audit_mechanisms_and_lean_proofs_start_28Nov2026/lean/AgreementKappaAudit.lean
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/experiments/66_sampled_vs_mean_readout_rank_correlations_counterexample_start_28Nov2026/README.md
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/docs/LEAN_TODO.md

## Slide 5

- 5

- Controlled counterexample: five forecasts share every
- mean, so correlation ties them; proper scores do not

- Binomial(5, t) truth. Mixtures keep mean 5t. Exact test losses; lower is better.

| Candidate forecast | CE | Brier (unnorm.) | RPS | nMSE |
| --- | --- | --- | --- | --- |
| q0 (oracle, λ = 0) | 1.328 | .699 | .104 | .038 |
| q.25 | 1.446 | .733 | .109 | .038 |
| q.50 | 1.689 | .835 | .125 | .038 |
| q.75 | 2.164 | 1.004 | .152 | .038 |
| q.95 | 3.348 | 1.188 | .181 | .038 |
| Reversed conditional | 4.215 | 1.113 | .384 | .282 |

- 249 / 256
- replications where validation CE picks the oracle using one rating per item (Brier and RPS: 245 each)
- 5 of 5
- mixtures tied on Pearson, Spearman, Kendall and nMSE in every replication
- 2.887 nats
- conditional KL of the reversed forecast, despite identical marginals

- All five mixtures share nMSE .038, yet CE ranges from 1.328 to 3.348.

- CE = cross-entropy in nats. RPS = normalized ranked probability score. nMSE = mean squared error after dividing ratings by 5. KL = Kullback–Leibler divergence. Brier is unnormalized (0–2). Paper, Table 1; Exp. 01.  ·  Source revision f63bc83.

- CONTROLLED STUDY

> **Speaker notes:** Controlled Conditional Identification. p(r|t) = Binomial(5,t) on a fixed symmetric grid inside [0.1, 0.9]; q_lambda(r|t) = (1−lambda) p(r|t) + lambda[(1−t) delta_0 + t delta_5] for lambda in {0, .25, .5, .75, .95}: every forecast has mean 5t, so all five receive identical scalar correlations and squared errors on every realized dataset. On these mixtures, the reported excess Brier and RPS losses scale as lambda² (exact test-grid study).
> Table 1 (exact expectations on the fixed synthetic test grid; CE in nats; nMSE divides ratings by five): q0 1.328/.699/.104/.038; q.25 1.446/.733/.109/.038; q.50 1.689/.835/.125/.038; q.75 2.164/1.004/.152/.038; q.95 3.348/1.188/.181/.038; reversed conditional 4.215/1.113/.384/.282. Brier column is the unnormalized sum of squared errors (twice the normalized score).
> Selection: 12 symmetric parameter-band families; 6/3/3 families (96/48/48 items) for train/validation/test; nine-candidate pool. 256 independent replications with three ratings per item; 768 conditions and 5,376 selections, none missing. With one validation rating per item CE selects the oracle in 249/256; Brier and RPS each 245/256. All three proper losses select it in 256/256 with two and three ratings. Pearson, Spearman, Kendall and nMSE retain all five mixtures in every replication (full tie set, tolerance 1e-12); their exact test CE spans 1.328–3.348; uniform tie-breaking has expected CE 1.995. The reversed conditional has identical marginals but conditional KL 2.887 nats. Pearson with a future individual rating is 0.786 although correlation with the population conditional mean is 1.
> Sources at the reviewed revision:
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/paper_latex_and_notes/AAAI_2027_EvalAIScientists_JudgesKL/5-toy-counterexample.tex
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/experiments/01_conditional_binomial_distribution_identification_start_08Nov2026/results/population_metrics.csv

## Slide 6

- 6

- On three synthetic targets, cross-entropy training gives
- lower test loss from 12 training ratings

- Held-out excess ranked probability score (RPS) at 2,048 training tasks, three ratings each. Lower is better.

- Key findings
- B, C, D: With fixed ridge, cross-entropy (CE) beats Pearson on test RPS at every tested size from 12 ratings.
- A (mean barely moves): Pearson wins up to 96 ratings; CE better from 192.
- At 2,048 tasks: Pearson fits correlate 0.85–0.99 with the true item means, yet have higher test RPS than the constant.
- Both objectives fit the same model and are compared on the same test loss.

- Endpoint redraw from the paper’s “Learning a Judge from Sparse Ratings,” Fig. 1 and accompanying text. Fixed ridge; 100 seeds per size.  ·  Source revision f63bc83.

- RESULT · TRAINING

_(1 image on this slide)_

> **Speaker notes:** Learning a Judge from Sparse Ratings (synthetic). x ~ Unif[−1,1]; R|x ~ BetaBin(5, mu kappa, (1−mu) kappa). Targets: (A) nearly constant mean mu = 0.5 + 0.08x with ~80-fold varying concentration; (B) nonlinear mean with the same varying concentration; (C) B's mean with constant kappa = e^1.5; (D) linear mean mu = 0.5 + 0.35x with constant kappa. Judge: softmax over six ratings of a linear map of 13 cosine/sine features (78 weights), trained on n tasks x 3 ratings by CE, RPS, or Pearson; penalty (1/n)||W||^2; limited-memory Broyden–Fletcher–Goldfarb–Shanno optimizer with bounds (L-BFGS-B; 400 iterations, 600 evaluations), initialized at the perturbed training histogram; scored on 500 fresh tasks against the true distribution; 100 seeds per size; paired 95% percentile bootstrap (10,000 draws).
> Chart values (raw RPS excess vs truth at 2,048 tasks, A–D): Pearson 0.025, 0.095, 0.089, 0.052; constant training-histogram forecast 0.010, 0.067, 0.064, 0.045; CE 0.0007, 0.0037, 0.0032, 0.0028; Pearson reached correlations 0.85–0.99 with the population item means. The chart shows held-out normalized ranked probability score (RPS) excess over the oracle (0–1; smaller is better) at the largest budget, not the full published learning curve. In B, C, D CE significantly lower held-out RPS at every tested size from 12 ratings; Pearson wins only in A up to 96 ratings, CE better from 192.
> Caveats: these are training-objective comparisons (both arms scored with a proper rule, CE trains the probabilities, while test RPS evaluates their cumulative probabilities), not evaluation evidence. Pearson objectives are non-convex; none of 360 Pearson fits at 32–1,024 tasks converged within 400 iterations; raising limits and best-of-5 starts left every crossover unchanged. With tuned ridge the crossover moved to 96 ratings in A and 48 in D.
> Sources at the reviewed revision:
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/paper_latex_and_notes/AAAI_2027_EvalAIScientists_JudgesKL/5b-learning-study.tex
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/experiments/08_toy_target_complexity_and_tuned_regularization_vs_ratings_needed_start_14Nov2026/README.md

## Slide 7

- 7

- Agreement hides miscalibration: on DICES-350, near-equal
- agreement can mean very different forecast skill

- Five frontier judges on safety ratings. Skill = 1 − judge risk / base-rate risk. Higher is better.

- Agreement with the human majority
- +0.001 vs. −0.175
- Astra minus Opus on DICES-350: top-1 agreement versus skill on the normalized ranked probability score.
- Four of five judges agreed with the majority on 80–82% of items and scored below the base rate.

- Level is off: forecast vs. human “unsafe” rate
- ≤ 24.0% vs. 32.7%
- Mean forecast probability of “unsafe” (all five judges) vs. item-weighted human rate.
- Across five datasets, 13/25 judge–dataset pairs had a 95% interval entirely above 5 percentage points of absolute error.

- Across 25 pairs, 7 beat human–human agreement on individual ratings yet scored below base rate on raw forecasts.

- DICES = Diversity in Conversational AI Evaluation for Safety (Aroyo et al., 2023). Experiments 46, 58 and 64. Intervals and decision rules in notes.  ·  Source revision f63bc83.

- RESULT · REAL JUDGES

> **Speaker notes:** On DICES-350, four judges with 80–82% top-1 agreement with the human majority scored below the marginal base rate in raw normalized ranked probability score (nRPS) skill. GPT-6 Astra minus Claude Opus 5.5 was +0.001 [−0.022, +0.023] in agreement and −0.175 [−0.200, −0.152] in skill (paired 95% group-cluster bootstrap, 4,000 draws, Experiment 46). Here AI means artificial intelligence. The ChaosNLI natural language inference (NLI) benchmarks are Stanford NLI (SNLI), matched Multi-Genre NLI (MNLI-m) and abductive NLI (alphaNLI).
> Level: on DICES-350 the five judges give mean forecast probabilities of 'unsafe' of at most 24.0% (at most 13.8% for the four below base rate in skill) where the human rate is 32.7%; across the 25 judge-set cells the raw implied rate of the protocol's event ('unsafe' on DICES, entailment on SNLI and MNLI, label 0 on alphaNLI) is off by more than 5 points, with the interval above 5, in 13 (Experiment 58).
> Skill score (Murphy & Epstein, 1989): 1 − R(judge)/R(base rate), base rate = marginal rating distribution; 0 = as good as base rate, negative = worse, at most 1. Consistent rather than unbiased (ratio of risks).
> Experiment 64 used the same 25 frozen judge–benchmark pairs, 4,000 group-cluster bootstrap draws and Holm–Bonferroni correction across 25 cells. The judge’s hard verdict is compared to an individual rating; the human baseline is agreement between two distinct raters of the same item. The preregistration allowed either greater raw agreement or greater Cohen’s kappa together with negative raw soft skill. The kappa branch gave 0/25. The raw agreement branch gave 7/25, all on DICES: judge–human 0.628–0.689 vs human–human 0.567–0.601, raw soft nRPS skill −0.178 to −0.087. Post hoc, 4/25 showed higher kappa and negative hard-verdict skill (−0.344 to −0.313; three matched Multi-Genre NLI cells scored with Brier and one DICES-990 cell with nRPS). Across the ten DICES cells the exploratory mean judge-to-empirical-human entropy ratio was 0.747 (range 0.560–0.966).
> Sources at the reviewed revision:
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/experiments/46_real_llm_judge_rank_reversal_corr_vs_proper_scores_start_27Nov2026/README.md
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/experiments/58_pass_rate_decisions_raw_vs_hard_vs_calibrated_frontier_judges_start_28Nov2026/README.md
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/experiments/64_systematic_2025_2026_judge_and_agent_audit_mechanisms_and_lean_proofs_start_28Nov2026/README.md
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/experiments/64_systematic_2025_2026_judge_and_agent_audit_mechanisms_and_lean_proofs_start_28Nov2026/PROTOCOL.md

## Slide 8

- 8

- Honest null: preregistered tests find no significant
- Pearson-vs-proper-score rank reversal on frontier judges

- Five frozen judges on five datasets. Selection and recalibration shared a budget of up to 200 ratings.

- What it means
- With in-domain labels, selecting by Pearson then recalibrating had lower mean regret than selecting by cross-validated calibrated proper risk.
- At 100 calibration ratings, all 25 judge–dataset pairs had positive mean skill for the first time on the tested grid.
- Transfer depended on the source and target. No gap reopened in 10 transfers between the two DICES sets.

- Regret = (chosen − best calibrated test risk) / base-rate risk. Negative Pearson-selector minus cross-validated-selector regret favors Pearson. Unadjusted paired 95% intervals across splits. Exps. 46, 48, 56, 59, 61.  ·  Source revision f63bc83.

| Comparison | Outcome |
| --- | --- |
| Primary: Pearson vs. proper-score skill | No significant rank reversal (nor top-1 agreement, kappa) |
| Secondary: Spearman vs. Brier skill | 2 Holm-significant reversals (one pair: SNLI & MNLI) |
| Select by Pearson, then recalibrate (20 cells) | Lower mean regret in 20/20; interval below zero in 17 |
| Cross-validated selector vs. random (post hoc) | Higher mean regret in 11 / 20 cells |
| Raw proper-score selection (sensitivity path) | Lower mean regret than Pearson in all 8 DICES cells |
| Calibration maps moved across sets (82) | Gap reopened in 53/82; worse than none in 33, worse than in-domain in 78 |

- RESULT · JUDGE SELECTION

> **Speaker notes:** Preregistered evidence (Introduction contribution 4; Conclusion; Exps. 46, 48, 59). Among five frontier judges on public multi-annotator sets, the preregistered test (Pearson against the primary proper score; both correlations assume an order for the three categories of SNLI and MNLI-m; alphaNLI is binary) finds no significant rank reversal, and neither do top-1 agreement or kappa; the secondary Spearman and Brier skill comparison gives two Holm-significant reversals (one pair, SNLI and MNLI). After per-judge recalibration no significant reversal remains, though point reversals remain (on calibrated MNLI both correlations pick a different best judge than the proper score).
> Selection: with in-domain labels and at most 200 single ratings, choosing by correlation then recalibrating had lower mean regret than choosing by a cross-validated recalibrated proper score in all 20 budget-set cells (17 with unadjusted paired 95% interval below zero), against our preregistered hypotheses. Experiment 59 used 4,000 paired bootstrap draws over 200 random labeled-pool/test splits of the fixed data, conditional on the observed items. Regret is in skill units. The nominal 200-label budget was capped at 175 on DICES-350. All paths refit the chosen judge’s map using its labeled pool and scored separate test items. On SNLI the primary inner folds grouped by item, while outer splits grouped by image; regrouping inner folds by image preserved the sign at all budgets (Exp. 62). Post hoc: correlation selection had lower mean regret than a random pick in 19/20, with an interval wholly below zero in 17/20; the proper-score selector had higher mean regret than random in 11 (9 with interval above zero). Choosing by the raw proper score (sensitivity path, no preregistered decision) did better than correlation on all eight DICES cells.
> Budget and transfer: 100 single in-domain calibration ratings per dataset is the smallest tested budget at which every judge's mean recalibrated skill over 50 draws is above base rate (with 25, 21 of 25 judge-set means fall below the uncalibrated judge; preregistered criterion of within 0.01 skill of a full-pool map by 200 ratings met in 5 of 23). Maps moved to other datasets, rubrics or pooled sources (80 on five judges, 2 on G-Eval GPT-4) reopen the gap in 53 of 82 under the frozen rule: less than half the in-domain gain survives and the paired interval for transferred minus in-domain risk is wholly positive, are significantly worse than no calibration in 33 (21 between NLI sets and DICES) and significantly worse than in-domain maps in 78.
> Sources at the reviewed revision:
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/experiments/46_real_llm_judge_rank_reversal_corr_vs_proper_scores_start_27Nov2026/ERRATUM_11-27-2026.md
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/experiments/48_calibration_under_dataset_rubric_and_rater_pool_shift_start_27Nov2026/README.md
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/experiments/56_frontier_judge_calibration_label_budget_sweep_start_27Nov2026/README.md
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/experiments/59_select_by_correlation_then_calibrate_vs_select_by_proper_score_start_28Nov2026/README.md
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/experiments/61_post_hoc_convention_and_comparator_checks_for_exps_58_59_60_start_28Nov2026/README.md
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/experiments/62_exp59_snli_inner_folds_grouped_by_image_sensitivity_start_28Nov2026/README.md

## Slide 9

- 9

- What judges need instead: a strictly proper score,
- a base-rate skill, and calibration—beside correlation

- A held-out rating per item estimates mean loss without bias. A comparison of judges still has sampling error.

- 1 · Score held-out ratings
- Use normalized Brier for categories and normalized ranked probability score (RPS) for ordered labels. Both range from 0 to 1; lower is better.
- On hard predictions, RPS equals normalized absolute error.

- 2 · Skill + agreement strata
- Skill = 1 − R(judge) / R(base rate): 0 = base rate, < 0 = worse.
- With ≥ 4 ratings per item, form agreement strata on one random half. Score forecasts on the other half.

- 3 · Calibration & resolution
- Fit a calibration map on other folds. Report the change in held-out risk and the recalibrated skill.
- Absolute excess risk over the true law generally requires independent repeat ratings.

- Keep correlation as a diagnostic, not the certificate: report proper scores beside it.

- Continuous ratings: continuous ranked probability score (CRPS), using the scale of the outcome. Paper, “Evaluate Conditional Probability Forecasts” and calibration appendix.  ·  Source revision f63bc83.

- PROTOCOL

> **Speaker notes:** Fix the rater pool, rubric and forecast before evaluation. When rating counts are fixed independently of outcomes, averaging individual losses equally within items and then across items estimates expected risk without bias; a score ranking has sampling error. Use normalized Brier on categories or normalized RPS on ordered labels. Compare against the marginal base rate with item-clustered intervals. Skill is a ratio of estimated risks and requires positive base-rate risk. A fitted map gives estimated calibration gain (raw minus calibrated risk, divided by base-rate risk) and calibrated skill (one minus calibrated risk divided by base-rate risk). They approximate population calibration error and resolution only to the extent that the map estimates the true conditional law given the forecast. Identify the map and the held-out folds.
> For a hard forecast a and observed rank r on K categories coded 0 through K−1, normalized Brier equals 0–1 error and normalized RPS equals |a−r|/(K−1). Lean-checked special case: K=2 through 8, including the six-point example (HalfBrierRps.lean). For unrestricted item laws, a single rating generally cannot estimate the oracle loss without bias. Two conditionally independent ratings of an item give a pair estimator. Experiment 63 checks the Brier pair identity for all finite K, the RPS pair identity for K=3, and a binary one-rating impossibility witness in Lean; the general-K RPS pair formula was checked numerically for K=2–6. The agreement strata are motivated by Elangovan et al. (2025); splitting ratings into two halves is this paper’s design. In Experiment 63, MegaQA.decomposition_any_score is a Lean-checked identity on finite types for any finite real-valued score. Per-item Brier and RPS divergence nonnegativity follow from their Lean-checked propriety results. Cross-entropy nonnegativity uses the cited Gibbs inequality; a general formalization is pending.
> Sources at the reviewed revision:
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/paper_latex_and_notes/AAAI_2027_EvalAIScientists_JudgesKL/4-proposal.tex
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/paper_latex_and_notes/AAAI_2027_EvalAIScientists_JudgesKL/8-appendix-rps.tex
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/paper_latex_and_notes/AAAI_2027_EvalAIScientists_JudgesKL/9c-appendix-calibration.tex
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/experiments/63_claim_checks_after_second_mega_qa_start_28Nov2026/lean/MegaQA28Nov.lean
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/docs/LEAN_TODO.md

## Slide 10

- 10

- Discussion: keep psychometrics, drop correlation as the
- certificate—use a ruler matched to the target

- What the evidence supports, and where correlation and psychometric methods remain the right tools.

- Where correlation falls short
- Pearson measures linear association. A shift or positive rescaling can change score levels without changing correlation.
- Level matters for AlpaGasus’s 4.5/5 filter, FineWeb-Edu’s rounded classifier threshold of 3/5 and MT-Bench mean scores.
- Optimize scalar correlation only for mean ranking; when outputs serve as distributions, train and evaluate with proper losses.

- Psychometrics stays complementary
- Construct validity (Cronbach & Meehl, 1955), ordinal rater-facet models (Linacre, 1989) and variance-component design still decide whose ratings to model and how to allocate raters.
- Generalizability coefficients alone do not identify distributions.
- After in-domain recalibration, choosing by Pearson gave lower mean regret than choosing by cross-validated calibrated risk in 20/20 cells.

- Choose the rater pool and rubric first; then certify the judge with a proper score, skill, and calibration.

- Source: “Correlation Alone Does Not Identify a Judge's Conditional Rating Distribution” (AAAI-27 workshop draft), github.com/brando90/judges-dont-need-psychometrics-or-corr @ f63bc83, “What Scalar Criteria Identify”, Discussion, reliability appendix.

- DISCUSSION

> **Speaker notes:** Discussion. For scalar squared error, the finite-law Lean identity Point2.FinLaw.r_sq_resolution implies the following analytical corollary: r^2 Var(Y) never exceeds the resolution and equals it exactly when the calibration curve is affine. Raw judge scores are used where level and scale matter: AlpaGasus keeps data at LLM-judge scores ≥ 4.5 of 5; FineWeb-Edu uses a threshold of 3/5 on rounded scores from a classifier trained on large language model judge scores; a mean score such as MT-Bench's keeps model order under shift/positive rescaling but not its value or its comparison with another judge's mean (Introduction).
> The paper is explicit that these limitations do not establish that psychometric methods are unnecessary: construct validity (Cronbach & Meehl, 1955), ordinal rater-facet likelihood models (Linacre, 1989), and variance-component design allocation remain complementary; the reliability appendix shows generalizability coefficients alone fail to identify distributions while guiding rater allocation. Choosing whose judgments to model and whether the task measures the intended construct remain necessary even with a proper probability loss.
> Scope recommendation (Scope and Limitations): optimize scalar correlation only for mean ranking; when outputs serve as distributions, train and evaluate with proper losses alongside correlation and bias. Conclusion: selecting by correlation then recalibrating had lower mean regret than a cross-validated recalibrated proper-score selector in 20/20 cells.
> Note on the repo name (judges-dont-need-psychometrics-or-corr): the paper's own claim is narrower — correlation alone does not identify the conditional rating distribution, and psychometrics remains complementary.
> Sources at the reviewed revision:
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/paper_latex_and_notes/AAAI_2027_EvalAIScientists_JudgesKL/3-problem.tex
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/paper_latex_and_notes/AAAI_2027_EvalAIScientists_JudgesKL/9-appendix-reliability.tex
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/paper_latex_and_notes/AAAI_2027_EvalAIScientists_JudgesKL/9c-appendix-calibration.tex
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/docs/notes/point2_support_27Nov2026/lean/Point2/Murphy.lean

## Slide 11

- 11

- Limitations & open questions: synthetic oracle, shared
- pools and the cost of transferring calibration

- From the paper's Scope and Limitations section and Conclusion.

- 1 · Synthetic scope
- The construction includes the oracle and varies shape at a fixed mean.
- It shows non-identification, not how often natural judges differ; it omits rater dependence.

- 2 · Shared pools
- Theorem-judge tests share one 75-artifact pool.
- Public benchmarks may sit in LLM pretraining data (exposure unknown).

- 3 · Raters & strata
- Rater-pool analyses (11–139 raters, two DICES sets) found no detectable pool effect: a power statement.
- Contested items: little or negative skill even where correlation stays high.

- Open: how to split a fixed rating budget between items and ratings per item under drift.

- 4 · Label budgets
- All 25 judge–dataset mean skills were positive at 100 calibration ratings, the first tested budget where this held.
- A transferred map scored significantly worse than the raw forecast in 33 of 82 transfers.

- Source: “Correlation Alone Does Not Identify a Judge's Conditional Rating Distribution” (AAAI-27 workshop draft), github.com/brando90/judges-dont-need-psychometrics-or-corr @ f63bc83, Scope and Limitations; Conclusion.

- LIMITATIONS

> **Speaker notes:** Scope and Limitations (7-discussion.tex). The synthetic construction deliberately includes the oracle and varies distribution shape without changing the mean; it demonstrates scalar nonidentification rather than natural-judge prevalence, omits rater dependence, and transfers parameter bands rather than new tasks. Retrospective theorem-judge tests share one 75-artifact pool; public benchmarks (HelpSteer2, KonIQ, SummEval) isolate prompt-disjoint generalization though pretrained LLM exposure to public corpora is unknown.
> With 2–3 raters per item, constant rater offsets are small (≈ 0.1 points, 2% of within-artifact variance); rater-by-item interaction stays confounded with ambiguity. Non-convex Pearson optimization reflects the finite budgets of the adaptive gradient and limited-memory quasi-Newton optimizers used in these experiments. Rater-pool analyses of five frozen frontier judges found no detectable pool effect on scores or rankings in two DICES sets (pools of 11 to 139 raters): a statement about power, not evidence that the pool never matters. Stratified by agreement, the same judges have little or negative skill on contested items even where correlation stays high; the training-objective gap was not concentrated on contested items, contrary to prediction.
> Recalibrated on held-out ratings, every frontier judge's mean skill is above base rate at 100 single calibration ratings per dataset (smallest tested budget with positive mean skill in every cell); a map fitted on another dataset, rubric or pool is significantly worse than no calibration in 33 of 82 transfers (21 between NLI and DICES). How to split a fixed rating budget between items and ratings per item when the judge or task drifts is future work.
> Sources at the reviewed revision:
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/paper_latex_and_notes/AAAI_2027_EvalAIScientists_JudgesKL/7-discussion.tex
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/experiments/48_calibration_under_dataset_rubric_and_rater_pool_shift_start_27Nov2026/README.md
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/experiments/56_frontier_judge_calibration_label_budget_sweep_start_27Nov2026/README.md

## Slide 12

- 12

- Conclusions & next steps: certify LLM judges as
- forecasters of human ratings, not only as rankers

- 1

- Conclusion: Pearson measures linear association between scalar scores. Forecasts with the same item means can give different probabilities to human ratings.

- 2

- Practice: report a bounded strictly proper score, base-rate skill with item-clustered intervals, and estimated calibration error and resolution beside correlation.

- 3

- Next: Study rating budgets under drift. Formalize the log-score divergence result and the rank-correlation counterexample. Decide whether to shorten the draft.

- Thank you — Questions?
- github.com/brando90/judges-dont-need-psychometrics-or-corr

- NEXT STEPS

> **Speaker notes:** Conclusion (7-discussion.tex): correlation alone does not identify a conditional rating distribution. Pearson measures linear discrimination; on five frontier judges the preregistered test found no significant rank reversal against a strictly proper score. With in-domain labels and at most 200 single ratings, choosing by correlation then recalibrating had lower mean regret than choosing by a cross-validated recalibrated proper score in all 20 budget-set cells (17 with interval below zero), against preregistered hypotheses. Recommendation: report, beside correlation, a bounded strictly proper score with estimates of its calibration error and resolution.
> Rating-budget allocation under drift remains open. The finite-type, real-valued score identity MegaQA.decomposition_any_score (Exp. 63), per-item Point2.brier_strictly_proper and Point2.rps_strictly_proper, and the nine binary identities, inequalities and witnesses in Exp. 64 are Lean-checked. The CE (cross-entropy) and RPS decomposition numerics pass. For CE, Gibbs’ inequality is cited; formal nonnegativity for CE/general score divergence is pending. The rank-correlation counterexample in Exp. 66 is numerically checked, Lean pending. The anonymous workshop-format draft’s conclusion begins on page 6 and continues onto page 7. The position-paper limit was four main-text pages; the November 27 workshop deadline passed without a submission. Whether to shorten the draft remains open.
> Sources at the reviewed revision:
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/paper_latex_and_notes/AAAI_2027_EvalAIScientists_JudgesKL/README.md
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/paper_latex_and_notes/AAAI_2027_EvalAIScientists_JudgesKL/7-discussion.tex
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/docs/LEAN_TODO.md
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/experiments/63_claim_checks_after_second_mega_qa_start_28Nov2026/README.md
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/experiments/64_systematic_2025_2026_judge_and_agent_audit_mechanisms_and_lean_proofs_start_28Nov2026/README.md
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/experiments/66_sampled_vs_mean_readout_rank_correlations_counterexample_start_28Nov2026/README.md

## Slide 13

- 13

- Correlation can rank judges by association.
- Proper scores evaluate their probability forecasts.

- Main takeaways from “Correlation Alone Does Not Identify a Judge's Conditional Rating Distribution”.

- 1 · Correlation alone cannot certify
- Equal item means tie on correlations and scalar MSE. The true law alone minimizes expected strictly proper loss.
- Only 5 of 49 audited works reported an item-level strictly proper score.

- 2 · Why: level & scale are invisible
- With positive variances, r² = 1 − minimum affine-refit MSE / Var(Y). Offsets and positive scales leave r unchanged.
- On DICES-350, judges forecast ≤ 24.0% “unsafe” vs. 32.7% for humans.

- 3 · What to report instead
- A bounded strictly proper score (Brier / RPS), base-rate skill, and estimated calibration error & resolution, beside correlation.
- One held-out rating per item gives an unbiased loss estimate. Rankings have sampling error.

- A judge can rank items correctly and still misstate how often people choose a rating.

- 4 · Boundary: an honest null
- No significant Pearson reversal. After recalibration, Pearson selection had lower mean regret in 20/20 cells (17 intervals below zero).
- Transferred maps scored worse than raw forecasts in 33/82 cases.

- MSE = mean squared error. RPS = ranked probability score. Regret comparison: Pearson vs. cross-validated calibrated proper risk; paired 95% intervals over splits.  ·  Source revision f63bc83.

- BACKUP · 1/5

> **Speaker notes:** BACKUP 1/5 — Main takeaways. (1) Identification: forecasts sharing conditional means tie on Pearson, Spearman, Kendall and scalar MSE; every strictly proper score ranks the true distribution strictly first in expected loss (Lean-checked per item for finite-category Brier and ordinal RPS; log-score propriety is cited). Practice audit: five of 49 purposively sampled works used item-level strictly proper scores. (2) Squared Pearson = 1 − best affine-refit mean squared error (MSE) / Var(Y), where Y is the human rating: Pearson is unchanged by shifts and positive rescaling; DICES-350 mean 'unsafe' forecasts ≤ 24.0% versus a 32.7% item-weighted human rate. (3) Protocol: bounded strictly proper score matched to label encoding, base-rate skill with item-clustered intervals, map-based estimates of calibration error and resolution, reported beside correlation; one held-out rating per item gives unbiased mean losses and ranks judges up to sampling error. (4) Boundary: preregistered tests found no significant Pearson/proper-score rank reversal among five frontier judges; after recalibration, selecting by Pearson had lower mean regret than cross-validated calibrated proper-risk selection in 20/20 dataset–budget settings (17 unadjusted paired 95% intervals wholly below zero); moved calibration maps are significantly worse than no calibration in 33/82.
> When the application reads a probability or applies an absolute threshold, the level of the forecast matters alongside the ordering. With finite samples, a strictly proper scoring rule does not guarantee that the observed ranking recovers the population optimum.
> Sources at the reviewed revision:
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/paper_latex_and_notes/AAAI_2027_EvalAIScientists_JudgesKL/1-abstract.tex
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/paper_latex_and_notes/AAAI_2027_EvalAIScientists_JudgesKL/7-discussion.tex
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/docs/notes/point2_support_27Nov2026/lean/Point2/Moments.lean
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/experiments/59_select_by_correlation_then_calibrate_vs_select_by_proper_score_start_28Nov2026/README.md

## Slide 14

- 14

- Result 1: in a controlled study, correlation keeps all
- five same-mean forecasts tied; proper scores find the oracle

- 256 replications per validation rating depth · 9 candidates · 96 training, 48 validation and 48 test items

- Cost of the tie
- Tied mixtures’ exact test CE spans 1.328–3.348 nats. Uniform tie-breaking averages 1.995 nats.
- Reversed conditional: identical marginals, but conditional KL 2.887 nats.
- Pearson r of the forecast mean is 1.0 with the true item mean and 0.786 with a future individual rating.
- The correlation depends on which human outcome is used.

- nMSE = mean squared error of ratings scaled to 0–1. KL = Kullback–Leibler divergence; lower CE and KL are better. The fixed-grid study completed all 5,376 selections. Paper, Table 1; Exp. 01.  ·  Source revision f63bc83.

| Selection criterion | 1 rating / item | 2 and 3 ratings, each |
| --- | --- | --- |
| Cross-entropy (CE) | 249 / 256 | 256 / 256 |
| Brier score | 245 / 256 | 256 / 256 |
| Ranked probability score (RPS) | 245 / 256 | 256 / 256 |
| Pearson, Spearman, Kendall, nMSE | Tie all 5 mixtures | Tie all 5 mixtures |

- BACKUP · 2/5

> **Speaker notes:** BACKUP 2/5 — Controlled identification (5-toy-counterexample.tex). With one rating, CE selects the oracle in 249/256 replications; Brier and RPS each in 245/256. All three proper losses select it in 256/256 two- and three-rating replications (which does not prove zero selection error beyond these replications). Pearson, Spearman, Kendall and nMSE retain all five mixture candidates in every replication (full tie set enumerated at tolerance 1e-12). Their exact test CE spans 1.328–3.348; uniform tie-breaking has expected CE 1.995; a tie policy that always picks the oracle attains 1.328, so superiority is not independent of tie policy.
> Reversed conditional: identical marginal probabilities but conditional KL 2.887 nats. The five mixtures have zero normalized mean bias, mean 0.5, normalized individual-rating mean absolute error 0.157; correlations with the population conditional mean are all one, but Pearson with a future individual rating is 0.786.
> Using one validation rating per item, the CE selector’s mean exact test cross-entropy was 1.331 nats [1.329, 1.334]. Brier and RPS selection each gave 1.333 nats [1.330, 1.336]. These are 95% Student-t Monte Carlo intervals over independent rating replications on fixed items. No hypothesis test was specified. The table reports a synthetic selection experiment rather than an inference about natural judges.
> Sources at the reviewed revision:
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/paper_latex_and_notes/AAAI_2027_EvalAIScientists_JudgesKL/5-toy-counterexample.tex
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/experiments/01_conditional_binomial_distribution_identification_start_08Nov2026/results/summary.json

## Slide 15

- 15

- Five frontier judges: near-equal majority agreement,
- different skill and no significant Pearson reversal

- Five frontier judges on two dialogue-safety sets and three natural language inference sets.

- Agreement ≠ skill
- Four judges agreed with the DICES-350 human majority on 80–82% of items but had negative raw skill.
- Astra minus Opus: +0.001 in majority agreement, −0.175 in normalized ranked probability score skill.

- Level is off
- All five judges forecast ≤ 24.0% unsafe on average. The item-weighted human rate was 32.7%.
- Absolute rate error exceeded 5 percentage points in 15/25 cells; the whole 95% interval exceeded 5 in 13/25.

- Judge rankings and selection
- Primary: no significant Pearson reversal. Secondary: two Holm-significant Spearman/Brier reversals.
- Pearson selection had lower mean regret in 20/20 cells; 17 intervals lay below zero.
- Transferred maps scored worse than raw forecasts in 33/82 cases.

- Agreement and correlation can look fine while forecasts miss the human rate.

- Skill = 1 − judge risk / base-rate risk (higher is better). Regret difference: Pearson selector minus cross-validated calibrated proper-risk selector; 95% paired intervals across splits. Exps. 46, 48, 58, 59, 61.  ·  Source revision f63bc83.

- BACKUP · 3/5

> **Speaker notes:** BACKUP 3/5 — Real frontier judges. On DICES-350 four judges with 80–82% top-1 agreement with the human majority are below the base rate in normalized-RPS skill; two judges whose agreement differs by 0.001 differ by 0.175 in it. Mean 'unsafe' forecasts at most 24.0% (13.8% for the four below base rate) vs a 32.7% item-weighted human rate; raw implied event rate off by more than 5 points (interval above 5) in 13 of 25 judge-set cells.
> Preregistered: no significant Pearson vs primary-proper-score rank reversal (nor top-1 agreement or kappa); the secondary comparison of Spearman and Brier skill gives two Holm-significant reversals (one pair, SNLI and MNLI). After recalibration, Pearson-based selection had lower mean regret than cross-validated calibrated proper-risk selection in 20/20 cells (17 unadjusted 95% intervals below zero for Pearson-selector minus cross-validated-selector regret; 4,000 bootstrap draws over 200 paired splits), against preregistered hypotheses; the proper-score selector was worse than a random pick in 11/20 (Exp. 61, post hoc); raw proper-score selection beat correlation on all eight DICES cells. Calibration maps moved across datasets/rubrics: reopen gap in 53/82, worse than none in 33, worse than in-domain in 78. DICES stands for Diversity in Conversational AI Evaluation for Safety. The three ChaosNLI benchmarks are Stanford, matched Multi-Genre and abductive natural language inference. Raw and calibrated risk use normalized ranked probability score on DICES and multiclass Brier on the inference sets.
> Sources at the reviewed revision:
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/experiments/46_real_llm_judge_rank_reversal_corr_vs_proper_scores_start_27Nov2026/ERRATUM_11-27-2026.md
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/experiments/48_calibration_under_dataset_rubric_and_rater_pool_shift_start_27Nov2026/README.md
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/experiments/58_pass_rate_decisions_raw_vs_hard_vs_calibrated_frontier_judges_start_28Nov2026/results/rates.csv
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/experiments/59_select_by_correlation_then_calibrate_vs_select_by_proper_score_start_28Nov2026/README.md
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/experiments/61_post_hoc_convention_and_comparator_checks_for_exps_58_59_60_start_28Nov2026/README.md

## Slide 16

- 16

- Cross-entropy often wins before calibration.
- On DICES, recalibration can favor the Pearson fit.

- Cross-entropy (CE) and Pearson fits, compared by held-out ranked probability score (RPS).

- Synthetic (4 targets, 100 seeds)
- With fixed ridge, CE had lower test RPS from 12 ratings on three targets. On the fourth, Pearson won through 96 ratings.
- At 2,048 tasks Pearson's RPS excess (0.025–0.095) exceeds even a constant forecast, at correlations 0.85–0.99.

- Real rating sets
- KonIQ, 2,015 test images: CE 0.1068 vs. Pearson 0.3072 RPS at 6,144 training ratings. Their test correlations were 0.645 and 0.685, respectively.
- Raw CE won from 4–8 ratings in 25/25 pairs. Recalibrated Pearson had lower mean RPS from 64 ratings on DICES-350 and 128 on DICES-990.

- Caveat
- Training and evaluation ask different questions
- CE fits probabilities; test RPS scores them. Across 16 linear-head views, the largest five-seed mean gap after calibration was 0.0024 RPS (0.0098 in base-rate skill).

- RPS is normalized to 0–1; lower is better. The DICES thresholds average five frozen judges at one training rating per item. Experiments 23, 28, 41 and 53.  ·  Source revision f63bc83.

- Fit judges to the target distribution with proper losses; evaluate them with proper scores.

- BACKUP · 4/5

> **Speaker notes:** BACKUP 4/5 — Training from sparse ratings. Synthetic (5b-learning-study.tex): in targets B, C, D (informative mean) the CE-trained judge has significantly lower held-out RPS than the Pearson-trained judge at every tested size from 12 ratings; Pearson training wins only in A (mean nearly constant) up to 96 ratings, with CE better from 192. At 2,048 tasks raw Pearson RPS excess (0.025, 0.095, 0.089, 0.052 across A–D) exceeds the constant forecast (0.010, 0.067, 0.064, 0.045) and CE (0.0007, 0.0037, 0.0032, 0.0028) despite correlations 0.85–0.99.
> KonIQ (Konstanz Natural Image Quality) uses image-disjoint train and test data. In the raw discrete search, CE first beat Pearson alone at 6 training ratings with one grade per image, including crossed resampling (12 at three grades per image). Beating both Pearson and uniform required 12 ratings, or 24 with crossed resampling. At 6,144 training ratings the 2,015 test images gave CE-fit RPS 0.1068, Pearson-fit RPS 0.3072; test Pearson r was 0.645 (CE) and 0.685 (Pearson). A four-bin calibrated Pearson fit scored 0.0922. For SummEval consistency, the unsmoothed raw comparison favored Pearson; an exploratory half-count per model grade reversed the raw comparison. Calibrated Pearson still beat the smoothed CE fit at 768 ratings (0.0552 vs 0.0900 RPS). Experiment 28 selected transformations of five frozen judges’ forecasts. In all 25 judge–dataset pairs, CE-fit beat uncalibrated Pearson-fit and uniform from 4–8 training ratings at one per item, or 10–20 at five per item. Against CE-fit, the separately calibrated Pearson-fit had lower five-judge mean test RPS from 64 ratings on DICES-350 and 128 on DICES-990 at one per item. These are different comparisons. The saved test-score tables establish those thresholds; the original held-out ratings were unavailable for fresh rescoring.
> The linear-head comparison is a separate study on seven datasets with 16 dataset/label views. CE had lower held-out normalized RPS before calibration in 15/16 views. After calibration, the largest five-seed mean advantage was 0.0024 in normalized RPS (Pearson-trained minus CE-trained loss) or 0.0098 in skill (CE-trained minus Pearson-trained skill). Both scores are evaluated on the same held-out ratings. These comparisons address how to train once a loss is chosen. DICES means Diversity in Conversational AI Evaluation for Safety; ChaosNLI concerns human disagreement on natural language inference.
> Sources at the reviewed revision:
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/paper_latex_and_notes/AAAI_2027_EvalAIScientists_JudgesKL/5b-learning-study.tex
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/experiments/23_public_ordinal_judge_ratings_and_label_cost_start_21Nov2026/RESULTS_11-21-2026.md
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/experiments/28_public_rating_sets_chaosnli_dices_frontier_judges_ce_vs_pearson_start_23Nov2026/QA_CORRECTIONS_11-26-2026.md
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/experiments/28_public_rating_sets_chaosnli_dices_frontier_judges_ce_vs_pearson_start_23Nov2026/results/scores_absolute.csv
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/experiments/41_output_space_k_sweep_g_d_study_sufficiency_and_label_dollars_start_27Nov2026/README.md
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/experiments/53_exp41_heads_as_skill_scores_with_item_bootstrap_cis_start_27Nov2026/README.md

## Slide 17

- 17

- Related work & novelty: the distributional target is
- established; we test the ruler used to validate judges

- Five literature streams cited in the paper, and what this paper adds to each.

| Stream | Prior work (as cited in the paper) | What is new here |
| --- | --- | --- |
| Human label variation | Pavlick & Kwiatkowski 2019; Plank 2022: the target is a distribution over ratings | Adopted, not claimed: the target is fixed as p*(r \| x, P, ρ) |
| Validating LLM judges | G-Eval (Liu et al. 2023): correlation; MT-Bench / Chatbot Arena (Zheng et al. 2023): agreement and judge biases | 29/30 direct-score or benchmark works without a broad distributional comparison report correlation; 5/49 works use an item-level strictly proper score |
| Distributional judging | Elangovan 2025 (binned JS); Li 2026 (vote-fraction MSE); Wang 2025 (Brier-type); Guerdan 2025 (KL, CE); Chen 2025 (KL); Lyu 2026 (RPS, Brier) | Preregistered judge comparisons, including the primary Pearson null |
| Proper scores & verification | Brier 1950; Epstein 1969; Gneiting & Raftery 2007; Murphy 1973, 1988; Bröcker 2009 | Finite-law Lean proofs for the mean-readout tie and the sampled Pearson comparison |
| Psychometrics & agreement | Cronbach & Meehl 1955; Lord & Novick 1968; Linacre 1989; Lin 1989; McGraw & Wong 1996 | Kept complementary; G-coefficients alone do not identify distributions |

- JS = Jensen–Shannon. MSE = mean squared error. KL = Kullback–Leibler divergence. CE = cross-entropy. RPS = ranked probability score. LLM = large language model. G-coefficients = generalizability coefficients. Paper bibliography.  ·  Source revision f63bc83.

- Contributions: practice audit · identification result (Lean-checked) · proper-score protocol · preregistered evidence on frontier judges

- BACKUP · 5/5

> **Speaker notes:** BACKUP 5/5 — Related work vs. novelty (all citations as in 2-introduction.tex, 3-problem.tex, 4-proposal.tex, 9c-appendix-calibration.tex; years from 00_main.bib).
> Human label variation: Pavlick, E. & Kwiatkowski, T. (2019) Inherent Disagreements in Human Textual Inferences (Transactions of the Association for Computational Linguistics); Plank, B. (2022) The 'Problem' of Human Label Variation (Empirical Methods in Natural Language Processing, EMNLP).
> Judge validation: Liu, Y. et al. (2023) G-Eval (EMNLP); Zheng, L. et al. (2023) Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena (Neural Information Processing Systems, Datasets and Benchmarks track).
> Elangovan et al., Beyond Correlation (International Conference on Learning Representations, 2025): Eq. 2 defines a binned Jensen–Shannon divergence, while Appendix A.7 implements the square-root distance; Experiment 65 reproduces the printed values with that distance. Li et al., Judging with Confidence (Findings of the Association for Computational Linguistics: EMNLP 2026): the preprint scores teacher-vote fractions; the proceedings also score human-vote fractions (Appendix D.5, Table 9, mean squared error 0.1029). Brier and logarithmic scores are separate reinforcement-learning rewards. Wang et al. (Findings of EMNLP 2025) use a Brier-type comparison. Guerdan et al. (NeurIPS 2025) use KL and cross-entropy, Chen et al. (NeurIPS 2025) use KL, and Lyu et al., Human-Residual Steering (arXiv:2610.37868, 2026 preprint), use annotation-level ordinal RPS and nominal Brier.
> Proper scores: Brier, G. W. (1950) Monthly Weather Review; Epstein, E. S. (1969) J. Applied Meteorology; Gneiting, T. & Raftery, A. E. (2007) Journal of the American Statistical Association; Murphy, A. H. (1973) vector partition; Murphy, A. H. (1988) Monthly Weather Review; Bröcker, J. (2009) reliability decomposition.
> Psychometrics & agreement: Cronbach, L. J. & Meehl, P. E. (1955) Psychological Bulletin; Lord, F. M. & Novick, M. R. (1968) Statistical theories of mental test scores; Linacre, J. M. (1989) Many-facet Rasch measurement (MESA Press); Lin, L. I-K. (1989) Biometrics; McGraw, K. O. & Wong, S. P. (1996) Psychological Methods.
> The authors write: ‘We adopt these scores; what we add is evidence on when they change conclusions about real judges, an identification analysis of correlation, and a practice audit.’ Experiment 67 counts 45/49 purposively audited works without item-level strictly proper human scores under frozen preprint coding, or 44/49 using Li’s proceedings version and holding all other codes fixed. Separately, Experiment 64 searched a 2025–2026 window. Its 60 coded papers were all from 2026. Of these, 57/60 (37/40 and 20/20 by stratum) lacked an item-level strictly proper human score. All four literature hypotheses were NOT_TESTED_AS_REGISTERED; these are descriptive counts. The nine Experiment 64 binary results are distinct from Point2’s finite-law correlation results. Experiment 66’s rank-correlation counterexample is numerically checked, Lean pending.
> Sources at the reviewed revision:
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/paper_latex_and_notes/AAAI_2027_EvalAIScientists_JudgesKL/00_main.bib
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/paper_latex_and_notes/AAAI_2027_EvalAIScientists_JudgesKL/11-supplementary-related-work.tex
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/experiments/43_llm_judge_validation_practice_survey_start_27Nov2026/README.md
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/experiments/64_systematic_2025_2026_judge_and_agent_audit_mechanisms_and_lean_proofs_start_28Nov2026/README.md
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/experiments/65_elangovan_table6_recompute_binned_jsd_and_alpha_start_28Nov2026/README.md
> https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/f63bc83a1bc0fea82c942f026656779e1664b63f/experiments/67_audit_item_level_strict_scores_against_human_ratings_counts_start_28Nov2026/README.md
