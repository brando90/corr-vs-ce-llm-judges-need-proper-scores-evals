# Selecting individually prompted judges on HelpSteer2, 12-26-2026

**Doc link** [Study record](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/tree/main/experiments/138_full_text_individual_judges_start_26Dec2026)

**TLDR** This experiment tests the project goal of choosing judges at evaluation time. It compares a proper score with correlation and mean error on fresh, full-text forecasts of individual human helpfulness ratings.

As of 12-26-2026, the [protocol](PROTOCOL.md) and scripts fix the estimand, exclusions and roster before forecasting. The [preparation manifest](prep_manifest.json) distinguishes public data from fresh model predictions. See [results](results.md) and the [dated record](https://docs.google.com/document/d/14yp9AFjen82V4WVoXqbPdPKo5i_4YB9FUvWEQANpc7o/edit).

## Reproduction

Acquire NVIDIA [HelpSteer2](https://huggingface.co/datasets/nvidia/HelpSteer2/tree/990b2711a36180dd19d9c94b8627844866f8982a), Wang and colleagues, 2024, Creative Commons Attribution 4.0. Put train.jsonl.gz, validation.jsonl.gz and disagreements/disagreements.jsonl.gz under RAW. DATA must point outside this repository. Results use only the helpfulness votes. These human ratings are unchanged. We restrict the sample, resplit and compute forecasts.

Run from this directory with a new output directory and NumPy. Forecast replay requires PyTorch and Transformers. The archived forecasts avoid downloading model weights and are the reference for the fixed analysis.

```bash
python3 prepare.py --source "$RAW" --out "$DATA"
python3 partition.py "$DATA"
python3 analyze.py lock --data "$DATA" --pred predictions --out "$OUT"
cmp lock.json "$OUT/lock.json"
python3 analyze.py score --data "$DATA" --pred predictions --out "$OUT"
cmp scores.json "$OUT/scores.json"
```

For new inference, read the individual model cards in [roster order](roster.json) for the applicable terms, then run the following separately. Each model only sees the items file. No model executes code from the repository hosting its weights. Exact probabilities can differ across hardware and software. Analyze new probabilities in a new output directory and retain both versions.

```bash
python3 fetch.py "$WEIGHTS"
for i in {0..11}; do
  python3 predict.py "$i" --weights "$WEIGHTS" --items "$DATA/items.jsonl" --out "$NEW"
done
```

The [reading guide](HOW_TO_READ_RESULTS.md) explains all four primary comparisons and the descriptive analyses. Run `python3 replay.py --data "$DATA"` for a second implementation of the decisions and primary comparisons, then `python3 report138.py | diff - results.md` to verify the report.
