# Choosing a judge with 100 votes on 50 or 100 items (12-25-2026)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/135_two_vote_mean_correlation_at_fixed_budget_start_25Dec2026/results.md>

**Status** DONE · **Last updated** 12-25-2026 · [Google results document](https://docs.google.com/document/d/1af3MwHGg39cnNmz0AlImWN6hjuOTVz6n6PErXg2lFLo/edit)

As of 12-25-2026, selecting a judge by normalized ranked probability score (RPS) on 100 singly rated items gave lower mean test loss in all six comparisons with correlation on 50 two-vote means. **Three of six met the prespecified significance criterion**, both correlations on HelpSteer2 and Spearman on FRANK. The study reused previously examined ratings and forecasts. The results are exploratory.

## Comparing policies at equal cost

Both selected judges are scored by normalized RPS on the same test items. For each vote, average squared cumulative probability errors across nonterminal cutpoints. This loss ranges from 0 to 1, lower is better. We average votes within each item, items equally and then allocations.

Gain subtracts the RPS-selected judge's test loss from that of the correlation-selected judge. Divide by the mean test loss of the constant forecast estimated from 100 singly rated validation items and multiply by 100. Positive points favor RPS selection. Brackets give paired pointwise 95% intervals.

| Panel | Correlation on two-vote means | Constant loss | Correlation-selected test loss | RPS-selected test loss | Gain in reference points [95% interval] | Holm-adjusted p |
|---|---|---:|---:|---:|---:|---:|
| HelpSteer2 | Spearman | 0.17715 | 0.16283 | 0.14938 | +7.59 [3.22, 12.23] | 0.0120 |
| HelpSteer2 | Pearson | 0.17715 | 0.15888 | 0.14938 | +5.36 [1.48, 9.66] | 0.0240 |
| HelpSteer3 | Spearman | 0.19972 | 0.13143 | 0.12873 | +1.35 [−0.49, 3.92] | 0.3037 |
| HelpSteer3 | Pearson | 0.19972 | 0.13103 | 0.12873 | +1.15 [−0.66, 3.30] | 0.3037 |
| FRANK | Spearman | 0.25269 | 0.17139 | 0.16040 | +4.35 [1.47, 7.65] | 0.0200 |
| FRANK | Pearson | 0.25269 | 0.16812 | 0.16040 | +3.06 [0.43, 5.67] | 0.0539 |

The [protocol fixed before analysis](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/commit/cf7a218) requires a positive gain and adjusted p below 0.05. We used a two-sided zero-gain bootstrap tail test with inclusive tails and plus-one correction, followed by Holm across the six rows. The FRANK Pearson comparison falls short after adjustment despite its positive pointwise interval.

## Separating criterion from coverage

Here both selectors receive identical votes. The reported gain again subtracts test normalized ranked probability score (RPS) under RPS selection from the same loss under correlation selection. Positive points favor RPS selection. Both allocations use the same constant reference as the main comparison. Intervals are descriptive.

| Panel | Correlation | Both use 100 items with one vote [95% interval] | Both use 50 items with two votes [95% interval] |
|---|---|---:|---:|
| HelpSteer2 | Spearman | +7.22 [2.82, 12.10] | +7.28 [3.18, 11.60] |
| HelpSteer2 | Pearson | +4.50 [1.20, 8.83] | +5.05 [1.41, 9.07] |
| HelpSteer3 | Spearman | +0.65 [−0.89, 2.28] | +0.86 [−0.82, 2.80] |
| HelpSteer3 | Pearson | +0.43 [−0.97, 1.77] | +0.66 [−0.88, 2.35] |
| FRANK | Spearman | +4.35 [1.63, 7.53] | +4.19 [1.46, 7.45] |
| FRANK | Pearson | +2.84 [0.68, 5.23] | +2.90 [0.79, 5.23] |

For a fixed selector, changing coverage gave less conclusive results. All nine paired intervals for the 50-item loss minus the 100-item loss included zero. With RPS selection these changes were +0.32 [−1.30, 2.21] on HelpSteer2, +0.50 [−0.97, 2.41] on HelpSteer3 and +0.16 [−1.51, 1.80] on FRANK. Positive values favor more distinct items. [The full output](results135.json) includes the other six changes and all raw risks. The study does not establish a preferred allocation.

## Data and selection

We repeated the original [Experiment 134](../134_separate_selection_and_recalibration_pass_rate_start_25Dec2026/results.md) partitions, leaving its recalibration groups unused. The test groups were disjoint from validation within each allocation. No judge training, recalibration or test-based screening took place.

| Previously studied panel | Items and votes | Eligible judges | Validation groups | Test groups and items per allocation | Equal grades in 100,000 sampled pairs |
|---|---|---:|---:|---|---:|
| HelpSteer2 helpfulness | 480 responses, 1,692 votes | 5 | 5 blocks | 10 blocks, 240 responses | 46,448 |
| HelpSteer3 preference | 480 pairs, 1,440 votes | 6 | 17 batches | 46 batches, 276 pairs | 60,056 |
| FRANK factuality | 594 summaries, 1,782 votes | 6 | 34 articles | 130 articles, 390 summaries | 71,912 |

Every item had at least two votes. HelpSteer2 had 22 items with two, 312 with three, 18 with four and 128 with five. HelpSteer3 and FRANK each had three per item. For each of 2,000 validation allocations we sampled one vote on each of 100 distinct items. We kept the first 50 items and their votes, then sampled a second vote per retained item without replacement. Equal grades count if two separate records support them. HelpSteer supplies histograms, so we cannot verify different people. FRANK counts derive from three annotator keys. The pairs above repeat existing data.

Selection was exhaustive among all eligible frozen judges. We minimized average RPS over individual ratings or maximized Pearson or Spearman correlation between expected ratings and item means. Spearman used average ranks. There was one Spearman selection tie on HelpSteer3 with one vote per item and no all-undefined fallbacks in the full-data allocations. We used the five original complete HelpSteer2 judges, and retained uniform forecasts for 12 missing entries on HelpSteer3 and 18 on FRANK.

## Uncertainty and verification

Pointwise 95% percentile intervals use 1,000 whole-group bootstrap samples, each with 20 repeated paired allocations and all test multiplicities retained. The minimum, median and maximum numbers of distinct test groups were 1, 3 and 8 for HelpSteer2, 9, 17 and 26 for HelpSteer3, and 42, 57 and 69 for FRANK. We redrew 41 infeasible HelpSteer2 samples to preserve the original budgets and a nonempty test set. The small number of distinct HelpSteer2 groups limits precision. FRANK groups by article, and dependence from multiple articles in one judge call may remain.

| Phase | Status | Evidence |
|---|---|---|
| Freeze | DONE | [Protocol](PROTOCOL.md) and unchanged Experiment 134 input hashes |
| Matched controls | DONE | [Analysis](run135.py) reproduced original one-vote selection counts, mean losses and interval endpoints within 1e-12 |
| Verification | DONE | Two byte-identical runs and five passing [tests](test135.py), including direct per-vote replays on all three panels |

The result's SHA-256 digest is `92408c21c347156d0198b6280645504c517a0ad48e6a02e8a11c8743ed4d76b6`.

[Reproduction commands](README.md) · [Reading guide](HOW_TO_READ_RESULTS.md)

**TLDR-end:** [corr-vs-ce: ICML 2027 readiness] The two-vote correlation baseline left three of six comparisons significant after adjustment. No within-selector coverage comparison excluded zero.
