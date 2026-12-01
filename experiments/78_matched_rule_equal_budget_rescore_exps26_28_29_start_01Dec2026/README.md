# Experiment 78: Matched-Rule, Equal-Label-Budget, Accuracy-Included Re-Score of Experiments 26, 28, and 29

**Doc link:** <https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/main/experiments/78_matched_rule_equal_budget_rescore_exps26_28_29_start_01Dec2026/README.md>

**As of:** 12-01-2026. **Status:** Stage 1 pre-registration complete ([`PROTOCOL.md`](PROTOCOL.md) written before any analysis script or run; awaiting protocol commit before Stage 2 execution).

- **Question:** Does cross-entropy (`CE`, the log loss on individual human ratings) or the encoding-matched proper loss, used for fitting or training, beat `Pearson` fitting/training and continuous `Pearson-then-calibrate` when every dataset uses its label-encoding-matched strictly proper score (`multiclass Brier` and `CE` on unordered `ChaosNLI`; `normalized ranked probability score (RPS)` on ordinal `UNT` homework, `DICES-350/990`, and `HelpSteer2`), calibration labels count against the exact same total rating budget, and `accuracy` is reported alongside `Spearman` and `Pearson`?
- **Pre-registered protocol:** [`PROTOCOL.md`](PROTOCOL.md)
- **Planned outputs (Stage 2):** `results.md` (bottom line first; tables with `RPS`, `CE`, and total variation distance (`TVD`) first, then `Brier`, `Spearman`, `Pearson`, `accuracy`, `mean_bias`; caveats at end), `HOW_TO_READ_RESULTS.md`, `scripts/`, `tests/test_exp78.py`, `results/*.csv`, `figures/*.png` (`ax.grid(True)` on every axis).
- **Hardware & spend:** `skampere1.stanford.edu` CPU only; `$0.00` API spend.
