# Experiment 130: General-K Ordinal nRPS Cutpoint-Correlation Theorem (Lean 4.36.0), CV-2p Proper Selection (K=2 vs K>=3), and Exact LTV Variance Decomposition

- **Start date:** 2026-12-25
- **Status:** Lean theory (`130A`, 7/7 declarations, 0 `sorry`, core axioms only) + post hoc exploratory (`130B–C`, `$0.00` offline CPU).
- **Motivation:** Closes the three sharpest remaining ICML 2027 SAC / theory critiques from Round 16B:
  1. **Exp 130A (Lean 4.36.0):** Lifts Proposition 1 from scalar squared error to general-$(K{+}1)$-class ordinal $\mathrm{nRPS}$ under per-cutpoint affine CDF recalibration, proves that binary ($K_{\text{paper}}=2$) scalar expected-score $\rho_\mu^2$ equals the unique cutpoint $\rho_1^2$, and gives an exact rational $K_{\text{paper}}=3$ witness where a judge with $\rho_\mu^2 = 1$ and exact rank order has best per-cutpoint affine-recalibrated excess $\mathrm{nRPS}$ ($1/52$) strictly exceeding twice the raw as-is excess ($3/320$) of an imperfectly correlated rank-inverting judge.
  2. **Exp 130B (Empirical CV-2p, $K=2$ vs $K\ge 3$):** Evaluates 3-fold cross-validated 2-parameter cumulative-logit proper selection (`cv3_proper_2p`) against `Pr+2p`, `Shrink+2p`, `Sp+2p`, and `Pe+2p` across all 12 Git-tracked pools ($80\times 5$ splits, $n \in \{25, 50, 100, 200\}$), stratified by $K=2$ vs $K\ge 3$.
  3. **Exp 130C (Exact Non-Subtracted LTV Variance Decomposition):** Computes exact conditional expectations $\mu_r = \mathbb{E}[\hat{\Delta}_r \mid \mathcal{S}_r]$ over test histograms $H_{T_r}$ on the exact same 200 splits of Exp 124's 7 corpora (strictly read-only), confirming the dominance of between-split variance without any negative-difference clamping.

## Files
- `lean/OrdinalCutpoint130.lean`, `lean/lakefile.toml`, `lean/lake-manifest.json`, `lean/lean-toolchain`
- `scripts/numerical_check_130.py` (`25,000` random simplex checks + exact `Fraction` witness)
- `scripts/run_exp130.py` (`Exp 130B` & `Exp 130C`, `$0.00` offline CPU)
- `tests/test_exp130_guards.py`
- `results/lean_check_130_report.json`, `results/numerical_check_130.json`, `results/exp130_summary.json`, `results/exp130b_cv2p_per_pool.csv`, `results/exp130c_exact_variance_decomp.csv`
