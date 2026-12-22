# Exp 112 One-Page Summary: Preregistered Multi-Frontier (3-Company) HelpSteer2 Selection (12-21-2026)

**Verdict:** **`CONFIRMED`** (`FREEZE_SHA = 959071b`, `$0.00` spend, `T = 240` `HelpSteer2` prompt clusters, `N = 480` LLM responses, `1,692` human votes, `B = 1,000 × 50` prompt-cluster-disjoint splits).

- **Primary (`Frontier-5`, 3 companies, `n = 100`):** Selecting by `nRPS` saves **+7.14 `[+3.52, +11.28]` sp** vs Spearman ($p_{\text{Holm}} = 0.0040$; `CE +0.151` nats, `TVD +1.58 × 100`) and **+4.76 `[+2.17, +7.84]` sp** vs Pearson ($p_{\text{Holm}} = 0.0040$; `CE +0.089` nats, `TVD +1.05 × 100`).
- **Leak-free above-base-rate (`val_skill > 0`, `n = 100`, `13.92%` fallback):** Still **`CONFIRMED`**, saving **+5.49 `[+2.58, +9.08]` sp** vs Spearman and **+4.14 `[+1.82, +6.76]` sp** vs Pearson (both $p_{\text{Holm}} = 0.0040$; `CE +0.108/+0.074` nats, `TVD +1.19/+0.89 × 100`).
- **Mechanism:** `3/5` frontier judges beat the human base rate (`0.1752` nRPS): `gemini-4-neon-low` (`0.1478`, `+15.63` sp, `bias = -0.232`, `nRPS`-best in `99.95%` of draws, approaching human LOVO `0.1418`), `gpt-6.3-astra` (`0.1563`, `+10.80` sp, `bias = -0.404`, `Spearman`-best `72.6%`, `Pearson`-best `78.4%`), and `gemini-4-carbon-low` (`0.1607`, `+8.26` sp), while `gpt-6.2-astra` (`-3.83` sp, `bias = -0.561`) ranks second on Spearman (`0.576` > `gemini-4-neon-low`'s `0.564`). Joint-best dominance share is only `7.25%`.
- **Caveats:** `anthropic__claude-opus-5-5` (`90.0%` valid) was excluded by the frozen `>= 95%` usability gate prior to scoring (`5/6` usable across all `3` companies, `100.0%` valid); `HelpSteer2` is a public corpus previously used in Exps 24/25/98 (new frontier verbalized forecasts).

Full receipts: [`results.md`](results.md), [`exp112_results.json`](results/exp112_results.json), [`exp112_summary.csv`](results/exp112_summary.csv).
