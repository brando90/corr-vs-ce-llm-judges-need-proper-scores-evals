# Simulated operating characteristics, 12-26-2026

**Doc link** [Protocol](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/143_simulated_coverage_and_roster_design_start_26Dec2026/PROTOCOL.md)

**TLDR** Measure conditional versus across-sample coverage, then test how the proposed six-roster design behaves under different assumed sources of variation. The settings are stress cases chosen after inspection of historical results. We have no estimate of a new-roster variance from those data.

All quantities are simulated paired selection loss differences in skill points. Positive is lower loss for the proper-score choice. One point denotes one percent of a common reference risk. The additive Gaussian effects below model summaries, not unbounded individual rating losses. Each scenario uses independent random streams in row order from NumPy PCG64, SeedSequence(202612260143).spawn(33). Use Python 3.11, NumPy 2.2.6 and SciPy. No collection, model calls or test ballots.

## 1. Fixed-split percentile interval

For 10, 40 and 100 test groups, simulate 2,000 independent experiments for each of three settings. Within one experiment every group has an independent standard normal error in points. The population target is zero. Settings in order are (a) no further effect, (b) one additional random shift shared across all groups with standard deviation 0.5 points, and (c) random shifts shared within adjacent pairs of groups with standard deviation one point. All extra effects are independent centered normals. No other fitting. The common shift represents changing a validation draw. Paired shifts represent unmodeled shared calls.

Within each experiment record a 95% percentile interval for the mean from 1,999 ordinary bootstrap draws of whole groups. In the paired setting also resample intact pairs 1,999 times. For each method report mean width, the fraction covering zero, and the fraction covering the realized common shift (zero except in b). Give Wilson 95% Monte Carlo intervals across experiments for each fraction. Quantile method linear, coverage inclusive. These are conditional stress tests of the resampling unit, not reconstructed coverage for any paper table.

## 2. Transfer to new rosters and tasks

A complete grid crosses roster counts 2, 6, 12 and 24 with 2, 8 and 16 independent tasks. At each size simulate two regimes in order, with standard deviation of the roster effect 1 or 4 points. Independently add task effects of standard deviation 2 and cell deviations of standard deviation 3. All centered normals. Roster effects are identical across tasks within roster and task effects are identical across rosters within task.

For each of 24 designs simulate 5,000 calibration studies at zero effect. Fix a symmetric half-width at the empirical 95th percentile of the absolute grand mean. On 5,000 independent studies compare that model-specific interval with the usual two-sided 95% Student interval that treats every cell as independent. For both report coverage at zero and probability the lower limit exceeds a one-point margin when the true effect is 1, 2 or 4 points, with Wilson intervals as above. Add each effect to the same study means. Report the median total width. The threshold case 1 measures false positives. This is one comparison only. No sample-size recommendation, multiple-testing guarantee or empirical claim of future power follows.

Freeze the full grid. Retain all scenarios, label directions, run twice with byte-identical output, and independently check the outputs. Under 10 minutes of local CPU time, no network or metered resources.
