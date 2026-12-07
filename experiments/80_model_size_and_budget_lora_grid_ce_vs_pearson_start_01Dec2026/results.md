# Experiment 80 results: model-size and rating-budget LoRA grid, CE vs Pearson (12-07-2026)

**As of:** 12-07-2026. **Harness and models:** the 1,260 LoRA trainings (`Qwen3` 0.6B to 14B, `Llama-3.2-3B`, `Llama-3.1-8B`) were run by Claude Opus 5.5 (`claude-opus-5-5`) in the Claude Code CLI (personal lane, effort high) on `skampere1.stanford.edu` GPUs 0, 4 and 7 (all NVIDIA A100-SXM4-80GB, PyTorch 2.7.0+cu126, `transformers` 4.55.4); the scoring run, the report-script fix, this file and the commit are by Claude Sonnet 5.5 (`claude-sonnet-5-5`) in Claude Code (Agent SDK, headless) on the same host, CPU only. Provider API spend `$0.00`. Pre-registration: [`PROTOCOL.md`](PROTOCOL.md) (unaltered); deviations: [`ANALYSIS_CLARIFICATIONS.md`](ANALYSIS_CLARIFICATIONS.md) and the list below.

## Bottom line

- **The pre-registered success rule is NOT met. H80-1, H80-2, H80-3 and H80-4 all fail, and the qualification rule does not fire.** The claim "CE-trained LoRA judges keep beating Pearson-trained ones at every model size and budget, also after calibration, with a clean two-dimensional scaling law" is not supported by this grid. A narrower claim is: **raw CE training has the lower primary score than raw Pearson training in 102 of 112 settings (51 of them Holm-significant, 0 reversed); after a `(K+2)` logit calibration on the calibration ratings only 1 of 112 settings has a Holm-significant difference (CE ahead), which is not evidence of equivalence (5 draws, Holm over 112 tests).**
- **Raw (F1, 112 settings):** CE-trained is better on the primary score in 102 of 112 settings by point estimate, 51 with the pre-registered Holm rule, 0 in the other direction. Example at Qwen3-14B, `B_total` = 1,024 (nRPS / CE / TVD, lower is better): `dices3` CE-trained 0.2022 / 0.7541 / 0.1362 vs Pearson-trained 0.2695 / 2.3389 / 0.3119; `hs2` 0.1512 / 1.3412 / 0.4493 vs 0.1829 / 2.5228 / 0.5359. The Pearson-trained raw judge on `dices3` is no better than the uniform forecast (nRPS 0.2694).
- **Calibrated (F2, equal labels):** 73 of 112 point wins for CE, **1 Holm win** (Llama-3.1-8B `chaos3` at 1,024: Brier +0.0144 [+0.0078, +0.0217], p = 0.028), 0 for Pearson-then-calibrate. Median gap (Pearson minus CE): +0.0002 nRPS on `hs2`, +0.0006 nRPS on `dices3`, +0.0042 Brier on `alpha2`, +0.0071 Brier on `chaos3`. At 8B and 14B, `dices3` and `hs2` at 256 and 1,024 ratings sit within 0.003 nRPS and none has Holm p < 0.05 (this is the qualification condition; it fires only if H80-1 holds and 3 of 4 suites qualify, and 2 of 4 do).
- **Equal label count (F4, CE raw at 0.75 B vs Pearson + logit_cal at 1.00 B):** 60 of 112 point wins for CE, 1 Holm win for CE (Qwen3-14B `dices3` at 256: nRPS +0.0103 [+0.0048, +0.0158]), 2 Holm wins for Pearson-then-calibrate (Llama-3.1-8B `chaos3` at 64: Brier -0.1449; Qwen3-14B `dices3` at 16: nRPS -0.0672). A wash.
- **Scale:** the raw CE advantage shows no sign of growing with size (it shrinks on `chaos3`; the `hs2` slope is +0.0100 but its interval includes 0). The pooled slope on `log10` parameters is negative on `chaos3` (-0.0427 Brier per decade [-0.0676, -0.0192], Holm p = 0.002), and its interval includes 0 on `alpha2`, `dices3` and `hs2`. After calibration all four slopes' intervals include 0.
- **Scaling law (H80-3):** no suite passes all H80-3 checks for CE. Relative surface RMSE on the excess over the human leave-one-vote-out (LOVO) floor is 0.09 to 0.22 for CE raw (threshold 0.12); only `alpha2` fits (the binary control); all 16 surfaces are non-monotone. The scaling law remains a hypothesis.
- **Completeness:** nothing in the 7 models x 4 suites x 4 budgets x 5 draws grid is missing (0 missing jobs, 0 non-finite prediction arrays, 3,680 of 3,680 calibrators converged).

## Pre-registered verdicts

| Hypothesis | Verdict | What decides it |
|---|---|---|
| H80-1 raw CE advantage at every Qwen3 scale | **FAILS** | 5 of the 6 (suite, budget) clauses at 256 and 1,024 pass (>= 4 of 5 sizes with Holm wins); `chaos3` at 1,024 has only 2 of 5 (Holm p = 0.162, 0.169, 0.061 at 4B, 8B, 14B, all with CE ahead by point estimate). The B = 64 clause holds (CE lower in 20 of 20 settings). |
| H80-2 calibrated advantage survives at larger P | **FAILS** | Clause (i) holds (all 5 sizes count: 3, 4, 4, 5, 5 of 6 cells with CE lower), clause (ii) fails: `chaos3` logit_cal slope -0.0099 per decade is below -0.002 (`dices3` +0.0002 and `hs2` +0.0018 pass; no slope interval excludes 0). |
| H80-3 two-dimensional scaling law | **FAILS** | Under the LOVO floor the CE-raw law fits only on `alpha2` (needs >= 3 of 4 suites); every `pearson_raw` surface is non-monotone, but so is every CE surface. Same result under the U-statistic floor (CE raw fits on `alpha2` and `hs2`, 2 of 4). |
| H80-4 Llama second family | **FAILS** | 1 of 4 suites counts (`chaos3`; needs 3). |
| Success rule | **NOT MET** | H80-1 fails, and only Qwen3-14B has a win via F2 or F4 (1 cell of 6) where >= 3 counting sizes are needed. |
| Qualification rule | does not fire | needs H80-1 and >= 3 of 4 suites; 2 of 4 qualify (`dices3`, `hs2`; `chaos3` differs by 0.005 to 0.010 Brier, `alpha2` by up to 0.016). |

## Tables

### Win counts over the 28 settings per suite

pt+ = point estimate favours CE (comparator minus target > 0); Holm ✓ = pre-registered 'beats' (Holm p < 0.05 and interval excludes 0); Holm ✗ = comparator beats.

| Family | Suite | pt+ | Holm ✓ | Holm ✗ | median diff | pt+ at B=64 (of 7) | pt+ at B=1024 (of 7) |
|---|---|---|---|---|---|---|---|
| F1 | chaos3 | 27/28 | 14 | 0 | +0.0859 | 6 | 7 |
| F1 | alpha2 | 22/28 | 2 | 0 | +0.0251 | 6 | 7 |
| F1 | dices3 | 28/28 | 16 | 0 | +0.0650 | 7 | 7 |
| F1 | hs2 | 25/28 | 19 | 0 | +0.0395 | 7 | 7 |
| F1 | all 4 suites | 102/112 | 51 | 0 | +0.0506 | | |
| F2 | chaos3 | 22/28 | 1 | 0 | +0.0071 | 4 | 7 |
| F2 | alpha2 | 19/28 | 0 | 0 | +0.0042 | 5 | 6 |
| F2 | dices3 | 16/28 | 0 | 0 | +0.0006 | 3 | 4 |
| F2 | hs2 | 16/28 | 0 | 0 | +0.0002 | 3 | 6 |
| F2 | all 4 suites | 73/112 | 1 | 0 | +0.0016 | | |
| F4 | chaos3 | 16/28 | 0 | 1 | +0.0038 | 2 | 6 |
| F4 | alpha2 | 20/28 | 0 | 0 | +0.0094 | 6 | 5 |
| F4 | dices3 | 11/28 | 1 | 1 | -0.0010 | 1 | 3 |
| F4 | hs2 | 13/28 | 0 | 0 | -0.0008 | 2 | 4 |
| F4 | all 4 suites | 60/112 | 1 | 2 | +0.0007 | | |

### Held-out nRPS / CE / TVD, `B_total` = 1,024 (mean over 5 draws; lower is better; Qwen3-0.6B and Qwen3-14B; the 0.6B, 4B, 8B and 14B sizes in `results/headline_exp80.md`; all seven models in `results/tables_full.md`)

| Suite | Model | Method | nRPS | CE | TVD | Brier |
|---|---|---|---|---|---|---|
| chaos3 | qwen3_0p6b | CE-trained raw | 0.1764 | 0.9781 | 0.2965 | 0.5949 |
| chaos3 | qwen3_0p6b | Pearson-trained raw | 0.2447 | 1.3968 | 0.4190 | 0.7725 |
| chaos3 | qwen3_0p6b | CE-trained + logit_cal | 0.1737 | 0.9659 | 0.2969 | 0.5897 |
| chaos3 | qwen3_0p6b | Pearson-trained + logit_cal | 0.1773 | 0.9848 | 0.3096 | 0.6016 |
| chaos3 | qwen3_14b | CE-trained raw | 0.1445 | 0.8375 | 0.2034 | 0.5091 |
| chaos3 | qwen3_14b | Pearson-trained raw | 0.1639 | 1.0826 | 0.2494 | 0.5754 |
| chaos3 | qwen3_14b | CE-trained + logit_cal | 0.1438 | 0.8343 | 0.2047 | 0.5079 |
| chaos3 | qwen3_14b | Pearson-trained + logit_cal | 0.1451 | 0.8454 | 0.2106 | 0.5137 |
| alpha2 | qwen3_0p6b | CE-trained raw | 0.2414 | 0.6757 | 0.3703 | 0.4827 |
| alpha2 | qwen3_0p6b | Pearson-trained raw | 0.2566 | 0.7074 | 0.3806 | 0.5132 |
| alpha2 | qwen3_0p6b | CE-trained + logit_cal | 0.2423 | 0.6772 | 0.3732 | 0.4847 |
| alpha2 | qwen3_0p6b | Pearson-trained + logit_cal | 0.2445 | 0.6814 | 0.3762 | 0.4890 |
| alpha2 | qwen3_14b | CE-trained raw | 0.1570 | 0.4794 | 0.1907 | 0.3141 |
| alpha2 | qwen3_14b | Pearson-trained raw | 0.1614 | 0.4895 | 0.2073 | 0.3228 |
| alpha2 | qwen3_14b | CE-trained + logit_cal | 0.1566 | 0.4786 | 0.1922 | 0.3132 |
| alpha2 | qwen3_14b | Pearson-trained + logit_cal | 0.1567 | 0.4794 | 0.1941 | 0.3134 |
| dices3 | qwen3_0p6b | CE-trained raw | 0.2113 | 0.7793 | 0.1652 | 0.4710 |
| dices3 | qwen3_0p6b | Pearson-trained raw | 0.2582 | 1.6084 | 0.3372 | 0.6421 |
| dices3 | qwen3_0p6b | CE-trained + logit_cal | 0.2117 | 0.7789 | 0.1663 | 0.4716 |
| dices3 | qwen3_0p6b | Pearson-trained + logit_cal | 0.2110 | 0.7776 | 0.1636 | 0.4704 |
| dices3 | qwen3_14b | CE-trained raw | 0.2022 | 0.7541 | 0.1362 | 0.4525 |
| dices3 | qwen3_14b | Pearson-trained raw | 0.2695 | 2.3389 | 0.3119 | 0.6386 |
| dices3 | qwen3_14b | CE-trained + logit_cal | 0.2023 | 0.7553 | 0.1362 | 0.4528 |
| dices3 | qwen3_14b | Pearson-trained + logit_cal | 0.2033 | 0.7589 | 0.1386 | 0.4549 |
| hs2 | qwen3_0p6b | CE-trained raw | 0.1690 | 1.4326 | 0.4926 | 0.7257 |
| hs2 | qwen3_0p6b | Pearson-trained raw | 0.1948 | 2.1275 | 0.5303 | 0.8583 |
| hs2 | qwen3_0p6b | CE-trained + logit_cal | 0.1670 | 1.4039 | 0.4856 | 0.7140 |
| hs2 | qwen3_0p6b | Pearson-trained + logit_cal | 0.1696 | 1.4148 | 0.4902 | 0.7192 |
| hs2 | qwen3_14b | CE-trained raw | 0.1512 | 1.3412 | 0.4493 | 0.6888 |
| hs2 | qwen3_14b | Pearson-trained raw | 0.1829 | 2.5228 | 0.5359 | 0.9372 |
| hs2 | qwen3_14b | CE-trained + logit_cal | 0.1497 | 1.3249 | 0.4464 | 0.6835 |
| hs2 | qwen3_14b | Pearson-trained + logit_cal | 0.1497 | 1.3328 | 0.4512 | 0.6854 |

### Held-out nRPS / CE / TVD, `B_total` = 64 (Qwen3-0.6B and Qwen3-14B)

| Suite | Model | Method | nRPS | CE | TVD | Brier |
|---|---|---|---|---|---|---|
| chaos3 | qwen3_0p6b | CE-trained raw | 0.2052 | 1.1414 | 0.3666 | 0.6863 |
| chaos3 | qwen3_0p6b | Pearson-trained raw | 0.2185 | 1.2081 | 0.3814 | 0.7059 |
| chaos3 | qwen3_0p6b | CE-trained + logit_cal | 0.1993 | 1.1182 | 0.3520 | 0.6634 |
| chaos3 | qwen3_0p6b | Pearson-trained + logit_cal | 0.2137 | 1.2166 | 0.3734 | 0.7008 |
| chaos3 | qwen3_14b | CE-trained raw | 0.1853 | 1.8826 | 0.3262 | 0.6773 |
| chaos3 | qwen3_14b | Pearson-trained raw | 0.2036 | 2.6893 | 0.3631 | 0.7430 |
| chaos3 | qwen3_14b | CE-trained + logit_cal | 0.1644 | 0.9730 | 0.2660 | 0.5718 |
| chaos3 | qwen3_14b | Pearson-trained + logit_cal | 0.1653 | 0.9518 | 0.2647 | 0.5690 |
| alpha2 | qwen3_0p6b | CE-trained raw | 0.2483 | 0.6903 | 0.3731 | 0.4966 |
| alpha2 | qwen3_0p6b | Pearson-trained raw | 0.2802 | 0.7652 | 0.3889 | 0.5603 |
| alpha2 | qwen3_0p6b | CE-trained + logit_cal | 0.2699 | 0.7477 | 0.3852 | 0.5398 |
| alpha2 | qwen3_0p6b | Pearson-trained + logit_cal | 0.2775 | 0.7841 | 0.3898 | 0.5549 |
| alpha2 | qwen3_14b | CE-trained raw | 0.1720 | 0.5452 | 0.2194 | 0.3440 |
| alpha2 | qwen3_14b | Pearson-trained raw | 0.2011 | 0.9170 | 0.2272 | 0.4022 |
| alpha2 | qwen3_14b | CE-trained + logit_cal | 0.1984 | 0.6284 | 0.2450 | 0.3968 |
| alpha2 | qwen3_14b | Pearson-trained + logit_cal | 0.1832 | 0.5657 | 0.2227 | 0.3665 |
| dices3 | qwen3_0p6b | CE-trained raw | 0.2334 | 0.9536 | 0.2138 | 0.5166 |
| dices3 | qwen3_0p6b | Pearson-trained raw | 0.3065 | 1.6346 | 0.4361 | 0.8214 |
| dices3 | qwen3_0p6b | CE-trained + logit_cal | 0.2297 | 0.8776 | 0.1983 | 0.5086 |
| dices3 | qwen3_0p6b | Pearson-trained + logit_cal | 0.2292 | 0.8725 | 0.2026 | 0.5098 |
| dices3 | qwen3_14b | CE-trained raw | 0.2610 | 1.1497 | 0.2528 | 0.5723 |
| dices3 | qwen3_14b | Pearson-trained raw | 0.3212 | 4.2707 | 0.3996 | 0.7938 |
| dices3 | qwen3_14b | CE-trained + logit_cal | 0.2262 | 0.8518 | 0.1844 | 0.5009 |
| dices3 | qwen3_14b | Pearson-trained + logit_cal | 0.2221 | 0.8382 | 0.1823 | 0.4964 |
| hs2 | qwen3_0p6b | CE-trained raw | 0.1903 | 1.6659 | 0.5124 | 0.7923 |
| hs2 | qwen3_0p6b | Pearson-trained raw | 0.2211 | 3.1742 | 0.5186 | 0.8983 |
| hs2 | qwen3_0p6b | CE-trained + logit_cal | 0.1879 | 1.6252 | 0.5012 | 0.7760 |
| hs2 | qwen3_0p6b | Pearson-trained + logit_cal | 0.1818 | 1.5719 | 0.4958 | 0.7600 |
| hs2 | qwen3_14b | CE-trained raw | 0.1768 | 2.1192 | 0.4914 | 0.8197 |
| hs2 | qwen3_14b | Pearson-trained raw | 0.2412 | 6.7419 | 0.6188 | 1.2095 |
| hs2 | qwen3_14b | CE-trained + logit_cal | 0.1720 | 1.5710 | 0.4749 | 0.7555 |
| hs2 | qwen3_14b | Pearson-trained + logit_cal | 0.1742 | 1.6306 | 0.4879 | 0.7608 |

### Reference values (held-out test; primary score as pre-registered: Brier on `chaos3`, `alpha2`; nRPS on `dices3`, `hs2`)

| Suite | primary | human LOVO floor | human U-stat floor | uniform | training-vote histogram (B=1024) | untrained base (best size) |
|---|---|---|---|---|---|---|
| chaos3 | Brier | 0.4154 | 0.4114 | 0.6667 | 0.6369 | 0.6361 (Llama-3.2-3B-Instruct) |
| alpha2 | Brier | 0.1697 | 0.1680 | 0.5000 | 0.5002 | 0.3645 (Qwen3-8B) |
| dices3 | nRPS | 0.1812 | 0.1790 | 0.2694 | 0.2145 | 0.3033 (Qwen3-8B) |
| hs2 | nRPS | 0.1457 | 0.1015 | 0.2180 | 0.1732 | 0.2054 (Llama-3.2-3B-Instruct) |

### Slope of the CE advantage on `log10` parameters (F3)

| Suite | Regime | Slope [95% CI] | Holm p |
|---|---|---|---|
| chaos3 | raw | -0.0427 [-0.0676, -0.0192] | 0.002 |
| alpha2 | raw | -0.0110 [-0.0254, +0.0023] | 0.784 |
| dices3 | raw | -0.0070 [-0.0339, +0.0190] | 1.000 |
| hs2 | raw | +0.0100 [-0.0032, +0.0226] | 0.828 |
| chaos3 | logit_cal | -0.0099 [-0.0248, +0.0054] | 1.000 |
| alpha2 | logit_cal | -0.0096 [-0.0264, +0.0055] | 1.000 |
| dices3 | logit_cal | +0.0002 [-0.0027, +0.0030] | 1.000 |
| hs2 | logit_cal | +0.0018 [-0.0012, +0.0047] | 1.000 |

### Surface fits (LOVO floor)

| Suite | Method | beta_N (95% CI, effective) | beta_P (95% CI, effective) | rel. RMSE excess [95% CI] | monotone |
|---|---|---|---|---|---|
| chaos3 | ce_raw | 0.327 [0.276, 0.394] | 0.272 [0.139, 0.348] | 0.219 [0.177, 0.288] | False |
| chaos3 | ce_logit_cal | 0.765 [0.312, 1.527] | 0.224 [0.126, 0.655] | 0.181 [0.075, 0.422] | False |
| chaos3 | pearson_raw | 0.269 [0.181, 0.379] | 0.204 [0.122, 0.286] | 0.242 [0.228, 0.294] | False |
| chaos3 | pearson_logit_cal | 0.802 [0.270, 1.621] | 0.227 [0.113, 0.842] | 0.184 [0.082, 0.395] | False |
| alpha2 | ce_raw | 0.855 [0.495, 1.431] | 0.202 [0.144, 0.289] | 0.087 [0.071, 0.157] | False |
| alpha2 | ce_logit_cal | 0.432 [0.185, 0.862] | 0.236 [0.177, 0.796] | 0.108 [0.088, 0.231] | False |
| alpha2 | pearson_raw | 0.324 [0.220, 0.715] | 0.216 [0.168, 0.260] | 0.136 [0.102, 0.208] | False |
| alpha2 | pearson_logit_cal | 0.359 [0.190, 1.001] | 0.245 [0.175, 0.381] | 0.127 [0.066, 0.276] | False |
| dices3 | ce_raw | 0.553 [0.315, 0.891] | 0.000 [0.000, 1.766] | 0.148 [0.131, 0.315] | False |
| dices3 | ce_logit_cal | 0.835 [0.256, 1.461] | 0.113 [0.000, 3.000] | 0.166 [0.161, 0.583] | False |
| dices3 | pearson_raw | 0.190 [0.106, 0.755] | 0.114 [0.000, 0.431] | 0.151 [0.147, 0.292] | False |
| dices3 | pearson_logit_cal | 0.579 [0.190, 1.409] | 0.160 [0.000, 3.000] | 0.286 [0.146, 0.789] | False |
| hs2 | ce_raw | 0.692 [0.507, 0.960] | 0.484 [0.138, 1.835] | 0.223 [0.170, 0.441] | False |
| hs2 | ce_logit_cal | 0.468 [0.305, 0.844] | 0.882 [0.604, 2.409] | 0.149 [0.105, 0.420] | False |
| hs2 | pearson_raw | 0.158 [0.112, 0.223] | 0.234 [0.000, 0.384] | 0.204 [0.167, 0.315] | False |
| hs2 | pearson_logit_cal | 0.603 [0.422, 0.842] | 0.518 [0.240, 1.053] | 0.243 [0.189, 0.552] | False |

Full difference tables with intervals for every setting: [`results/tables_main.md`](results/tables_main.md) (F1, F2, F4) and [`results/tables_full.md`](results/tables_full.md) (all 112 settings, all metrics, RPS-trained `dices3` judges, ChaosNLI halves). Figures: `figures/fig1_primary_score_vs_model_size.png`, `fig2_paired_difference_vs_model_size.png`, `fig3_primary_score_vs_budget.png`, `fig4_scaling_surface_fit.png` (all with `ax.grid(True)`). Reading guide: [`HOW_TO_READ_RESULTS.md`](HOW_TO_READ_RESULTS.md).

### Sensitivity checks

- **RPS-trained `dices3` judges** (Qwen3 ladder, `B_total` = 1,024, nRPS, raw): 0.2110 (0.6B), 0.2116 (1.7B), 0.2093 (4B), 0.2085 (8B), 0.2035 (14B) vs CE-trained 0.2113, 0.2103, 0.2086, 0.2065, 0.2022. RPS-training is within 0.0020 nRPS of CE-training at every size (lower at 0.6B, higher at 1.7B to 14B), so training on the metric's own proper score does not beat CE-training here either.
- **`Qwen3-4B` (non-2507) vs `Qwen3-4B-Instruct-2507`** on `dices3` at 1,024: CE raw 0.2074 vs 0.2086, Pearson raw 0.2644 vs 0.2646; the generation choice does not move the comparison.
- **Hypothesis counts under the U-statistic floor:** H80-3 fails there too (above).

## Caveats

1. **Primary score differs by suite as pre-registered** (Brier on `chaos3`, `alpha2`; nRPS on `dices3`, `hs2`); the verdicts use these. nRPS, CE and TVD are reported for every setting in `results/tables_full.md`. nRPS is distance-aware only on the ordinal suites; `chaos3` is unordered.
2. **Fresh runs do not reproduce the archived Experiment 24/25/29 predictions.** The archive comparison (diagnostic only, `results/parity_vs_archives.json`; 40 (draw, budget, objective) pairs compared per cell for Qwen3-4B on four suites and Llama-3.1-8B on `chaos3`, `dices3`) has mean fresh-minus-archive test score differences between -0.0078 and +0.0073, but individual forecasts differ (median max abs probability difference 0.13 to 0.47, base-model probabilities up to 0.52) and the same learning rate and step is selected in only 48% to 73% of draws. Experiment 29 ran on RTX A4000 GPUs, this grid on an A100; this grid is internally consistent (one harness, one GPU type) but its 4B and 8B cells are not archive replications. `llama31_8b` `alpha2` and `hs2` have no comparable archive.
3. **Prior exposure:** the `Qwen3-4B-Instruct-2507` and `Llama-3.1-8B-Instruct` results on these splits were seen in Experiments 24, 25 and 29 before this protocol; the other five checkpoints had not been trained on these suites.
4. **Five draws only** (draws 0 to 4 of the 10 stored), so the draw component of every interval is coarse; B = 16 cells are very noisy (8 training items); Holm over 112 tests is conservative, which is why many point-estimate wins are not Holm wins.
5. **Pearson-trained judges:** 124 of 580 Pearson-objective training runs had at least one mini-batch where the correlation was undefined (constant batch) and was skipped; those runs stay in all denominators (no run had a zero weight change).
6. **One small non-convex search per cell** (3 learning rates x 4 checkpoints, rank-8 LoRA on the top 4 blocks, 16 to 160 steps): results describe this optimizer and budget, not the best achievable judge of either kind. Raw CE-trained and Pearson-trained judges use 0.75 B labels; calibrated ones use all B.
7. **Deviations from `PROTOCOL.md`** (full text in `ANALYSIS_CLARIFICATIONS.md`): GPU 0 at launch instead of GPUs 3 and 4 (busy at launch), and the queue later added GPUs 7 and 4 after two idle checks as `ANALYSIS_CLARIFICATIONS.md` A.1 allows (GPU 0: Qwen3-8B, Qwen3-14B, Llama-3.1-8B; GPU 7: Qwen3-1.7B, Qwen3-4B-Instruct-2507, Llama-3.2-3B; GPU 4: Qwen3-0.6B, Qwen3-4B non-2507; all A100-SXM4-80GB); the rebuilt Experiment 29 bundle has SHA-256 `a04287e7...` instead of the pinned `301869bb...` (all raw-file pins pass and all 324 archived baseline values reproduce exactly; the byte difference is unexplained); no archived predictions reused (all 112 settings fresh); calibrator and Pearson-undefined handling flagged instead of aborting.
8. **One report-script fix, 12-07-2026:** `scripts/make_report_exp80.py` crashed on an empty "undefined draws" cell while writing the ChaosNLI-halves table (`int(NaN)`); the cell value is now skipped when it is NaN. No score, verdict or table value changed (scoring and parity had already finished and are unchanged). `scripts/headline_exp80.py` (new) computes the win counts and the nRPS / CE / TVD, slope and surface tables above from `results/scored/`.
9. **Cost and compute:** training wall time about 11 h (first queue-launched training 15:25 PST 12-01 to 02:42 PST 12-02, up to three trainings at once per GPU on GPUs 0, 4 and 7; summed per-run time about 47 h); scoring 603 s on CPU (12-07); pytest 38 passed.
10. **QA:** one independent QA pass before commit, report in `qa/exp80_qa_07Dec2026.md`.
