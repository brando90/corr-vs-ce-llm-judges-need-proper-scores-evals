# Reading the judge deployment decision (12-26-2026)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/137_cross_validated_constant_fallback_start_26Dec2026/HOW_TO_READ_RESULTS.md>

**TLDR:** As of 12-26-2026 the [results](results.md) ask when a team should decline the judge it selected. One hundred validation votes pay for selection, any calibration and the fallback decision. All four datasets have prior exposure.

## What the keys mean

In [results137.json](results137.json), each panel records its own split and source counts. The `policies` keys specify raw or calibrated forecasts and the selection rule. We exhaustively searched the frozen pool on the same 100 individual votes. The suffix `_fallback` means using a constant whenever the chosen judge failed to improve on the constant's out-of-fold loss. Without that suffix the chosen judge was always used. The `constant` policy uses only validation vote frequencies.

- `loss` gives held-out normalized ranked probability score (RPS). Average the squared error of cumulative probabilities over nonterminal cutpoints for one vote, then average within item, across items equally, and across draws. Lower is better on [0, 1].
- `skill_sp` gives 100 times the fraction of mean constant loss saved, with zero matching the constant. `target_gain_sp` uses the comparator's test loss minus the calibrated RPS selector's test loss with fallback, multiplied by 100 and divided by the constant's test loss. Positive favors that target. Only the five comparators in `primary` on each panel enter the 20-test Holm family.
- `auc` gives the area under the receiver operating characteristic curve for the event defined in the [protocol](PROTOCOL.md). Each item's fraction of votes for and against the event provides its positive and negative weights. The score ranges from 0 to 1, higher better. A constant gets 0.5. `pass_error_pp` gives mean absolute error of the predicted event rate in percentage points. Lower is better.
- `deployed` counts uses of any judge. `retention` divides by 2,000. `fallback` counts uses of the constant. Judge and calibration map counts follow the arrays `judges` and `grid`, with identity first. The diagnostics count refits for every candidate, including candidates never deployed.
- `deployed_worse_than_constant` and `rejected_better_than_constant` count each type of deployment mistake against the realized test loss of the same-budget constant. Switching counts compare the indicated selector with RPS selection within the same calibration and fallback conditions. A selected judge can change even when both rules fall back to the constant.

The paired 95% percentile intervals use 10,000 whole-test-group resamples. Group copies retain multiplicity and items have equal weight. Interpret intervals conditional on this one split and the same 2,000 validation draws. Event metrics and counts are descriptive. Reusing test items across draws gives no new independent test data.
