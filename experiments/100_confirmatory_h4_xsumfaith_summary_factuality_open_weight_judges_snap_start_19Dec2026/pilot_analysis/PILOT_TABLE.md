# Exp 100 pilot results (real-pilot)

Data: PILOT split only. Lower is better for ranked probability score (RPS), cross-entropy (CE, nats) and total variation distance (TVD); higher is better for Spearman and Pearson (judge expected label vs human mean label). Intervals: percentile 95% group bootstrap, 2,000 draws, resampling unit = source group. Base-rate rows: the in-sample base rate is the vote share of the split being scored; the leave-one-vote-out row is the human reference (RPS and CE only).

## xsumfaith (this gate decides): 364 tasks, 99 source groups, 1091 votes

| Judge | RPS [95% CI] | CE [95% CI] | TVD [95% CI] | Spearman | Pearson | RPS skill vs in-sample split base rate (points) | median label-token mass |
|---|---|---|---|---|---|---|---|
| meta-llama/Llama-3.1-8B-Instruct | 0.157 [0.123, 0.192] | 0.624 [0.485, 0.770] | 0.205 [0.169, 0.242] | 0.271 | 0.312 | -71.8 | nan |
| google/gemma-3-12b-it | 0.140 [0.109, 0.172] | 1.092 [0.834, 1.364] | 0.146 [0.113, 0.178] | 0.316 | 0.249 | -53.7 | nan |
| Qwen/Qwen2.5-7B-Instruct | 0.120 [0.090, 0.150] | 1.269 [0.937, 1.615] | 0.124 [0.094, 0.155] | 0.224 | 0.200 | -31.4 | nan |
| Qwen/Qwen2.5-1.5B-Instruct | 0.086 [0.063, 0.109] | 0.369 [0.270, 0.480] | 0.119 [0.093, 0.144] | 0.220 | 0.380 | 6.3 | nan |
| microsoft/Phi-3.5-mini-instruct | 0.293 [0.245, 0.341] | 2.453 [1.978, 2.918] | 0.323 [0.273, 0.375] | 0.217 | 0.278 | -221.0 | nan |
| mistralai/Mistral-7B-Instruct-v0.3 | 0.163 [0.127, 0.200] | 1.310 [0.973, 1.685] | 0.170 [0.134, 0.208] | 0.262 | 0.257 | -78.3 | nan |
| google/gemma-3-27b-it | 0.144 [0.108, 0.183] | 1.664 [1.220, 2.158] | 0.146 [0.110, 0.185] | 0.286 | 0.277 | -57.6 | nan |
| reference: uniform | 0.250 | 0.693 | 0.479 | n/a | n/a | n/a | n/a |
| reference: split_base_rate_in_sample | 0.091 | 0.329 | 0.175 | n/a | n/a | n/a | n/a |
| reference: human_leave_one_vote_out | 0.032 | 0.320 | n/a | n/a | n/a | n/a | n/a |

Dominance gate: **NON-DOMINANT**; top joint-best judge Qwen/Qwen2.5-1.5B-Instruct with joint share 0.018 (threshold 0.9, 2000 draws). Joint share = fraction of group-bootstrap draws in which that judge is best on RPS, Spearman and Pearson at once.

## xsumfaith: 364 tasks, 99 source groups, 1091 votes

| Judge | RPS [95% CI] | CE [95% CI] | TVD [95% CI] | Spearman | Pearson | RPS skill vs in-sample split base rate (points) | median label-token mass |
|---|---|---|---|---|---|---|---|
| meta-llama/Llama-3.1-8B-Instruct | 0.157 [0.123, 0.192] | 0.624 [0.485, 0.770] | 0.205 [0.169, 0.242] | 0.271 | 0.312 | -71.8 | 1.00 |
| google/gemma-3-12b-it | 0.140 [0.109, 0.172] | 1.092 [0.834, 1.364] | 0.146 [0.113, 0.178] | 0.316 | 0.249 | -53.7 | 1.00 |
| Qwen/Qwen2.5-7B-Instruct | 0.120 [0.090, 0.150] | 1.269 [0.937, 1.615] | 0.124 [0.094, 0.155] | 0.224 | 0.200 | -31.4 | 1.00 |
| Qwen/Qwen2.5-1.5B-Instruct | 0.086 [0.063, 0.109] | 0.369 [0.270, 0.480] | 0.119 [0.093, 0.144] | 0.220 | 0.380 | 6.3 | 1.00 |
| microsoft/Phi-3.5-mini-instruct | 0.293 [0.245, 0.341] | 2.453 [1.978, 2.918] | 0.323 [0.273, 0.375] | 0.217 | 0.278 | -221.0 | 1.00 |
| mistralai/Mistral-7B-Instruct-v0.3 | 0.163 [0.127, 0.200] | 1.310 [0.973, 1.685] | 0.170 [0.134, 0.208] | 0.262 | 0.257 | -78.3 | 1.00 |
| google/gemma-3-27b-it | 0.144 [0.108, 0.183] | 1.664 [1.220, 2.158] | 0.146 [0.110, 0.185] | 0.286 | 0.277 | -57.6 | 1.00 |
| reference: uniform | 0.250 | 0.693 | 0.479 | n/a | n/a | n/a | n/a |
| reference: split_base_rate_in_sample | 0.091 | 0.329 | 0.175 | n/a | n/a | n/a | n/a |
| reference: human_leave_one_vote_out | 0.032 | 0.320 | n/a | n/a | n/a | n/a | n/a |

Dominance gate: **NON-DOMINANT**; top joint-best judge Qwen/Qwen2.5-1.5B-Instruct with joint share 0.018 (threshold 0.9, 2000 draws). Joint share = fraction of group-bootstrap draws in which that judge is best on RPS, Spearman and Pearson at once.

**Decision:** PILOT_PASSED_non_dominant_pooled. primary may proceed under the registered go; the confirmatory scores stay unopened until then
