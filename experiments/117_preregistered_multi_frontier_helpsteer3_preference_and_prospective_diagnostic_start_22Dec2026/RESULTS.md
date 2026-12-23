# Experiment 117 Results: Preregistered Multi-Frontier `HelpSteer3-Preference` ($K = 7$) & Prospective `Exp 116` Diagnostic Test

**Date:** `2026-12-22`  
**Registration Commit (`REG_COMMIT`):** `eafd57451008d550499620639ecc3df426dddde7` (`0` forecasts on disk at freeze)  
**Registration Pointer (`POINTER_COMMIT`):** `70452ff3f467f5b05c121be4e15dce071bb84028`  
**Pre-Freeze Review:** `REVIEW_REGISTRATION.md` (`Gemini Carbon High`, all 3 blockers & 5 minors resolved prior to `REG_COMMIT`)  
**Artifact:** `results/exp117_results.json` & `results/exp117_judge_table.csv`  
**Spend:** `$0.00` (subscription CLIs only across 3 companies)

## Headline Results

1. **Preregistered Confirmatory Verdict (`H117-primary`, $n = 100$, `B = 1,000 × 50` prompt-disjoint splits):** **`INCONCLUSIVE`**
   - **vs. Spearman:** `+0.70 [-0.25, +1.86] sp` ($p_{\text{Holm}} = 0.3716$; CE `+0.011` nats; TVD `-0.07`).
   - **vs. Pearson:** `+0.53 [-0.48, +1.59] sp` ($p_{\text{Holm}} = 0.3716$; CE `+0.010` nats; TVD `-0.48`).
   - **Pool geometry:** All `6/6` frontier judges across all `3` companies passed the `>= 95%` usability gate (`480/480` for OpenAI & Google, `474/480 = 98.75%` for Anthropic) and all `6/6` strongly beat the human base rate (`0.1974`) by `+21.90` to `+36.33 sp`. Crucially, pool rank alignment is exact ($\rho_{\text{pool}} = +1.000$) with **45.50% pooled any-judge joint-win** and **35.50% max single-judge joint-win** (`gpt-6.3-astra`), placing `Exp 117` directly in the predicted transition/aligned regime between `Exp 112`/`113A` (`CONFIRMED`, `7%` dominance) and `Exp 114` (`REFUTED`, `70.25%` pooled / `48.95%` max-judge dominance). Zero reversal (`0` CIs `< 0`).

2. **Co-Registered Prospective Validation-Only Diagnostic Test (`H117-prospective`, Zero Test Leakage):** **EXACT MATCH (`2/2`)**
   - Applying `Exp 116`'s frozen validation-only 5-fold OOF diagnostic $\hat{\Delta}_{\text{oof}}^{\text{val}}(S_{\text{val}})$ (trained strictly on `Exps 94–114` with zero `HelpSteer3` data, computed purely from $n = 100$ single-vote validation labels):
     - **vs. Spearman:** predicted $\hat{\Delta}_{\text{oof}}^{\text{val}} = +0.75\text{ sp}$ (locked 1-feat `+0.51`, 2-feat `+0.77`) vs. realized **`+0.70 sp`** -> absolute error **`0.05 sp`**, **`prospective_regime_match_sp = True`** (`<= +1.0 sp`).
     - **vs. Pearson:** predicted $\hat{\Delta}_{\text{oof}}^{\text{val}} = +0.56\text{ sp}$ (locked 1-feat `+0.11`, 2-feat `+0.38`) vs. realized **`+0.53 sp`** -> absolute error **`0.04 sp`**, **`prospective_regime_match_pe = True`** (`<= +1.0 sp`).
   - Combined with `Exp 116`'s `13` historical pools, the zero-tuning validation-only diagnostic now achieves **`14/14` (`100.0%`)** regime classification accuracy across **7 dataset families**.

3. **$K = 7$ Multi-Rater Ordinal Dispersion Audit (`H117-dispersion`, $\Delta\mu = 0$, identical $\rho$):**
   - **`Full - Sharp Adj`:** **`+23.38 sp`** (**`6/6`** frontier judges win; range `+13.26` to `+33.21 sp`; high-disagreement pairs `n=89`: `+25.93 sp` vs. low-disagreement pairs `n=391`: `+23.28 sp`).
   - **`Full - MaxEnt`:** **`+1.08 sp`** (**`6/6`** frontier judges beat even the mean-only maximum-entropy baseline; range `+0.29` to `+1.42 sp`).

## Per-Judge Performance (`T = 480` pairs, `1,440` human votes, base-rate `nRPS = 0.1974`, human LOVO `nRPS = 0.0582`)

| Judge | Company | Valid | `nRPS` | Skill (sp) | CE (nats) | Spearman | Pearson | 3-Way Acc | $\kappa_{\text{lin}}$ | $\kappa_{\text{quad}}$ | `Full-Adj` (sp) | `Full-MaxEnt` (sp) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `openai__gpt-6.3-astra` | OpenAI | 480 | `0.1256` | `+36.33` | `1.550` | `0.733` | `0.730` | `78.3%` | `0.554` | `0.714` | `+16.57` | `+1.24` |
| `openai__gpt-6.2-astra` | OpenAI | 480 | `0.1284` | `+34.95` | `1.590` | `0.733` | `0.730` | `78.3%` | `0.560` | `0.708` | `+13.26` | `+1.42` |
| `google__gemini-4-neon-low` | Google | 480 | `0.1312` | `+33.54` | `1.594` | `0.710` | `0.702` | `76.3%` | `0.533` | `0.681` | `+22.88` | `+1.11` |
| `google__gemini-4-carbon-low` | Google | 480 | `0.1353` | `+31.45` | `1.599` | `0.696` | `0.691` | `77.5%` | `0.501` | `0.651` | `+25.92` | `+1.24` |
| `anthropic__claude-opus-5-5` | Anthropic | 474 | `0.1447` | `+26.69` | `1.674` | `0.669` | `0.667` | `73.8%` | `0.446` | `0.596` | `+28.45` | `+0.29` |
| `anthropic__claude-sonnet-5-5` | Anthropic | 474 | `0.1541` | `+21.90` | `1.670` | `0.579` | `0.578` | `72.9%` | `0.355` | `0.452` | `+33.21` | `+1.17` |

## Secondary Analyses (`n = 100`)

- **Leak-free `val_skill > 0` (`0.0%` fallback):** `+0.70 [-0.25, +1.86]` sp vs. Sp, `+0.53 [-0.48, +1.59]` sp vs. Pe.
- **Agreement selectors (`nRPS` minus selector):** vs. `acc_7way` `+0.70 [-0.74, +2.26]`, vs. `acc_3way` `+1.64 [-0.01, +3.68]`, vs. $\kappa_{\text{lin}}$ `+0.13 [-1.04, +1.32]`, vs. $\kappa_{\text{quad}}$ `-0.08 [-1.07, +0.96]`.
- **Cluster-grouped CV5 recalibration (`60 × 5` splits):** Raw `+0.50 / +0.18` -> CV5 1p `+0.57 / +0.25` (in-sample minus CV5 `+0.04`) -> CV5 2p `+0.36 / -0.05`.
- **Downstream tasks (vs. Sp / Pe):** `expected_pref_mae` `+0.009 / -0.001`, `acc_3way` `+0.19 / +0.05 pp`, `aurc` `+0.28 / +0.23 pp` (all small/n.s., consistent with the aligned low-regret regime).
