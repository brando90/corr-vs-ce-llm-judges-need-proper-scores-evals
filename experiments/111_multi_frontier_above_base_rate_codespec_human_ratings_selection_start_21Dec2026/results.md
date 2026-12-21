# Experiment 111 Results: Multi-Frontier (3-Company) & Above-Base-Rate Model-Output Judge Selection (`CodeSpec-A` / `CodeSpec-B`)

**Doc link:** <https://github.com/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/111_multi_frontier_above_base_rate_codespec_human_ratings_selection_start_21Dec2026/results.md>

**TLDR:** On two task-disjoint 6-class model-output human-rating sets (`CodeSpec-A`: 25 tasks, 100 outputs, 318 ratings; `CodeSpec-B` clean `S20`: 20 tasks, 60 outputs, 165 ratings; pooled `S45`: 45 tasks, 160 outputs, 483 ratings; **post hoc** on frozen forecasts), 4 frontier judges from 3 companies (`OpenAI`, `Google`, `Anthropic`) plus `gpt-5.4-verbal` all beat the human base rate on `CodeSpec-A` (`skill +18.74%` to `+46.88%`) and `S45` (`+40.06%` to `+53.38%`), while `gpt-6-astra` collapses to `-33.28%` skill on `CodeSpec-B` despite Spearman `+0.557` (H1). Across 8 primary task-disjoint selection cells (`B = 1,000 × 50` splits, `0` task overlap), proper-score (`nRPS`) selection is positive in `7/8` cells vs Spearman and `7/8` vs Pearson (`0` CIs `< 0`), reaching **+11.56 `[+0.16, +35.75]` sp** on `S45 All-11` (`m_val=28`, ~100 items; `+14.63` `[+2.41, +36.32]` at `m_val=22`, `+18.35` `[+7.18, +33.40]` at `m_val=12`), **+4.27 / +5.71 sp** when restricted strictly to `skill > 0` judges, and small/null differences (`-4.19` to `+3.64` sp) inside `Frontier-4` alone (`0` Holm-significant across the 8-cell family due to small task counts `T = 20–45`).

- **Status:** DONE
- **Completed:** 12-21-2026 17:47 CST
- **Classification:** Post hoc (`\posthoc`) on frozen sister-study forecasts and de-identified human rating histograms (`$0.00` spend, local Mac CPU). Never added to the paper's standalone `\prereg` confirmatory tally.
- **Protocol freeze commit:** `47730f13813bb9d70e83c9b0e2d292d9a3ae187e`
- **Factual count correction to initial `PROTOCOL.md`:** Actual clean `CodeSpec-B` (`S20`, 20 non-placeholder tasks, 60 items) contains **`165`** human ratings (not `156`), so clean pooled `S45` contains **`483`** ratings (`318 + 165`, not `474`) and `S50` contains `513` (`318 + 195`). Also, `0/11` judges had raw `skill > 0` on `CodeSpec-B` (`S20`) alone (`claude-opus-5-5-high` `-3.54%`, `gemini-4-argon-high` `-4.16%`), so the oracle `Above-Base-Rate` (`skill > 0`) sub-pool has `J >= 2` on `CodeSpec-A` (`J = 5`) and `CodeSpec-Pool S45` (`J = 6`), giving `8` evaluable primary cells.

## 1. Per-Judge Skill & Spearman (`CodeSpec-A`, `CodeSpec-B S20`, `CodeSpec-Pool S45`)

| Judge (Tier, Company) | `CodeSpec-A` skill / Sp | `CodeSpec-B` (`S20`) skill / Sp | `CodeSpec-Pool` (`S45`) skill / Sp |
| --- | ---: | ---: | ---: |
| `gemini-4-argon-high` (Frontier, Google) | **+46.88%** / +0.578 | -4.16% / +0.669 | **+53.38%** / +0.863 |
| `claude-opus-5-5-high` (Frontier, Anthropic) | **+42.00%** / +0.539 | -3.54% / +0.615 | **+52.25%** / +0.844 |
| `gemini-4-neon-high` (Frontier, Google) | **+33.47%** / +0.415 | -10.96% / +0.597 | **+47.65%** / +0.795 |
| `gpt-6-astra` (Frontier, OpenAI) | **+46.02%** / +0.674 | **-33.28%** / +0.557 (H1) | **+44.12%** / +0.860 |
| `gpt-5.4-verbal` (API, OpenAI) | **+18.74%** / +0.661 | -22.60% / +0.408 | **+40.06%** / +0.772 |
| `gpt-5.4-native` (API, OpenAI) | -75.90% / +0.319 | -29.24% / +0.623 (H1) | **+12.45%** / +0.735 |
| `gpt-4.1-native` (API, OpenAI) | -9.99% / +0.304 | -154.58% / +0.435 | -8.60% / +0.806 (H1) |
| `gpt-4.1-verbal` (API, OpenAI) | -2.81% / +0.190 | -189.94% / +0.527 (H1) | -17.62% / +0.776 (H1) |
| `gpt-oss-20b-verbal` (Open-wt, OpenAI-OW) | -103.42% / +0.305 | -51.07% / +0.370 | -1.75% / +0.502 (H1) |
| `qwen3-8b-native` (Open-wt, Alibaba-OW) | -168.26% / +0.074 | -75.10% / +0.105 | -26.70% / +0.545 (H1) |
| `qwen3-8b-verbal` (Open-wt, Alibaba-OW) | -266.24% / -0.177 | -171.42% / +0.064 | -83.02% / +0.012 |

## 2. Primary Within-Pool Leak-Free Selection (`B = 1,000 × 50` Task-Disjoint Splits, Skill Points)

Positive values favor proper-score (`nRPS`) selection over correlation. Two-sided bootstrap `p` and 8-cell Holm `p_Holm`.

| Cell (`Set / Pool / m_val`) | $J$ | vs Spearman [95% CI] | $p$ / $p_{\text{Holm}}$ | vs Pearson [95% CI] | $p$ / $p_{\text{Holm}}$ | Sp CE (nats) | Sp TVD ($\times 100$) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `S45__All11__m28` (45t, 159i) | 11 | **+11.56** [+0.16, +35.75] | .0519 / .4156 | +1.55 [-1.81, +9.58] | .5834 / 1.000 | +0.37 | +2.28 |
| `A__All11__m12` (25t, 99i) | 11 | +11.56 [-7.67, +44.41] | .3117 / 1.000 | +3.30 [-3.02, +18.37] | .4456 / 1.000 | +0.14 | +2.25 |
| `B20__All11__m10` (20t, 60i) | 11 | +32.45 [-6.01, +87.90] | .1099 / .7692 | +12.11 [-19.65, +69.82] | .6753 / 1.000 | +0.85 | +6.90 |
| `S45__Frontier4__m28` (45t, 160i) | 4 | +3.64 [-1.19, +9.39] | .1938 / 1.000 | +0.96 [-1.48, +4.46] | .6094 / 1.000 | +0.13 | +0.20 |
| `A__Frontier4__m12` (25t, 100i) | 4 | -4.19 [-18.23, +4.67] | .3497 / 1.000 | +1.14 [-4.66, +11.39] | .8172 / 1.000 | -0.01 | -1.98 |
| `B20__Frontier4__m10` (20t, 60i) | 4 | +3.15 [-4.14, +16.98] | .6494 / 1.000 | -0.06 [-5.01, +7.99] | .8292 / 1.000 | +0.10 | +0.62 |
| `S45__AboveBase__m28` (45t, 160i) | 6 | +4.27 [-1.40, +11.28] | .1898 / 1.000 | +1.30 [-1.82, +7.36] | .6474 / 1.000 | +0.16 | +0.55 |
| `A__AboveBase__m12` (25t, 100i) | 5 | +5.71 [-10.82, +29.76] | .4575 / 1.000 | +2.65 [-3.25, +13.88] | .4975 / 1.000 | +0.04 | +1.46 |

## 3. Secondary Sensitivities & Cross-Pool Transfer (`CodeSpec-A <-> CodeSpec-B`)

- **Validation task budget curve (`S45__All11`):** `m_val = 6` (`+17.70` `[+6.79, +29.11]`, `p = 0.0040`), `m_val = 12` (`+18.35` `[+7.18, +33.40]`, `p = 0.0020`), `m_val = 22` (`+14.63` `[+2.41, +36.32]`, `p = 0.0060`), `m_val = 28` (`+11.56` `[+0.16, +35.75]`).
- **Uniform `1/6` imputation (`160/160` items):** `S45__All11_Imputed__m28` = `+12.13` `[+0.54, +36.70]` (`p = 0.0320`), matching common-valid `+11.56`.
- **Single-rater validation (`k = 1`):** `S45__All11__m28__k1` = `+14.47` `[-0.61, +46.08]` (Sp), `+2.26` `[-2.28, +13.30]` (Pe).
- **Leak-free train-filtered `val_skill > 0` (protocol-compliant empty-set fallback to validation-best `nRPS`):** `S45__All11_TrainPos__m28` = `+5.95` `[-1.03, +17.60]` (Sp), `+1.33` `[-1.81, +7.28]` (Pe); `A__All11_TrainPos__m12` = `+5.86` `[-9.62, +27.04]` (Sp), `+2.70` `[-3.37, +14.15]` (Pe); `B20__All11_TrainPos__m10` = `+0.73` `[-4.21, +7.43]` (Sp), `-0.99` `[-7.12, +3.72]` (Pe). *(Note: the primary `Above-Base` rows in Table 2 are oracle-conditioned on full-set `skill > 0`.)*
- **Cross-pool shift transfer (`0` shared tasks/items, disjoint rater cohorts):**
  - `A -> B20` (`All-11`): Raw Sp `+10.60` `[-30.05, +48.53]`, Raw Pe `-4.05` `[-40.32, +26.25]`; source-recalibrated H3 Sp `+18.50`, Pe `+2.87`.
  - `B20 -> A` (`All-11`): Raw Sp `+19.29` `[-25.31, +160.47]`, Raw Pe `-3.61` `[-32.23, +6.70]`; H3 Sp `+38.21`, Pe `-27.59`.
  - `A -> B20` (`Frontier-4`): Raw Sp `+11.09` `[-31.41, +45.69]`, Raw Pe `-3.93` `[-39.38, +21.17]`.
  - `B20 -> A` (`Frontier-4`): Raw Sp `-2.12` `[-15.50, +7.06]`, Raw Pe `-3.20` `[-16.91, +2.56]`.
- **20-Set Descriptive Meta-Analysis Sensitivity (`experiments/101_.../results/meta_analysis_20sets_codespec_sensitivity.json`):**
  - Adding `CodeSpec-A` + `CodeSpec-B` (`All-11`): **Spearman DL `+13.25` `[+8.66, +17.85]`**, **HKSJ `[+4.82, +21.69]`, `p = 0.0039`** (`18/20` positive, `12` CIs `> 0`, `0` CIs `< 0`; all `7/7` LLM-output sets positive, DL `+24.48`, HKSJ `p = 0.0128`); **Pearson DL `+8.98` `[+5.87, +12.09]`**, **HKSJ `[+1.87, +16.09]`, `p = 0.0161`** (`19/20` positive, `8` CIs `> 0`, `0` CIs `< 0`; `7/7` LLM-output positive, DL `+14.73`, HKSJ `p = 0.0428`).
  - Adding `CodeSpec-A` + `CodeSpec-B` (`Frontier-4`): **Spearman DL `+11.96` `[+7.54, +16.39]`**, **HKSJ `[+3.63, +20.30]`, `p = 0.0073`** (`17/20` positive, `0` CIs `< 0`); **Pearson DL `+8.38` `[+5.37, +11.39]`**, **HKSJ `[+1.39, +15.38]`, `p = 0.0214`** (`18/20` positive, `0` CIs `< 0`).

## 4. Verification & Reproducibility
- `python3 -m pytest -q experiments/111_multi_frontier_above_base_rate_codespec_human_ratings_selection_start_21Dec2026/tests/test_exp111.py` -> `3 passed in 0.13s`.
- Zero PII, zero rater identifiers, and zero deanonymizing strings verified across `data/*`.
