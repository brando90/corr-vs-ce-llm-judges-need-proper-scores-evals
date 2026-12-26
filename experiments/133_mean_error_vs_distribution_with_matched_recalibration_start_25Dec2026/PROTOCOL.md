# Is distributional scoring useful beyond mean error? (12-25-2026)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/133_mean_error_vs_distribution_with_matched_recalibration_start_25Dec2026/PROTOCOL.md>

**TLDR:** Test proper-score selection against a stronger comparator than correlation using the same forecasts, labels and recalibration for both.

As of 12-25-2026, the results of Experiments 112, 117, 120 and 132 are known. This is an analysis of previously exposed data. No new human observations or new model calls. No training of judges. No filtering by test skill.

## Data and decision

Use the five original complete judges from Experiment 112 on HelpSteer2 helpfulness (exclude the originally ineligible Opus judge), and all six from Experiment 117 on HelpSteer3 preferences (uniform fallback for 12 missing entries as in 132). Use the exact one-millionth smoothing in 132B. The latter is the pool in which all six had previously exceeded the base rate. Include all 480 items on each set. For HelpSteer2 keep each contiguous 24-item manifest block together (original elicitation design, 20 blocks, verify each prompt is nested). For HelpSteer3 keep the 80 six-pair elicitation batches together. Fail on any prompt overlap. Within each corpus randomly halve the sorted block IDs with NumPy default_rng(20261227). No seed search.

Repeat 2,000 validation draws of 100 distinct items with one uniform observed vote each, with random streams spawned from SeedSequence(20261227) separately for sampling and test resampling. Choose the best judge exhaustively by mean squared error of expected ratings or normalized ranked probability score (mean squared cumulative prediction error across cutpoints, 0 to 1). Use identical samples. Break ties within 1e-12 uniformly with shared random priorities across selectors.

1. As-is. Compare raw forecasts without fitting.
2. Recalibrated. For each judge choose the cumulative-logit slope in {0.5, 1, 2} and shift in {-0.5, 0, 0.5} minimizing normalized ranked probability score. Apply the same positive slope and shift at all cutpoints. Exhaustive search, identity first then lexicographic order for exact ties. Use the identical calibrated forecast for both criteria. Select judges using pooled held-out losses from five folds of validation blocks (randomly permute represented blocks, assign round-robin). Refit each judge's calibration on all 100 validation votes before testing. No test-driven tuning.

## Inference

Hypothesis for each dataset and mode: the judge chosen by distributional score has lower test loss. Score every held-out vote by normalized ranked probability score, equally weight items, average over validation draws. Report raw loss and mean-error-selected minus distribution-selected loss in points of the constant reference (100 times the difference of means divided by mean test risk of the corresponding 100-vote marginal). Positive favors distributional selection. Include selector agreement, selection counts, ties and missingness. Report the same reference alongside both losses. Descriptively check the reverse target of test squared error of expected ratings normalized by the squared rating range.

Use 10,000 paired whole-test-block resamples per dataset, recomputing the ratio. Pointwise percentile 95% intervals, two-sided zero-difference bootstrap tail tests with inclusive tails and plus-one correction, Holm at 0.05 across four primary cells. A positive result requires lower test loss and adjusted p below 0.05. Require both modes on both sets for a consistent advantage. No equivalence claim from non-significance. Inference is conditional on this split, these fixed judges and validation draws, with just ten test blocks on HelpSteer2. Run twice, verify hashes and direct vote scoring, retain failed and null results.
