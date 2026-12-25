# Experiment 128 Results — Full Cost-Aware Fast$\to$Flagship Pareto Routing Curve & Within-Cluster Multi-Response Pairwise Preference Audit

**Date:** 25 Dec 2026 (`$0.00` cash spend, strict offline local readers; `n=100`, `80x5` cluster-disjoint splits)

## Part 128A — 8-Pool Fast$\to$Flagship Compute-Budget Pareto Frontier ($\alpha \in [0, 1]$)

| Routing Policy | Mean `AUCSC` (sp) | Median `AUCSC` (sp) | Diff vs `Proper + U_RPS` (sp) | Pos / 8 | CI `> 0` / 8 | CI `< 0` / 8 |
|---|---:|---:|---:|---:|---:|---:|
| `Proper + U_RPS` | **+27.13** | **+35.10** | — | — | — | — |
| `Proper + Shannon Entropy` | +27.11 | +35.04 | +0.02 | 4/8 | 0/8 | 0/8 |
| `Proper + Least-Confidence` | +27.11 | +35.04 | +0.02 | 5/8 | 0/8 | 1/8 |
| `Proper + Exact Random` | +24.12 | +33.61 | **+3.01** | 6/8 | 4/8 | **0/8** |
| `Pearson + U_RPS` | +19.05 | +33.52 | **+8.08** | 7/8 | 2/8 | **0/8** |
| `Spearman + U_RPS` | +16.97 | +31.96 | **+10.16** | 7/8 | 4/8 | **0/8** |

**Key Takeaway:** Proper-score judge selection drives the dominant Pareto frontier lift (`+10.16` sp vs Spearman, `+8.08` sp vs Pearson, `0/8` CIs `< 0`), while calibrated uncertainty routing (`U_RPS`, Shannon entropy, and least-confidence are statistically tied within `0.02` sp) adds `+2.99` to `+3.01` sp over exact random routing (`0/8` CIs `< 0`).

## Part 128B — 3-Benchmark Within-Cluster Multi-Response Pairwise Preference & Best-of-$k$ Reranking

| Benchmark (Multi-Resp. Clusters) | Pair Acc `Top-1 Pr` / `Shrink` / `Sp` | Pair Acc `Pr-Sp` / `Shr-Sp` (pp) | BoK Regret Red. `Pr-Sp` / `Shr-Sp` (%) | Cal RMSE Red. `Pr-Sp` / `Shr-Sp` (%) | $\mathrm{nRPS}$ Gain `Pr-Sp` / `Shr-Sp` (sp) |
|---|---:|---:|---:|---:|---:|
| `exp113a_frank_f6` (198) | 85.30% / 86.20% / 86.08% | -0.78 / +0.12 | -0.22 / +0.01 | +2.10 / +2.57 | +4.69 / +5.70 |
| `exp112b_helpsteer2_f6` (240) | 72.84% / 74.34% / 73.89% | -1.06 / +0.45 | -0.39 / +0.08 | +1.72 / +1.92 | +6.02 / +6.75 |
| `exp111_codespec_all11` (45) | 69.03% / 69.98% / 67.40% | +1.63 / +2.58 | +0.74 / +0.50 | +3.11 / +3.31 | +14.67 / +15.54 |
| **3-Benchmark Mean** | — | **-0.07 / +1.05** (`0/3` CI `<0`) | **+0.04 / +0.19** | **+2.31 / +2.60** | **+8.46 / +9.33** |

**Key Takeaway:** Proper-score selection does NOT sacrifice within-prompt RLHF / Best-of-$k$ reranking: `Top-1 Proper` preserves pairwise preference accuracy vs. Spearman (`-0.07` pp, `0/3` CI `< 0`) and Best-of-$k$ regret (`+0.04%`) while cutting item-mean RMSE ($\|\mathbb{E}_q[Y] - \mathbb{E}_{\hat H}[Y]\|_2/(K-1)$) by `+2.31%` and gaining `+8.46` sp $\mathrm{nRPS}$, and `Simplex-J-Shrink` beats Spearman in point estimates on all 3/3 benchmarks on every metric (`+1.05` pp pairwise accuracy [`0/3` CI `>0`/`<0`], `+0.19%` Best-of-$k$ regret reduction [`0/3` CI `>0`/`<0`], `+2.60%` item-mean RMSE reduction [`2/3` CI `>0`], `+9.33` sp $\mathrm{nRPS}$ [`2/3` CI `>0`]).
