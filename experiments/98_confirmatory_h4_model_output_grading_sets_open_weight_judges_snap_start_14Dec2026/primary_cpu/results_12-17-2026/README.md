# Experiment 98 primary analysis, 12-17-2026

The registered decision is **INCONCLUSIVE**. The independent review of 12-18-2026 returned PASS-WITH-FIXES (see ../../REVIEW_PRIMARY.md); the verdict is unchanged. Point estimates favored RPS in all six comparisons, but three intervals include zero.

## Selecting a judge

We selected one of seven judges using 100 distinct tasks with one human rating each. We then measured regret on separate source groups. Regret is the selected judge’s loss above the best judge in this pool on those groups. Each difference subtracts the regret under ranked probability score (RPS) selection from the regret under correlation selection. A positive difference favors selecting by RPS. The primary scale divides RPS regret by the base-rate forecast’s test RPS and multiplies by 100.

The intervals cover the middle 95% of 1,000 source-group bootstrap means, each averaging 50 splits. The two-sided sign-tail p-values use the registered plus-one correction. Each block adjusts its six p-values together by Holm’s method. Only the RPS block determines the decision.

### RPS skill points (primary)

| Dataset | Selection comparator | Difference [95% interval] | Two-sided p | Holm p |
|---|---|---:|---:|---:|
| HelpSteer2 | Spearman | 21.8020 [16.5072, 26.8455] | 0.0020 | 0.0120 |
| HelpSteer2 | Pearson | 18.6885 [14.1574, 23.6821] | 0.0020 | 0.0120 |
| SummEval consistency | Spearman | 32.4257 [12.5231, 55.8167] | 0.0040 | 0.0160 |
| SummEval consistency | Pearson | 5.3256 [-1.9570, 16.6757] | 0.2478 | 0.7433 |
| MT-Bench | Spearman | 2.5315 [-2.3449, 8.3825] | 0.3257 | 0.7433 |
| MT-Bench | Pearson | 1.7366 [-1.9816, 6.1549] | 0.3636 | 0.7433 |

### Cross-entropy in nats (secondary)

| Dataset | Selection comparator | Difference [95% interval] | Two-sided p | Holm p |
|---|---|---:|---:|---:|
| HelpSteer2 | Spearman | 3.4206 [2.8493, 4.0087] | 0.0020 | 0.0120 |
| HelpSteer2 | Pearson | 2.8783 [2.1543, 3.5705] | 0.0020 | 0.0120 |
| SummEval consistency | Spearman | 0.3539 [0.1516, 0.5800] | 0.0020 | 0.0120 |
| SummEval consistency | Pearson | 0.0750 [-0.0077, 0.1902] | 0.0899 | 0.0899 |
| MT-Bench | Spearman | 0.6486 [0.2913, 1.0429] | 0.0020 | 0.0120 |
| MT-Bench | Pearson | 0.5953 [0.2968, 0.9393] | 0.0020 | 0.0120 |

### Total variation distance × 100 (secondary)

| Dataset | Selection comparator | Difference [95% interval] | Two-sided p | Holm p |
|---|---|---:|---:|---:|
| HelpSteer2 | Spearman | 7.1237 [4.8383, 9.4451] | 0.0020 | 0.0120 |
| HelpSteer2 | Pearson | 5.8166 [3.6292, 8.1977] | 0.0020 | 0.0120 |
| SummEval consistency | Spearman | 12.0603 [5.0883, 19.3723] | 0.0020 | 0.0120 |
| SummEval consistency | Pearson | 2.1870 [-0.3413, 6.0946] | 0.1918 | 0.1918 |
| MT-Bench | Spearman | -4.1036 [-6.7011, -2.0788] | 0.0020 | 0.0120 |
| MT-Bench | Pearson | -3.8212 [-6.3315, -1.9272] | 0.0020 | 0.0120 |

## Absolute scores

Each task receives equal weight. The intervals are pointwise 95% source-group bootstrap intervals. Lower values are better for RPS, cross-entropy (CE) and total variation distance (TVD). Spearman and Pearson compare expected ratings. No hypothesis test applies to these descriptive estimates. The `pilot_pool_base_rate_in_sample` reference in the original table is the pooled human label distribution of the same tasks being scored (in-sample, so optimistic); the name is inherited from the pilot code. On HelpSteer2 and MT-Bench every judge is at or below the base rate.

### HelpSteer2

832 tasks from 416 groups, 2,900 ratings, 5 response categories.

| Judge | RPS | CE (nats) | TVD | Spearman | Pearson |
|---|---:|---:|---:|---:|---:|
| meta-llama/Llama-3.1-8B-Instruct | 0.1973 [0.1864, 0.2094] | 2.7538 [2.5846, 2.9340] | 0.5556 [0.5355, 0.5746] | 0.2445 [0.1671, 0.3152] | 0.3940 [0.3066, 0.4717] |
| google/gemma-3-12b-it | 0.2341 [0.2204, 0.2484] | 6.6395 [6.3249, 6.9327] | 0.6392 [0.6155, 0.6621] | 0.2999 [0.2259, 0.3702] | 0.4207 [0.3346, 0.5013] |
| Qwen/Qwen2.5-7B-Instruct | 0.2381 [0.2232, 0.2529] | 5.4715 [5.1809, 5.7701] | 0.5882 [0.5654, 0.6101] | 0.3314 [0.2645, 0.3965] | 0.4184 [0.3366, 0.4943] |
| Qwen/Qwen2.5-1.5B-Instruct | 0.2723 [0.2543, 0.2901] | 4.6803 [4.4183, 4.9578] | 0.5614 [0.5387, 0.5839] | 0.1531 [0.0855, 0.2245] | 0.1913 [0.0948, 0.2871] |
| microsoft/Phi-3.5-mini-instruct | 0.2741 [0.2579, 0.2907] | 6.4854 [6.1845, 6.7881] | 0.6071 [0.5846, 0.6297] | 0.1707 [0.1003, 0.2445] | 0.1843 [0.0937, 0.2825] |
| mistralai/Mistral-7B-Instruct-v0.3 | 0.2564 [0.2399, 0.2727] | 5.5199 [5.2239, 5.8166] | 0.5848 [0.5622, 0.6069] | 0.1659 [0.0982, 0.2367] | 0.2578 [0.1762, 0.3399] |
| google/gemma-3-27b-it | 0.2420 [0.2301, 0.2554] | 7.9473 [7.6388, 8.2606] | 0.6891 [0.6677, 0.7098] | 0.3352 [0.2652, 0.4079] | 0.3977 [0.3164, 0.4792] |

### Selection checks for HelpSteer2

Every split used 100 labeled tasks. Minimum, median and maximum all equal 100.

| Selection rule | Ties (%) | Undefined (%) |
|---|---:|---:|
| RPS | 0.0000 | 0.0000 |
| Spearman | 0.0160 | 0.0000 |
| Pearson | 0.0000 | 0.0000 |

### SummEval consistency

1,280 tasks from 80 groups, 3,840 ratings, 5 response categories.

| Judge | RPS | CE (nats) | TVD | Spearman | Pearson |
|---|---:|---:|---:|---:|---:|
| meta-llama/Llama-3.1-8B-Instruct | 0.1843 [0.1708, 0.1979] | 2.1003 [1.9480, 2.2530] | 0.6792 [0.6520, 0.7041] | 0.4746 [0.4263, 0.5157] | 0.5972 [0.5469, 0.6418] |
| google/gemma-3-12b-it | 0.0582 [0.0497, 0.0667] | 1.4355 [1.2219, 1.6461] | 0.1411 [0.1226, 0.1599] | 0.5028 [0.4573, 0.5415] | 0.7301 [0.6658, 0.7846] |
| Qwen/Qwen2.5-7B-Instruct | 0.1335 [0.1209, 0.1462] | 2.7022 [2.4172, 3.0005] | 0.5077 [0.4655, 0.5492] | 0.4899 [0.4406, 0.5316] | 0.6223 [0.5681, 0.6699] |
| Qwen/Qwen2.5-1.5B-Instruct | 0.2665 [0.2478, 0.2853] | 2.6439 [2.4195, 2.8704] | 0.7854 [0.7598, 0.8111] | 0.2855 [0.2259, 0.3432] | 0.3027 [0.2436, 0.3608] |
| microsoft/Phi-3.5-mini-instruct | 0.0716 [0.0611, 0.0814] | 1.3974 [1.2065, 1.5803] | 0.1684 [0.1441, 0.1925] | 0.3871 [0.3328, 0.4361] | 0.5474 [0.4780, 0.6137] |
| mistralai/Mistral-7B-Instruct-v0.3 | 0.0746 [0.0648, 0.0852] | 1.2946 [1.1244, 1.4792] | 0.1722 [0.1515, 0.1937] | 0.3574 [0.2964, 0.4139] | 0.5562 [0.4726, 0.6307] |
| google/gemma-3-27b-it | 0.0607 [0.0522, 0.0690] | 1.6892 [1.4786, 1.9080] | 0.1444 [0.1279, 0.1615] | 0.5120 [0.4668, 0.5514] | 0.7107 [0.6450, 0.7680] |

### Selection checks for SummEval consistency

Every split used 100 labeled tasks. Minimum, median and maximum all equal 100.

| Selection rule | Ties (%) | Undefined (%) |
|---|---:|---:|
| RPS | 0.0000 | 0.0000 |
| Spearman | 0.0380 | 0.0000 |
| Pearson | 0.0000 | 0.0000 |

### MT-Bench

1,460 tasks from 64 groups, 2,685 ratings, 3 response categories.

| Judge | RPS | CE (nats) | TVD | Spearman | Pearson |
|---|---:|---:|---:|---:|---:|
| meta-llama/Llama-3.1-8B-Instruct | 0.2966 [0.2851, 0.3071] | 1.6527 [1.5774, 1.7263] | 0.6812 [0.6639, 0.6982] | 0.1858 [0.1100, 0.2581] | 0.1976 [0.1159, 0.2713] |
| google/gemma-3-12b-it | 0.2507 [0.2297, 0.2732] | 2.3022 [2.0738, 2.5479] | 0.3769 [0.3459, 0.4105] | 0.5760 [0.5251, 0.6241] | 0.5468 [0.4918, 0.5984] |
| Qwen/Qwen2.5-7B-Instruct | 0.2409 [0.2220, 0.2609] | 1.6331 [1.4896, 1.7898] | 0.4496 [0.4200, 0.4805] | 0.4931 [0.4312, 0.5493] | 0.4871 [0.4253, 0.5444] |
| Qwen/Qwen2.5-1.5B-Instruct | 0.2929 [0.2817, 0.3038] | 1.2987 [1.2529, 1.3429] | 0.6059 [0.5932, 0.6185] | -0.0840 [-0.1473, -0.0204] | -0.0870 [-0.1465, -0.0237] |
| microsoft/Phi-3.5-mini-instruct | 0.4497 [0.4279, 0.4724] | 5.0175 [4.6635, 5.4267] | 0.5820 [0.5545, 0.6116] | 0.3869 [0.3204, 0.4522] | 0.1615 [0.1008, 0.2218] |
| mistralai/Mistral-7B-Instruct-v0.3 | 0.3138 [0.2896, 0.3408] | 2.0734 [1.8424, 2.3438] | 0.5129 [0.4809, 0.5460] | 0.3019 [0.2232, 0.3779] | 0.2817 [0.2096, 0.3498] |
| google/gemma-3-27b-it | 0.2646 [0.2398, 0.2900] | 3.6924 [3.3069, 4.0860] | 0.3863 [0.3499, 0.4241] | 0.5584 [0.5073, 0.6063] | 0.5313 [0.4723, 0.5865] |

### Selection checks for MT-Bench

Every split used 100 labeled tasks. Minimum, median and maximum all equal 100.

| Selection rule | Ties (%) | Undefined (%) |
|---|---:|---:|
| RPS | 0.0000 | 0.0000 |
| Spearman | 0.0060 | 0.0000 |
| Pearson | 0.0000 | 0.0000 |

## Scope

This analysis concerns seven fixed judges and the three analysis splits. Several tasks can come from the same source. Resampling does not increase the number of independent sources. The pilot was separate. These results do not evaluate a new judge, a smaller rating budget or a training objective.

[Protocol](../../PROTOCOL.md) · [Validation](validation.json) · [Analysis](primary_results.json) · [Original table](PRIMARY_TABLE.md) · [Completion hashes](completed.json) · [Checks](../README.md)
