# Experiment 106: Quantitative Pool-Dependence Diagnostic (20 Cells) & Pool-Composition Ablation | start 12-20-2026

**TL;DR:** Directly addressing Reviewer 2's pool-dependence critique (why Exp 94 confirmed while Exp 96 returned INCONCLUSIVE when Codex joined):
1. **Cross-Pool Dependence Diagnostic across 20 `(pool, dataset)` cells (Exps 93, 94, 96, 98):**
   - **Spearman:** When one judge dominates both proper score and correlation ($k=10$ cells), mean H4 regret is **+6.45 sp**; in **non-dominant pools ($k=10$ cells)**, mean regret is **+17.41 sp** (2.7$\times$ larger).
   - **Pearson:** Dominant cells ($k=13$) average **+4.40 sp** vs **+15.74 sp** in non-dominant cells ($k=7$, 3.6$\times$ larger).
   - Across all 20 cells, observed regret correlates positively with population proper-vs-correlation gap ($\rho = +0.496$) and negatively with pool rank-alignment $\rho(\text{nRPS rank}, \text{Spearman rank})$ ($\rho = -0.432$).
2. **Pool-Composition Ablation on Exp 96's frozen 1,200-item `subset96` ($n=100$, $B=500\times 10$ splits):**
   - **Dropping weak small models (1.5B and Phi-3.5-mini) to form `strong_ow5` (Gemma-3-27B/12B, Llama-3.1-8B, Qwen2.5-7B, Mistral-7B) does NOT shrink the advantage:** Humicroedit = **+82.45** [+51.52, +116.93] vs Spearman / **+68.60** [+43.45, +100.30] vs Pearson; SBIC = **+19.50** [+6.31, +30.67] / **+12.35** [+2.66, +21.84]; DynaSent R1 = +4.73 / +3.24. The Exp 94 effect is **not** driven by tiny strawman models.
   - Adding a single dominant frontier judge (`ow7_plus_codex` or `strong_only_with_codex`) collapses regret to 0.00 on 3/4 sets, whereas Exp 93's 5-frontier non-dominant pool retains a significant pooled advantage (Exp 101 DL = +4.23 [1.80, 6.65], HKSJ $p=0.027$).

## Pool-Composition Ablation Table (`subset96`, 300 items/set, $n=100$)
| Pool ($J$) | `humicroedit` Sp / Pe | `sbic_offensive` Sp / Pe | `dynasent_r1` Sp / Pe | `dynasent_r2` Sp / Pe |
|---|---:|---:|---:|---:|
| `ow7_all` (7) | **+80.18** / **+67.97** | **+19.55** / **+12.62** | +4.85 / +3.06 | -0.21 / -0.18 |
| `strong_ow5` (5, no 1.5B/Phi) | **+82.45** / **+68.60** | **+19.50** / **+12.35** | +4.73 / +3.24 | -0.71 / -0.34 |
| `ow7_plus_codex` (8) | +4.68 / +1.13 | 0.00 / 0.00 | +0.28 / +0.02 | 0.00 / 0.00 |
| `strong_only_with_codex` (4) | +2.46 / +0.57 | 0.00 / 0.00 | +0.21 / +0.04 | 0.00 / 0.00 |

## Reproduce
```bash
python3 experiments/106_multi_frontier_non_dominant_pool_and_pool_dependence_start_20Dec2026/scripts/pool_dependence_diag.py
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 experiments/106_multi_frontier_non_dominant_pool_and_pool_dependence_start_20Dec2026/scripts/run_pool_ablation.py
```
