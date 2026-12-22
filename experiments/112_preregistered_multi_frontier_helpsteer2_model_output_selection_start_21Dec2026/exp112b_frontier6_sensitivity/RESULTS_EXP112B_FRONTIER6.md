# Exp 112b Exploratory Post Hoc Sensitivity: `Frontier-6` (Completing `anthropic__claude-opus-5-5`)

**Date:** 12-21-2026  
**Status:** Exploratory post hoc sensitivity only (frozen primary Exp 112 `Frontier-5` record is untouched).  
**Usable judges:** `6/6` (`anthropic__claude-opus-5-5`: `477/480` = `99.4%` valid; `$0.00` cash spend).

## Headline Sensitivity Results (`n = 100`, `B = 1,000 × 50` cluster-disjoint splits)
- **Opus 5.5 panel score:** `nRPS = 0.1580` (`+9.81` sp vs human base rate `0.1752`), `CE = 1.390`, `TVD = 0.481`, `Spearman = 0.580`, `Pearson = 0.666`, `bias = -0.431`.
- **Full `Frontier-6` (`n = 100`):** **`CONFIRMED`** — **+6.45** `[+3.34, +10.24]` sp vs Spearman ($p_{\text{Holm}} = 0.0040$), **+4.66** `[+2.18, +7.51]` sp vs Pearson ($p_{\text{Holm}} = 0.0040$); `CE +0.123/+0.073` nats; `TVD +1.90/+1.61 × 100`.
- **Leak-free `val_skill > 0` (`n = 100`, `11.11%` fallback):** **`CONFIRMED`** — **+5.15** `[+2.51, +8.31]` sp vs Spearman ($p_{\text{Holm}} = 0.0040$), **+4.18** `[+1.98, +6.59]` sp vs Pearson ($p_{\text{Holm}} = 0.0040$).
- **Dominance diagnostic:** joint-best share = `3.15%`.
