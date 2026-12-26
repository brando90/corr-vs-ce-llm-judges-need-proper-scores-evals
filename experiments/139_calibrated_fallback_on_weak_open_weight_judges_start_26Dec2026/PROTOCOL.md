# Cross-validated deployment on three previously examined open-weight panels (12-26-2026)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/139_calibrated_fallback_on_weak_open_weight_judges_start_26Dec2026/PROTOCOL.md>

**TLDR:** Apply the Experiment 137 fallback unchanged to the three other historical panels on which the raw open-weight judges trailed the constant. Compare forecast loss and discrimination against both always deploying the selected judge and always using the constant.

As of 12-26-2026 the original results and Experiment 137 are known. These panels were chosen because of their historical weakness. This is a prespecified exploratory reanalysis. It leaves all historical protocols and decisions intact. It cannot estimate how often fallback helps across new pools. Only the two multi-vote panels support new empirical comparisons. The single-vote diagnostic remains separate.

## Panels and inputs

Use the seven original open-weight judges in the frozen model order. Include every primary analysis item and exclude the pilot, with no judge or item selected by new test performance. Do not use the 109 alternative grammar rule or unanimous subset. Match task identifiers exactly, reject duplicates, incomplete or nonfinite forecasts and negative counts, check the original model revisions and status records, and check the archived primary input digests as described in the [README](README.md). Apply the original affine probability floor of one millionth once to each raw forecast.

| Source | Analysis items | Source groups | Votes | Label order and event |
|---|---:|---:|---:|---|
| 100 XSumFaith | 1,494 flagged summaries | 396 articles | 4,473 | Nonfactual, factual. Event is factual |
| 109 FRANK | 990 summaries | 198 articles | 2,970 | Nonfactual, factual. Event is factual |
| 99 Chatbot Arena diagnostic | 4,800 battles | 4,800 prompts | 4,800 | Left, tie or both bad, right. Event is a right win |

XSumFaith covers hallucination-flagged summaries only, with two or three recorded votes each. FRANK counts three annotator keys and treats any sentence error including grammar as a negative vote for that summary. The inherited prompt mentions a one-sentence summary even on longer FRANK examples. The frontier FRANK forecasts in Experiment 137 cover some of these same sources. Arena has one recorded preference per prompt and cannot measure within-item disagreement.

## Frozen choices

Use the existing [Experiment 137](../137_cross_validated_constant_fallback_start_26Dec2026/PROTOCOL.md) procedure, including its nine calibration maps, tie rules and 100-vote budget. Order the analysis items by identifier. For each source n spawn three NumPy streams with SeedSequence([20261231, n]) for the split, validation and test bootstrap. Permute sorted unique groups once, allocate half to validation and half to test, and keep sources intact throughout. Report the observed validation and test sizes.

For each of 2,000 draws sample 100 distinct validation items uniformly without replacement and one uniformly selected observed vote per item. All policies share these votes. Allocate represented validation groups to five folds by random permutation modulo five. For each fold fit all judges and the constant on the other four folds. Choose each judge's cumulative-logit map by lowest individual-vote normalized ranked probability score (RPS), exhaustively crossing slopes 0.5, 1 and 2 with shifts −0.5, 0 and 0.5. Prefer identity then lexicographic order for exact ties. The constant uses vote frequencies after the same probability floor.

Pool out-of-fold forecasts. Exhaustively select among the seven judges by minimum RPS, minimum squared error of expected grade, or maximum Spearman or Pearson correlation between expected grade and the observed vote. Use average ranks, exclude constant correlations at standard deviation below 1e−12, allow all candidates when none is defined and resolve ties within 1e−12 by shared uniform priorities. Use the selected judge only if its out-of-fold RPS improves on the out-of-fold constant by more than 1e−12. Otherwise deploy the constant. Refit on all 100 votes for test predictions. Repeat with raw judges and the same out-of-fold constant. Keep the ungated counterpart of every policy and an always-constant control.

## Comparisons and uncertainty

Normalized RPS is the mean squared error of cumulative probabilities over nonterminal cutpoints, from 0 to 1, lower better. Average individual test vote losses within item, equally across items and then over validation draws. Absolute skill is 100 times the fraction of constant loss saved. Gain is comparator loss minus target loss, multiplied by 100 and divided by mean test loss of the matched constant. Positive favors the target.

The target selects by RPS with cross-validated calibration and fallback. Compare it with the same selector without fallback, always using the constant, and each of the other three selectors with identical calibration and fallback. Apply Holm adjustment across all ten multi-vote tests, including exact ties for binary outcomes. Adjust the five single-vote Arena diagnostics separately. Do not pool the families or combine these results with Experiment 137's tests. Comparisons with the raw RPS selector, with or without fallback, are descriptive.

Condition on each fixed split and its 2,000 validation draws. Resample whole test groups with replacement 10,000 times, paired across policies. Preserve item weight and group multiplicity. Recompute ratios from each replicate's mean losses. Report paired pointwise 95% percentile intervals and two-sided bootstrap tail estimates using twice the smaller inclusive tail with a plus-one correction capped at one. A positive comparison needs positive gain and adjusted p below 0.05. Retain all nulls and reversals. An Arena flag has diagnostic status only.

Report selection and retention counts, calibration choices, ties, undefined selectors, judge changes, switches that help or harm, rejected judges that would have beaten the constant and accepted judges that lost to it. Use 1e−12 tolerance for per-draw loss comparisons. Report descriptive area under the receiver operating characteristic curve for the stated event, weighting each item by its positive and negative vote fractions. Allow same-item pairs, half credit for ties, 0.5 for a constant with both classes and undefined if either class is absent. Also report mean absolute error in test event rates in percentage points, taking absolute values within draw. Repeat the full run twice and compare the aggregate files. Record failures without replacing a failed panel or redefining the families.
