# Experiment 124 Results — Validation-Fitted Skill & Single-Rating Escalation (Preregistered Reanalysis)

**Executed:** 25 Dec 2026 (strict offline local readers, `$0.00` cash spend)  
**Pre-outcome Protocol Freeze Commit (`Commit 1`):** `b121acb53a468045bab1822c4f316f5b33e32aeb`  
**Registration Commit (`Commit 2`, `REGISTRATION.json` pushed BEFORE running `run_exp124.py`):** `5ebdcf7f34930c8aef63c4cc12989e7b396f84c9`  
**Unit Tests:** `64/64` passed (`tests/test_exp124.py`) prior to freeze; `7/7` input fingerprints verified against `manifest/input_manifest.json`.  
**Prior Exposure Disclosure:** All seven deduplicated corpora had prior exposure in earlier project analyses (Exps 94, 112, 113, 117). This is a preregistered reanalysis of frozen data, not a new unseen-corpus replication.

---

## 1. Primary Confirmatory Analysis (Fixed Cluster-Disjoint Split, CR1 $t$-Test, Holm-14)

- **Design:** One deterministic cluster-disjoint half/half permutation per corpus (`seed = 20261224`), `n_val = 100` single actual frozen human votes for judge selection and base-rate fitting, scored on held-out actual frozen votes (**`6,480` unique held-out test items** across `6,172` test clusters; `12,960` paired item–comparator rows in `primary_items.csv`; `12,958` total complete items across val + test).
- **Inference:** Two-sided Cameron–Miller (2015) CR1 cluster-robust $t$-test ($\mathrm{df} = G - 1$), Holm–Bonferroni step-down over the `m = 10` active non-tied tests in the 14-cell family (under unconditional 14-cell Holm with ties set to $p = 1$, all `8/14` `SUPPORTED` verdicts remain unchanged at $\max p_{\text{Holm}} = 0.0047$ and HelpSteer2 F6 moves from `0.0671` to `0.2013`), plus 1,000 whole-cluster bootstrap percentile 95% CIs on the fixed test set. *(Reproducibility note: frozen `run_exp124.py` uses Python `hash(comparator)` for the primary bootstrap RNG, so primary CI endpoints have $\sim 10^{-4}$ jitter across Python sessions unless `PYTHONHASHSEED` is fixed; all CR1 $t$-statistics, $p$-values, escalation CIs, secondary replicates, and all 14 verdicts are 100% deterministic via `zlib.crc32`.)*
- **Headline Summary:**
  - **Supported (`p_Holm < 0.05` AND 1,000-cluster bootstrap 95% CI `> 0`):** **`8 / 14`** cells (**`8 / 10`** non-tied cells).
  - **Not Supported (positive, raw `p = 0.0336`, 95% CI `> 0`, `p_Holm = 0.0671`):** **`2 / 14`** cells (`exp112b_helpsteer2_f6` Spearman & Pearson, both `+6.28` sp).
  - **Inconclusive Test (exact zero difference `d_i = 0`, identical judge selected):** **`4 / 14`** cells (`exp94_dynasent_r2` Sp/Pe and `exp113a_frank_f6` Sp/Pe).
  - **Significant Negative Reversals:** **`0 / 14`**.

| Corpus | Comp. | Raw $\Delta\mathrm{nRPS}$ | Skill $\Delta$ (sp) | CR1 $t$ ($\mathrm{df}$) | Raw $p$ | $p_{\text{Holm}}$ | 95% Cluster Boot CI (raw) | Verdict |
|---|---|---:|---:|---:|---:|---:|---|---|
| `exp94_humicroedit` | Spearman | +0.22222 | +124.10 | 29.68 (1511) | 6.23e-153 | 6.23e-152 | [+0.20843, +0.23690] | **SUPPORTED** |
| `exp94_humicroedit` | Pearson | +0.15976 | +89.22 | 23.76 (1511) | 2.59e-106 | 2.33e-105 | [+0.14688, +0.17203] | **SUPPORTED** |
| `exp94_sbic_offensive` | Spearman | +0.06901 | +27.98 | 16.79 (2043) | 2.38e-59 | 1.90e-58 | [+0.06138, +0.07668] | **SUPPORTED** |
| `exp94_sbic_offensive` | Pearson | +0.03552 | +14.40 | 9.17 (2043) | 1.11e-19 | 7.77e-19 | [+0.02857, +0.04317] | **SUPPORTED** |
| `exp94_dynasent_r1` | Spearman | +0.02303 | +10.62 | 3.57 (1799) | 0.000365 | 0.00219 | [+0.00916, +0.03648] | **SUPPORTED** |
| `exp94_dynasent_r1` | Pearson | +0.02303 | +10.62 | 3.57 (1799) | 0.000365 | 0.00219 | [+0.01057, +0.03487] | **SUPPORTED** |
| `exp94_dynasent_r2` | Spearman | 0.00000 | 0.00 | n/a (359) | n/a | n/a | [0.00000, 0.00000] | INCONCLUSIVE_TEST |
| `exp94_dynasent_r2` | Pearson | 0.00000 | 0.00 | n/a (359) | n/a | n/a | [0.00000, 0.00000] | INCONCLUSIVE_TEST |
| `exp112b_helpsteer2_f6` | Spearman | +0.01090 | +6.28 | 2.15 (119) | 0.03355 | 0.06711 | [+0.00137, +0.02127] | NOT_SUPPORTED |
| `exp112b_helpsteer2_f6` | Pearson | +0.01090 | +6.28 | 2.15 (119) | 0.03355 | 0.06711 | [+0.00154, +0.02121] | NOT_SUPPORTED |
| `exp113a_frank_f6` | Spearman | 0.00000 | 0.00 | n/a (98) | n/a | n/a | [0.00000, 0.00000] | INCONCLUSIVE_TEST |
| `exp113a_frank_f6` | Pearson | 0.00000 | 0.00 | n/a (98) | n/a | n/a | [0.00000, 0.00000] | INCONCLUSIVE_TEST |
| `exp117_helpsteer3_f6` | Spearman | +0.01619 | +8.21 | 3.48 (236) | 0.000590 | 0.00236 | [+0.00709, +0.02513] | **SUPPORTED** |
| `exp117_helpsteer3_f6` | Pearson | +0.01619 | +8.21 | 3.48 (236) | 0.000590 | 0.00236 | [+0.00762, +0.02530] | **SUPPORTED** |

---

## 2. Secondary Descriptive Stability (1,000 Replicates, Non-Confirmatory)

All `7/7` corpora achieved `1,000/1,000` valid replicates. These replicates resample the same corpora and are NOT independent confirmatory draws (no $p$-values or verdicts reported).

| Corpus | nRPS Skill vs Spearman (Mean [2.5%, 97.5%]) | nRPS Skill vs Pearson (Mean [2.5%, 97.5%]) |
|---|---:|---:|
| `exp94_humicroedit` | +72.75 [0.00, +141.70] sp | +71.05 [0.00, +140.19] sp |
| `exp94_sbic_offensive` | +20.34 [0.00, +33.50] sp | +11.97 [0.00, +29.97] sp |
| `exp94_dynasent_r1` | +6.65 [-7.72, +26.40] sp | +4.76 [-5.61, +24.70] sp |
| `exp94_dynasent_r2` | -0.61 [-17.39, +16.96] sp | +0.13 [-13.17, +14.55] sp |
| `exp112b_helpsteer2_f6` | +5.83 [-1.95, +26.77] sp | +4.35 [-1.47, +20.98] sp |
| `exp113a_frank_f6` | +3.85 [-3.20, +15.82] sp | +2.59 [-0.93, +15.11] sp |
| `exp117_helpsteer3_f6` | +0.92 [-4.72, +11.31] sp | +0.58 [-5.45, +9.29] sp |

---

## 3. Fixed-Split Single-Human-Vote Escalation (Non-Oracle, Secondary Descriptive)

Escalates top-$\lfloor \alpha m \rfloor$ highest-$U_{\mathrm{RPS}}$ items to one **with-replacement** empirical-histogram vote drawn from $\hat{H}_i = c_i / R_i$ (one-hot forecast), scored against an independent with-replacement draw from $\hat{H}_i$ (carrying a $1/R_i$ same-vote collision probability on finite $R_i$ panels), compared against the exact random-$k$-subset expectation ($\alpha \in \{0, 0.10, 0.20, 0.30, 0.40, 0.50\}$, 1,000 whole-cluster bootstrap CIs recomputing the ranking).

- **Mean 6-endpoint AURC across 7 corpora:** **`+4.08` sp** (`5/7` positive; Humicroedit `-3.74` sp has negative 95% CIs at $\alpha \in \{0.10, 0.30, 0.40\}$).
- **At $\alpha = 0.20$:** **`6/7` positive** (`3/7` 95% cluster bootstrap CI `> 0`, **`0/7` CI `< 0`**; mean **`+3.87` sp**).

| Corpus | $m$ ($G$) | 6-Endpoint AURC (raw / sp) | $\alpha=0.20$ Gain (raw / sp) | $\alpha=0.20$ 95% Cluster Boot CI (raw) |
|---|---:|---:|---:|---|
| `exp94_humicroedit` | 1512 (1512) | -0.00669 / -3.74 sp | -0.00526 / -2.94 sp | [-0.01283, +0.00113] |
| `exp94_sbic_offensive` | 2044 (2044) | +0.02200 / +8.92 sp | +0.01964 / +7.96 sp | [+0.01339, +0.02603] |
| `exp94_dynasent_r1` | 1800 (1800) | +0.01388 / +6.40 sp | +0.01338 / +6.17 sp | [+0.00703, +0.01923] |
| `exp94_dynasent_r2` | 360 (360) | +0.01985 / +8.82 sp | +0.01480 / +6.57 sp | [+0.00107, +0.02949] |
| `exp112b_helpsteer2_f6` | 239 (120) | +0.00880 / +5.07 sp | +0.01086 / +6.25 sp | [-0.00378, +0.02310] |
| `exp113a_frank_f6` | 288 (99) | -0.00002 / -0.01 sp | +0.00359 / +1.43 sp | [-0.01859, +0.02188] |
| `exp117_helpsteer3_f6` | 237 (237) | +0.00617 / +3.13 sp | +0.00327 / +1.66 sp | [-0.00321, +0.01127] |

**Artifacts:** `results/exp124_results.json`, `results/primary_items.csv` (`12,960` rows), `results/secondary_replicates.csv` (`7,000` rows), `results/escalation_fixed_split.csv` (`42` rows), `results/run_receipt.json`.
