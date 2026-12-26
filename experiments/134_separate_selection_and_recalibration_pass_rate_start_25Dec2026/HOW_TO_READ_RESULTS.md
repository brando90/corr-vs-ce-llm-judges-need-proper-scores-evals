# Reading the separate recalibration experiment (12-25-2026)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/134_separate_selection_and_recalibration_pass_rate_start_25Dec2026/HOW_TO_READ_RESULTS.md>

**TLDR:** As of 12-25-2026, the [results](results.md) distinguish the quality of a selected judge, how much its selection criterion mattered, and the error in estimating a population pass rate. Each question has a different comparison.

## Three quantities in [the results file](results134.json)

1. **Absolute skill** measures the reduction in held-out normalized ranked probability score (RPS) relative to a constant forecast. For each vote, average squared error in cumulative probabilities over all cutpoints except the last. The loss is between zero and one, lower is better. Average votes within item, then items equally, then allocations. Skill of zero matches the constant, 100 is perfect, and negative values indicate higher loss. The constant uses 100 selection votes for the original forecast and all 200 available votes after recalibration.
2. **Paired gain** answers how much the selection criterion mattered. For each comparator, `gain_sp` subtracts test loss under RPS selection from test loss under that comparator, divides by the same constant test loss and multiplies by 100. Positive values favor RPS selection. Within each mode the denominator is shared across selectors. Look at raw losses when comparing modes, since the constant changes.
3. **Absolute pass-rate error** is the distance in percentage points between the average predicted probability of passing and the item-weighted share of passing test votes. Compute the absolute error within each allocation before averaging. The error lies between 0 and 100, lower is better. The two reported average pass rates can be close even when the average absolute error is large. Positive `pass_error_reduction_pp` means the RPS-selected judge has smaller error than that comparator.

## Scope and uncertainty

Each panel uses previously studied data. A common random allocation keeps selection, recalibration and test groups disjoint. Every method sees the same 100 selection votes. After selecting each judge, fit its probabilities using a separate 100 votes without changing judge identity. [The protocol](PROTOCOL.md) lists the nine candidate maps and tie rules. No test labels enter the selection or fitting decisions.

The `ci95` entries are pointwise percentile 95% intervals from 1,000 paired bootstrap samples of whole groups with 20 allocations per sample. The point estimates use 2,000 allocations of the full data. Repeated draws reuse the same people and items. The nine tests cover only the paired losses after recalibration. Analyze the remaining comparisons descriptively. The intervals omit new judges, new rater populations, and variation across new datasets.

HelpSteer2 has only 20 groups. Bootstrap samples often leave few distinct groups for testing. This is especially important for absolute pass-rate errors, which depend on test-set size. FRANK keeps all summaries of an article together, but forecasts on different articles may still depend on a shared judge call.
