# Calibrated replication 12-26-2026

**Doc link** [Run log](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/142_calibrated_individual_judges_disjoint_replication_start_26Dec2026/CKPT_corr-calibrated-replication.md)

As of 12-26-2026 12:29 CST, preflight on mercury1 showed only device 9 free. Use a single NVIDIA RTX A4000, 16 GB, expected peak 4–16 GB with high utilization, four threads, 4–18 minutes estimated. Recheck before each model. Abort on unexpected occupancy, no preemption, paid compute or external calls. Session corr-calibrated-replication will execute the four frozen models consecutively in the existing workspace on private local scratch. The protocol and split hashes will be committed before inference. The analysis code implementing that protocol will be committed before the validation decision and test evaluation. This is a separate run from 138. Estimated incremental charge $0.
