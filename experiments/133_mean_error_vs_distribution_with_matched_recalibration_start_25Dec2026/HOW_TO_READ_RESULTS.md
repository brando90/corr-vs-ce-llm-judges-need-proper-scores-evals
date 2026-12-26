# How to read Experiment 133 (12-25-2026)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/133_mean_error_vs_distribution_with_matched_recalibration_start_25Dec2026/HOW_TO_READ_RESULTS.md>

**TLDR:** As of 12-25-2026 the [four comparisons](results.md) ask whether selecting on the entire rating distribution helps beyond selecting on mean squared error. Read the difference and its interval together.

## Follow a comparison

1. Choose a dataset in [results133.json](results133.json). HelpSteer2 uses five judges on helpfulness ratings from 0 to 4. HelpSteer3 uses six judges on preference ratings from 0 to 6. The labels were available to earlier studies. Each dataset has 240 validation items and 240 test items with disjoint prompts and blocks.
2. Choose `as_is` for the original forecasts or `recalibrated` for the same nine possible adjustments per judge. The latter uses five validation folds grouped by block. Both selectors see the same adjusted forecast for each judge. [The protocol](PROTOCOL.md) gives the full search and tie rules.
3. Compare `mean_error.risk` and `distribution.risk`. Both report **test normalized ranked probability score**, the average squared error of predicted cumulative probabilities against an individual rating across all nonterminal cutpoints. It ranges from 0 to 1, lower is better. Average votes within item, then items equally, then validation draws.
4. Read `gain_sp` as 100 times the first loss minus the second, divided by the test loss of a constant forecast fitted to each draw's 100 validation votes. The ratio uses averages across draws. A gain of one point saves one percent of this reference loss. Positive favors distributional selection.
5. Read `ci95_sp` as a pointwise 95% percentile interval from 10,000 paired resamples of whole test blocks. The two-sided zero-difference test uses inclusive tails with a plus-one correction. `p_holm` adjusts across four comparisons. A positive finding requires positive gain and adjusted p below 0.05. Consistency requires four such findings.

## Check what was selected

The `judges` list gives the order of selection counts, missing forecasts and grid counts. Each selector chooses exactly one judge per draw. The `agreement_count` counts identical choices out of 2,000 draws. These draws repeatedly use the same validation items. Test uncertainty conditions on the split, judge pool and validation draws. Only ten test blocks contribute on HelpSteer2.

For the secondary target, `normalized_vote_mse` measures squared error of the expected rating against each test vote. The separate `normalized_item_mean_mse` compares against the item's empirical mean. Both divide by the squared rating range, run from 0 to 1 and favor smaller values. Both are descriptive.
