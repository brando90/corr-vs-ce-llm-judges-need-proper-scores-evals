# Exp 112 Results Ledger (Complete — `CONFIRMED`)

**Date:** 12-21-2026
**Status:** COMPLETE — **Headline Primary Verdict (`n = 100`, 2-test Holm): `CONFIRMED`**
**Pre-Forecast Freeze Commit:** `959071b31ef729918f408135cd46f13a69887804` (pushed to `origin/main` before any `HelpSteer2` forecast was elicited; pre-freeze `agy` review `qa/prefreeze_protocol_review_agy.md` returned `VERDICT: GO`).
**Spend:** `$0.00` cash API spend (`0` Cursor credits; subscription CLIs only).
**Receipts:** `results/exp112_results.json`, `results/exp112_summary.csv`, `forecasts/forecast_sha256_manifest.json`, `tests/test_exp112.py` (`4/4` `pytest` pass).

## 1. Usability Gate & Pool Composition (Homogeneous Verbalized Elicitation)
- `5` of `6` preregistered frontier judges spanning all `3` companies (`OpenAI`, `Anthropic`, `Google`) passed the frozen `>= 95%` (`>= 456/480`) usability gate with **`480/480 (100.0%)` valid simplex rows** (`0` imputed rows):
  - `openai__gpt-6.3-astra`: `480/480` (`100.0%`) — PASS
  - `openai__gpt-6.2-astra`: `480/480` (`100.0%`) — PASS
  - `anthropic__claude-sonnet-5-5`: `480/480` (`100.0%`) — PASS
  - `google__gemini-4-carbon-low`: `480/480` (`100.0%`) — PASS
  - `google__gemini-4-neon-low`: `480/480` (`100.0%`) — PASS
- `anthropic__claude-opus-5-5`: `432/480` (`90.0%`; 2 batches returned `0/24` valid) — **excluded automatically before scoring labels** per `PROTOCOL.md` §3 (`5 >= 4` usable judges and `3 >= 3` companies satisfy the primary gate).

## 2. Full Judge-Human Agreement Panel (`N = 480` responses, `T = 240` prompts, `1,692` votes)
Human leave-one-vote-out (LOVO) reference (`n_items_ge2 = 480`): `nRPS = 0.1418`, `CE = 4.610`.
In-sample pooled human base rate: `nRPS = 0.1752` (`skill = 0.00` sp), `CE = 1.432`, `TVD = 0.507`.
Uniform reference: `nRPS = 0.2193` (`skill = -25.21` sp), `CE = 1.609`, `TVD = 0.585`.

| Frontier Judge | nRPS ↓ | nRPS Skill (sp) ↑ | CE (nats) ↓ | TVD ↓ | Spearman ↑ | Pearson ↑ | Kendall τ-b ↑ | ICC(A,1) ↑ | ICC(C,1) ↑ | MAE ↓ | Mean Bias |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `google__gemini-4-neon-low` | **0.1478** | **+15.63** | **1.341** | **0.447** | 0.564 | 0.653 | 0.415 | 0.605 | 0.622 | **0.677** | **-0.232** |
| `openai__gpt-6.3-astra` | 0.1563 | +10.80 | 1.429 | 0.455 | **0.587** | **0.667** | **0.433** | **0.606** | **0.656** | 0.720 | -0.404 |
| `google__gemini-4-carbon-low` | 0.1607 | +8.26 | 1.396 | 0.470 | 0.550 | 0.623 | 0.403 | 0.545 | 0.598 | 0.767 | -0.419 |
| `openai__gpt-6.2-astra` | 0.1819 | -3.83 | 1.829 | 0.487 | 0.576 | 0.630 | 0.423 | 0.552 | 0.629 | 0.823 | -0.561 |
| `anthropic__claude-sonnet-5-5` | 0.1890 | -7.86 | 1.593 | 0.532 | 0.464 | 0.545 | 0.339 | 0.378 | 0.480 | 0.929 | -0.653 |

- **Non-dominant frontier pool (`Exp 98` §6 diagnostic, `2,000` prompt-cluster bootstrap draws):** Maximum joint-best share is **`7.25%`** (`google__gemini-4-neon-low`), far below `90%`. `google__gemini-4-neon-low` is `nRPS`-best in **`99.95%`** of draws, while `openai__gpt-6.3-astra` is `Spearman`-best in **`72.60%`** and `Pearson`-best in **`78.35%`** of draws (`openai__gpt-6.2-astra` is `Spearman`-best in `14.95%` despite negative raw skill `-3.83` sp and harsh `-0.561` mean bias).
- **Above-base-rate pool:** `3` of `5` frontier judges strictly beat the human base rate (`+8.26` to `+15.63` sp), directly resolving the Exp 98/99/100 "below base rate" limitation.

## 3. Selection Regret Results (`B = 1,000 × 50` Prompt-Cluster-Disjoint Splits)
Positive differences favor proper-score (`nRPS`) selection over correlation selection.

| Arm / Validation Budget | `n_used_min` | vs Spearman nRPS [95% CI] (sp) | `p_Holm` | vs Pearson nRPS [95% CI] (sp) | `p_Holm` | Sp / Pe CE (nats) | Sp / Pe TVD (×100) | Verdict |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| **Primary Frontier-5 (`n = 100`)** | 100 | **+7.14** [+3.52, +11.28] | **0.0040** | **+4.76** [+2.17, +7.84] | **0.0040** | **+0.151 / +0.089** | **+1.58 / +1.05** | **CONFIRMED** |
| Secondary Frontier-5 (`n = 25`) | 25 | **+6.93** [+3.79, +10.48] | 0.0040 | **+5.53** [+2.90, +8.75] | 0.0040 | +0.134 / +0.102 | +1.83 / +1.47 | CONFIRMED |
| Secondary Frontier-5 (`n = 200`*) | 134 | **+7.02** [+3.40, +11.95] | 0.0040 | **+4.44** [+2.05, +7.68] | 0.0040 | +0.149 / +0.082 | +1.48 / +0.91 | CONFIRMED |
| **Leak-Free `val_skill > 0` (`n = 100`)** | 100 | **+5.49** [+2.58, +9.08] | **0.0040** | **+4.14** [+1.82, +6.76] | **0.0040** | **+0.108 / +0.074** | **+1.19 / +0.89** | **CONFIRMED** |

*\*Note on `n = 200` secondary budget:* Under outer cluster bootstrap of `G = 240` prompt clusters with replacement, the validation half holds `~76` unique clusters (`~152` distinct items; minimum `134`), so `n_use = min(200, len(val_items))` caps transparently at `n_used_min = 134`. Primary `n = 100` achieves `n_used_min = 100` in 100% of draws. In the leak-free `val_skill > 0` arm, `< 2` judges passed the validation base-rate filter in `13.92%` of splits (falling back to the full 5-judge pool). At primary `n = 100`, `nRPS` selects the test-half oracle in `81.1%` of draws vs `25.0%` for Spearman (`mean_regret`: `1.02` sp for `nRPS` vs `8.16` sp for Spearman and `5.78` sp for Pearson).

## 4. Caveats
- `HelpSteer2` is a public benchmark previously studied in Exps 24/25/98 (though zero frontier verbalized forecasts had ever been collected on these `480` analysis responses prior to freeze `959071b`).
- One of the 6 registered judges (`anthropic__claude-opus-5-5`) failed the `95%` usability gate (`90.0%`) due to 2 empty/refused batches and was excluded before label inspection per protocol.
- Prompt+response texts were capped at `900`/`1,200` chars per batch item in `elicit_frontier_exp112.py` identically for all 6 judges.
