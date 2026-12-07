# Experiment 78: Matched-Rule, Equal-Label-Budget, Accuracy-Included Re-Score of Experiments 26, 28, and 29

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/78_matched_rule_equal_budget_rescore_exps26_28_29_start_01Dec2026/README.md>

**As of:** 12-01-2026. **Status:** Stage 2 complete. Analysis run on `skampere2` CPU by Claude Opus 5.5 (Claude Code CLI, personal
lane, effort high), `$0.00` API spend, zero model calls. Results in [`results.md`](results.md); reading guide in
[`HOW_TO_READ_RESULTS.md`](HOW_TO_READ_RESULTS.md). Committed to main 12-01-2026.

**TLDR:** Experiment 78 ran as pre-registered apart from these deviations: (a) the pinned Exp 29 bundle SHA-256 (`301869bb...`)
is not reproduced (the rebuild gives `a3cd06c1...`, a last-bit float in `hs2.test_median_variance`), S3 ran behind
`scripts/check_exp29_bundle_equivalence.py`, and the S3 correlation and top-1 columns are not claimed to be bit-reproducible; (b) a
pre-registration design flaw: with `B_boot = 4000` the minimum p-value is 2/4001, so Holm in F1 and F4 cannot pass (smallest
attainable Holm p 0.175 in F1, 0.1025 in F4). The official verdict is **inconclusive at the pre-registered 4,000-draw
resolution**: the rule's output is that the result **does not support** the claim that CE training beats continuous
Pearson-then-calibrate at equal label budget (H78-2 and H78-3 are "fail, inconclusive"). That verdict is largely forced by the
design flaw: the 350-test (F1) and 205-test (F4) Holm families can never reach Holm p < 0.05. With adequate p-value resolution
(NOT pre-registered; 40,000-draw sensitivity analysis), the rule gives "supports only the small-budget / single-stage claim". In
that sensitivity analysis CE beats raw Pearson training in 160 of 161 settings (officially, at 4,000 draws, 36 of 161 pass) and
beats Pearson-then-calibrate at 8 to 32 ratings. At 64 or more ratings, Pearson-then-calibrate ties or wins (26 wins vs 17 for CE
of 108, mostly on DICES and MNLI-m; NOT pre-registered), and on the LoRA judges calibrated CE and calibrated Pearson tie in 45 of
47 settings. The H78-4 "fail" rests only on the 36 settings that passed the low-resolution Holm test.

- **Question:** Does cross-entropy (`CE`, the log loss on individual human ratings), or the encoding-matched proper loss, used for
  fitting or training, beat `Pearson` fitting/training and continuous `Pearson-then-calibrate`? The conditions are: each dataset is
  scored with its label-encoding-matched strictly proper score (`multiclass Brier` and `CE` on unordered `ChaosNLI`;
  `normalized ranked probability score (RPS)` on ordinal `UNT` homework, `DICES-350/990` and `HelpSteer2`), calibration ratings count
  against the same total rating budget, and `accuracy` is reported alongside `Spearman` and `Pearson`.
- **Pre-registered protocol:** [`PROTOCOL.md`](PROTOCOL.md) (committed in `e092800` before any analysis script existed).
- **Outputs:** [`results.md`](results.md) (bottom line first, then tables with ranked probability score (RPS), CE and total variation
  distance (TVD) first, then Brier, Spearman, Pearson, accuracy and mean bias; caveats at the end), `results/summary_tables.md`
  (generated tables), `results/*.csv` and `results/*.json`, `figures/fig1`-`fig4` (`ax.grid(True)` on every axis), `scripts/`, and
  `tests/test_exp78.py` (36 tests pass).
- **Deviations:**
  1. The rebuilt Experiment 29 bundle does not reproduce its pinned SHA-256 on this host; it differs in a last-bit float field only.
     Suite S3 ran behind a functional-equivalence gate that reproduces Experiment 29's committed scores
     (`results/exp29_bundle_equivalence.json`).
  2. The host was `skampere2`, not `skampere1`.
  3. A sensitivity analysis with adequate p-value resolution was added after the run and is labelled NOT pre-registered.
- **Reproduce:** see the commands in [`results.md`](results.md#traceability-every-number-above-comes-from-these-scripts-and-files).
