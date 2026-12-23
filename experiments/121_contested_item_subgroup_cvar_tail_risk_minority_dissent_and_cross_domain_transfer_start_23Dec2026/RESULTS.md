# Experiment 121 Results: Contested-Item Subgroup Regret, $\mathrm{CVaR}_{0.20}$ Tail Risk, Coarsened Binary Event Brier, and Zero-Target-Label OOD Transfer

- **Date:** `2026-12-23`
- **Artifacts:** `results/exp121_results.json`, `scripts/run_exp121.py`, `tests/test_exp121_guards.py` (`3/3` pytest pass)

## Part A — Unanimous vs. Contested Subgroup Regret, $\mathrm{CVaR}_{0.20}$ Tail Risk, & Coarsened Binary Event Brier (`7` Primary Multi-Rater Pools, $n=100$, `80 × 5` Splits)

| Held-Out Slice / Tail Metric | vs Spearman Mean / Med. (sp) | Pos / 7 (CI $>0$ / $<0$) | vs Pearson Mean / Med. (sp) | Pos / 7 (CI $>0$ / $<0$) |
| --- | ---: | :---: | ---: | :---: |
| **Contested (split-vote) $\nRPS$** | **+16.24** / +6.24 | 6/7 (5 / **0**) | **+12.94** / +3.06 | **7/7** (2 / **0**) |
| **Unanimous $\nRPS$** | **+24.60** / +9.07 | 5/7 (4 / **0**) | **+22.08** / +8.89 | 6/7 (2 / **0**) |
| **Worst-Quintile $\mathrm{CVaR}_{0.20}$** | **+24.41** / +13.55 | 6/7 (3 / **0**) | **+17.28** / +4.31 | 6/7 (1 / **0**) |
| **Coarsened Binary Event Brier** | **+29.85** / +6.35 | **7/7** (4 / **0**) | **+26.89** / +4.06 | **7/7** (2 / **0**) |

- **Takeaway:** Subgroup and $\mathrm{CVaR}_{0.20}$ differences are scaled by overall test base-rate $\nRPS$. Unstratified $n=100$ single-vote $\nRPS$ selection protects contested/split-vote items (`+16.24/+12.94` sp, `0/7` CIs `< 0`), unanimous items (`+24.60/+22.08` sp), worst-20% tail risk $\mathrm{CVaR}_{0.20}$ (`+24.41/+17.28` sp), and coarsened binary event probability calibration (`+29.85/+26.89` sp mean, `+6.35/+4.06` sp median, `7/7` positive against both correlations, `0/7` CIs `< 0`; events: funny on Humicroedit, offensive/maybe on SBIC, non-neutral on DynaSent, low-helpfulness on HelpSteer2, non-factual on FRANK, side-A preferred on HelpSteer3).

## Part B — Zero-Target-Label OOD Domain, Round & Position-Swap Selection Transfer (`6` Transfers, $n=100$, `80 × 5` Outer Cluster-Bootstrap Splits)

| Transfer (Source $\to$ 100% Disjoint Target) | vs Spearman [95% CI] (sp) | vs Pearson Mean (sp) |
| --- | ---: | ---: |
| `DynaSent OW7: R1 -> R2 (adversarial)` | +0.60 [$-$6.41, +8.06] | +0.63 |
| `DynaSent OW7: R2 -> R1 (natural)` | +2.46 [$-$6.67, +11.35] | +1.86 |
| `HelpSteer3 F6: leave-general-out` | +0.23 [$-$4.42, +3.48] | $-$0.12 |
| `HelpSteer3 F6: leave-stem-out` | +0.36 [$-$2.03, +3.06] | +0.39 |
| `HelpSteer3 F6: swap=False -> swap=True` | +0.76 [$-$1.42, +5.44] | +0.50 |
| `HelpSteer3 F6: swap=True -> swap=False` | +0.63 [$-$2.63, +3.88] | +0.27 |
| **Overall (`6` transfers, directional, 0/6 CI $>0$ or $<0$)** | +0.84 (**6/6** pos, **0** CI $< 0$) | +0.59 (5/6 pos, **0** CI $< 0$) |
