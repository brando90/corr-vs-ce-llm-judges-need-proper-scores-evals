# Choosing a judge with 100 human ratings (12-25-2026)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/132_source_grouped_selection_and_single_draw_triage_start_25Dec2026/results.md>

**TLDR:** On Humicroedit, the judge selected by proper score had much lower loss than the correlation picks, yet a constant forecast with the same budget did better in every split. On HelpSteer3, switching selection rules using one validation draw had no demonstrated benefit.

As of 12-25-2026, these are robustness checks on previously studied data. [A and B protocol](PROTOCOL.md) was committed at f00e1e1 before execution. [C](BASELINE_PROTOCOL.md) was specified at bd2c739 after seeing A and B and before running C. All are outside the original eleven decisions. [Dated Google Doc](https://docs.google.com/document/d/1af3MwHGg39cnNmz0AlImWN6hjuOTVz6n6PErXg2lFLo/edit?usp=drivesdk).

## What a gain means

Every policy is evaluated on the same held-out items within each comparison. Loss is the normalized ranked probability score, the mean squared error in cumulative probabilities across rating cutpoints (0 to 1, lower is better). Each test vote is scored separately and each item gets equal weight. A skill point is 1% of the constant reference's held-out loss. A positive difference favors the second policy. Intervals are pointwise 95% bootstrap percentiles. Two-sided paired bootstrap tail tests of zero difference include a plus-one correction. Holm adjustment covers the four primary comparisons together at 0.05. Lower point estimates alone do not establish superiority.

| Held-out loss difference | Skill points [95% interval] | Raw p | Holm p |
|---|---:|---:|---:|
| Humicroedit, Spearman selection minus proper selection | +73.60 [62.75, 85.27] | 0.0020 | 0.0080 |
| Humicroedit, Pearson selection minus proper selection | +71.91 [60.98, 83.44] | 0.0020 | 0.0080 |
| HelpSteer3, proper selection minus switching with Spearman | −0.16 [−0.87, 0.51] | 0.6437 | 1.0000 |
| HelpSteer3, proper selection minus switching with Pearson | −0.20 [−0.88, 0.45] | 0.5449 | 1.0000 |

## Humicroedit. Would we deploy the winning judge?

No, for this pool and this target. Among seven frozen open-weight judges, the proper selector picked Mistral in 49,999 of 50,000 splits. Its policy loss was 0.28672, against 0.41472 for Spearman and 0.41178 for Pearson. The all-vote validation-half marginal used to scale the comparison scored 0.17399.

The budget-matched constant in C simply predicts the frequencies of the very same 100 votes shown to the selectors. It scored 0.17566 [0.17316, 0.17797]. The selected judge's excess loss was +0.11105 [0.10548, 0.11614]. The constant won on 50,000/50,000 overlapping splits. This fraction describes resampling stability, not 50,000 independent replications. The comparison is descriptive.

There were 3,024 edits of 1,031 normalized source headlines and 15,310 votes on four levels. The original edit-level analysis reported +74.15 and +71.99 points. We kept each source intact in 1,000 source bootstraps with 50 random half-splits apiece. Sampling 100 distinct edits covered 90.21 sources on average. Requiring 100 distinct validation sources instead gave +73.54 [62.79, 84.57] and +71.92 [60.78, 82.88]. No gain here establishes usefulness beyond a constant or transport to another task.

## HelpSteer3. Can a single sample tell us when to switch?

For each of 2,000 draws of 100 votes, five-fold validation estimated the gain of proper selection. We used its full-sample choice when the estimate exceeded one point and otherwise used the specified correlation choice. The validation reference used exactly the same 100 votes. On 240 held-out pairs, loss was 0.20137 for that reference, 0.12237 for always selecting by proper score, 0.12269 and 0.12277 for the two switching rules, and 0.12295 and 0.12294 for always using Spearman and Pearson respectively.

The estimated and realized gains fell on the same side of one point in 1,126/2,000 and 1,090/2,000 draws. Predicting no material gain every time agreed in 1,415/2,000 and 1,465/2,000. The earlier 8/8 comparison classified averages across resamples. These frequencies measure a different question. They do not imply that a switching policy increases risk significantly.

We separated the 480 distinct contexts by their 80 six-pair elicitation batches, 40 for validation and 40 for testing, and kept each batch together in inner folds. Each pair had three votes on seven ordered levels. Twelve missing forecasts out of 2,880 were replaced with uniform probabilities, all in validation batch 11. Removing that batch gave −0.21 [−0.97, 0.51] and −0.23 [−0.99, 0.50] points. The 10,000 test-batch resamples condition on this split, its validation draws, and these six judges. They do not cover another validation cohort. No validation draw failed.

## Reproduction

Run the commands in [README](README.md). The selection search is exhaustive over the fixed pools on one sampled vote per validation item. This optimizes the observed criterion only. There is no judge training. All judge names, input hashes, tie and fallback counts and raw estimates are in [A](results_a.json), [B](results_b.json) and [C](results_c.json). [Primary comparisons](primary.json) are generated by combine.py. No additional model or human ratings were requested.
