# Experiment 129: Symmetric Matched-Budget 2p Recalibration Shootout & Unconditional Selection Variance Decomposition

**Date:** `2026-12-25`  
**Status:** Complete (`post hoc`, exploratory; `$0.00` offline CPU; `3/3` pytest guards passing)

## Motivation
1. **Part A (`Exp 129A` — Closing `Exp 127B` / Table 31 asymmetry):** In `Exp 127B`, `Sp+2p` (Spearman selection + monotone 2-parameter cumulative-logit recalibration) was compared against `Top-1 Pr`, `Shrink`, and `Pr+1p` without `Pr+2p`, `Shrink+2p`, or `Pe+2p`. Part A evaluates all 10 symmetric pipelines on the exact same $n \in \{15, 25, 50, 100, 200\}$ single human ratings across `all_12`, `dedup_11`, and `primary_7` (`80 × 5` cluster-disjoint splits).
2. **Part B (`Exp 129B` — Closing `Exp 124` fixed-split CR1 variance tension):** `Exp 124` used one deterministic cluster-disjoint half/half split per corpus (yielding `HelpSteer3 F6 = +8.21` sp vs. `Exp 117`'s `+0.70` sp and `FRANK F6 = 0.00` tie vs. `Exp 113A`'s `+4.42` sp). Part B runs `200` independent cluster-disjoint splits under `Exp 124`'s exact primary protocol (read-only import of `experiments/124_*`, never modifying any file there) and decomposes single-split variance into between-split selection/split variance vs. within-split CR1 cluster-robust variance.

## Files
- `scripts/run_exp129.py` — Offline CPU runner (`$0.00`).
- `tests/test_exp129_guards.py` — Unit tests (`3/3` passing, including git check that `experiments/124_*` is untouched).
- `results/exp129_summary.json`, `results/exp129a_per_pool.csv`, `results/exp129b_variance_decomp.csv` — Saved results.
- `RESULTS.md` — Full tables and takeaways.
