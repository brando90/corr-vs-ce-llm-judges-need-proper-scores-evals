# Experiment 129 Results (`2026-12-25`, `$0.00` Offline CPU, Post Hoc Exploratory)

## Part A: Symmetric Matched-Budget 2p & Stacking Recalibration Shootout (`80 × 5` Splits)

Across `all_12` (12 pools), `dedup_11` (11 pools), and `primary_7` (7 strictly distinct corpora), all 10 pipelines use ONLY the exact same $n_{\text{use}} = \min(n, |\text{val}|)$ single human ratings:

| Budget $n$ (`all_12`) | `Top-1 Pr` | `Shrink` | `Pr+1p` | `Sp+1p` | `Pr+2p` | `Shrink+2p` | `Sp+2p` | `Pe+2p` | `Pr+2p - Sp+2p` (`CI>0 / <0`) | `Pr+2p - Pe+2p` (`CI>0 / <0`) | `Shrink+2p - Sp+2p` (`CI>0 / <0`) | `Shrink+2p - Pe+2p` (`CI>0 / <0`) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 15 | +16.00 | +18.91 | +17.70 | +4.65 | **+21.96** | **+23.43** | +18.09 | +17.65 | **+3.86** (1 / 0) | **+4.31** (0 / 0) | **+5.34** (1 / 0) | **+5.78** (1 / 0) |
| 25 | +17.96 | +21.13 | +20.64 | +8.83 | **+26.67** | **+27.55** | +23.48 | +23.93 | **+3.20** (1 / 0) | **+2.74** (1 / 0) | **+4.08** (1 / 0) | **+3.62** (2 / 0) |
| 50 | +19.24 | +22.91 | +22.79 | +13.70 | **+30.20** | **+30.57** | +28.04 | +28.61 | **+2.15** (1 / 0) | **+1.58** (1 / 0) | **+2.53** (1 / 0) | **+1.96** (1 / 0) |
| 100 | +19.89 | +23.80 | +23.88 | +16.70 | **+31.83** | **+31.95** | +30.43 | +30.76 | **+1.39** (1 / 0) | **+1.06** (1 / 0) | **+1.51** (3 / 0) | **+1.18** (3 / 0) |
| 200 | +20.25 | +24.20 | +24.40 | +17.68 | **+32.36** | **+32.42** | +31.05 | +31.46 | **+1.31** (2 / 0) | **+0.90** (2 / 0) | **+1.37** (4 / 0) | **+0.96** (4 / 1) |

- **Takeaway:** Once monotone 2-parameter `(a, \delta)` cumulative-logit recalibration is applied symmetrically to both selectors, `Pr+2p` beats `Sp+2p` and `Pe+2p` at every budget (`0/12` CIs `< 0` across all 5 budgets on `all_12`, `dedup_11`, and `primary_7`), and `Shrink+2p` achieves the highest mean skill at every budget (`+23.43` to `+32.42` sp; `0/12` CIs `< 0` vs. `Sp+2p`, and `4/12` CIs `> 0` vs. `1/12` CI `< 0` vs. `Pe+2p` at $n=200$). As $n$ grows from `15` to `200`, `all_12` `Pr+2p - Sp+2p` narrows monotonically from `+3.86` to `+1.31` sp (and `primary_7` `Pr+2p - Pe+2p` narrows monotonically from `+3.08` to `+1.22` sp), while `primary_7` `Pr+2p - Sp+2p` stays nearly flat (`+1.69`, `+1.77`, `+1.98`, `+1.78`, `+1.67` sp) because residual $K \ge 3$ ordinal dispersion blindness (`Remark 1`) persists under 2-parameter global cumulative-logit recalibration on `SBIC` (`+6.98` sp at $n=200$) and `DynaSent R1` (`+3.82` sp).

## Part B: 200-Split vs. Fixed-Split CR1 Variance Decomposition (`7` Exp 124 Corpora, `14` Cells)

- Across all 14 cells, using the non-double-counted Law of Total Variance ($\hat{\sigma}^2_{\text{between,uncap}} = \max(0, \widehat{\mathrm{Var}}(\hat{\Delta}_r) - \mathbb{E}[\widehat{\mathrm{SE}}^2_{\text{CR1},r}])$), **uncaptured between-split validation-selection variance accounts for a mean `81.0%` (median `83.6%`, range `34.6%–99.2%`) of total single-split variance** (mean total single-split SD `SD_tot = 10.86` sp vs. mean within-split RMS CR1 SE `2.61` sp).
- **`HelpSteer3 F6`:** 200-split unconditional mean is `+0.92` sp (Sp) / `+0.69` sp (Pe) with `58.5% / 61.0%` ties (`76.4% / 74.4%` uncaptured between-split variance share); `Exp 124`'s `+8.21` sp realization lies at the `96.5th / 98.0th` percentile.
- **`FRANK F6`:** 200-split unconditional mean is `+4.64` sp (Sp) / `+2.50` sp (Pe) with `34.5% / 63.5%` ties (`73.7% / 80.7%` uncaptured between-split variance share); `Exp 124`'s `0.00` tie lies at the `23.8th / 36.8th` percentile.
