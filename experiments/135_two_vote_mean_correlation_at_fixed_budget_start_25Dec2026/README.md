# Correlation with two-vote means at a fixed budget (12-25-2026)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/135_two_vote_mean_correlation_at_fixed_budget_start_25Dec2026/README.md>

**TLDR:** Experiment 135 tests whether evaluation-time judge selection by proper score on 100 singly rated items improves held-out loss over correlation with two-vote means on 50 items.

As of 12-25-2026 this is an exploratory reanalysis of the same frozen forecasts and previously examined ratings as Experiment 134. The [protocol](PROTOCOL.md) fixes the comparison before execution. No training, recalibration or new ratings.

[Results](results.md) · [Reading guide](HOW_TO_READ_RESULTS.md) · [Full estimates](results135.json) · [Google results document, 12-25-2026](https://docs.google.com/document/d/1af3MwHGg39cnNmz0AlImWN6hjuOTVz6n6PErXg2lFLo/edit)

## Independent reproduction

Use Python with NumPy, SciPy and pytest. The [analysis](run135.py) reuses [Experiment 134](../134_separate_selection_and_recalibration_pass_rate_start_25Dec2026/run134.py), its frozen [reference results](../134_separate_selection_and_recalibration_pass_rate_start_25Dec2026/results134.json), the [Experiment 133 helpers](../133_mean_error_vs_distribution_with_matched_recalibration_start_25Dec2026/run133.py), and the Experiment 112, 113 and 117 manifests and forecasts.

From the repository root, run the following commands. The first step downloads [the two public FRANK files](https://github.com/artidoro/frank/tree/80a88fb12cc0bfc17ff6ee2c5ebb0c4f4dd8a5f4/data) outside Git. If those files are already available locally, set `FRANK_RAW_DIR` to their directory and skip the two downloads. The original runs used a local copy.

```sh
set -e
export FRANK_RAW_DIR="$(mktemp -d)"
source_url=https://raw.githubusercontent.com/artidoro/frank/80a88fb12cc0bfc17ff6ee2c5ebb0c4f4dd8a5f4/data
curl --fail --location "$source_url/benchmark_data.json" --output "$FRANK_RAW_DIR/benchmark_data.json"
curl --fail --location "$source_url/human_annotations_sentence.json" --output "$FRANK_RAW_DIR/human_annotations_sentence.json"
cd experiments/135_two_vote_mean_correlation_at_fixed_budget_start_25Dec2026
python3 -B run135.py
shasum -a 256 results135.json
python3 -B -m pytest -q -p no:cacheprovider test135.py
```

In the anonymous supplement, use `cd experiments/exp135`. The full command replaces `results135.json`. Running `python3 -B run135.py --helpsteer-only` without the raw FRANK files writes `partial135.json` and omits the six-comparison adjustment. [The tests](test135.py) use the full report and require the FRANK files for the FRANK scalar replay.
