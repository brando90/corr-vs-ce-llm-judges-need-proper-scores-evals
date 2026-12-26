# Does distributional scoring improve judge choice beyond mean squared error? (12-25-2026)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/133_mean_error_vs_distribution_with_matched_recalibration_start_25Dec2026/results.md>

**Status** DONE · **Last updated** 12-25-2026 · [Google results document](https://docs.google.com/document/d/1af3MwHGg39cnNmz0AlImWN6hjuOTVz6n6PErXg2lFLo/edit)

As of 12-25-2026, selecting on the entire distribution reduced average test loss slightly in each comparison. **None of the four differences met the prespecified significance criterion.** These data leave open whether distributional selection improves on mean squared error. They do not establish equivalence.

## Held-out results

Both columns of selected-judge loss use normalized ranked probability score, the average squared cumulative probability error across rating cutpoints against one observed vote. Lower is better on a 0 to 1 scale. We average over votes within item, items equally and then validation draws.

The gain subtracts the test loss of the judge chosen by distributional score from that of the judge chosen by mean squared error. We divide by the average test loss of the constant validation rating distribution and multiply by 100. Positive points favor distributional selection. Agreement counts draws in which both criteria chose the same judge.

| Dataset and forecast | Constant loss | Mean error selection loss | Distributional selection loss | Gain in reference points [95% interval] | Holm-adjusted p | Agreement out of 2,000 |
|---|---:|---:|---:|---:|---:|---:|
| HelpSteer2 original | 0.193400 | 0.144010 | 0.143989 | +0.0108 [−0.0011, +0.0244] | 0.3296 | 1,947 |
| HelpSteer2 after recalibration | 0.193400 | 0.142945 | 0.142706 | +0.1237 [−0.0430, +0.2954] | 0.4704 | 1,637 |
| HelpSteer3 original | 0.199959 | 0.128147 | 0.128024 | +0.0618 [−0.0617, +0.1943] | 0.6799 | 1,809 |
| HelpSteer3 after recalibration | 0.199959 | 0.128906 | 0.128800 | +0.0531 [−0.0690, +0.1821] | 0.6799 | 1,746 |

We used 10,000 paired whole-test-block bootstrap resamples per dataset, recomputing the ratio each time. Intervals are pointwise percentile intervals. Two-sided bootstrap tests of zero gain use inclusive tails with a plus-one correction and Holm adjustment across the four rows. The [protocol](PROTOCOL.md) requires positive gain and adjusted p below 0.05 in all four rows for a consistent advantage.

As a descriptive check, the distribution-selected judges also had slightly lower test squared error of the expected rating against individual votes in all four comparisons. [Full results](results133.json) give the values normalized by squared rating range, selection counts, grid choices and input hashes.

## What the comparison covers

The [protocol fixed before analysis](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/commit/72ab22d) reused previously studied ratings and forecasts. No new human ratings or model calls entered this experiment. Each dataset had one fixed split of 240 validation and 240 test items. No prompt crossed the split.

- **HelpSteer2 helpfulness** used the five complete judges from Experiment 112. The original Opus judge was ineligible. All five included judges had forecasts for all 480 items. Each half had ten blocks of 24 responses. Validation had 858 votes and test had 834.
- **HelpSteer3 preference** used six judges from Experiment 117. Each half had 40 batches of six pairs and 720 votes. Uniform forecasts replaced 12 missing predictions among 2,880, six each from Opus and Sonnet in the same test batch.

On each of 2,000 draws, both selectors saw one observed vote sampled uniformly for each of 100 distinct validation items. We compared all eligible judges exhaustively using either squared error of the expected rating or normalized ranked probability score. In the recalibration arm both criteria shared each judge's adjustment. We minimized ranked probability score over nine cumulative-logit slope and shift pairs, selected judges by pooled held-out losses from five validation folds grouped by block, and refit the adjustment on all 100 votes. The search was exhaustive within the specified grid. No judge was trained. Neither dataset had invalid draws, selection ties or grid ties.

The intervals describe uncertainty from test blocks for this split, these judges and these validation draws. HelpSteer2 had only ten test blocks. Repeated draws from the validation pool do not supply additional independent test data.

## Verification

| Phase | Status | Evidence |
|---|---|---|
| Split and forecast checks | DONE | [Input hashes and block membership](results133.json) |
| Four comparisons and multiplicity correction | DONE | [Analysis](run133.py) with seed 20261227 |
| Repeatability | DONE | Two runs produced identical output. All seven [tests](test133.py) passed twice. |

The first development run stopped on a dimension mismatch in the secondary item-mean calculation before writing estimates. Including all rating categories corrected it. The successful runs produced the same SHA-256 digest, `a2278f64358e1aa2ec91c2e61e9dc7ae267b6c27e420730c2047e21fc08edaad`.

[Reproduction commands](README.md) · [Reading guide](HOW_TO_READ_RESULTS.md)

**TLDR-end:** [corr-vs-ce: ICML 2027 readiness] The four comparisons provide no statistically significant evidence of an advantage over mean squared error on these two judge pools.
