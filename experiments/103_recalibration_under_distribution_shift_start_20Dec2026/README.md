# Experiment 103: Post-Hoc Recalibration Under Distribution Shift (Stress-Testing H3) | start 12-20-2026

**TL;DR:** Stress-testing Reviewer 2's objection ("just pick by correlation and recalibrate") across **18 distribution shifts** on Exp 94's 4 sets (natural domain shift DynaSent R1$\leftrightarrow$R2; high$\leftrightarrow$low human agreement; short$\leftrightarrow$long text length; $n_{\text{val}}=100$ on source $A$, $B=300$ item-clustered bootstrap replicates, Exp 93 F2-style ridge-clipped temperature+bias recalibrator):
1. **Recalibrating on source $A$ beats deploying any raw uncalibrated open-weight judge on shifted target $B$ in 17/18 shifts** (gains of 12–71 skill points), because global open-weight miscalibration dominates shift error.
2. **Once both selectors are recalibrated on source $A$**, `Proper_Recal` vs `Spearman_Recal` is near-zero on Humicroedit (-0.3 sp) and DynaSent R1$\leftrightarrow$R2 (+0.2 to +1.2 sp), **stays positive on SBIC length shifts (+13.8 and +12.4 sp vs Spearman; +5.9 and +8.1 sp vs Pearson)**, and shows **one honest failure mode** under extreme agreement-stratum shift (`sbic_offensive:low->high`, -9.6 sp vs Spearman / -9.7 sp vs Pearson, where low-agreement raw proper selection picks a conservative judge).
3. **As-is (no recalibration)**, raw proper selection beats raw Spearman on 13/18 shifts (up to +102.3 sp on Humicroedit), again failing only on `sbic_offensive:low->high` (-43.7 sp).

## Selected Shift Results (nRPS Skill Points on Shifted Target $B$; Positive = Proper Wins)
| Shift ($A \to B$) | Raw Sp$-$Pr [95% CI] | Recal Sp$-$Pr [95% CI] | Recal Pe$-$Pr [95% CI] | RecalSp $-$ RawPr [95% CI] |
|---|---:|---:|---:|---:|
| `domain|dynasent_r1->r2` | +0.7 [-10.1, +13.3] | +0.2 [-7.8, +7.4] | +0.7 [-7.0, +7.4] | -24.7 [-37.3, -15.8] |
| `domain|dynasent_r2->r1` | +3.6 [-15.6, +24.6] | +1.2 [-4.1, +6.9] | +1.3 [-2.1, +7.0] | -22.3 [-39.3, -8.5] |
| `length|sbic_offensive:long->short` | +18.2 [0.0, +27.6] | **+13.8** [0.0, +26.1] | **+5.9** [0.0, +17.4] | -4.4 [-23.1, +14.5] |
| `length|sbic_offensive:short->long` | +23.4 [0.0, +41.5] | **+12.4** [0.0, +22.7] | **+8.1** [0.0, +18.2] | -26.4 [-42.1, -13.9] |
| `length|humicroedit:short->long` | +69.2 [+38.8, +138.6] | -0.3 [-1.1, +0.3] | -0.3 [-1.1, +0.3] | -65.2 [-69.6, -60.7] |
| `agreement|sbic_offensive:high->low` | +16.7 [0.0, +28.9] | -8.9 [-22.9, +1.2] | -3.6 [-16.0, +3.6] | -49.0 [-66.7, -27.5] |
| `agreement|sbic_offensive:low->high` | -43.7 [-69.6, -31.0] | -9.6 [-26.5, +1.0] | -9.7 [-26.2, -0.3] | -32.1 [-51.5, -20.0] |

Full 18-shift table in `results/shift_recal_exp103.csv`.

## Reproduce
`OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 experiments/103_recalibration_under_distribution_shift_start_20Dec2026/scripts/run_exp103.py`


## Audit Correction (12-20-2026, post-Mega-QA Round 1)
- Exact raw Spearman-positive count in `results/shift_recal_exp103.csv` is **14/18** (not 13/18); source recalibration beats raw deployment on **18/18** point estimates (**17/18** CIs > 0).
- Explicit counterexample: on `sbic:low->high`, raw proper selection reverses sharply (**-43.70 [-69.59, -30.97]** sp vs Spearman), reduced by recalibration to **-9.59 [-26.47, +1.04]** (Spearman) and **-9.74 [-26.23, -0.32]** (Pearson). None of the 18 recalibrated Spearman CIs excludes zero.
