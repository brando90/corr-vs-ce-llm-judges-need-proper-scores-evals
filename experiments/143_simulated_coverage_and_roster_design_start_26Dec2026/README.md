# How many independent panels does a selection study need? 12-26-2026

**Doc link** [Design QA](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/tree/main/experiments/143_simulated_coverage_and_roster_design_start_26Dec2026)

**TLDR** This simulation tests the evaluation goal by measuring whether uncertainty in proper-score versus correlation selection can be understated when a study reuses judges across tasks or shares calls across test groups.

This is design work. No empirical result about how judges behave follows from it. It uses no ballots, frozen scores, language model calls or paid resources. It cannot count as a further human-data replication. The [protocol](PROTOCOL.md) defines the stress cases before execution. The [dated study record](https://docs.google.com/document/d/14yp9AFjen82V4WVoXqbPdPKo5i_4YB9FUvWEQANpc7o/edit) separates these from the evidence in the manuscript.

## Reproduction

Python 3.11.6 with NumPy 2.2.6 and SciPy 1.16.3. The [results](results.md) give all design settings and [numerical checks](verification.txt). Run from this directory.

~~~sh
python3 simulate.py | cmp - simulation.json
python3 verify_split.py
python3 verify_grid.py
python3 report.py | diff - results.md
~~~
