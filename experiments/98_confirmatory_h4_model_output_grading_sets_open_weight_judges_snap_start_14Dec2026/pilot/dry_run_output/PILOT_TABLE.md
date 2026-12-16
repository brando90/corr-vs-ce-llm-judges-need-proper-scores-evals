# Exp 98 pilot results (dry-run-synthetic-stub)

Data: PILOT split only. Lower is better for ranked probability score (RPS), cross-entropy (CE, nats) and total variation distance (TVD); higher is better for Spearman and Pearson (judge expected label vs human mean label). Intervals: percentile 95% group bootstrap, 2,000 draws, resampling unit = source group. Base-rate rows are in-sample for the pilot pool.

## helpsteer2: 7 tasks, 3 source groups, 29 votes

| Judge | RPS [95% CI] | CE [95% CI] | TVD [95% CI] | Spearman | Pearson | RPS skill vs base rate (points) | median label-token mass |
|---|---|---|---|---|---|---|---|
| fake-judge-1 | 0.045 [0.001, 0.084] | 0.556 [0.057, 0.949] | 0.159 [0.055, 0.203] | 0.927 | 0.996 | 63.5 | 0.90 |
| fake-judge-2 | 0.096 [0.081, 0.109] | 0.915 [0.688, 0.999] | 0.434 [0.362, 0.497] | 0.519 | 0.993 | 21.7 | 0.86 |
| fake-judge-3 | 0.068 [0.000, 0.084] | 0.863 [0.038, 1.001] | 0.259 [0.038, 0.363] | 0.704 | 0.953 | 44.6 | 0.80 |
| fake-judge-4 | 0.053 [0.037, 0.066] | 0.623 [0.414, 0.720] | 0.259 [0.170, 0.339] | 0.556 | 0.968 | 56.4 | 0.90 |
| fake-judge-5 | 0.101 [0.083, 0.123] | 1.022 [0.841, 1.219] | 0.488 [0.449, 0.569] | 0.519 | 0.990 | 17.5 | 0.59 |
| fake-judge-6 | 0.040 [0.011, 0.070] | 0.709 [0.230, 1.254] | 0.136 [0.088, 0.206] | 0.593 | 0.991 | 67.1 | 0.95 |
| fake-judge-7 | 0.084 [0.065, 0.109] | 0.879 [0.827, 0.927] | 0.399 [0.306, 0.590] | 0.371 | 0.932 | 31.7 | 0.88 |
| reference: uniform | 0.256 | 1.609 | 0.686 | n/a | n/a | n/a | n/a |
| reference: pilot_pool_base_rate_in_sample | 0.122 | 0.956 | 0.429 | n/a | n/a | n/a | n/a |

Dominance gate: **NON-DOMINANT**; top joint-best judge fake-judge-1 with joint share 0.117 (threshold 0.9, 2000 draws). Joint share = fraction of group-bootstrap draws in which that judge is best on RPS, Spearman and Pearson at once.

## summeval_consistency: 7 tasks, 3 source groups, 29 votes

| Judge | RPS [95% CI] | CE [95% CI] | TVD [95% CI] | Spearman | Pearson | RPS skill vs base rate (points) | median label-token mass |
|---|---|---|---|---|---|---|---|
| fake-judge-1 | 0.108 [0.071, 0.206] | 1.427 [0.920, 2.422] | 0.407 [0.248, 0.812] | 0.893 | 0.995 | 23.2 | 0.90 |
| fake-judge-2 | 0.107 [0.100, 0.141] | 1.262 [1.175, 1.424] | 0.399 [0.368, 0.484] | 0.893 | 0.965 | 24.4 | 0.86 |
| fake-judge-3 | 0.130 [0.123, 0.152] | 1.546 [1.435, 1.946] | 0.465 [0.330, 0.554] | 0.750 | 0.993 | 7.8 | 0.80 |
| fake-judge-4 | 0.107 [0.095, 0.157] | 1.377 [1.264, 1.923] | 0.415 [0.314, 0.723] | 0.786 | 0.923 | 23.9 | 0.90 |
| fake-judge-5 | 0.147 [0.116, 0.187] | 1.506 [1.278, 1.762] | 0.489 [0.460, 0.565] | 0.643 | 0.977 | -4.3 | 0.59 |
| fake-judge-6 | 0.119 [0.079, 0.236] | 1.915 [1.357, 3.587] | 0.464 [0.311, 0.936] | 0.964 | 0.995 | 15.9 | 0.95 |
| fake-judge-7 | 0.092 [0.075, 0.139] | 1.153 [0.993, 1.434] | 0.337 [0.297, 0.549] | 0.750 | 0.980 | 35.1 | 0.88 |
| reference: uniform | 0.156 | 1.609 | 0.571 | n/a | n/a | n/a | n/a |
| reference: pilot_pool_base_rate_in_sample | 0.141 | 1.357 | 0.419 | n/a | n/a | n/a | n/a |

Dominance gate: **NON-DOMINANT**; top joint-best judge fake-judge-1 with joint share 0.000 (threshold 0.9, 2000 draws). Joint share = fraction of group-bootstrap draws in which that judge is best on RPS, Spearman and Pearson at once.

## mtbench_human: 6 tasks, 2 source groups, 24 votes

| Judge | RPS [95% CI] | CE [95% CI] | TVD [95% CI] | Spearman | Pearson | RPS skill vs base rate (points) | median label-token mass |
|---|---|---|---|---|---|---|---|
| fake-judge-1 | 0.182 [0.132, 0.233] | 1.210 [0.936, 1.484] | 0.364 [0.285, 0.444] | 0.486 | 0.791 | -3.2 | 0.90 |
| fake-judge-2 | 0.142 [0.111, 0.174] | 0.856 [0.712, 0.999] | 0.260 [0.206, 0.313] | 0.943 | 0.921 | 19.3 | 0.86 |
| fake-judge-3 | 0.284 [0.284, 0.285] | 1.585 [1.537, 1.632] | 0.514 [0.431, 0.597] | 0.543 | 0.738 | -61.0 | 0.80 |
| fake-judge-4 | 0.180 [0.152, 0.208] | 0.967 [0.807, 1.127] | 0.335 [0.289, 0.382] | 0.543 | 0.361 | -1.9 | 0.90 |
| fake-judge-5 | 0.153 [0.104, 0.203] | 0.920 [0.708, 1.131] | 0.264 [0.261, 0.267] | 0.943 | 0.905 | 13.2 | 0.59 |
| fake-judge-6 | 0.190 [0.115, 0.264] | 1.814 [0.690, 2.938] | 0.380 [0.232, 0.527] | 0.886 | 0.818 | -7.4 | 0.95 |
| fake-judge-7 | 0.186 [0.171, 0.200] | 0.989 [0.907, 1.070] | 0.343 [0.253, 0.433] | 0.600 | 0.452 | -5.3 | 0.88 |
| reference: uniform | 0.215 | 1.099 | 0.378 | n/a | n/a | n/a | n/a |
| reference: pilot_pool_base_rate_in_sample | 0.177 | 0.964 | 0.303 | n/a | n/a | n/a | n/a |

Dominance gate: **NON-DOMINANT**; top joint-best judge fake-judge-2 with joint share 0.251 (threshold 0.9, 2000 draws). Joint share = fraction of group-bootstrap draws in which that judge is best on RPS, Spearman and Pearson at once.

**Decision:** PILOT_PASSED_non_dominant_on_all_three_sets. primary may proceed only on Brando's go; the confirmatory scores stay unopened until then
