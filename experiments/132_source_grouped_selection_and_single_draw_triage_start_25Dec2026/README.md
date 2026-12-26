# Source-disjoint judge selection and single-draw triage (12-25-2026)

**Doc link** [Experiment 132](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/tree/main/experiments/132_source_grouped_selection_and_single_draw_triage_start_25Dec2026)

**TLDR** This tests whether choosing a judge by a proper score at evaluation time still helps on unseen source headlines, and whether one validation sample can guide that choice.

As of 12-25-2026, both datasets and earlier results were seen. [Protocol](PROTOCOL.md) fixes the new analyses before execution. The live paper and anonymous package depend on this directory.

## Reproduce from the repository root

Use Python 3.11 with NumPy 2.2.6, SciPy 1.16.3 and pytest. The scripts read only the frozen inputs in Experiments 94, 116 and 117 and write their receipts here. The first command below changes into this directory.

```sh
cd experiments/132_source_grouped_selection_and_single_draw_triage_start_25Dec2026
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
python3 run_a.py
python3 run_b.py
python3 combine.py
python3 -m pytest -q
```

[Results](results.md) include the [budget-matched baseline](BASELINE_PROTOCOL.md). The latter reruns A with an extra descriptive comparison without changing A's output.

[12-25-2026 replay record](REPLAY.md) covers the four original Experiment 94 panels and the restricted-data reruns of Experiments 99 and 100.
