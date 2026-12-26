# Choosing judges by mean error or distributional score (12-25-2026)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/133_mean_error_vs_distribution_with_matched_recalibration_start_25Dec2026/README.md>

**TLDR:** As of 12-25-2026, choosing a judge by distributional score gave slightly lower average held-out loss in all four comparisons with mean squared error. All four intervals included zero.

Experiment 133 tests whether a proper score improves evaluation-time judge selection over a scalar criterion that already penalizes errors in level and scale. We reused the frozen HelpSteer2 and HelpSteer3 forecasts and human ratings. We trained no judges and collected no new ratings.

[Results](results.md) · [Reading guide](HOW_TO_READ_RESULTS.md) · [Protocol fixed before analysis](PROTOCOL.md) · [Full estimates](results133.json) · [Google results document, 12-25-2026](https://docs.google.com/document/d/1af3MwHGg39cnNmz0AlImWN6hjuOTVz6n6PErXg2lFLo/edit)

## Reproduce the analysis

Use Python with NumPy and pytest. The recorded runs used NumPy 2.2.6. From the repository root, run the following commands.

```sh
cd experiments/133_mean_error_vs_distribution_with_matched_recalibration_start_25Dec2026
python3 run133.py
python3 -m pytest -q test133.py
```

[The script](run133.py) reads the sample manifests and forecasts from [Experiment 112](../112_preregistered_multi_frontier_helpsteer2_model_output_selection_start_21Dec2026/) and [Experiment 117](../117_preregistered_multi_frontier_helpsteer3_preference_and_prospective_diagnostic_start_22Dec2026/). It also accepts the sibling directories `exp112` and `exp117` in the anonymous supplement. It overwrites `results133.json` without network access or model calls. [Tests](test133.py) replay both selection criteria independently and check individual votes, ties, split membership, paired inference and input hashes.
