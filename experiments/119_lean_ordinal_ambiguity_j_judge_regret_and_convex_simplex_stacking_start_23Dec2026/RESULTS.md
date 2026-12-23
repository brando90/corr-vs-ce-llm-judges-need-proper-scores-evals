# Experiment 119 Results: Lean 4.36.0 Ordinal Ambiguity / $J$-Judge Regret & Convex Proper Simplex Stacking

- **Date:** `2026-12-23`
- **Artifacts:** `lean/StackingRegret119.lean`, `results/lean_check_119_report.json`, `results/numerical_check_119_report.json`, `results/exp119b_stacking_results.json`, `tests/test_exp119_guards.py` (`3/3` pytest pass)

## Part 119A — Lean 4.36.0 Formalization & Numerical Verification

- **Lean-checked (`passed`, `Lean 4.36.0`, `0` problems, core axioms only `[Classical.choice, Quot.sound, propext]`):**
  1. `StackingRegret119.cdf_affine_comb` — CDF linearity under affine forecast combinations.
  2. `StackingRegret119.ordinalRPS_ambiguity_decomp` — Exact multi-class ordinal $\nRPS$ Krogh–Vedelsby ambiguity identity: $\mathrm{expectedRPS}(w q_1 + (1-w)q_2, p) = w\,\mathrm{expectedRPS}(q_1, p) + (1-w)\,\mathrm{expectedRPS}(q_2, p) - w(1-w)\,\mathrm{cdfDistSq}(q_1, q_2)$.
  3. `StackingRegret119.ordinalRPS_jensen_two` — Convexity (Jensen inequality) of ordinal $\nRPS$ for $w \in [0, 1]$.
  4. `StackingRegret119.ordinalRPS_dominant_no_dilution` — Dominance threshold theorem: when $\mathrm{expectedRPS}(q_2, p) - \mathrm{expectedRPS}(q_1, p) \ge \mathrm{cdfDistSq}(q_1, q_2)$, every $w \in [0, 1]$ satisfies $\mathrm{expectedRPS}(q_1, p) \le \mathrm{expectedRPS}(w q_1 + (1-w)q_2, p)$ (optimal weight $w^* = 1$, zero dilution).
  5. `StackingRegret119.ordinalRPS_equal_risk_half_gain` — Equal-risk diverse judges gain exactly $\frac{1}{4}\mathrm{cdfDistSq}(q_1, q_2)$ at $w = 1/2$.
  6. `StackingRegret119.multi_judge_regret_bound` — General $J = m + 1$ ($m \ge 1$) finite-$N$ selection regret bound: $\sum_{j=1}^m \Delta_j p_w(j) \le w\frac{\sqrt{\log m} + 1/\sqrt{2e}}{\sqrt{N}}$.
  7. `StackingRegret119.stacking_regret_witness` — Concrete non-vacuity witness ($K=2, m=2, N=100, w=1$).
- **Numerically checked (`passed`):** `20,000` random/boundary ambiguity, Jensen, and dominance cases (`max_abs_err = 2.50e-16`, `0` violations), exact `Fraction` $K=3$ witness (`r1 = r2 = 1/2`, `rmix = 1/4`), and `6,000` multi-judge regret bound checks across $m \in \{1, 3, 7, 15\}$, $N \in \{25, 100, 400\}$ (`0` violations).

## Part 119B — Leak-Free Validation-Optimal Convex Proper Simplex Stacking (`12` Git-tracked pools / `6` families, $n=100$, `80 × 5` splits)

| Comparison | All-12 Mean (sp) | Median (sp) | Pos / 12 (CI $>0$ / $<0$) | Frontier (4p) | OW (4p) | Dom. (4p) |
| --- | ---: | ---: | :---: | ---: | ---: | ---: |
| `Closed-Form Convex-Top2` vs `Top-1 Proper` | **+2.61** | +0.62 | 8/12 (3 / **0**) | **+0.79** | **+7.33** | $-$0.28 |
| `Closed-Form Convex-Top2` vs `Equal-Top2` | **+5.66** | +1.73 | 9/12 (6 / **0**) | +0.14 | +2.29 | **+14.56** |
| `Simplex-J Stacking` vs `Top-1 Proper` | **+3.98** | +0.73 | 9/12 (3 / **0**) | **+1.23** | **+10.90** | $-$0.20 |
| `Simplex-J Stacking` vs `Equal-Top2` | **+7.03** | +6.11 | 11/12 (8 / **0**) | +0.59 | +5.86 | **+14.64** |
| `Simplex-J Stacking` vs `Top-1 Spearman` | **+16.63** | +7.24 | 10/12 (8 / **0**) | **+5.78** | **+36.17** | **+7.96** |
| `Simplex-J Stacking` vs `Top-1 Pearson` | **+14.34** | +5.34 | 10/12 (8 / **0**) | **+4.40** | **+33.68** | **+4.93** |
| `Simplex-J Stacking` vs `ReLU-Sp Ensemble` | **+19.95** | +7.93 | 11/12 (9 / **0**) | +2.84 | +17.10 | +39.92 |
| `Equal-Top2` vs `Top-1 Proper` (baseline) | $-$3.05 | $-$1.35 | 6/12 (2 / 5) | +0.64 | +5.04 | $-$14.84 |

- **Adaptive Dominant Weighting:** Mean validation-learned $\hat{w}_1$ (`Convex-Top2`) / $\max_j \hat{w}_j$ (`Simplex-J`) automatically rises to **`0.943 / 0.909`** on dominant pools vs. **`0.730 / 0.667`** on Frontier and **`0.695 / 0.581`** on Open-Weight pools — completely eliminating naive `Equal-Top2`'s `-14.84` sp dominant-pool dilution (`0/12` CIs `< 0` vs `5/12` for `Equal-Top2`) while adding `+1.23` sp on Frontier and `+10.90` sp on OW pools over `Top-1 Proper`!
