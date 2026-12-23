# Experiment 122 Results: Lean 4.36.0 $J$-Simplex Ambiguity & `argmin` Bridge (122A), Ordinal GRM / Weighted-$\kappa_w$ / Krippendorff's $\alpha$ / Reg-CE Shootout (122B), and Stacking Sample-Complexity Curve (122C)

- **Date:** `2026-12-23`
- **Artifacts:** `lean/SimplexArgmin122.lean`, `results/lean_check_122_report.json`, `results/numerical_check_122_report.json`, `results/exp122_results.json`, `tests/test_exp122_guards.py` (`4/4` pytest pass)

## Part A — Lean 4.36.0 Formalization & Numerical Checks (`7/7` Declarations Passed, `0 sorry`)
- `lean_check.py` (`leanprover/lean4:v4.36.0`): **`outcome: passed`**, `problems: []`, core axioms only (`[Classical.choice, Quot.sound, propext]`) across all 7 declarations: `cdf_simplex_comb`, `ordinalRPS_j_simplex_ambiguity`, `ordinalRPS_j_simplex_jensen`, `ordinalRPS_self_uncertainty_eq`, `argmin_suboptimal_probs_valid`, `end_to_end_argmin_regret_bound`, and `simplex_argmin_witness`.
- `numerical_check_122.py`: `20,000` random $J$-simplex mixtures (`max_ambiguity_abs_err = 4.44e-16`, `max_self_uncertainty_abs_err = 1.11e-16`, `0` Jensen violations), exact rational $J=3, K=3$ witness (`2/9 = 4/9 - 2/9`), and `5,000` finite probability-space empirical-risk `argmin` checks (`0` violations).
- Alongside `122A`, `Exp 119A`'s `StackingRegret119.lean` was upgraded to a non-zero regret witness (`Δ = ![1/2, 1/2], pw = ![1/10, 0]`) and re-verified (`7/7` declarations passed, `0 sorry`).

## Part B — Extended Ordinal Psychometric, Cross-Proper-Rule & Deduplicated-Pool Shootout (`n = 100`, `80 × 5` Splits)

| Alternative Selector | All-12 $\mathrm{nRPS}$ (sp) | Pos / 12 (CI $>0$ / $<0$) | Dedup-11 (sp) | Primary-7 (sp) | Normalized $100 \times W_1$ (CI $<0$) |
| --- | ---: | :---: | ---: | ---: | ---: |
| `Ordinal GRM (Cum. Logit)` | **+10.24** | 10/12 (4 / **0**) | +10.74 | +13.58 | **+1.92** (0) |
| `Quadratic-Weighted Kappa` | **+8.00** | 10/12 (3 / **0**) | +8.06 | +11.00 | +1.16 (1) |
| `Linear-Weighted Kappa` | **+7.70** | 10/12 (3 / **0**) | +7.52 | +9.65 | +1.12 (1) |
| `Regularized Log-Score (eps=0.01)` | **+2.63** | 5/12 (1 / **0**) | +2.84 | +4.46 | **+0.72** (0) |
| `Krippendorff's Interval Alpha` | **+2.07** | 7/12 (1 / **0**) | +1.93 | +2.70 | +0.06 (1) |
| `Spearman` / `Pearson` (ref.) | +12.35 / +10.30 | 10/12 (**0** CI $<0$) | +12.79 / +10.81 | +15.66 / +13.71 | +2.20 / +1.86 (0) |

- **Takeaway:** Replacing median-binarized logistic discrimination with a full multi-threshold cumulative ordinal-logit (proportional-odds / Samejima GRM) slope still leaves `+10.24` sp regret (`+13.58` sp on `primary_7`, `0/12` CIs `< 0`). `Ordinal nRPS` also beats quadratic/linear weighted $\kappa$ (`+8.00/+7.70` sp), Krippendorff's interval $\alpha$ (`+2.07` sp), and even regularized log-score (`+2.63` sp, `0/12` CIs `< 0` on both $\mathrm{nRPS}$ and $W_1$). Deduplicating `exp112_helpsteer2_f5` (`dedup_11`) and restricting to the `7` strictly distinct corpora (`primary_7`) strengthens gains.

## Part C — Stacking Sample-Complexity & Shrinkage Curve (`n ∈ {15, 25, 50, 100, 200}`, `50 × 5` Splits, 12 Pools)

| Budget $n$ | `Convex-Top2` vs `Top-1 Pr` (CI $<0$, Dom) | `Simplex-J` vs `Top-1 Pr` (CI $<0$, Dom) | `Simplex-J-Shrink` vs `Top-1 Pr` (CI $<0$, Dom) | `Simplex-J-Shrink` vs `Top-1 Sp` (CI $<0$) |
| --- | ---: | ---: | ---: | ---: |
| `15` | +2.62 (0, +0.10) | +3.62 (**1**, $-$0.29) | **+2.91** (**0**, +0.79) | **+22.73** (0) |
| `25` | +2.85 (0, +0.04) | +3.78 (0, $-$0.33) | **+3.28** (**0**, +0.43) | **+21.17** (0) |
| `50` | +2.53 (0, $-$0.60) | +3.76 (0, $-$0.66) | **+3.66** (**0**, $-$0.28) | **+18.15** (0) |
| `100` | +2.56 (0, $-$0.31) | +3.91 (0, $-$0.21) | **+3.88** (**0**, $-$0.10) | **+16.30** (0) |
| `200` | +2.50 (0, $-$0.30) | +3.87 (0, $-$0.24) | **+3.89** (**0**, $-$0.13) | **+16.49** (0) |

- **Takeaway:** Unregularized `Simplex-J` exhibits its only finite-sample reversal (`1/12` CI `< 0`) at tiny $n=15$, whereas shrinkage toward `Top-1 Proper` (`Simplex-J-Shrink`, $\gamma_n = \min(0.5, 10/n_{\text{used}})$) achieves **`0/12` CIs `< 0` at every budget $n \in \{15..200\}$**, improves dominant-pool safety (`+0.79` at $n=15$, `-0.10` at $n=100$), and matches or beats unregularized `Simplex-J` by $n=200$ (`+3.89` sp).
