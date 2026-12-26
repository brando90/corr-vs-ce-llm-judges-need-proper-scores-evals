# Reading the 100-vote comparison (12-25-2026)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/135_two_vote_mean_correlation_at_fixed_budget_start_25Dec2026/HOW_TO_READ_RESULTS.md>

**TLDR:** As of 12-25-2026, the [results](results.md) compare two ways to spend 100 validation ratings. The main comparison changes both the selection criterion and the number of different items rated. The controls change one at a time.

## Read the three comparisons together

All methods select among the same frozen judges and evaluate the selected judge on the same held-out test groups. The test metric is the normalized ranked probability score (RPS), the average squared cumulative probability error across nonterminal cutpoints against individual ratings. It ranges from 0 to 1, lower is better. Average ratings within item, then items equally, then allocations.

- **Which policy gives lower risk at 100 votes?** In [results135.json](results135.json), `cross_budget` compares each correlation on the means of 50 vote pairs with RPS on 100 singly rated items. Positive favors RPS. Only these six comparisons enter the Holm correction.
- **Which criterion gives lower risk on identical votes?** In `100x1` and `50x2`, `minus_proper` subtracts the RPS-selected judge's loss from the correlation-selected judge's loss at the same allocation. Each RPS selector scores the individual votes.
- **Does it help to cover more items?** In `allocation_50x2_minus_100x1`, subtract the test loss with 100 singly rated items from that with 50 doubly rated items for the same selector. Positive favors 100 different items.

Scale each paired difference by 100 divided by the mean test risk of the same constant rating distribution estimated from the 100 singly rated validation items. A point represents one percent of that constant's loss. This reference never affects which judge wins.

## Scope of uncertainty

The [protocol](PROTOCOL.md) fixes the item sampling, tie rules and thresholds. All comparisons reuse previously examined human ratings. Two draws without replacement select different recorded ballots. Equal grades are allowed. HelpSteer counts do not identify people. A repeated split is another allocation of existing observations.

The `ci95` fields are paired, pointwise percentile 95% intervals from 1,000 whole-group resamples. The family of six primary tests uses two-sided bootstrap tails and Holm adjustment. A pointwise interval above zero can coexist with an adjusted p above 0.05. This happened for Pearson on FRANK.
