# Exp 99 primary results (secondary-no-both-bad)

Design: ONE pooled confirmatory set (`arena`, the three random thirds together), n = 100 labeled tasks (one human vote each), 1000 source-group bootstrap replicates x 50 group-disjoint splits, seed 20261399. Selector difference = correlation-selector regret minus RPS-selector regret, positive favors RPS selection. Intervals: percentile 95% over replicate means.

## Selector regret differences (RPS first, then CE, TVD)

| Set | Target (unit) | Comparator | Mean | 95% interval | p (two-sided) |
|---|---|---|---|---|---|
| arena | RPS (RPS skill points (100 x regret / pool-half base-rate test RPS)) | spearman | 28.086 | [22.224, 34.040] | 0.0020 |
| arena | RPS (RPS skill points (100 x regret / pool-half base-rate test RPS)) | pearson | 27.096 | [21.092, 33.003] | 0.0020 |
| arena | CE (nats) | spearman | 2.201 | [1.753, 2.663] | 0.0020 |
| arena | CE (nats) | pearson | 2.153 | [1.698, 2.619] | 0.0020 |
| arena | TVD (100 x TVD) | spearman | -9.281 | [-11.413, -7.020] | 0.0020 |
| arena | TVD (100 x TVD) | pearson | -7.713 | [-10.215, -5.134] | 0.0020 |
| arena_s1 (descriptive third) | RPS (RPS skill points (100 x regret / pool-half base-rate test RPS)) | spearman | 27.668 | [18.025, 37.537] | 0.0020 |
| arena_s1 (descriptive third) | RPS (RPS skill points (100 x regret / pool-half base-rate test RPS)) | pearson | 27.512 | [18.191, 36.745] | 0.0020 |
| arena_s1 (descriptive third) | CE (nats) | spearman | 2.171 | [1.660, 2.710] | 0.0020 |
| arena_s1 (descriptive third) | CE (nats) | pearson | 2.273 | [1.705, 2.862] | 0.0020 |
| arena_s1 (descriptive third) | TVD (100 x TVD) | spearman | -9.647 | [-12.681, -6.569] | 0.0020 |
| arena_s1 (descriptive third) | TVD (100 x TVD) | pearson | -7.939 | [-11.013, -4.567] | 0.0020 |
| arena_s2 (descriptive third) | RPS (RPS skill points (100 x regret / pool-half base-rate test RPS)) | spearman | 30.105 | [20.634, 39.237] | 0.0020 |
| arena_s2 (descriptive third) | RPS (RPS skill points (100 x regret / pool-half base-rate test RPS)) | pearson | 28.159 | [19.144, 36.964] | 0.0020 |
| arena_s2 (descriptive third) | CE (nats) | spearman | 2.221 | [1.680, 2.776] | 0.0020 |
| arena_s2 (descriptive third) | CE (nats) | pearson | 2.059 | [1.495, 2.647] | 0.0020 |
| arena_s2 (descriptive third) | TVD (100 x TVD) | spearman | -8.561 | [-11.440, -5.369] | 0.0020 |
| arena_s2 (descriptive third) | TVD (100 x TVD) | pearson | -7.523 | [-10.580, -4.319] | 0.0020 |
| arena_s3 (descriptive third) | RPS (RPS skill points (100 x regret / pool-half base-rate test RPS)) | spearman | 27.101 | [18.016, 36.525] | 0.0020 |
| arena_s3 (descriptive third) | RPS (RPS skill points (100 x regret / pool-half base-rate test RPS)) | pearson | 26.883 | [17.998, 36.434] | 0.0020 |
| arena_s3 (descriptive third) | CE (nats) | spearman | 2.262 | [1.675, 2.852] | 0.0020 |
| arena_s3 (descriptive third) | CE (nats) | pearson | 2.247 | [1.654, 2.838] | 0.0020 |
| arena_s3 (descriptive third) | TVD (100 x TVD) | spearman | -9.936 | [-12.772, -6.980] | 0.0020 |
| arena_s3 (descriptive third) | TVD (100 x TVD) | pearson | -7.831 | [-11.012, -4.573] | 0.0020 |

Pick share of each judge by selector (mean over replicates; judges in pinned order):

- rps: Llama-3.1-8B-Instruct 0.02, gemma-3-12b-it 0.02, Qwen2.5-7B-Instruct 0.05, Qwen2.5-1.5B-Instruct 0.78, Phi-3.5-mini-instruct 0.00, Mistral-7B-Instruct-v0.3 0.12, gemma-3-27b-it 0.01
- spearman: Llama-3.1-8B-Instruct 0.03, gemma-3-12b-it 0.47, Qwen2.5-7B-Instruct 0.04, Qwen2.5-1.5B-Instruct 0.01, Phi-3.5-mini-instruct 0.04, Mistral-7B-Instruct-v0.3 0.09, gemma-3-27b-it 0.32
- pearson: Llama-3.1-8B-Instruct 0.07, gemma-3-12b-it 0.37, Qwen2.5-7B-Instruct 0.06, Qwen2.5-1.5B-Instruct 0.01, Phi-3.5-mini-instruct 0.06, Mistral-7B-Instruct-v0.3 0.13, gemma-3-27b-it 0.31

## Raw metrics on the whole analysis split (RPS, CE, TVD, Spearman, Pearson)

### arena: 4260 tasks, 4260 source groups

| Judge | RPS | CE | TVD | Spearman | Pearson |
|---|---|---|---|---|---|
| meta-llama/Llama-3.1-8B-Instruct | 0.322 | 1.867 | 0.749 | 0.130 | 0.141 |
| google/gemma-3-12b-it | 0.368 | 2.948 | 0.491 | 0.268 | 0.234 |
| Qwen/Qwen2.5-7B-Instruct | 0.336 | 2.214 | 0.634 | 0.132 | 0.127 |
| Qwen/Qwen2.5-1.5B-Instruct | 0.287 | 1.217 | 0.628 | -0.020 | -0.021 |
| microsoft/Phi-3.5-mini-instruct | 0.438 | 5.690 | 0.585 | 0.123 | 0.108 |
| mistralai/Mistral-7B-Instruct-v0.3 | 0.324 | 2.016 | 0.556 | 0.180 | 0.175 |
| google/gemma-3-27b-it | 0.373 | 5.328 | 0.524 | 0.252 | 0.228 |
| reference: uniform | 0.249 | 1.099 | 0.667 | n/a | n/a |
| reference: pilot_pool_base_rate_in_sample | 0.243 | 1.033 | 0.628 | n/a | n/a |

Full-analysis dominance (descriptive, no revision of the verdict): NON-DOMINANT, top judge meta-llama/Llama-3.1-8B-Instruct, joint share 0.000.

### arena_s1: 1418 tasks, 1418 source groups

| Judge | RPS | CE | TVD | Spearman | Pearson |
|---|---|---|---|---|---|
| meta-llama/Llama-3.1-8B-Instruct | 0.322 | 1.869 | 0.748 | 0.130 | 0.137 |
| google/gemma-3-12b-it | 0.372 | 2.999 | 0.497 | 0.260 | 0.225 |
| Qwen/Qwen2.5-7B-Instruct | 0.343 | 2.293 | 0.642 | 0.113 | 0.107 |
| Qwen/Qwen2.5-1.5B-Instruct | 0.290 | 1.230 | 0.632 | -0.050 | -0.045 |
| microsoft/Phi-3.5-mini-instruct | 0.439 | 5.686 | 0.584 | 0.101 | 0.099 |
| mistralai/Mistral-7B-Instruct-v0.3 | 0.328 | 2.013 | 0.559 | 0.174 | 0.161 |
| google/gemma-3-27b-it | 0.374 | 5.363 | 0.520 | 0.241 | 0.222 |
| reference: uniform | 0.249 | 1.099 | 0.667 | n/a | n/a |
| reference: pilot_pool_base_rate_in_sample | 0.243 | 1.031 | 0.627 | n/a | n/a |

Full-analysis dominance (descriptive, no revision of the verdict): NON-DOMINANT, top judge meta-llama/Llama-3.1-8B-Instruct, joint share 0.000.

### arena_s2: 1441 tasks, 1441 source groups

| Judge | RPS | CE | TVD | Spearman | Pearson |
|---|---|---|---|---|---|
| meta-llama/Llama-3.1-8B-Instruct | 0.323 | 1.874 | 0.750 | 0.128 | 0.136 |
| google/gemma-3-12b-it | 0.367 | 2.942 | 0.490 | 0.260 | 0.235 |
| Qwen/Qwen2.5-7B-Instruct | 0.333 | 2.131 | 0.632 | 0.140 | 0.134 |
| Qwen/Qwen2.5-1.5B-Instruct | 0.284 | 1.205 | 0.624 | 0.012 | 0.006 |
| microsoft/Phi-3.5-mini-instruct | 0.445 | 5.769 | 0.591 | 0.130 | 0.083 |
| mistralai/Mistral-7B-Instruct-v0.3 | 0.323 | 2.025 | 0.555 | 0.178 | 0.182 |
| google/gemma-3-27b-it | 0.377 | 5.359 | 0.525 | 0.244 | 0.222 |
| reference: uniform | 0.249 | 1.099 | 0.667 | n/a | n/a |
| reference: pilot_pool_base_rate_in_sample | 0.243 | 1.033 | 0.628 | n/a | n/a |

Full-analysis dominance (descriptive, no revision of the verdict): NON-DOMINANT, top judge meta-llama/Llama-3.1-8B-Instruct, joint share 0.000.

### arena_s3: 1401 tasks, 1401 source groups

| Judge | RPS | CE | TVD | Spearman | Pearson |
|---|---|---|---|---|---|
| meta-llama/Llama-3.1-8B-Instruct | 0.321 | 1.859 | 0.747 | 0.133 | 0.150 |
| google/gemma-3-12b-it | 0.364 | 2.903 | 0.486 | 0.285 | 0.242 |
| Qwen/Qwen2.5-7B-Instruct | 0.331 | 2.218 | 0.628 | 0.143 | 0.141 |
| Qwen/Qwen2.5-1.5B-Instruct | 0.286 | 1.218 | 0.628 | -0.021 | -0.024 |
| microsoft/Phi-3.5-mini-instruct | 0.431 | 5.614 | 0.580 | 0.138 | 0.142 |
| mistralai/Mistral-7B-Instruct-v0.3 | 0.322 | 2.010 | 0.554 | 0.187 | 0.182 |
| google/gemma-3-27b-it | 0.368 | 5.260 | 0.526 | 0.273 | 0.240 |
| reference: uniform | 0.249 | 1.099 | 0.667 | n/a | n/a |
| reference: pilot_pool_base_rate_in_sample | 0.242 | 1.035 | 0.629 | n/a | n/a |

Full-analysis dominance (descriptive, no revision of the verdict): NON-DOMINANT, top judge meta-llama/Llama-3.1-8B-Instruct, joint share 0.000.

## Verdict (one Holm family of two)

| Set | Comparator | Holm-adjusted p |
|---|---|---|
| arena | pearson | 0.0040 |
| arena | spearman | 0.0040 |

Secondary (CE regret, its own Holm family of two; descriptive, cannot rescue the primary): arena|pearson mean 2.153, Holm p 0.0040; arena|spearman mean 2.201, Holm p 0.0040

Secondary (TVD regret, its own Holm family of two; descriptive, cannot rescue the primary): arena|pearson mean -7.713, Holm p 0.0040; arena|spearman mean -9.281, Holm p 0.0040

Base-rate qualifier: all judges at or below the in-sample base rate: True. Human share left/tie/right: [0.414, 0.172, 0.414].

**Headline: CONFIRMED.** Per comparator (descriptive): {'spearman': 'CONFIRMED', 'pearson': 'CONFIRMED'}. Pilot gate: pilot decision PILOT_PASSED_non_dominant_pooled (mode real-pilot); failed binding checks: none.
