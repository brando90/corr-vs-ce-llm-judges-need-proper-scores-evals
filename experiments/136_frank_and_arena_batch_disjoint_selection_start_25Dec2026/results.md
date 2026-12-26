# Holding out complete judge batches and source items (12-25-2026)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/136_frank_and_arena_batch_disjoint_selection_start_25Dec2026/results.md>

**Status** DONE · **Last updated** 12-25-2026 · [Google results document](https://docs.google.com/document/d/1af3MwHGg39cnNmz0AlImWN6hjuOTVz6n6PErXg2lFLo/edit)

As of 12-25-2026, the judge selected by normalized ranked probability score (RPS) had lower mean test loss than the correlation-selected judge in all six FRANK comparisons. **Three of six passed the adjusted threshold. Neither Arena comparison did.** This exploratory analysis reuses known ratings and forecasts. The [protocol](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/commit/14a6703) fixed the analyses before the new outcome calculation.

## Can we separate batches and source items?

We joined batches that shared a prompt or article, including indirect links. Keeping every row requires keeping each connected component together. Forecast records include incomplete judges. An explicit batch identifier permits checking a record against its manifest.

| Original panel | Items | Prompt or article groups | Batches × size | Connected components | Forecast records | Explicit batch identifiers | Mismatches |
|---|---:|---:|---:|---:|---:|---:|---:|
| 112 HelpSteer2 | 480 | 240 | 20 × 24 | 20 | 2,832 | 0 | Unavailable |
| 113A FRANK | 594 | 198 | 33 × 18 | 1 | 3,546 | 0 | Unavailable |
| 114 Chatbot Arena | 540 | 540 | 30 × 18 | 30 | 2,519 | 2,519 | 0 |
| 117 HelpSteer3 | 480 | 480 | 80 × 6 | 80 | 2,868 | 2,868 | 0 |

Experiments 134 and 135 already held out complete HelpSteer blocks. We reconstructed the planned blocks for 112 from manifest order and for 113A from the original shuffles. The records cannot establish every request's exact composition. One record in 112 and 180 in 113A came from retries. FRANK's three summaries of each article connect three different batches. A joint split using all summaries is impossible. Instead we analyzed each stratum on its own, using one summary per article. All three strata reuse the same articles and cannot be counted as independent replications.

## Test loss after choosing among frozen judges

Each FRANK stratum has 11 batches. Six batches supply 108 validation items and five supply 90 test items. We use three factuality votes per test summary. Arena has 15 batches on each side, 270 battles per side and one human vote per battle. We recovered the exact Arena label digest and both conversation hashes for every battle from the pinned public release. A single vote cannot measure disagreement within a battle.

Each of 2,000 draws spends 100 validation votes on 100 distinct items. We exhaustively choose among six FRANK judges or four complete Arena judges by minimizing normalized ranked probability score (RPS) or maximizing correlation of expected grade with the same votes. All use the original forecasts after probability flooring. Eighteen missing Opus forecasts in FRANK stratum 2 receive uniform probabilities. Arena excludes Opus with 359 forecasts and Sonnet with none. No selection ties or undefined-selector fallbacks occurred.

Normalized RPS averages squared cumulative probability errors over nonterminal cutpoints. It ranges from 0 to 1, lower better. Average losses over votes within item, items equally, then draws. The constant uses the same 100 validation votes. Gain subtracts the RPS-selected test loss from the correlation-selected test loss, then scales by 100 divided by constant test loss. Positive points favor RPS selection.

| Panel | Selector | Constant loss | Correlation-selected loss | RPS-selected loss | Gain in points [95% interval] | Holm-adjusted p |
|---|---|---:|---:|---:|---:|---:|
| FRANK 0 | Spearman | 0.25100 | 0.17648 | 0.16415 | +4.91 [0.05, 9.78] | 0.1008 |
| FRANK 0 | Pearson | 0.25100 | 0.16991 | 0.16415 | +2.29 [0.59, 4.05] | 0.0256 |
| FRANK 1 | Spearman | 0.25102 | 0.21067 | 0.18515 | +10.17 [6.23, 14.68] | 0.0012 |
| FRANK 1 | Pearson | 0.25102 | 0.20225 | 0.18515 | +6.81 [3.65, 10.55] | 0.0012 |
| FRANK 2 | Spearman | 0.25297 | 0.16712 | 0.16113 | +2.37 [−0.21, 4.43] | 0.1728 |
| FRANK 2 | Pearson | 0.25297 | 0.16611 | 0.16113 | +1.97 [−0.52, 3.86] | 0.1728 |
| Arena | Spearman | 0.23243 | 0.20584 | 0.20561 | +0.10 [−0.61, 0.83] | 1.0000 |
| Arena | Pearson | 0.23243 | 0.20577 | 0.20561 | +0.07 [−0.55, 0.68] | 1.0000 |

Every selector's mean loss was below the constant. The RPS-selected judge saved 34.60%, 26.24% and 36.31% of constant loss across FRANK strata 0, 1 and 2, respectively, and 11.54% on Arena.

## Limits of the comparison

The intervals are paired pointwise 95% percentiles over 10,000 whole-test-batch resamples conditional on one split and its validation draws. Two-sided inclusive bootstrap tails with plus-one correction receive Holm adjustment over six FRANK and separately two Arena comparisons. We flag a positive gain only with adjusted p below 0.05. Just five FRANK test batches per stratum make tail estimates fragile. This analysis cannot establish power or generalization over new splits. The Arena intervals include small advantages in either direction.

[Reproduction](README.md) · [Reading guide](HOW_TO_READ_RESULTS.md) · [All estimates, counts and hashes](results136.json). Two complete runs were byte-identical. Four tests passed, including independent scalar selection and loss checks on both datasets.

**TLDR-end:** [corr-vs-ce: ICML 2027 readiness] FRANK favors proper-score selection unevenly under joint separation. Arena shows little separation between selectors on this split.
