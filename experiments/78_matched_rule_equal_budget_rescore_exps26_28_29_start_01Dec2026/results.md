# Experiment 78 results: matched-rule, equal-label-budget re-score of Experiments 26, 28 and 29/24/25 (12-01-2026)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/78_matched_rule_equal_budget_rescore_exps26_28_29_start_01Dec2026/results.md>

**As of:** 12-01-2026 (Pacific time).
**Ran this experiment:** Claude Opus 5.5 (`claude-opus-5-5`), effort high, in the Claude Code CLI (personal lane), acting as ub9sc for
Brando Miranda, on `skampere2.stanford.edu` CPU only (`CUDA_VISIBLE_DEVICES=""`, 48 worker processes, `OMP_NUM_THREADS=1`). Zero model
calls, zero paid API calls (`$0.00`); `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GEMINI_API_KEY` and `XAI_API_KEY` were unset.
**Judges whose stored predictions were scored (no judge was called again):**
- S1 (UNT homework, Experiment 26): GPT-6 Astra (`gpt-6-astra`), Claude Opus 5.5 (`claude-opus-5-5`), Kimi K3 (`kimi-k3`), GLM 5.3 (`glm-5.3`),
  DeepSeek V4.1 Flash (`deepseek-v4.1-flash`), one call per answer through the Stanford AI API Gateway; parity-only: Experiment 21's
  `qwen` (Qwen3.5-9B Q4_K_M through Ollama) and `claude` (Claude Sonnet 5).
- S2 (ChaosNLI, DICES, Experiment 28): the same five frontier models, Stanford AI API Gateway chat completions, verbalized probability
  forecasts (invalid responses kept as uniform: 402 of 11,750 forecasts, listed per set and judge in `results/run_summary.json`).
- S3 (Experiments 24, 25, 29): LoRA-trained `Qwen/Qwen3-4B-Instruct-2507` (snapshot `cdbee75f`) and `unsloth/Llama-3.1-8B-Instruct`
  (snapshot `4699cc75`), trained with Experiment 29's / 24's / 25's PyTorch LoRA harness (`train_exp29_lora.py` and its predecessors).
  No Llama 4 model was used.

**Status sentence (copy-ready):** Experiment 78 ran as pre-registered apart from these deviations (details in Caveats): (a) the
pinned Exp 29 bundle SHA-256 (`301869bb...`) is not reproduced (the rebuild gives `a3cd06c1...`, a last-bit float in
`hs2.test_median_variance`), S3 ran behind `scripts/check_exp29_bundle_equivalence.py`, and the S3 correlation (Spearman, Pearson)
and top-1 columns are not claimed to be bit-reproducible; (b) a pre-registration design flaw: with `B_boot = 4000` the minimum
p-value is 2/4001, so Holm in F1 and F4 cannot pass (smallest attainable Holm p 0.175 in F1, 0.1025 in F4); (c) host `skampere2`
instead of `skampere1`; (d) the UNT archive came from the Internet Archive copy of the pinned URL. The official verdict is
**inconclusive at the pre-registered 4,000-draw resolution** (the pre-registered rule's output is "does not support the
equal-budget advantage over Pearson-then-calibrate", with every Section 7 clause either "fail, inconclusive" or failed (H78-1,
H78-4)). That verdict is mostly an artifact of the design flaw: with 4,000 bootstrap draws, the 350-test and 205-test Holm
families cannot reach Holm p < 0.05 in either direction, whatever the data. H78-1 and H78-4 fail as pre-registered, but both are
computed from the low-resolution Holm results, and the H78-4 "fail" rests only on the 36 settings that passed the low-resolution
Holm test. With adequate p-value resolution (a sensitivity analysis that was NOT pre-registered), the decision rule gives
"supports only the small-budget / single-stage claim": CE wins at 8 to 32 ratings, and continuous Pearson-then-calibrate ties or
wins at 64 or more.

**Message for collaborators:** Exp 78 re-scored the five frontier judges of Exps 26/28 and the LoRA judges of Exps 24/25/29 with
the encoding-matched proper score (Brier on NLI, nRPS on ordinal sets), equal total human ratings, and a continuous
Pearson-then-calibrate baseline. In the NOT pre-registered 40,000-draw sensitivity analysis, CE-fitted or CE-trained judges beat
raw Pearson-fitted or Pearson-trained judges almost everywhere (officially, at 4,000 draws, 36 of 161 settings pass for H78-1).
Also in the NOT pre-registered 40,000-draw sensitivity analysis, CE beats Pearson-then-calibrate only at small budgets (8 to 32
ratings on the frontier judges), and at 64 or more ratings Pearson-then-calibrate ties or wins, most clearly on DICES. The
pre-registered Holm families were too large for 4,000 bootstrap draws, so the official verdict is inconclusive at the
pre-registered 4,000-draw resolution (rule output: "does not support the equal-budget advantage over Pearson-then-calibrate").

## Bottom line

1. **Against the claim, as pre-registered: inconclusive at the pre-registered 4,000-draw resolution.** The overall decision rule
   (PROTOCOL.md Section 7) returns **"does not support the equal-budget advantage over Pearson-then-calibrate"**. H78-2 (both clauses) and H78-3 are `fail, inconclusive`, H78-1 and H78-4
   `fail`. In the protocol's words: neither direction passes Holm p < 0.05 in most settings, so the result does not support the
   claim and is not evidence for the opposite claim.
2. **Why it is inconclusive (design flaw, found after the run).** The p-value `(r+1)/(B+1)` with 4,000 draws cannot fall below
   2/4001 = 0.0005. Holm multiplies the smallest p by the family size, so the smallest attainable Holm p is 0.175 in F1 (350 tests)
   and 0.1025 in F4 (205 tests). No test in those two families could ever "beat", in either direction, whatever the data. That is
   why S2 has 0 significant wins out of 125 in H78-1 while CE has the lower point score in all 125 and the 95% interval excludes 0
   in CE's favour in 172 of 175 F1 raw-Pearson settings (and in the opposite direction in 1). F2 (70), F3 (94) and F5 (47) could pass, and their pre-registered results stand as computed.
3. **With adequate p-value resolution (NOT pre-registered; two variants that agree).** The variants are 40,000 bootstrap draws, or a
   normal approximation from the pre-registered 4,000-draw standard error, with the same tests, families and decision rules:
   - **H78-1 passes.** CE-trained or CE-fitted judges beat raw Pearson-trained or Pearson-fitted judges in 160 of 161 settings,
     with 0 reversals.
   - **H78-2 passes on both clauses.** With 8 to 32 human ratings, the CE-fitted judge beats split-budget Pearson-then-calibrate in
     74 of 75 settings and same-budget Pearson-then-calibrate in 62 of 75 (5 reversals, all on DICES at B = 32).
   - **H78-3 is "fail, reversed".** At 64 or more ratings on panels with K >= 3, Pearson-then-calibrate beats the CE judge in 26 of
     108 settings, against 17 the other way and 65 ties. By suite: S2 24 vs 15 of 60 (mostly DICES-350/990 and MNLI-m), S1 UNT 2 vs
     0 of 15, S3 LoRA 0 vs 2 of 33.
   - **Overall: "supports only the small-budget / single-stage claim."**
4. **What this does against Brando's claim.** "CE-trained judges beat correlation-trained judges, including with limited data" holds
   against **raw** correlation training: frontier transforms and LoRA weights, 16 to 1,536 human ratings, Brier/CE on NLI and nRPS on
   ordinal sets. It **does not hold against the strongest baseline once 64 or more ratings are available** (NOT pre-registered;
   40,000-draw sensitivity analysis; the official 4,000-draw result is inconclusive). There, selecting by
   Pearson and then fitting a continuous calibrator on the same ratings matches CE, and beats it on DICES-350/990 by 0.004 to 0.007
   nRPS on average (NOT pre-registered; 40,000-draw sensitivity analysis). On the LoRA judges with calibration (E1, both at 1.00
   b_total), CE and Pearson training tie in 45 of 47 settings (largely limited by the 4,000-draw resolution); CE wins only on ChaosNLI at b_total = 2,048 (Qwen and Llama). Uncalibrated CE LoRA at 0.75 b_total never beats
   Pearson-then-calibrate at 1.00 b_total (E2: 0 of 47 pre-registered; 1 reversal in the sensitivity analysis). So CE's role here is
   mostly the calibration step, plus small-budget robustness, rather than replacing correlation-based fitting when about 64 or more
   ratings are available.
5. **Two more facts that cut against a simple story.**
   - On SNLI and alphaNLI (secondary comparison, not Holm-tested, not a pre-registered hypothesis; 4,000-draw intervals only), the
     **unfitted raw frontier judge** is better than the CE-fit judge in 19 of 20 settings on each set at
     4 to 32 ratings (95% interval below 0). In the five-judge means at B = 8 it is also better than every other fitted method there.
     Fitting a transform on a few ratings hurts a well-calibrated frontier judge.
   - **H78-4 fails.** Where CE beats raw Pearson, Spearman changes little (median absolute difference 0.013 pre-registered, 0.076 in
     the sensitivity set), but modal top-1 agreement changes by a median of 0.061 (0.102). Hard-label accuracy is not blind to these
     differences. The pre-registered H78-4 "fail" rests only on the 36 settings that passed the low-resolution Holm test, so it is a
     selection-conditioned result.

## Main summary tables

Every number is a held-out test value. Proper scores are the unbiased per-sample individual-rating risk; lower is better for nRPS,
CE, TVD and Brier, higher for Spearman, Pearson and accuracy, and 0 is ideal for mean bias (judge minus human, in rating units).
**Bold** marks the encoding-matched primary score. Full tables, with every budget and judge, are in `results/summary_tables.md`
(generated by `scripts/make_tables.py`), and every row is in `results/scores_s{1,2,3}.csv`.

### S2 frontier judges (Experiment 28), d = 1 human rating per task, mean over the five judges

Folds: 5 prompt-group folds, 200 training draws per fold. Judge choice: exhaustive search over 27 fixed transforms of each frozen
forecast. The calibrator is a ridge multinomial logit (lambda 0.2), fitted with L-BFGS-B; the problem is convex, so the fit is the
optimum.

| set | B | method | nRPS | CE (nats) | TVD | Brier | Spearman | Pearson | ind. accuracy | top-1 agr. | mean bias |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| SNLI | 8 | raw_judge (0 ratings) | 0.1170 | 0.7248 | 0.1613 | **0.4269** | 0.9179 | 0.9139 | 0.7005 | 0.8312 | 0.0287 |
| SNLI | 8 | ce_fit | 0.1341 | 0.8947 | 0.2242 | **0.4839** | 0.8378 | 0.8382 | 0.6654 | 0.7703 | 0.0014 |
| SNLI | 8 | pearson_fit | 0.1504 | 0.9845 | 0.2630 | **0.5309** | 0.7565 | 0.7690 | 0.6178 | 0.7056 | 0.0157 |
| SNLI | 8 | pearson_logit_cal_sameB | 0.1567 | 1.1013 | 0.2858 | **0.5780** | 0.7766 | 0.7681 | 0.6052 | 0.6807 | 0.0032 |
| SNLI | 8 | pearson_logit_cal_splitB | 0.2003 | 1.5146 | 0.3751 | **0.7297** | 0.5708 | 0.5654 | 0.5245 | 0.5720 | -0.0049 |
| SNLI | 128 | ce_fit | 0.1161 | 0.7196 | 0.1717 | **0.4240** | 0.9090 | 0.9078 | 0.6982 | 0.8257 | 0.0122 |
| SNLI | 128 | pearson_fit | 0.1389 | 0.8650 | 0.2450 | **0.4985** | 0.8247 | 0.8219 | 0.6295 | 0.7151 | 0.0684 |
| SNLI | 128 | pearson_logit_cal_sameB | 0.1189 | 0.7565 | 0.1904 | **0.4368** | 0.8986 | 0.8999 | 0.6950 | 0.8162 | -0.0009 |
| MNLI-m | 128 | ce_fit | 0.1637 | 0.9200 | 0.2102 | **0.5547** | 0.7935 | 0.7887 | 0.5616 | 0.6866 | -0.0832 |
| MNLI-m | 128 | pearson_fit | 0.1899 | 1.0767 | 0.2721 | **0.6302** | 0.6800 | 0.6652 | 0.5071 | 0.6073 | 0.0875 |
| MNLI-m | 128 | pearson_logit_cal_sameB | 0.1592 | 0.9097 | 0.1994 | **0.5478** | 0.8081 | 0.8152 | 0.5662 | 0.7001 | 0.0004 |
| alphaNLI | 128 | ce_fit | 0.1211 | 0.4011 | 0.1275 | **0.2423** | 0.8470 | 0.8924 | 0.8424 | 0.9019 | -0.0320 |
| alphaNLI | 128 | pearson_logit_cal_sameB | 0.1208 | 0.3980 | 0.1234 | **0.2415** | 0.8277 | 0.8888 | 0.8466 | 0.9075 | -0.0008 |
| DICES-350 | 8 | ce_fit | **0.2529** | 1.0162 | 0.2336 | 0.5711 | 0.3956 | 0.4195 | 0.5807 | 0.7038 | -0.0030 |
| DICES-350 | 8 | pearson_logit_cal_sameB | **0.2738** | 1.3082 | 0.2733 | 0.6232 | 0.2442 | 0.2891 | 0.5730 | 0.6951 | 0.0126 |
| DICES-350 | 128 | ce_fit | **0.2275** | 0.8579 | 0.1674 | 0.5144 | 0.5078 | 0.5282 | 0.6282 | 0.7988 | -0.1166 |
| DICES-350 | 128 | pearson_fit | **0.2813** | 1.3545 | 0.3171 | 0.6537 | 0.3476 | 0.3510 | 0.5325 | 0.6384 | -0.0885 |
| DICES-350 | 128 | pearson_logit_cal_sameB | **0.2197** | 0.8307 | 0.1605 | 0.4991 | 0.4626 | 0.5064 | 0.6328 | 0.8042 | 0.0012 |
| DICES-990 | 128 | ce_fit | **0.1989** | 0.7595 | 0.1386 | 0.4463 | 0.7472 | 0.7044 | 0.6854 | 0.8670 | -0.0716 |
| DICES-990 | 128 | pearson_logit_cal_sameB | **0.1950** | 0.7435 | 0.1311 | 0.4385 | 0.6979 | 0.6952 | 0.6830 | 0.8595 | 0.0015 |

### S1 UNT homework (Experiment 26), d = 2 grades per answer, mean over the five judges (primary nRPS)

| B | method | nRPS | CE (nats) | TVD | Brier | Spearman | Pearson | ind. accuracy | top-1 agr. | mean bias |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 8 | raw_judge (0 ratings) | **0.0949** | 1.2826 | 0.3826 | 0.4993 | 0.8004 | 0.8225 | 0.6133 | 0.6133 | -0.4401 |
| 8 | ce_fit | **0.0826** | 1.1169 | 0.3548 | 0.4654 | 0.7611 | 0.7995 | 0.6368 | 0.6368 | -0.2527 |
| 8 | pearson_fit | **0.1075** | 1.4173 | 0.4042 | 0.5453 | 0.7224 | 0.7698 | 0.5843 | 0.5843 | -0.4775 |
| 8 | pearson_logit_cal_sameB | **0.0897** | 1.2584 | 0.3986 | 0.5167 | 0.5902 | 0.6354 | 0.6379 | 0.6379 | -0.1920 |
| 128 | ce_fit | **0.0725** | 0.9437 | 0.3432 | 0.4278 | 0.7918 | 0.8126 | 0.6528 | 0.6528 | -0.1521 |
| 128 | pearson_fit | **0.0914** | 1.2277 | 0.3701 | 0.4910 | 0.7742 | 0.8060 | 0.6167 | 0.6167 | -0.3620 |
| 128 | pearson_logit_cal_sameB | **0.0669** | 0.8785 | 0.3287 | 0.4155 | 0.7625 | 0.7942 | 0.6821 | 0.6821 | -0.0166 |

(UNT has two grades per answer, so the human majority and a random grade coincide in the accuracy columns whenever the two grades
agree.)

### S3 LoRA judges (Experiments 24, 25, 29), mean over 10 training draws

"labels" is the number of human ratings actually consumed. `ce_raw` and `pearson_raw` use 0.75 b_total; calibrated methods use
1.00 b_total.

| panel | b_total | method | labels | nRPS | CE (nats) | TVD | Brier | Spearman | Pearson | ind. acc. | top-1 | mean bias |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ChaosNLI, Qwen3-4B | 2048 | ce_raw | 1536 | 0.1490 | 0.8589 | 0.2194 | **0.5212** | 0.8057 | 0.8032 | 0.5934 | 0.7150 | -0.0246 |
| ChaosNLI, Qwen3-4B | 2048 | pearson_raw | 1536 | 0.1622 | 1.0028 | 0.2612 | **0.5735** | 0.8022 | 0.7968 | 0.5617 | 0.6555 | 0.0443 |
| ChaosNLI, Qwen3-4B | 2048 | ce_logit_cal | 2048 | 0.1475 | 0.8504 | 0.2121 | **0.5156** | 0.8073 | 0.8061 | 0.5967 | 0.7209 | 0.0097 |
| ChaosNLI, Qwen3-4B | 2048 | pearson_logit_cal | 2048 | 0.1504 | 0.8726 | 0.2303 | **0.5294** | 0.8018 | 0.7967 | 0.5824 | 0.6865 | 0.0100 |
| DICES, Qwen3-4B | 256 | ce_raw | 192 | **0.2171** | 0.8280 | 0.1791 | 0.4858 | 0.3518 | 0.3410 | 0.6548 | 0.8097 | -0.0362 |
| DICES, Qwen3-4B | 256 | pearson_raw | 192 | **0.3086** | 3.9042 | 0.3832 | 0.7613 | 0.4281 | 0.3799 | 0.5905 | 0.7258 | -0.3090 |
| DICES, Qwen3-4B | 256 | ce_logit_cal | 256 | **0.2148** | 0.8001 | 0.1649 | 0.4788 | 0.3818 | 0.3562 | 0.6615 | 0.8243 | -0.0740 |
| DICES, Qwen3-4B | 256 | pearson_logit_cal | 256 | **0.2163** | 0.8054 | 0.1700 | 0.4824 | 0.3597 | 0.3724 | 0.6618 | 0.8253 | -0.0777 |
| HelpSteer2, Qwen3-4B | 2048 | ce_raw | 1536 | **0.1521** | 1.3379 | 0.4589 | 0.6894 | 0.4424 | 0.5333 | 0.4418 | 0.4992 | -0.0349 |
| HelpSteer2, Qwen3-4B | 2048 | pearson_raw | 1536 | **0.1838** | 2.3435 | 0.5469 | 0.9322 | 0.4247 | 0.5210 | 0.3302 | 0.3392 | 0.1265 |
| HelpSteer2, Qwen3-4B | 2048 | ce_logit_cal | 2048 | **0.1520** | 1.3326 | 0.4556 | 0.6870 | 0.4421 | 0.5325 | 0.4427 | 0.5001 | -0.0462 |
| HelpSteer2, Qwen3-4B | 2048 | pearson_logit_cal | 2048 | **0.1531** | 1.3417 | 0.4602 | 0.6902 | 0.4293 | 0.5235 | 0.4410 | 0.4989 | -0.0515 |
| HelpSteer2, Qwen3-4B | 2048 | pearson_scalar_cal | 2048 | **0.1538** | 1.3457 | 0.4634 | 0.6919 | 0.4247 | 0.5172 | 0.4406 | 0.4993 | -0.0576 |
| HelpSteer2, Llama-3.1-8B | 2048 | ce_logit_cal | 2048 | **0.1601** | 1.3669 | 0.4684 | 0.7012 | 0.3327 | 0.4227 | 0.4307 | 0.4885 | -0.0282 |
| HelpSteer2, Llama-3.1-8B | 2048 | pearson_logit_cal | 2048 | **0.1590** | 1.3663 | 0.4700 | 0.7002 | 0.3403 | 0.4361 | 0.4325 | 0.4901 | -0.0310 |

### Pre-registered hypotheses and the sensitivity analysis

Pre-registered: Holm within families F1 to F5, 766 tests, 4,000 cluster-bootstrap draws. "Beats" means a positive difference,
Holm p < 0.05 and a 95% interval that excludes 0.

| hypothesis | settings | pre-registered: CE beats / comparator beats / outcome | NOT pre-registered, 40,000 draws: CE beats / comparator beats / outcome |
|---|---:|---|---|
| H78-1 raw CE vs raw Pearson (S2 B 16-256; S3 b_total >= 64) | 161 | 36 / 0 / fail (CE lower point score in 161) | 160 / 0 / pass |
| H78-2 CE vs Pearson-then-cal, split B (S2, B 8-32) | 75 | 0 / 0 / fail, inconclusive | 74 / 0 / pass |
| H78-2 CE vs Pearson-then-cal, same B (S2, B 8-32) | 75 | 0 / 0 / fail, inconclusive | 62 / 5 / pass |
| H78-3 CE vs Pearson-then-cal, B >= 64, K >= 3 | 108 | 2 / 0 / fail, inconclusive | 17 / 26 / fail, reversed |
| H78-3 alphaNLI control (K = 2) | 18 | 0 / 0 / met | 1 / 0 / met |
| H78-4 median abs. Spearman and top-1 difference where CE beats raw Pearson | 36 (pre-reg.) / 110 | Spearman 0.0130, top-1 0.0607 / fail | Spearman 0.0761, top-1 0.1015 / fail |
| **overall decision rule** | | **inconclusive at the pre-registered 4,000-draw resolution (rule output: does not support the equal-budget advantage over Pearson-then-calibrate)** | supports only the small-budget / single-stage claim |

The normal-approximation variant gives the same outcomes (counts in `results/summary_tables.md`).

CE-fit vs same-budget Pearson-then-calibrate, by dataset (40,000 draws, NOT pre-registered). "Mean delta" is the held-out primary
score of Pearson-then-calibrate minus that of the CE-fit judge; positive means CE is better.

| set | B 4-32: CE beats / P+cal beats / tie (mean delta) | B 64-256: CE beats / P+cal beats / tie (mean delta) |
|---|---|---|
| SNLI (Brier) | 20 / 0 / 0 (+0.0929) | 11 / 0 / 4 (+0.0126) |
| MNLI-m (Brier) | 19 / 0 / 1 (+0.0765) | 0 / 4 / 11 (-0.0060) |
| alphaNLI (Brier) | 18 / 0 / 2 (+0.0339) | 1 / 0 / 14 (-0.0005) |
| DICES-350 (nRPS) | 13 / 3 / 4 (+0.0186) | 2 / 10 / 3 (-0.0074) |
| DICES-990 (nRPS) | 17 / 2 / 1 (+0.0168) | 2 / 10 / 3 (-0.0039) |
| UNT, d = 2 (nRPS) | 5 / 0 / 15 (+0.0079) | 0 / 2 / 13 (-0.0055) |

Other comparisons:
- **S3 F3, E1** (`ce_logit_cal` vs `pearson_logit_cal`, both at 1.00 b_total): CE beats in 2 of 47 settings (ChaosNLI b_total 2,048,
  Qwen +0.0138 Brier and Llama +0.0091 Brier) and Pearson-then-calibrate in 0.
- **S3 F3, E2** (`ce_raw` at 0.75 b_total vs `pearson_logit_cal` at 1.00 b_total): 0 / 0 pre-registered. In the sensitivity
  analysis, Pearson-then-calibrate beats CE once (ChaosNLI, Llama, b_total 64, -0.0735 Brier).
- **S3 F5** (`ce_raw` vs `pearson_raw`, equal ratings): CE beats in 40 of 47 settings (pre-registered), Pearson in 0.
- **E2 at equal actual ratings** (log-linear interpolation, secondary): see `results/e2_interpolation.csv`.

## How the judges were chosen (optimizer, start, budget)

- **S1/S2.** Exhaustive search over the 27 temperature/shift/curvature transforms of Experiments 26 and 28 (ties go to the transform
  closest to identity), on B human ratings drawn by the Experiment 26 and 28 seeds. The Pearson-then-calibrate map is convex
  (ridge-regularized softmax cross-entropy) and solved by L-BFGS-B. None of the 507,000 same-B fits or the split-B fits failed to
  converge (gradient infinity-norm < 1e-6; `results/run_summary.json`).
- **S3.** The LoRA judges come from Experiment 29's (and 24's and 25's) AdamW training over a learning-rate grid, starting from the
  pretrained instruct models. Checkpoints were selected on validation RPS (not Brier or CE: see the caveats). They are not
  guaranteed optima; the results reflect that optimizer, start and budget. Calibrators are Experiment 29's, fitted by CE on the cal
  pool with 4-fold CV over lambda in {0.05, 0.2, 1, 5}; all 3,780 final fits converged.

## Traceability (every number above comes from these scripts and files)

| step | script | output |
|---|---|---|
| fetch public files, rebuild the label tables, verify every SHA-256 pin | `scripts/fetch_and_verify_inputs.py` | `results/input_sha256.json`, `_build/` (gitignored) |
| functional-equivalence gate for the rebuilt Exp 29 bundle | `scripts/check_exp29_bundle_equivalence.py` | `results/exp29_bundle_equivalence.json` |
| main analysis (run twice) | `scripts/run_exp78.py` (+ `scripts/lib78.py`) | `results/scores_s1.csv`, `scores_s2.csv`, `scores_s3.csv`, `tests.csv`, `tests_s2_rater_resampling.csv`, `e2_interpolation.csv`, `draw_counts.csv`, `parity_prior_experiments.csv`, `hypotheses.json`, `hypotheses_sensitivity_not_preregistered.json`, `run_summary.json` |
| byte-identity of the two runs | `scripts/compare_reruns.py` | `results/rerun_check.json` (11 of 11 files identical) |
| parity with the committed Exp 26 / 28 numbers | `scripts/check_parity.py` | `results/parity_check.json` |
| tables quoted here | `scripts/make_tables.py` | `results/summary_tables.md` |
| figures | `scripts/make_figures.py` | `figures/fig1`-`fig4` |
| tests | `tests/test_exp78.py` | `results/pytest_output.txt` (36 passed) |

Reproduce from the repository root:

```bash
unset OPENAI_API_KEY ANTHROPIC_API_KEY GEMINI_API_KEY XAI_API_KEY; export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1
E=experiments/78_matched_rule_equal_budget_rescore_exps26_28_29_start_01Dec2026
python $E/scripts/fetch_and_verify_inputs.py      # exits 1: the Exp 29 bundle byte pin is not reproduced on this host (see caveats)
python $E/scripts/check_exp29_bundle_equivalence.py
python $E/scripts/run_exp78.py --workers 48        # about 10 minutes on skampere2
python $E/scripts/run_exp78.py --workers 48 --out $E/_build/rerun && python $E/scripts/compare_reruns.py
python $E/scripts/check_parity.py && python $E/scripts/make_tables.py && python $E/scripts/make_figures.py
python -m pytest -q $E/tests
```

Draw counts (read from the `.npz` key names; full list in `results/draw_counts.csv` and `results/summary_tables.md`): every archive
and budget holds 10 draws and all 10 were scored. In S1 and S2, every setting used 200 training draws per fold (10 folds in S1, 5 in
S2).

Pearson fallbacks and undefined correlations are counted, not dropped:
- `pearson_select_fallback_draws` (all 27 Pearson values undefined, so the identity transform was used) and
  `splitB_select_fallback_draws` are mostly at B = 4 to 8. For example, SNLI with Claude Opus 5.5 at B = 4 has 58 of 1,000
  fold-draws with a fallback, and 354 of 1,000 for split B.
- `splitB_n_lt_4_draws` marks the d = 2 (S1) and d = 5 (S2) budgets with fewer than 4 tasks, where split B equals same B.
- `spearman_undefined_draws` and `pearson_undefined_draws` count constant held-out forecasts.

All four counts are columns of `results/scores_s*.csv`.

## Caveats and prior-exposure limits

- **Prior exposure.** All six rating sets (UNT homework, ChaosNLI SNLI / MNLI-m / alphaNLI, DICES-350 / 990, HelpSteer2) and all
  judge outputs were analysed in Experiments 21 to 77. This is a retrospective re-score of frozen predictions with no unseen
  prospective ratings, and the protocol author had seen aggregate results of Experiments 21 to 75 (PROTOCOL.md Section 2).
- **Pre-registration design flaw (decisive for the official verdict).** F1 (350 tests) and F4 (205 tests) cannot reach Holm
  p < 0.05 with 4,000 draws. The pre-registered verdict is reported verbatim. The 40,000-draw and normal-approximation analyses were
  added after seeing the results. They are labelled NOT pre-registered and decide nothing officially.
- **Deviation: Exp 29 bundle byte pin.** The rebuilt `exp29_bundle.json` hashes to `a3cd06c1...`, not the pinned `301869bb...`, under
  numpy 1.26.4, 2.2.6 and 2.5.5. `scripts/fetch_and_verify_inputs.py` therefore exits 1, as the protocol requires. The rebuilt
  manifest differs from the committed one only in a last-bit float (`hs2.test_median_variance`), and the integer and string content
  is identical across numpy versions.
  S3 ran only behind a functional-equivalence gate: Experiment 29's own scoring code on the rebuilt bundle reproduces all 6,552
  raw-method values of its committed `scores.csv` within 4.4e-16, and all 3,900 calibrated-method proper-score values within 1.5e-7.
  The only larger differences are in columns Experiment 78 does not use: correlation and mode diagnostics of near-constant
  calibrated forecasts, and the `is_high_dis` strata. All other 22 input pins and the Exp 21/26, Exp 28 and Exp 25 rebuilds verified
  byte for byte. The UNT archive came from the Internet Archive copy of the pinned URL (the UMich server timed out), with the pinned
  SHA-256.
- **Host.** PROTOCOL.md names `skampere1`; this run used `skampere2` CPU, as the dispatch note instructed.
- **Parity.** The re-implementation matches Experiment 26 to within 5e-10, and Experiment 28 within its 6-decimal rounding, except
  `pearson_4bin_cal`, which differs by up to 5.3e-5. Experiment 28's own code reproduces that gap on this host
  (`results/parity_check.json`).
- **Scoring conventions.** Every forecast is floored, `q <- (1 - K*1e-6) q + 1e-6`, immediately before scoring (never clipped), and
  Brier is the multiclass score in [0, 2]. LoRA float32 predictions were cast to float64 and renormalized. Experiment 29's calibrator
  feature `log(clip(q, 1e-5))` was kept as part of its calibrator, not as a scoring rule.
- **S3 checkpoint selection used validation RPS** (Experiment 29), including on unordered ChaosNLI. Fresh Brier/CE-selected runs are
  planned in Experiment 80.
- **Equal labels in S3.** E1 matches total ratings exactly. E2 gives CE 25% fewer ratings by design, and its equal-actual-label
  interpolation is secondary.
- **Rater sampling.** The S2 intervals resample prompt groups; the secondary two-stage bootstrap, which also
  resamples human ratings, widens them by a median of 3 to 4% and leaves every interval-sign count unchanged
  (`results/summary_tables.md`).
- **Not machine-checked here.** No new theorem is claimed. Strict propriety of Brier, RPS and CE, and per-sample unbiasedness, are
  cited from the Lean files listed in PROTOCOL.md Section 8; their status labels are unchanged by this experiment.
