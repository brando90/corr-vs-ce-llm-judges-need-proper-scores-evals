# Exp 99 pilot results (real-pilot)

Data: PILOT split only. Lower is better for ranked probability score (RPS), cross-entropy (CE, nats) and total variation distance (TVD); higher is better for Spearman and Pearson (judge expected label vs human mean label). Intervals: percentile 95% group bootstrap, 2,000 draws, resampling unit = source group. Base-rate rows are in-sample for the pilot pool.

## arena (pooled thirds; this gate decides): 1200 tasks, 1200 source groups, 1200 votes

| Judge | RPS [95% CI] | CE [95% CI] | TVD [95% CI] | Spearman | Pearson | RPS skill vs base rate (points) | median label-token mass |
|---|---|---|---|---|---|---|---|
| meta-llama/Llama-3.1-8B-Instruct | 0.285 [0.275, 0.295] | 1.669 [1.607, 1.725] | 0.690 [0.673, 0.705] | 0.154 | 0.150 | -23.5 | nan |
| google/gemma-3-12b-it | 0.363 [0.341, 0.384] | 3.275 [3.087, 3.469] | 0.535 [0.509, 0.561] | 0.271 | 0.254 | -57.0 | nan |
| Qwen/Qwen2.5-7B-Instruct | 0.314 [0.298, 0.330] | 2.153 [2.022, 2.290] | 0.624 [0.604, 0.644] | 0.153 | 0.148 | -35.9 | nan |
| Qwen/Qwen2.5-1.5B-Instruct | 0.286 [0.275, 0.297] | 1.340 [1.297, 1.385] | 0.657 [0.645, 0.669] | -0.030 | -0.025 | -23.9 | nan |
| microsoft/Phi-3.5-mini-instruct | 0.430 [0.408, 0.451] | 5.713 [5.406, 6.015] | 0.622 [0.596, 0.647] | 0.173 | 0.142 | -86.0 | nan |
| mistralai/Mistral-7B-Instruct-v0.3 | 0.315 [0.299, 0.332] | 2.246 [2.097, 2.402] | 0.581 [0.560, 0.603] | 0.202 | 0.193 | -36.5 | nan |
| google/gemma-3-27b-it | 0.367 [0.346, 0.389] | 5.492 [5.188, 5.814] | 0.556 [0.529, 0.583] | 0.261 | 0.236 | -58.9 | nan |
| reference: uniform | 0.232 | 1.099 | 0.667 | n/a | n/a | n/a | n/a |
| reference: pilot_pool_base_rate_in_sample | 0.231 | 1.091 | 0.661 | n/a | n/a | n/a | n/a |

Dominance gate: **NON-DOMINANT**; top joint-best judge meta-llama/Llama-3.1-8B-Instruct with joint share 0.000 (threshold 0.9, 2000 draws). Joint share = fraction of group-bootstrap draws in which that judge is best on RPS, Spearman and Pearson at once.

## arena_s1: 400 tasks, 400 source groups, 400 votes

| Judge | RPS [95% CI] | CE [95% CI] | TVD [95% CI] | Spearman | Pearson | RPS skill vs base rate (points) | median label-token mass |
|---|---|---|---|---|---|---|---|
| meta-llama/Llama-3.1-8B-Instruct | 0.288 [0.271, 0.305] | 1.676 [1.575, 1.775] | 0.695 [0.668, 0.722] | 0.119 | 0.115 | -24.0 | 1.00 |
| google/gemma-3-12b-it | 0.395 [0.357, 0.435] | 3.472 [3.136, 3.833] | 0.555 [0.510, 0.603] | 0.211 | 0.180 | -70.0 | 1.00 |
| Qwen/Qwen2.5-7B-Instruct | 0.320 [0.293, 0.347] | 2.229 [2.009, 2.460] | 0.639 [0.605, 0.672] | 0.181 | 0.179 | -37.6 | 1.00 |
| Qwen/Qwen2.5-1.5B-Instruct | 0.291 [0.270, 0.311] | 1.354 [1.266, 1.438] | 0.655 [0.631, 0.676] | -0.041 | -0.042 | -25.2 | 1.00 |
| microsoft/Phi-3.5-mini-instruct | 0.422 [0.383, 0.459] | 5.608 [5.051, 6.153] | 0.613 [0.566, 0.655] | 0.132 | 0.140 | -81.4 | 1.00 |
| mistralai/Mistral-7B-Instruct-v0.3 | 0.322 [0.292, 0.353] | 2.241 [1.969, 2.517] | 0.582 [0.545, 0.620] | 0.172 | 0.165 | -38.4 | 1.00 |
| google/gemma-3-27b-it | 0.379 [0.344, 0.416] | 5.681 [5.138, 6.220] | 0.564 [0.517, 0.611] | 0.243 | 0.199 | -63.3 | 1.00 |
| reference: uniform | 0.234 | 1.099 | 0.667 | n/a | n/a | n/a | n/a |
| reference: pilot_pool_base_rate_in_sample | 0.232 | 1.088 | 0.660 | n/a | n/a | n/a | n/a |

Dominance gate: **NON-DOMINANT**; top joint-best judge mistralai/Mistral-7B-Instruct-v0.3 with joint share 0.008 (threshold 0.9, 2000 draws). Joint share = fraction of group-bootstrap draws in which that judge is best on RPS, Spearman and Pearson at once.

## arena_s2: 400 tasks, 400 source groups, 400 votes

| Judge | RPS [95% CI] | CE [95% CI] | TVD [95% CI] | Spearman | Pearson | RPS skill vs base rate (points) | median label-token mass |
|---|---|---|---|---|---|---|---|
| meta-llama/Llama-3.1-8B-Instruct | 0.281 [0.262, 0.298] | 1.644 [1.540, 1.744] | 0.684 [0.655, 0.712] | 0.178 | 0.158 | -22.1 | 1.00 |
| google/gemma-3-12b-it | 0.370 [0.331, 0.408] | 3.388 [3.039, 3.735] | 0.548 [0.501, 0.592] | 0.254 | 0.236 | -61.0 | 1.00 |
| Qwen/Qwen2.5-7B-Instruct | 0.317 [0.288, 0.346] | 2.166 [1.931, 2.411] | 0.621 [0.586, 0.656] | 0.139 | 0.125 | -38.0 | 1.00 |
| Qwen/Qwen2.5-1.5B-Instruct | 0.283 [0.264, 0.302] | 1.349 [1.268, 1.431] | 0.660 [0.638, 0.682] | -0.028 | -0.028 | -23.2 | 1.00 |
| microsoft/Phi-3.5-mini-instruct | 0.409 [0.371, 0.448] | 5.373 [4.827, 5.937] | 0.597 [0.552, 0.642] | 0.228 | 0.201 | -78.2 | 1.00 |
| mistralai/Mistral-7B-Instruct-v0.3 | 0.308 [0.279, 0.340] | 2.215 [1.952, 2.480] | 0.575 [0.537, 0.613] | 0.221 | 0.215 | -34.1 | 1.00 |
| google/gemma-3-27b-it | 0.379 [0.340, 0.416] | 5.766 [5.203, 6.301] | 0.565 [0.516, 0.611] | 0.233 | 0.213 | -65.1 | 1.00 |
| reference: uniform | 0.230 | 1.099 | 0.667 | n/a | n/a | n/a | n/a |
| reference: pilot_pool_base_rate_in_sample | 0.230 | 1.093 | 0.663 | n/a | n/a | n/a | n/a |

Dominance gate: **NON-DOMINANT**; top joint-best judge mistralai/Mistral-7B-Instruct-v0.3 with joint share 0.013 (threshold 0.9, 2000 draws). Joint share = fraction of group-bootstrap draws in which that judge is best on RPS, Spearman and Pearson at once.

## arena_s3: 400 tasks, 400 source groups, 400 votes

| Judge | RPS [95% CI] | CE [95% CI] | TVD [95% CI] | Spearman | Pearson | RPS skill vs base rate (points) | median label-token mass |
|---|---|---|---|---|---|---|---|
| meta-llama/Llama-3.1-8B-Instruct | 0.287 [0.269, 0.304] | 1.687 [1.585, 1.790] | 0.690 [0.660, 0.718] | 0.163 | 0.171 | -24.7 | 1.00 |
| google/gemma-3-12b-it | 0.323 [0.287, 0.359] | 2.964 [2.623, 3.314] | 0.502 [0.455, 0.549] | 0.346 | 0.347 | -40.4 | 1.00 |
| Qwen/Qwen2.5-7B-Instruct | 0.305 [0.279, 0.332] | 2.065 [1.841, 2.303] | 0.613 [0.578, 0.648] | 0.136 | 0.141 | -32.5 | 1.00 |
| Qwen/Qwen2.5-1.5B-Instruct | 0.285 [0.268, 0.303] | 1.316 [1.242, 1.391] | 0.656 [0.636, 0.676] | -0.026 | -0.008 | -23.6 | 1.00 |
| microsoft/Phi-3.5-mini-instruct | 0.458 [0.418, 0.496] | 6.159 [5.583, 6.741] | 0.658 [0.613, 0.700] | 0.158 | 0.085 | -99.0 | 1.00 |
| mistralai/Mistral-7B-Instruct-v0.3 | 0.316 [0.289, 0.344] | 2.281 [2.047, 2.552] | 0.587 [0.551, 0.626] | 0.214 | 0.197 | -37.3 | 1.00 |
| google/gemma-3-27b-it | 0.343 [0.307, 0.378] | 5.028 [4.498, 5.590] | 0.538 [0.490, 0.587] | 0.308 | 0.295 | -49.0 | 1.00 |
| reference: uniform | 0.232 | 1.099 | 0.667 | n/a | n/a | n/a | n/a |
| reference: pilot_pool_base_rate_in_sample | 0.230 | 1.088 | 0.660 | n/a | n/a | n/a | n/a |

Dominance gate: **NON-DOMINANT**; top joint-best judge google/gemma-3-12b-it with joint share 0.018 (threshold 0.9, 2000 draws). Joint share = fraction of group-bootstrap draws in which that judge is best on RPS, Spearman and Pearson at once.

**Decision:** PILOT_PASSED_non_dominant_pooled. primary may proceed under the registered go; the confirmatory scores stay unopened until then
