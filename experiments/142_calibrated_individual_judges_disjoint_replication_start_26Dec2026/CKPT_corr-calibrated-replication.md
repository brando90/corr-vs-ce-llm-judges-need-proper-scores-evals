# Calibrated replication 12-26-2026

**Doc link** [Run log](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/142_calibrated_individual_judges_disjoint_replication_start_26Dec2026/CKPT_corr-calibrated-replication.md)

As of 12-26-2026 12:29 CST, preflight on mercury1 showed only device 9 free. Use a single NVIDIA RTX A4000, 16 GB, expected peak 4–16 GB with high utilization, four threads, 4–18 minutes estimated. Recheck before each model. Abort on unexpected occupancy, no preemption, paid compute or external calls. Session corr-calibrated-replication will execute the four frozen models consecutively in the existing workspace on private local scratch. The protocol and split hashes will be committed before inference. The analysis code implementing that protocol will be committed before the validation decision and test evaluation. This is a separate run from 138. Estimated incremental charge $0.

## 12-26-2026 12:35 CST

The solo GPU job passed the input digest checks. The first three models finished 900 predictions each. Zephyr is progressing. The test labels remain local. An additional forecast-only numerical check will compare the registered hardware batches against one unpadded input at a time on rows 0, 45, ..., 855 and the longest context per checkpoint, using the same weights, GPU and software. Measure changes in probability and argmax without changing forecasts, thresholds, decisions or registration. No votes or test losses are used in this check. Same device and preflight, estimated 2–6 minutes, no charge.
