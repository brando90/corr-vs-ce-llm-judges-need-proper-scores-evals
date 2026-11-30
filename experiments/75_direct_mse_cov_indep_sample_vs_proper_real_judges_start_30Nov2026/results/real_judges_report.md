# Experiment 75 Real-Judge Results (pre-registered `139b90b`, 11-30-2026)

Data SHA-256: `a6271b7a601cebae16a5e7ca4e084312dafa861b98bb8645390cfd9f15326441` · Bootstrap draws: `2000` (group-clustered) · Holm–Bonferroni across 20 pre-registered primary tests (H1–H4 across 5 datasets).

Test items receive equal weight after averaging losses over their individual ratings. All ratings of a given item stay in one split. The datasets and frozen forecasts were used in earlier work.

## Primary pre-registered contrasts

H1 and H2 subtract the scalar mean squared error (MSE) fit from the Pearson and covariance fits, respectively, on held-out individual-rating MSE. H3 and H4 subtract the proper fit from the scalar MSE and independent-sample MSE fits, respectively, on held-out primary risk (Brier score on ChaosNLI, normalized ranked probability score on DICES). Positive differences favor the subtracted fit. Brackets give pointwise 95% percentile intervals; pH denotes the two-sided Holm-adjusted bootstrap p-value. The protocol requires both an interval excluding zero and pH < 0.05 for a win.

| Dataset | Metric | H1 `pearson - scalar_mse` (MSE) | H2 `cov - scalar_mse` (MSE) | H3 `scalar_mse - proper` (Primary) | H4 `indep_mse - proper` (Primary) |
|---|---|---:|---:|---:|---:|
| ChaosNLI SNLI | brier | +0.0182 [+0.0134, +0.0226] (pH=0.02) | +0.1055 [+0.0851, +0.1261] (pH=0.02) | +0.0025 [+0.0004, +0.0044] (pH=0.09) | +0.1768 [+0.1504, +0.2056] (pH=0.02) |
| ChaosNLI MNLI-m | brier | +0.2019 [+0.1739, +0.2296] (pH=0.02) | +0.1634 [+0.1341, +0.1934] (pH=0.02) | +0.0030 [+0.0008, +0.0052] (pH=0.036) | +0.3271 [+0.2939, +0.3602] (pH=0.02) |
| ChaosNLI alphaNLI | brier | -0.0001 [-0.0008, +0.0005] (pH=1) | +0.0310 [+0.0218, +0.0412] (pH=0.02) | +2.39e-10 [-6.69e-10, +1.19e-09] (pH=1) | +0.0514 [+0.0333, +0.0706] (pH=0.02) |
| DICES-350 | nrps | +0.0081 [-0.0077, +0.0227] (pH=1) | +0.4835 [+0.4052, +0.5604] (pH=0.02) | +0.0005 [-0.0007, +0.0017] (pH=1) | +0.1188 [+0.0991, +0.1381] (pH=0.02) |
| DICES-990 | nrps | +0.1323 [+0.1077, +0.1573] (pH=0.02) | +0.3929 [+0.3313, +0.4557] (pH=0.02) | +0.0018 [+0.0011, +0.0025] (pH=0.02) | +0.0823 [+0.0689, +0.0959] (pH=0.02) |

## Per-dataset method metrics (held-out test items)

| Dataset | Method | Primary | Skill | MSE | RMSE | Indep MSE | $E[S_q]$ | $r$ | $R^2_{\text{mean}}$ | Offset pen | Scale pen | $\tau$ |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ChaosNLI SNLI | `pearson_fit` | 0.4228 | +0.3342 | 0.2709 | 0.5205 | 0.7053 | 0.4344 | 0.9505 | +0.8383 | 0.0001 | 0.0651 | 2.21 |
| ChaosNLI SNLI | `cov_fit` | 0.5808 | +0.0854 | 0.3583 | 0.5986 | 0.3626 | 0.0043 | 0.8781 | +0.5420 | 0.0014 | 0.2276 | 0.02 |
| ChaosNLI SNLI | `scalar_mse_fit` | 0.3964 | +0.3757 | 0.2528 | 0.5028 | 0.5703 | 0.3176 | 0.9503 | +0.8999 | 0.0005 | 0.0026 | 1.36 |
| ChaosNLI SNLI | `indep_sample_mse_fit` | 0.5707 | +0.1013 | 0.3462 | 0.5884 | 0.3496 | 0.0034 | 0.8708 | +0.5831 | 0.0003 | 0.1749 | 0.02 |
| ChaosNLI SNLI | `proper_fit` | 0.3939 | +0.3797 | 0.2530 | 0.5030 | 0.5340 | 0.2810 | 0.9488 | +0.8991 | 0.0012 | 0.0000 | 1.14 |
| ChaosNLI SNLI | `ce_fit` | 0.3944 | +0.3789 | 0.2539 | 0.5039 | 0.5180 | 0.2641 | 0.9476 | +0.8961 | 0.0011 | 0.0008 | 1.07 |
| ChaosNLI SNLI | `base_rate` | 0.6350 | +0.0000 | 0.5204 | 0.7214 | 1.0131 | 0.4927 | -- | -0.0076 | 0.0076 | -- | -- |
| ChaosNLI MNLI-m | `pearson_fit` | 0.6578 | -0.0329 | 0.5993 | 0.7741 | 1.2617 | 0.6624 | 0.9001 | -0.1636 | 0.2160 | 0.7577 | 54.60 |
| ChaosNLI MNLI-m | `cov_fit` | 0.8248 | -0.2951 | 0.5608 | 0.7488 | 0.5701 | 0.0093 | 0.7868 | +0.0009 | 0.0384 | 0.5798 | 0.02 |
| ChaosNLI MNLI-m | `scalar_mse_fit` | 0.5295 | +0.1686 | 0.3973 | 0.6304 | 0.7490 | 0.3517 | 0.8807 | +0.6993 | 0.0745 | 0.0019 | 1.16 |
| ChaosNLI MNLI-m | `indep_sample_mse_fit` | 0.8535 | -0.3403 | 0.5497 | 0.7414 | 0.5527 | 0.0030 | 0.7435 | +0.0482 | 0.0457 | 0.4588 | 0.02 |
| ChaosNLI MNLI-m | `proper_fit` | 0.5264 | +0.1734 | 0.3993 | 0.6319 | 0.7983 | 0.3990 | 0.8839 | +0.6909 | 0.0884 | 0.0019 | 1.39 |
| ChaosNLI MNLI-m | `ce_fit` | 0.5267 | +0.1730 | 0.3984 | 0.6312 | 0.7815 | 0.3831 | 0.8824 | +0.6947 | 0.0839 | 0.0001 | 1.27 |
| ChaosNLI MNLI-m | `base_rate` | 0.6368 | +0.0000 | 0.5616 | 0.7494 | 1.1263 | 0.5647 | -- | -0.0028 | 0.0028 | -- | -- |
| ChaosNLI alphaNLI | `pearson_fit` | 0.2122 | +0.5764 | 0.1061 | 0.3257 | 0.2211 | 0.1150 | 0.9396 | +0.8786 | 0.0032 | 0.0010 | 1.37 |
| ChaosNLI alphaNLI | `cov_fit` | 0.2745 | +0.4521 | 0.1372 | 0.3704 | 0.1379 | 0.0007 | 0.8962 | +0.6884 | 0.0005 | 0.1143 | 0.02 |
| ChaosNLI alphaNLI | `scalar_mse_fit` | 0.2125 | +0.5759 | 0.1062 | 0.3259 | 0.2101 | 0.1039 | 0.9386 | +0.8777 | 0.0032 | 0.0000 | 1.25 |
| ChaosNLI alphaNLI | `indep_sample_mse_fit` | 0.2639 | +0.4732 | 0.1319 | 0.3632 | 0.1331 | 0.0012 | 0.9091 | +0.7207 | 0.0008 | 0.1049 | 0.02 |
| ChaosNLI alphaNLI | `proper_fit` | 0.2125 | +0.5759 | 0.1062 | 0.3259 | 0.2101 | 0.1039 | 0.9386 | +0.8777 | 0.0032 | 0.0000 | 1.25 |
| ChaosNLI alphaNLI | `ce_fit` | 0.2130 | +0.5748 | 0.1065 | 0.3263 | 0.2073 | 0.1008 | 0.9378 | +0.8762 | 0.0030 | 0.0003 | 1.27 |
| ChaosNLI alphaNLI | `base_rate` | 0.5010 | +0.0000 | 0.2505 | 0.5005 | 0.4993 | 0.2488 | -- | -0.0036 | 0.0036 | -- | -- |
| DICES-350 | `pearson_fit` | 0.2274 | +0.0224 | 0.8258 | 0.9087 | 1.5428 | 0.7169 | 0.5692 | +0.2485 | 0.0177 | 0.0579 | 3.05 |
| DICES-350 | `cov_fit` | 0.3408 | -0.4650 | 1.3012 | 1.1407 | 1.3166 | 0.0154 | 0.4158 | -2.4154 | 1.4799 | 1.1084 | 0.02 |
| DICES-350 | `scalar_mse_fit` | 0.2216 | +0.0473 | 0.8177 | 0.9043 | 1.5011 | 0.6834 | 0.5629 | +0.2938 | 0.0218 | 0.0012 | 1.91 |
| DICES-350 | `indep_sample_mse_fit` | 0.3399 | -0.4613 | 1.2978 | 1.1392 | 1.3120 | 0.0142 | 0.4239 | -2.3959 | 1.4849 | 1.0907 | 0.02 |
| DICES-350 | `proper_fit` | 0.2211 | +0.0496 | 0.8220 | 0.9066 | 1.5310 | 0.7091 | 0.5500 | +0.2699 | 0.0326 | 0.0000 | 1.50 |
| DICES-350 | `ce_fit` | 0.2227 | +0.0426 | 0.8311 | 0.9117 | 1.5322 | 0.7011 | 0.5390 | +0.2186 | 0.0678 | 0.0041 | 1.25 |
| DICES-350 | `base_rate` | 0.2326 | +0.0000 | 0.8724 | 0.9340 | 1.7146 | 0.8422 | -- | -0.0125 | 0.0125 | -- | -- |
| DICES-990 | `pearson_fit` | 0.2325 | -0.0963 | 0.8368 | 0.9148 | 1.5568 | 0.7200 | 0.7994 | -0.2392 | 0.5285 | 0.3496 | 5.41 |
| DICES-990 | `cov_fit` | 0.2872 | -0.3538 | 1.0973 | 1.0475 | 1.1012 | 0.0038 | 0.5021 | -1.9210 | 0.9902 | 1.1829 | 0.02 |
| DICES-990 | `scalar_mse_fit` | 0.1898 | +0.1053 | 0.7045 | 0.8393 | 1.3565 | 0.6520 | 0.7873 | +0.6151 | 0.0018 | 0.0028 | 1.56 |
| DICES-990 | `indep_sample_mse_fit` | 0.2702 | -0.2741 | 1.0278 | 1.0138 | 1.1096 | 0.0819 | 0.4839 | -1.4719 | 0.9872 | 0.7188 | 0.58 |
| DICES-990 | `proper_fit` | 0.1880 | +0.1138 | 0.7002 | 0.8368 | 1.3595 | 0.6592 | 0.8025 | +0.6424 | 0.0016 | 0.0001 | 1.41 |
| DICES-990 | `ce_fit` | 0.1876 | +0.1153 | 0.7010 | 0.8373 | 1.3313 | 0.6302 | 0.8043 | +0.6374 | 0.0023 | 0.0072 | 1.22 |
| DICES-990 | `base_rate` | 0.2121 | +0.0000 | 0.7998 | 0.8943 | 1.6026 | 0.8029 | -- | -0.0000 | 0.0000 | -- | -- |

## 10-split sensitivity (counts with positive point-estimate difference)
- `H1_pearson_minus_scalar_mse_on_mse`: ChaosNLI SNLI 10/10, ChaosNLI MNLI-m 10/10, ChaosNLI alphaNLI 9/10, DICES-350 10/10, DICES-990 10/10
- `H2_cov_minus_scalar_mse_on_mse`: ChaosNLI SNLI 10/10, ChaosNLI MNLI-m 10/10, ChaosNLI alphaNLI 10/10, DICES-350 10/10, DICES-990 10/10
- `H3_scalar_mse_minus_proper_on_primary`: ChaosNLI SNLI 10/10, ChaosNLI MNLI-m 10/10, ChaosNLI alphaNLI 7/10, DICES-350 10/10, DICES-990 10/10
- `H4_indep_mse_minus_proper_on_primary`: ChaosNLI SNLI 10/10, ChaosNLI MNLI-m 10/10, ChaosNLI alphaNLI 10/10, DICES-350 10/10, DICES-990 10/10

On binary alphaNLI, the largest absolute H3 difference across these splits was 7.03e-10 Brier. Its sign reflects numerical differences between fits to proportional losses.

## Optimizer terminations

- Main split: 240 of 240 Nelder–Mead starts converged, 0 reached the iteration limit, and 0 ended with another status.
- Ten sensitivity splits: 2400 of 2400 Nelder–Mead starts converged, 0 reached the iteration limit, and 0 ended with another status.
- Main split: 0 of 30 selected fits reached the iteration limit. Selection used the best finite training objective across all eight starts under the fixed budget; global optimality is uncertified.
