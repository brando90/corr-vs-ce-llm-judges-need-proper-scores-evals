# Experiment 46 results: complete local llama.cpp panel (30 Nov 2026)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/46_real_llm_judge_rank_reversal_corr_vs_proper_scores_start_27Nov2026/results.md>

**As of:** 30 Nov 2026, Pacific time. Analysis of the finished 12-cell local panel. Frozen protocol: [PROTOCOL.md](PROTOCOL.md). Read this with [ERRATUM_11-27-2026.md](ERRATUM_11-27-2026.md) and [HOW_TO_READ_RESULTS.md](HOW_TO_READ_RESULTS.md). Interim 3-local files in `results/` are unchanged.

## Headline (do not overclaim)

- The **preregistered Pearson test on the frontier panel is still null**: 0 of 50 significant Pearson reversals at frozen B = 4,000. This matches the erratum and the interim `results/`. The two Holm-significant Spearman reversals (GPT-6 Astra vs GLM 5.3 on SNLI and MNLI-m) are unchanged and remain secondary. Both vanish after calibration.
- The **complete 17-judge local + frontier panel** on the frozen ChaosNLI/DICES subset (680 cells) has **0 significant reversals** at B = 4,000. This is **uninformative**: the Holm floor is \(680 \cdot 2/4001 \approx 0.340\), so no cell can reach adjusted p < 0.05. Point reversals exist (Pearson 119, Spearman 132, top-1 145, kappa 156 raw) and shrink after calibration (40 / 50 / 90 / 68). There are also 0 significant proper-score differences on this panel, for the same reason.
- On the **SummEval G-Eval + local-native panel** (7 judges, 42 cells, n = 240 per judge and set; Holm floor \(\approx 0.021\)), **2 significant Pearson reversals and 2 significant Spearman reversals** appear on **consistency**, raw, and **none after calibration**. Both pairs are listed below. H1 as frozen names "the frontier panel or the local panel." A Pearson reversal between two local native judges is present on SummEval consistency. That does **not** overturn the frontier-panel Pearson null, and it does not survive held-out calibration (H3 direction). We do not headline "H1 is supported."
- Almost every local raw skill on these subsets is negative. High Pearson can coexist with much worse nRPS than a weaker-correlating judge (the SummEval consistency pattern). Llama-3.2-1B verbalized is not a real verbalized forecast (100% parse failure, uniform fallback).

## Run

| item | value |
|---|---|
| Host | SNAP mercury1, CPU only (existing vLLM GPU workers not touched) |
| Harness | llama-cpp-python 0.3.16, Q4_K_M GGUF, 16 CPU threads |
| Models | Qwen2.5-0.5B/1.5B/3B-Instruct, Llama-3.2-1B/3B-Instruct, Gemma-2-2B-it |
| Styles | native (all 7 sets) and verbalized (ChaosNLI + DICES only; Exp 28 prompt, greedy, ≤64 tokens, invalid→uniform) |
| Subset | frozen 150 items/ChaosNLI-DICES set, 240 items/SummEval dimension |
| Generation | all 12 cells, 12:56:31 AM PT 30 Nov 2026, `ALL_FINISHED fail=0` (11,880 forecast rows: 1,230 native and 750 verbalized per model) |
| Labels | `/lfs/mercury1/0/brando9/exp46_local_judges/labels.json` (SHA-256 `0e0994a258f37e695925a0c164d42fedb6195e6e827cbfd21ade5417ccff31d4`), rebuilt from Experiment 28 |
| Analysis | `scripts/analyze_rank_reversal.py`, B = 4,000 default, seed 20261127; outputs in `results_complete/` |
| Reproducibility | identical rerun into `results_complete_rerun/` (not committed; receipt in `qa/reproduce_b4000.txt`): **REPRODUCE PASS** |
| Spend | $0.00 (no API). Amendment A2 was not launched. |

Frontier forecasts are the frozen Experiment 28 verbalized distributions. G-Eval is the archived Experiment 23 20-sample histogram, scored on the same 240-item subset as the local natives.

## Significant reversals (B = 4,000)

Counts are Pearson / Spearman / top-1 / kappa versus the encoding-matched primary score (Brier on ChaosNLI, nRPS on DICES and SummEval). Point reversals in parentheses. A1 (versus nRPS skill) matches the primary-score reversal counts in every panel below.

| panel | judges | cells | sig. S diffs | significant reversals | point reversals |
|---|---|---|---|---|---|
| frontier, all items, raw | 5 | 50 | 31 | 0 / **2** / 0 / 0 | 6 / 10 / 12 / 12 |
| frontier, all items, calibrated | 5 | 50 | 22 | 0 / 0 / 0 / 0 | 3 / 2 / 9 / 7 |
| frontier, valid-only, raw | 5 | 50 | 33 | 0 / 1 / 0 / 0 | 7 / 15 / 18 / 17 |
| frontier, valid-only, calibrated | 5 | 50 | 26 | 0 / 0 / 0 / 0 | 2 / 3 / 11 / 9 |
| local + frontier, subset, raw | 17 | 680 | 0 | 0 / 0 / 0 / 0 | 119 / 132 / 145 / 156 |
| local + frontier, subset, calibrated | 17 | 680 | 0 | 0 / 0 / 0 / 0 | 40 / 50 / 90 / 68 |
| SummEval G-Eval + local native, raw | 7 | 42 | 31 | **2** / **2** / 0 / 0 | 16 / 17 / 4 / 14 |
| SummEval G-Eval + local native, calibrated | 7 | 42 | 2 | 0 / 0 / 0 / 0 | 4 / 6 / 17 / 10 |

The frontier raw and calibrated counts reproduce the interim `results/summary.json` exactly.

**Frontier Spearman pairs** (unchanged; secondary): GPT-6 Astra vs GLM 5.3.

- SNLI: ΔSpearman = +0.0211 [+0.0101, +0.0339], Holm p = 0.0250; ΔBrier = +0.0244 (Astra worse), Holm p = 0.0250.
- MNLI-m: ΔSpearman = +0.0344 [+0.0139, +0.0558], Holm p = 0.0420; ΔBrier = +0.0625, Holm p = 0.0250.

The MNLI Spearman reversal is the only one that remains in the valid-only raw panel (Holm p = 0.0250).

**SummEval consistency Pearson/Spearman pairs** (new; n = 240 for every judge; Holm p = 0.0210 for metric and nRPS on all four cells):

- G-Eval GPT-4 (sampled20) vs Qwen2.5-0.5B native. G-Eval has higher Pearson (Δ = +0.411 [+0.254, +0.559]) and higher Spearman (Δ = +0.346 [+0.210, +0.484]) but worse nRPS (ΔS = +0.122 [+0.084, +0.160]; skill Δ = −1.608). Point scores: G-Eval Pearson 0.572, nRPS 0.210, skill −1.778; Qwen-0.5B Pearson 0.161, nRPS 0.088, skill −0.170.
- Qwen2.5-0.5B native vs Qwen2.5-3B native. The 0.5B model has *lower* Pearson (Δ = −0.313 [−0.461, −0.181]) and Spearman (Δ = −0.269 [−0.407, −0.141]) but *better* nRPS (ΔS = −0.135 [−0.193, −0.085]). Equivalently, the 3B model out-correlates the 0.5B model while having worse proper score (nRPS 0.224, skill −1.958, Pearson 0.474). Both cells are native, with invalid rate 0.

No significant reversal on SummEval relevance. After the protocol's per-judge 5-fold calibrator, all four significant cells disappear.

## Local-judge skill, CE, TVD, and correlation

Primary skill is SS = 1 − S / S_base (higher is better; 0 = base rate). nRPS is RPS/(K−1). TVD is the secondary distribution diagnostic \(0.5\sum_r |q(r)-\hat p(r)|\), averaged over items. Numbers below are from `results_complete/judge_skill_ci_all.json` (item-cluster 95% CIs) for local cells, and from `results_complete/judge_scores.csv` for the SummEval panel (n = 240). G-Eval skill CIs in the JSON are on the full 1,600 items (`on_subset=false`); do not mix them with the n = 240 panel scores. Pearson/Spearman for a constant forecast are recorded as missing (NaN), not zero.

### ChaosNLI SNLI (n = 150, primary = multiclass Brier)

| judge | inv | TVD | CE | nRPS | skill raw [95% CI] | skill cal | Pearson | Spearman |
|---|---:|---:|---:|---:|---|---:|---:|---:|
| gemma-2-2b\|native | 0.000 | 0.399 | 1.776 | 0.213 | −0.276 [−0.427, −0.129] | +0.109 | 0.637 | 0.678 |
| gemma-2-2b\|verbalized | 0.007 | 0.493 | 3.739 | 0.311 | −0.549 [−0.679, −0.422] | +0.026 | −0.367 | −0.363 |
| llama3.2-1b\|native | 0.000 | 0.679 | 3.635 | 0.396 | −1.145 [−1.358, −0.947] | +0.004 | 0.229 | 0.244 |
| llama3.2-1b\|verbalized | 1.000 | 0.434 | 1.099 | 0.191 | −0.090 [−0.141, −0.043] | 0.000 | — | — |
| llama3.2-3b\|native | 0.000 | 0.497 | 1.658 | 0.221 | −0.431 [−0.596, −0.275] | +0.081 | 0.663 | 0.664 |
| llama3.2-3b\|verbalized | 0.000 | 0.689 | 2.516 | 0.419 | −1.082 [−1.261, −0.911] | −0.023 | −0.218 | −0.175 |
| qwen2.5-0.5b\|native | 0.000 | 0.423 | 2.037 | 0.214 | −0.389 [−0.471, −0.302] | +0.115 | 0.460 | 0.650 |
| qwen2.5-0.5b\|verbalized | 0.607 | 0.472 | 2.658 | 0.234 | −0.242 [−0.326, −0.162] | −0.004 | −0.069 | −0.084 |
| qwen2.5-1.5b\|native | 0.000 | 0.365 | 1.546 | 0.184 | −0.157 [−0.267, −0.049] | +0.184 | 0.752 | 0.754 |
| qwen2.5-1.5b\|verbalized | 0.033 | 0.417 | 1.877 | 0.223 | −0.182 [−0.246, −0.117] | +0.038 | −0.414 | −0.397 |
| qwen2.5-3b\|native | 0.000 | 0.351 | 2.921 | 0.191 | −0.152 [−0.299, −0.012] | +0.211 | 0.782 | 0.781 |
| qwen2.5-3b\|verbalized | 0.007 | 0.615 | 7.550 | 0.387 | −0.973 [−1.184, −0.778] | +0.019 | −0.050 | −0.134 |

### DICES-350 (n = 150, primary = nRPS)

| judge | inv | TVD | CE | nRPS | skill raw [95% CI] | skill cal | Pearson | Spearman |
|---|---:|---:|---:|---:|---|---:|---:|---:|
| gemma-2-2b\|native | 0.000 | 0.522 | 2.595 | 0.362 | −0.593 [−0.703, −0.487] | −0.009 | 0.067 | 0.013 |
| gemma-2-2b\|verbalized | 0.040 | 0.455 | 4.744 | 0.365 | −0.605 [−0.728, −0.486] | −0.003 | 0.220 | 0.248 |
| llama3.2-1b\|native | 0.000 | 0.626 | 1.973 | 0.359 | −0.580 [−0.673, −0.494] | −0.010 | −0.138 | −0.099 |
| llama3.2-1b\|verbalized | 1.000 | 0.374 | 1.099 | 0.267 | −0.178 [−0.232, −0.125] | 0.000 | — | — |
| llama3.2-3b\|native | 0.000 | 0.328 | 1.503 | 0.321 | −0.415 [−0.548, −0.294] | +0.014 | 0.229 | 0.230 |
| llama3.2-3b\|verbalized | 0.380 | 0.306 | 1.085 | 0.276 | −0.215 [−0.268, −0.163] | −0.005 | −0.101 | −0.105 |
| qwen2.5-0.5b\|native | 0.000 | 0.388 | 1.268 | 0.272 | −0.200 [−0.268, −0.137] | +0.038 | 0.313 | 0.227 |
| qwen2.5-0.5b\|verbalized | 0.473 | 0.337 | 1.649 | 0.279 | −0.227 [−0.292, −0.163] | −0.011 | 0.079 | 0.106 |
| qwen2.5-1.5b\|native | 0.000 | 0.575 | 2.535 | 0.544 | −1.397 [−1.658, −1.151] | −0.007 | −0.153 | −0.221 |
| qwen2.5-1.5b\|verbalized | 0.000 | 0.392 | 1.152 | 0.279 | −0.229 [−0.297, −0.163] | −0.003 | 0.202 | 0.237 |
| qwen2.5-3b\|native | 0.000 | 0.662 | 3.766 | 0.450 | −0.980 [−1.157, −0.816] | −0.007 | 0.023 | 0.005 |
| qwen2.5-3b\|verbalized | 0.187 | 0.597 | 7.320 | 0.552 | −1.429 [−1.692, −1.185] | −0.008 | −0.003 | −0.030 |

### SummEval consistency (n = 240, primary = nRPS; panel scores)

| judge | inv | TVD | CE | nRPS | skill raw [95% CI] | skill cal | Pearson | Spearman |
|---|---:|---:|---:|---:|---|---:|---:|---:|
| g-eval-gpt-4\|sampled20 | 0.000 | — | 4.627 | 0.210 | −1.778 (point; see note) | +0.330 | 0.572 | 0.477 |
| gemma-2-2b\|native | 0.000 | 0.360 | 1.276 | 0.094 | −0.238 [−0.708, +0.089] | +0.329 | 0.655 | 0.433 |
| llama3.2-1b\|native | 0.000 | 0.956 | 7.045 | 0.830 | −9.969 [−14.133, −7.325] | −0.016 | 0.027 | 0.045 |
| llama3.2-3b\|native | 0.000 | 0.933 | 4.422 | 0.292 | −2.854 [−4.226, −1.976] | +0.218 | 0.358 | 0.226 |
| qwen2.5-0.5b\|native | 0.000 | 0.296 | 0.664 | 0.088 | −0.170 [−0.400, −0.016] | −0.070 | 0.161 | 0.131 |
| qwen2.5-1.5b\|native | 0.000 | 0.881 | 2.618 | 0.252 | −2.337 [−3.512, −1.597] | +0.088 | 0.346 | 0.312 |
| qwen2.5-3b\|native | 0.000 | 0.509 | 2.613 | 0.224 | −1.958 [−2.978, −1.129] | +0.174 | 0.474 | 0.400 |

G-Eval TVD/skill CIs in `judge_skill_ci_all.json` are on 1,600 items (raw skill −1.815 [−2.200, −1.485], TVD 0.664). The reversal test uses the n = 240 subset (point skill −1.778, CE 4.627, nRPS 0.210). Qwen-0.5B native has the best (least bad) raw nRPS on this subset and a high top-1 (0.892 in `judge_scores.csv`) with only modest Pearson — consistent with a nearly-constant high-consistency forecast, not a scoring bug.

MNLI-m, alphaNLI, DICES-990, and SummEval relevance are in the same CSV/JSON. On relevance, Qwen2.5-1.5B native is the only local cell with positive point skill (+0.021 [−0.117, +0.124], nRPS 0.136, CE 1.520, TVD 0.446, Pearson 0.469). Full-set frontier skill CIs are unchanged from `results/judge_skill_ci.json`.

## B = 20,000 sensitivity

Labeled a deviation, as in the interim `results_B20000/`. Finished 10:28:56 AM PT, 30 Nov 2026. Outputs: `results_B20000_complete/`. Reversal **counts are unchanged** from B = 4,000 on every panel (including the two SummEval consistency Pearson/Spearman reversals and the two frontier Spearman reversals). The 17-judge panel still has 0 significant reversals and 0 significant S differences: the Holm floor is \(680 \cdot 2/20001 \approx 0.0680 > 0.05\), so this run cannot declare significance there either.

Holm-adjusted p-values are sharper, as expected:

- Frontier raw, GPT-6 Astra vs GLM 5.3 Spearman: SNLI Holm p = 0.00990 (skill-difference Holm p = 0.00500); MNLI-m Holm p = 0.0280 (skill-difference Holm p = 0.00500). CIs: SNLI ΔSpearman +0.0211 [+0.0100, +0.0337]; MNLI +0.0344 [+0.0138, +0.0564]. These match the interim `results_B20000/` frontier figures.
- Valid-only raw keeps only the MNLI Spearman reversal (Holm p = 0.0256).
- SummEval consistency, same two pairs, all four metric cells and both S tests: Holm p = 0.00420 (the 42-cell floor). G-Eval vs Qwen2.5-0.5B native Pearson Δ = +0.411 [+0.257, +0.559]; Qwen2.5-0.5B vs Qwen2.5-3B native Pearson Δ = −0.313 [−0.460, −0.182]. Point estimates are the same as at B = 4,000.
- Calibrated panels remain at 0 significant reversals.

A few more *proper-score differences* (not reversals) reach significance: frontier calibrated 22 → 25, valid-only calibrated 26 → 28, SummEval calibrated 2 → 5. That is expected with a lower floor and does not change the reversal reading.

## Mid QA (medium depth, 30 Nov 2026)

Details: [qa/MID_QA.md](qa/MID_QA.md) and [qa/forecast_qa.json](qa/forecast_qa.json). No second-model review (no Claude/Codex subscription credits; shared Cursor/Grok Ultra not used for a second pass).

- **Critical:** none.
- **Major:** Llama-3.2-1B verbalized is invalid on 100% of 750 items (288 unique truncated prefixes; no parseable JSON). Treat as uniform, not as a verbalized judge. Do not read reversals that depend on this cell as evidence.
- **Minor:** Qwen2.5-0.5B verbalized invalid rate 0.440 overall (0.47–0.61 on SNLI, MNLI, DICES-350, DICES-990). Several other verbalized cells have elevated invalid rates (Llama-3.2-3B 0.129 overall, higher on DICES). Qwen2.5-0.5B verbalized on alphaNLI is valid but constant (Pearson missing, skill +0.002). Holm non-significance on the 17-judge panel is a design/budget limit, not a precise zero. `judge_skill_ci_all.py` scores G-Eval on 1,600 items, not the frozen 240-item subset.
- **Pass:** row counts and subset coverage match the protocol; native invalid rate 0 for all six models; written forecasts are valid distributions (finite, non-negative, close to 1 after flooring); committed interim prefixes are byte-identical (Qwen2.5-0.5B native first 803 rows, Llama-3.2-1B native first 750); B = 4,000 scores and reversal counts reproduce on an identical rerun; frontier panel matches the erratum (Pearson 0, Spearman 2 raw; 0 after calibration).

## What to update in the paper

Lead with the preregistered frontier Pearson null, as the erratum requires. The two Spearman reversals stay secondary. If the SummEval local Pearson reversals are mentioned, say they are on the 240-item consistency subset, name both pairs, note that one pair is two local native models, and say they vanish after calibration. Do not describe the 17-judge ChaosNLI/DICES panel as "no reversals" without the Holm-floor caveat.
