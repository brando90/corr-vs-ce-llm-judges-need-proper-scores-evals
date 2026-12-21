# Experiment 104: Finite-Rater Noise & Debiased Proper Scores ($k = 1, 2, 3, 5$ Raters/Item) | start 12-20-2026

**TL;DR:** Answering Reviewer 2's objection that practical benchmarks only collect $k=1\text{--}3$ human raters per item, we subsample individual human ratings without replacement to $k \in \{1, 2, 3, 5\}$ on Exp 94's 4 multi-rater sets ($n_{\text{val}}=100$, $B=300$ item-clustered bootstrap replicates $\times 10$ splits, evaluated against the full human distribution on held-out test items):
1. **Even with $k = 1$ single human rater per item**, proper-score (nRPS) selection retains virtually its full advantage:
   - `humicroedit` ($k=1$): **+74.28** [+51.44, +97.83] vs Spearman, **+71.85** [+48.19, +94.88] vs Pearson (nRPS regret = **0.00**).
   - `sbic_offensive` ($k=1$): **+21.40** [+14.17, +28.24] vs Spearman, **+11.89** [+6.13, +18.03] vs Pearson (nRPS regret = **0.17**).
   - `dynasent_r1` ($k=1$): **+6.85** [+1.62, +13.39] vs Spearman, **+4.81** [+0.79, +9.88] vs Pearson (nRPS regret = **4.08**).
   - `dynasent_r2` ($k=1$): -0.14 [-3.71, +3.14] vs Spearman, +0.46 [-2.48, +4.23] vs Pearson (tie across all $k$).
2. **Exact algebraic invariance of finite-rater bias for selection:** Unbiased linear-in-$\hat{h}_k$ nRPS (`nRPS_u`) and naive plug-in nRPS (`nRPS_p`) yield **identical** argmin selections at every $k$, because the finite-rater variance term $\sum_m (\hat{C}_{k,m} - \hat{C}_{k,m}^2)$ depends only on $\hat{h}_k$ and cancels out identically across candidate judges $q$.
3. **Cohen's $\kappa$** improves over Spearman/Pearson on SBIC and DynaSent R1 but still suffers **52.6–58.9 sp** regret on Humicroedit.

## Results at $k=1$ vs $k=5$ (Held-out nRPS Skill Regret; Lower = Better)
| Dataset | $k$ | nRPS (unb/plug) | Brier (unb) | Spearman | Pearson | Cohen's $\kappa$ | Sp $-$ nRPS [95% CI] | Pe $-$ nRPS [95% CI] |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `humicroedit` | 1 | 0.00 / 0.00 | 26.13 | 74.28 | 71.85 | 58.88 | **+74.28** [+51.44, +97.83] | **+71.85** [+48.19, +94.88] |
| `humicroedit` | 5 | 0.00 / 0.00 | 29.60 | 69.36 | 64.65 | 57.38 | **+69.36** [+48.34, +93.12] | **+64.65** [+45.35, +87.21] |
| `sbic_offensive` | 1 | 0.17 / 0.17 | 0.00 | 21.56 | 12.06 | 3.14 | **+21.40** [+14.17, +28.24] | **+11.89** [+6.13, +18.03] |
| `sbic_offensive` | 5 | 0.10 / 0.10 | 0.00 | 21.91 | 11.47 | 2.13 | **+21.81** [+14.74, +28.03] | **+11.36** [+4.81, +17.59] |
| `dynasent_r1` | 1 | 4.08 / 4.08 | 3.38 | 10.93 | 8.89 | 4.41 | **+6.85** [+1.62, +13.39] | **+4.81** [+0.79, +9.88] |
| `dynasent_r1` | 5 | 3.07 / 3.07 | 2.15 | 10.47 | 8.32 | 3.69 | **+7.41** [+1.68, +13.93] | **+5.25** [+1.18, +11.10] |
| `dynasent_r2` | 1 | 3.92 / 3.92 | 4.19 | 3.78 | 4.38 | 5.49 | -0.14 [-3.71, +3.14] | +0.46 [-2.48, +4.23] |
| `dynasent_r2` | 5 | 3.49 / 3.49 | 3.91 | 3.42 | 3.81 | 4.50 | -0.08 [-3.26, +4.30] | +0.32 [-2.63, +3.91] |

Full table for $k \in \{1, 2, 3, 5\}$ in `results/finite_rater_exp104.csv`.

## Reproduce
`OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 experiments/104_finite_rater_noise_and_debiased_proper_scores_start_20Dec2026/scripts/run_exp104.py`


## Leak-Free Audit Update (12-20-2026, post-Mega-QA Round 1)
- Rerun with strictly item-disjoint outer clustered bootstrap (`assert len(np.intersect1d(vi, ti)) == 0`).
- At $k=1$ single human rater/item (`results/finite_rater_exp104.csv`): Humicroedit **+74.85 [+51.85, +97.20]** vs Spearman / **+73.09 [+49.30, +99.50]** vs Pearson; SBIC **+19.57 [+12.57, +26.33]** / **+12.72 [+5.65, +18.95]**; DynaSent R1 **+5.68 [-0.00, +12.10]** / **+4.25 [-0.09, +10.82]**; DynaSent R2 **+0.02 [-3.97, +4.49]**.
- Nominal $k=5$ uses `min(k, available)` (SBIC actual mean = 3.614 raters/item).
