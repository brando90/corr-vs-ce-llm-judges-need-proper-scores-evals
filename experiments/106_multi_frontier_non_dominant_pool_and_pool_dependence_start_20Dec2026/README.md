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


## Part C: Two-Frontier Same-Family Pool on Matched 480 Items (`vals_codex__gpt-6.2-astra` + `codex__gpt-6.3-astra`)
Adding a second same-family frontier judge (`vals_codex__gpt-6.2-astra`, 120 items/set = 480 frozen items in `data_frozen/vals_codex__gpt-6.2-astra.jsonl`, $n_{\text{val}}=60$, $B=500\times 10$ splits, Holm across 4 sets):
- **Population alignment:** Both frontier judges sit at nearly the same skill/correlation plateau (`dynasent_r1`: +53.79 vs +51.10; `dynasent_r2`: +53.01 vs +53.34; `humicroedit`: +2.42 vs +2.12; `sbic_offensive`: +49.55 vs +49.09), both far above the 7 open-weight judges on 3/4 sets.
- **`two_frontier_only` ($J=2$):** Regret is $\approx 0.00$ sp on all 4 sets ($-0.01$ to $+0.09$ sp).
- **`ow7_plus_2frontier` ($J=9$):** Joint frontier dominance keeps regret near 0 on `dynasent_r2` ($-0.01$ / $+0.08$ sp) and `sbic_offensive` ($+0.06$ / $+0.02$ sp), while noisy validation correlation on `humicroedit` still yields mean regret **+41.35 sp** $[-0.33, +129.44]$ vs Spearman and **+23.46 sp** $[-0.57, +99.19]$ vs Pearson (and $+4.47$ / $+1.03$ sp on `dynasent_r1`).

| Pool ($J$, $N=120$/set, $n_{\text{val}}=60$) | `humicroedit` Sp / Pe | `sbic_offensive` Sp / Pe | `dynasent_r1` Sp / Pe | `dynasent_r2` Sp / Pe |
|---|---:|---:|---:|---:|
| `ow7_all` (7) | **+76.67** / **+75.23** | +11.67 / +10.30 | +3.24 / +1.96 | +3.12 / +1.08 |
| `ow7_plus_gpt63` (8) | +46.66 / +27.38 | +0.06 / 0.00 | +5.07 / +0.93 | +0.07 / +0.26 |
| `ow7_plus_gpt62` (8) | +53.69 / +34.05 | +0.05 / 0.00 | +12.23 / +3.74 | -0.01 / +0.14 |
| `ow7_plus_2frontier` (9) | +41.35 / +23.46 | +0.06 / +0.02 | +4.47 / +1.03 | -0.01 / +0.08 |
| `two_frontier_only` (2) | +0.01 / -0.03 | +0.03 / +0.03 | +0.02 / +0.09 | -0.01 / -0.05 |

Reproduce Part C: `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 experiments/106_multi_frontier_non_dominant_pool_and_pool_dependence_start_20Dec2026/scripts/run_two_frontier_ablation.py`


## Leak-Free Audit Update (12-20-2026, post-Mega-QA Round 1)
- Parts B and C rerun with strictly item-disjoint outer clustered bootstrap (`assert len(np.intersect1d(vi, ti)) == 0`) and finite-replicate p-value floor `(1+count)/(1+B)`.
- Part B (`results/pool_composition_ablation_exp106.csv`): `strong_ow5` retains **+83.63 [+54.68, +114.65]** (Humicroedit) and **+20.08 [+8.43, +30.70]** (SBIC); adding Codex collapses regret to 0.00 on 2/4 sets (SBIC, DynaSent R2) with +1.85 on R1 and +16.89 on Humicroedit.
- Part C (`results/two_frontier_ablation_exp106.csv`, first 120 items/set of `subset96`): `two_frontier_only` is near 0 (-0.23 to +0.11 sp); `ow7_plus_2frontier` yields +53.52 [-0.22, +135.92] ($p_{\text{Holm}}=0.479$) vs Spearman and +37.97 [-0.46, +120.10] ($p_{\text{Holm}}=1.000$) vs Pearson on Humicroedit.
