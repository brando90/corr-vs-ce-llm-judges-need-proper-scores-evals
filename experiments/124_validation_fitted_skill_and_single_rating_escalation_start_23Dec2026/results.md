# Results — Experiment 124

**Status: NO OUTCOMES EXIST YET.**

As of 23 Dec 2026 (revised after parent review), the preregistered analysis (`scripts/run_exp124.py`) has **never been executed**. No outcome data has been computed. This file is a placeholder that will be replaced with actual results only after:

1. The parent session reviews and commits the revised preregistration scaffolding.
2. `REGISTRATION.json` is created and committed (the two-step registration freeze).
3. The parent runs `python3 scripts/run_exp124.py`.

## What exists now (no outcomes)

| Artifact | Status |
| --- | --- |
| `scripts/pool_io.py` | Unchanged from original scaffolding (review fixes already applied) |
| `scripts/preflight_inputs.py` | Unchanged; computes input hashes only |
| `scripts/run_exp124.py` | **Revised** per parent review; **NEVER RUN** |
| `tests/test_exp124.py` | **Revised**: 64 tests, all passing, deterministic |
| `README.md` | **Revised** to match new design |
| `PROTOCOL.md` | **Revised** to match new design |
| `CKPT_validation_fitted_reanalysis.md` | **Revised** |
| `manifest/input_manifest.json` | From original preflight; pool_io.py unchanged so fingerprints should match |
| `REGISTRATION.json` | Not yet created (parent will create) |
| `results/primary_items.csv` | **Does not exist** |
| `results/secondary_replicates.csv` | **Does not exist** |
| `results/escalation_fixed_split.csv` | **Does not exist** |
| `results/exp124_results.json` | **Does not exist** |
| `results/run_receipt.json` | **Does not exist** |

## What will be reported (when outcomes exist)

### PRIMARY CONFIRMATORY (fixed split)

- **14 cells** (7 pools x 2 comparators), each with:
  - Completeness gate status (val items >= 100, test items >= 100, test clusters >= 50)
  - Mean per-item difference d (nRPS correlation-selected minus proper-selected)
  - Cluster-robust t test: t statistic, df, p-value, CR1 variance
  - 1,000-draw whole-cluster bootstrap 95% CI on the fixed test set
  - Holm-adjusted p-value (across all 14 cells)
  - Verdict: SUPPORTED / NOT_SUPPORTED / INCONCLUSIVE_LOW_COMPLETENESS / INCONCLUSIVE_TEST / INCONCLUSIVE_BOOTSTRAP
  - Significant negative flag
- **`primary_items.csv`**: per-item differences d_i with cluster IDs, test votes, and per-judge risks

### SECONDARY DESCRIPTIVE (stability analysis)

- 1,000 bootstrap/re-split/re-selection replicates per pool
- Valid/invalid counts, invalid reasons
- Percentile summaries (mean, sd, 2.5/97.5) of raw and skill-point differences
- **No p-values, no Holm, no verdicts**
- Explicit label: "not independent confirmatory draws"

### ESCALATION (fixed split, secondary descriptive)

- Per pool, per alpha (6 endpoints): uncertainty-ranked risk, exact random-k expectation, raw difference, skill difference, 1,000-draw cluster bootstrap CI
- AURC: six-endpoint descriptive mean
- **No Holm verdicts**

### Input report

- Complete-case counts, exclusion reasons, per-judge missing counts, fingerprints for all 7 pools

All numbers will name the data (held-out actual frozen votes on a fixed cluster-disjoint test split), the metric (normalized RPS, range [0,1], lower better), the subtraction order (correlation-selected minus proper-selected, positive favors proper), the uncertainty (cluster-robust t test + 1,000-draw whole-cluster bootstrap percentile 95% CI on the fixed test set), and how judges were chosen (validation-only selection, n=100 actual frozen votes).
