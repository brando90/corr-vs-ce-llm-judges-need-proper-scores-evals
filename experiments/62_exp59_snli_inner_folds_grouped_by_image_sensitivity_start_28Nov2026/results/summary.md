# Experiment 62 results: Experiment 59 with SNLI inner folds grouped by image (post hoc sensitivity run)

Integrity check against Experiment 59's `draws.csv` (800 SNLI draws): **PASSED**: identical judge picks, and regrets and oracle skill identical after the ten-significant-digit rounding that the saved file uses (largest unrounded difference 5.00e-11).

Data: ChaosNLI SNLI (600 items; items that share an image form one group), 200 splits per budget, the same pool, labeled items and sampled ratings as Experiment 59. Regret = calibrated test risk of the chosen judge minus the oracle judge's, divided by the base-rate risk (lower is better; 0.01 is one point of skill). Path A selects by Pearson correlation on the labeled items, path B by the cross-validated recalibrated proper score (inner folds by item as in Experiment 59, or by image here). Intervals are 95% percentile intervals over the 200 splits (4,000 resamples); the run is post hoc.

| Budget n | Splits with an image shared across inner folds (original) | Mean regret of path B, original folds | Mean regret of path B, grouped folds | Mean difference (grouped minus original; positive means grouped folds choose worse judges) | 95% interval | Share of splits where B's pick changes | Mean of A minus B, original | Mean of A minus B, grouped |
|---|---|---|---|---|---|---|---|---|
| 25 | 20 of 200 | 0.1043 | 0.1169 | +0.0126 | [-0.0002, +0.0251] | 0.550 | -0.0355 | -0.0480 |
| 50 | 69 of 200 | 0.0459 | 0.0465 | +0.0006 | [-0.0052, +0.0068] | 0.555 | -0.0090 | -0.0097 |
| 100 | 157 of 200 | 0.0222 | 0.0225 | +0.0003 | [-0.0035, +0.0040] | 0.445 | -0.0036 | -0.0039 |
| 200 | 200 of 200 | 0.0105 | 0.0100 | -0.0005 | [-0.0024, +0.0015] | 0.275 | -0.0010 | -0.0005 |

Decision rule of the protocol (absolute mean difference below 0.005 at all four budgets, and the sign of the mean of A minus B unchanged): **material**.

Limits: one data set, 200 splits per budget, intervals over splits not items, no multiplicity correction, post hoc; it tests one source of leakage only.
