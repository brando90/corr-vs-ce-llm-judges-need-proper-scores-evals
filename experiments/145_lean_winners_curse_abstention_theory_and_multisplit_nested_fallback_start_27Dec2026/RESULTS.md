# Experiment 145 Results (`12-27-2026`, `$0.00` spend; Updated Post-Round-21 QA)

## Part A: Lean 4.36.0 Verification (`lean/AbstentionGate145.lean`)
- **Canonical `lean_check.py`:** `7/7` declarations **PASSED** (`outcome: "passed"`, `problems: []`, `exit_code: 0`, `0` warnings, core axioms `[Classical.choice, Quot.sound, propext]` only).
- **Numerical cross-check (`scripts/numerical_check_145.py`):** `25,000/25,000` checks **PASSED** (`failures: 0`, `max_abs_err: 1.67e-16`; critical acceptance-holdout fraction at $J=7, \delta=0.05$: $\alpha_{\text{crit}} = 0.6062$; $n=100$ shared-label counterexample: $e^{-2} = 0.1353 < 0.4000 < e^{-1/50} = 0.9802$).
- **Oracle abstention excess regret:** `abstention_oracle_excess_regret_le` proves excess regret $\le 2\tau_G + \delta w$ when $R_{\text{const}} - R_{\text{best}} \le 2\tau_G$ and $\le \delta w$ when $R_{\text{const}} - R_{\text{best}} > 2\tau_G$ (under $p_{\text{err}} \le \delta$).

## Part B: Multi-Split Evaluation (`scripts/run_exp145.py`, 8 Panels, 100 Outer Cluster-Disjoint 50/50 Splits $\times$ 5 Draws = 500 Draws/Panel, Individual-Vote Test `nRPS`, Genuine 5-Fold 60/40 Inner CV, 63-Map Grid)
| Panel | Clusters ($\bar G_{\text{val}}$) | Always (sp) | Zero-Margin CV (sp, dep) | Cluster-SE Margin (sp, dep) | 60/40 Split (sp) | Margin $-$ Zero (sp) | Margin $-$ 60/40 (sp) | 63-Map Bnd |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `exp94_humicroedit` | 1,031 (93.7) | -2.47 | -1.33 (0.67) | **-0.00** (0.02) | -0.56 | **+1.32** | **+0.55** | 1.00 |
| `exp94_sbic_offensive` | 4,087 (100.0) | +34.26 | +34.26 (1.00) | +34.14 (1.00) | +32.39 | -0.12 | **+1.75** | 0.36 |
| `exp94_dynasent_r1` | 3,600 (100.0) | +34.70 | +34.70 (1.00) | +32.90 (0.95) | +31.98 | -1.79 | **+0.92** | 0.94 |
| `exp94_dynasent_r2` | 720 (100.0) | +28.79 | +28.79 (1.00) | +24.85 (0.87) | +26.00 | -3.94 | -1.15 | 0.85 |
| `exp112b_helpsteer2_f6` | 240 (79.2) | +18.26 | +18.26 (1.00) | +12.23 (0.69) | +16.30 | -6.03 | -4.07 | **0.00** |
| `exp113a_frank_f6` | 198 (70.2) | +35.83 | +35.83 (1.00) | +35.40 (0.99) | +33.31 | -0.43 | **+2.09** | **0.01** |
| `exp117_helpsteer3_f6` | 480 (100.0) | +35.73 | +35.73 (1.00) | +35.64 (1.00) | +34.80 | -0.08 | **+0.85** | **0.00** |
| `exp144_hanna_frontier6` | 96 (46.7) | +13.82 | +13.82 (1.00) | +7.68 (0.58) | +12.14 | -6.15 | -4.46 | **0.01** |
| **8-Panel Mean** | — | **+24.87** | **+25.01** | **+22.86** | **+23.29** | **-2.15** | **-0.44** | **0.40** |

- **Key Takeaways (Exact Individual-Vote `nRPS` Units, Matching Exps 137–144):**
  1. **Humicroedit (1,031 source headlines, 0% headline leakage):** 100% of 63-map refits migrate to the lower slope boundary `0.15`; `Zero-Margin CV` loses `-1.33` sp (`67%` deploy, `69%` bad) and `60/40 Split` loses `-0.56` sp, whereas the asymptotic normal `Cluster-SE Bonferroni Margin Gate` drops deployments to `2%` and achieves **`-0.00` sp** (`+1.32` sp vs zero-margin, `+0.55` sp vs 60/40).
  2. **Consistent individual-vote units & honest conservatism tradeoff:** Frontier calibrated skills (`HelpSteer2 +18.26`, `FRANK +35.83`, `HelpSteer3 +35.73`, `HANNA +13.82` sp) now align closely with `Exp 137` and `Exp 144`. `0/8` central 95% multi-split intervals lie wholly below zero against the constant, zero-margin, or 60/40; the margin gate beats 60/40 on `5/8` panels while trading `-4.07` and `-4.46` sp on `HelpSteer2` ($\bar G_{\text{val}}=79.2$) and `HANNA` ($\bar G_{\text{val}}=46.7$) for `0%` bad deployments.
  3. **Unit tests:** `tests/test_exp145_guards.py` **`2/2` PASSED**.
