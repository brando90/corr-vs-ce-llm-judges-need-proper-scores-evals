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
python3 -B "$wave_dir/test_switch_certificate.py" | diff -u "$wave_dir/numerical-check.txt" -
python3 -B -m unittest discover -s "$wave_dir" -v
(cd "$wave_dir" && lean Certificate.lean)
```

A zero exit from `diff` reproduces the [exact aggregate output](diagnostic.json).
Run this suite in its own Python process so the local `analyze.py` is used.
The 15 tests include exhaustive comparisons on 3,180 synthetic table, skill
and eligibility combinations. The local Lean 4.36.0 check uses only the
bundled standard library. The [compiler receipt](lean-check.txt) records the
axioms for all nine declarations in [Certificate.lean](Certificate.lean).

**01-01-2027 · Additional numerical checks.** The [seeded search](test_switch_certificate.py)
uses exact integers and seed `20270101`. Its [saved output](numerical-check.txt)
covers 20,000 cases for `net_pair`, `best_replacement`, `cutoff_bound` and
`budget_bound`, including 99,982 individual checks of `group_bound`.
The list inequality uses signed cutoffs. Replacing the actual edit count by
an upper budget requires a nonnegative cutoff. The tests include a counterexample
to dropping that condition. The script also reconstructs the four Wikipedia
bounds and witness checks from the aggregate diagnostic. These checks were
added after the original analysis and before rerunning the Lean verification.

Start with the [results and interpretation](results.md). Decimal numbers there
are rounded for readability. The machine-readable output retains exact
rational values and both revised tables. In the move lists, judge indices
start at zero and refer to the recorded roster order.
