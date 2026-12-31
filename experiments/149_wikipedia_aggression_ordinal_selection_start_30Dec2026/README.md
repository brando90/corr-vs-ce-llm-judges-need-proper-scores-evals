# Wikipedia Talk aggression and judge selection (12-30-2026)

**Goal.** Test whether evaluating ordinal forecasts with the normalized ranked probability score improves judge choice over expected-grade error, with correlations as diagnostics and equal calibration for every judge.

As of 12-31-2026, see the [frozen plan](PREREG.md), [live results](results.md) and [checkpoint](CKPT_wave4.md).

## Reproduce the measurements (12-31-2026)

The [pre-data Git commit](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/commit/b92fe128c6a5d19c17f366acc4fb14f149d4c1da) preceded the pilot. The [size decision](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/commit/eec269e395fcfb4d477e848bf95e1e2e4a035b8e) preceded the main forecasts. The first source digest has one redundant leading zero. Its integer value matches the 64-digit digest in both receipts. The frozen files are unchanged.

From this folder, use Python 3.11.6 with NumPy 2.2.6, pandas 2.3.3, SciPy 1.16.3, scikit-learn 1.8.0rc1 and threadpoolctl 3.6.0. The archive includes all digit logits. Keep the source text and human ratings in a private directory. Numerical tolerances across libraries can affect the last digits.

```bash
set -e
work=$(mktemp -d)
for id in 7038038 7394506 7394542; do
    curl -fLsS "https://ndownloader.figshare.com/files/$id" -o "$work/$id.tsv"
done
python3 -m pytest -q test_selection149.py
for stage in pilot main; do
    python3 prepare.py "$work" "$stage" --out "$work"
    cmp "$work/${stage}_receipt.json" "${stage}_receipt.json"
    python3 analyze.py "$work" "$stage" --out "$work/$stage.json"
done
cmp pilot.json "$work/pilot.json"
cmp results.json "$work/main.json"
python3 verify149.py "$work"
```

For a new inference reproduction use the model snapshots and exact settings in the plan. On the preflighted cluster, place only the prepared stage input, matching receipt, plan and inference scripts in a fresh directory. Run `bash launch.sh STAGE PYTHON GPU0 GPU1 GPU2 GPU3` with four idle devices. Alternatively call `batch.sh` for one roster index at a time as in the launcher. Each invocation checks occupancy, bounds execution and releases its worker on exit. Neither script starts a server. Keep archived outputs intact.
