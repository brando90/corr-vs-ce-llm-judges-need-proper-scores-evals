# Reading Experiment 148 (12-30-2026)

As of 12-30-2026, the question is whether the distribution of a human judgment helps choose among five open-weight judges when the competing rule already penalizes mean errors. The [protocol](PREREG.md) fixes every comparison.

## What a grade means

A sentence has grade 0, 1 or 2 when one annotator marked no error type, exactly one type, or two or more distinct types. A grammar flag counts. This outcome measures how many kinds of errors the rater noticed. Two raters need not agree on the exact types to agree on this grade. Inspecting the score of a summary as a whole or treating the number of raters as its grade would answer different questions.

Each article has five generated summaries. A deterministic hash chooses one sentence per summary. Each sentence has three individual grades. The 49 training articles are the former pilot group. A fixed hash orders the other articles into 100 for validation and 98 for testing. The same article never contributes to two splits. These are fresh model forecasts on articles used in previous studies, including the binary summary evaluation in Experiment 109. No rater identity or pretraining disjointness claim is possible.

## How a model wins a panel

For each judge, the raw forecast is the normalized probability of the three allowed digit tokens, conditional on answering in that format. One multinomial logistic calibration model per judge is fit on the 735 training votes. The inputs are two standardized logit differences. The optimizer starts at zero, uses L-BFGS with a limit of 2,000 iterations and L2 penalty at C = 1, and sees one extra observation per class at the training mean. We never tune hyperparameters. The constant predicts the observed training proportions.

Every validation panel has one vote from one summary per article. All four rules search the same five candidates exhaustively. The normalized ranked probability score (nRPS) and expected-grade mean squared error (MSE) are minimized. Pearson and Spearman correlations are maximized. A tie goes to the first model in roster order. We average the risks of the winners over 2,000 panels. Averaging their probabilities would evaluate an ensemble instead.

## How to read the comparison

The test loss is the average over the two cutpoints of the squared difference between the forecast cumulative probability and a single vote's cumulative indicator. Lower nRPS is better on a 0–1 scale. We average the three losses for each sentence, then the five sentence losses for each article, then the 98 article losses.

Each difference is the test nRPS of the row's procedure minus test nRPS of proper selection. A positive difference favors proper selection. Divide by the training constant's test nRPS and multiply by 100 to obtain skill points. A gain of one point saves 1% of that baseline risk.

Paired 95% percentile intervals resample 98 test articles together for all procedures, 10,000 times. They condition on calibration and the 2,000 validation draws. The primary tests use the two-sided centered bootstrap on raw differences with a plus-one correction and Holm adjustment over four comparisons. For a gain, the entire interval must be positive and the adjusted p-value below 0.05. A useful advantage must clear both MSE and the training constant. The joint sensitivity resamples validation and test articles separately, repeats selection with 32 panels in each of 2,000 resamples, and holds calibration fixed. No second family of tests is run. A difference that fails the decision rule leaves the direction unresolved.
