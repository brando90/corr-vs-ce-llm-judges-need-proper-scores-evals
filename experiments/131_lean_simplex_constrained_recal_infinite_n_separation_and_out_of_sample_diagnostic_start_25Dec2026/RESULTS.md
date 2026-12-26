# Experiment 131 Results (`12-25-2026`, `$0.00` Offline CPU + Lean 4.36.0)

## Part A: Lean 4.36.0 Simplex-Constrained Recalibration, Non-Parametric Collision Lower Bound, and Infinite-$N$ Minimax Separation (`Exp 131A`)
- **Lean Verification (`lean/SimplexMonotoneSeparation131.lean`, `results/lean_check_131_report.json`):** 7/7 declarations verified in Lean `v4.36.0` with `0 sorry`, `0` compiler warnings, and core axioms `[Classical.choice, Quot.sound, propext]` only:
  1. `pmfFromCdf_simplex_valid_and_cdf_eq`: Every monotone `[0,1]`-bounded CDF vector $F : \mathrm{Fin}\,K \to \mathbb{R}$ reconstructs a valid PMF on $\Delta^K$ whose CDF recovers $F$ exactly.
  2. `k3_simplex_constrained_cutpoint_affine_qMean_ge`: Every simplex-valid per-cutpoint affine CDF map on `qMeanW` has excess $\mathrm{nRPS} \ge 77/3952$ (`0.019484`), strictly exceeding unconstrained OLS `1/52` (`0.019231`).
  3. `k3_simplex_constrained_cutpoint_affine_attainment_and_reversal`: Exact simplex attainment of `77/3952` on `qMeanW` at $a=(-3/13, 5/19),\, b=(14/13, 16/19)$ (all 4 outputs in $\Delta^2$), whereas simplex-valid $a=(1/20, 1/20),\, b=(9/10, 19/20)$ on `qCutW` achieves `2307/320000` (`0.007209`) $< 3/320 < 1/52 < 77/3952$.
  4. `nonparametric_summary_collision_excess_ge`: General-$K$, general-$M$ non-parametric lower bound $\ge \frac{1}{2MK}\sum_c (F_c(p_{i_1}) - F_c(p_{i_2}))^2$ for *any* (nonlinear, simplex-constrained, log-linear, cumulative-logit, or isotonic) summary recalibrator $H(s(q))$ on colliding items.
  5. `proper_erm_sample_complexity_eps`: Explicit finite-$N$ sample-complexity threshold for the $J$-judge single-rating proper-score ERM bound.
  6. `oracle_corr_selector_infinite_sample_regret_floor`: Permanent infinite-sample ($N \to \infty$) oracle correlation regret floor `29/640` raw and $\ge 799/79040$ (vs. raw `qCutW`) / $\ge 970171/79040000$ (vs. simplex-recalibrated `qCutW`).
  7. `asymptotic_regret_ratio_unbounded`: Unbounded $\Omega(\sqrt{N})$ asymptotic separation between correlation selection's constant regret floor and single-rating proper-score ERM's $O(1/\sqrt{N})$ bound.
- **Numerical Verification (`scripts/numerical_check_131.py`, `results/numerical_check_131.json`):** `25,000 / 25,000` checks passed (`failures=0`, `max_abs_err=9.02e-17`, matching SciPy SLSQP QP to `9e-17`).

## Part B: Zero-Refit Out-of-`Exp 116` Diagnostic Expansion (`Exp 131B`, `$0.00`, Post Hoc Exploratory)
- Frozen `exp116_locked_prospective_model.json` evaluated with **zero parameter refits** (SHA-256 verified untouched) across **8 strictly out-of-`Exp 116` pools spanning 4 completely unseen dataset families** (`HelpSteer3_Preference`, `CodeSpec`, `DICES`, `ChaosNLI`; $n=100$, $80\times 5$ cluster-disjoint splits):
  - **All 8 OOS pools (`all_oos_8`):** **`8/8 (100.0%)` regime accuracy** (`> +1.0` sp) for both Spearman (`r_Pe=0.994`, `r_Sp=1.000`, `MAE=0.50` sp, `0/8` CIs `< 0`) and Pearson (`r_Pe=0.988`, `r_Sp=1.000`, `MAE=0.46` sp, `0/8` CIs `< 0`).
  - **1 truly pre-outcome prospective pool (`Exp 117`, `HelpSteer3-Preference`):** OOF `+0.63/+0.42` vs. test `+0.72/+0.49` sp (`1/1` match on both).
  - **7 zero-refit out-of-training archive pools (`archive_oos_7`, 3 unseen families `CodeSpec`, `DICES`, `ChaosNLI`):** **`7/7 (100.0%)` regime accuracy** for both Spearman (`r_Pe=0.993`, `r_Sp=1.000`, `MAE=0.56` sp, `0/7` CIs `< 0`) and Pearson (`r_Pe=0.987`, `r_Sp=1.000`, `MAE=0.52` sp, `0/7` CIs `< 0`).

## Part C: Strictly Cluster-Grouped vs. Item-Level 3-Fold CV 2p Proper Selection Across 17 Ordinal/Binary Pools (`Exp 131C`, `$0.00`, Post Hoc Exploratory)
- Evaluated across 17 pools (12 `Exp 130B` pools + 5 unseen-family pools = **15 ordinal $K \ge 3$ pools** and **2 binary $K = 2$ pools**: `FRANK F6` and `ChaosNLI-alphaNLI F5`) at $n \in \{25, 50, 100, 200\}$ ($80\times 5$ splits):
  - **`Cluster-CV3-Pr+2p` vs. `Item-CV3-Pr+2p` (`orig_12`):** `+0.02/+0.01` sp at $n=100/200$ (`0/12` CIs $>0$ or $<0$), confirming zero cluster-leakage inflation in `Exp 130B`.
  - **All 17 pools (`all_17`):** `Cluster-CV3-Pr+2p` beats `Sp+2p` at every budget (`+1.73/+1.77/+1.52/+1.56` sp, `0/17` CIs `< 0`, `2/17` CIs `> 0` at $n=100/200$) and `Pe+2p` (`+1.14/+0.82/+0.75/+0.76` sp, `0/17` CIs `< 0`).
  - **Ordinal $K \ge 3$ (15 pools):** `Cluster-CV3-Pr+2p` beats `Sp+2p` by **`+2.09/+2.06/+1.75/+1.78` sp** (`13/15` pos at $n \ge 50$, `2/15` CIs `> 0`, **`0/15` CIs `< 0`**) and overtakes both `Pr+2p` and `Shrink+2p` in mean skill at $n=200$ (`+31.21` vs. `+31.09` / `+31.14` sp).
  - **Binary $K = 2$ (2 distinct corpora: `FRANK F6` `+0.18/+0.15` sp, `ChaosNLI-alphaNLI F5` `-0.59/-0.41` sp):** mean `-0.21/-0.13` sp at $n=100/200$ (`0/2` CIs `> 0` or `< 0`), directly confirming `Exp 130A`'s Lean-proved $\rho_\mu^2 = \rho_1^2$ binary collapse across two distinct binary corpora.
