# Experiment 120: Psychometric & Calibration-Aware Selector Shootout (Lin's Concordance $\rho_c$, Scalar Mean-MSE, Argmax-ECE, 1D Logistic/IRT Discrimination, Multi-Class Brier) on $\nRPS$ and Non-Circular 1-Wasserstein ($W_1$)

- **Date started:** `2026-12-23`
- **Status:** Exploratory methodological stress test (`$0.00` cash spend; Mac CPU).
- **Pools evaluated:** All `12` self-contained Git-tracked item-level pools across `6` dataset families (`Exp 94` x4 OW, `Exp 96` x4 Codex-dominated mixed, `Exp 112/112b` HelpSteer2 F5/F6, `Exp 113A` FRANK CNN/DM F6, `Exp 117` HelpSteer3-Preference F6), plus separate reporting for the `11` multi-class ordinal pools ($K \ge 3$).
- **Protocol:** `80 × 5 = 400` strictly cluster-disjoint outer splits at $n = 100$ single-vote validation labels (zero test leakage).
- **8 Validation Selectors Compared:**
  1. `Ordinal nRPS` (primary strictly proper ordinal selector)
  2. `Multi-Class Brier` (order-blind strictly proper selector)
  3. `Lin's Concordance (rho_c)` (penalizes affine location & scale bias unlike Pearson)
  4. `Scalar Mean-MSE` ($-\frac{1}{n}\sum_i(\E_q[Y\mid x_i] - y_i)^2$, strictly proper for the conditional mean alone — isolates full distributional shape/spread selection value beyond first-moment calibration)
  5. `Argmax ECE_10` (10-bin top-label Expected Calibration Error — tests whether improper binned ECE is a safe judge selector)
  6. `1D Logistic/IRT Discrimination` (L2-regularized 1D logistic discrimination slope $\hat{\alpha}_j$ of above-median human rating on standardized judge mean — classic psychometric reliability/sharpness proxy)
  7. `Spearman` and `Pearson`
- **3 Held-Out Distributional Targets:**
  1. Held-out $\nRPS$ (skill points relative to validation base rate)
  2. **Non-circular Held-Out 1-Wasserstein / Earth Mover's Distance** ($100 \times W_1(q, h) = \frac{100}{K-1}\sum_{c=1}^{K-1}|F_c(q) - F_c(h)|$)
  3. Held-out Multi-Class Brier (skill points relative to validation base rate)
