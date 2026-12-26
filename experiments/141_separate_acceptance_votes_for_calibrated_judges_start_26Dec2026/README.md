# Reserving 40 of 100 votes to check the chosen judge (12-26-2026)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/141_separate_acceptance_votes_for_calibrated_judges_start_26Dec2026/README.md>

**TLDR:** Experiment 141 tests whether using a proper score on separate acceptance votes improves the evaluation-time decision to deploy a selected judge or a constant.

As of 12-26-2026 this is an exploratory analysis of six previously examined multi-vote panels. The [protocol](PROTOCOL.md) fixes 60 votes for selection and calibration and 40 votes from disjoint groups for acceptance. The two components must be joined before Holm correction.

[Results](results.md) · [Reading guide](HOW_TO_READ_RESULTS.md) · [Aggregate estimates](results141.json) · [Dated Google results document](https://docs.google.com/document/d/14yp9AFjen82V4WVoXqbPdPKo5i_4YB9FUvWEQANpc7o/edit)

Reserving acceptance votes lowered mean test loss on XSumFaith and raised it on the other five panels compared with using all 100 votes for both decisions. From this directory, run `python3 -B test_results141.py` to check the published aggregate file using only the Python standard library.

## Reproduce the full run

Use Python with NumPy and SciPy. From this folder set `FRANK_RAW_DIR` to the pinned public files described in [Experiment 137](../137_cross_validated_constant_fallback_start_26Dec2026/README.md). Keep its original input dependencies and the aggregate files from Experiments 137 and 139. Use a fresh scratch directory for outputs.

```sh
set -eu
umask 077
scratch="$(mktemp -d)"
python3 -B run141.py local --frank-dir "$FRANK_RAW_DIR" --output "$scratch/local.json"
```

An authorized archive custodian can run the private component inside the environment used for [Experiment 139](../139_calibrated_fallback_on_weak_open_weight_judges_start_26Dec2026/README.md). The isolated layout needs `exp132/run_a.py`, `exp133/run133.py`, `exp134/run134.py`, `exp137/run137.py`, `exp139/run139.py` and `exp141/run141.py` under the same parent directory. Set `ARCHIVE_ROOT` to the parent of the archived `exp100` and `exp109` directories and run from `exp141` with a fresh private output path.

```sh
python3 -B run141.py remote --root "$ARCHIVE_ROOT" --output "$scratch/remote.json"
```

Only the aggregate component may leave the archive. It contains panel-level estimates, intervals, unadjusted p-values and counts. It contains no resample vectors, item or source rows. Place that file alongside the local component. Back in the original experiment directory with the earlier published aggregates, run the command below.

```sh
python3 -B run141.py join --local "$scratch/local.json" --remote "$scratch/remote.json" --output "$scratch/results141.json"
```

Repeat with new filenames and compare bytes. The joined file gives the estimates and the single 18-comparison correction. Partial outputs cannot support a decision.

The generated fixture checks in `python3 -B test141.py` exercise group separation, agreement with Experiment 137's original 100-vote implementation, independent 60-vote selection and 40-vote acceptance calculations, direct scoring and the fallback tie rule. They require no human data.
