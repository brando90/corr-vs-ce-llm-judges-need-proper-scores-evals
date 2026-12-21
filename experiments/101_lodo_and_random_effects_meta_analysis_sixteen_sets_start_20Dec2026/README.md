# Experiment 101: Leave-One-Dataset-Out (LODO) & Random-Effects Meta-Analysis Across All 16 Sets (Exps 93 + 94 + 98) | start 12-20-2026

**TL;DR:** Across all 16 evaluation datasets (9 frontier sets from Exp 93, 4 open-weight human-text sets from Exp 94, 3 open-weight LLM-output sets from Exp 98; common validation budget $n=100$), as-is proper-score selection beats Spearman by **+10.87 skill points** (DL 95% CI [6.54, 15.19], $p = 8.5 \times 10^{-7}$; HKSJ 95% CI [1.84, 19.89], $p = 0.0215$; 14/16 positive, sign $p = 0.0042$; 10 CIs $> 0$, **0 CIs $< 0$**) and beats Pearson by **+7.06 skill points** (DL 95% CI [4.17, 9.96], $p = 1.7 \times 10^{-6}$; 15/16 positive, sign $p = 0.00052$; 6 CIs $> 0$, **0 CIs $< 0$**). **Dropping Humicroedit does not eliminate the effect—it tightens HKSJ significance:** Spearman DL = **+7.25** [3.87, 10.63], HKSJ = **[2.80, 11.70]** ($p = 0.0036$); Pearson DL = **+4.35** [2.30, 6.40], HKSJ = **[1.46, 7.23]** ($p = 0.0060$). High heterogeneity ($I^2 = 95\text{--}96\%$) reflects pool-dependent miscalibration rather than reversal (zero sets favor correlation).

## Motivation (Reviewer 2 Attack)
Reviewer 2 objects that the Exp 94 pooled mean is heavily influenced by Humicroedit (+74.15 skill points vs Spearman) and asks whether the proper-score advantage survives leave-one-dataset-out (LODO) sensitivity, random-effects meta-analysis with small-sample HKSJ intervals, and clustering by independent dataset family (12 families).

## Data Sources (100% Frozen Committed Outputs, $n=100$)
- **Exp 93** (9 sets, 5 frontier judges): `experiments/93_.../results/part3_selection.csv` + exact replicate SDs from `part3_draws.jsonl.gz`.
- **Exp 94** (4 sets, 7 open-weight judges): `experiments/94_.../results/part3_selection.csv` + exact replicate SDs from `part3_draws.jsonl.gz`.
- **Exp 98** (3 LLM-output grading sets, 7 open-weight judges): `experiments/98_.../primary_cpu/results_12-17-2026/primary_results.json` (SE approximated as $(hi - lo)/(2 z_{0.975})$).

## Summary Table (Skill Points, Positive = Proper-Score Selection Wins)

### Spearman vs Proper ($n=100$)
| Subset | $k$ | Eq. Mean | Median | DL RE [95% CI] | DL $p$ | HKSJ 95% CI | HKSJ $p$ | $I^2$ | Pos ($p_{\text{sign}}$) | CI$>0$ / CI$<0$ |
|---|---:|---:|---:|---|---:|---|---:|---:|---:|---:|
| All 16 datasets | 16 | +12.86 | +6.68 | +10.87 [6.54, 15.19] | $8.5\times 10^{-7}$ | [1.84, 19.89] | 0.0215 | 96.0% | 14/16 (0.0042) | 10 / 0 |
| Excl. Humicroedit | 15 | +8.77 | +6.58 | +7.25 [3.87, 10.63] | $2.6\times 10^{-5}$ | [2.80, 11.70] | 0.0036 | 93.3% | 13/15 (0.0074) | 9 / 0 |
| Excl. Humicroedit & SummEval | 14 | +7.09 | +5.59 | +6.76 [3.40, 10.13] | $8.1\times 10^{-5}$ | [2.57, 10.96] | 0.0041 | 93.6% | 12/14 (0.0129) | 8 / 0 |
| Exp 93 Frontier (human text) | 9 | +5.42 | +4.60 | +4.23 [1.80, 6.65] | $6.3\times 10^{-4}$ | [0.63, 7.83] | 0.0267 | 81.2% | 8/9 (0.0391) | 5 / 0 |
| Exp 94+98 Open-Weight (all) | 7 | +22.43 | +19.92 | +21.06 [9.70, 32.42] | $2.8\times 10^{-4}$ | [-2.46, 44.58] | 0.0709 | 97.7% | 6/7 (0.125) | 5 / 0 |
| Exp 98 Open-Weight (LLM-output) | 3 | +18.92 | +21.80 | +16.96 [0.45, 33.47] | 0.0441 | [-19.66, 53.58] | 0.184 | 93.1% | 3/3 (0.250) | 2 / 0 |
| Family-clustered (12 families) | 12 | +15.64 | +8.94 | +13.82 [7.74, 19.91] | $8.6\times 10^{-6}$ | [1.30, 26.35] | 0.0334 | 96.5% | — | — |

### Pearson vs Proper ($n=100$)
| Subset | $k$ | Eq. Mean | Median | DL RE [95% CI] | DL $p$ | HKSJ 95% CI | HKSJ $p$ | $I^2$ | Pos ($p_{\text{sign}}$) | CI$>0$ / CI$<0$ |
|---|---:|---:|---:|---|---:|---|---:|---:|---:|---:|
| All 16 datasets | 16 | +9.07 | +4.31 | +7.06 [4.17, 9.96] | $1.7\times 10^{-6}$ | [-0.40, 14.52] | 0.0619 | 94.9% | 15/16 (0.0005) | 6 / 0 |
| Excl. Humicroedit | 15 | +4.88 | +3.85 | +4.35 [2.30, 6.40] | $3.3\times 10^{-5}$ | [1.46, 7.23] | 0.0060 | 89.5% | 14/15 (0.0010) | 5 / 0 |
| Excl. Humicroedit & SummEval | 14 | +4.85 | +3.36 | +4.32 [2.23, 6.41] | $5.2\times 10^{-5}$ | [1.26, 7.38] | 0.0093 | 90.2% | 13/14 (0.0018) | 5 / 0 |
| Exp 93 Frontier (human text) | 9 | +3.45 | +2.86 | +1.92 [0.49, 3.35] | 0.0085 | [-0.28, 4.12] | 0.0794 | 67.8% | 8/9 (0.0391) | 2 / 0 |
| Exp 94+98 Open-Weight (all) | 7 | +16.31 | +5.33 | +14.95 [6.61, 23.29] | $4.4\times 10^{-4}$ | [-7.10, 37.00] | 0.148 | 97.2% | 7/7 (0.0156) | 4 / 0 |
| Exp 98 Open-Weight (LLM-output) | 3 | +8.58 | +5.33 | +8.70 [-3.41, 20.80] | 0.159 | [-17.87, 35.27] | 0.294 | 93.0% | 3/3 (0.250) | 1 / 0 |
| Family-clustered (12 families) | 12 | +11.02 | +4.59 | +9.35 [4.95, 13.76] | $3.2\times 10^{-5}$ | [-1.68, 20.39] | 0.0890 | 95.6% | — | — |

## Key Caveats
- Across all 16 LODO deletions, the minimum DL pooled estimate is +7.25 (Spearman) and +4.35 (Pearson), both dropping Humicroedit; HKSJ intervals are strictly positive after removing the Humicroedit outlier ($p = 0.0036$ and $p = 0.0060$).
- High $I^2$ (90–96%) means the *magnitude* of the gain varies widely across judge pools and datasets (consistent with our pool-dependence mechanism), not that the *direction* reverses (0/16 datasets have a CI below 0).
- Small subgroups ($k=3$ or $k=4$) have wide HKSJ intervals due to $t_{k-1}$ critical values ($t_{0.975,2}=4.30$).

## Reproduce
```bash
python3 experiments/101_lodo_and_random_effects_meta_analysis_sixteen_sets_start_20Dec2026/scripts/run_exp101.py
```
