# Experiment 105: Validation Budget ($n = 25, 50, 100, 200, 400$) & 9-Metric Selector Sweep | start 12-20-2026

**TL;DR:** Sweeping validation budget $n \in \{25, 50, 100, 200, 400\}$ across **9 selectors** on Exp 94's 4 sets ($B=300$ item-clustered replicates $\times 10$ splits):
1. **Bounded ordinal proper score (nRPS) dominates at every budget from $n=25$ to $n=400$:** Equal-weight mean regret drops from **3.75 sp** at $n=25$ to **1.11 sp** at $n=400$.
2. **Correlation and nominal-association selectors suffer persistent asymptotic bias, not small-$n$ variance:** Even at $n=400$, equal-weight mean regret remains **23.14 sp** (Spearman), **17.46 sp** (Pearson), **23.19 sp** (Kendall's $\tau$), **15.12 sp** (Cohen's $\kappa$), and **27.63 sp** (Cramér's V).
3. **Unclipped cross-entropy (`ce_1e6`) is brittle on miscalibrated open-weight judges** (pooled regret **18.26–18.65 sp** across all $n$; 24.6 sp on DynaSent R1 and 45.7 sp on Humicroedit) because extreme overconfident errors dominate log-loss. **Clipped CE (`ce_1e2`)** recovers sharply (7.33 sp at $n=25$ down to **2.16 sp** at $n=400$).
4. **Practical prescription:** Use **bounded proper scores** (nRPS for ordinal, Brier for nominal) or clipped CE ($\varepsilon = 10^{-2}$) for as-is judge selection—never unclipped log-loss or correlation.

## Pooled Equal-Weight Mean nRPS Skill Regret Across All 4 Sets (Lower = Better)
| $n$ | nRPS | CE ($10^{-2}$) | Brier | CE ($10^{-6}$) | Cohen's $\kappa$ | Pearson | Spearman | Kendall $\tau$ | Cramér's V |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 25 | **3.75** | 7.33 | 9.53 | 18.26 | 20.59 | 26.20 | 27.95 | 28.25 | 24.77 |
| 50 | **2.42** | 5.79 | 8.78 | 18.37 | 18.20 | 23.97 | 27.44 | 27.53 | 23.31 |
| 100 | **1.65** | 4.57 | 9.01 | 18.57 | 17.04 | 21.88 | 26.00 | 26.07 | 23.05 |
| 200 | **1.27** | 3.34 | 9.20 | 18.62 | 15.53 | 19.10 | 24.60 | 24.64 | 24.51 |
| 400 | **1.11** | 2.16 | 9.66 | 18.65 | 15.12 | 17.46 | 23.14 | 23.19 | 27.63 |

Full per-dataset table in `results/budget_sweep_exp105.csv`.

## Reproduce
`OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 experiments/105_validation_budget_and_nine_metric_sweep_start_20Dec2026/scripts/run_exp105.py`


## Leak-Free Audit Update (12-20-2026, post-Mega-QA Round 1)
- Rerun with strictly item-disjoint outer clustered bootstrap (`assert len(np.intersect1d(vi, ti)) == 0`). DynaSent R2 caps at $n=360$; target endpoint is held-out nRPS regret; `ce_1e6` and `ce_1e2` are lightly vs heavily smoothed cross-entropy.
- Leak-free 4-set equal-weight mean (`results/budget_sweep_exp105.json`): nRPS drops **5.59** ($n=25$) to **1.96** ($n=400$); CE ($10^{-2}$) **8.89 -> 3.87**; CE ($10^{-6}$) **18.29 -> 19.00**; Spearman **28.37 -> 24.85**; Pearson **27.18 -> 19.45**; Kendall **28.49 -> 24.93**; kappa **22.05 -> 16.68**; Cramer's V **26.49 -> 25.32**.
