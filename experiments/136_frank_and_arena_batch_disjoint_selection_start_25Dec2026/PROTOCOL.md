# Joint separation of source items and judge batches (12-25-2026)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/136_frank_and_arena_batch_disjoint_selection_start_25Dec2026/PROTOCOL.md>

**TLDR:** Test whether a judge selected by proper score has lower held-out loss than a judge selected by Spearman or Pearson correlation when entire elicitation batches stay together.

As of 12-25-2026 this is exploratory. Experiments 112, 113A, 114, 117, 134 and 135 are already known. No new predictions, training, recalibration or test-skill filtering.

## Feasibility and data

Audit the four original manifests, group counts, batch sizes, recorded batch IDs, missing forecasts and connected components obtained by joining batches that share an article or prompt. Reconstruct planned blocks for 112 in manifest order, 24 rows per block. For 113A shuffle within each sorted stratum with Python random seed 20261222 plus the integer stratum, then chunk into 18. Use recorded batch IDs for 114 and 117. Reconstruction cannot establish exact request histories. Report the inventory independently of outcomes.

All 33 FRANK batches are connected by repeated articles. Run three separate analyses using one stratum at a time. Each includes 198 distinct articles, one summary per article and three factuality votes per summary. Reuse the six frozen judges, vote reconstruction and uniform missing-forecast replacements from Experiment 134. Never pool strata or treat them as independent replications.

Include a separate Chatbot Arena sensitivity only if the pinned local public release reconstructs Experiment 114's exact label digest and orientation. Use only the four complete primary judges, 540 distinct prompts and original left, tie or both bad, right coding (0, 1, 2). There is one vote per battle. This cannot assess within-item disagreement. Keep any reconstructed labels and text out of Git. Report failed recovery if needed.

## One fixed allocation per analysis

Use NumPy SeedSequence([20261230, source experiment number, integer stratum]) with 0 for Arena's stratum. Spawn three independent streams for the split, selection and test resampling. Permute sorted batch IDs once per analysis. Allocate the first six FRANK batches to validation and the remaining five to test (108 and 90 summaries). For Arena use 15 and 15 batches (270 and 270 battles). Assert disjoint article or prompt groups within each analysis. Exclude all other strata during selection and testing.

For each of 2,000 draws choose 100 distinct validation items uniformly and sample one vote uniformly per item. Exhaustively select the judge minimizing normalized ranked probability score (RPS), or maximizing Spearman or Pearson correlation of expected grade with these same votes. Floor probabilities at 1e-6 and renormalize. Use average ranks, exclude constant correlations at standard deviation below 1e-12, fall back to all judges if all undefined, and break ties within 1e-12 with shared uniform priorities. Fit a constant forecast to those 100 votes using the same floor.

## Conditional uncertainty

Normalized RPS averages squared cumulative probability errors over nonterminal thresholds, on [0, 1], lower better. Average individual test vote losses within item, then equally across items and validation draws. Report raw losses and skill relative to the constant. Gain in skill points is 100 times correlation-selected loss minus RPS-selected loss, divided by constant loss after averaging. Positive favors RPS selection.

Condition on this split and these validation draws. Use 10,000 paired resamples with replacement of the whole test batches, preserving multiplicity and recomputing ratios. Give pointwise percentile 95% intervals and two-sided bootstrap tail estimates using twice the smaller inclusive tail with plus-one correction, capped at one. Adjust by Holm across six FRANK comparisons and separately across two Arena comparisons. Flag a positive result only for positive gain with adjusted p below 0.05. Preserve all nulls and reversals. With five FRANK test clusters the tails are fragile. Make no power or population claims. Check direct scalar scoring, grouping, selection and paired differences, and repeat the complete analysis twice.
