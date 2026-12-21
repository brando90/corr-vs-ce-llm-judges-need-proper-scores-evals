# Experiment 102: Downstream Decisions & Thresholding Evaluation (Proper vs Correlation Selection) | start 12-20-2026

**TL;DR:** Testing Reviewer 2's objection that proper-score gains might not translate to concrete downstream decisions (the Exp 94 argmax-tie caveat), we evaluate held-out downstream regret across 5 decision tasks on Exp 94's 4 sets (7 open-weight judges, $n=100$, $B=500$ item-clustered bootstrap replicates $\times 10$ splits, two-sided Holm across 4 sets):
- **Mean-score estimation error:** Proper beats Spearman/Pearson by **+22.98 / +22.47 pp** on Humicroedit ($p_H=0.016$) and **+3.45 / +1.09 pp** on SBIC ($p_H=0.016, 0.024$); ties on DynaSent R1/R2.
- **Pass-rate estimation error:** **+47.74 / +47.12 pp** on Humicroedit ($p_H=0.016$) and **+6.20 / +4.58 pp** on SBIC ($p_H=0.016, 0.024$); ties on DynaSent R1/R2.
- **Cost-sensitive thresholding regret** (averaged over $c \in \{0.1, 0.25, 0.5, 0.75, 0.9\}$): **+14.71 / +14.29 pp** on Humicroedit ($p_H=0.016$) and **+3.52 / +2.48 pp** on SBIC ($p_H=0.016, 0.024$); ties on DynaSent R1/R2.
- **Selective abstention (AURC):** Wins on **3 of 4 sets** — Humicroedit (+9.48 / +9.17 pp), SBIC (+2.37 / +2.19 pp), DynaSent R1 (+2.13 / +1.46 pp), all $p_H \le 0.024$; tie on DynaSent R2.
- **Argmax 0–1 error:** Wins on **3 of 4 sets** — Humicroedit (+8.02 / +7.76 pp), SBIC (+6.00 / +4.95 pp), DynaSent R1 (+3.35 / +2.21 pp), all $p_H=0.016$; tie on DynaSent R2.
- **Zero reversals** across all 40 comparisons (5 metrics $\times$ 4 sets $\times$ 2 comparators).

## Exact Results Table (Percentage Points; Positive = Proper-Score Selection Has Lower Error/Cost)
| Metric | Dataset | Spearman $-$ Proper [95% CI] ($p_H$) | Pearson $-$ Proper [95% CI] ($p_H$) |
|---|---|---|---|
| Mean-score err | `humicroedit` | **+22.98** [+19.01, +26.72] (0.016) | **+22.47** [+18.79, +25.81] (0.016) |
| Mean-score err | `sbic_offensive` | **+3.45** [+1.69, +5.07] (0.016) | **+1.09** [+0.24, +2.26] (0.024) |
| Mean-score err | `dynasent_r1` | +0.76 [-1.85, +4.49] (1.000) | -0.19 [-1.81, +2.56] (0.894) |
| Mean-score err | `dynasent_r2` | -0.78 [-3.80, +2.58] (1.000) | -0.90 [-3.25, +1.25] (0.894) |
| Pass-rate err | `humicroedit` | **+47.74** [+41.51, +51.76] (0.016) | **+47.12** [+41.44, +51.07] (0.016) |
| Pass-rate err | `sbic_offensive` | **+6.20** [+4.32, +7.70] (0.016) | **+4.58** [+1.97, +7.03] (0.024) |
| Pass-rate err | `dynasent_r1` | -0.82 [-2.10, +1.08] (0.375) | -0.37 [-1.47, +1.11] (1.000) |
| Pass-rate err | `dynasent_r2` | -1.75 [-5.28, +1.98] (0.375) | -0.12 [-3.28, +3.60] (1.000) |
| Cost-sens. cost | `humicroedit` | **+14.71** [+12.37, +16.94] (0.016) | **+14.29** [+12.15, +16.38] (0.016) |
| Cost-sens. cost | `sbic_offensive` | **+3.52** [+2.51, +4.40] (0.016) | **+2.48** [+1.11, +3.77] (0.024) |
| Cost-sens. cost | `dynasent_r1` | -0.06 [-0.53, +0.44] (0.822) | +0.02 [-0.32, +0.42] (1.000) |
| Cost-sens. cost | `dynasent_r2` | -0.47 [-1.60, +0.76] (0.822) | -0.04 [-0.95, +1.03] (1.000) |
| Abstention AURC | `humicroedit` | **+9.48** [+7.58, +11.44] (0.016) | **+9.17** [+7.36, +10.94] (0.016) |
| Abstention AURC | `sbic_offensive` | **+2.37** [+1.48, +3.29] (0.016) | **+2.19** [+0.81, +3.68] (0.024) |
| Abstention AURC | `dynasent_r1` | **+2.13** [+0.68, +3.83] (0.016) | **+1.46** [+0.26, +2.98] (0.024) |
| Abstention AURC | `dynasent_r2` | -0.15 [-1.43, +1.02] (0.774) | +0.27 [-0.74, +2.09] (0.866) |
| Argmax 0–1 err | `humicroedit` | **+8.02** [+6.48, +9.71] (0.016) | **+7.76** [+6.21, +9.45] (0.016) |
| Argmax 0–1 err | `sbic_offensive` | **+6.00** [+4.08, +7.55] (0.016) | **+4.95** [+2.28, +7.57] (0.016) |
| Argmax 0–1 err | `dynasent_r1` | **+3.35** [+1.30, +5.84] (0.016) | **+2.21** [+0.54, +4.27] (0.016) |
| Argmax 0–1 err | `dynasent_r2` | -0.07 [-1.33, +1.37] (0.870) | -0.05 [-1.09, +1.19] (0.822) |

## Reproduce
`python3 experiments/102_downstream_decisions_and_leaderboard_ranking_start_20Dec2026/scripts/run_exp102.py`


## Leak-Free Audit Update (12-20-2026, post-Mega-QA Round 1)
- Fixed bootstrap-before-split item overlap by enforcing outer item-clustered multinomial weights over unique item IDs with strictly disjoint validation/test original items (`assert len(np.intersect1d(vi, ti)) == 0`).
- Leak-free results (`results/downstream_exp94.csv`): **0/40 Holm reversals**, **18/40 Holm-significant wins** for proper selection (all 10/10 on Humicroedit; 8/10 on SBIC; 12/40 small non-significant negative point estimates on DynaSent R1/R2; Holm-corrected over 4 datasets per metric-comparator family). Note: validation uses empirical item histograms.
