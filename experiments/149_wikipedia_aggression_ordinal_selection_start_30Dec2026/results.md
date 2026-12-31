# Choosing a judge for seven-point Wikipedia ratings (12-31-2026)

**As of 12-31-2026, distributional selection improved on the constant but missed the one-point target over mean squared error.** All four calibrated judges had positive pilot skill. On 1,536 separate test comments, the simultaneous interval for the gain over mean squared error ran from −0.066 to +0.388 skill points. It includes zero and lies below the prespecified +1. This limits the size of the plausible advantage in this setting. It does not establish equivalence across tasks.

[Git plan](PREREG.md) · [Sizing pilot](pilot.json) · [Full estimates](results.json) · [Metric definitions](HOW_TO_READ_RESULTS.md) · [Reproduction](README.md) · [Companion document](https://docs.google.com/document/d/1CdDUriQdMVIUTmTLwGczEuuFi9s7UdNS1aEuNHNXP6o/edit)

## Primary results

A panel gives each rule the same 100 individual votes from 100 validation comments. Each rule searches all four calibrated judges. Test risk is normalized ranked probability score (nRPS), the mean squared error in cumulative probabilities at six thresholds against an individual rating, averaged within comment and then over comments. Its range is 0 to 1, lower is better. A gain is the comparator's test risk minus the risk of nRPS selection, as a percentage of the training constant's test risk. Positive values favor nRPS selection. The constant estimates rating frequencies using equal comment weights on the calibration split.

| Validation rule or baseline | Test nRPS | Gain in skill points | Marginal 95% interval | Simultaneous 95% interval | Holm p |
|---|---:|---:|---:|---:|---:|
| nRPS | 0.035413 | Reference | | | |
| Expected-grade mean squared error (MSE) | 0.035472 | +0.153 | [−0.044, +0.355] | [−0.066, +0.388] | 0.1345 |
| Constant | 0.038979 | +9.150 | [+7.194, +11.186] | [+6.875, +11.443] | 0.0005 |

We estimated the average risk across 20,000 overlapping validation panels. For uncertainty we resampled the validation and test comments independently with replacement 3,999 times, keeping every comment's votes together. Each replicate repeated selection on 256 panels, then recomputed both gains on the same test resample. The intervals use percentiles with Bonferroni correction across both primary contrasts for simultaneous coverage. Two-sided centered bootstrap tests of zero gain use Holm correction at 5%. Calibration, the four models and the rater pool stay fixed. Finite panel sampling contributes Monte Carlo noise. The 20,000 panels are not independent replications.

## When choices differed

The rules picked the same judge on 16,358 of 20,000 panels. Of the remaining 3,642, the nRPS choice had lower test risk on 2,308 and higher risk on 1,334. For example, nRPS picked Qwen while MSE picked Phi on 1,127 panels. The reverse happened on 595. The table reports **counts of panels**, with rows for nRPS selection and columns for MSE selection.

| nRPS choice / MSE choice | Qwen | Llama | Phi | SmolLM |
|---|---:|---:|---:|---:|
| Qwen | 8,205 | 574 | 1,127 | 109 |
| Llama | 363 | 2,509 | 251 | 82 |
| Phi | 595 | 325 | 5,305 | 91 |
| SmolLM | 33 | 50 | 42 | 339 |

The calibrated judges' individual test risks were 0.034883 (Qwen), 0.036279 (Llama), 0.035595 (Phi) and 0.038386 (SmolLM). All four point estimates were lower than the constant. None of the four raw forecasts had a lower risk than the constant. Choosing a different judge could matter on an individual panel. Qwen and Phi differed by 1.83 skill points on the test set. The overall gain was small because the rules agreed on most panels and gains on some disagreements offset losses on others.

The descriptive test risks from choosing by Pearson and Spearman correlation were 0.035453 and 0.035581. For the uncalibrated pool, selection by nRPS yielded 0.054277 and MSE yielded 0.058619. These comparisons have no registered significance tests. The two primary tests stay separate from the older 14 correlation studies.

## Population and scope

[Wikipedia Talk Labels, Aggression](https://doi.org/10.6084/m9.figshare.4267550.v5) records individual ratings from very aggressive to very friendly. We excluded every matching revision and every case-folded, whitespace-normalized text match to the full [toxicity release](https://doi.org/10.6084/m9.figshare.4563973) used in prior work. We retained 29,326 eligible unique comments before taking the fixed hash-ordered sample. There were no repeated comments across splits. Page, author, near-duplicate and model pretraining overlap remain possible.

| Split | Comments | Votes | Unique raters | Pairwise exact agreement |
|---|---:|---:|---:|---:|
| Calibration | 1,024 | 13,068 | 2,598 | 72.3% |
| Pilot | 800 | 10,312 | 2,484 | 73.1% |
| Validation | 1,536 | 19,505 | 2,738 | 73.5% |
| Test | 1,536 | 19,617 | 2,740 | 71.7% |

The pilot's 499 paired redraws yielded a standard deviation of 0.133 points, selecting the smallest registered sample size. The projected half-width of 0.152 points was a heuristic. The observed simultaneous interval was wider. On test, 15,929 of 19,617 votes were neutral. There were 2,619 raters common to validation and test. The resampling targets new comments under this annotation process. It does not measure generalization to new raters, a new judge pool or the grading of model-generated answers.

## Execution record

All 19,584 planned forecasts were usable, including 7,296 for calibration and pilot and 12,288 for validation and test. Nine device checks stopped individual worker starts before inference on occupied devices. We retried missing work with unchanged settings. No paid calls or new human ratings. The two Figshare landing pages identify the releases as CC0. We distribute model outputs and aggregate measurements without the comments or individual votes. The input loader treats the redundant leading zero in the registered digest for Figshare file 7038038 as numeric padding. It checked all 256 bits of the original file. The frozen plan is unchanged. Two runs of each analysis produced identical output, and a separate vote-by-vote calculation recovered the test risks and signed gains.
