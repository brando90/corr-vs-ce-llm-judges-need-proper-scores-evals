# Exp 100 primary results (real-primary)

Design: ONE confirmatory set (`xsumfaith`), n = 100 labeled tasks (one human vote each), 1000 source-group bootstrap replicates x 50 group-disjoint splits, seed 20261411. Selector difference = correlation-selector regret minus RPS-selector regret, positive favors RPS selection. Intervals: percentile 95% over replicate means.

## Selector regret differences (RPS first, then CE, TVD)

| Set | Target (unit) | Comparator | Mean | 95% interval | p (two-sided) |
|---|---|---|---|---|---|
| xsumfaith | RPS (RPS skill points (100 x regret / pool-half base-rate test RPS)) | spearman | 53.043 | [25.714, 93.176] | 0.0020 |
| xsumfaith | RPS (RPS skill points (100 x regret / pool-half base-rate test RPS)) | pearson | 30.763 | [14.511, 54.397] | 0.0020 |
| xsumfaith | CE (nats) | spearman | 0.635 | [0.326, 0.986] | 0.0020 |
| xsumfaith | CE (nats) | pearson | 0.423 | [0.219, 0.656] | 0.0020 |
| xsumfaith | TVD (100 x TVD) | spearman | 4.023 | [1.143, 7.516] | 0.0020 |
| xsumfaith | TVD (100 x TVD) | pearson | 1.858 | [0.216, 4.015] | 0.0280 |

Pick share of each judge by selector (mean over replicates; judges in pinned order):

- rps: Llama-3.1-8B-Instruct 0.01, gemma-3-12b-it 0.09, Qwen2.5-7B-Instruct 0.18, Qwen2.5-1.5B-Instruct 0.62, Phi-3.5-mini-instruct 0.00, Mistral-7B-Instruct-v0.3 0.01, gemma-3-27b-it 0.09
- spearman: Llama-3.1-8B-Instruct 0.15, gemma-3-12b-it 0.21, Qwen2.5-7B-Instruct 0.12, Qwen2.5-1.5B-Instruct 0.07, Phi-3.5-mini-instruct 0.13, Mistral-7B-Instruct-v0.3 0.08, gemma-3-27b-it 0.24
- pearson: Llama-3.1-8B-Instruct 0.15, gemma-3-12b-it 0.22, Qwen2.5-7B-Instruct 0.15, Qwen2.5-1.5B-Instruct 0.10, Phi-3.5-mini-instruct 0.03, Mistral-7B-Instruct-v0.3 0.10, gemma-3-27b-it 0.24

## Raw metrics on the whole analysis split (RPS, CE, TVD, Spearman, Pearson)

### xsumfaith: 1494 tasks, 396 source groups

| Judge | RPS | CE | TVD | Spearman | Pearson |
|---|---|---|---|---|---|
| meta-llama/Llama-3.1-8B-Instruct | 0.158 | 0.625 | 0.213 | 0.290 | 0.328 |
| google/gemma-3-12b-it | 0.132 | 1.107 | 0.136 | 0.306 | 0.341 |
| Qwen/Qwen2.5-7B-Instruct | 0.122 | 1.207 | 0.129 | 0.281 | 0.279 |
| Qwen/Qwen2.5-1.5B-Instruct | 0.105 | 0.427 | 0.146 | 0.221 | 0.247 |
| microsoft/Phi-3.5-mini-instruct | 0.356 | 3.203 | 0.388 | 0.269 | 0.230 |
| mistralai/Mistral-7B-Instruct-v0.3 | 0.162 | 1.234 | 0.178 | 0.274 | 0.298 |
| google/gemma-3-27b-it | 0.134 | 1.549 | 0.136 | 0.312 | 0.334 |
| reference: uniform | 0.250 | 0.693 | 0.479 | n/a | n/a |
| reference: split_base_rate_in_sample | 0.094 | 0.337 | 0.182 | n/a | n/a |
| reference: human_leave_one_vote_out | 0.032 | 0.328 | n/a | n/a | n/a |

Full-analysis dominance gate: NON-DOMINANT, top judge meta-llama/Llama-3.1-8B-Instruct, joint share 0.000. It changes the headline only through the registered rule 'REFUTED becomes INCONCLUSIVE with the label REFUTED-but-dominated when this gate says DOMINATED'.

## Verdict (one Holm family of two)

| Set | Comparator | Holm-adjusted p |
|---|---|---|
| xsumfaith | pearson | 0.0040 |
| xsumfaith | spearman | 0.0040 |

Secondary (CE regret, its own Holm family of two; descriptive, cannot rescue the primary): xsumfaith|pearson mean 0.423, Holm p 0.0040; xsumfaith|spearman mean 0.635, Holm p 0.0040

Secondary (TVD regret, its own Holm family of two; descriptive, cannot rescue the primary): xsumfaith|pearson mean 1.858, Holm p 0.0280; xsumfaith|spearman mean 4.023, Holm p 0.0040

## Descriptive secondaries registered after the independent review (cannot rescue or overturn the verdict; no Holm family; p unadjusted)

Same selected-judge procedure and draws as the primary except where stated. Difference = correlation-selector regret minus RPS-selector regret; positive favors RPS selection.

| Secondary (unit) | Comparator | Mean | 95% interval | p (two-sided, unadjusted) |
|---|---|---|---|---|
| recal_rps (RPS skill points after per-judge logit-intercept recalibration (100 x regret / pool-half base-rate test RPS)) | spearman | 18.797 | [7.483, 33.225] | 0.0020 |
| recal_rps (RPS skill points after per-judge logit-intercept recalibration (100 x regret / pool-half base-rate test RPS)) | pearson | 15.973 | [6.402, 28.755] | 0.0020 |
| disc_auc (100 x (best - selected) held-out AUC) | spearman | -2.682 | [-5.301, -0.448] | 0.0160 |
| disc_auc (100 x (best - selected) held-out AUC) | pearson | -2.859 | [-5.222, -0.752] | 0.0100 |
| disc_spearman (100 x (best - selected) held-out Spearman) | spearman | -3.693 | [-6.604, -1.292] | 0.0020 |
| disc_spearman (100 x (best - selected) held-out Spearman) | pearson | -3.765 | [-6.280, -1.584] | 0.0020 |

Pick share after recalibration (judges in pinned order): rps: Llama-3.1-8B-Instruct 0.34, gemma-3-12b-it 0.10, Qwen2.5-7B-Instruct 0.05, Qwen2.5-1.5B-Instruct 0.37, Phi-3.5-mini-instruct 0.00, Mistral-7B-Instruct-v0.3 0.05, gemma-3-27b-it 0.08; spearman: Llama-3.1-8B-Instruct 0.15, gemma-3-12b-it 0.21, Qwen2.5-7B-Instruct 0.12, Qwen2.5-1.5B-Instruct 0.07, Phi-3.5-mini-instruct 0.13, Mistral-7B-Instruct-v0.3 0.08, gemma-3-27b-it 0.25; pearson: Llama-3.1-8B-Instruct 0.17, gemma-3-12b-it 0.21, Qwen2.5-7B-Instruct 0.13, Qwen2.5-1.5B-Instruct 0.09, Phi-3.5-mini-instruct 0.09, Mistral-7B-Instruct-v0.3 0.10, gemma-3-27b-it 0.22

Base-rate qualifier: all judges at or below the in-sample base rate: True. Human share not factual/factual: [0.894, 0.106].

**Headline: CONFIRMED.** Per comparator (descriptive): {'spearman': 'CONFIRMED', 'pearson': 'CONFIRMED'}. Pilot gate: pilot decision PILOT_PASSED_non_dominant_pooled (mode real-pilot); failed binding checks: none.
