# Exp 98 primary results (selftest-synthetic-stub)

Design: n = 100 labeled tasks (one human vote each), 40 source-group bootstrap replicates x 10 group-disjoint splits per set, seed 20261299. Selector difference = correlation-selector regret minus RPS-selector regret, positive favors RPS selection. Intervals: percentile 95% over replicate means.

## Selector regret differences (RPS first, then CE, TVD)

| Set | Target (unit) | Comparator | Mean | 95% interval | p (two-sided) |
|---|---|---|---|---|---|
| helpsteer2 | RPS (RPS skill points (100 x regret / pool-half base-rate test RPS)) | spearman | 6.342 | [0.570, 14.365] | 0.0976 |
| helpsteer2 | RPS (RPS skill points (100 x regret / pool-half base-rate test RPS)) | pearson | 3.221 | [-0.342, 10.048] | 0.1463 |
| helpsteer2 | CE (nats) | spearman | 0.231 | [0.078, 0.476] | 0.0976 |
| helpsteer2 | CE (nats) | pearson | 0.312 | [0.098, 0.550] | 0.0488 |
| helpsteer2 | TVD (100 x TVD) | spearman | 4.051 | [0.345, 10.256] | 0.0976 |
| helpsteer2 | TVD (100 x TVD) | pearson | 0.984 | [-2.522, 4.984] | 0.7805 |
| summeval_consistency | RPS (RPS skill points (100 x regret / pool-half base-rate test RPS)) | spearman | 8.122 | [0.924, 19.964] | 0.0488 |
| summeval_consistency | RPS (RPS skill points (100 x regret / pool-half base-rate test RPS)) | pearson | 2.690 | [-0.351, 9.265] | 0.1951 |
| summeval_consistency | CE (nats) | spearman | 0.210 | [0.011, 0.457] | 0.0488 |
| summeval_consistency | CE (nats) | pearson | 0.173 | [-0.008, 0.402] | 0.1463 |
| summeval_consistency | TVD (100 x TVD) | spearman | 5.997 | [1.037, 13.609] | 0.0488 |
| summeval_consistency | TVD (100 x TVD) | pearson | 1.626 | [-1.047, 5.892] | 0.4878 |
| mtbench_human | RPS (RPS skill points (100 x regret / pool-half base-rate test RPS)) | spearman | 8.819 | [1.315, 18.800] | 0.0488 |
| mtbench_human | RPS (RPS skill points (100 x regret / pool-half base-rate test RPS)) | pearson | 3.212 | [-0.031, 10.527] | 0.1463 |
| mtbench_human | CE (nats) | spearman | 0.172 | [-0.001, 0.352] | 0.1463 |
| mtbench_human | CE (nats) | pearson | 0.159 | [0.027, 0.278] | 0.0488 |
| mtbench_human | TVD (100 x TVD) | spearman | 3.362 | [0.333, 7.426] | 0.0488 |
| mtbench_human | TVD (100 x TVD) | pearson | 0.451 | [-1.233, 2.772] | 0.9268 |

## Raw metrics on the whole analysis split (RPS, CE, TVD, Spearman, Pearson)

### helpsteer2: 480 tasks, 120 source groups

| Judge | RPS | CE | TVD | Spearman | Pearson |
|---|---|---|---|---|---|
| fake-judge-1 | 0.106 | 1.329 | 0.321 | 0.922 | 0.942 |
| fake-judge-2 | 0.110 | 1.166 | 0.385 | 0.925 | 0.935 |
| fake-judge-3 | 0.185 | 2.176 | 0.605 | 0.923 | 0.922 |
| fake-judge-4 | 0.110 | 1.234 | 0.380 | 0.911 | 0.911 |
| fake-judge-5 | 0.113 | 1.204 | 0.369 | 0.927 | 0.934 |
| fake-judge-6 | 0.112 | 1.944 | 0.345 | 0.926 | 0.943 |
| fake-judge-7 | 0.109 | 1.170 | 0.380 | 0.922 | 0.930 |
| reference: uniform | 0.195 | 1.609 | 0.562 | n/a | n/a |
| reference: pilot_pool_base_rate_in_sample | 0.195 | 1.607 | 0.561 | n/a | n/a |

Full-analysis dominance (descriptive, no revision of the verdict): NON-DOMINANT, top judge fake-judge-1, joint share 0.023.

### summeval_consistency: 480 tasks, 120 source groups

| Judge | RPS | CE | TVD | Spearman | Pearson |
|---|---|---|---|---|---|
| fake-judge-1 | 0.100 | 1.260 | 0.315 | 0.926 | 0.948 |
| fake-judge-2 | 0.107 | 1.154 | 0.393 | 0.927 | 0.941 |
| fake-judge-3 | 0.180 | 2.107 | 0.595 | 0.929 | 0.927 |
| fake-judge-4 | 0.107 | 1.224 | 0.381 | 0.910 | 0.910 |
| fake-judge-5 | 0.105 | 1.144 | 0.365 | 0.933 | 0.945 |
| fake-judge-6 | 0.106 | 1.863 | 0.337 | 0.926 | 0.948 |
| fake-judge-7 | 0.106 | 1.160 | 0.389 | 0.924 | 0.934 |
| reference: uniform | 0.197 | 1.609 | 0.579 | n/a | n/a |
| reference: pilot_pool_base_rate_in_sample | 0.197 | 1.608 | 0.578 | n/a | n/a |

Full-analysis dominance (descriptive, no revision of the verdict): NON-DOMINANT, top judge fake-judge-1, joint share 0.024.

### mtbench_human: 480 tasks, 120 source groups

| Judge | RPS | CE | TVD | Spearman | Pearson |
|---|---|---|---|---|---|
| fake-judge-1 | 0.162 | 1.032 | 0.277 | 0.818 | 0.850 |
| fake-judge-2 | 0.158 | 0.890 | 0.291 | 0.794 | 0.817 |
| fake-judge-3 | 0.276 | 1.640 | 0.511 | 0.794 | 0.774 |
| fake-judge-4 | 0.178 | 1.008 | 0.327 | 0.685 | 0.675 |
| fake-judge-5 | 0.171 | 0.951 | 0.311 | 0.806 | 0.824 |
| fake-judge-6 | 0.177 | 1.562 | 0.307 | 0.783 | 0.842 |
| fake-judge-7 | 0.162 | 0.907 | 0.302 | 0.792 | 0.799 |
| reference: uniform | 0.218 | 1.099 | 0.403 | n/a | n/a |
| reference: pilot_pool_base_rate_in_sample | 0.218 | 1.096 | 0.403 | n/a | n/a |

Full-analysis dominance (descriptive, no revision of the verdict): NON-DOMINANT, top judge fake-judge-1, joint share 0.114.

## Verdict (one Holm family of six)

| Set | Comparator | Holm-adjusted p |
|---|---|---|
| helpsteer2 | pearson | 0.4390 |
| helpsteer2 | spearman | 0.3902 |
| mtbench_human | pearson | 0.4390 |
| mtbench_human | spearman | 0.2927 |
| summeval_consistency | pearson | 0.4390 |
| summeval_consistency | spearman | 0.2927 |

**Headline: INCONCLUSIVE.** Per comparator (descriptive): {'spearman': 'INCONCLUSIVE', 'pearson': 'INCONCLUSIVE'}. Pilot gate: SYNTHETIC: pilot pass assumed for the self-test.
