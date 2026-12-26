# Calibrated replication 12-26-2026

**Doc link** [Run log](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/142_calibrated_individual_judges_disjoint_replication_start_26Dec2026/CKPT_corr-calibrated-replication.md)

As of 12-26-2026 12:29 CST, preflight on mercury1 showed only device 9 free. Use a single NVIDIA RTX A4000, 16 GB, expected peak 4–16 GB with high utilization, four threads, 4–18 minutes estimated. Recheck before each model. Abort on unexpected occupancy, no preemption, paid compute or external calls. Session corr-calibrated-replication will execute the four frozen models consecutively in the existing workspace on private local scratch. The protocol and split hashes will be committed before inference. The analysis code implementing that protocol will be committed before the validation decision and test evaluation. This is a separate run from 138. Estimated incremental charge $0.

## 12-26-2026 12:35 CST

The solo GPU job passed the input digest checks. The first three models finished 900 predictions each. Zephyr is progressing. The test labels remain local. An additional forecast-only numerical check will compare the registered hardware batches against one unpadded input at a time on rows 0, 45, ..., 855 and the longest context per checkpoint, using the same weights, GPU and software. Measure changes in probability and argmax without changing forecasts, thresholds, decisions or registration. No votes or test losses are used in this check. Same device and preflight, estimated 2–6 minutes, no charge.

## 12-26-2026 12:38 CST

All 3,600 forecasts passed the checks. Lock 8640f37 preceded scoring. The primary analyses repeated byte for byte. A forecast-only check found one change in modal grade out of 84 sampled predictions under single-input execution. See BATCH_QA.md for a bounded full rerun, same GPU 9 if empty, peak expected 4–16 GB, session corr-batch-one, 10–25 minutes estimated and a one-hour timeout within the original resource budget. No paid resources. This will leave all primary evidence intact.

## 12-26-2026 12:47 CST

The full numerical rerun finished on the same GPU. After completion the device returned to 4 MiB used with no active process. All model versions, weight manifests, text hashes, digit tokens and devices match. The separate analysis reproduced twice. Its mode changed on 59 individual predictions and none of the locked selections. See BATCH_QA.md. The earlier estimates remain primary.
