# Falling back to a constant on weak open-weight panels (12-26-2026)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/139_calibrated_fallback_on_weak_open_weight_judges_start_26Dec2026/README.md>

**TLDR:** Experiment 139 tests whether a proper score used at evaluation time to choose and accept a judge protects held-out human-rating forecasts when the eligible judges have historically struggled to beat a constant.

As of 12-26-2026 this is an exploratory extension of [Experiment 137](../137_cross_validated_constant_fallback_start_26Dec2026/README.md). It reuses the historical seven-judge panels on XSumFaith and FRANK. Chatbot Arena is a separate single-vote diagnostic. See the [protocol](PROTOCOL.md), [analysis](run139.py) and [results](results.md). No new forecast or label collection is required.

On FRANK, the calibrated selector outperformed the constant but the added fallback increased loss relative to always using the selected judge. On XSumFaith, the policy had higher mean loss than the constant. [Reading guide](HOW_TO_READ_RESULTS.md) · [Aggregate file](results139.json) · [Google results document, 12-26-2026](https://docs.google.com/document/d/14yp9AFjen82V4WVoXqbPdPKo5i_4YB9FUvWEQANpc7o/edit)

## Check the published aggregates

From this directory run `python3 -B test139.py` with Python 3.10 or later. The [portable tests](test139.py) require only the standard library and the original [aggregate file](results139.json). They check the file digest, panel sizes, losses, skills, deployment counts, the two Holm families and adverse results. They cannot recreate the underlying human votes, forecast files or bootstrap draws.

## Run inside the authorized archive

Use Python with NumPy and SciPy. The program reads the historical files in place. Set `ARCHIVE_ROOT` to the directory containing `exp99`, `exp100` and `exp109`. Set `SCRATCH` to a private writable directory and `PYTHON` to the Python interpreter for the analysis. Set `SCRIPTS` to the directory containing the five sibling code folders below. The repository's full numbered experiment folder names work as well, using the full folder name for the entry point.

| Isolated layout | Purpose |
|---|---|
| `exp139/run139.py` | Entry point, registered input checks, panels and multiple-testing families |
| `exp137/run137.py` | Validation, fallback, deployment and paired bootstrap |
| `exp132/run_a.py` | Module imported by Experiment 137. No Humicroedit data are needed |
| `exp134/run134.py` | Selection, intervals and shared helpers |
| `exp133/run133.py` | Calibration grid, fold sampler and Holm adjustment |

```sh
set -eu
umask 077
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
dest="$(mktemp -d "$SCRATCH/exp139.XXXXXXXX")"
for trial in 1 2
do
  "$PYTHON" -B "$SCRIPTS/exp139/run139.py" --root "$ARCHIVE_ROOT" --output "$dest/results139-$trial.json"
done
cmp "$dest/results139-1.json" "$dest/results139-2.json"
sha256sum "$dest"/results139-*.json
```

Every output path must be fresh. Only the aggregate result is intended for export. Keep text, task identifiers, individual labels, per-item predictions, logs and archive paths private. The numerical output contains whole-input digests, aggregate diagnostics and estimates. It contains no individual observations.

## Expected source files

- Under each experiment use the seven primary model files and their matching status files in `out_primary/`. XSumFaith also requires `OUT_SHA256SUMS_primary.txt` beside that directory.
- Experiments 99 and 100 need `private/items/items_inputs_analysis.jsonl.gz` and `private/items/human_counts_analysis.jsonl.gz`. The reader checks the registered digests before joining records.
- Experiment 109 uses the pinned `full_manifest.jsonl.gz` under `private/` and selects only its analysis rows. If that file is absent, the reader requires the single original `items_report_analysis.json` and the matching `items_inputs_analysis.jsonl.gz` and `items_human_analysis.json` in its directory. The fallback checks the build report and both checksums. The separate raw FRANK release is unnecessary.

The code was checked on synthetic fixtures in an isolated five-file layout. Those checks exercised all three readers, both FRANK layouts, repeated aggregate output, Holm adjustment, and rejection of a corrupted checksum or duplicate identifier. Synthetic fixtures provide no empirical results.
