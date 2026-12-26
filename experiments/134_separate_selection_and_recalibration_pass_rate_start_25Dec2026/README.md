# Selecting a judge before fitting its probabilities (12-25-2026)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/134_separate_selection_and_recalibration_pass_rate_start_25Dec2026/README.md>

**TLDR:** Experiment 134 tests whether choosing a judge by proper score at evaluation time improves held-out forecasts and pass-rate estimates when a separate set of ratings pays for recalibration.

As of 12-25-2026, this is an exploratory reanalysis of previously studied HelpSteer2, HelpSteer3 and FRANK ratings and frozen forecasts. [The protocol](PROTOCOL.md) fixes the comparisons before execution. No models are trained. No new predictions or human labels are collected.

[Results](results.md) · [Reading guide](HOW_TO_READ_RESULTS.md) · [Full estimates and input hashes](results134.json) · [Google results document, 12-25-2026](https://docs.google.com/document/d/1af3MwHGg39cnNmz0AlImWN6hjuOTVz6n6PErXg2lFLo/edit)

## Reproduce all three panels

Use Python with NumPy, SciPy and pytest. The analysis reads the frozen manifests and forecasts from [Experiment 112](../112_preregistered_multi_frontier_helpsteer2_model_output_selection_start_21Dec2026/), [Experiment 113](../113_preregistered_multi_frontier_frank_cnndm_and_recal_downstream_start_22Dec2026/) and [Experiment 117](../117_preregistered_multi_frontier_helpsteer3_preference_and_prospective_diagnostic_start_22Dec2026/). It imports the HelpSteer readers and recalibration grid from [Experiment 133](../133_mean_error_vs_distribution_with_matched_recalibration_start_25Dec2026/run133.py).

From the repository root, run the commands below. They retrieve the two [pinned public FRANK files](https://github.com/artidoro/frank/tree/80a88fb12cc0bfc17ff6ee2c5ebb0c4f4dd8a5f4/data) outside Git. To reuse a local copy, set `FRANK_RAW_DIR` to its data directory and omit the download steps. The original execution used the local copy.

```sh
set -e
export FRANK_RAW_DIR="$(mktemp -d)"
source_url=https://raw.githubusercontent.com/artidoro/frank/80a88fb12cc0bfc17ff6ee2c5ebb0c4f4dd8a5f4/data
curl --fail --location "$source_url/benchmark_data.json" --output "$FRANK_RAW_DIR/benchmark_data.json"
curl --fail --location "$source_url/human_annotations_sentence.json" --output "$FRANK_RAW_DIR/human_annotations_sentence.json"
cd experiments/134_separate_selection_and_recalibration_pass_rate_start_25Dec2026
python3 -B run134.py
shasum -a 256 results134.json
python3 -B -m pytest -q -p no:cacheprovider test134.py
```

[The script](run134.py) checks both source file hashes, joins by task identifier, verifies article and summary hashes, and reconstructs individual factuality votes. It writes aggregate results only. The full run replaces `results134.json`. [The tests](test134.py) include a separate scalar calculation on each panel. Supplying the FRANK directory enables all six tests.

In the anonymous supplement use `cd experiments/exp134` instead. To reproduce only HelpSteer without the public FRANK files, run `python3 -B run134.py --helpsteer-only`. This writes `partial134.json` and omits the nine-comparison adjustment.
