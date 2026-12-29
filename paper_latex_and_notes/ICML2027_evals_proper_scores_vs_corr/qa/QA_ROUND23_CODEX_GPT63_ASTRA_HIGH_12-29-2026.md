# Round 23 adversarial audit — Wave 2, 12-29-2026

## 1. Overall verdict — **FAIL**

| Severity | Count |
|---|---:|
| **CRITICAL_BLOCKERS** | **2** |
| **MAJORS** | **8** |
| **MINORS** | **5** |
| **NITPICKS** | **2** |

**My recommendation as an International Conference on Machine Learning (ICML) Senior Area Chair is weak reject in the current form.** The underlying computational work is substantially stronger than the manuscript's interpretation of it.

The strongest positive finding is that I independently reproduced Experiment 147B's entire results file **byte-for-byte from the blinded supplement**, and compiled all seven Experiment 147A Lean declarations successfully.

The strongest negative finding is that the manuscript incorrectly converts **12 unfavorable experimental splits into ties**. The proposed submission disclosure also contains demonstrably inaccurate statements about preregistration.

Neither issue invalidates the underlying frozen experiment. Both must be corrected before submission.

### Audit provenance

- Inspected repository revision `059f9da` on `main`.
- Inspected preregistration revision `7394645` and registration pointer `b796080`.
- Inspected both manuscript editions and the actual 445-file review archive.
- Operated read-only throughout. No repository files, archives, or research artifacts were modified.

For compact, exact file references below, the following paths are relative to the repository root.

**`E/` — Experiment 147**

`experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/`

**`P/` — Manuscript**

`paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/`

*Correlation Cannot Certify an LLM Judge as a Forecaster of Human Ratings: Proper-Score Selection in Miscalibrated Judge Pools*

**`Z/` — Blinded supplement**

`/tmp/icml2027_review_supplement.zip`

## 2. Independent verification results

| Audit | Observed result | Verdict |
|---|---|---|
| Lean 4.36.0 compilation | 7/7 declarations, zero warnings, zero `sorry` | PASS |
| Axiom inspection | All seven use exactly `Classical.choice`, `Quot.sound`, `propext` | PASS |
| Numerical checker | 25,000/25,000 twice, byte-identical saved output | PASS with coverage qualification |
| Frozen SHA-256 checksums | 9/9 match both `7394645` and current checkout | PASS |
| Forecast chronology | Zero tracked forecasts at freeze, all 2,400 saved timestamps after freeze | PASS |
| Data preparation replay | Text cache, manifest and ratings reproduced byte-for-byte | PASS |
| Forecast validation | 2,400 unique valid forecasts across 12 judges | PASS |
| Automated experiment tests | 5/5 passed | PASS |
| Manuscript number checker | 800/800 passed | PASS with coverage gaps |
| Blinded archive analysis replay | Exact results-file match | PASS |
| Four-comparison Holm adjustment | Correct step-down implementation and reported values | PASS |
| Validation-only selection | No direct test-label selection leakage found | PASS |
| Primary prompt-cluster disjointness | 1,000/1,000 splits disjoint by country–prompt pair | PASS |
| Country/rater-disjoint analysis | 252/252 partitions disjoint by recorded rater, country and prompt identifiers | PASS |
| Fourteen-test verdict tally | 7 confirmed, 6 inconclusive, 1 refuted | PASS |
| Eight-page main body | Both editions finish Section 6 on page 8 | PASS |
| Review anonymity | Zero detected project identity or CodeSpec leaks | PASS |
| Preregistration disclosure | Material factual inaccuracies | **FAIL** |
| Scientific interpretation | Unsupported generalizations and incorrect split counts | **FAIL** |

The independently reproduced analysis output has SHA-256:

```text
96ee7e6658658a50a8fb81cfc02140041ad5ff3a191d023c93acbc41882d5ce4
```

The blinded review archive has SHA-256:

```text
5734c7b7552432d82b43929e009027da5d0fdb12775999f21a220c6b5c28f453
```

---

# 3. Itemized findings

## Critical blockers

### [B1] The proposed ICML disclosure makes false preregistration claims

**Priority [p 10/10]**

**Files**

- `P/ICML2027_PREREGISTRATION_AND_FORM_ANSWERS.md:10–15,19–29`
- `P/qa/HONEST_ICML2027_ASSESSMENT_12-29-2026.md:42`
- `P/sections/01_intro.tex:11`
- `experiments/92_main_hypothesis_verdict_nine_sets_strata_selection_h3_exp59_pathB_rerun_start_13Dec2026/PROTOCOL.md:3–8`
- `experiments/96_frontier_judge_confirmatory_extension_cli_verbalized_and_base_rate_restricted_start_14Dec2026/AMENDMENT_02.md:1–7`

**Verified discrepancy**

The proposed answer says all fourteen experiments locked their protocols, model rosters, settings and cryptographic registration manifests before forecast collection or scoring, with complete protocols and verification scripts in the anonymous archive.

This claim fails several direct checks.

- Experiment 92 explicitly reused previously inspected forecasts.
- Experiment 94 amended its protocol after elicitation began.
- Experiment 96 Amendment 02 fixed the primary pool after analysis jobs launched, before their outputs were inspected.
- Experiments 92, 94 and 96 have no `REGISTRATION.json` in their experiment directories.
- The review archive contains the named `PROTOCOL.md` files for only four of the fourteen headline studies, Experiments 94, 144, 146 and 147.
- The proposed future external registration says no forecasts have been generated or scored. That statement was applicable at Experiment 147's original Git freeze. It would be false as a description of a new deposit made now.

The draft also omits Experiment 147's additional fixed-split bootstrap requirement for the mean squared error (MSE) hypothesis at line 26.

**Concrete fix**

Replace the proposed disclosure with wording along these lines.

> Fourteen judge-selection evaluations were conducted under version-controlled analysis plans with study-specific degrees of prior exposure. Some evaluations reused existing forecasts or previously inspected datasets. We disclose protocol amendments and distinguish their timing relative to elicitation, scoring and inspection of results. Experiment 147 froze its nine designated inputs before forecast collection on December 29, 2026. Any subsequent public deposit documents that historical freeze retrospectively. The supplementary archive contains selected protocols, analysis code and reproducibility artifacts.

Preserve the original frozen files and publish a corrective disclosure separately. Include Experiment 96 Amendment 02 and an explicit inventory of available protocols.

I would **withhold submission** until this is fixed. I found no evidence that the Experiment 147 freeze itself was fabricated.

### [B2] The manuscript incorrectly reports 68 ties and conceals 12 negative splits

**Priority [p 10/10]**

**Files**

- `P/sections/04b_stress_tests.tex:52`
- `P/sections/D_individual.tex:220`
- `E/results.md:41`
- `README.md:42`
- `P/qa/HONEST_ICML2027_ASSESSMENT_12-29-2026.md:17,34`
- `E/scripts/analyze_exp147.py:131–147,542–546`

The manuscript repeatedly states that 932 of 1,000 splits favor normalized ranked probability score (nRPS) selection and the remaining 68 are ties.

I reran the frozen `evaluate_pool` function while recording its split-level arrays in memory. The resulting summary exactly matched the saved JSON.

| Pool-All nRPS versus MSE | Reported | Independently reproduced |
|---|---:|---:|
| Positive splits | 932 | 932 |
| Exactly tied splits | 68 | **56** |
| Negative splits | 0 implied | **12** |
| Total | 1,000 | 1,000 |

The negative split indices, using the script's zero-based indexing, are:

```text
27, 54, 73, 134, 221, 304, 381, 391, 400, 609, 621, 932
```

The worst split is **−1.3971 skill points**. Split 0 averaged **+11.4231 skill points** over its five draws. Only its first draw had the reported zero-valued fixed-split bootstrap comparison.

The manuscript also says MSE selected the same crowd-distribution judge across all five draws in the tied splits. My independent selection reconstruction found only 21 splits with that stronger property.

**Concrete fix**

Replace every occurrence with:

> Across 1,000 splits, 932 favored nRPS selection, 56 tied exactly, and 12 favored MSE selection. The inclusive two-sided Holm-adjusted split-tail statistic was 0.1379. On the separately designated first validation draw of split 0, both selectors chose the same judge.

Add `n_zero`, `n_negative`, and a split-level audit output in a disclosed analysis amendment. Preserve the frozen analyzer.

**The numerical estimate of +9.99 and the `NOT_CONFIRMED` verdict remain correct.**

---

## Major findings

### [M1] The correlation confirmation is much weaker statistically than the headline suggests

**Priority [p 10/10]**

**Files**

- `E/PREREG.md:126–137`
- `E/scripts/analyze_exp147.py:131–147,482–532,559–606`
- `E/results/exp147_results.json:270–313,403–483`
- `P/sections/04b_stress_tests.tex:52`
- `P/sections/D_individual.tex:218–223`

The four-test Holm-Bonferroni adjustment is programmed correctly. Its inputs are repeated-split tail proportions over the same 200 items.

The distinction matters because the independently reproduced uncertainty analyses tell materially different stories.

The metric below is held-out individual-rating nRPS, ranging from 0 to 1 with lower values better. Each skill point equals 1% of the corresponding validation-fitted constant's held-out risk. Positive differences favor nRPS selection.

| Comparator | Mean gain | Central 95% split range | Holm-adjusted split tail | Fixed split 0, draw 0 bootstrap | Joint bootstrap 95% range |
|---|---:|---:|---:|---:|---:|
| MSE | +9.99 | [0.00, 22.48] | 0.1379 | [0.00, 0.00] | [−4.24, 25.50] |
| Spearman | +17.72 | [3.41, 34.10] | 0.0080 | [0.00, 0.00] | [−2.32, 35.83] |
| Pearson | +21.67 | [4.26, 37.65] | 0.0120 | [0.00, 0.00] | [−1.57, 53.26] |
| Constant | −5.69 | [−11.05, −0.21] | 0.0879 | [−12.85, −0.57] | [−13.35, 2.78] |

The primary design used 1,000 country-stratified splits with five validation draws each. The fixed bootstrap used 10,000 test-prompt resamples. The joint bootstrap used 2,000 validation-and-test resamples.

**All four joint intervals include zero.** On the designated fixed draw, all four selectors chose Claude Opus 5.5's crowd-distribution forecast.

The appendix correctly qualifies split stability at line 222, but omits these unfavorable primary bootstrap results while emphasizing a favorable secondary-pool bootstrap.

**Concrete fix**

Retain `CONFIRMED` as the frozen decision-rule outcome. Print all four primary bootstrap results immediately beside it. Explicitly distinguish conditional split stability from population-level evidence.

I would not accept an unqualified statement of statistical superiority based on these split-tail values alone.

### [M2] The manuscript claims an MSE improvement and equivalence beyond the evidence

**Priority [p 10/10]**

**Files**

- `P/main.tex:75`
- `P/sections/04b_stress_tests.tex:50–52`
- `P/sections/06_limits.tex:15`
- `P/sections/D_individual.tex:203,220–224`
- `README.md:32,42`

The abstract states that proper selection improves on MSE in mixed pools and ties within distributional pools.

The frozen findings are:

| Candidate pool | Judges | Mean gain over MSE | Central 95% split range | Holm statistic |
|---|---:|---:|---:|---:|
| Pool-All | 12 | +9.99 | [0.00, 22.48] | 0.1379 |
| Pool-SimplexOnly | 8 | +0.40 | [−0.68, 1.88] | 0.9151 |
| Pool-CrowdOnly | 4 | +0.37 | [−0.74, 1.93] | 0.9411 |

The first comparison failed its preregistered confirmation rule. The latter two do not establish equivalence within a one-point margin.

The selectors disagreed on 19.18% and 19.32% of draws in the two distributional pools.

**Concrete fix**

Replace the abstract sentence with:

> In a mixed scalar-and-distributional pool, proper selection averaged 9.99 points less regret than mean squared error, without meeting the preregistered confirmation criterion. Differences were smaller in two distributional-only pools.

Replace “ties,” “converges,” and “exact resolution” throughout with measured descriptions of the observed differences unless an equivalence test supports the stronger language.

### [M3] The Lean statements are narrower than several mathematical claims

**Priority [p 9/10]**

**Files**

- `E/lean/MeanVsDist147.lean:29–41,81–117,229–242,292–306,358–364,397–405`
- `P/sections/02_theory.tex:12,36`
- `P/sections/A_appendix.tex:76,121`
- `P/sections/D_individual.tex:175`
- `E/README.md:3`

I independently compiled the source with the pinned Lean 4.36.0 executable, Mathlib revision `fc4f59e5`, and appended `#print axioms` commands.

**All seven declarations passed.** The following is the exact scope audit.

| Declaration, abbreviated | Assessment |
|---|---|
| `homoscedastic_affine_cdf_excess_eq_const_mul_mse` | Correct algebraic identity conditional on shared affine cumulative-distribution functions for forecasts **and targets**. The mean arguments are supplied separately. |
| `homoscedastic_location_family_same_strict_order` | Correct conditional ordering result with a positive squared-slope sum. |
| `polarized_k5_sharp_midpoint_worse_than_uniform_and_double_bayes` | Correct five-class concrete witness. |
| `strict_four_way_reversal_with_deployment_sign_flip` | Correct explicit four-item, three-class witness with squared Pearson correlation and strict rank-order comparisons. Exact numerical magnitudes are additionally checked by Python. |
| `finite_n_mse_vs_nrps_opposite_deployment_convergence` | Conditional algebraic consequence of assumed exponential error bounds. It does not itself derive concentration from a sampling model. |
| `matched_mean_k5_consensus_vs_polarized_any_mean_recal_lb` | Correct equal-input-mean collision result for the specified two-item target pair. |
| `mean_vs_dist_witness_satisfiable` | Establishes positive numerical parameters satisfying threshold conditions. It does not simultaneously instantiate all hypotheses of Theorems 1, 2, 5 and 6 as advertised. |

The class-count translation is correct. Lean uses `Fin (K+1)` for categories and `Fin K` for cutpoints. The manuscript uses \(K\) categories and \(K-1\) cutpoints.

**Concrete fix**

State the shared affine assumption explicitly for every candidate and the true target. Explicitly identify the mean arguments with expected grades and require nondegenerate slopes. Describe Theorem 5 as conditional on concentration bounds. Narrow the description of Theorem 7 or strengthen its statement.

Remove “exactly when” from `E/README.md:3`. The established sufficient condition is not a necessary-and-sufficient characterization.

### [M4] The numerical checker does not substantiate its advertised coverage

**Priority [p 9/10]**

**Files**

- `E/scripts/numerical_check_147.py:2–5,44–106,108–137,139–176`
- `E/results/numerical_check_147.json:3–22`
- `E/tests/test_exp147_guards.py:87–97`

Both numerical reruns passed and reproduced the saved maximum absolute error of approximately \(3.14\times10^{-18}\).

However, the reported 25,000 checks comprise:

| Component | Count |
|---|---:|
| Fixed five-class witness accounting | 4 |
| Fixed four-item witness accounting | 6 |
| Random affine-family instances | 10,000 |
| Random collision-bound instances | 7,500 |
| Random conditional concentration-bound instances | 7,490 |
| **Total** | **25,000** |

The affine-family sampler generates latent mean parameters and affine cumulative probabilities. It never reconstructs the corresponding probability mass functions and checks that their actual expected grades equal those parameters.

The script also does not explicitly test the seventh theorem's concrete parameter witness or all of the fourth theorem's rank-order conditions.

**Concrete fix**

Add named checks for each declaration, verify actual implied means and simplex validity, test the rank inversions explicitly, and distinguish randomized trials from fixed assertions. Record failures separately by theorem.

The current numerical execution claim is accurate. The complete-theorem-coverage claim is overstated.

### [M5] The claimed controlled ablation changes more than pool composition

**Priority [p 9/10]**

**Files**

- `E/scripts/analyze_exp147.py:385,419,1113–1177`
- `E/PREREG.md:141–146`
- `P/sections/D_individual.tex:203,221–223`

The three pools share outer splits and source items, but the analyzer uses different random seed offsets.

| Pool | Prompt-split offset | Country-split offset |
|---|---:|---:|
| All | 0 | 30 |
| SimplexOnly | 10 | 40 |
| CrowdOnly | 20 | 50 |

Consequently, corresponding pool comparisons use different sampled validation votes and bootstrap draws. The independently reproduced constant test losses also differ across these pools.

The number of candidates changes from 12 to 8 to 4. Prompt composition and search-space size therefore change together.

**Concrete fix**

Describe the existing analysis as a nested-pool sensitivity study. For a separately labeled robustness analysis, reuse identical validation vote arrays, tie-breaking streams and bootstrap indices across pools. Include size-matched candidate subsets and report paired changes in the MSE comparison.

This would substantially strengthen the mechanistic argument.

### [M6] Primary dependence is substantially greater than the prompt-disjoint description suggests

**Priority [p 9/10]**

**Files**

- `E/scripts/prepare_exp147.py:108–126,155–163`
- `E/scripts/analyze_exp147.py:331–362,482–496,1142–1155`
- `E/PREREG.md:117,133,145–146`
- `P/sections/D_individual.tex:177,203,223`
- `/tmp/cf_audit/acl2025.pdf`, pages 5 and 15, Appendix A.6

I independently enumerated the actual overlaps.

| Split design | Shared country–prompt identifiers | Shared countries | Shared recorded raters |
|---|---:|---:|---:|
| Primary, 1,000 splits | 0 | 10 | **89–90** |
| Country-disjoint, 252 partitions | 0 | 0 | 0 |

The source publication, *Towards Geo-Culturally Grounded LLM Generations*, arXiv:2502.13497, describes ten underlying questions adapted across ten cultures.

After normalizing country names in the cached prompts, I recovered exactly ten underlying templates. Of the 1,000 primary splits, 987 shared all ten templates between validation and test. The remaining 13 shared nine.

This is meaningful statistical dependence. I found no corresponding direct test-label access in the selection code.

**Concrete fix**

Explicitly distinguish country–prompt disjointness, template disjointness, and rater disjointness. Add a template-held-out sensitivity analysis and justify the inferential unit under repeated evaluator participation.

Also qualify the country analysis as disjoint by recorded country-scoped annotator identifiers. The hashing procedure incorporates country directly.

### [M7] The abstention comparator differs materially from Experiment 145

**Priority [p 9/10]**

**Files**

- `E/scripts/analyze_exp147.py:727–743,756–806,849–869`
- `E/scripts/prepare_exp147.py:155–158`
- `experiments/145_lean_winners_curse_abstention_theory_and_multisplit_nested_fallback_start_27Dec2026/scripts/run_exp145.py:262–272`
- `P/qa/HONEST_ICML2027_ASSESSMENT_12-29-2026.md:36`

Experiment 145 randomly permutes validation clusters for its 60/40 gate. Experiment 147 takes the first 30 sorted cluster identifiers.

Those identifiers are ordered by country.

I verified that **every** primary split therefore fits on China, Ethiopia, Greece, Indonesia, Iran and Mexico, and tests the acceptance decision on South Korea, Spain, the United Kingdom and the United States.

The repaired array indexing is correct. This deterministic country partition remains a material comparator difference.

The abstention results also require more candid reporting.

| Policy | Deployments | Deployments worse than constant |
|---|---:|---:|
| Zero-margin cross-validation | 372/500 | 284/372 |
| Bonferroni margin gate | 2/500 | **2/2** |
| 60/40 split | 93/500 | 75/93 |

The honest assessment describes the zero-margin policy as falsely deploying on 74.4% of draws. That percentage is its deployment frequency. Its conditional harmful-deployment proportion is 76.34%.

**Concrete fix**

Disclose the deterministic country partition, report both deployment and harmful-deployment frequencies, and add a randomized cluster-disjoint comparator as a separately versioned sensitivity analysis.

Characterize the result as near-total abstention with two harmful deployments. It provides little evidence about reliable positive deployment decisions.

### [M8] The experiment's interpretation guide contains materially incorrect results and procedures

**Priority [p 9/10]**

**Files**

- `E/HOW_TO_READ_RESULTS.md:13,21,44,56–59`
- `E/scripts/analyze_exp147.py:131–146,171–191,559–574,756–806,807–821,1179–1180`
- `E/results/exp147_results.json:86–89`

This document is included in the blinded archive.

| Quantity or procedure | Interpretation guide | Verified implementation |
|---|---|---|
| Uniform nRPS | 0.2389 | **0.1769** |
| Full-sample pooled constant nRPS | 0.2194 | **0.1559** |
| Leave-one-vote-out empirical risk | 0.1574 | **0.1494** |
| Bessel-corrected truthful risk | Conflated with leave-one-out | **0.1173** |
| Split-tail counting | Strict inequalities | Inclusive inequalities |
| Joint bootstrap votes | Redrawn | Original first-draw votes reused |
| Continuous recalibration | 200 splits | 100 splits, first draw |
| Abstention evaluation | 200 splits | 100 splits × 5 draws |
| Mean cumulative-logit fitting | Penalized negative log-likelihood, ridge 0.1 | Squared cumulative error, penalty 0.001 |
| Grid | 9 temperatures × 7 shifts, three folds | 7 slopes × 9 shifts, five folds |

The guide's strict-tail formula is particularly dangerous given the 56 exact ties in the MSE comparison.

**Concrete fix**

Regenerate the guide directly from the analysis implementation and archived results. Add automated checks for its baseline values, uncertainty definitions, fitting objectives and sample counts.

---

## Minor findings

### [m1] The original source rubric is inaccurately described as verbatim

**Priority [p 8/10]**

**Files:** `E/PREREG.md:33–41`, `E/scripts/elicit_exp147.py:74–82`, `/tmp/cf_audit/acl2025.pdf`, page 15, Appendix A.6.

The source study deliberately used an open interpretation of cultural familiarity. Experiment 147 supplies detailed category anchors, including cultural inaccuracies, fluency and authenticity.

**Fix:** Describe the prompt as an investigator-authored operationalization of the source question. Acknowledge possible mismatch between the judge rubric and the human annotation task.

### [m2] The supplement supports analysis replay but omits two frozen source scripts

**Priority [p 8/10]**

**Files:** `P/scripts/build_anonymous_supplement.py:517–548`, `P/scripts/build_review_supplement.py:654–661,814–830`, `Z/experiments/exp147/REGISTRATION.json:7–15`.

The archive contains seven of the nine frozen inputs. It omits:

```text
scripts/prepare_exp147.py
scripts/elicit_exp147.py
```

The saved registration manifest still references both. The archive's Lean report also points to `code/exp147_lean/`, while the actual proof resides in `experiments/exp147/lean/`.

I found zero project-commit leaks, author identifiers, raw cached stories or prompts, and CodeSpec markers in the review package. Third-party corpus, compiler and Mathlib Git revision identifiers remain. Literal zero Git hashes therefore fails, although the remaining identified hashes support dependency provenance.

**Fix:** Include sanitized preparation and elicitation sources with an explicit original-to-anonymous checksum mapping. Correct the Lean report path. Scope the anonymity claim to project-identifying hashes.

### [m3] The promised locked diagnostic hash verification is unenforced

**Priority [p 7/10]**

**Files:** `E/PREREG.md:154`, `E/scripts/analyze_exp147.py:1032–1053`, `E/results/exp147_results.json:1457–1468`.

The analyzer calculates the locked Experiment 116 model's checksum, but never compares it against an expected checksum. A missing model silently produces null predictions.

I independently confirmed that the actual model matches both the frozen-revision model and the recorded checksum.

**Fix:** Assert the expected digest before prediction and fail explicitly if the file is absent. Preserve the existing results.

### [m4] The honest assessment inflates scientific closure and venue certainty

**Priority [p 8/10]**

**Files:** `P/qa/HONEST_ICML2027_ASSESSMENT_12-29-2026.md:14–24,28–36`, `README.md:28,42`.

The assessment appropriately rejects Best Paper readiness. Its other claims are too strong.

- “100% machine-checked” exceeds the paper's own distinction between compiled lemmas and paper-level arguments.
- “Proves and confirms the exact scope limit” contradicts the failed primary MSE confirmation.
- “Only when” exceeds the three-pool design.
- The Transactions on Machine Learning Research (TMLR) estimate of 85–92% and “near-guaranteed acceptance” lack an empirical calibration source.
- The assessment characterizes abstention more favorably than the actual two harmful deployments warrant.

**Fix:** Downgrade these claims to conditional formal results, descriptive mechanism evidence, and explicitly subjective venue estimates.

### [m5] The seemingly strong automated checks miss consequential failure modes

**Priority [p 8/10]**

**Files:** `E/tests/test_exp147_guards.py:65–113`, `P/scripts/verify_numbers.py:1358–1386`.

The five tests pass. The 800 manuscript checks pass. Nevertheless, both suites miss the incorrect tie count, conflicting interpretation guide, complete-bootstrap reporting gap and overstatement of formal scope.

The experiment's Holm test also recomputes the adjustment using the same implementation under test.

**Fix:** Add independent expected-value checks, all-split sign accounting, frozen-manifest verification, validation-label perturbation tests and an archive-only execution test. Verify each reported number within its intended table row and surrounding claim.

---

## Nitpicks

### [n1] Incorrect zero-spread wording and simplex terminology

**Priority [p 5/10]**

**Files:** `P/sections/D_individual.tex:178,220`, `P/sections/06_limits.tex:15`, `E/scripts/elicit_exp147.py:123–131`.

The scalar embedding generally distributes mass over two adjacent grades. For Gemini's scalar forecasts, 187/200 have nonzero spread before smoothing.

**Fix:** Use “minimum-spread adjacent-grade embedding.” Use “five-category probability vector on the four-dimensional simplex” consistently.

### [n2] Ranked guide and case-sensitive links need cleanup

**Priority [p 4/10]**

**Files:** `README.md:36–76`, `E/README.md:8`, `experiments/README.md:3`.

I verified coverage of every existing numbered experiment from 00 through 147, including archived Experiments 12–14. Number 03 is unused.

The 20 impact ranks have non-increasing scores, with multiple tied scores. Several claimed full-folder references are wildcard abbreviations. The capitalized `RESULTS.md` reference does not correspond to the tracked lowercase `results.md`.

**Fix:** Describe the guide as descending impact tiers with ties. Replace wildcard entries with working links and correct the filename capitalization.

---

# 4. Manuscript and anonymity disposition

| Requirement | `main.pdf` | `review.pdf` |
|---|---|---|
| Total pages | 44 | 41 |
| Section 6 finishes on page 8 | Yes | Yes |
| Main-body lines on page 9 | 0 | 0 |
| Impact Statement starts on page 8 | Yes | Yes |
| Artificial intelligence disclosure fully on page 8 | No, two lines continue onto page 9 | Yes |
| Anonymous author metadata | Yes | Yes |
| CodeSpec visible | Yes, internal edition | **Zero detected** |

The review archive's `paper/main.pdf` is byte-identical to `P/review.pdf`.

The fourteen-test tally is internally consistent across the abstract, introduction, Table 1, Section 6 and `P/generated/numbers.json:306–320`.

| Verdict | Experiments | Count |
|---|---|---:|
| Confirmed | 94, 99, 100, 109, 112, 113A, 147 | 7 |
| Inconclusive | 92, 96, 98, 117, 144, 146 | 6 |
| Refuted | 114 | 1 |

The form lists the same fourteen studies. Its methodological provenance language requires the corrections in B1.

I also checked the Cultural Familiarity bibliography entry at `P/refs.bib:455–462` against the locally available source publication.

**Submission package disposition:** The review edition passes the requested page-boundary and detected-anonymity checks. The scientific and disclosure blockers prevent an overall submission-ready verdict.

I did not independently certify the current official ICML submission-form wording or external registration status. The requested disk-only audit provides no authoritative copy of the live submission form.

---

# 5. Candid ICML 2027 Senior Area Chair calibration

## Current submission

| Assessment | My estimate |
|---|---:|
| **Overall scientific score** | **2.8/5.0** |
| **Equivalent score** | **5.6/10** |
| Recommendation | Weak reject |
| ICML acceptance | **25–35%** |
| Spotlight | **2–4%** |
| Oral | **0.3–0.8%** |
| Best Paper Award | **Below 0.05%** |
| TMLR eventual acceptance with revision | **60–75%** |

These are subjective reviewer judgments based on the inspected manuscript and artifacts. They are not statistically calibrated venue forecasts.

### After resolving the substantive findings

I would raise the paper to approximately **3.5/5.0, or 7.0/10**, with an estimated **45–60% ICML acceptance probability**.

The paper has real strengths worth preserving:

- A meaningful distinction between rating-distribution forecasting and scalar association.
- Reproducible formal counterexamples.
- Extensive evaluation on actual multi-annotator data.
- Explicit refutations and inconclusive outcomes.
- A practically important demonstration that winning a judge-selection comparison can still leave the chosen judge worse than a constant.

## The two remaining scientific limits for the human authors

### 1. Demonstrate a genuine distributional advantage beyond mean prediction

**[p 10/10]**

Experiment 147's most interesting comparison remains unconfirmed. Excluding scalar embeddings reduces the observed advantage over MSE to +0.40 and +0.37 points. Mean-only recalibration also removes the observed advantage.

The decisive additional test would use a fresh dataset with heterogeneous human disagreement, matched candidate-pool sizes, identical validation draws, and competitive mean-to-distribution recalibration. The primary endpoint should require a material held-out gain over the recalibrated mean baseline and the constant.

A positive result would materially change my novelty assessment. An inconclusive result would support a narrower, still useful paper about calibration-sensitive selection.

### 2. Establish generalization beyond repeated partitions of the same ratings

**[p 10/10]**

The large correlation gains are real outputs of the frozen procedure. Their evidential strength is limited by shared prompts, shared evaluators, repeated data reuse and selection uncertainty.

The most persuasive improvement would be a preregistered evaluation on genuinely independent template families and evaluator populations, with all joint uncertainty results reported regardless of direction.

The human authors should also simplify the manuscript around one defensible conclusion:

> Correlation alone cannot certify a judge's rating-distribution forecasts. Proper-score selection can substantially improve relative performance in miscalibrated pools, but its advantage over competitive mean-based procedures and its absolute deployment value remain empirical questions.

That is a credible methodological contribution. The current evidence does not establish the stronger claim of a complete theoretical and empirical resolution.

**TLDR-end:** [Judge evaluation, Round 23] **FAIL — 2 critical blockers, 8 majors, 5 minors, 2 nitpicks.** All seven Lean declarations compiled, all nine frozen checksums matched, and the blinded analysis reproduced exactly. Correct the false preregistration disclosure and the 68-tie claim first. Current assessment **5.6/10**, with a plausible **7.0/10** after substantive corrections. No files modified.