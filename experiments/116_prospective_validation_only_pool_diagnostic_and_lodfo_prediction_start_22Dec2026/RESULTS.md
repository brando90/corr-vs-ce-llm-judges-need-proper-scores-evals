# Experiment 116 Results: Prospective Validation-Only Pool Diagnostic & LODFO Prediction

**Date:** `2026-12-22`  
**Script:** `scripts/run_exp116_prospective_diagnostic.py`  
**Artifact:** `results/exp116_results.json` & `results/exp116_locked_prospective_model.json`  
**Verification:** `tests/test_exp116_guards.py` (`3/3` passed)

## Executive Summary

Directly answering the main methodological critique that the empirical phase boundary ($\rho_{\text{pool}}$ vs. held-out proper-score gain) could be post hoc, **Experiment 116** evaluates a strictly **validation-only** diagnostic $\hat{\Delta}_{\text{oof}}^{\text{val}}(S_{\text{val}})$ computed exclusively via 5-fold out-of-fold cross-validation inside the $n = 100$ single-vote validation split (zero access to test labels, zero tuned parameters) across all **13 local item-level judge pools** spanning **6 distinct dataset families** (`DynaSent`, `Humicroedit`, `SBIC`, `HelpSteer2`, `FRANK_CNNDM`, `Arena140k`; `80 × 5 = 400` cluster-disjoint splits per pool).

1. **Zero-tuning prospective accuracy (direct $\hat{\Delta}_{\text{oof}}^{\text{val}}$ vs. held-out $\Delta^{\text{test}}$):**
   - **vs. Spearman:** Spearman $r = 0.978$, Pearson $r = 0.992$, $\text{MAE} = 1.27\text{ sp}$, and **`13/13` (`100.0%`)** regime classification accuracy ($\Delta > +1.0\text{ sp}$ vs. $\le +1.0\text{ sp}$; `8/8` positive, `5/5` non-positive).
   - **vs. Pearson:** Spearman $r = 0.962$, Pearson $r = 0.994$, $\text{MAE} = 1.12\text{ sp}$, and **`13/13` (`100.0%`)** regime classification accuracy (`7/7` positive, `6/6` non-positive).
2. **Leave-One-Dataset-Family-Out (LODFO) generalization (1-feature ridge on $\hat{\Delta}_{\text{oof}}^{\text{val}}$):**
   - **vs. Spearman:** Spearman $r = 0.978$, Pearson $r = 0.991$, $\text{MAE} = 1.65\text{ sp}$, **`100.0%`** regime accuracy.
   - **vs. Pearson:** Spearman $r = 0.962$, Pearson $r = 0.994$, $\text{MAE} = 1.16\text{ sp}$, **`100.0%`** regime accuracy.
3. **Minimax safety of `Always-Proper` selection:**
   - Across all `13/13` pools, **`0/13`** have an `Always-Proper` 95% confidence interval below `0` against either Spearman or Pearson.
   - Mean held-out gain vs. Spearman is `+11.87 sp` for `Always-Proper` vs. `+11.56 sp` for gated selection ($\hat{\Delta}_{\text{oof}}^{\text{val}} > +1.0\text{ sp}$), confirming that practitioners can safely default to proper-score selection everywhere while using $\hat{\Delta}_{\text{oof}}^{\text{val}}$ to diagnose whether a pool is in the gain regime before touching held-out data.

## Per-Pool Results ($n = 100$, `80 × 5` Cluster-Disjoint Splits)

| Pool | Family | Type | $K$ | $N$ | $J$ | $\hat{\Delta}_{\text{oof}}^{\text{val}}$ vs. Sp (sp) | $\Delta^{\text{test}}$ vs. Sp (sp) | $\hat{\Delta}_{\text{oof}}^{\text{val}}$ vs. Pe (sp) | $\Delta^{\text{test}}$ vs. Pe (sp) | $\hat{p}_{\text{disagree}}$ (Sp) | Flag Rate (Sp) |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `exp94_humicroedit` | Humicroedit | Open-weight | 4 | 3,024 | 7 | `+75.57` | `+74.68` | `+75.22` | `+73.57` | `0.914` | `98.8%` |
| `exp96_humicroedit_codex` | Humicroedit | Dominant-mixed | 4 | 300 | 8 | `+45.27` | `+34.27` | `+32.97` | `+23.88` | `0.421` | `57.5%` |
| `exp94_sbic_offensive` | SBIC | Open-weight | 3 | 4,087 | 7 | `+20.15` | `+20.60` | `+11.41` | `+11.13` | `0.806` | `94.0%` |
| `exp112_helpsteer2_f5` | HelpSteer2 | Frontier | 5 | 480 | 5 | `+7.17` | `+7.08` | `+5.31` | `+4.57` | `0.600` | `76.8%` |
| `exp112b_helpsteer2_f6` | HelpSteer2 | Frontier | 5 | 480 | 6 | `+6.71` | `+5.91` | `+5.44` | `+4.70` | `0.655` | `79.0%` |
| `exp94_dynasent_r1` | DynaSent | Open-weight | 3 | 3,600 | 7 | `+6.26` | `+6.92` | `+4.83` | `+4.65` | `0.609` | `55.8%` |
| `exp113a_frank_f6` | FRANK_CNNDM | Frontier | 2 | 594 | 6 | `+3.80` | `+4.02` | `+2.45` | `+2.70` | `0.607` | `60.3%` |
| `exp96_dynasent_r1_codex` | DynaSent | Dominant-mixed | 3 | 300 | 8 | `+3.01` | `+1.36` | `+0.98` | `+0.17` | `0.142` | `17.0%` |
| `exp96_dynasent_r2_codex` | DynaSent | Dominant-mixed | 3 | 300 | 8 | `+0.37` | `+0.14` | `+0.08` | `+0.29` | `0.034` | `2.3%` |
| `exp114_arena_f4` | Arena140k | Frontier | 3 | 540 | 4 | `+0.21` | `+0.11` | `+0.19` | `+0.08` | `0.299` | `26.5%` |
| `exp96_sbic_offensive_codex` | SBIC | Dominant-mixed | 3 | 300 | 8 | `+0.05` | `0.00` | `0.00` | `0.00` | `0.009` | `0.3%` |
| `exp114c_arena_f6` | Arena140k | Frontier | 3 | 540 | 6 | `-0.21` | `+0.12` | `-0.36` | `+0.01` | `0.411` | `28.8%` |
| `exp94_dynasent_r2` | DynaSent | Open-weight | 3 | 720 | 7 | `-0.93` | `-0.87` | `-0.04` | `-0.23` | `0.518` | `35.0%` |

## Locked Prospective Model (`results/exp116_locked_prospective_model.json`)

Locked prior to `Exp 117` (`HelpSteer3` Preference) elicitation for zero-leakage prospective evaluation:
- **vs. Spearman (1-feature):** $\hat{\Delta}^{\text{test}} = 0.9363 \cdot \hat{\Delta}_{\text{oof}}^{\text{val}} - 0.1844$
- **vs. Pearson (1-feature):** $\hat{\Delta}^{\text{test}} = 0.9457 \cdot \hat{\Delta}_{\text{oof}}^{\text{val}} - 0.4203$
- **Direct zero-tuning rule:** predict gain regime ($\Delta^{\text{test}} > +1.0\text{ sp}$) iff $\hat{\Delta}_{\text{oof}}^{\text{val}} > +1.0\text{ sp}$.
