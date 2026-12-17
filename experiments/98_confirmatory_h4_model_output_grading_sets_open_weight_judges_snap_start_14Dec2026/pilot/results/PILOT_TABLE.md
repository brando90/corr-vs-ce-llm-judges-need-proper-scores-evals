# Exp 98 pilot results (real-pilot)

Data: PILOT split only. Lower is better for ranked probability score (RPS), cross-entropy (CE, nats) and total variation distance (TVD); higher is better for Spearman and Pearson (judge expected label vs human mean label). Intervals: percentile 95% group bootstrap, 2,000 draws, resampling unit = source group. Base-rate rows are in-sample for the pilot pool.

## helpsteer2: 206 tasks, 103 source groups, 710 votes

| Judge | RPS [95% CI] | CE [95% CI] | TVD [95% CI] | Spearman | Pearson | RPS skill vs base rate (points) | median label-token mass |
|---|---|---|---|---|---|---|---|
| meta-llama/Llama-3.1-8B-Instruct | 0.184 [0.160, 0.211] | 2.680 [2.316, 3.090] | 0.533 [0.493, 0.574] | 0.321 | 0.388 | -11.8 | 1.00 |
| google/gemma-3-12b-it | 0.208 [0.187, 0.231] | 6.353 [5.816, 6.905] | 0.626 [0.583, 0.668] | 0.343 | 0.524 | -26.5 | 1.00 |
| Qwen/Qwen2.5-7B-Instruct | 0.217 [0.189, 0.247] | 5.071 [4.535, 5.614] | 0.540 [0.491, 0.590] | 0.444 | 0.511 | -31.7 | 1.00 |
| Qwen/Qwen2.5-1.5B-Instruct | 0.255 [0.225, 0.290] | 4.526 [4.036, 5.041] | 0.554 [0.513, 0.599] | 0.233 | 0.331 | -54.8 | 1.00 |
| microsoft/Phi-3.5-mini-instruct | 0.254 [0.224, 0.286] | 6.165 [5.620, 6.701] | 0.578 [0.536, 0.618] | 0.304 | 0.294 | -53.8 | 1.00 |
| mistralai/Mistral-7B-Instruct-v0.3 | 0.244 [0.212, 0.281] | 5.478 [4.914, 6.093] | 0.564 [0.521, 0.607] | 0.174 | 0.272 | -48.0 | 1.00 |
| google/gemma-3-27b-it | 0.211 [0.190, 0.232] | 7.632 [7.021, 8.195] | 0.659 [0.614, 0.701] | 0.400 | 0.565 | -27.8 | 1.00 |
| reference: uniform | 0.215 | 1.609 | 0.582 | n/a | n/a | n/a | n/a |
| reference: pilot_pool_base_rate_in_sample | 0.165 | 1.412 | 0.490 | n/a | n/a | n/a | n/a |

Dominance gate: **NON-DOMINANT**; top joint-best judge google/gemma-3-27b-it with joint share 0.011 (threshold 0.9, 2000 draws). Joint share = fraction of group-bootstrap draws in which that judge is best on RPS, Spearman and Pearson at once.

## summeval_consistency: 320 tasks, 20 source groups, 960 votes

| Judge | RPS [95% CI] | CE [95% CI] | TVD [95% CI] | Spearman | Pearson | RPS skill vs base rate (points) | median label-token mass |
|---|---|---|---|---|---|---|---|
| meta-llama/Llama-3.1-8B-Instruct | 0.205 [0.174, 0.236] | 2.321 [1.986, 2.651] | 0.712 [0.652, 0.769] | 0.458 | 0.532 | -205.7 | 1.00 |
| google/gemma-3-12b-it | 0.046 [0.034, 0.058] | 1.205 [0.919, 1.511] | 0.133 [0.105, 0.162] | 0.512 | 0.805 | 31.9 | 1.00 |
| Qwen/Qwen2.5-7B-Instruct | 0.128 [0.098, 0.159] | 2.621 [1.982, 3.308] | 0.484 [0.386, 0.582] | 0.503 | 0.604 | -90.2 | 1.00 |
| Qwen/Qwen2.5-1.5B-Instruct | 0.255 [0.218, 0.290] | 2.519 [2.138, 2.914] | 0.761 [0.702, 0.814] | 0.309 | 0.282 | -279.7 | 1.00 |
| microsoft/Phi-3.5-mini-instruct | 0.058 [0.044, 0.072] | 1.169 [0.862, 1.513] | 0.169 [0.119, 0.225] | 0.410 | 0.641 | 12.9 | 1.00 |
| mistralai/Mistral-7B-Instruct-v0.3 | 0.083 [0.050, 0.125] | 1.434 [0.952, 2.006] | 0.200 [0.124, 0.288] | 0.354 | 0.530 | -24.0 | 1.00 |
| google/gemma-3-27b-it | 0.044 [0.033, 0.054] | 1.405 [1.093, 1.718] | 0.122 [0.095, 0.149] | 0.518 | 0.816 | 35.0 | 1.00 |
| reference: uniform | 0.282 | 1.609 | 0.767 | n/a | n/a | n/a | n/a |
| reference: pilot_pool_base_rate_in_sample | 0.067 | 0.538 | 0.215 | n/a | n/a | n/a | n/a |

Dominance gate: **NON-DOMINANT**; top joint-best judge google/gemma-3-27b-it with joint share 0.317 (threshold 0.9, 2000 draws). Joint share = fraction of group-bootstrap draws in which that judge is best on RPS, Spearman and Pearson at once.

## mtbench_human: 354 tasks, 16 source groups, 670 votes

| Judge | RPS [95% CI] | CE [95% CI] | TVD [95% CI] | Spearman | Pearson | RPS skill vs base rate (points) | median label-token mass |
|---|---|---|---|---|---|---|---|
| meta-llama/Llama-3.1-8B-Instruct | 0.261 [0.221, 0.293] | 1.498 [1.277, 1.689] | 0.614 [0.549, 0.664] | 0.128 | 0.164 | -17.2 | 1.00 |
| google/gemma-3-12b-it | 0.274 [0.231, 0.326] | 2.725 [2.310, 3.237] | 0.444 [0.372, 0.539] | 0.556 | 0.524 | -23.1 | 1.00 |
| Qwen/Qwen2.5-7B-Instruct | 0.267 [0.224, 0.308] | 1.985 [1.641, 2.406] | 0.506 [0.429, 0.588] | 0.420 | 0.410 | -19.8 | 1.00 |
| Qwen/Qwen2.5-1.5B-Instruct | 0.282 [0.258, 0.306] | 1.378 [1.247, 1.516] | 0.610 [0.577, 0.647] | 0.047 | 0.037 | -26.7 | 1.00 |
| microsoft/Phi-3.5-mini-instruct | 0.455 [0.428, 0.482] | 5.475 [4.748, 6.264] | 0.652 [0.606, 0.708] | 0.325 | 0.198 | -104.3 | 1.00 |
| mistralai/Mistral-7B-Instruct-v0.3 | 0.287 [0.228, 0.347] | 1.910 [1.457, 2.420] | 0.525 [0.456, 0.596] | 0.295 | 0.326 | -28.8 | 1.00 |
| google/gemma-3-27b-it | 0.317 [0.267, 0.373] | 4.619 [3.877, 5.612] | 0.499 [0.422, 0.595] | 0.474 | 0.419 | -42.4 | 1.00 |
| reference: uniform | 0.223 | 1.099 | 0.583 | n/a | n/a | n/a | n/a |
| reference: pilot_pool_base_rate_in_sample | 0.223 | 1.097 | 0.583 | n/a | n/a | n/a | n/a |

Dominance gate: **NON-DOMINANT**; top joint-best judge google/gemma-3-12b-it with joint share 0.191 (threshold 0.9, 2000 draws). Joint share = fraction of group-bootstrap draws in which that judge is best on RPS, Spearman and Pearson at once.

**Decision:** PILOT_PASSED_non_dominant_on_all_three_sets. primary may proceed only on Brando's go; the confirmatory scores stay unopened until then
