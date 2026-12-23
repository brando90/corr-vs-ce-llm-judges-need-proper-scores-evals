# Experiment 123: Rater-Corruption Breakdown & Uncertainty-Gated Selective Escalation AURC

**Date started:** 2026-12-23
**Status:** Exploratory / post hoc (prior exposure — see `CORRECTIONS_round14_2026-12-23.md`)
**Round 14 corrections:** 2026-12-23 (see `CORRECTIONS_round14_2026-12-23.md`)

## How This Tests the Project Goal

The project goal (root `README.md`) is an argument, theory, and evidence for using **proper scores at evaluation time, not correlation**, to choose LLM judges. This experiment tests deployment robustness of proper-score selection:

- **123A (corruption breakdown):** Tests whether proper-score selection (Top-1 Proper, Simplex-J-Shrink) retains its advantage over correlation-based selection (Spearman, Pearson) when a fraction η of validation votes are corrupted (uniform spammer, midpoint clicker, contrarian flip).
- **123B (selective escalation):** Tests whether ranking items by Bayes self-expected ordinal uncertainty U_RPS (Lean-proved in Exp 122A) identifies items where oracle plug-in replacement reduces proper risk more than random selection.

## Data and Splits

- **Pools:** 7 strictly distinct primary multi-rater corpora (Exp 94 Humicroedit, SBIC, DynaSent R1/R2; Exp 112b HelpSteer2 F6; Exp 113A FRANK CNN/DM F6; Exp 117 HelpSteer3-Preference F6).
- **Prior exposure:** All 7 corpora were used in earlier experiments. Results are **post hoc**, not preregistered.
- **Split unit:** Item clusters (no cluster in both validation and test within a split).
- **Budget:** n=100 validation votes, 80 outer bootstrap replicates × 5 inner splits.
- **Uncertainty:** 80 outer replicate means — **below** the repo's 1,000-draw confirmatory standard. Intervals are exploratory.

## Metric Definitions and Directions

| Metric | Definition | Range | Better |
| --- | --- | --- | --- |
| **nRPS** (normalized Ranked Probability Score) | Mean over K−1 thresholds of squared CDF error | ≥ 0 | Lower |
| **Skill points (sp)** | 100 × (metric_A − metric_B) / clean_test_base_rate_nRPS | ℝ | Depends on subtraction order |
| **AURC** | Unweighted mean of portfolio risk over α ∈ {0.0, 0.1, ..., 0.5} (NOT trapezoidal integral) | ≥ 0 | Lower |
| **U_RPS** (self-uncertainty) | (1/(K−1)) Σ_{c<K−1} F_c(q)(1 − F_c(q)) | [0, 0.25] | Higher = more uncertain |

**Subtraction order (Part A):** `sp = 100 × (test_r[correlation-selected] − test_r[proper-selected]) / base`. **Positive sp means proper-score selection is BETTER** (correlation selector has higher test nRPS).

**Subtraction order (Part B AURC):** `sp = 100 × (aurc[other] − aurc[proper]) / base`. **Positive sp means proper selector has LOWER AURC (better).**

**Subtraction order (Part B within-judge):** `sp = 100 × (random20_risk − urps20_risk) / base`. **Positive sp means U_RPS-gated escalation is BETTER than random.**

## Critical Scope Clarifications (Round 14)

1. **Base forecast is test-plug-in:** The sp denominator uses `H[test_idx].mean(axis=0)` fit on and evaluated against the same test items. All sp values are **test-plug-in descriptive**, not out-of-sample deployment estimates.
2. **Escalation is oracle plug-in sensitivity:** "Escalation" replaces forecasts with `self_uncertainty(H)` (plug-in self-uncertainty of the empirical human histogram) and scores against the same finite panel. No new human data was collected. This is **oracle plug-in sensitivity**, not realized human-in-the-loop escalation.
3. **Corruption η is a selection probability:** The realized changed-vote fraction is binomial with mean η, not exactly η.
4. **AURC is an unweighted six-endpoint mean**, not a trapezoidal integral.

## Key Results (see `RESULTS.md` for full tables; see `CORRECTIONS_round14_2026-12-23.md` for required context)

- **123A:** Top-1 Proper retains 0/7 CIs < 0 vs. Spearman through 30% uniform/midpoint corruption; first reversal (1/7 CI < 0) at 30% contrarian flip. Simplex-J-Shrink stays 0/7 across all modes.
- **123B:** Top-1 Proper beats Spearman/Pearson on selective AURC (+11.48/+9.93 sp); Simplex-J wins 7/7 corpora vs. Spearman (+14.59 sp); U_RPS-gated 20% escalation beats random 20% by +4.14 sp within Top-1 Proper.

## Files

| File | Description |
| --- | --- |
| `PROTOCOL.md` | Round 13 protocol (frozen; post hoc — see corrections) |
| `RESULTS.md` | Round 13 results (frozen; see corrections for required context) |
| `CORRECTIONS_round14_2026-12-23.md` | **Round 14 corrections and disclosures (read first)** |
| `HOW_TO_READ_RESULTS.md` | Guide to interpreting all result files |
| `scripts/run_exp123.py` | Analysis script |
| `tests/test_exp123_guards.py` | Pytest guards (4/4 pass) |
| `results/exp123_results.json` | Frozen Round 13 raw results |
