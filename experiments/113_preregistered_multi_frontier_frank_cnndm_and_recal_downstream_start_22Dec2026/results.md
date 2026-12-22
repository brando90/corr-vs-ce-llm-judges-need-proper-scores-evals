# Exp 113 Results Ledger (12-22-2026)

- **Freeze commit (Study 113A):** `fe72b3e0ad062e9a237b50e6d8b60242b28561dd` (2-step pointer `7dbf5bf`, pushed to `origin/main` before any forecast).
- **Pre-freeze review:** [`REVIEW_REGISTRATION.md`](REVIEW_REGISTRATION.md) (`vals-codex gpt-6.3-astra medium`; all 6 findings resolved prior to freeze).
- **Round-robin routing (`$0.00` cash spend, `0` Cursor/Grok):** `vals-codex` (`gpt-6.3-astra`, `gpt-6.2-astra` serialized), `personal-claude` (`claude-opus-5-5`), `stanford-claude` (`claude-sonnet-5-5`), `personal-google-agy` (`gemini-4-carbon-low`, `gemini-4-neon-low`, `useG1Credits:false`). `stanford-codex` failed live tiny probe (`workspace out of credits`) and failed over cleanly.

## Study 113A Judge Panel (`T = 198` Unseen FRANK CNN/DM Articles, `N = 594` Summaries, `1,782` Votes)

| Judge | Valid | nRPS | Skill (sp) | CE (nats) | TVD | Spearman | Pearson | Bias |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `anthropic__claude-sonnet-5-5` | 594/594 | **0.1571** | **+37.17** | **0.482** | 0.199 | 0.711 | **0.772** | +0.024 |
| `anthropic__claude-opus-5-5` | 576/594 | 0.1601 | +35.96 | 0.491 | 0.203 | 0.736 | 0.771 | +0.057 |
| `google__gemini-4-neon-low` | 594/594 | 0.1773 | +29.07 | 0.567 | 0.207 | 0.719 | 0.742 | +0.054 |
| `openai__gpt-6.3-astra` | 594/594 | 0.1787 | +28.53 | 0.624 | 0.200 | **0.738** | 0.766 | +0.093 |
| `google__gemini-4-carbon-low` | 594/594 | 0.1811 | +27.57 | 0.588 | 0.207 | 0.712 | 0.744 | +0.085 |
| `openai__gpt-6.2-astra` | 594/594 | 0.1853 | +25.89 | 0.700 | **0.197** | 0.737 | 0.755 | +0.064 |
| In-sample base rate (`50.17%`) | — | 0.2500 | 0.00 | 0.693 | 0.360 | — | — | 0.000 |

## Study 113A Selection Results (`B = 1,000 × 50` Article-Disjoint Splits)

| Arm | vs Spearman [95% CI] | vs Pearson [95% CI] | $p_{\text{Holm}}$ (Sp / Pe) |
|---|---:|---:|---:|
| **Primary as-is (`n = 100`)** | **+4.42 [+2.26, +6.88]** sp | **+2.77 [+1.32, +4.44]** sp | **0.0040 / 0.0040** |
| Secondary `n = 25` | +2.18 [+0.52, +4.21] sp | +1.50 [+0.25, +3.04] sp | 0.0240 / 0.0240 |
| Secondary `n = 50` | +3.26 [+1.35, +5.44] sp | +2.16 [+0.89, +3.80] sp | 0.0040 / 0.0040 |
| Secondary `n <= 200` (capped at distinct val items, mean `187.36`) | +5.22 [+2.71, +8.14] sp | +2.95 [+1.29, +4.93] sp | 0.0040 / 0.0040 |
| **Calibration-controlled `H113-recal` (`n = 100`)** | **+3.78 [+1.77, +6.39]** sp | **+1.18 [+0.29, +2.33]** sp | **0.0040 / 0.0060** |
| Leak-free `val_skill > 0` (`n = 100`, `0.02%` fb) | +4.37 [+2.25, +6.80] sp | +2.75 [+1.31, +4.43] sp | 0.0040 / 0.0040 |
| `ignore-GramE` (`n = 100`) | +5.11 [+2.94, +7.70] sp | +2.62 [+1.17, +4.42] sp | 0.0040 / 0.0040 |
| `unanimous` (`N = 345`, `n = 100`) | +2.93 [+0.04, +6.89] sp | +1.35 [+0.07, +3.06] sp | 0.0639 / 0.0639 |
| Downstream `mean_fact_mae` (`n = 100`) | +2.20 [+1.08, +3.35] pp | +1.37 [+0.56, +2.36] pp | 0.0040 / 0.0040 |
| Downstream `pass_rate_mae` (`n = 100`) | -1.37 [-2.71, -0.28] pp | -0.81 [-1.73, -0.12] pp | 0.0320 / 0.0320 |
| Downstream `top1_article_acc` (`n = 100`) | -0.85 [-3.31, +1.13] pp | -0.62 [-2.22, +0.64] pp | 0.7233 / 0.7233 |
| Downstream `aurc` (`n = 100`) | +0.47 [-0.07, +1.09] pp | +0.26 [-0.07, +0.65] pp | 0.1958 / 0.1958 |

## Study 113B Post Hoc Companion Audit (`HelpSteer2` Frozen `Exp 112`/`112b`)

| Pool / Metric (`n = 100`) | vs Spearman [95% CI] | vs Pearson [95% CI] | $p_{\text{Holm}}$ (Sp / Pe) |
|---|---:|---:|---:|
| `Frontier-5` `recal_nrps_sp` | +1.25 [+0.05, +2.57] sp | +0.55 [-0.27, +1.49] sp | 0.0959 / 0.2018 |
| `Frontier-5` `mean_grade_mae` | **+0.144 [+0.080, +0.214]** | **+0.110 [+0.060, +0.172]** | **0.0040 / 0.0040** |
| `Frontier-5` `pass_rate_ge3_mae` | **+5.61 [+3.22, +8.26]** pp | **+4.36 [+2.39, +6.71]** pp | **0.0040 / 0.0040** |
| `Frontier-5` `pairwise_choice_acc` | -1.07 [-3.56, +0.94] pp | -1.15 [-3.42, +0.68] pp | 0.5155 / 0.5155 |
| `Frontier-6` `recal_nrps_sp` | +1.02 [-0.07, +2.22] sp | +0.37 [-0.34, +1.17] sp | 0.1279 / 0.3377 |
| `Frontier-6` `mean_grade_mae` | **+0.140 [+0.089, +0.207]** | **+0.116 [+0.073, +0.166]** | **0.0040 / 0.0040** |
| `Frontier-6` `pass_rate_ge3_mae` | **+5.69 [+3.65, +8.08]** pp | **+4.84 [+3.10, +6.79]** pp | **0.0040 / 0.0040** |
| `Frontier-6` `pairwise_choice_acc` | -0.85 [-3.29, +1.23] pp | -0.94 [-3.03, +1.03] pp | 0.6074 / 0.6074 |
