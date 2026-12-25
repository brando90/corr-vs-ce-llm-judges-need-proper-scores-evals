# Experiment 127 Results — Lean 4 Single-Rating & General-$K$ Pair-$L_1$ RPS Closure + Matched-Budget Select vs Recalibrate vs Stacking Shootout

**Date:** 25 Dec 2026 (`$0.00` cash spend, strict offline local readers)

## Part 127A — Lean 4.36.0 Formalization (`SingleRatingPairRPS127.lean`)

- **Toolchain:** Lean 4.36.0 (`v4.36.0`), **7/7 declarations passed**, **0 `sorry`**, **0 warnings**, core axioms only (`[propext, Classical.choice, Quot.sound]`).
- **Declarations (`results/lean_check_127_report.json`):**
  1. `single_rating_emp_risk_unbiased`: Unbiasedness of $M$-item single-rating empirical risk for any scoring rule $S$ under independent item draws $Y_i \sim p_i$ (closes `docs/LEAN_TODO.md` `02_theory.tex:10`).
  2. `abs_sub_eq_sum_indCdf_xor`: Exact indicator-CDF XOR decomposition of $|y_1 - y_2|$ on $\mathrm{Fin}(K+1)$.
  3. `pair_l1_gap_unbiased_for_self_uncertainty`: Exact general-$K$ unbiasedness $\mathbb{E}[|Y_1 - Y_2|/(2K)] = U_{\mathrm{RPS}}(p)$ (closes `docs/LEAN_TODO.md` general-$K$ pair-RPS row).
  4. `pair_l1_eq_two_rater_bessel`: Pointwise equivalence $|y_1 - y_2|/(2K) = 2\,U_{\mathrm{RPS}}(\widehat{H}_2(y_1, y_2))$ unifying pair-$L_1$ with Exp 125A's $R=2$ Bessel estimator.
  5. `single_rating_expectation_affine`: Affinity of any 1-rating estimator's expectation over simplex mixtures.
  6. `no_single_rating_unbiased_rps_uncertainty`: For every $K \ge 1$, no 1-rating estimator is unbiased for $U_{\mathrm{RPS}}(p)$ (establishing $R \ge 2$ necessity & sufficiency).
  7. `pair_rps_witness_k4`: Concrete $K_{\text{paper}}=4$ (`Fin 4`) uniform witness ($U_{\mathrm{RPS}} = 5/24$).
- **Numerical Verification (`results/numerical_check_127.json`):** `25,000/25,000` checks passed (`0` violations; max error `2.78e-16`).

## Part 127B — Matched-Budget End-to-End Pipeline Shootout (`all_12` & `primary_7`, `80x5` splits)

Strictly matched total single-rating budget $n \in \{25, 50, 100, 200\}$ (`results/exp127_summary.json`, `results/exp127_per_pool.csv`):

### `all_12` Mean Deployed $\mathrm{nRPS}$ Skill (sp)

| $n$ | Top-1 Proper (As-Is) | `Simplex-J-Shrink` (As-Is) | Proper + 1p Shift | Spearman + 1p Shift | Spearman + Split-Val 1p | Spearman + 2p (Temp+Shift) | Top-1 Spearman (As-Is) | `Shrink` vs `Sp+1p` (`CI<0`) | `Pr+1p` vs `Sp+1p` (`CI<0`) | `Pr+1p` vs `Sp+2p` (`CI<0`) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 25 | +17.65 | +20.96 | +20.24 | +8.38 | +1.50 | +23.34 | -0.88 | **+12.58** (0/12) | **+11.86** (0/12) | -3.10 (2/12) |
| 50 | +19.31 | +22.97 | +22.77 | +13.29 | +8.25 | +28.15 | +4.03 | **+9.68** (0/12) | **+9.47** (0/12) | -5.38 (3/12) |
| 100 | +19.98 | +23.87 | +23.95 | +16.89 | +13.06 | +30.52 | +7.83 | **+6.98** (0/12) | **+7.06** (0/12) | -6.57 (3/12) |
| 200 | +20.24 | +24.26 | +24.38 | +17.55 | +14.19 | +31.05 | +8.02 | **+6.71** (0/12) | **+6.82** (0/12) | -6.68 (3/12) |

### `primary_7` Mean Deployed $\mathrm{nRPS}$ Skill (sp)

| $n$ | Top-1 Proper (As-Is) | `Simplex-J-Shrink` (As-Is) | Proper + 1p Shift | Spearman + 1p Shift | Spearman + Split-Val 1p | Spearman + 2p (Temp+Shift) | Top-1 Spearman (As-Is) | `Shrink` vs `Sp+1p` (`CI<0`) | `Pr+1p` vs `Sp+1p` (`CI<0`) | `Pr+1p` vs `Sp+2p` (`CI<0`) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 25 | +3.69 | +9.11 | +8.42 | -0.56 | -3.51 | +17.93 | -11.11 | **+9.67** (0/7) | **+8.98** (0/7) | -9.51 (2/7) |
| 50 | +5.32 | +11.66 | +10.97 | +1.16 | -0.81 | +21.95 | -10.49 | **+10.50** (0/7) | **+9.81** (0/7) | -10.99 (3/7) |
| 100 | +6.22 | +12.88 | +12.45 | +3.01 | +1.06 | +24.26 | -9.89 | **+9.87** (0/7) | **+9.44** (0/7) | -11.81 (3/7) |
| 200 | +6.60 | +13.51 | +13.13 | +4.06 | +2.82 | +25.09 | -9.64 | **+9.45** (0/7) | **+9.07** (0/7) | -11.96 (3/7) |

### Practitioner Phase Boundary
1. **As-is or 1p-shift deployment:** Even with zero recalibration, `Simplex-J-Shrink (As-Is)` beats `Spearman + 1p Shift` at every budget $n \in \{25..200\}$ (`+6.71` to `+12.58` sp, `0/12` CIs `< 0`; `primary_7 +9.45` to `+10.50` sp), and splitting $n$ into $n/2$ select + $n/2$ recal (`SpSplit`) hurts by `3.4–6.9` sp relative to in-sample 1p.
2. **2p temperature+shift recalibration vs. as-is / 1p deployment:** Deploying monotone 2-parameter temperature+shift recalibration (`Spearman + 2p`) reaches `+30.52` sp mean at $n=100$ (`+6.65` sp over as-is `Simplex-J-Shrink`, `+6.57` sp mean over 1p-only `Proper + 1p`; for `Sp+2p - Pr+1p`, `3/12` CIs `> 0`, `0/12` CIs `< 0`, median `-0.02` sp), illustrating Section 2's distinction between as-is/shift-only deployment and scale-recalibrated deployment (note `Proper + 2p` is not included in this grid).
