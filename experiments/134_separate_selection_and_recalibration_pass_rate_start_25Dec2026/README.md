# Selecting a judge before fitting its probabilities (12-25-2026)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/134_separate_selection_and_recalibration_pass_rate_start_25Dec2026/README.md>

**TLDR:** Experiment 134 tests whether choosing a judge by proper score at evaluation time improves held-out forecasts and pass-rate estimates when a separate set of ratings pays for recalibration.

As of 12-25-2026, this is an exploratory reanalysis of previously studied HelpSteer2, HelpSteer3 and FRANK ratings and frozen forecasts. [The protocol](PROTOCOL.md) fixes the comparisons before execution. No models are trained. No new predictions or human labels are collected.
