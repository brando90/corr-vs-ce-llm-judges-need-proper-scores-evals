# Experiment 120 Results: Psychometric & Calibration-Aware Selector Shootout

- **Date:** `2026-12-23`
- **Artifacts:** `results/exp120_results.json`, `scripts/run_exp120.py`, `tests/test_exp120_guards.py` (`3/3` pytest pass)
- **Setup:** `12` self-contained Git-tracked item-level pools (`6` families; `11` multi-class $K \ge 3$ pools), $n = 100$ single-vote validation labels, `80 × 5 = 400` strictly cluster-disjoint outer splits. Positive values favor `Ordinal nRPS` selection.

## Summary Across All 12 Pools (`n = 100`, `80 × 5` Splits)

| Alternative Selector | Held-Out $\nRPS$ (sp) | Pos / 12 (CI $>0$ / $<0$) | $K \ge 3$ Mean (sp) | Frontier-4p Mean | Non-Circular $W_1$ ($\times 100$) | Multi-Class Brier (sp) |
| --- | ---: | :---: | ---: | ---: | ---: | ---: |
| `Spearman` | **+12.90** | 10/12 (4 / **0**) | +13.66 | +4.45 | **+2.30** (0 CI$<0$) | **+9.09** (0 CI$<0$) |
| `Std. Logistic Disc. (2PL-style)` | **+12.28** | 10/12 (4 / **0**) | +13.26 | +4.25 | **+2.27** (0 CI$<0$) | **+8.00** (0 CI$<0$) |
| `Pearson` | **+10.49** | 9/12 (2 / **0**) | +11.18 | +3.12 | **+1.91** (0 CI$<0$) | **+6.84** (0 CI$<0$) |
| `Lin's Concordance` ($\rho_c$) | **+6.55** | 8/12 (2 / **0**) | +6.45 | +4.16 | +0.87 (1 CI$<0$) | **+5.01** (0 CI$<0$) |
| `Argmax ECE_10` | **+5.03** | 6/12 (2 / **0**) | +5.54 | +3.45 | **+1.55** (0 CI$<0$) | **+1.07** (0 CI$<0$) |
| `Order-Blind Brier` | **+2.37** | 5/12 (1 / **0**) | +2.58 | +0.42 | **+0.59** (0 CI$<0$) | $-$0.39 (0 CI$<0$) |
| `Scalar Mean-MSE` | +0.88 | 4/12 (0 / **0**) | +0.95 | +0.08 | +0.07 (0 CI$<0$) | +2.20 (0 CI$<0$) |

## Key Takeaways

1. **Psychometric & improper calibration selectors fail:** Standardized logistic discrimination (an observable 2PL-style median-split logistic slope on z-standardized judge means, $\lambda=0.05$; `+12.28` sp regret), Lin's Concordance $\rho_c$ (`+6.55` sp even though $\rho_c$ penalizes affine location/scale bias!), and improper `Argmax ECE_10` (`+5.03` sp) all lose substantially to `Ordinal nRPS` with **`0/12` CIs below zero**.
2. **Separating first-moment vs. full distributional properness:** `Scalar Mean-MSE` (strictly proper for $\E[Y\mid x]$ alone) captures most of the affine-miscalibration gap and nearly ties `Ordinal nRPS` (`+0.88` sp mean, `0.00` median, `0/12` CIs $>0$ or $<0$, `+0.08` Frontier; `+2.20` sp on Multi-Class Brier, `+0.07` on $W_1$).
3. **Normalized 1-Wasserstein ($W_1$) validation:** `Ordinal nRPS` has positive 12-pool mean gain on normalized $W_1(q,h)=\frac{1}{K-1}\sum_{k<K}|F_k(q)-F_k(h)|$ against all 7 comparators (`0/12` CIs `< 0` on 6/7; `1/12` CI `< 0` vs. $\rho_c$ on 3-rater HelpSteer3).
