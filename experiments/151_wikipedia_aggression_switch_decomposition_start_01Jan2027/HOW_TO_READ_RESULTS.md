# Reading the selector switch tables · 01-01-2027

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/151_wikipedia_aggression_switch_decomposition_start_01Jan2027/HOW_TO_READ_RESULTS.md>

**TLDR:** Each matrix entry counts shared validation panels. Each skill contribution applies the same fixed held-out test score to the two choices, weighting the panel count by all 20,000 panels.

- The four calibrated judges were selected exhaustively on each 100-vote Wikipedia Talk aggression validation panel. Rows minimize normalized ranked probability score (nRPS) and columns minimize expected-grade mean squared error (MSE). See the original [selection and calibration settings](../149_wikipedia_aggression_ordinal_selection_start_30Dec2026/HOW_TO_READ_RESULTS.md).
- Both choices use nRPS on the same 1,536 held-out comments. This risk averages squared cumulative-probability errors against individual votes, weighted equally by comment. It ranges from 0 to 1, lower is better. A skill point is one percent of the fixed calibration constant's test risk. Positive differences favor the nRPS selector.
- In the [exact output](diagnostic.json), `count_b_to_a` is the number of panels where MSE chose B and nRPS chose A. `gross_loss` gives the magnitude of negative contributions. `net_count_b_to_a` subtracts the reverse count. `net_gain` for a pair is the sum of its signed contributions.
- The original simultaneous 95% interval resamples validation and test comments in 3,999 paired replicates and adjusts for two primary comparisons. The counterfactual keeps MSE choices and test skills fixed. Its edit limits refer to feasible count reallocations under those assumptions. Panel overlap and remaining exposure limits are described in [results.md](results.md).
