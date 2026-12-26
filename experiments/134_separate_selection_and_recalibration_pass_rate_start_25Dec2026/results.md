# Judge choice after fitting on separate ratings (12-25-2026)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/134_separate_selection_and_recalibration_pass_rate_start_25Dec2026/results.md>

**Status** DONE · **Last updated** 12-25-2026 · [Google results document](https://docs.google.com/document/d/1af3MwHGg39cnNmz0AlImWN6hjuOTVz6n6PErXg2lFLo/edit)

As of 12-25-2026, judges selected by normalized ranked probability score (RPS) had lower average test loss than correlation-selected judges in all six post-recalibration comparisons. **None of the nine primary comparisons met the prespecified significance criterion.** The three comparisons with mean squared error were close to zero. This leaves a consistent selection advantage unestablished.

## Where selection mattered

Each entry is the test loss of the comparator-selected judge minus that of the RPS-selected judge, in points of the same constant's test risk. Positive values favor RPS selection. A point equals one percent of constant risk. Brackets give paired pointwise 95% intervals. Normalized RPS is mean squared cumulative probability error across nonterminal cutpoints for an individual vote. It runs from 0 to 1, lower is better.

| Panel and forecast | Mean squared error selection | Spearman selection | Pearson selection |
|---|---:|---:|---:|
| HelpSteer2 original | −0.03 [−0.88, 0.90] | +7.22 [2.82, 12.10] | +4.50 [1.20, 8.83] |
| HelpSteer2 after fitting | −0.01 [−0.45, 0.47] | +0.88 [−1.44, 3.19] | +0.42 [−1.38, 2.45] |
| HelpSteer3 original | −0.01 [−0.83, 1.00] | +0.65 [−0.89, 2.28] | +0.43 [−0.97, 1.77] |
| HelpSteer3 after fitting | +0.01 [−0.82, 0.98] | +0.65 [−0.88, 2.22] | +0.41 [−0.94, 1.71] |
| FRANK original | 0.00 [0.00, 0.00] | +4.35 [1.63, 7.53] | +2.84 [0.68, 5.23] |
| FRANK after fitting | 0.00 [0.00, 0.00] | +0.48 [−1.08, 1.93] | +0.20 [−0.78, 1.35] |

The [protocol fixed before execution](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/commit/56c3e96579adde107835a9110ffd82b5da594e45) requires a positive gain and Holm-adjusted p below 0.05 for a positive finding. All nine adjusted p-values were 1.00, including the binary FRANK tie. We used two-sided bootstrap tests of zero difference with inclusive tails and a plus-one correction. The original-forecast comparisons are descriptive. The smaller estimated gaps after fitting on HelpSteer2 and FRANK do not establish equivalence.

## Absolute quality and pass rates

Each row compares the RPS-selected judge and a constant forecast using the same number of human ratings. Absolute skill is the percent reduction in normalized RPS from the constant. Higher is better. The pass columns give the mean absolute difference in percentage points between the predicted and observed test pass rates across allocations. Lower is better. Brackets are pointwise 95% intervals.

| Panel and forecast | Judge loss | Constant loss | Absolute skill | Judge pass error | Constant pass error |
|---|---:|---:|---:|---:|---:|
| HelpSteer2 original | 0.14938 | 0.17715 | +15.68 [6.88, 22.74] | 7.21 [4.67, 11.91] | 4.69 [3.66, 9.98] |
| HelpSteer2 after fitting | 0.14510 | 0.17621 | +17.65 [11.42, 23.02] | 3.09 [2.84, 8.19] | 3.61 [3.04, 9.00] |
| HelpSteer3 original | 0.12873 | 0.19972 | +35.55 [29.40, 41.50] | 6.34 [3.61, 9.60] | 4.57 [3.91, 8.22] |
| HelpSteer3 after fitting | 0.12981 | 0.19870 | +34.67 [28.59, 40.58] | 5.74 [3.98, 9.05] | 3.57 [3.47, 7.45] |
| FRANK original | 0.16040 | 0.25269 | +36.53 [31.36, 41.86] | 3.95 [2.20, 6.36] | 4.29 [3.41, 6.75] |
| FRANK after fitting | 0.16163 | 0.25159 | +35.76 [31.02, 40.83] | 4.16 [3.05, 5.85] | 3.33 [2.70, 5.55] |

The constant had smaller estimated pass-rate error after fitting on HelpSteer3 and FRANK, even though the judge had substantially lower individual-rating loss. On HelpSteer3 the average human preference rate for B was 46.54%. The fitted RPS-selected judge predicted 41.17%. The constant predicted 46.50%. The absolute errors above are computed before averaging over splits. These comparisons are descriptive. [Full results](results134.json) report every method's loss, skill, pass rates, paired error reductions and uncertainty.

## Data and decisions

We reused three previously examined panels. Nothing in this analysis changes their original decisions. Each of 2,000 paired allocations used one rating per distinct item to choose among all eligible judges on 100 items. The four selectors minimized normalized RPS or squared error of the expected grade, or maximized Spearman or Pearson correlation with the observed grade. Each chosen judge was then held fixed. On 100 other items we fit its probabilities by minimizing normalized RPS over nine cumulative-logit maps, exhaustively crossing slopes 0.5, 1 and 2 with shifts −0.5, 0 and 0.5. The constant used 100 selection votes before fitting and the pooled 200 votes afterward. We averaged over individual test votes within item, then equally over items.

| Dataset and definition of passing | Items and votes | Judges | Groups for selection, fitting, test | Test items per allocation |
|---|---:|---:|---|---:|
| HelpSteer2 helpfulness ≥3 of 0–4 | 480 responses, 1,692 votes | 5 | 5, 5, 10 blocks of 24 responses | 240 |
| HelpSteer3 displayed B preferred, ≥4 of 0–6 | 480 pairs, 1,440 votes | 6 | 17, 17, 46 batches of six pairs | 276 |
| FRANK factuality 1 of 0–1 | 594 summaries, 1,782 votes | 6 | 34, 34, 130 articles of three summaries | 390 |

HelpSteer2 used the five original complete judges. We retained uniform replacements for 12 of 2,880 HelpSteer3 forecasts and 18 of 3,564 FRANK forecasts. The HelpSteer3 [rating preparation](../117_preregistered_multi_frontier_helpsteer3_preference_and_prospective_diagnostic_start_22Dec2026/scripts/prepare_exp117_data.py) already reverses signs when the display order changes. We verified all 255 swap flags and used the [displayed scale](../117_preregistered_multi_frontier_helpsteer3_preference_and_prospective_diagnostic_start_22Dec2026/scripts/elicit_frontier_exp117.py) directly. Grade 3 ties stay in the denominator. For FRANK the script verified article and summary hashes and counted a vote as factual only if no sentence carried an error tag for that annotator. The 2,000 original allocations per dataset produced one Spearman selection tie on HelpSteer3 and no undefined-selector fallbacks.

## Uncertainty and limitations

We resampled whole groups with replacement 1,000 times per panel and repeated selection, fitting and testing on 20 paired allocations per resample. Percentile intervals use replicate averages. Test items retained the multiplicity of their source group. Original estimates use all groups. The bootstrap uses fewer distinct test groups, particularly for HelpSteer2, where absolute errors are sensitive to the size of the test set.

| Panel | Distinct test groups in bootstrap samples, minimum / median / maximum | Infeasible samples redrawn |
|---|---:|---:|
| HelpSteer2 | 1 / 3 / 8 | 41 |
| HelpSteer3 | 9 / 17 / 26 | 0 |
| FRANK | 42 / 57 / 69 | 0 |

We conditioned on enough distinct groups for both 100-item budgets and at least one test group. The original HelpSteer2 data have just 20 blocks, so its interval estimates warrant particular caution. Different FRANK articles could share a judge call. Repeated allocations reuse items and cannot supply independent evidence from new raters or datasets.

## Verification

| Phase | Status | Evidence |
|---|---|---|
| Input and grouping checks | DONE | [Source hashes and selection counts](results134.json) |
| Repeated selection, fitting and testing | DONE | [Analysis](run134.py), seed 20261228 |
| Reproduction | DONE | Two byte-identical runs and six passing [tests](test134.py), including scalar replays on all three panels |

The SHA-256 digest of the full result was `8ef5f31c41f05fb1302fabad4644445056a2494b99d34559e8e07bec2b47f195`.

[Reproduction commands](README.md) · [Reading guide](HOW_TO_READ_RESULTS.md)

**TLDR-end:** [corr-vs-ce: ICML 2027 readiness] This separate-calibration analysis found no statistically significant post-fit selection advantage. Strong individual-rating skill coexisted with larger pass-rate errors than the constant on two panels.
