# Experiment 122: Lean J-Simplex Ambiguity, Argmin Bridge, Ordinal Psychometrics & Stacking Budget

**Date started:** 2026-12-23
**Status:** Exploratory / post hoc (prior exposure — see `CORRECTIONS_round14_2026-12-23.md`)
**Round 14 corrections:** 2026-12-23 (see `CORRECTIONS_round14_2026-12-23.md`)

## How This Tests the Project Goal

The project goal (root `README.md`) is an argument, theory, and evidence for using **proper scores at evaluation time, not correlation**, to choose LLM judges. This experiment tests that goal in three parts:

- **122A (Lean + numerics):** Proves the Krogh–Vedelsby ambiguity decomposition and Jensen convexity for ordinal nRPS on the J-judge simplex, providing the theoretical foundation for why proper-score ensemble combination reduces expected proper risk.
- **122B (selector shootout):** Compares ordinal nRPS against correlation-based selectors (Spearman, Pearson), psychometric selectors (weighted κ, Krippendorff's α, GRM-style discrimination), and another proper score (regularized CE) on held-out nRPS, W1, and Brier. Tests whether proper-score selection outperforms correlation-based selection.
- **122C (stacking):** Tests whether simplex-constrained proper-risk minimization (with shrinkage) outperforms top-1 proper selection at finite sample budgets.

## Data and Splits

- **Pools:** 12 Git-tracked multi-rater pools; `dedup_11` drops `exp112_helpsteer2_f5`; `primary_7` = 7 strictly distinct corpora.
- **Prior exposure:** All pools were used in earlier experiments (94, 96, 112, 112b, 113A, 116, 117, 118, 119, 120). Results are **post hoc**, not preregistered.
- **Split unit:** Item clusters (no cluster in both validation and test within a split).
- **Part B:** n=100 validation budget, 80 outer bootstrap replicates × 5 inner splits.
- **Part C:** n ∈ {15, 25, 50, 100, 200}, 50 outer replicates × 5 inner splits.
- **Uncertainty:** 80 outer replicate means (Part B) / 50 (Part C) — **below** the repo's 1,000-draw confirmatory standard. Intervals are exploratory.

## Metric Definitions and Directions

| Metric | Definition | Range | Better |
| --- | --- | --- | --- |
| **nRPS** (normalized Ranked Probability Score) | Mean over K−1 thresholds of squared CDF error; primary proper score | ≥ 0 | Lower |
| **Brier score** | Mean squared error of probability forecasts vs. one-hot outcomes | ≥ 0 | Lower |
| **W1** (1-Wasserstein) | L1 distance between CDFs | ≥ 0 | Lower |
| **Skill points (sp)** | 100 × (metric_alt − metric_nRPS) / base_rate | ℝ | Depends on subtraction order |

**Subtraction order (Part B):** `sp = 100 × (test_metric[alternative] − test_metric[nRPS]) / base`. **Positive sp means the alternative is WORSE than nRPS** (higher metric value = worse for proper scores). **Negative sp means the alternative is BETTER.**

**Subtraction order (Part C):** `sp = 100 × (test_r[top1] − test_r[method]) / base`. **Positive sp means the method is BETTER than top-1** (lower risk).

## Key Results (see `RESULTS.md` for full tables; see `CORRECTIONS_round14_2026-12-23.md` for required context)

- **122B nRPS:** nRPS selector has lower held-out nRPS than all comparators on average (positive sp for all alternatives), but only 1/12 reg-CE intervals are entirely above zero.
- **122B Brier (adverse, previously omitted):** Regularized CE has **lower** held-out Brier than nRPS (−0.69 sp all-12, −1.20 sp primary-7; negative = reg-CE better). One below-zero interval in each subset.
- **122C:** Simplex-J-Shrink achieves 0/12 CIs below zero at every budget n ∈ {15..200} vs. Top-1 Proper.

## Selector / Optimizer Details

- **ordinal_grm_discrimination:** Pooled cumulative binary-logit **common-slope proxy** (GRM-style), single slope shared across cutpoints, BFGS (gtol=1e-5, maxiter=40), λ=0.05 L2. **BFGS convergence unchecked**; optimizer-failure impact unknown. Not Samejima GRM category-likelihood MLE.
- **weighted_cohen_kappa:** Closed-form on rounded expected grades.
- **krippendorff_alpha_interval:** Closed-form two-coder interval α.
- **neg_reg_ce:** Closed-form regularized log-score (ε=0.01).
- **Simplex-J / Simplex-J-Shrink:** QP solve via `E119.solve_simplex_rps`; shrinkage γ_n = min(0.5, 10/n_used).
- **Convex-Top2:** Closed-form via `E119.closed_form_convex_top2_weight`.

## Lean Formalization (122A)

- File: `lean/SimplexArgmin122.lean`, toolchain `leanprover/lean4:v4.36.0`
- 7 declarations, 0 `sorry`, 0 `admit`, 0 custom axioms
- Axioms: only `propext`, `Classical.choice`, `Quot.sound`
- Round 14 receipt: `results/lean_check_122_report_round14_2026-12-23.json` (0 warnings)
- **Notation:** Lean uses K+1 categories / K thresholds; Python uses K categories / K−1 thresholds. Lean K = Python (K−1). See Correction 6.

## Files

| File | Description |
| --- | --- |
| `PROTOCOL.md` | Round 13 protocol (frozen; post hoc — see corrections) |
| `RESULTS.md` | Round 13 results (frozen; see corrections for required context) |
| `CORRECTIONS_round14_2026-12-23.md` | **Round 14 corrections and disclosures (read first)** |
| `HOW_TO_READ_RESULTS.md` | Guide to interpreting all result files |
| `lean/SimplexArgmin122.lean` | Lean 4.36.0 formalization |
| `scripts/run_exp122.py` | Part B & C analysis script |
| `scripts/numerical_check_122.py` | Round 14 numerical verification (independent exact fractions) |
| `tests/test_exp122_guards.py` | Pytest guards (4/4 pass) |
| `results/exp122_results.json` | Frozen Round 13 raw results |
| `results/lean_check_122_report.json` | Frozen Round 13 Lean receipt (has unused-Rhat warning) |
| `results/lean_check_122_report_round14_2026-12-23.json` | Round 14 Lean receipt (0 warnings) |
| `results/numerical_check_122_report.json` | Round 14 numerical receipt (latest) |
| `results/numerical_check_122_report_round13_frozen.json` | Frozen Round 13 numerical receipt |
| `results/numerical_check_122_report_round14_2026-12-23.json` | Round 14 numerical receipt (copy) |
