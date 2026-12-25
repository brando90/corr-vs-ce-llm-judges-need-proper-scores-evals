# Experiment 127: Lean 4 Single-Rating Unbiasedness & General-$K$ Pair-$L_1$ RPS Identity + Matched-Budget Select vs Recalibrate vs Stacking Shootout

**Date:** 25 Dec 2026 (`$0.00` cash spend, strict offline local readers)

## Components
- **Part 127A (`lean/SingleRatingPairRPS127.lean`, `scripts/numerical_check_127.py`):**
  Closes the remaining ICML theory rows in `docs/LEAN_TODO.md` (`02_theory.tex:10` single-rating empirical risk unbiasedness and general-$K$ pair-$L_1$ RPS self-uncertainty unbiasedness + 1-rating impossibility) with 7 machine-checked Lean 4.36.0 declarations (`0` warnings, core axioms only) and 25,000 numerical checks (`0` violations).
- **Part 127B (`scripts/run_exp127.py`):**
  Strictly matched-budget ($n \in \{25, 50, 100, 200\}$ single human ratings, `80x5` cluster-disjoint splits across all 12 pools) end-to-end practitioner shootout comparing `Top-1 Proper (As-Is)`, `Simplex-J-Shrink (As-Is)`, `Proper + In-Sample 1p Shift`, `Spearman + In-Sample 1p Shift`, `Spearman + Split-Val 1p Shift (n/2+n/2)`, `Spearman + In-Sample 2p (Temp, Shift)`, and `Top-1 Spearman (As-Is)`.
