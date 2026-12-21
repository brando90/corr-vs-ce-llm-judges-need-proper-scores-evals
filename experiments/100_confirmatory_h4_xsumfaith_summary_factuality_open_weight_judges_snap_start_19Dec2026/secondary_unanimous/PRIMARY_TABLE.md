# Exp 100 primary results (secondary-unanimous)

Design: ONE confirmatory set (`xsumfaith`), n = 100 labeled tasks (one human vote each), 1000 source-group bootstrap replicates x 50 group-disjoint splits, seed 20261411. Selector difference = correlation-selector regret minus RPS-selector regret, positive favors RPS selection. Intervals: percentile 95% over replicate means.

## Selector regret differences (RPS first, then CE, TVD)

| Set | Target (unit) | Comparator | Mean | 95% interval | p (two-sided) |
|---|---|---|---|---|---|
| xsumfaith | RPS (RPS skill points (100 x regret / pool-half base-rate test RPS)) | spearman | 68.684 | [28.640, 119.667] | 0.0020 |
| xsumfaith | RPS (RPS skill points (100 x regret / pool-half base-rate test RPS)) | pearson | 36.529 | [16.651, 68.252] | 0.0020 |
| xsumfaith | CE (nats) | spearman | 0.557 | [0.250, 0.929] | 0.0020 |
| xsumfaith | CE (nats) | pearson | 0.328 | [0.153, 0.560] | 0.0020 |
| xsumfaith | TVD (100 x TVD) | spearman | 4.154 | [0.928, 8.025] | 0.0040 |
| xsumfaith | TVD (100 x TVD) | pearson | 1.670 | [0.046, 3.644] | 0.0460 |

Pick share of each judge by selector (mean over replicates; judges in pinned order):

- rps: Llama-3.1-8B-Instruct 0.00, gemma-3-12b-it 0.10, Qwen2.5-7B-Instruct 0.19, Qwen2.5-1.5B-Instruct 0.60, Phi-3.5-mini-instruct 0.00, Mistral-7B-Instruct-v0.3 0.01, gemma-3-27b-it 0.10
- spearman: Llama-3.1-8B-Instruct 0.16, gemma-3-12b-it 0.18, Qwen2.5-7B-Instruct 0.14, Qwen2.5-1.5B-Instruct 0.08, Phi-3.5-mini-instruct 0.12, Mistral-7B-Instruct-v0.3 0.08, gemma-3-27b-it 0.23
- pearson: Llama-3.1-8B-Instruct 0.13, gemma-3-12b-it 0.22, Qwen2.5-7B-Instruct 0.15, Qwen2.5-1.5B-Instruct 0.13, Phi-3.5-mini-instruct 0.03, Mistral-7B-Instruct-v0.3 0.13, gemma-3-27b-it 0.21

## Raw metrics on the whole analysis split (RPS, CE, TVD, Spearman, Pearson)

### xsumfaith: 1399 tasks, 395 source groups

| Judge | RPS | CE | TVD | Spearman | Pearson |
|---|---|---|---|---|---|
| meta-llama/Llama-3.1-8B-Instruct | 0.141 | 0.545 | 0.201 | 0.257 | 0.311 |
| google/gemma-3-12b-it | 0.109 | 0.890 | 0.114 | 0.264 | 0.324 |
| Qwen/Qwen2.5-7B-Instruct | 0.100 | 0.942 | 0.107 | 0.254 | 0.266 |
| Qwen/Qwen2.5-1.5B-Instruct | 0.085 | 0.334 | 0.130 | 0.211 | 0.255 |
| microsoft/Phi-3.5-mini-instruct | 0.348 | 3.083 | 0.383 | 0.242 | 0.214 |
| mistralai/Mistral-7B-Instruct-v0.3 | 0.142 | 1.040 | 0.160 | 0.247 | 0.293 |
| google/gemma-3-27b-it | 0.111 | 1.274 | 0.112 | 0.274 | 0.310 |
| reference: uniform | 0.250 | 0.693 | 0.500 | n/a | n/a |
| reference: split_base_rate_in_sample | 0.074 | 0.281 | 0.149 | n/a | n/a |
| reference: human_leave_one_vote_out | 0.000 | 0.000 | n/a | n/a | n/a |

Full-analysis dominance gate: NON-DOMINANT, top judge Qwen/Qwen2.5-7B-Instruct, joint share 0.001. It changes the headline only through the registered rule 'REFUTED becomes INCONCLUSIVE with the label REFUTED-but-dominated when this gate says DOMINATED'.

## Verdict (one Holm family of two)

| Set | Comparator | Holm-adjusted p |
|---|---|---|
| xsumfaith | pearson | 0.0040 |
| xsumfaith | spearman | 0.0040 |

Secondary (CE regret, its own Holm family of two; descriptive, cannot rescue the primary): xsumfaith|pearson mean 0.328, Holm p 0.0040; xsumfaith|spearman mean 0.557, Holm p 0.0040

Secondary (TVD regret, its own Holm family of two; descriptive, cannot rescue the primary): xsumfaith|pearson mean 1.670, Holm p 0.0460; xsumfaith|spearman mean 4.154, Holm p 0.0080

## Descriptive secondaries registered after the independent review (cannot rescue or overturn the verdict; no Holm family; p unadjusted)

Same selected-judge procedure and draws as the primary except where stated. Difference = correlation-selector regret minus RPS-selector regret; positive favors RPS selection.

| Secondary (unit) | Comparator | Mean | 95% interval | p (two-sided, unadjusted) |
|---|---|---|---|---|
| recal_rps (RPS skill points after per-judge logit-intercept recalibration (100 x regret / pool-half base-rate test RPS)) | spearman | 24.535 | [8.540, 45.731] | 0.0020 |
| recal_rps (RPS skill points after per-judge logit-intercept recalibration (100 x regret / pool-half base-rate test RPS)) | pearson | 19.093 | [7.311, 35.655] | 0.0020 |
| disc_auc (100 x (best - selected) held-out AUC) | spearman | -2.271 | [-5.132, 0.128] | 0.0679 |
| disc_auc (100 x (best - selected) held-out AUC) | pearson | -2.348 | [-4.765, -0.245] | 0.0320 |
| disc_spearman (100 x (best - selected) held-out Spearman) | spearman | -2.130 | [-4.740, 0.091] | 0.0739 |
| disc_spearman (100 x (best - selected) held-out Spearman) | pearson | -2.201 | [-4.649, -0.220] | 0.0300 |

Pick share after recalibration (judges in pinned order): rps: Llama-3.1-8B-Instruct 0.34, gemma-3-12b-it 0.11, Qwen2.5-7B-Instruct 0.05, Qwen2.5-1.5B-Instruct 0.38, Phi-3.5-mini-instruct 0.00, Mistral-7B-Instruct-v0.3 0.06, gemma-3-27b-it 0.06; spearman: Llama-3.1-8B-Instruct 0.16, gemma-3-12b-it 0.18, Qwen2.5-7B-Instruct 0.14, Qwen2.5-1.5B-Instruct 0.08, Phi-3.5-mini-instruct 0.12, Mistral-7B-Instruct-v0.3 0.08, gemma-3-27b-it 0.23; pearson: Llama-3.1-8B-Instruct 0.19, gemma-3-12b-it 0.19, Qwen2.5-7B-Instruct 0.12, Qwen2.5-1.5B-Instruct 0.12, Phi-3.5-mini-instruct 0.08, Mistral-7B-Instruct-v0.3 0.11, gemma-3-27b-it 0.19

Base-rate qualifier: all judges at or below the in-sample base rate: True. Human share not factual/factual: [0.919, 0.081].

**Headline: CONFIRMED.** Per comparator (descriptive): {'spearman': 'CONFIRMED', 'pearson': 'CONFIRMED'}. Pilot gate: pilot decision PILOT_PASSED_non_dominant_pooled (mode real-pilot); failed binding checks: none.
