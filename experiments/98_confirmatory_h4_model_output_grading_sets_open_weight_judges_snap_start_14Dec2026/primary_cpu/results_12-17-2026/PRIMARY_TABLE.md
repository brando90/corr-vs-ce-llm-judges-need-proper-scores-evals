# Exp 98 primary results (real-primary)

Design: n = 100 labeled tasks (one human vote each), 1000 source-group bootstrap replicates x 50 group-disjoint splits per set, seed 20261299. Selector difference = correlation-selector regret minus RPS-selector regret, positive favors RPS selection. Intervals: percentile 95% over replicate means.

## Selector regret differences (RPS first, then CE, TVD)

| Set | Target (unit) | Comparator | Mean | 95% interval | p (two-sided) |
|---|---|---|---|---|---|
| helpsteer2 | RPS (RPS skill points (100 x regret / pool-half base-rate test RPS)) | spearman | 21.802 | [16.507, 26.846] | 0.0020 |
| helpsteer2 | RPS (RPS skill points (100 x regret / pool-half base-rate test RPS)) | pearson | 18.688 | [14.157, 23.682] | 0.0020 |
| helpsteer2 | CE (nats) | spearman | 3.421 | [2.849, 4.009] | 0.0020 |
| helpsteer2 | CE (nats) | pearson | 2.878 | [2.154, 3.570] | 0.0020 |
| helpsteer2 | TVD (100 x TVD) | spearman | 7.124 | [4.838, 9.445] | 0.0020 |
| helpsteer2 | TVD (100 x TVD) | pearson | 5.817 | [3.629, 8.198] | 0.0020 |
| summeval_consistency | RPS (RPS skill points (100 x regret / pool-half base-rate test RPS)) | spearman | 32.426 | [12.523, 55.817] | 0.0040 |
| summeval_consistency | RPS (RPS skill points (100 x regret / pool-half base-rate test RPS)) | pearson | 5.326 | [-1.957, 16.676] | 0.2478 |
| summeval_consistency | CE (nats) | spearman | 0.354 | [0.152, 0.580] | 0.0020 |
| summeval_consistency | CE (nats) | pearson | 0.075 | [-0.008, 0.190] | 0.0899 |
| summeval_consistency | TVD (100 x TVD) | spearman | 12.060 | [5.088, 19.372] | 0.0020 |
| summeval_consistency | TVD (100 x TVD) | pearson | 2.187 | [-0.341, 6.095] | 0.1918 |
| mtbench_human | RPS (RPS skill points (100 x regret / pool-half base-rate test RPS)) | spearman | 2.531 | [-2.345, 8.382] | 0.3257 |
| mtbench_human | RPS (RPS skill points (100 x regret / pool-half base-rate test RPS)) | pearson | 1.737 | [-1.982, 6.155] | 0.3636 |
| mtbench_human | CE (nats) | spearman | 0.649 | [0.291, 1.043] | 0.0020 |
| mtbench_human | CE (nats) | pearson | 0.595 | [0.297, 0.939] | 0.0020 |
| mtbench_human | TVD (100 x TVD) | spearman | -4.104 | [-6.701, -2.079] | 0.0020 |
| mtbench_human | TVD (100 x TVD) | pearson | -3.821 | [-6.332, -1.927] | 0.0020 |

## Raw metrics on the whole analysis split (RPS, CE, TVD, Spearman, Pearson)

### helpsteer2: 832 tasks, 416 source groups

| Judge | RPS | CE | TVD | Spearman | Pearson |
|---|---|---|---|---|---|
| meta-llama/Llama-3.1-8B-Instruct | 0.197 | 2.754 | 0.556 | 0.245 | 0.394 |
| google/gemma-3-12b-it | 0.234 | 6.640 | 0.639 | 0.300 | 0.421 |
| Qwen/Qwen2.5-7B-Instruct | 0.238 | 5.472 | 0.588 | 0.331 | 0.418 |
| Qwen/Qwen2.5-1.5B-Instruct | 0.272 | 4.680 | 0.561 | 0.153 | 0.191 |
| microsoft/Phi-3.5-mini-instruct | 0.274 | 6.485 | 0.607 | 0.171 | 0.184 |
| mistralai/Mistral-7B-Instruct-v0.3 | 0.256 | 5.520 | 0.585 | 0.166 | 0.258 |
| google/gemma-3-27b-it | 0.242 | 7.947 | 0.689 | 0.335 | 0.398 |
| reference: uniform | 0.219 | 1.609 | 0.584 | n/a | n/a |
| reference: pilot_pool_base_rate_in_sample | 0.175 | 1.431 | 0.506 | n/a | n/a |

Full-analysis dominance (descriptive, no revision of the verdict): NON-DOMINANT, top judge meta-llama/Llama-3.1-8B-Instruct, joint share 0.000.

### summeval_consistency: 1280 tasks, 80 source groups

| Judge | RPS | CE | TVD | Spearman | Pearson |
|---|---|---|---|---|---|
| meta-llama/Llama-3.1-8B-Instruct | 0.184 | 2.100 | 0.679 | 0.475 | 0.597 |
| google/gemma-3-12b-it | 0.058 | 1.435 | 0.141 | 0.503 | 0.730 |
| Qwen/Qwen2.5-7B-Instruct | 0.134 | 2.702 | 0.508 | 0.490 | 0.622 |
| Qwen/Qwen2.5-1.5B-Instruct | 0.266 | 2.644 | 0.785 | 0.285 | 0.303 |
| microsoft/Phi-3.5-mini-instruct | 0.072 | 1.397 | 0.168 | 0.387 | 0.547 |
| mistralai/Mistral-7B-Instruct-v0.3 | 0.075 | 1.295 | 0.172 | 0.357 | 0.556 |
| google/gemma-3-27b-it | 0.061 | 1.689 | 0.144 | 0.512 | 0.711 |
| reference: uniform | 0.283 | 1.609 | 0.765 | n/a | n/a |
| reference: pilot_pool_base_rate_in_sample | 0.078 | 0.577 | 0.234 | n/a | n/a |

Full-analysis dominance (descriptive, no revision of the verdict): NON-DOMINANT, top judge google/gemma-3-12b-it, joint share 0.172.

### mtbench_human: 1460 tasks, 64 source groups

| Judge | RPS | CE | TVD | Spearman | Pearson |
|---|---|---|---|---|---|
| meta-llama/Llama-3.1-8B-Instruct | 0.297 | 1.653 | 0.681 | 0.186 | 0.198 |
| google/gemma-3-12b-it | 0.251 | 2.302 | 0.377 | 0.576 | 0.547 |
| Qwen/Qwen2.5-7B-Instruct | 0.241 | 1.633 | 0.450 | 0.493 | 0.487 |
| Qwen/Qwen2.5-1.5B-Instruct | 0.293 | 1.299 | 0.606 | -0.084 | -0.087 |
| microsoft/Phi-3.5-mini-instruct | 0.450 | 5.018 | 0.582 | 0.387 | 0.162 |
| mistralai/Mistral-7B-Instruct-v0.3 | 0.314 | 2.073 | 0.513 | 0.302 | 0.282 |
| google/gemma-3-27b-it | 0.265 | 3.692 | 0.386 | 0.558 | 0.531 |
| reference: uniform | 0.242 | 1.099 | 0.595 | n/a | n/a |
| reference: pilot_pool_base_rate_in_sample | 0.239 | 1.063 | 0.577 | n/a | n/a |

Full-analysis dominance (descriptive, no revision of the verdict): NON-DOMINANT, top judge google/gemma-3-12b-it, joint share 0.139.

## Verdict (one Holm family of six)

| Set | Comparator | Holm-adjusted p |
|---|---|---|
| helpsteer2 | pearson | 0.0120 |
| helpsteer2 | spearman | 0.0120 |
| mtbench_human | pearson | 0.7433 |
| mtbench_human | spearman | 0.7433 |
| summeval_consistency | pearson | 0.7433 |
| summeval_consistency | spearman | 0.0160 |

**Headline: INCONCLUSIVE.** Per comparator (descriptive): {'spearman': 'INCONCLUSIVE', 'pearson': 'INCONCLUSIVE'}. Pilot gate: pilot decision PILOT_PASSED_non_dominant_on_all_three_sets (mode real-pilot).
