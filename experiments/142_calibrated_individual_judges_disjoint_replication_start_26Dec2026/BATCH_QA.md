# Sensitivity to hardware batch size, 12-26-2026

**Doc link** [Numerical QA](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/142_calibrated_individual_judges_disjoint_replication_start_26Dec2026/BATCH_QA.md)

**TLDR** The first unpadded numerical check changed one modal grade among 84 selected predictions. Test the entire pipeline at batch size one before interpreting the registered results as insensitive to numerical details.

This is a post-outcome reproducibility check within Experiment 142. The primary results are known and unchanged. Do not replace them or count this check as new evidence. Rerun predict142.py with identical software, device, weights and examples, changing only the hardware batch argument to one. Unlike check_batch.py the full rerun retains explicit masks and position IDs. Check all original metadata including weight hashes. Summarize changes in modal rating and probability vector (total variation distance) over all 900 cases per model. Run the original lock and scoring commands into an independent directory with the same frozen human votes, calibration, selectors, bootstrap and decision thresholds. Report any changes in selections, estimated primary effects and decisions. A difference invalidates claims of exact invariance. This cannot identify which kernel or precision setting caused it.
