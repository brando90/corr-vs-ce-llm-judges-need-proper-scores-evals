# FRANK sentence error categories · Experiment 148 · 12-30-2026

**As of 12-30-2026, the proposed advantage over mean squared error failed.** With validation held fixed, selection by normalized ranked probability score (nRPS) lost to expected-grade mean squared error (MSE) by 0.008 skill points. The two rules picked the same judge on 1,973 of 2,000 validation panels. Resampling validation and test articles together left the difference unresolved. The calibrated nRPS choice did beat a training-frequency constant by 17.800 points. Both comparisons had to favor nRPS for a useful gain.

[Pre-data plan](PREREG.md) · [How to read the tables](HOW_TO_READ_RESULTS.md) · [Full machine-readable results and picks](results.json) · [Replay](README.md) · [Google document](https://docs.google.com/document/d/1hgCIUd455SJhVS0P1UAGySB28wM3PZMop59uH2TA_IQ/edit)

## What changed after calibration

We asked five open-weight judges how many distinct error types a human annotator marked in a sentence from a news summary. The source articles had already been used for binary summary evaluation. The three-grade target, the single-sentence forecasts and this analysis are new. All 6,175 forecasts were usable. No new human annotations or paid calls were made.

On the fixed test set of 98 articles, the calibrated nRPS procedure scored 0.091033 versus 0.091025 for MSE and 0.110746 for the training constant. In 1,965 of the 2,000 panels nRPS chose the 4-billion-parameter Qwen3 checkpoint. Only 38 of 1,470 test votes used the highest grade. These data offer few opportunities to distinguish selection rules. They cannot establish equal performance on other judge pools or rubrics.

The difference versus MSE was −0.008 points (conditional 95% interval [−0.013, −0.002], Holm p=0.0049). The conditional comparison favored nRPS over Spearman by 0.149 points and Pearson over nRPS by 0.065. All three joint intervals included zero. The constant comparison remained positive under joint resampling [12.100, 22.932]. Without calibration the nRPS selection risk was 0.334035, worse than the constant. A relative gain over a correlation rule alone would have been misleading.

## Reading the tables

Test nRPS averages squared errors of cumulative probabilities at the two grade cutpoints against each individual rating (0–1, lower is better). A difference subtracts test nRPS of the nRPS-selected judge from that of the named rule or baseline. Positive favors nRPS selection. One skill point is one hundredth of the training constant's test risk. Every model uses an identical locked prompt. Each validation panel exhaustively compares five judges using one vote per article on 100 validation articles. Calibration is a fixed two-feature multinomial logistic fit on the separate training partition.

The primary paired 95% percentile intervals use 10,000 test-article resamples with training and validation fixed. The four two-sided centered bootstrap tests use Holm correction at 0.05 on raw risk differences. Joint sensitivity intervals use 2,000 independent redraws of the validation and test article sets, 32 fresh panels per redraw, keeping calibration fixed. Selection panels are repeated draws from one validation set. The number of independent test clusters is 98.

## Human tags by split

| Split | Articles | Sentences | Individual ratings | Counts for 0 / 1 / 2+ categories | Agreeing rater pairs | Constant nRPS |
|---|---:|---:|---:|---|---:|---:|
| Train | 49 | 245 | 735 | 545 / 175 / 15 | 551/735 (75.0%) | 0.105836 |
| Validation | 100 | 500 | 1,500 | 1091 / 375 / 34 | 1,177/1,500 (78.5%) | 0.110339 |
| Test | 98 | 490 | 1,470 | 1076 / 356 / 38 | 1,130/1,470 (76.9%) | 0.110746 |

The training constant uses the three training frequencies. For agreement, each sentence contributes three unordered comparisons of the ordered grades. Candidate mean error is predicted mean grade minus the average of the three human grades, in grade units. Absolute error ranges from 0 to 2 and lower is better. Correlations with that average range from −1 to 1 and higher indicates stronger positive association. One model pass per item. The 2,000 panels reflect variation in validation votes, with the test articles kept fixed.

## Calibrated candidates and selection (primary)

| Validation rule or baseline | Test nRPS [95% interval] | Difference [95% interval] | Skill points [95% interval] | Picks by model | Same pick as nRPS |
|---|---:|---:|---:|---|---:|
| nRPS | 0.091033 [0.082615, 0.099693] | Reference | Reference | 22 / 4 / 1 / 8 / 1965 | 2000/2,000 |
| Expected-grade MSE | 0.091025 [0.082605, 0.099686] | -0.000008 [-0.000014, -0.000003] | -0.008 [-0.013, -0.002] | 17 / 5 / 2 / 10 / 1966 | 1973/2,000 |
| Spearman | 0.091198 [0.082795, 0.099842] | +0.000165 [+0.000111, +0.000222] | +0.149 [+0.104, +0.193] | 29 / 10 / 1 / 13 / 1947 | 1949/2,000 |
| Pearson | 0.090961 [0.082542, 0.099625] | -0.000072 [-0.000096, -0.000048] | -0.065 [-0.084, -0.045] | 13 / 6 / 0 / 8 / 1973 | 1968/2,000 |
| Training constant | 0.110746 [0.100576, 0.121213] | +0.019713 [+0.013054, +0.026558] | +17.800 [+12.309, +22.981] | Fixed | – |

| Comparison to nRPS selection | Raw p | Holm p | Decision | Joint 95% interval in nRPS | Joint 95% interval in skill points |
|---|---:|---:|---|---:|---:|
| Expected-grade MSE | 0.00490 | 0.00490 | loss | [-0.000702, +0.001074] | [-0.633, +0.967] |
| Spearman | 0.00010 | 0.00040 | gain | [-0.001250, +0.001922] | [-1.121, +1.714] |
| Pearson | 0.00010 | 0.00040 | loss | [-0.001644, +0.000856] | [-1.515, +0.766] |
| Training constant | 0.00010 | 0.00040 | gain | [+0.012708, +0.026145] | [+12.100, +22.932] |

| Test candidate in pick order | nRPS [95% interval] | Mean error | Mean absolute error | Pearson | Spearman | Kendall tau-b |
|---|---:|---:|---:|---:|---:|---:|
| Qwen/Qwen2.5-1.5B-Instruct | 0.108845 [0.099393, 0.118536] | -0.0079 | 0.3289 | 0.1727 | 0.1534 | 0.1165 |
| HuggingFaceTB/SmolLM2-1.7B-Instruct | 0.110230 [0.100152, 0.120546] | -0.0106 | 0.3315 | 0.0869 | 0.0720 | 0.0538 |
| Qwen/Qwen3-0.6B | 0.110551 [0.100389, 0.121035] | -0.0138 | 0.3311 | 0.0485 | 0.0566 | 0.0434 |
| Qwen/Qwen3-1.7B | 0.107935 [0.098171, 0.118000] | -0.0115 | 0.3254 | 0.1988 | 0.2383 | 0.1809 |
| Qwen/Qwen3-4B-Instruct-2507 | 0.090716 [0.082292, 0.099403] | -0.0178 | 0.2646 | 0.5576 | 0.4568 | 0.3524 |

Binary control across all splits and candidates after collapsing to any error versus none, 0/18,525 discrepancies above 1e-12. Maximum absolute discrepancy was 4.44e-16.
Spearman was undefined 0/10,000 times, with all five candidates undefined on 0/2,000 panels.
Pearson was undefined 0/10,000 times, with all five candidates undefined on 0/2,000 panels.

## Uncalibrated candidates and selection (descriptive only)

| Validation rule or baseline | Test nRPS [95% interval] | Difference [95% interval] | Skill points [95% interval] | Picks by model | Same pick as nRPS |
|---|---:|---:|---:|---|---:|
| nRPS | 0.334035 [0.322189, 0.345871] | Reference | Reference | 1495 / 0 / 406 / 0 / 99 | 2000/2,000 |
| Expected-grade MSE | 0.329242 [0.315889, 0.342555] | -0.004792 [-0.007704, -0.001950] | -4.327 [-6.953, -1.781] | 1997 / 0 / 0 / 0 / 3 | 1498/2,000 |
| Spearman | 0.395674 [0.366681, 0.425147] | +0.061639 [+0.034127, +0.089288] | +55.658 [+30.975, +81.287] | 0 / 1 / 0 / 19 / 1980 | 98/2,000 |
| Pearson | 0.393215 [0.364090, 0.422932] | +0.059180 [+0.031431, +0.087050] | +53.438 [+28.608, +79.124] | 0 / 1 / 0 / 0 / 1999 | 99/2,000 |
| Training constant | 0.110746 [0.100576, 0.121213] | -0.223289 [-0.243787, -0.202871] | -201.624 [-241.455, -168.273] | Fixed | – |

| Test candidate in pick order | nRPS [95% interval] | Mean error | Mean absolute error | Pearson | Spearman | Kendall tau-b |
|---|---:|---:|---:|---:|---:|---:|
| Qwen/Qwen2.5-1.5B-Instruct | 0.329146 [0.315783, 0.342480] | 0.7122 | 0.7554 | 0.0841 | 0.0972 | 0.0747 |
| HuggingFaceTB/SmolLM2-1.7B-Instruct | 0.358738 [0.345322, 0.372264] | 0.9713 | 0.9899 | -0.0914 | -0.0595 | -0.0455 |
| Qwen/Qwen3-0.6B | 0.337601 [0.326275, 0.349332] | 0.9400 | 0.9587 | 0.0137 | 0.0178 | 0.0136 |
| Qwen/Qwen3-1.7B | 0.652050 [0.619216, 0.684256] | 1.3710 | 1.3843 | 0.1778 | 0.2328 | 0.1778 |
| Qwen/Qwen3-4B-Instruct-2507 | 0.393232 [0.364091, 0.422965] | 0.7830 | 0.8211 | 0.4667 | 0.4803 | 0.3728 |

Binary control across all splits and candidates after collapsing to any error versus none, 0/18,525 discrepancies above 1e-12. Maximum absolute discrepancy was 6.66e-16.
Spearman was undefined 0/10,000 times, with all five candidates undefined on 0/2,000 panels.
Pearson was undefined 0/10,000 times, with all five candidates undefined on 0/2,000 panels.

## Run record

The [Git freeze](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/commit/fd55258a5074e01aa86edb940e00f2ed7e8c82b1) predates extraction and inference. The source, input, forecast, and split checks passed. An import error before the first forecast required a job-local copy of the same dependency version. All five batches then finished without a missing record. Two reconstructions, from the cached sources and a fresh pinned public download, produced identical result bytes. The frozen protocol was unchanged. New paid spend was $0.00.

**Reproducibility check, 12-30-2026.** After review, input validation now checks every sentence's three slots and nonempty tag lists before taking the preselected sentence. All retained summaries passed. The prompt and label files matched the original bytes exactly. No change to eligibility, forecasts, scores or tests.
