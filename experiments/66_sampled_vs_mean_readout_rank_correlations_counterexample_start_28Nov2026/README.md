# Experiment 66: the sampled-versus-mean comparison holds for Pearson but not for Spearman or Kendall (11-28-2026)

**TLDR:** On a two-item law with exact fractions, a judge score drawn from the rating distribution p* has Pearson correlation 0.0092 with a fresh human rating, against 0.0958 for the item mean (the theorem: rho and the square root of rho, with rho = 1/109). For rank correlations the order flips: Spearman is +0.0357 for the draw and -0.1890 for the item mean, and Kendall's tau-b is +0.0323 against -0.1796. So the abstract sentence about a sampled draw must say "Pearson", and does. In 15 of 2,911 valid draws from a seeded search, the sampled score has the higher Spearman correlation (5 ties, 2,891 where it is lower). Nine tests pass and the script's output is identical on two runs. Status: numerically checked, Lean pending.

**Status:** results (CPU; $0; exact rational arithmetic on a finite law, no sampling of ratings, so no intervals). Not pre-registered: the counterexample was reported by an independent Fable 5.2 (max effort; model and effort self-reported, unverified) review of commit 918245c on 11-28-2026 and then recomputed here with a separate exact calculation; this folder was written afterwards. How to read the numbers: [`HOW_TO_READ_RESULTS.md`](HOW_TO_READ_RESULTS.md). Reproduce from the repository root: `python3 -I -B experiments/66_*/scripts/rank_correlation_counterexample.py` (exit code 0 when every check passes) and `python3 -B -m pytest -v -p no:cacheprovider experiments/66_*/tests`. Saved outputs: [`results/counterexample_output.txt`](results/counterexample_output.txt) and [`results/pytest_output.txt`](results/pytest_output.txt) (the pytest timing line differs between runs; everything else is identical).

## Why this folder exists

Commit `cad0664` changed the abstract sentence "has lower Pearson correlation with the human rating than a judge reporting each item's mean" to "correlates less with $Y$ than the item mean". The Pearson statement is a theorem; the shortened sentence reads as a statement about any correlation, and the abstract's first sentence and the audit speak of correlation in general (Pearson, Spearman and Kendall). The reviewer's counterexample, and this script, show the shortened sentence is false for rank correlations. The word "Pearson" is back in the abstract in the same commit that adds this folder.

## The law

Two items, each with probability 1/2. A human rating Y given the item is drawn from p*(. | item): item A always gives Y = 1; item B gives Y = 0 with probability 3/5 and Y = 3 with probability 2/5. Item means are 1 and 6/5; the within-item variance is positive for item B; rho = Var(item mean) / Var(Y) = 1/109, so the hypotheses of the abstract sentence (within-item ratings and item means vary) hold. Judge 1 outputs a draw S from p*(. | item), independent of Y given the item. Judge 2 outputs the item mean. Each correlation below is the population value between the judge's score and a fresh rating Y (computed on the exact joint law, not on a sample).

| Correlation with a fresh rating | Sampled score S | Item mean |
|---|---|---|
| Pearson | +0.0092 (= rho) | +0.0958 (= sqrt(rho)) |
| Spearman (Pearson correlation of mid-distribution ranks) | +0.0357 | -0.1890 |
| Kendall tau-a | +0.0200 | -0.1000 |
| Kendall tau-b | +0.0323 | -0.1796 |

The mechanism: the item-mean judge scores item B (the higher mean) above item A. Item B then produces a rating below item A's constant 1 with probability 3/5 and above it with probability 2/5. Ranks count only the order, so the item mean points the wrong way; Pearson also counts the size of the rating 3, which is far above 1, so it stays positive.

## What is and is not claimed

- Pearson: sampled score r = rho and item mean r = sqrt(rho) hold for every finite law with positive between-item and positive within-item variance; the script checks the covariance identities and the strict ordering exactly, on 393 of 400 seeded random finite laws that have positive variances (the other seven have no between-item variance), and the test file repeats the check. The finite-law statement is Lean-checked as `PlanAudit.Model.anti_proper` (`experiments/35_brier_vs_corr_math_l2_pearson_lean_start_26Nov2026/extended_checks_11-26-2026/gemini_plan_claims_audit_11-26-2026/PlanClaims.lean`; the Pearson statement only).
- Spearman and Kendall: the table lists rounded population correlations for this law, and the claimed-false statement "the sampled score has lower rank correlation than the item mean" is tested as a failing case. This is one counterexample plus a seeded search, not a theorem about when the order flips. The search (seed 77, 3,000 draws; 2 to 3 equally likely items; integer ratings from 0 to 3 with probabilities in multiples of 1/12) samples laws with replacement. Among 2,911 valid draws the sampled score has higher Spearman correlation in 15, equal correlation in 5 and lower correlation in 2,891. These are counts of draws, including repeats.
- Not claimed: anything about finite-sample estimates (these are population values), about judges that sample at temperature above zero in practice (none was run), or about when a rank correlation of the item mean is negative in real rating data.
- Status label (repository rule): "numerically checked, Lean pending" for the rank-correlation counterexample (listed in `docs/LEAN_TODO.md`); "Lean-checked" for the Pearson half, as above.

## Checks behind the implementation

- Exact `Fraction` arithmetic throughout; floating point only at the last step (square roots and printing).
- SciPy's `spearmanr` and `kendalltau` (tau-b), applied to an exact replicate of each joint law with 50 rows, equal the script's exact values to 1e-12 (a test, skipped if SciPy is absent).
- The claimed-false statement is tested as a failing case, and a second test confirms that on a law where the item mean is not reversed the script prints a FAIL line and exits with code 1.

## Files

- `scripts/rank_correlation_counterexample.py` (standard library only), `tests/test_rank_correlation_counterexample.py`, `results/counterexample_output.txt`, `results/pytest_output.txt`, `HOW_TO_READ_RESULTS.md`.
