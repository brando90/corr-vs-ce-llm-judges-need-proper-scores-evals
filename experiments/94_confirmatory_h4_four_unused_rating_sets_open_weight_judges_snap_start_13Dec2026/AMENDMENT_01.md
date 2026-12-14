# Experiment 94 AMENDMENT_01: label-token bug fix in the elicitation, before any forecast was scored | 12-13-2026

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/94_confirmatory_h4_four_unused_rating_sets_open_weight_judges_snap_start_13Dec2026/AMENDMENT_01.md>

Made before any judge forecast was compared with a human label. The only analysis run so far was `run_exp94.py --smoke`, which shuffles human counts across items and stopped at the elicitation gate before any number was computed.

**What happened.** The first judge pass (all 6 judges, 23:0x PST) failed the PROTOCOL's elicitation gate for Mistral-7B-Instruct-v0.3 and Phi-3.5-mini-instruct on every set (median label-token mass about 0). The cause was a bug in `run_judges.py`, not the models: SentencePiece tokenizers emit a lone space token first and the digit second, and the candidate-token code looked only at the first token.

**Fix.**
1. Candidate tokens are now every vocabulary token whose decoded text, stripped, is the label digit.
2. The forecast adds a two-step path through the most likely whitespace-only token w: P(digit) = P(digit) + P(w) P(digit | w), then renormalizes over the labels.
3. For Qwen, Llama and Gemma the whitespace path carries about 0 mass, so their forecasts are unchanged in substance. For Mistral and Phi, a 64-item smoke now gives median label mass 1.0.

All six judges were rerun with the fixed script. The buggy pass is kept off-repo on SNAP (`forecasts_v0_tokenbug/`) and was never scored. The PROTOCOL's judge list, prompts, data, analysis and decision rule are unchanged; the OLMo replacement rule was not triggered.

**Also fixed:** the judge runner now picks the GPU with the most free memory and retries, because the shared node's GPUs filled up during the run (one CUDA out-of-memory error, no partial output kept).
