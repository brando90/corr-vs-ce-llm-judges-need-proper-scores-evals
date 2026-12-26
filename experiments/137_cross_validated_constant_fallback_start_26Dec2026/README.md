# When to deploy the selected judge (12-26-2026)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/137_cross_validated_constant_fallback_start_26Dec2026/README.md>

**TLDR:** Experiment 137 tests whether using a proper score at evaluation time to choose a judge and decide when to fall back to a constant improves held-out human-rating forecasts.

As of 12-26-2026 this is a planned exploratory reanalysis of previously examined Humicroedit, HelpSteer2, HelpSteer3 and FRANK panels. The [protocol](PROTOCOL.md) specifies the same 100 validation ratings for all policies. An explicit constant fallback allows a decision to deploy no judge. [Checkpoint](ckpt.md)
