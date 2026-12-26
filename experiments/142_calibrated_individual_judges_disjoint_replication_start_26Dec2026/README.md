# Does distributional selection help after matched calibration? 12-26-2026

**Doc link** [Experiment 142](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/tree/main/experiments/142_calibrated_individual_judges_disjoint_replication_start_26Dec2026)

**TLDR** This experiment tests the evaluation goal by choosing among four individually prompted judges by a proper score, correlation or squared mean error after identical calibration. It uses disjoint human prompts and checks a budget-matched constant.

Use [Experiment 138](../138_full_text_individual_judges_start_26Dec2026/README.md) for the pinned NVIDIA HelpSteer2 source, attribution (Wang and colleagues, 2024, Creative Commons Attribution 4.0), revision, model sources, dependencies and setup. No human votes are changed. We select and resplit examples. Only upload items.jsonl to the inference workspace. Source text and vote files stay outside Git. See the [protocol](PROTOCOL.md) and [dated study record](https://docs.google.com/document/d/14yp9AFjen82V4WVoXqbPdPKo5i_4YB9FUvWEQANpc7o/edit).

## Reproduce the registered comparison

Run from this directory with Python 3.11 and NumPy 2.2.6. The independent replay also requires SciPy. Set RAW to the three source files' directory, DATA to a restricted directory outside the repository, and OUT to a fresh output directory. Use the frozen predictions for exact reproduction. A new forward pass can produce different probabilities even with the same model.

~~~sh
python3 prepare142.py --source "$RAW" --out "$DATA"
python3 analyze142.py lock --data "$DATA" --pred predictions --out "$OUT"
cmp "$OUT/lock.json" lock.json
python3 analyze142.py score --data "$DATA" --pred predictions --out "$OUT"
cmp "$OUT/scores.json" scores.json
python3 replay142.py --data "$DATA"
~~~

For fresh inference use the four corresponding weight directories (00, 06, 07, 09) from Experiment 138. Set WEIGHTS to their parent and NEW to an unused directory. Supply the same NVIDIA RTX A4000, PyTorch 2.10.0+cu128 and Transformers 5.27.1 for the closest reproduction.

~~~sh
for i in 0 6 7 9; do
    b=8
    if [ "$i" = 9 ]; then b=2; fi
    python3 predict142.py "$i" --weights "$WEIGHTS" --items "$DATA/items.jsonl" --out "$NEW" --device cuda --batch "$b" --threads 4
done
~~~

See the [reported results](results.md), [reading guide](HOW_TO_READ_RESULTS.md), [independent replay receipt](replay_receipt.txt) and [hardware batch analysis](BATCH_QA.md).
