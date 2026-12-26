# Comparing aggregation and coverage at 100 votes (12-25-2026)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/135_two_vote_mean_correlation_at_fixed_budget_start_25Dec2026/PROTOCOL.md>

**TLDR:** Compare correlation with the mean of two votes on each of 50 items against proper-score selection using one vote on each of 100 items. Run both criteria under both allocations to isolate the effect of changing coverage.

As of 12-25-2026 this is exploratory. Experiment 134 results are already known. The original forecasts and observations remain fixed. No new human observations, private data, model calls, training, recalibration or test-skill filtering.

## Same panels and groups

Reuse [Experiment 134](../134_separate_selection_and_recalibration_pass_rate_start_25Dec2026/PROTOCOL.md) inputs, eligibility, smoothing, vote coding, uniform replacements and disjoint partitions unchanged. HelpSteer2 uses five judges on 480 responses, HelpSteer3 six judges on 480 preference pairs, and FRANK six judges on 594 summaries. Hold out the same 10 HelpSteer2 blocks of 24 responses, 46 HelpSteer3 batches of six pairs and 130 FRANK articles of three summaries per full-data allocation. Set aside the former recalibration groups without fitting anything. Use original probabilities only.

## Selection

Reproduce the 2,000 allocations and one-vote controls with NumPy seed 20261228 and the exact Experiment 134 streams, array sizes and tie priorities. Advance the stream over unused recalibration vote indices using counts only. Check the control losses against Experiment 134. Fail on any item with fewer than two votes. For the 50-item alternative, retain the first 50 items and votes of each uniformly shuffled 100-item sample. Subtract each drawn vote from its item's histogram and draw the second uniformly from the remaining records, using separate streams spawned from seed 20261229 and the source experiment number. Two ratings may have the same value. Count how often they agree. Distinct vote records are required. HelpSteer histograms do not certify distinct people. FRANK counts come from three annotator keys.

Exhaustively choose the judge minimizing average normalized ranked probability score (RPS) against the individual votes, or maximizing Spearman or Pearson correlation between expected grade and the mean of available votes on each item. Each selector within an allocation uses identical votes. Spearman uses average ranks. Exclude constant inputs from correlation, fall back to all judges if all correlations are undefined, and break ties within 1e-12 uniformly using shared random priorities. Record missingness, ties, fallbacks and selection counts.

## Inference

Compute held-out normalized RPS as mean squared cumulative probability error across nonterminal cutpoints, from 0 to 1, lower better. Average over observed votes within each test item, then equally over items, then allocations. The common denominator is the mean test loss of the constant forecast fitted to the one-vote-per-item 100-vote sample. It scales differences only. Each gain is 100 times first loss minus second loss, divided by this reference after averaging. Positive favors the second policy.

The six primary tests compare test loss of the judge selected by Spearman or Pearson on 50 two-vote means minus that of the RPS-selected judge on 100 single votes in each panel. For each correlation, also report the same-coverage differences at 100 items and at 50 items. For all three selectors report the 50-item loss minus the 100-item loss. These controls are descriptive.

Use 1,000 paired whole-group bootstrap replicates, each averaging 20 repeated allocations with the same feasible-draw rule as Experiment 134. Keep all group copies together and retain test multiplicities. Redraw samples with too few distinct groups to keep both original budgets and a nonempty test set. Record rejections and distinct test support. Recompute ratios from replicate means. Give pointwise percentile 95% intervals and two-sided tests of zero primary difference using twice the smaller inclusive bootstrap tail with plus-one correction, capped at one. Require positive gain and Holm-adjusted p below 0.05 across the six primary comparisons for a positive finding. Retain nulls and reversals. Reproduce twice and verify the ballot draws, direct scoring and paired comparisons.
