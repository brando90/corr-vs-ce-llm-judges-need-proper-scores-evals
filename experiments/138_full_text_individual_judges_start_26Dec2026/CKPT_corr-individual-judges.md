# Individual forecasts, 12-26-2026

**Doc link** [Experiment 138](README.md)

**TLDR** Freeze the panel and selectors, score the test set only after publishing the decisions.

Created: 12-26-2026 11:54 CST. Last updated: 12-26-2026 11:54 CST.

## Goal
Compare validation selection rules on six disjoint model pairs, conditional on one common human-rating panel.

## What ran
As of 12-26-2026 the preparation rebuild and tokenization probes passed. The reference run uses the Stanford Network Analysis Project skampere3 host with a private local temporary directory on the root volume, separate from two full scratch mounts. CPU, 32 threads, 8 contexts per tensor, no inter-item attention. PyTorch 2.10.0, Transformers 5.27.1. All 24 GPUs checked on the three accessible skampere hosts were occupied at allocation. No GPU reservation or paid compute. Codex coordinates both start and completion notices. Record any execution changes below.

## Results
No predictions or held-out scores yet. Forecast cap 7,200. See [protocol](PROTOCOL.md).

## Stuck / blocked
Nothing. The host's unrelated Claude symlink and shared scratch warnings do not affect local, offline Python inference.

## Next steps
[p 10/10] Execute predict.py as documented and check all forecast digests. Publish the locked decisions before test scoring.

## Brando to-do
None.

## As of 12-26-2026 12:09 CST

The first three checkpoints (04, 10 and 02) completed in the session corr-individual-judges on skampere3. The remaining nine use skampere2, with more idle CPU capacity. The initial invocation on the second host lacked the typing_extensions import and produced no forecasts. The failed launcher was stopped. Restoring the host's Python package path fixed the import. The replacement session corr-individual-judges-v3 passed the three input checksums and progressed beyond 400 rows for model 05. No votes were present in either inference directory. The same Transformers version, bfloat16, prompts and scoring code apply. PyTorch is 2.15.0 on the second host. The two versions can differ numerically.

## As of 12-26-2026 12:17 CST

Models 05, 03 and 08 have each finished 600 forecasts on the second CPU host. Model 01 is running there. The remaining five models are assigned to mercury1, one at a time, on an RTX A4000 (device 9, 16 GB) only while empty. Eight independent contexts per tensor except Zephyr, which uses two, with a smaller batch allowed for memory failures. Estimated usage 4 to 16 GB with bursts of high utilization during inference, 10 to 30 minutes including staging. No paid resources. The GPU driver checks device memory and active processes before every model. This host uses local temporary storage, avoiding the near-full data mounts. No CLI reviewer runs on a compute node.

All four reviewers were assigned the blinded paper at 9d1742d, with the completed 137 and 139 results and the prospective 138 plan. Vals Codex GPT-6 Astra ultra, Claude Fable 5.1 max, Gemini Neon xhigh via Antigravity and Cursor Grok 4.7 xhigh were requested. A review on this snapshot cannot evaluate subsequent outcomes.

## As of 12-26-2026 12:25 CST

Completed 7,200/7,200 forecasts across 12 checkpoints. GPU memory returned to 4 MiB used after the final inference. All 12 prediction checksums and metadata match. The twelve-model extension and separate-acceptance comparison were registered in 2bc2afa before analysis. Both validation decision records reproduced byte for byte in Python 3.11.6 and NumPy 2.2.6. No test scores have been computed. The test partition remains local. No source text or personal vote list accompanies the forecasts.

## As of 12-26-2026 12:29 CST

After confirming both decision records on origin/main at 1a4aad6, the two primary analyses reproduced byte for byte. Experiment 138's independent scorer passed twice, including all 48 validation selections, 12 calibration choices, 168 policy losses and four paired comparisons. The new disjoint follow-up is Experiment 142.
