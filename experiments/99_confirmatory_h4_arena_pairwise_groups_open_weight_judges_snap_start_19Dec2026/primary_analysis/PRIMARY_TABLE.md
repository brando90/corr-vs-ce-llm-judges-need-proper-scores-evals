# Exp 99 primary results (real-primary)

Design: ONE pooled confirmatory set (`arena`, the three random thirds together), n = 100 labeled tasks (one human vote each), 1000 source-group bootstrap replicates x 50 group-disjoint splits, seed 20261399. Selector difference = correlation-selector regret minus RPS-selector regret, positive favors RPS selection. Intervals: percentile 95% over replicate means.

## Selector regret differences (RPS first, then CE, TVD)

| Set | Target (unit) | Comparator | Mean | 95% interval | p (two-sided) |
|---|---|---|---|---|---|
| arena | RPS (RPS skill points (100 x regret / pool-half base-rate test RPS)) | spearman | 34.665 | [29.028, 40.821] | 0.0020 |
| arena | RPS (RPS skill points (100 x regret / pool-half base-rate test RPS)) | pearson | 32.816 | [26.841, 39.155] | 0.0020 |
| arena | CE (nats) | spearman | 2.474 | [2.036, 2.943] | 0.0020 |
| arena | CE (nats) | pearson | 2.387 | [1.937, 2.860] | 0.0020 |
| arena | TVD (100 x TVD) | spearman | -9.163 | [-10.912, -7.391] | 0.0020 |
| arena | TVD (100 x TVD) | pearson | -8.140 | [-10.051, -6.260] | 0.0020 |
| arena_s1 (descriptive third) | RPS (RPS skill points (100 x regret / pool-half base-rate test RPS)) | spearman | 34.791 | [26.620, 43.522] | 0.0020 |
| arena_s1 (descriptive third) | RPS (RPS skill points (100 x regret / pool-half base-rate test RPS)) | pearson | 33.457 | [25.164, 41.900] | 0.0020 |
| arena_s1 (descriptive third) | CE (nats) | spearman | 2.445 | [1.916, 2.990] | 0.0020 |
| arena_s1 (descriptive third) | CE (nats) | pearson | 2.467 | [1.877, 3.027] | 0.0020 |
| arena_s1 (descriptive third) | TVD (100 x TVD) | spearman | -9.675 | [-12.257, -7.176] | 0.0020 |
| arena_s1 (descriptive third) | TVD (100 x TVD) | pearson | -8.606 | [-11.243, -6.020] | 0.0020 |
| arena_s2 (descriptive third) | RPS (RPS skill points (100 x regret / pool-half base-rate test RPS)) | spearman | 34.838 | [27.028, 43.442] | 0.0020 |
| arena_s2 (descriptive third) | RPS (RPS skill points (100 x regret / pool-half base-rate test RPS)) | pearson | 32.276 | [24.226, 41.291] | 0.0020 |
| arena_s2 (descriptive third) | CE (nats) | spearman | 2.444 | [1.951, 2.985] | 0.0020 |
| arena_s2 (descriptive third) | CE (nats) | pearson | 2.254 | [1.743, 2.832] | 0.0020 |
| arena_s2 (descriptive third) | TVD (100 x TVD) | spearman | -8.485 | [-11.047, -5.928] | 0.0020 |
| arena_s2 (descriptive third) | TVD (100 x TVD) | pearson | -7.737 | [-10.467, -5.181] | 0.0020 |
| arena_s3 (descriptive third) | RPS (RPS skill points (100 x regret / pool-half base-rate test RPS)) | spearman | 35.492 | [27.201, 44.216] | 0.0020 |
| arena_s3 (descriptive third) | RPS (RPS skill points (100 x regret / pool-half base-rate test RPS)) | pearson | 33.847 | [25.612, 42.551] | 0.0020 |
| arena_s3 (descriptive third) | CE (nats) | spearman | 2.604 | [2.044, 3.166] | 0.0020 |
| arena_s3 (descriptive third) | CE (nats) | pearson | 2.513 | [1.917, 3.123] | 0.0020 |
| arena_s3 (descriptive third) | TVD (100 x TVD) | spearman | -9.496 | [-12.103, -7.195] | 0.0020 |
| arena_s3 (descriptive third) | TVD (100 x TVD) | pearson | -8.202 | [-10.891, -5.810] | 0.0020 |

Pick share of each judge by selector (mean over replicates; judges in pinned order):

- rps: Llama-3.1-8B-Instruct 0.28, gemma-3-12b-it 0.00, Qwen2.5-7B-Instruct 0.04, Qwen2.5-1.5B-Instruct 0.61, Phi-3.5-mini-instruct 0.00, Mistral-7B-Instruct-v0.3 0.06, gemma-3-27b-it 0.00
- spearman: Llama-3.1-8B-Instruct 0.04, gemma-3-12b-it 0.46, Qwen2.5-7B-Instruct 0.04, Qwen2.5-1.5B-Instruct 0.01, Phi-3.5-mini-instruct 0.04, Mistral-7B-Instruct-v0.3 0.10, gemma-3-27b-it 0.31
- pearson: Llama-3.1-8B-Instruct 0.07, gemma-3-12b-it 0.36, Qwen2.5-7B-Instruct 0.06, Qwen2.5-1.5B-Instruct 0.01, Phi-3.5-mini-instruct 0.07, Mistral-7B-Instruct-v0.3 0.14, gemma-3-27b-it 0.30

## Raw metrics on the whole analysis split (RPS, CE, TVD, Spearman, Pearson)

### arena: 4800 tasks, 4800 source groups

| Judge | RPS | CE | TVD | Spearman | Pearson |
|---|---|---|---|---|---|
| meta-llama/Llama-3.1-8B-Instruct | 0.289 | 1.698 | 0.697 | 0.123 | 0.133 |
| google/gemma-3-12b-it | 0.378 | 3.454 | 0.545 | 0.253 | 0.221 |
| Qwen/Qwen2.5-7B-Instruct | 0.327 | 2.264 | 0.642 | 0.123 | 0.118 |
| Qwen/Qwen2.5-1.5B-Instruct | 0.280 | 1.305 | 0.653 | -0.018 | -0.019 |
| microsoft/Phi-3.5-mini-instruct | 0.438 | 5.836 | 0.622 | 0.116 | 0.101 |
| mistralai/Mistral-7B-Instruct-v0.3 | 0.325 | 2.322 | 0.592 | 0.169 | 0.164 |
| google/gemma-3-27b-it | 0.378 | 5.757 | 0.560 | 0.237 | 0.214 |
| reference: uniform | 0.234 | 1.099 | 0.667 | n/a | n/a |
| reference: pilot_pool_base_rate_in_sample | 0.232 | 1.088 | 0.660 | n/a | n/a |

Full-analysis dominance (descriptive, no revision of the verdict): NON-DOMINANT, top judge meta-llama/Llama-3.1-8B-Instruct, joint share 0.000.

### arena_s1: 1600 tasks, 1600 source groups

| Judge | RPS | CE | TVD | Spearman | Pearson |
|---|---|---|---|---|---|
| meta-llama/Llama-3.1-8B-Instruct | 0.288 | 1.697 | 0.696 | 0.122 | 0.130 |
| google/gemma-3-12b-it | 0.382 | 3.510 | 0.551 | 0.245 | 0.212 |
| Qwen/Qwen2.5-7B-Instruct | 0.333 | 2.340 | 0.647 | 0.105 | 0.099 |
| Qwen/Qwen2.5-1.5B-Instruct | 0.283 | 1.314 | 0.656 | -0.047 | -0.043 |
| microsoft/Phi-3.5-mini-instruct | 0.438 | 5.826 | 0.621 | 0.095 | 0.091 |
| mistralai/Mistral-7B-Instruct-v0.3 | 0.329 | 2.309 | 0.594 | 0.163 | 0.150 |
| google/gemma-3-27b-it | 0.377 | 5.754 | 0.555 | 0.227 | 0.208 |
| reference: uniform | 0.234 | 1.099 | 0.667 | n/a | n/a |
| reference: pilot_pool_base_rate_in_sample | 0.233 | 1.087 | 0.659 | n/a | n/a |

Full-analysis dominance (descriptive, no revision of the verdict): NON-DOMINANT, top judge meta-llama/Llama-3.1-8B-Instruct, joint share 0.000.

### arena_s2: 1600 tasks, 1600 source groups

| Judge | RPS | CE | TVD | Spearman | Pearson |
|---|---|---|---|---|---|
| meta-llama/Llama-3.1-8B-Instruct | 0.294 | 1.725 | 0.706 | 0.123 | 0.129 |
| google/gemma-3-12b-it | 0.376 | 3.371 | 0.537 | 0.247 | 0.223 |
| Qwen/Qwen2.5-7B-Instruct | 0.327 | 2.175 | 0.641 | 0.131 | 0.125 |
| Qwen/Qwen2.5-1.5B-Instruct | 0.278 | 1.280 | 0.646 | 0.011 | 0.006 |
| microsoft/Phi-3.5-mini-instruct | 0.445 | 5.914 | 0.626 | 0.124 | 0.080 |
| mistralai/Mistral-7B-Instruct-v0.3 | 0.323 | 2.295 | 0.587 | 0.169 | 0.173 |
| google/gemma-3-27b-it | 0.380 | 5.700 | 0.555 | 0.232 | 0.210 |
| reference: uniform | 0.235 | 1.099 | 0.667 | n/a | n/a |
| reference: pilot_pool_base_rate_in_sample | 0.234 | 1.084 | 0.657 | n/a | n/a |

Full-analysis dominance (descriptive, no revision of the verdict): NON-DOMINANT, top judge meta-llama/Llama-3.1-8B-Instruct, joint share 0.000.

### arena_s3: 1600 tasks, 1600 source groups

| Judge | RPS | CE | TVD | Spearman | Pearson |
|---|---|---|---|---|---|
| meta-llama/Llama-3.1-8B-Instruct | 0.285 | 1.672 | 0.690 | 0.124 | 0.139 |
| google/gemma-3-12b-it | 0.376 | 3.479 | 0.547 | 0.266 | 0.227 |
| Qwen/Qwen2.5-7B-Instruct | 0.322 | 2.277 | 0.637 | 0.132 | 0.130 |
| Qwen/Qwen2.5-1.5B-Instruct | 0.279 | 1.323 | 0.657 | -0.019 | -0.022 |
| microsoft/Phi-3.5-mini-instruct | 0.431 | 5.768 | 0.620 | 0.129 | 0.132 |
| mistralai/Mistral-7B-Instruct-v0.3 | 0.324 | 2.361 | 0.595 | 0.175 | 0.170 |
| google/gemma-3-27b-it | 0.375 | 5.818 | 0.569 | 0.254 | 0.223 |
| reference: uniform | 0.232 | 1.099 | 0.667 | n/a | n/a |
| reference: pilot_pool_base_rate_in_sample | 0.231 | 1.091 | 0.662 | n/a | n/a |

Full-analysis dominance (descriptive, no revision of the verdict): NON-DOMINANT, top judge meta-llama/Llama-3.1-8B-Instruct, joint share 0.000.

## Verdict (one Holm family of two)

| Set | Comparator | Holm-adjusted p |
|---|---|---|
| arena | pearson | 0.0040 |
| arena | spearman | 0.0040 |

Secondary (CE regret, its own Holm family of two; descriptive, cannot rescue the primary): arena|pearson mean 2.387, Holm p 0.0040; arena|spearman mean 2.474, Holm p 0.0040

Secondary (TVD regret, its own Holm family of two; descriptive, cannot rescue the primary): arena|pearson mean -8.140, Holm p 0.0040; arena|spearman mean -9.163, Holm p 0.0040

Base-rate qualifier: all judges at or below the in-sample base rate: True. Human share left/tie/right: [0.367, 0.265, 0.367].

**Headline: CONFIRMED.** Per comparator (descriptive): {'spearman': 'CONFIRMED', 'pearson': 'CONFIRMED'}. Pilot gate: pilot decision PILOT_PASSED_non_dominant_pooled (mode real-pilot); failed binding checks: none.
