# Experiment 98 primary analysis on CPU

Use this wrapper once after the registered forecast launcher has finished. The wrapper does no networking, forecasting or model loading. Its only analysis command runs the registered `scripts/run_exp98.py analyze` on a private copy of the pinned code. It uses two workers and leaves the registered seed, design, judge order, thresholds and bootstrap settings unchanged.

Set `REPO` to a checkout containing the registration scripts and the passed pilot result. Set `ITEMS` to the original CPU directory containing the frozen analysis inputs and human counts. Keep the counts on the CPU host. Set `PRIMARY` to the downloaded directory containing `STATUS`, `OUT_SHA256SUMS.txt` and `out_analysis/`. Use Python 3.10 or newer with NumPy and SciPy. Use a new private output path outside Git.

```sh
python3 -B -m unittest -v test_continue_primary.py
work=$(mktemp -d)/analysis
python3 -IB continue_primary.py --repo "$REPO" --items "$ITEMS" --primary "$PRIMARY" --work "$work"
```

A fresh work directory prevents overwriting or repeating a run at the same location. For a forecast audit alone append `--verify-only` and use a separate directory. No option launches an inference worker.

The wrapper verifies the launcher completion record and all 14 file hashes against the downloaded checksum manifest. It checks each judge, model revision, prompt hash, registration commit, completion status, resumed count, row IDs, task membership, probability support, token counts and candidate mass components. A passing pilot and all 21 registered elicitation cells are required before the script opens the CPU counts. If elicitation fails, preserve `validation.json` as an inconclusive result. No labels are scored.

The child process group has a two-hour timeout. Keep `analysis.log`, `validation.json`, `completed.json` and `results_primary/` for review. Check the actual verdict even if the process exited zero. A timeout or missing completion record leaves an incomplete run. Keep raw inputs, counts, forecasts and working directories outside Git. The downloaded hashes check file integrity. They rely on the provenance of the launcher's checksum manifest.
