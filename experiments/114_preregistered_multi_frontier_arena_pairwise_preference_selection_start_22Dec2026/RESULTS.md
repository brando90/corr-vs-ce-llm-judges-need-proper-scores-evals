# Exp 114 Results (12-22-2026): Preregistered Multi-Frontier Chatbot Arena 140k Pairwise Preference Selection + Post Hoc 3-Company Frontier-5/Frontier-6 Sensitivities (`Exp 114b`/`114c`)

## 1. Headline Preregistered Verdict (`H114-primary`, `n = 100`, `B = 1,000 x 50` splits)
- **Frozen Registration:** Commit `21a64203b37504e5fe147632091d5545fe599fe8` (pointer `bb86dc4`, pushed to `origin/main` before any forecast; `verify_freeze()` passed against Git blobs and `labels_sha256 = c9a0686d...`).
- **Usable Pool (Frozen Gate `>= 95%`, `>= 4` judges, `>= 2` companies):** **`4` usable frontier judges across `2` companies (`OpenAI` + `Google`), each `540/540` (`100.0%`) valid** (`openai__gpt-6.3-astra`, `openai__gpt-6.2-astra`, `google__gemini-4-carbon-low`, `google__gemini-4-neon-low`). Excluded prior to scoring under `< 95%` gate: `anthropic__claude-opus-5-5` (`359/540 = 66.5%`, `~/.claude` context limit on 10 larger batches) and `anthropic__claude-sonnet-5-5` (`0/540`, `stanford-claude` 5-hour quota limit).
- **Verdict: `REFUTED` (under the `+1.0` sp practical-absence margin; zero reversal in favor of correlation).**
  - **vs Spearman (`n = 100`):** `+0.14 [-0.50, +1.00]` sp ($p_{\text{Holm}} = 1.0000$; CE `+0.001` nats; TVD `-0.09`).
  - **vs Pearson (`n = 100`):** `+0.12 [-0.38, +0.81]` sp ($p_{\text{Holm}} = 1.0000$; upper 95% CI `+0.81 < +1.0` sp triggers `REFUTED`).
  - **Why:** In sharp contrast to `Exp 99` (where `0/7` open-weight judges beat the Arena base rate `0.232`), **all `4/4` 2026 frontier judges beat the human base rate (`0.2347` nRPS, `left=38.7% / tie=24.6% / right=36.7%`) by `+1.76` to `+9.84` sp**, show near-exact marginal calibration (`mean_p_left 0.380–0.424`, `mean_p_tie 0.196–0.229`, `mean_p_right 0.353–0.398`), and are **strongly rank-aligned (`70.25%` joint dominance)** so every selector (`nRPS`, Spearman, Pearson, 3-way accuracy, linear $\kappa$) picks the same top judges (`gemini-4-carbon-low` `40–49%`, `gpt-6.3-astra` `24–32%`, `gemini-4-neon-low` `19–29%`, `gpt-6.2-astra` `0.3–4.2%`).
  - **Scientific boundary established:** Together with `Exp 112` (`HelpSteer2`, `7.25%` dominance -> `CONFIRMED` `+7.14/+4.76` sp) and `Exp 113A` (`FRANK CNN/DM`, `7.4%` dominance -> `CONFIRMED` `+4.42/+2.77` sp), `Exp 114` directly confirms our pool-dominance boundary (`Exp 106`) in a preregistered frontier study and demonstrates genuine falsifiability of the confirmatory rule.

## 2. Per-Judge Performance (`N = 540` Untruncated Prompt-Disjoint Arena 140k Battles)

| Judge | Company | Valid | nRPS | Skill (sp) | CE (nats) | TVD ($\times 100$) | Spearman | Pearson | 3-Way Acc | Linear $\kappa$ | Mean `[L, T, R]` |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `anthropic__claude-opus-5-5` (*Exp 114b*) | Anthropic | 540/540 | 0.2111 | +10.06 | 1.001 | 60.57 | 0.334 | 0.352 | 50.4% | 0.234 | `[0.413, 0.220, 0.367]` |
| `google__gemini-4-carbon-low` | Google | 540/540 | 0.2116 | +9.84 | 1.008 | 58.61 | 0.343 | 0.349 | 51.5% | 0.257 | `[0.424, 0.223, 0.353]` |
| `google__gemini-4-neon-low` | Google | 540/540 | 0.2136 | +8.99 | 1.011 | 58.16 | 0.326 | 0.341 | 50.9% | 0.247 | `[0.386, 0.220, 0.394]` |
| `openai__gpt-6.3-astra` | OpenAI | 540/540 | 0.2152 | +8.31 | 1.013 | 57.24 | 0.330 | 0.337 | 50.4% | 0.244 | `[0.380, 0.229, 0.391]` |
| `openai__gpt-6.2-astra` | OpenAI | 540/540 | 0.2306 | +1.76 | 1.067 | 57.03 | 0.270 | 0.278 | 47.4% | 0.177 | `[0.406, 0.196, 0.398]` |
| `anthropic__claude-sonnet-5-5` (*Exp 114c*) | Anthropic | 540/540 | 0.2313 | +1.46 | 1.109 | 59.92 | 0.225 | 0.235 | 46.5% | 0.166 | `[0.405, 0.119, 0.476]` |
| *Human Base Rate* | — | 540 | 0.2347 | 0.00 | — | — | — | — | — | — | `[0.387, 0.246, 0.367]` |

## 3. Pre-Specified Secondaries (`n = 100`) & Post Hoc `Exp 114b`/`114c` 3-Company `Frontier-5`/`Frontier-6` Sensitivities
- **Pairwise Arena Agreement (`H114-agreement`):** vs `argmax_acc`: `+0.14 [-0.79, +1.32]` sp ($p_{\text{Holm}} = 1.0000$); vs `linear_kappa`: `+0.14 [-0.75, +1.35]` sp ($p_{\text{Holm}} = 1.0000$).
- **Leak-Free 5-Fold CV Recalibration (`H114-cv-recal`, `200 x 10` shared splits):**
  - `1-param` tilt: CV5 vs Sp `+0.29 [-0.64, +1.70]`, vs Pe `+0.22 [-0.69, +1.36]` ($p_{\text{Holm}} = 1.0$); in-sample minus CV5 `+0.02 [-0.44, +0.54]` sp.
  - `2-param` temp+tilt: CV5 vs Sp `+0.02 [-0.75, +0.85]`, vs Pe `+0.00 [-0.74, +0.73]` ($p_{\text{Holm}} = 1.0$); in-sample minus CV5 `+0.03 [-0.50, +0.71]` sp.
- **Leak-Free `val_skill > 0` (`6.77%` fallback):** `+0.13 [-0.50, +0.88]` sp (Sp) / `+0.12 [-0.38, +0.81]` sp (Pe, $p_{\text{Holm}} = 1.0$).
- **`no_both_bad` (`N = 491`):** `+0.17 [-0.51, +1.14]` sp (Sp) / `+0.16 [-0.40, +1.09]` sp (Pe, $p_{\text{Holm}} = 1.0$).
- **Downstream (`H114-downstream`, pp):** `left_mae` `-0.14/-0.17`, `tie_mae` `+0.01/-0.00`, `right_mae` `-0.13/-0.08`, `acc_3way` `+0.12/+0.08`, `aurc` `-0.04/-0.06` (all $p_{\text{Holm}} = 1.0$).
- **Post Hoc `Exp 114b` 3-Company `Frontier-5` (`exp114b_frontier5_sensitivity/`, completing `claude-opus-5-5` to `540/540` in `6`-battle chunks without touching frozen `forecasts/`):** All `5/5` judges beat base rate (`+1.76` to `+10.06` sp), joint dominance `55.70%`, same verdict **`REFUTED`** (`+0.15 [-0.68, +1.30]` sp vs Sp, `+0.04 [-0.61, +0.93]` sp vs Pe, $p_{\text{Holm}} = 1.0000$).
- **Post Hoc `Exp 114c` 3-Company `Frontier-6` (`exp114c_frontier6_sensitivity/`, additionally completing `claude-sonnet-5-5` to `540/540` via `personal-claude` without touching frozen `forecasts/` or `exp114b`):** All `6/6` frontier judges across `3` companies beat base rate (`+1.46` to `+10.06` sp), joint dominance `55.70%`, same verdict **`REFUTED`** (`+0.15 [-0.70, +1.37]` sp vs Sp, `+0.04 [-0.64, +0.97]` sp vs Pe, $p_{\text{Holm}} = 1.0000$).
