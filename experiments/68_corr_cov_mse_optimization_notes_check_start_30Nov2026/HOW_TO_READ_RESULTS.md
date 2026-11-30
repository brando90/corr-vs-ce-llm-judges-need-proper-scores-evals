# How to read the results of experiment 68

- **Data:** none. The numerical checks use random finite laws drawn with seed 20261130, plus a few hand-built exact examples. There are no train or test splits and no human ratings.
- **Metric:** each line of `numerics/output_run1.txt` reads PASS or FAIL for one mathematical statement. A "claimed-false" line passes when the counterexample is found. Quantities use exact rational arithmetic, except the square-root-based correlations, which use a tolerance of 1e-9.
- **Lean:** `lean/build_output_30Nov2026.txt` must end with "Build completed successfully". `lean/axioms_output_30Nov2026.txt` must list only `propext`, `Classical.choice` and `Quot.sound` for each of the 45 theorems.
- **Nothing is subtracted between methods, and no judge is trained or selected.**
