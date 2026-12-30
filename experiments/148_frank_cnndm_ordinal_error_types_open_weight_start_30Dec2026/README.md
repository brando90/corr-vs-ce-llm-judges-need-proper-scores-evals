# Experiment 148 · Error categories in FRANK news summaries

As of 12-30-2026 this experiment tests whether choosing a judge by a proper score improves held-out individual-rating forecasts beyond mean squared error or correlation. See the [frozen plan](PREREG.md) and [results](results.md).

## Reproduce the analysis

Use Python 3.11, NumPy 2.2.6, SciPy 1.16.3, scikit-learn 1.8.0rc1 and threadpoolctl 3.6.0. Run from this folder. Keep private working files outside the checkout. The forecast records contain hashed task IDs, token counts and digit logits only.

```bash
work=$(mktemp -d)
source_url=https://raw.githubusercontent.com/artidoro/frank/80a88fb12cc0bfc17ff6ee2c5ebb0c4f4dd8a5f4/data
for f in human_annotations_sentence.json benchmark_data.json; do
  curl -fsSL "$source_url/$f" -o "$work/$f"
done
python3 prepare.py --raw "$work" --manifest ../109_*/manifest/task_manifest.jsonl.gz --out "$work" > "$work/receipt.json"
cmp data_receipt.json "$work/receipt.json"
python3 analyze.py --labels "$work/labels.jsonl" --forecasts forecasts --out "$work/replay.json"
cmp results.json "$work/replay.json"
python3 -m pytest -q test_analysis148.py test_integrity148.py
```

For optional inference on a prechecked idle device, use PyTorch 2.7.0+cu126 and Transformers 4.55.4. Cache the pinned snapshots in a standard Hugging Face hub directory. Run the following once per zero-based model index, setting GPU, INDEX and HUB first. Use a fresh output directory. The bounded runner requires GNU timeout and nvidia-smi. Floating-point kernels may differ across hardware. Use the archived logits to reproduce the reported selection results.

```bash
bash batch.sh "$GPU" "$INDEX" "$(command -v python3)" "$work/prompts.jsonl" "$work/new_forecasts" "$HUB"
```
