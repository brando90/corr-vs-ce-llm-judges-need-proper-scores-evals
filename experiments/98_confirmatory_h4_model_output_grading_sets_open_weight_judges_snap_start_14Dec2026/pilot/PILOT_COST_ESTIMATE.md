# Exp 98 pilot cost and time ESTIMATE

**Label:** ESTIMATE from the protocol's numbers and the assumptions below; no GPU was used or measured. Produced by `scripts/estimate_pilot_cost.py` (CPU arithmetic). A measured one-GPU baseline replaces it after the go.
**What is costed:** the pilot only: 7 open-weight judges x 880 pilot tasks = 6,160 forecasts (HelpSteer2 206, SummEval 320, MT-Bench 354 tasks), next-token label probabilities, bf16, two forward passes per prompt (frozen Exp 94 extraction). USD 0 API.

## Result

| Scenario | GPU-hours, models already in the node cache | GPU-hours if every judge is downloaded cold | Wall-hours on 1 GPU | Wall-hours on 2 GPUs (judges split) |
|---|---|---|---|---|
| optimistic | 0.33 | 0.40 | 0.33 | 0.19 |
| central | 0.62 | 0.81 | 0.62 | 0.35 |
| pessimistic | 1.66 | 2.42 | 1.66 | 0.91 |

Central: about 0.6 GPU-hours (range 0.3 to 1.7) with warm caches; the whole experiment cap is 48 GPU-hours, so the pilot uses about 1% (range 1% to 3%) of it. PROTOCOL section 10 says 1 to 3 wall-hours for the pilot inference and check; this estimate is below that because the pilot is small, and the protocol range stays as the stop rule (3 wall-hours).
Plan calls (included subscription usage): **0** for the open-weight pilot. CPU analysis (2,000-draw dominance gate plus 2,000-draw intervals, 3 sets): about 3 minutes measured on a 4-CPU shared machine in a rehearsal with fake judges on the real pilot inputs.

## Per-judge breakdown (central scenario, minutes on one GPU)

| Judge | Parameters (billions) | bf16 weights (GB) | Compute | Weight load | Fixed overhead | Total (warm) | Cold download if not cached |
|---|---|---|---|---|---|---|---|
| meta-llama/Llama-3.1-8B-Instruct | 8.03 | 16.1 | 2.3 | 0.3 | 1.5 | 4.1 | 1.3 |
| google/gemma-3-12b-it | 12.19 | 24.4 | 3.6 | 0.4 | 1.5 | 5.5 | 2.0 |
| Qwen/Qwen2.5-7B-Instruct | 7.62 | 15.2 | 2.2 | 0.3 | 1.5 | 4.0 | 1.3 |
| Qwen/Qwen2.5-1.5B-Instruct | 1.54 | 3.1 | 0.5 | 0.1 | 1.5 | 2.0 | 0.3 |
| microsoft/Phi-3.5-mini-instruct | 3.82 | 7.6 | 1.1 | 0.1 | 1.5 | 2.7 | 0.6 |
| mistralai/Mistral-7B-Instruct-v0.3 | 7.25 | 14.5 | 2.1 | 0.2 | 1.5 | 3.9 | 1.2 |
| google/gemma-3-27b-it | 27.43 | 54.9 | 8.0 | 0.9 | 1.5 | 10.4 | 4.6 |

Pilot prompt tokens per judge pass, including assumed template overhead: 907,409 (central). The longest prompt in any of the 4,452 tasks is 4,641 tokens on the three counted tokenizers, far below the 16,384 cap (Llama-3.1 and Gemma-3 tokenizers are gated and are counted exactly by the go-time preflight).

## Assumptions (all UNVERIFIED for the SNAP hardware)

| Quantity | Optimistic | Central | Pessimistic |
|---|---|---|---|
| peak_bf16_dense_tflops | 989 | 989 | 989 |
| mfu | 0.45 | 0.3 | 0.15 |
| padding_factor | 1.1 | 1.3 | 1.8 |
| attention_and_other_flop_factor | 1.05 | 1.1 | 1.2 |
| template_overhead_tokens | 40 | 60 | 100 |
| weights_read_gb_per_s | 2.5 | 1.0 | 0.3 |
| per_judge_fixed_overhead_s | 45 | 90 | 180 |
| cold_download_mb_per_s | 500 | 200 | 50 |

Also assumed: 2 forward passes per prompt; compute = 2 x parameters x tokens x passes x padding x attention factor, divided by peak x MFU; one judge at a time on one empty GPU (Gemma-3-27B needs about 55 GB of weights, so 1 H200-class GPU is enough if it is empty; a second GPU only if another user's job holds memory); baseline slice 0.08 GPU-hours central.

## Optional Codex secondary (included plan only; separate decision, not part of the default pilot)

| Block | Tasks | Calls at 30 tasks per call | Calls if every call retried once | Input + output tokens | Tokens if every call retried once |
|---|---|---|---|---|---|
| pilot | 880 | 30 | 60 | 908,009 | 1,816,018 |
| full_4452 | 4,452 | 150 | 300 | 4,300,116 | 8,600,232 |

Protocol caps for the secondary: 200 calls and 2,000,000 tokens in total. The pilot block fits both. **The full 4,452-task block does not fit the 2,000,000-token cap** (about 4,300,116 tokens before any retry), so under the 'stop at the first cap' rule the full secondary would end partial. This is a protocol inconsistency to settle only if Brando wants the secondary on all tasks (raise the token cap or fix a subset in advance); it does not touch the open-weight primary.

**TLDR-end:** [corr vs ce: Exp 98 pilot cost] Pilot about 0.6 GPU-hours central (0.3 to 1.7, estimate), 0 plan calls for the open-weight pilot; the full Codex secondary would exceed its 2M-token cap.
