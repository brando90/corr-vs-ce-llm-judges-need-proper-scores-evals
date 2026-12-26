# Comparing a selected judge with a constant before deployment (12-26-2026)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/137_cross_validated_constant_fallback_start_26Dec2026/PROTOCOL.md>

**TLDR:** Compare four validation rules with and without a common fallback to a constant forecast. Each gets 100 individual ratings. Measure loss and discrimination on the same held-out groups for all policies.

As of 12-26-2026, this is exploratory. Earlier results including Experiments 94, 112, 113A, 117 and 132–136 are known. The historical pools include a weak open-weight panel and three frontier panels. No new forecasts, model training, human collection or eligibility screening by test performance. This does not replicate the other three weak open-weight studies or add independent panels.

## Frozen inputs

| Source | Data | Groups | Eligible judges | Event for discrimination |
|---|---|---|---:|---|
| 94 Humicroedit | 3,024 edits | 1,031 normalized original headlines | 7 | Funniness ≥2 of 0–3 |
| 112 HelpSteer2 | 480 responses | 20 planned blocks of 24, with nested prompts | 5 | Helpfulness ≥3 of 0–4 |
| 117 HelpSteer3 | 480 pairs | 80 logged batches of six | 6 | Displayed B preferred, grade ≥4 of 0–6, ties included as nonpasses |
| 113A FRANK | 594 summaries | 198 articles of three summaries | 6 | Factual grade 1 of 0–1 |

Use the public numeric inputs and source grouping in Experiment 132A and the three readers in 134, retaining the original probability floor of one millionth and uniform replacements for 12 HelpSteer3 and 18 FRANK missing forecasts. HelpSteer2 excludes incomplete Opus. Verify input hashes. FRANK articles can share elicitation batches. All 33 batches connect via articles, so grouping by both cannot retain every row. These are the frontier FRANK forecasts, distinct from the open-weight panel in Experiment 109.

## Split and budget

For each source number n, spawn three independent NumPy streams from SeedSequence([20261231, n]) for the split, validation draws and bootstrap. Permute sorted unique group labels once, assign the first floor of half the groups to validation and the rest to test. Preserve every group intact. Report the realized item counts. Use 2,000 draws of 100 distinct validation items uniformly without replacement with one uniformly sampled recorded ballot per item. Each draw pairs every rule and fallback on the identical items and votes. Do not spend extra labels on calibration or the constant.

For each draw use the Experiment 133 sampler to randomly allocate the represented validation groups among five folds. For each fold, fit all candidates on the other four folds, minimizing normalized ranked probability score (RPS) over the nine Experiment 133 cumulative-logit maps. Use slopes 0.5, 1 and 2 crossed with shifts −0.5, 0 and 0.5, applied equally at all cutpoints. Break exact map ties by identity first then lexicographic order. Fit a constant to the vote frequencies on the same training folds with the same probability floor. Keep forecasts on the excluded groups only. For a parallel raw control, use each unmodified judge and the same out-of-fold constant.

## Select and decide

Pool the 100 out-of-fold forecasts per judge. Search all eligible judges by minimum mean normalized RPS, minimum squared error of expected grade, maximum Spearman or maximum Pearson correlation between expected grade and individual rating. Use average ranks, exclude constant inputs with standard deviation below 1e-12, and treat all judges as eligible if all correlations are undefined. Use shared uniform priorities for ties within 1e-12.

For each selector deploy the chosen judge only if its out-of-fold mean RPS is below the constant's by more than 1e-12. Otherwise use the constant. Never substitute a second judge. Include the unguarded version of each selector and always using the constant. On the calibrated arm refit the selected map on all 100 ratings by the same grid search. All constant deployments use the same full 100-vote marginal. Test outcomes play no role in these choices. The same out-of-fold votes serve selection and the deployment decision, so the comparison can still favor a validation winner by chance.

## Outcomes

Normalized RPS averages squared cumulative probability errors over nonterminal cutpoints against one observed rating, from 0 to 1, lower better. Average over votes within test item, then equally over items, then draws. Skill in points is 100 times one minus mean loss divided by the matched constant's mean loss. A paired gain is comparator loss minus target loss, divided by that same constant loss and multiplied by 100. Positive favors the target.

For each policy report held-out loss, skill, selection and deployment counts, identity and nonidentity calibration choices, ties, undefined fallbacks, missing forecasts and the fraction of draws deploying a judge. Count retained judges that lose to the matched constant and rejected judges that would have won, using per-draw test losses with tolerance 1e-12. Report judge switches relative to RPS selection and whether those decisions improve or harm test loss. Keep every failure.

Report descriptive discrimination using area under the receiver operating characteristic curve (AUC) for the fixed event, ranking by its predicted probability. Each test item contributes its fraction of positive votes as positive mass and the complementary fraction as negative mass. Compare draws from these two weighted distributions including same-item pairs. Award half for ties. A constant gets 0.5 when both classes occur. Mark undefined if a class is absent. Report mean AUC over draws for the whole policy, including fallbacks. Also report mean absolute error in percentage points between predicted and observed test event rates, taking the absolute value inside each draw.

## Paired inference

The target is RPS selection with cross-validated recalibration and fallback. Compare it with (1) the same recalibrated selector without fallback, (2) always using the constant and (3–5) each of the other three selectors with the same recalibration and fallback. Holm-adjust all 20 tests together, retaining exact ties. Compare the target descriptively with raw selection with and without fallback. No other primary comparisons. A positive finding requires a positive gain and adjusted p below 0.05.

Condition on the fixed split and 2,000 validation draws. Resample the whole test groups with replacement 10,000 times, paired across all policies. Give all items in a group its multiplicity, preserving equal item weight despite unequal headline sizes. Recompute ratios from replicate means. Report pointwise percentile 95% intervals for losses, skills and paired gains. Use two-sided inclusive bootstrap tails with plus-one correction, twice the smaller tail capped at one. No inference over alternative splits, new populations, rating collection or model rosters. Report only descriptive discrimination, event errors and draw frequencies. Run twice, verify output hashes and test scalar scoring, grouped calibration, fallback and inference.
