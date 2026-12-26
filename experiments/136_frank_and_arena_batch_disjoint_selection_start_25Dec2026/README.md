# Keeping judge batches together during selection (12-25-2026)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/136_frank_and_arena_batch_disjoint_selection_start_25Dec2026/README.md>

**TLDR:** Experiment 136 tests whether selecting a judge by proper score at evaluation time improves on correlation when validation and test share neither the source item nor the elicitation batch.

As of 12-25-2026 this is exploratory. [The protocol](PROTOCOL.md) fixes a feasibility audit of four panels, separate FRANK strata and a conditional Chatbot Arena analysis using local data. Earlier results are known. No new forecasts or human ratings are collected.

[Results](results.md) · [Reading guide](HOW_TO_READ_RESULTS.md) · [Aggregate results and input hashes](results136.json) · [Google results document, 12-25-2026](https://docs.google.com/document/d/1af3MwHGg39cnNmz0AlImWN6hjuOTVz6n6PErXg2lFLo/edit)

## Reproduce the full analysis

The script imports Experiment 134 and its Experiment 133 dependency. Keep the original manifests and forecasts from Experiments 112, 113, 114 and 117, including the incomplete judges and Experiment 114's sample audit. Use Python with NumPy, SciPy, PyArrow and pytest. From the repository root, these commands retrieve the pinned public releases outside Git. Allow about 1.6 GB for Arena alone. If both snapshots are already available, set the two environment variables to their directories and omit the download steps.

```sh
set -e
export FRANK_RAW_DIR="$(mktemp -d)"
export ARENA_RAW_DIR="$(mktemp -d)"
frank=https://raw.githubusercontent.com/artidoro/frank/80a88fb12cc0bfc17ff6ee2c5ebb0c4f4dd8a5f4/data
for name in benchmark_data.json human_annotations_sentence.json
do
  curl --fail --location "$frank/$name" --output "$FRANK_RAW_DIR/$name"
done
arena=https://huggingface.co/datasets/lmarena-ai/arena-human-preference-140k/resolve/6322995ab34d7c2693e3f47dd13fa5caa0789a74/data
mkdir -p "$ARENA_RAW_DIR/data"
for i in 0 1 2 3 4 5 6
do
  name="train-0000${i}-of-00007.parquet"
  curl --fail --location "$arena/$name" --output "$ARENA_RAW_DIR/data/$name"
done
cd experiments/136_frank_and_arena_batch_disjoint_selection_start_25Dec2026
python3 -B run136.py
shasum -a 256 results136.json
python3 -B -m pytest -q -p no:cacheprovider test136.py
```

Use `cd experiments/exp136` for the anonymous package. The [analysis](run136.py) reconstructs Arena orientation and votes in memory, checks every selected prompt and both conversation hashes, and verifies the original whole-table label digest. It writes only aggregates and input hashes. Omitting `ARENA_RAW_DIR` writes a separate `partial136.json` without Arena outcomes. The [tests](test136.py) need both sources and the full results. The original runs used local snapshots.
