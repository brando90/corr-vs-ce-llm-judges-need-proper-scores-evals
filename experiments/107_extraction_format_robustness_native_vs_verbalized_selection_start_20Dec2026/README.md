# Experiment 107: Extraction Format Robustness (Native Token Logprobs vs Verbalized JSON vs Mixed-Format Pool) | start 12-20-2026

**TL;DR:** Answering Reviewer 2's objection that proper-score selection gains might be an artifact of native next-token logprobs, we evaluate held-out selection regret on Exp 46's 4 paired local open-weight judges (`gemma-2-2b`, `llama3.2-3b`, `qwen2.5-1.5b`, `qwen2.5-3b`) across 5 datasets (ChaosNLI SNLI/MNLI/AlphaNLI, DICES-350/990; $n_{\text{val}}=50$, $B=500$ item-clustered replicates $\times 10$ splits) under three extraction regimes on the **exact same paired items**:
1. **Native-only pool:** Proper-score selection beats Spearman on 4/5 sets (+8.83 to **+40.36** [+2.16, +105.63] sp on DICES-990) and Pearson on 4/5 sets (+2.83 to +17.93 sp); tiny tie on SNLI (-0.90 / -1.49 sp).
2. **Verbalized-only pool:** The proper-score advantage is **even larger** — positive on **5/5 sets** for both Spearman and Pearson, with 95% CIs strictly $>0$ on SNLI (**+55.03 / +61.37 sp**), DICES-350 (**+107.73 / +101.06 sp**), and DICES-990 (**+82.80 / +97.25 sp**).
3. **Mixed-format pool (all 8 native + verbalized variants competing):** Proper-score selection beats Spearman by **+93.54 sp** (DICES-350) and **+101.47 sp** (DICES-990) by automatically selecting the better-calibrated extraction format (`nat_share=0.00` on DICES vs `0.63–0.75` on ChaosNLI), whereas Spearman blindly picks `nat_share=0.88` on DICES-990.

## Results (Skill Points; Positive = Proper-Score Selection Wins)
| Regime | Dataset ($N$) | Sp $-$ Proper [95% CI] | Pe $-$ Proper [95% CI] |
|---|---|---:|---:|
| Native | `chaosnli_snli` (143) | -0.90 [-7.44, +7.68] | -1.49 [-8.37, +9.43] |
| Native | `chaosnli_mnli` (123) | +12.81 [-0.97, +33.39] | +8.56 [-1.65, +22.89] |
| Native | `chaosnli_alphanli` (144) | +8.83 [-8.09, +37.85] | +2.83 [-8.79, +20.89] |
| Native | `dices350` (63) | +9.14 [-6.62, +38.08] | +14.40 [-5.08, +45.22] |
| Native | `dices990` (77) | **+40.36** [+2.16, +105.63] | +17.93 [-1.33, +59.46] |
| Verbalized | `chaosnli_snli` (143) | **+55.03** [+11.13, +92.45] | **+61.37** [+20.35, +90.71] |
| Verbalized | `chaosnli_mnli` (123) | +16.34 [0.00, +52.76] | +20.48 [0.00, +46.00] |
| Verbalized | `chaosnli_alphanli` (144) | +9.00 [-4.60, +29.65] | +9.78 [-2.64, +26.36] |
| Verbalized | `dices350` (63) | **+107.73** [+29.27, +178.05] | **+101.06** [+25.82, +177.32] |
| Verbalized | `dices990` (77) | **+82.80** [+24.59, +153.44] | **+97.25** [+32.91, +168.81] |
| Mixed | `chaosnli_snli` (143) | -1.08 [-7.83, +12.12] | -1.44 [-9.53, +14.64] |
| Mixed | `chaosnli_mnli` (123) | +12.73 [-1.15, +32.84] | +8.71 [-2.17, +27.65] |
| Mixed | `chaosnli_alphanli` (144) | +10.22 [-7.88, +38.00] | +3.73 [-8.30, +21.74] |
| Mixed | `dices350` (63) | **+93.54** [+22.22, +168.77] | **+93.61** [+16.55, +160.96] |
| Mixed | `dices990` (77) | **+101.47** [+59.24, +168.08] | **+83.69** [+50.05, +122.70] |

## Reproduce
`OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 experiments/107_extraction_format_robustness_native_vs_verbalized_selection_start_20Dec2026/scripts/run_exp107.py`


## Leak-Free Audit Update (12-20-2026, post-Mega-QA Round 1)
- Rerun with strictly item-disjoint outer clustered bootstrap (`assert len(np.intersect1d(vi, ti)) == 0`) and paired seeds across native/verbalized/mixed regimes (`results/format_ablation_exp107.csv`).
- Full 5-set verbalized Spearman range: **+8.16** (AlphaNLI) to **+98.66** (DICES-350), 4/5 CIs > 0; native Spearman 4/5 positive (up to **+38.33 [-0.86, +91.54]** on DICES-990); mixed DICES **+89.22 [+24.74, +157.04]** (350) and **+102.96 [+62.16, +160.32]** (990). DICES $N=63, 77$ after requiring all 8 model-format forecasts valid ($n_{\text{val}}=\min(50,\lfloor N/2\rfloor)$).
