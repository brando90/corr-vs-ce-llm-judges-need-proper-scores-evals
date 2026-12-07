# Experiment 84 Results Summary

**Doc link:** <https://github.com/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/84_entropy_correlation_improper_plank_uma_lean_start_01Dec2026/results/summary.md>

**TLDR:** On `600` ChaosNLI-SNLI items (`554` image groups, prior-exposure real data), Uma et al.'s (2020) Shannon entropy Pearson correlation assigns **identical** scores (`r = 0.8716` vs. `0.8716`, diff `0.0e+00`) to `Oracle-Emp` and label-permuted `Cyclic-Shift`, even while single-rating multiclass Brier explodes from `0.3500` to `1.3294` (worse than `Constant-Base` `0.6289`), cross-entropy (CE) explodes from `0.5812` to `5.4138` nats, and single-rating accuracy collapses from `0.7300` to `0.1167` (all `4/4` pre-registered hypotheses pass at Holm `p = 0.0040`).

- **Dataset & prior exposure:** Frozen ChaosNLI-SNLI bundle (SHA-256 `a6271b7a601cebae16a5e7ca4e084312dafa861b98bb8645390cfd9f15326441`), `600` items, `554` image-group clusters, `100` ratings/item partitioned into `1` single held-out label, `49` estimation ratings ($A_i$), and `50` reference ratings ($B_i$). Prior exposure: `True`.
- **Inference:** Image-group-clustered percentile bootstrap (`B=2000` draws, seed `20261201`), step-down Holm–Bonferroni across the `4` primary hypotheses (minimum raw `p = 0.001000`, minimum Holm `p = 0.003998`).
- **Exact invariance checks:** `max |H(Cyclic-Shift) - H(Oracle-Emp)| = 2.2e-16` nats; `|r_ent(Cyclic-Shift) - r_ent(Oracle-Emp)| = 0.0e+00`.

## Forecaster Comparison (Higher Entropy Correlation & Accuracy Appears Better; Lower Brier & CE Are Better)

| Forecaster | Entropy $r$ vs $H(\hat{p}_B)$ [95% CI] | Entropy $r$ vs $H(\hat{p}_A)$ | Single Brier [95% CI] | Single CE (nats) [95% CI] | Single Acc [95% CI] | Panel Brier [95% CI] | Panel CE (nats) [95% CI] |
|---|---:|---:|---:|---:|---:|---:|---:|
| `Oracle-Emp` | 0.8716 [0.8497, 0.8913] | 1.0000 | 0.3500 [0.3155, 0.3854] | 0.5812 [0.5198, 0.6563] | 0.7300 [0.6938, 0.7647] | 0.3595 [0.3455, 0.3726] | 0.6381 [0.6151, 0.6614] |
| `Cyclic-Shift` | 0.8716 [0.8497, 0.8913] | 1.0000 | 1.3294 [1.2893, 1.3708] | 5.4138 [4.9880, 5.8530] | 0.1167 [0.0914, 0.1426] | 1.3060 [1.2795, 1.3329] | 5.1112 [4.8204, 5.4279] |
| `Temp-Sharp` | 0.6288 [0.5889, 0.6685] | 0.6859 | 0.4323 [0.3756, 0.4904] | 1.1029 [0.9117, 1.2986] | 0.7300 [0.6938, 0.7647] | 0.4397 [0.4207, 0.4586] | 1.1806 [1.1380, 1.2246] |
| `Temp-Flat` | 0.6149 [0.5582, 0.6620] | 0.7643 | 0.4000 [0.3813, 0.4194] | 0.6561 [0.6270, 0.6891] | 0.7300 [0.6938, 0.7647] | 0.4070 [0.3954, 0.4183] | 0.6788 [0.6611, 0.6956] |
| `Constant-Base` | 0.0042 [-0.0877, 0.0890] | -0.0150 | 0.6289 [0.6115, 0.6467] | 1.0425 [1.0174, 1.0686] | 0.4833 [0.4446, 0.5208] | 0.6288 [0.6178, 0.6399] | 1.0437 [1.0277, 1.0597] |

## Pre-Registered Primary Hypotheses (Holm–Bonferroni Across 4 Endpoints)

| Hypothesis | Contrast | Estimate [95% CI] | Raw p | Holm p | Significant (Holm < 0.05 & CI != 0) |
|---|---|---:|---:|---:|:---:|
| **H1** | Single-rating multiclass Brier: Cyclic-Shift minus Oracle-Emp | +0.9794 [+0.9166, +1.0449] | 0.0010 | 0.0040 | True |
| **H2** | Single-rating CE: Cyclic-Shift minus Oracle-Emp | +4.8326 [+4.4000, +5.2801] | 0.0010 | 0.0040 | True |
| **H3** | Single-rating hard accuracy: Oracle-Emp minus Cyclic-Shift | +0.6133 [+0.5574, +0.6667] | 0.0010 | 0.0040 | True |
| **H4** | Single-rating multiclass Brier: Temp-Sharp minus Oracle-Emp | +0.0823 [+0.0549, +0.1088] | 0.0010 | 0.0040 | True |

## Secondary Contrasts (Unadjusted for Multiplicity)

| Contrast | Estimate [95% CI] | Raw p |
|---|---:|---:|
| `Sec_TempSharp_CE_minus_Oracle` (Single-rating CE: Temp-Sharp minus Oracle-Emp) | +0.5217 [+0.3826, +0.6628] | 0.0010 |
| `Sec_TempFlat_Brier_minus_Oracle` (Single-rating multiclass Brier: Temp-Flat minus Oracle-Emp) | +0.0501 [+0.0320, +0.0678] | 0.0010 |
| `Sec_TempFlat_CE_minus_Oracle` (Single-rating CE: Temp-Flat minus Oracle-Emp) | +0.0749 [+0.0326, +0.1112] | 0.0020 |
| `Sec_Const_Brier_minus_Oracle` (Single-rating multiclass Brier: Constant-Base minus Oracle-Emp) | +0.2789 [+0.2397, +0.3148] | 0.0010 |
| `Sec_Cyclic_minus_Const_Brier` (Single-rating multiclass Brier: Cyclic-Shift minus Constant-Base) | +0.7005 [+0.6565, +0.7446] | 0.0010 |
| `Sec_rEnt_Oracle_minus_TempSharp` (Entropy Pearson r vs H(p_B): Oracle-Emp minus Temp-Sharp) | +0.2428 [+0.2041, +0.2815] | 0.0010 |
| `Sec_rEnt_Oracle_minus_TempFlat` (Entropy Pearson r vs H(p_B): Oracle-Emp minus Temp-Flat) | +0.2567 [+0.2197, +0.2994] | 0.0010 |
| `Sec_Panel_Cyclic_Brier_minus_Oracle` (Panel (B_i) multiclass Brier: Cyclic-Shift minus Oracle-Emp) | +0.9465 [+0.9071, +0.9866] | 0.0010 |

