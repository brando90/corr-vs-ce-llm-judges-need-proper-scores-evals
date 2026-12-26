# Does reserving votes for a deployment decision help? (12-26-2026)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/141_separate_acceptance_votes_for_calibrated_judges_start_26Dec2026/results.md>

**Status** DONE · **Last updated** 12-26-2026 · [Google results document](https://docs.google.com/document/d/14yp9AFjen82V4WVoXqbPdPKo5i_4YB9FUvWEQANpc7o/edit)

As of 12-26-2026, **reserving 40 of 100 validation votes for acceptance raised test loss on five of six panels.** On XSumFaith, the only improvement over reusing all 100 votes, the separate rule still had higher mean loss than always predicting the constant. The adjusted comparison with that constant was inconclusive.

The [protocol](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/commit/2bc2afa) was frozen before computing these results. All panels and forecasts have prior exposure. We retained the fixed validation and test partitions of Experiments 137 and 139. We changed how validation items are sampled and recomputed every rule on matched votes.

## Spending 100 votes

Each of 2,000 draws randomly assigns whole validation groups to selection and acceptance before sampling one vote per distinct item. The target uses 60 votes to select and calibrate a judge, then compares its fixed forecast with the 60-vote constant on 40 items from disjoint groups. The judge must improve normalized ranked probability score (RPS) by more than 1e−12. If accepted we deploy it unchanged. If declined we use the distribution of all 100 votes as a constant forecast.

The reuse rule uses all 100 votes for selection and acceptance, comparing excluded-fold predictions of the selected judge and the constant. It refits on 100 votes. The remaining two controls always deploy the 60-vote choice or always predict the 100-vote constant. Both selection budgets use five folds of whole groups. We exhaustively choose each judge's calibration map on four folds, forecast the excluded fold and select the lowest pooled RPS among eligible judges. We then refit the chosen judge's map on the full selection budget. The nine maps cross slopes 0.5, 1 and 2 with shifts −0.5, 0 and +0.5 on the cumulative logits. We trained no model.

Test RPS is the mean squared error of cumulative probabilities over nonterminal cutpoints, from 0 to 1, lower better. We score individual test votes, average within item, then equally over items and draws.

| Panel | Separate acceptance | Reuse all 100 | Constant with 100 votes | Always deploy 60-vote choice |
|---|---:|---:|---:|---:|
| Humicroedit | 0.17728 | 0.17705 | 0.17705 | 0.25949 |
| HelpSteer2 | 0.14533 | 0.14296 | 0.17051 | 0.14388 |
| HelpSteer3 | 0.13704 | 0.13565 | 0.20006 | 0.13701 |
| Frontier FRANK | 0.17198 | 0.16782 | 0.25685 | 0.17075 |
| XSumFaith | 0.09564 | 0.09891 | 0.09148 | 0.10591 |
| Open-weight FRANK | 0.24035 | 0.23504 | 0.25677 | 0.23743 |

## Paired gains and reversals

Each entry subtracts the target's test RPS from the named comparator's test RPS. Divide by the mean loss of the 100-vote constant and multiply by 100. Positive favors separate acceptance. One point equals one percent of constant loss. Brackets show paired pointwise 95% intervals, followed by Holm-adjusted p-values.

| Panel | Gain vs reuse [95% interval], p | Gain vs constant [95% interval], p | Gain vs always deploying 60-vote choice [95% interval], p |
|---|---:|---:|---:|
| Humicroedit | −0.134 [−0.144, −0.123], 0.0036 | −0.134 [−0.144, −0.123], 0.0036 | +46.433 [42.679, 50.366], 0.0036 |
| HelpSteer2 | −1.387 [−1.601, −1.184], 0.0036 | +14.770 [7.531, 20.978], 0.0036 | −0.850 [−1.358, −0.270], 0.0280 |
| HelpSteer3 | −0.693 [−0.926, −0.458], 0.0036 | +31.498 [23.033, 38.825], 0.0036 | −0.016 [−0.022, −0.010], 0.0036 |
| Frontier FRANK | −1.621 [−1.766, −1.475], 0.0036 | +33.042 [25.810, 40.310], 0.0036 | −0.480 [−0.632, −0.329], 0.0036 |
| XSumFaith | +3.574 [0.834, 6.774], 0.0336 | −4.549 [−10.075, 0.214], 0.1236 | +11.229 [3.881, 19.966], 0.0070 |
| Open-weight FRANK | −2.067 [−3.349, −0.826], 0.0084 | +6.394 [1.624, 11.275], 0.0336 | −1.136 [−2.508, 0.206], 0.1236 |

The comparison with reuse changes both the acceptance data and the number of votes available for fitting. It cannot identify the effect of reuse alone. The final column holds the 60-vote judge and map fixed. Fallback improved on always deploying that choice on Humicroedit and XSumFaith. It worsened loss on both HelpSteer panels and frontier FRANK. The open-weight FRANK comparison remained inconclusive.

## Where deployment failed

All counts are draws out of 2,000 per panel. The last two columns compare the selected 60-vote judge with the **100-vote** constant on the same test items. This differs from the 60-vote constant used in the acceptance check.

| Panel | Deployed with reuse | Deployed with separate acceptance | Declined with separate acceptance | Deployed a worse judge | Declined a better judge |
|---|---:|---:|---:|---:|---:|
| Humicroedit | 0 | 6 | 1994 | 6 | 0 |
| HelpSteer2 | 2000 | 1879 | 121 | 1 | 121 |
| HelpSteer3 | 2000 | 1999 | 1 | 0 | 1 |
| Frontier FRANK | 2000 | 1966 | 34 | 0 | 34 |
| XSumFaith | 1369 | 900 | 1100 | 869 | 21 |
| Open-weight FRANK | 1943 | 1551 | 449 | 45 | 393 |

On XSumFaith, separate acceptance deployed a judge in 900 draws and the chosen judge trailed the matched constant in 869 of them. On HelpSteer2 and frontier FRANK, every rejection replaced a better forecast with a worse one. On Humicroedit, reuse always used the constant. Separate acceptance deployed a judge six times, each time increasing loss.

**A single decision can produce a small adjusted p-value here.** The entire 0.016-point loss on HelpSteer3 relative to always deploying the 60-vote choice came from one rejection. The bootstrap resampled the test groups while holding this rejection fixed. It cannot establish how often that decision would recur with fresh validation votes.

## Event estimates and ranking

The event is funniness at least two on Humicroedit, helpfulness at least three on HelpSteer2, preference for displayed B on HelpSteer3 with ties counted as nonpasses, and a factual vote on the other panels. Area under the receiver operating characteristic curve (AUC) uses each item's positive and negative vote fractions and half credit for tied predictions. Higher is better on [0, 1], with 0.5 for a constant. Event error is the absolute difference between predicted and observed test event rates in percentage points, averaged over draws. Lower is better. Both measures are descriptive.

| Panel | Separate AUC | Reuse AUC | Separate event error | Reuse event error | Constant event error |
|---|---:|---:|---:|---:|---:|
| Humicroedit | 0.500 | 0.500 | 3.50 | 3.49 | 3.49 |
| HelpSteer2 | 0.737 | 0.754 | 4.24 | 4.07 | 3.41 |
| HelpSteer3 | 0.850 | 0.851 | 5.43 | 5.51 | 4.11 |
| Frontier FRANK | 0.824 | 0.830 | 4.21 | 3.51 | 8.03 |
| XSumFaith | 0.587 | 0.637 | 2.28 | 2.20 | 2.44 |
| Open-weight FRANK | 0.685 | 0.732 | 14.02 | 15.46 | 7.84 |

On XSumFaith the improvement in individual-vote loss over reuse came with weaker discrimination. Its event-rate error also rose slightly. On both HelpSteer panels, the constant had smaller mean event-rate error than either selection policy.

## Data and checks

| Panel | Eligible judges | Validation groups | Held-out groups | Test items | Test votes |
|---|---:|---:|---:|---:|---:|
| Humicroedit | 7 | 515 headlines | 516 headlines | 1,514 | 7,655 |
| HelpSteer2 | 5 | 10 blocks | 10 blocks | 240 | 838 |
| HelpSteer3 | 6 | 40 batches | 40 batches | 240 | 720 |
| Frontier FRANK | 6 | 99 articles | 99 articles | 297 | 891 |
| XSumFaith | 7 | 198 articles | 198 articles | 747 | 2,235 |
| Open-weight FRANK | 7 | 99 articles | 99 articles | 495 | 1,485 |

Each test split kept whole groups together. We preserved uniform replacements for 12 missing forecasts on HelpSteer3 and 18 on frontier FRANK. No draws required resampling for feasibility. No selector, acceptance or calibration ties occurred. HelpSteer2 has only ten test blocks. FRANK panels share sources and frontier FRANK articles can share judge calls. XSumFaith includes only summaries flagged for hallucinations.

Intervals come from 10,000 paired whole-test-group bootstrap resamples per panel. Item weights retain group multiplicities. We used two-sided inclusive bootstrap tails with plus-one correction and one Holm adjustment across all 18 comparisons. Positive findings require positive gain and adjusted p below 0.05. Results condition on one allocation per panel and the fixed 2,000 validation draws. They cannot establish performance on new rosters, new ratings or other acceptance budgets.

Both components and the combined report reproduced byte for byte. The join verified earlier partitions and inputs before adjusting the tests. Five [generated checks](test141.py) covered group separation, the original 100-vote rule, direct 60-vote fit and 40-vote decision calculations, test scoring and tie handling. Four [aggregate checks](test_results141.py) covered the receipt, losses, deployment counts and adjusted comparisons.

[Full estimates](results141.json) · [Reading guide](HOW_TO_READ_RESULTS.md) · [Reproduction](README.md) · [Analysis](run141.py)

**TLDR-end:** [corr-vs-ce: ICML 2027 readiness] Separate acceptance improved on reuse only on XSumFaith, where its mean loss still exceeded the constant's. This result is specific to the 60/40 budget and these six fixed splits.
