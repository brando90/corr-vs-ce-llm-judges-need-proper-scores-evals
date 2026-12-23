# Experiment 126 Results: Multi-System Leaderboard & Exogenous Cohort Calibration Audit (126A) and Compute-Matched 20%-Budget Fast-to-Flagship LLM Judge Cascade (126B)

Evaluated with `n=100` single-vote validation labels (`80x5` cluster-disjoint outer bootstrap splits, post hoc exploratory, `$0.00` cash spend; `CodeSpec All-11` filtered to clean `N=159` `non_placeholder == 1` & `valid_mask.all(axis=1)` matching Exp 111). Bold denotes `95% CI > 0` (`lo > 0`).

## Part A: Multi-System Leaderboard & Exogenous Cohort Calibration Audit (`results/exp126_results.json`)

| Benchmark (`cohorts`) | Mean-Score RMSE Red. vs Sp Top-1 / Shrink (`%` scale) | Pass-Rate RMSE Red. vs Sp Top-1 / Shrink (pp) | Pairwise Order Acc. Diff vs Sp Top-1 (pp; Pr Abs.) |
|---|---:|---:|---:|
| `FRANK F6` (5 summarization systems) | **+3.53%** / **+3.13%** | **+3.53** / **+3.13** | +0.20 (86.5%) |
| `HelpSteer3 F6` (4 domain $\times$ length) | +0.11% / +0.28% | -0.17 / +0.46 | +0.83 (63.7%) |
| `CodeSpec All-11` (2 cohorts, `N=159`) | +3.37% / +2.96% | +4.01 / +3.45 | 0.00 (100.0%) |
| `HelpSteer2 F6` (4 slot $\times$ prompt-length) | **+3.55%** / **+3.00%** | **+2.96** / **+2.62** | -0.98 (72.5%) |
| **Mean across 4 benchmarks vs Sp (`0/4` CI `<0`)** | **+2.64%** / **+2.34%** | **+2.58** / **+2.41** | +0.01 (+0.12 Shrink) |
| **Mean across 4 benchmarks vs Pe (`0/4` CI `<0`)** | +1.35% / +1.05% | +1.30 / +1.13 | -0.14 (-0.04 Shrink) |

## Part B: Compute-Matched 20%-Budget Two-Stage Fast-to-Flagship LLM Judge Cascade (`results/exp126_results.json`)

| Multi-Tier Pool (`Fast -> Flagship`) | 20%-Cascade Pr vs Sp (sp) | 20%-Cascade Pr vs Pe (sp) | Within-Pr $U_{\mathrm{RPS}}$ vs Exact Rand 20% (sp) | 100%-Flagship Gain Recovered at 20% Budget |
|---|---:|---:|---:|---:|
| `Exp 96 DynaSent R1` (`7 -> 1`) | +4.60 | +3.43 | **+7.55** | 37.3% |
| `Exp 96 DynaSent R2` (`7 -> 1`) | -0.96 | -0.52 | +3.95 | 26.5% |
| `Exp 96 Humicroedit` (`7 -> 1`) | **+70.42** | **+64.36** | +2.06 | 22.8% |
| `Exp 96 SBIC` (`7 -> 1`) | **+13.66** | **+11.76** | +3.64 | 25.2% |
| `CodeSpec All-11` (`7 -> 4`, `N=159`) | **+27.62** | **+18.65** | **+5.85** | 62.3% |
| `HelpSteer2 F6` (`3 -> 3`) | +7.95 | +5.70 | +0.05 | n/a (fast tier slightly edges flagship) |
| `FRANK F6` (`3 -> 3`) | **+6.05** | **+3.22** | -0.26 | n/a (fast tier slightly edges flagship) |
| `HelpSteer3 F6` (`3 -> 3`) | +0.11 | +0.00 | +0.00 | 20.1% |
| **OW/API$\to$Flagship (5 pools)** | +23.07 | +19.54 | +4.61 | 22.8--62.3% |
| **Frontier-6 Lighter$\to$Heavy (3 pools)** | +4.70 | +2.97 | -0.07 | 20.1% (HS3) |
| **Mean across 8 pools (`0/8` CI `<0`)** | **+16.18** | **+13.32** | **+2.86** | **32.4%** (6/8 positive-gap pools) |
