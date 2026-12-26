# Reading the separate acceptance comparison (12-26-2026)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/141_separate_acceptance_votes_for_calibrated_judges_start_26Dec2026/HOW_TO_READ_RESULTS.md>

**TLDR:** As of 12-26-2026 the [results](results.md) compare two uses of 100 validation votes. Holding back 40 votes for acceptance leaves only 60 to select and calibrate the judge.

## Read the three controls separately

The [aggregate file](results141.json) uses `separate60_40` as the target. Choose and calibrate one judge on the first 60 votes. Score that fixed forecast and the fixed 60-vote constant on the other 40 votes. Accept the judge only for an improvement greater than 1e−12. After rejection predict the 100-vote marginal. No acceptance vote can change the choice or map of an accepted judge.

- `reuse100` uses all 100 votes both to choose a judge and to decide whether to deploy it. This tests the combined effect of reserving acceptance votes and reducing the fitting budget.
- `constant100` always uses the 100-vote marginal. This tests whether the whole policy improves over a constant. The 60-vote constant used for the acceptance check is a different forecast.
- `always60` deploys the identical 60-vote judge and fitted map on every draw. This tests the effect of replacing that forecast with the pooled constant when acceptance fails.

## Losses, decisions and uncertainty

Normalized ranked probability score (RPS) averages squared cumulative probability errors over nonterminal cutpoints against individual votes. Average across votes within each test item, then items equally and then draws. Lower is better on [0, 1]. `skill_sp` is 100 times the fraction of constant loss saved. In `target_gain_sp`, subtract the target's test loss from the named comparator's loss, divide by mean 100-vote constant loss and multiply by 100. Positive favors separate acceptance.

Each `action_differs` count includes changes of judge, changes of map and switches between any judge and the constant. `target_helps` and `target_harms` count draws in which separate acceptance improved or worsened test loss relative to that comparator. `deployed_worse` and `rejected_better` compare the selected judge with the 100-vote constant on the same test items, using tolerance 1e−12. The recorded judge counts follow the `judges` array. Map counts use the [Experiment 133 grid](../133_mean_error_vs_distribution_with_matched_recalibration_start_25Dec2026/run133.py) with identity first.

`auc` is area under the receiver operating characteristic curve for the stated event, higher better on [0, 1]. Count the constant as 0.5. `pass_error_pp` measures mean absolute error of the predicted event rate in percentage points, lower better. These and the counts are descriptive.

The [protocol](PROTOCOL.md) freezes one split per previously examined panel. The 2,000 validation draws share test items. Paired pointwise 95% intervals come from 10,000 resamples of whole test groups, preserving each item's group multiplicity. They condition on the observed validation draws. A narrow interval does not measure how often a rare deployment error will recur. All 18 paired tests share one Holm correction.
