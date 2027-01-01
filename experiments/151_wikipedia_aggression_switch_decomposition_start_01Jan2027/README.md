# Experiment 151 · Why the Wikipedia aggression selectors nearly tied · 01-01-2027

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/151_wikipedia_aggression_switch_decomposition_start_01Jan2027/README.md>

**TLDR:** This diagnostic advances the project's evaluation-time judge-selection goal by measuring how often selection by a proper score changed the judge chosen by mean squared error and how much those changes mattered on the fixed test set.

The [analysis protocol](PROTOCOL.md) defines the aggregate-only comparison and the counterfactual.

## Run offline

From the repository root, use Python 3.10 or later with the standard library.
The source is read straight from the pinned Git commit, so a sparse checkout
needs no Experiment 149 files in the working tree.

```sh
wave_dir=experiments/151_wikipedia_aggression_switch_decomposition_start_01Jan2027
source_commit=b84b1dbd6ed85987dbaf253bc6b695b32f5d3bf3
source_file=experiments/149_wikipedia_aggression_ordinal_selection_start_30Dec2026/results.json
git show "$source_commit:$source_file" | python3 -B "$wave_dir/analyze.py" | diff -u "$wave_dir/diagnostic.json" -
python3 -B -m unittest discover -s "$wave_dir" -v
(cd "$wave_dir" && lean Certificate.lean)
```

A zero exit from `diff` reproduces the [exact aggregate output](diagnostic.json).
The Python suite runs 13 tests, including exhaustive comparisons on 3,180
synthetic table, skill and eligibility combinations. The optional local Lean
4.36.0 check uses only the bundled standard library and checks 9 declarations.
The [compiler receipt](lean-check.txt) records their axioms.

Start with the [results and interpretation](results.md). Decimal numbers there
are rounded for readability. The machine-readable output retains exact
rational values and both revised tables. In the move lists, judge indices
start at zero and refer to the recorded roster order.
