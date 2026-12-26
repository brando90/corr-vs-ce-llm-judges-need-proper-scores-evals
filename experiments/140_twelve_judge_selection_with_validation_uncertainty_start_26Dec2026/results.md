# Choosing among twelve HelpSteer2 judges, 12-26-2026

**Doc link** [Experiment 140 results](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/140_twelve_judge_selection_with_validation_uncertainty_start_26Dec2026/results.md) · [Dated research update](https://docs.google.com/document/d/14yp9AFjen82V4WVoXqbPdPKo5i_4YB9FUvWEQANpc7o/edit)

**TLDR** The strongest selection rule still lost to a constant forecast. Choosing a judge by normalized ranked probability score (RPS) gave mean held-out loss **0.20474**, lower than all three competing ways of choosing a judge. Simply predicting the validation rating distribution for every item gave **0.18197**. The prespecified fallback used the constant in all 2,000 validation draws. This panel does not support deploying the selected raw judge.

| Phase | Status on 12-26-2026 | Evidence |
|---|---|---|
| Prospective registration | Complete | [Before Experiment 138 outcomes](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/commit/2bc2afa) |
| Validation decisions | Complete | [Decision commit](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/commit/1a4aad6) and [numeric lock](lock.json) |
| Held-out scoring | Complete | [Scores](scores.json) and [analysis](analyze.py) |
| Public consistency audit | Passed within scope | [Independent program](verify_public.py) and [scope](HOW_TO_READ_RESULTS.md#what-the-public-audit-can-check) |

## One larger search on an existing panel

We reused the 12 frozen public checkpoints and 600 short, complete prompt–response pairs from [Experiment 138](../138_full_text_individual_judges_start_26Dec2026/PROTOCOL.md). We searched all 12 candidates together. Each response was judged in its own context. This comparison shares the earlier experiment's HelpSteer2 helpfulness votes, forecasts and split. There was no new model training or human collection. Earlier research used other parts of this public corpus. The [exclusion record](../138_full_text_individual_judges_start_26Dec2026/prep_manifest.json) cannot rule out pretraining or other exposure.

For each of 2,000 draws, each rule used the same single recorded vote on each of 100 fixed validation prompts. We left all 100 calibration prompts unused. We computed losses on the same 400 held-out prompts, averaging votes within prompt, prompts within draw and losses across draws. The constant used the distribution of the 100 sampled validation votes. The fallback used it whenever the selected judge's validation RPS was at least as high. This rule reuses the selection labels. Searching 12 judges can make the selected judge's validation loss optimistic. The constant also uses these labels for fitting.

## Conditional test results

Normalized ranked probability score (RPS) averages squared cumulative probability errors at four cutoffs against an individual vote on grades 0–4. It ranges from 0 to 1. Lower is better. The table shows the first policy's test RPS minus the second's. Positive favors the second policy. One skill point is one percent of the constant's test RPS. Differences use unrounded losses.

| First policy | Second policy | Mean difference [95% interval] | Skill points [95% interval] | Holm-adjusted p |
|---|---|---:|---:|---:|
| Spearman selection | RPS selection | +0.04292 [0.03452, 0.05112] | +23.59 [18.85, 28.32] | 0.0012 |
| Pearson selection | RPS selection | +0.01331 [0.00940, 0.01701] | +7.31 [5.10, 9.53] | 0.0012 |
| Mean squared error selection | RPS selection | +0.00912 [0.00383, 0.01443] | +5.01 [2.05, 8.16] | 0.0036 |
| Constant | RPS selection | −0.02277 [−0.02955, −0.01588] | −12.51 [−16.09, −8.78] | 0.0012 |
| RPS selection | RPS with fallback | +0.02277 [0.01588, 0.02955] | +12.51 [8.78, 16.09] | 0.0012 |
| Constant | RPS with fallback | 0.00000 [0, 0] | 0.00 [0, 0] | 1.0000 |

Pointwise 95% percentile intervals use 10,000 paired resamples of the 400 test prompts. The same prompt counts apply across policies. The six two-sided tests use inclusive tails, a plus-one correction and Holm adjustment. All condition on the 100 validation prompts and 2,000 fixed ballot draws. Every selector fell back to the constant on every one of these draws. The final zero comes from identical decisions. The fourth and fifth contrasts therefore describe the same loss difference with opposite signs.

### Absolute test losses and diagnostics

The model-based rows deploy the selected judge unconditionally. Normalized ranked probability score (RPS) is primary. Cross-entropy averages negative log probabilities in nats. Total variation is half the sum of absolute differences from the empirical vote proportions. Lower is better for all three. Pass rate is the mean predicted probability of helpfulness at least 3, compared with **65.14%** of human votes after equal weighting of prompts. Absolute pass error is in percentage points, computed per draw and then averaged.

| Deployment | RPS [95% interval] | Cross-entropy | Total variation | Predicted pass rate | Absolute pass error |
|---|---:|---:|---:|---:|---:|
| Constant | 0.18197 [0.17354, 0.19058] | 1.45143 | 0.50521 | 61.86% | 3.67 |
| RPS selection | 0.20474 [0.19274, 0.21663] | 2.02726 | 0.56477 | 76.87% | 12.41 |
| Mean squared error selection | 0.21386 [0.20286, 0.22478] | 2.65051 | 0.64248 | 72.24% | 7.11 |
| Pearson selection | 0.21804 [0.20639, 0.22988] | 2.84652 | 0.61911 | 76.56% | 11.52 |
| Spearman selection | 0.24765 [0.23218, 0.26314] | 3.80856 | 0.57664 | 79.12% | 22.56 |

Intervals use the same 10,000 test-prompt resamples. Among the judge-selection rules, mean squared error had the smallest absolute pass error. A lower distributional loss need not give the smallest error on that decision quantity.

## How much did changing validation prompts matter?

In a separate **descriptive** check, each of 10,000 replicates resampled the validation prompts with replacement, redrew one vote per distinct original prompt, counted that same vote for every duplicate and repeated selection. The median number of distinct validation prompts was 63, ranging from 50 to 75. Each replicate also resampled the 400 test prompts with replacement.

The table gives the comparator's held-out normalized ranked probability score (RPS) minus that of the RPS-selected judge. Positive favors RPS selection. The ranges describe the middle 95% of the realized differences across joint replicates. Only the earlier test-only analysis gives confidence intervals for the conditional mean.

| Comparator | Mean [central 95% range] | RPS selection better | Tied | RPS selection worse |
|---|---:|---:|---:|---:|
| Spearman selection | +0.03897 [−0.01497, 0.09645] | 8,071 | 1,018 | 911 |
| Pearson selection | +0.01799 [−0.02669, 0.07499] | 6,091 | 2,418 | 1,491 |
| Mean squared error selection | +0.00763 [−0.04562, 0.03298] | 7,056 | 2,057 | 887 |
| Constant | −0.02474 [−0.07347, −0.00936] | 6 | 0 | 9,994 |

The fallback used the constant in **9,058 of 10,000** joint replicates. In the 942 remaining replicates, deploying the RPS-selected judge helped relative to the constant twice and hurt 940 times. Average loss was 0.18597 with fallback and 0.18370 for the constant alone. The fallback did not reliably identify situations where a judge should replace the constant.

These draws reuse the same ratings. They do not add independent evidence about new models, validation populations, or tasks. [How to read the files and reproduce the checks](HOW_TO_READ_RESULTS.md) distinguishes the evidence available from public summaries from the complete ballot replay.
