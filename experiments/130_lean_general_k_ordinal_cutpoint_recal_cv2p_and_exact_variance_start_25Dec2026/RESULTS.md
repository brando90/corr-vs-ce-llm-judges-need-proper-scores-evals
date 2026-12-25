# Experiment 130 Results

## Part A: Lean 4.36.0 General-K Ordinal nRPS Cutpoint-Correlation Theorem (`130A`)
- **Lean file:** `lean/OrdinalCutpoint130.lean` (`leanprover/lean4:v4.36.0`, Mathlib `v4.36.0`).
- **Axiom audit (`results/lean_check_130_report.json`):** `outcome: "passed"`, `0 sorry`, `0` linter warnings, exclusive dependence on `[Classical.choice, Quot.sound, propext]` across all 7 declarations:
  1. `OrdinalCutpoint130.ordinal_excess_rps_eq_cutpoint_mse`: Excess $M$-item expected ordinal $\mathrm{nRPS}$ equals cutpoint-averaged squared CDF distance.
  2. `OrdinalCutpoint130.cutpoint_affine_excess_ge`: Under per-cutpoint affine CDF maps, excess $\mathrm{nRPS} \ge \frac{1}{K}\sum_{c=0}^{K-1} V_{p,c}(1 - \rho_c^2)$ (indexing $K+1$ classes and $K$ cutpoints).
  3. `OrdinalCutpoint130.cutpoint_affine_excess_ols`: Per-cutpoint OLS attains $\frac{1}{K}\sum_{c=0}^{K-1} V_{p,c}(1 - \rho_c^2)$ with exact equality.
  4. `OrdinalCutpoint130.expected_score_eq_k_sub_sum_cdf`: $\mathbb{E}_q[Y] = K - \sum_c F_c(q)$.
  5. `OrdinalCutpoint130.binary_mean_corr_sq_eq_cutpoint_corr_sq`: For binary labels ($K_{\text{paper}}=2$, 1 cutpoint), scalar expected-score $\rho_\mu^2$ equals cutpoint $\rho_0^2$.
  6. `OrdinalCutpoint130.k3_reversal_simplex_valid`: Explicit 4-item, 3-class rational witness has 12 valid simplex rows.
  7. `OrdinalCutpoint130.k3_scalar_corr_recal_reversal_witness`: On $K_{\text{paper}}=3$ classes, `qMeanW` attains $\rho_\mu^2 = 1$ and exact `StrictMono` rank order matching `pStarW`, while `qCutW` has $\rho_\mu^2 = 3481/3887 < 1$ and reverses items 1 and 2; yet `qCutW`'s raw as-is excess $\mathrm{nRPS}$ (`3/320 = 0.009375`) is strictly less than half of `qMeanW`'s best per-cutpoint affine-recalibrated excess $\mathrm{nRPS}$ (`1/52 ≈ 0.019231`, `raw = 7/128 ≈ 0.054688`; `qCutW` cutpoint-affine excess `2047/403712 ≈ 0.005070`).
- **Paired numerical check (`results/numerical_check_130.json`):** `25,000/25,000` random simplex cases passed (`violations: 0`, `max_abs_err: 2.66e-15`, `all_exact_match: true`).

## Part B: 3-Fold CV 2p Proper Selection, Stratified by K=2 vs K>=3 (`130B`, `$0.00`)
Across all 12 Git-tracked pools ($80\times 5$ cluster-disjoint splits, $n \in \{25, 50, 100, 200\}$, strictly matched single-rating draws):

| Subset | $n$ | `CV3-Pr+2p` | `Pr+2p` | `Shrink+2p` | `Sp+2p` | `Pe+2p` | `CV3 - Sp+2p` (CI$>0$/$<0$) | `CV3 - Pr+2p` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `all_12` (12p) | 25 | +25.17 | +26.59 | **+27.53** | +23.37 | +23.78 | +1.81 (0/0) | -1.42 |
| `all_12` (12p) | 50 | +29.92 | +30.19 | **+30.53** | +28.06 | +28.58 | +1.86 (0/0) | -0.27 |
| `all_12` (12p) | 100 | +31.96 | +31.85 | **+31.97** | +30.47 | +30.82 | +1.49 (1/0) | +0.11 |
| `all_12` (12p) | 200 | **+32.55** | +32.37 | +32.44 | +31.06 | +31.50 | +1.49 (2/0) | +0.18 |
| `ordinal_k_ge_3` (11p) | 25 | +25.09 | +26.48 | **+27.46** | +23.03 | +23.44 | +2.06 (0/0) | -1.39 |
| `ordinal_k_ge_3` (11p) | 50 | +29.79 | +30.02 | **+30.31** | +27.76 | +28.28 | +2.03 (0/0) | -0.23 |
| `ordinal_k_ge_3` (11p) | 100 | **+31.75** | +31.61 | +31.66 | +30.15 | +30.50 | +1.61 (1/0) | +0.14 |
| `ordinal_k_ge_3` (11p) | 200 | **+32.30** | +32.06 | +32.06 | +30.70 | +31.15 | +1.60 (2/0) | +0.23 |
| `primary_6_k_ge_3` (6p) | 100 | **+25.22** | +24.70 | +24.72 | +22.68 | +23.10 | +2.53 (1/0) | +0.52 |
| `primary_6_k_ge_3` (6p) | 200 | **+26.13** | +25.48 | +25.39 | +23.60 | +24.19 | +2.54 (2/0) | +0.65 |
| `binary_k2` (FRANK F6) | 100 | +34.24 | +34.55 | **+35.38** | +34.01 | +34.27 | +0.23 (0/0) | -0.31 |
| `binary_k2` (FRANK F6) | 200 | +35.27 | +35.75 | **+36.59** | +35.08 | +35.30 | +0.19 (0/0) | -0.48 |

Matches `Exp 130A`'s theoretical prediction: at $K=2$, scalar $\rho_\mu^2 = \rho_1^2$ so 2p recalibration shrinks the correlation gap to $+0.23/+0.19$ sp, whereas on $K\ge 3$ ordinal pools `CV3-Pr+2p` maintains $+1.60$ to $+2.06$ sp over `Sp+2p` (`+2.53/+2.54` sp on `primary_6_k_ge_3`, `0` CIs $<0$) and surpasses both `Pr+2p` and `Shrink+2p` at $n \ge 100$.

## Part C: Non-Subtracted Split+Selection vs. Vote-Only Variance Decomposition (`130C`, `$0.00`)
Across the exact same 200 cluster-disjoint splits of `Exp 124`'s 7 corpora (14 cells, strictly read-only), conditioning on both the validation draw and the realized test-item set $T_r$ (integrating out only test-vote noise $Y_i \sim H_i$):
- **Exact non-subtracted LTV share (raw $\mathrm{nRPS}$ units):** mean **93.9%**, median **97.5%** (range `80.8%–99.8%`).
- **Ratio-plug-in skill-point analogue:** mean **93.4%**, median **97.4%** (range `78.4%–99.7%`).
- **Exp 129B CR1-subtracted uncaptured share:** mean **81.0%**, median **83.6%** (range `34.6%–99.2%`).
Because $\mathrm{Var}(\mu_r)$ includes test-item composition variance (which CR1 captures), `93.9%` / `93.4%` serves as a non-subtracted upper bound on Exp 129B's `81.0%` CR1-uncaptured share, confirming without clamping that split and selection variance dominate vote-level noise.
