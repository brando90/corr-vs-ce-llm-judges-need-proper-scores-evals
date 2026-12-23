# Experiment 118 Results: Validation-Budget Scaling, Top-2 Proper Simplex Ensembling, and Paired Tier-Transition Synthesis

- **Date:** `2026-12-23`
- **Artifacts:** `results/exp118_results.json`, `scripts/run_exp118.py`, `tests/test_exp118_guards.py` (`3/3` pytest pass)
- **Pools evaluated (Parts A & B):** `12` self-contained Git-tracked item-level pools across `6` dataset families (`Exp 94` x4 open-weight, `Exp 96` x4 Codex-dominated mixed, `Exp 112/112b` HelpSteer2 F5/F6, `Exp 113A` FRANK CNN/DM F6, `Exp 117` HelpSteer3-Preference F6).

## Part A — Validation-Budget Scaling ($n \in \{25, 50, 100, 150, 200\}$, `60 × 5` cluster-disjoint splits)

| Budget $n$ | $r_{\mathrm{Pe}}$ (Sp) | $r_{\mathrm{Sp}}$ (Sp) | OOF MAE (sp) | 1-Split OOF SD (sp) | Pool Regime Acc. | Always-Proper CIs $< 0$ (Sp / Pe) | Min Pool Mean (Sp) |
| ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| 25 | 0.998 | 0.986 | 3.31 | 25.64 | 91.7% (11/12) | **0 / 0** | +0.63 |
| 50 | 0.999 | 0.979 | 1.16 | 17.58 | 91.7% (11/12) | **0 / 0** | +0.39 |
| 100 | 0.993 | 0.977 | 1.27 | 13.20 | **100.0% (12/12)** | **0 / 0** | $-$0.10 |
| 150 | 0.988 | 0.998 | 1.55 | 11.95 | **100.0% (12/12)** | **0 / 0** | $-$1.45 |
| 200 | 0.990 | 0.993 | 1.54 | 11.49 | 91.7% (11/12) | **0 / 0** | $-$1.13 |

- **Takeaway:** `Always-Proper` selection exhibits **`0/12` 95% CIs below zero** against both Spearman and Pearson at every tested validation budget (`0/60` pool-budget cells), while single-split Spearman OOF standard deviation falls `2.2×` from `25.64` sp ($n=25$) to `11.49` sp ($n=200$). Against Pearson, `pool_r_pe_pe` stays in `[0.980, 0.999]` with regime accuracy `75.0%` at $n=25$, `91.7%` at $n\in\{50,100,150\}$, and `100.0%` at $n=200$. Note: smaller pools cap at distinct validation items as $n$ increases (`Exp 96` $\approx 95$, `HS2/HS3` $\approx 151$, `FRANK` $\approx 188$ at $n=200$); private-label `Arena 140k` (`Exp 114/114c`) is excluded from Parts A & B and included in Part C.

## Part B — Leak-Free Top-2 Proper Simplex Ensemble ($n = 100$, `80 × 5` cluster-disjoint splits)

| Comparison | All-12 Mean (sp) | Median (sp) | Pos / 12 | CI $>0$ / CI $<0$ | Frontier-4 Mean | OW-4 Mean | Dominant-4 Mean |
| --- | ---: | ---: | :---: | :---: | ---: | ---: | ---: |
| `Top-2 Proper` vs `Top-2 Spearman` | **+10.98** | +4.24 | 10/12 | 8 / **0** | +3.48 | +19.66 | +9.80 |
| `Top-2 Proper` vs `Top-2 Pearson` | **+9.23** | +2.98 | **12/12** | 6 / **0** | +2.26 | +17.38 | +8.06 |
| `Top-2 Proper` vs `Top-1 Proper` | $-$3.27 | $-$1.55 | 4/12 | 2 / 5 | **+0.55** | **+4.89** | **$-$15.24** |
| `Top-2 Proper` vs `Top-1 Spearman` | +9.18 | +6.80 | 9/12 | 8 / 2 | +5.34 | +30.66 | $-$8.46 |
| `Top-2 Proper` vs `Top-1 Pearson` | +7.10 | +4.21 | 9/12 | 7 / 3 | +3.78 | +27.69 | $-$10.17 |
| `Top-1 Proper` vs `Top-1 Spearman` | +12.45 | +5.58 | 9/12 | 4 / **0** | +4.79 | +25.77 | +6.78 |
| `Top-1 Proper` vs `Top-1 Pearson` | +10.36 | +3.70 | 9/12 | 4 / **0** | +3.23 | +22.80 | +5.07 |

- **Takeaway:** Proper-score selection beats correlation even for equal-weight Top-2 ensembles (`+10.98/+9.23` sp, `0/12` CIs `< 0`). Comparing `Top-2 Proper` against `Top-1 Proper` reveals a clean regime split: equal-weight averaging gains mainly on DynaSent (`+11.61/+15.07` sp, `2/4` OW CIs `> 0`, while `Humicroedit` is `-4.08` sp CI `< 0`; `Frontier-4` mean `+0.55` sp with `0/4` CIs `> 0` and HS2 F5/F6 sharing 480 items), **and hurts dominant-judge pools (`-15.24` sp) by diluting the single dominant judge with a weaker runner-up**. Hence `Top-1 Proper` remains the minimax-safe default (`0/12` CIs `< 0` across all regimes).

## Part C — Paired Open-Weight-7 vs. Frontier-6 Tier-Transition Synthesis ($n = 100$)

| Benchmark | Open-Weight-7 (Sp / Pe, sp) | Multi-Company Frontier-6 (Sp / Pe, sp) | Prereg. Frontier (Sp / Pe, sp) | Shift $\Delta$ (F6 $-$ OW, sp) |
| --- | ---: | ---: | ---: | ---: |
| HelpSteer2 ($K=5$) | **+21.80 / +18.69** (Exp 98) | **+6.45 / +4.66** (Exp 112b) | +7.14 / +4.76 (Exp 112 F5) | $-$15.35 / $-$14.03 |
| Arena 140k ($K=3$) | **+34.67 / +32.82** (Exp 99) | **+0.15 / +0.04** (Exp 114c) | +0.14 / +0.12 (Exp 114 F4) | $-$34.52 / $-$32.77 |
| FRANK CNN/DM ($K=2$) | **+21.24 / +12.15** (Exp 109) | **+4.42 / +2.77** (Exp 113A) | +4.42 / +2.77 (Exp 113A) | $-$16.82 / $-$9.38 |

- **Takeaway:** Upgrading from open-weight to multi-company frontier judges compresses selection regret on all three paired benchmarks (`HelpSteer2`: `3.4×` compression while remaining `CONFIRMED`; `FRANK CNN/DM`: `4.8×` compression while remaining `CONFIRMED` both as-is and after recalibration; `Arena 140k`: collapse into the rank-aligned `REFUTED` boundary), matching our pool-dependence framework.
