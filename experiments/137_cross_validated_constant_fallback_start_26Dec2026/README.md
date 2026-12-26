# When to deploy the selected judge (12-26-2026)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/137_cross_validated_constant_fallback_start_26Dec2026/README.md>

**TLDR:** Experiment 137 tests whether using a proper score at evaluation time to choose a judge and decide when to fall back to a constant improves held-out human-rating forecasts.

As of 12-26-2026 this is an exploratory reanalysis of previously examined Humicroedit, HelpSteer2, HelpSteer3 and FRANK panels. The [protocol](PROTOCOL.md) specifies the same 100 validation ratings for all policies. An explicit constant fallback allows a decision to deploy no judge. [Checkpoint](ckpt.md)

[Results](results.md) · [Reading guide](HOW_TO_READ_RESULTS.md) · [Complete estimates](results137.json) · [Dated Google results document](https://docs.google.com/document/d/14yp9AFjen82V4WVoXqbPdPKo5i_4YB9FUvWEQANpc7o/edit)

## Reproduce all four panels

Use Python with NumPy, SciPy and pytest. The [analysis](run137.py) checks the inputs against the earlier receipts from Experiments 132 and 134 and writes aggregates only. It imports the Humicroedit reader from Experiment 132, the grid and sampler from 133, and the panel readers and selection routine from 134. Keep the frozen inputs from 94, 112, 113 and 117 alongside these folders.

From the repository root, retrieve the [pinned public FRANK files](https://github.com/artidoro/frank/tree/80a88fb12cc0bfc17ff6ee2c5ebb0c4f4dd8a5f4/data) outside Git. If already available, set `FRANK_RAW_DIR` to their directory and skip the downloads. The original run used an existing local copy.

```sh
set -e
export FRANK_RAW_DIR="$(mktemp -d)"
source_url=https://raw.githubusercontent.com/artidoro/frank/80a88fb12cc0bfc17ff6ee2c5ebb0c4f4dd8a5f4/data
curl --fail --location "$source_url/benchmark_data.json" --output "$FRANK_RAW_DIR/benchmark_data.json"
curl --fail --location "$source_url/human_annotations_sentence.json" --output "$FRANK_RAW_DIR/human_annotations_sentence.json"
cd experiments/137_cross_validated_constant_fallback_start_26Dec2026
python3 -B run137.py
shasum -a 256 results137.json
python3 -B -m pytest -q -p no:cacheprovider test137.py
```

Use `cd experiments/exp137` for the anonymous package. The [tests](test137.py) replay all four panels with an independent direct calculation of the first sampled draw, including group-disjoint fitting, selection, deployment and individual test losses.
