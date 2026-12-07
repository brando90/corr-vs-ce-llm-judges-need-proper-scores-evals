# Experiment 82 Results Summary

**Doc link:** <https://github.com/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/82_pavlick2019_continuous_crps_vs_corr_mse_lean_start_01Dec2026/results/summary.md>

**TLDR:** Design A (`496` Pavlick & Kwiatkowski 2019 NLI items, `490` unique premises) passes `5/5` Design A primary hypotheses at Holm `p = 0.0060` (`Oracle-Emp` CRPS `11.69` beats `Oracle-Gauss` `13.19`, `Point-Mean` `18.74`, and `Constant-Base` `22.72`, while `Oracle-Emp`, `Oracle-Gauss`, and `Point-Mean` tie identically on `MSE = 671.2`, `r = 0.774`, `rho = 0.735`, and `tau_b = 0.531`); Design B `5`-fold premise-disjoint `309`-feature TF-IDF heads at `396`–`397` single-rating training items have H5 null (`+1.95 [-0.93, +4.80]`, Holm `p = 0.1979`).

- **Dataset:** Pavlick & Kwiatkowski (2019), `data/preprocessed-data.jsonl`, `496` items, `490` unique normalized premises, `15`–`45` filtered preprocessed slider ratings per item on `[-50, +50]` (median `40.0`, field `labels`, SHA-256 `ce1724dc0139e26d5e4769025e45fb1d4b6ccd4e5445d96825c34212f765dd13`).
- **FairPrism exclusion:** excluded (email access gate: fairprism@microsoft.com).
- **Inference:** Premise-clustered percentile bootstrap (`B=2000` draws, seed `20261201`), step-down Holm–Bonferroni across the `6` pre-registered primary hypotheses (minimum raw `p = 0.001000`, minimum Holm `p = 0.005997`).
- **Scalar tie check & LOO artifact:** `max |mu(Oracle-Emp) - mu(Point-Mean)|` and `|mu(Oracle-Gauss) - mu(Point-Mean)|` = `0.0e+00` (exact ties hold strictly among those three forecasts); `Constant-Base (LOO)` scalar mean SD across items = `0.0652` (hence negative scale-invariant `r = -0.774` while MSE `1676.9` and CRPS `22.72`).
- **Design B point vs. distributional baseline:** Feature-free fold-training point-mean baseline (`Constant-Point-Mean`, same MSE `1674.7` as distributional `Constant-Base`) scores single CRPS `36.79` (`panel 36.09`), versus `22.70` for distributional `Constant-Base`.

## Design A: Disjoint Rating-Split Identification (Lower CRPS and MSE Are Better; Higher Correlation Is Better)

| Method | Single CRPS [95% CI] | Single nCRPS | Single CRPSS | Panel CRPS [95% CI] | Single MSE [95% CI] | Pearson r [95% CI] | Spearman rho [95% CI] | Kendall tau_b [95% CI] |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `Oracle-Emp` | 11.69 [10.42, 12.95] | 0.1169 | +0.4857 | 12.03 [11.44, 12.62] | 671.2 [566.7, 777.3] | 0.774 [0.730, 0.815] | 0.735 [0.690, 0.775] | 0.531 [0.494, 0.569] |
| `Oracle-Gauss` | 13.19 [12.04, 14.38] | 0.1319 | +0.4195 | 13.20 [12.66, 13.77] | 671.2 [566.7, 777.3] | 0.774 [0.730, 0.815] | 0.735 [0.690, 0.775] | 0.531 [0.494, 0.569] |
| `Point-Mean` | 18.74 [17.15, 20.33] | 0.1874 | +0.1751 | 18.56 [17.74, 19.42] | 671.2 [566.7, 777.3] | 0.774 [0.730, 0.815] | 0.735 [0.690, 0.775] | 0.531 [0.494, 0.569] |
| `Sampled-1` | 23.39 [20.89, 25.74] | 0.2339 | -0.0294 | 22.61 [21.17, 24.07] | 1301.9 [1097.7, 1497.9] | 0.602 [0.537, 0.664] | 0.552 [0.481, 0.618] | 0.385 [0.334, 0.435] |
| `Constant-Base` | 22.72 [22.09, 23.36] | 0.2272 | +0.0000 | 22.61 [22.21, 23.03] | 1676.9 [1574.8, 1774.1] | -0.774 [-0.815, -0.730] | -0.735 [-0.775, -0.690] | -0.531 [-0.569, -0.494] |

## Design B: 5-Fold Premise-Disjoint Text Heads (`GroupKFold`, 490 Premises; `Pearson-linear-aff` Is Secondary)

| Method | Single CRPS [95% CI] | Single nCRPS | Single CRPSS | Panel CRPS [95% CI] | Single MSE [95% CI] | Pearson r [95% CI] | Spearman rho [95% CI] | Kendall tau_b [95% CI] |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `Dist-CE-bins` | 34.78 [32.32, 37.33] | 0.3478 | -0.5320 | 35.88 [33.91, 37.99] | 2608.8 [2356.7, 2873.6] | 0.063 [-0.025, 0.147] | 0.056 [-0.030, 0.141] | 0.037 [-0.020, 0.092] |
| `MSE-cal` | 22.78 [22.16, 23.41] | 0.2278 | -0.0036 | 22.70 [22.30, 23.15] | 1682.2 [1581.8, 1779.9] | -0.061 [-0.143, 0.023] | -0.043 [-0.136, 0.047] | -0.028 [-0.090, 0.033] |
| `Pearson-cal` | 22.70 [22.10, 23.32] | 0.2270 | +0.0003 | 22.62 [22.23, 23.04] | 1673.3 [1570.8, 1772.2] | -0.017 [-0.103, 0.070] | -0.019 [-0.107, 0.073] | -0.012 [-0.071, 0.050] |
| `MSE-linear` | 36.46 [34.79, 38.03] | 0.3646 | -0.6060 | 35.93 [34.93, 37.08] | 1678.4 [1566.4, 1790.0] | 0.121 [0.035, 0.202] | 0.102 [0.012, 0.187] | 0.067 [0.008, 0.124] |
| `Pearson-linear-aff` | 60.56 [56.30, 64.81] | 0.6056 | -1.6677 | 60.93 [56.77, 65.28] | 6153.0 [5134.0, 7234.2] | 0.077 [-0.009, 0.168] | 0.054 [-0.031, 0.137] | 0.037 [-0.019, 0.092] |
| `Pearson-linear` | 36.73 [35.01, 38.38] | 0.3673 | -0.6180 | 35.99 [35.04, 36.92] | 1712.4 [1614.2, 1803.6] | 0.081 [-0.005, 0.170] | 0.060 [-0.025, 0.145] | 0.041 [-0.015, 0.096] |
| `Constant-Base` | 22.70 [22.11, 23.33] | 0.2270 | +0.0000 | 22.62 [22.22, 23.03] | 1674.7 [1571.5, 1773.4] | -0.062 [-0.150, 0.025] | -0.056 [-0.148, 0.035] | -0.041 [-0.109, 0.026] |

### Design B Optimizer Diagnostics

| Fold | Train/Test Items | Pearson-linear `success` | `nit` | `||w||` | `train_score_std` | `r_tr` | OLS Affine `(slope, intercept)` | Ridge `alpha` |
|---:|---:|:---:|---:|---:|---:|---:|---:|---:|
| 0 | 396/100 | False | 200 | 0.1961 | 0.0681 | 0.8119 | (489.2, 5.77) | 1000.0 |
| 1 | 397/99 | False | 200 | 0.1929 | 0.0755 | 0.8032 | (426.5, 5.35) | 1000.0 |
| 2 | 397/99 | False | 200 | 0.1303 | 0.0554 | 0.8220 | (606.5, 6.02) | 1000.0 |
| 3 | 397/99 | False | 200 | 0.1488 | 0.0644 | 0.8462 | (537.1, 5.59) | 1000.0 |
| 4 | 397/99 | False | 200 | 0.1606 | 0.0610 | 0.8350 | (564.9, 6.65) | 1000.0 |

## Pre-Registered Primary Hypotheses (Holm–Bonferroni Across 6 Endpoints)

| Hypothesis | Contrast | Estimate [95% CI] | Raw p | Holm p | Significant (Holm < 0.05 & CI != 0) |
|---|---|---:|---:|---:|:---:|
| **H1** | Design A single-rating CRPS: Point-Mean minus Oracle-Emp | +7.05 [+6.46, +7.64] | 0.0010 | 0.0060 | True |
| **H2** | Design A single-rating CRPS: Oracle-Gauss minus Oracle-Emp | +1.50 [+1.21, +1.80] | 0.0010 | 0.0060 | True |
| **H3a** | Design A single-rating Pearson r: Point-Mean minus Sampled-1 | +0.172 [+0.123, +0.222] | 0.0010 | 0.0060 | True |
| **H3b** | Design A single-rating MSE: Sampled-1 minus Point-Mean | +630.68 [+466.96, +798.38] | 0.0010 | 0.0060 | True |
| **H4** | Design A single-rating CRPS: Constant-Base minus Oracle-Emp | +11.03 [+9.58, +12.47] | 0.0010 | 0.0060 | True |
| **H5** | Design B single-rating CRPS: Pearson-linear minus Dist-CE-bins | +1.95 [-0.93, +4.80] | 0.1979 | 0.1979 | False |

## Secondary Contrasts and Disagreement Stratification (Unadjusted for Multiplicity)

- **Disagreement median split (`sd_A` median = `23.34`, Low `n=248`, High `n=248`):**

| Contrast | Estimate [95% CI] | Raw p |
|---|---:|---:|
| `Sec_DA_panel_H1` (Design A panel CRPS: Point-Mean minus Oracle-Emp) | +6.53 [+6.21, +6.85] | 0.0010 |
| `Sec_DA_panel_H2` (Design A panel CRPS: Oracle-Gauss minus Oracle-Emp) | +1.17 [+1.04, +1.29] | 0.0010 |
| `Sec_DA_panel_H4` (Design A panel CRPS: Constant-Base minus Oracle-Emp) | +10.58 [+9.79, +11.43] | 0.0010 |
| `Sec_DA_single_Sampled1_minus_OracleEmp` (Design A single CRPS: Sampled-1 minus Oracle-Emp) | +11.70 [+9.71, +13.59] | 0.0010 |
| `Sec_DA_LowDisagreement_H1` (Design A single CRPS (Low-Disagreement half): Point-Mean minus Oracle-Emp) | +4.67 [+4.21, +5.12] | 0.0010 |
| `Sec_DA_HighDisagreement_H1` (Design A single CRPS (High-Disagreement half): Point-Mean minus Oracle-Emp) | +9.44 [+8.46, +10.39] | 0.0010 |
| `Sec_DA_Interaction_HighMinusLow` (Design A single CRPS gap interaction: High-Disagreement minus Low-Disagreement (Point-Mean - Oracle-Emp)) | +4.76 [+3.67, +5.85] | 0.0010 |
| `Sec_DB_single_PearsonAff_minus_DistCE` (Design B single CRPS: Pearson-linear-aff minus Dist-CE-bins) | +25.78 [+21.86, +29.55] | 0.0010 |
| `Sec_DB_single_MSElinear_minus_DistCE` (Design B single CRPS: MSE-linear minus Dist-CE-bins) | +1.68 [-0.64, +3.97] | 0.1619 |
| `Sec_DB_single_PearsonCal_minus_DistCE` (Design B single CRPS: Pearson-cal minus Dist-CE-bins) | -12.08 [-14.63, -9.64] | 0.0010 |
| `Sec_DB_single_MSEcal_minus_DistCE` (Design B single CRPS: MSE-cal minus Dist-CE-bins) | -11.99 [-14.52, -9.55] | 0.0010 |
| `Sec_DB_single_Const_minus_DistCE` (Design B single CRPS: Constant-Base minus Dist-CE-bins) | -12.08 [-14.62, -9.62] | 0.0010 |
| `Sec_DB_panel_PearsonLin_minus_DistCE` (Design B panel CRPS: Pearson-linear minus Dist-CE-bins) | +0.11 [-1.99, +2.24] | 0.9325 |
| `Sec_DB_panel_PearsonAff_minus_DistCE` (Design B panel CRPS: Pearson-linear-aff minus Dist-CE-bins) | +25.04 [+21.33, +29.06] | 0.0010 |
| `Sec_DB_panel_MSElinear_minus_DistCE` (Design B panel CRPS: MSE-linear minus Dist-CE-bins) | +0.05 [-1.74, +1.78] | 0.9575 |
| `Sec_DB_panel_Const_minus_DistCE` (Design B panel CRPS: Constant-Base minus Dist-CE-bins) | -13.27 [-15.23, -11.33] | 0.0010 |
| `Sec_DB_single_Const_minus_MSEcal` (Design B single CRPS: Constant-Base minus MSE-cal) | -0.08 [-0.19, +0.03] | 0.1479 |
| `Sec_DB_single_Const_minus_PearsonCal` (Design B single CRPS: Constant-Base minus Pearson-cal) | +0.01 [-0.01, +0.03] | 0.5307 |

