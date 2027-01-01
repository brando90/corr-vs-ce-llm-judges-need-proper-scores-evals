# Experiment 151 · Post hoc analysis protocol · 01-01-2027

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/151_wikipedia_aggression_switch_decomposition_start_01Jan2027/PROTOCOL.md>

**TLDR:** Lock the switch accounting and redistribution calculation before running either on the published aggregates. The one-point target comes from Experiment 149.

## Source and checks

Use only `experiments/149_wikipedia_aggression_ordinal_selection_start_30Dec2026/results.json` from commit `b84b1dbd6ed85987dbaf253bc6b695b32f5d3bf3` as the computational input. Its paired table has normalized ranked probability score (nRPS) winners on rows and expected-grade mean squared error (MSE) winners on columns. The original report supplies study context.

Require a square four-judge table of nonnegative integer counts in recorded roster order and reconcile both marginals against the saved selection counts. Check the diagonal and favorable and unfavorable disagreements against the saved totals. Define fixed test skill as 100 times one minus the judge's held-out nRPS risk divided by the calibration constant's held-out risk. The estimand is the average selected skill for nRPS minus the average selected skill for MSE across all 20,000 shared voting panels, using the same test data and fixed calibration for both. A positive difference favors nRPS. Check the two reconstructed risks, their skills, and the contrast against the saved aggregates. Use exact rational arithmetic on the serialized decimal data, allowing a residual of at most 1e-12 in each check against a separately serialized floating-point aggregate.

For each ordered off-diagonal cell, multiply its count by the row judge's skill minus the column judge's skill and divide by 20,000. Report both directions for each unordered pair, gross positive contributions, gross losses as positive magnitudes, signed net count with its direction, and signed net contribution. Reconcile the exact result with the difference of the two reconstructed selection skills. Keep the original simultaneous confidence interval. Panel overlap prevents treating those counts as independent observations. This diagnostic has no new interval or hypothesis test.

## Fixed-skill counterfactual

Keep the MSE choices, the number of panels and the four test skills fixed. The cost is the number of individual panels whose nRPS winner changes, counted once per panel. Allow any roster judge as a replacement. Find the integer minimum needed to raise the total contrast from its observed value to at least +1 skill point, weighted over all panels. Also calculate the largest possible gain if edits are restricted to panels where the rules originally disagreed. In either case, eligibility refers to the original panel cell.

For each eligible panel, the greatest available improvement comes from replacing its current nRPS winner by a judge with maximum fixed test skill. Choose the first such judge in recorded roster order. Group eligible panels by source cell, take improvements in descending order, break equal improvements in row-then-column order, and take the fewest panels needed in the last group. Record the exact maximum at one fewer edit, the achieved value, and the maximum if all eligible panels changed. Check the revised table against the old MSE marginal and each cell's available panel count. Independently enumerate all choices, including non-best replacements, on tiny synthetic fixtures and compare the resulting budget frontiers and minimum edit counts. Include zero edits, ties, exact thresholds and unattainable targets.

The counterfactual assumes unrestricted reassignment within its declared cells and uses test skills as an oracle. It only establishes feasibility in the aggregate table. We do not observe which validation panels could produce the replacement choices, how those choices would co-vary across overlapping panels, or how skills transfer to new comments, annotators, judges or model answers. No ratings, forecasts, or new held-out scores enter the analysis. Experiment 150 remains behind its existing source and independent pilot gates.
