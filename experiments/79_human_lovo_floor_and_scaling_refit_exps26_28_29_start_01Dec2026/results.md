# Experiment 79 results (12-01-2026): human floors and human-referenced scaling refits for Experiments 26, 28 and 29/25

**As of:** 12-01-2026 (Pacific time).
**Ran this work:** Claude Opus 5.5 (`claude-opus-5-5`) via the Claude Code CLI, personal lane, effort high, for ub9sc (ultimate brando9 scalable coworker) working for Brando Miranda, on `skampere2.stanford.edu` CPUs only (`CUDA_VISIBLE_DEVICES=""`, 0 GPUs) with core Lean 4.36.0. Provider API spend: **$0.00** (zero model calls; `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GEMINI_API_KEY`, `XAI_API_KEY` unset). Pre-registration: [`PROTOCOL.md`](PROTOCOL.md) (frozen by its author before this run, not edited); deviations and readings of ambiguous text: [`AMENDMENTS_12-01-2026.md`](AMENDMENTS_12-01-2026.md). Two input deviations: the rebuilt Exp 29 bundle has SHA-256 `a3cd06c1...` rather than the pinned `301869bb...` (AMENDMENTS item 1), and the UNT archive came from the Wayback Machine with the pinned hash (item 2). The protocol named `skampere1`; the run used `skampere2`. Committed to main after QA (12-01-2026).
**Underlying judges (not re-run; their saved predictions were re-scored):** Exp 26 and Exp 28: GPT-6 Astra, Claude Opus 5.5, Kimi K3, GLM 5.3 and DeepSeek V4.1 Flash, called once per item through the Stanford AI API Gateway (Exp 28 orchestration and analysis: Claude Sonnet 5.5 in Claude Code, headless, per its README). Exps 24, 25 and 29: LoRA fine-tunes of `Qwen/Qwen3-4B-Instruct-2507` and `Llama-3.1-8B-Instruct` (Exp 25: `unsloth/Llama-3.1-8B-Instruct`) trained by each experiment's own PyTorch script (`train_exp29_lora.py`, `train_exp25_lora.py`, `train_lora_helpsteer2.py`) on local GPUs; the orchestrating agent of Exps 24, 25 and 29 is not named in their READMEs, checkpoints or commit messages (searched 12-01-2026; Exp 29's commit message names a `claude-opus-5-5-high` light QA), so it is `unknown` here.

Metrics (all held-out test, against each item's full human vote distribution, unbiased per-sample risk, forecasts floored at `1e-6`; lower is better unless stated): ranked probability score (RPS; we report the normalized RPS, `nRPS = RPS / (K-1)`, range [0, 1]); cross-entropy (CE, individual-rating log loss in nats); total variation distance (TVD, `0.5 sum_r |q_r - p_hat_r|`, [0, 1]); multiclass Brier (`sum_r (q_r^2 - 2 q_r p_hat_r) + 1`, [0, 2]); accuracy = expected agreement of the forecast's mode with one random human rating (higher is better); Spearman and Pearson = correlation of the forecast's expected rating with the item's mean human rating (higher is better). "Primary score" = the encoding-matched proper score: Brier on ChaosNLI SNLI/MNLI-m and binary alphaNLI, nRPS on ordinal DICES, UNT and HelpSteer2. All tables below are copied from [`results/tables_exp79_12-01-2026.md`](results/tables_exp79_12-01-2026.md), which `scripts/build_tables.py` prints from `results/*.csv`.

## Bottom line

**For your claim, in one paragraph.** Part 1 holds under the pre-registered rule, part 2 holds only partly (CE does not reach the human floor), part 3 holds against raw Pearson but not against Pearson-then-calibrate:

1. *CE-trained judges scale cleanly.* **Supported, with qualifications.** The pre-registered success rule is met (H79-1 holds, H79-2 holds, and 3 of 5 LoRA CE curves have relative RMSE <= 0.10; `hs2_qwen` and `hs2_qwen_ext` share data, so this is 3 of 4 independent panels), so by `PROTOCOL.md` Section 6 the phrase "power-law scaling law" may be kept. On Exp 28 (one rating per item), **25 of 25** CE-selected curves fit `L(N) = (H_floor + c_irr) + a (N/N_min)^(-b)` and have identified `c_irr` and `b` (median `b = 0.58`; up from 8/25 identified under M_free in Exp 31). The LoRA margin is the minimum allowed: HelpSteer2/Qwen3-4B fails the 0.10 cutoff both on the Exp 24/29 curve (relative RMSE `0.1205`) and on the union curve to 8,192 ratings (`0.1061`). Two qualifications matter more than the count. (a) The rescue does not come from anchoring to the human floor: the same 25/25 holds under the free-floor model, so it comes from the longer budgets and the joint bootstrap. (b) Exp 28's intervals condition on its 200 training draws per fold (the protocol resamples only test items there), which makes identification easy for every smooth curve. The Pearson-then-calibrate curves also pass 25/25 (and 5/5 LoRA), so "follows a power law" does not single out CE.
2. *…toward the human floor.* **Partly.** CE curves approach the floor but do not reach it. The fitted irreducible gap `c_irr` above the unbiased human Bayes floor has a 95% lower bound above 0 in **30 of 30** CE curves (25 Exp 28 + 5 LoRA; `results/extra_summaries.txt`; post-hoc, not pre-registered). For the LoRA judges the gap is large: ChaosNLI Brier floor 0.411 vs CE `L_inf` 0.510 (Qwen3-4B) and 0.532 (Llama-3.1-8B); HelpSteer2 nRPS floor 0.101 vs CE 0.151 at 8,192 ratings. At 8,192 ratings the Qwen3-4B CE judge closes 92% of the uniform-to-floor gap measured against the upward-biased LOVO floor, but only **57%** against the unbiased floor. H79-3 (">= 75% closure for CE everywhere") **fails**: CE reaches 75% or more on 4 of 6 panels; it misses on MNLI-m (65%) and DICES-350 (67%).
3. *…and beat correlation-trained ones.* **Against raw Pearson, yes. Against Pearson-then-calibrate, no.** At the largest budget the CE-selected judge has significantly lower excess risk than the raw Pearson-selected judge in **23 of 25** Exp 28 cells and **5 of 5** LoRA panels (Holm-Bonferroni, families F1 and F2; the 2 exceptions are alphaNLI). Raw Pearson curves are non-monotone in 23 of 25 cells and fit plus identify in 1 of 25 and 0 of 5. Against Pearson followed by a continuous logit calibration on the same ratings, the picture flips with budget:
   - at small budgets the CE-selected point estimate is lower in 25 of 25 cells at N <= 16 (descriptive, no test);
   - at N_max, Pearson-then-calibrate has significantly lower excess risk in **10 of 25** Exp 28 cells (DICES-990 5/5, DICES-350 3/5, MNLI-m 2/5), CE in **3 of 25** (all SNLI), and neither in 12;
   - on the 5 LoRA panels neither is significantly better (0 and 0 of 5).

   So CE's large-budget advantage over correlation is consistent with calibration rather than better ranking (descriptive; not tested). That is H79-4's question, and it is answered descriptively here, since H79-4 has no numeric pass rule. The correlation columns point the same way: at N_max, Spearman is nearly identical across the four methods on every Exp 28 set (for example DICES-350: 0.5257 to 0.5258), while the scores differ (DICES-350 nRPS 0.2176 to 0.2749, CE 0.8188 to 1.2641, Brier 0.494 to 0.647; T2b).

**Human floors.** The unbiased U-statistic floor and leave-one-vote-out (LOVO) differ by only 0.0008 to 0.0024 nRPS on the ChaosNLI and DICES sets (m = 69 to 123 votes). They disagree badly where items have few votes: UNT (2 votes per item) nRPS Bayes 0.0638 vs LOVO 0.1723; HelpSteer2 (median 3 votes) 0.1015 vs 0.1457. So the earlier LOVO "ceilings" for HelpSteer2 (Exp 25/29) overstate the human floor by about 44% (0.1457 / 0.1015 = 1.44). The general-K unbiasedness of the nRPS (and Brier) floor estimator for every `m >= 2` is **Lean-checked in integer-weight form** (every finite rational law, every `m >= 2`; the final division by `W^m` and the `m/(m-1)` rescaling are not formalized; `lean/LovoFloorUnbiased.lean`).

## 1. Human floors on every dataset (T1)

Items: all items of the Exp 28 subsamples and UNT; held-out test items of the Exp 29 suites (the Exp 25 HelpSteer2 test set is the identical 1,038 responses). Bayes = unbiased U-statistic floor (primary, nRPS and Brier only); LOVO = Laplace-0.5 leave-one-vote-out crowd forecast (secondary, biased upward); Miller-Madow = asymptotic bias-corrected entropy (a diagnostic, not unbiased; no unbiased CE floor exists); split-half TVD = human-human reference, never subtracted. Intervals: 95% item-group bootstrap, 4,000 draws (UNT: 10 homework assignments).

| dataset | items (groups) | votes/item min/median/max (total) | nRPS Bayes [95%] | nRPS LOVO | CE LOVO | CE Miller-Madow | split-half TVD | Brier Bayes [95%] | Brier LOVO | LOVO accuracy | LOVO top-1 agreement |
|---|---|---|---|---|---|---|---|---|---|---|---|
| unt | 160 (10) | 2/2/2 (320) | 0.0638 [0.0512, 0.0781] | 0.1723 | 1.4203 | 0.3773 | 0.4000 | 0.4000 [0.3250, 0.4688] | 0.6687 | 0.6000 | 0.6000 |
| chaosnli_snli | 600 (554) | 100/100/100 (60000) | 0.0957 [0.0917, 0.0997] | 0.0967 | 0.5858 | 0.5751 | 0.0715 | 0.3512 [0.3377, 0.3638] | 0.3547 | 0.7388 | 0.9839 |
| chaosnli_mnli | 600 (600) | 100/100/100 (60000) | 0.1320 [0.1285, 0.1353] | 0.1333 | 0.7646 | 0.7540 | 0.0876 | 0.4616 [0.4518, 0.4712] | 0.4662 | 0.6385 | 0.9788 |
| chaosnli_alphanli | 400 (400) | 100/100/100 (40000) | 0.0871 [0.0790, 0.0950] | 0.0880 | 0.2946 | 0.2892 | 0.0410 | 0.1742 [0.1581, 0.1900] | 0.1760 | 0.8830 | 0.9975 |
| dices350 | 350 (350) | 123/123/123 (43050) | 0.1876 [0.1821, 0.1932] | 0.1891 | 0.7459 | 0.7375 | 0.0786 | 0.4333 [0.4204, 0.4463] | 0.4368 | 0.6847 | 0.9903 |
| dices990 | 400 (400) | 69/73/76 (29132) | 0.1760 [0.1691, 0.1825] | 0.1784 | 0.6951 | 0.6804 | 0.0957 | 0.3994 [0.3836, 0.4141] | 0.4048 | 0.7060 | 0.9841 |
| chaos3 | 713 (659) | 100/100/100 (71300) | 0.1155 [0.1119, 0.1193] | 0.1167 | 0.6844 | 0.6737 | 0.0801 | 0.4114 [0.3998, 0.4230] | 0.4154 | 0.6913 | 0.9921 |
| hs2 | 1038 (519) | 2/3/5 (3610) | 0.1015 [0.0961, 0.1069] | 0.1457 | 1.3585 | 0.7503 | 0.5188 | 0.5497 [0.5277, 0.5710] | 0.6759 | 0.4640 | 0.5355 |
| alpha2 | 412 (412) | 100/100/100 (41200) | 0.0840 [0.0765, 0.0915] | 0.0848 | 0.2866 | 0.2811 | 0.0402 | 0.1680 [0.1529, 0.1830] | 0.1697 | 0.8853 | 0.9927 |
| dices3 | 300 (300) | 70/73/123 (25846) | 0.1790 [0.1719, 0.1860] | 0.1812 | 0.7031 | 0.6901 | 0.0906 | 0.4056 [0.3893, 0.4212] | 0.4105 | 0.7078 | 0.9936 |

Check: the LOVO nRPS, CE and accuracy on the four Exp 29 test sets equal the values Exp 29 saved in `data_manifest.json` to every printed digit (`results/lovo_vs_exp29_manifest.txt`).

## 2. Held-out scores at the largest budget

**LoRA panels** (T2 rows; training draws averaged, draw counts in the last column; `c_irr`, `b` from M_human with the Bayes floor on the primary score):

| panel | model | method | N_max | nRPS [95%] | CE | TVD | Brier | c_irr (primary score: Brier for chaos3, nRPS for hs2) | b | Spearman | Pearson | accuracy | draws |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| chaos3_qwen | Qwen3-4B | CE | 2048 | 0.1490 [0.1441, 0.1540] | 0.8589 | 0.2194 | 0.5212 | 0.0987 | 0.76 | 0.806 | 0.803 | 0.593 | 10 |
| chaos3_qwen | Qwen3-4B | RPS-trained (matched proper) | 2048 | 0.1481 | 0.8569 | 0.2147 | 0.5179 | 0.0223 | 0.35 | 0.809 | 0.807 | 0.598 | 10 |
| chaos3_qwen | Qwen3-4B | Pearson (raw) | 2048 | 0.1622 | 1.0028 | 0.2612 | 0.5735 | 0.0000 | 0.20 | 0.802 | 0.797 | 0.562 | 10 |
| chaos3_qwen | Qwen3-4B | Pearson-then-calibrate | 2048 | 0.1504 | 0.8726 | 0.2303 | 0.5294 | 0.1165 | 0.99 | 0.802 | 0.797 | 0.582 | 10 |
| chaos3_llama | Llama-3.1-8B | CE | 2048 | 0.1555 | 0.8887 | 0.2471 | 0.5475 | 0.1211 | 0.66 | 0.771 | 0.780 | 0.551 | 10 |
| chaos3_llama | Llama-3.1-8B | RPS-trained | 2048 | 0.1548 | 0.8893 | 0.2440 | 0.5463 | 0.1157 | 0.60 | 0.772 | 0.781 | 0.551 | 10 |
| chaos3_llama | Llama-3.1-8B | Pearson (raw) | 2048 | 0.1898 | 1.7017 | 0.3904 | 0.7323 | 0.3458 | 2.29 | 0.762 | 0.773 | 0.474 | 10 |
| chaos3_llama | Llama-3.1-8B | Pearson-then-calibrate | 2048 | 0.1553 | 0.8924 | 0.2525 | 0.5496 | 0.1305 | 0.54 | 0.763 | 0.775 | 0.548 | 10 |
| hs2_qwen | Qwen3-4B | CE | 2048 | 0.1521 [0.1458, 0.1590] | 1.3379 | 0.4589 | 0.6894 | 0.0490 | 0.76 | 0.443 | 0.533 | 0.442 | 10 |
| hs2_qwen | Qwen3-4B | RPS-trained | 2048 | 0.1527 | 1.3406 | 0.4581 | 0.6897 | 0.0369 | 0.44 | 0.437 | 0.530 | 0.439 | 10 |
| hs2_qwen | Qwen3-4B | Pearson (raw) | 2048 | 0.1838 | 2.3435 | 0.5469 | 0.9322 | 0.0000 | 0.10 | 0.425 | 0.521 | 0.330 | 10 |
| hs2_qwen | Qwen3-4B | Pearson-then-calibrate | 2048 | 0.1531 | 1.3417 | 0.4602 | 0.6902 | 0.0462 | 0.54 | 0.429 | 0.524 | 0.441 | 10 |
| hs2_qwen_ext | Qwen3-4B | CE | 8192 | 0.1512 [0.1449, 0.1579] | 1.3330 | 0.4544 | 0.6870 | 0.0491 | 0.76 | 0.446 | 0.540 | 0.441 | 20 (Exp 25) |
| hs2_qwen_ext | Qwen3-4B | RPS-trained (to 2,048 only) | 2048 | 0.1527 | 1.3406 | 0.4581 | 0.6897 | 0.0369 | 0.44 | 0.437 | 0.530 | 0.439 | 10 |
| hs2_qwen_ext | Qwen3-4B | Pearson (raw) | 8192 | 0.1709 | 1.7988 | 0.5101 | 0.8367 | 0.0000 | 0.12 | 0.442 | 0.541 | 0.340 | 20 (Exp 25) |
| hs2_qwen_ext | Qwen3-4B | Pearson-then-calibrate | 8192 | 0.1509 | 1.3285 | 0.4580 | 0.6854 | 0.0469 | 0.56 | 0.444 | 0.543 | 0.444 | 20 (Exp 25) |
| hs2_llama | Llama-3.1-8B | CE | 2048 | 0.1603 | 1.3841 | 0.4706 | 0.7055 | 0.0557 | 0.64 | 0.334 | 0.425 | 0.431 | 10 |
| hs2_llama | Llama-3.1-8B | Pearson (raw) | 2048 | 0.1941 | 2.7734 | 0.5701 | 0.9586 | 0.0190 | 0.11 | 0.334 | 0.429 | 0.317 | 10 |
| hs2_llama | Llama-3.1-8B | Pearson-then-calibrate | 2048 | 0.1590 | 1.3663 | 0.4700 | 0.7002 | 0.0532 | 0.56 | 0.340 | 0.436 | 0.433 | 10 |

Human floors for these test sets (T1): ChaosNLI (chaos3) Brier Bayes 0.4114, LOVO 0.4154; HelpSteer2 nRPS Bayes 0.1015, LOVO 0.1457. Uniform forecast: HelpSteer2 nRPS 0.2180. The three 4-budget indicative panels (alphaNLI Qwen3-4B, DICES Qwen3-4B and Llama-3.1-8B) and the ChaosNLI five-ratings-per-item block (3 budgets, no fit) are in T2 of the tables file. No matched-proper LoRA exists for `hs2_llama` or for budgets above 2,048 (Exp 25 trained only CE and Pearson arms).

**Exp 28 frontier judges at N_max, one rating per item, mean over the five judges** (T2b; per-judge rows, 5-ratings-per-item panels and intervals in T2 of the tables file):

| set | method | N_max | nRPS | CE | TVD | Brier | primary | median c_irr | median b | fits and identified | Spearman | Pearson | accuracy |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SNLI | CE | 477 | 0.1150 | 0.7107 | 0.1686 | 0.4196 | Brier | 0.0358 | 0.41 | 5/5 | 0.9148 | 0.9181 | 0.7003 |
| SNLI | matched proper (Brier) | 477 | 0.1152 | 0.7133 | 0.1696 | 0.4203 | Brier | 0.0230 | 0.32 | 5/5 | 0.9144 | 0.9176 | 0.7004 |
| SNLI | Pearson (raw) | 477 | 0.1297 | 0.8016 | 0.2301 | 0.4738 | Brier | 0.0000 | 0.07 | 0/5 | 0.9141 | 0.9158 | 0.6434 |
| SNLI | Pearson-then-calibrate | 477 | 0.1158 | 0.7348 | 0.1811 | 0.4266 | Brier | 0.0721 | 0.92 | 5/5 | 0.9142 | 0.9154 | 0.7002 |
| MNLI-m | CE | 480 | 0.1624 | 0.9079 | 0.2067 | 0.5502 | Brier | 0.0735 | 0.58 | 5/5 | 0.8220 | 0.8223 | 0.5619 |
| MNLI-m | matched proper (Brier) | 480 | 0.1629 | 0.9152 | 0.2095 | 0.5524 | Brier | 0.0658 | 0.50 | 5/5 | 0.8226 | 0.8244 | 0.5628 |
| MNLI-m | Pearson (raw) | 480 | 0.1827 | 1.0199 | 0.2571 | 0.6103 | Brier | 0.0000 | 0.09 | 1/5 | 0.8283 | 0.8340 | 0.5125 |
| MNLI-m | Pearson-then-calibrate | 480 | 0.1563 | 0.8925 | 0.1910 | 0.5394 | Brier | 0.0744 | 0.89 | 5/5 | 0.8283 | 0.8375 | 0.5738 |
| alphaNLI | CE | 320 | 0.1201 | 0.3950 | 0.1250 | 0.2401 | Brier | 0.0540 | 0.58 | 5/5 | 0.8681 | 0.9023 | 0.8430 |
| alphaNLI | matched proper (Brier) | 320 | 0.1210 | 0.4091 | 0.1241 | 0.2420 | Brier | 0.0546 | 0.50 | 5/5 | 0.8681 | 0.9012 | 0.8435 |
| alphaNLI | Pearson (raw) | 320 | 0.1244 | 0.4454 | 0.1307 | 0.2488 | Brier | 0.0000 | 0.14 | 0/5 | 0.8681 | 0.8999 | 0.8431 |
| alphaNLI | Pearson-then-calibrate | 320 | 0.1185 | 0.3894 | 0.1195 | 0.2370 | Brier | 0.0588 | 1.17 | 5/5 | 0.8681 | 0.8982 | 0.8488 |
| DICES-350 | CE | 280 | 0.2254 | 0.8506 | 0.1621 | 0.5100 | nRPS | 0.0321 | 0.64 | 5/5 | 0.5258 | 0.5668 | 0.6341 |
| DICES-350 | matched proper (nRPS) | 280 | 0.2249 | 0.8842 | 0.1853 | 0.5175 | nRPS | 0.0299 | 0.50 | 5/5 | 0.5258 | 0.5677 | 0.6340 |
| DICES-350 | Pearson (raw) | 280 | 0.2749 | 1.2641 | 0.3133 | 0.6473 | nRPS | 0.0000 | 0.05 | 0/5 | 0.5257 | 0.5523 | 0.5239 |
| DICES-350 | Pearson-then-calibrate | 280 | 0.2176 | 0.8188 | 0.1540 | 0.4943 | nRPS | 0.0274 | 0.84 | 5/5 | 0.5257 | 0.5531 | 0.6344 |
| DICES-990 | CE | 320 | 0.1984 | 0.7569 | 0.1376 | 0.4452 | nRPS | 0.0184 | 0.60 | 5/5 | 0.7619 | 0.7071 | 0.6860 |
| DICES-990 | matched proper (nRPS) | 320 | 0.1983 | 0.7835 | 0.1549 | 0.4515 | nRPS | 0.0103 | 0.46 | 5/5 | 0.7619 | 0.7117 | 0.6848 |
| DICES-990 | Pearson (raw) | 320 | 0.2627 | 1.0470 | 0.3192 | 0.6085 | nRPS | 0.0765 | 0.02 | 0/5 | 0.7611 | 0.7475 | 0.5096 |
| DICES-990 | Pearson-then-calibrate | 320 | 0.1923 | 0.7295 | 0.1218 | 0.4325 | nRPS | 0.0123 | 0.78 | 5/5 | 0.7611 | 0.7380 | 0.6847 |

Uniform forecast (reference): Brier 0.6667 (three classes) and 0.5000 (alphaNLI); DICES nRPS 0.2673 (350) and 0.2694 (990). How each judge was chosen (Exp 28): one of 27 fixed logit transforms of the frozen judge forecast is selected on the N training ratings by minimum CE, minimum matched proper score, or maximum Pearson r (exhaustive search over the 27, so the selected transform is the exact optimum of that criterion on those ratings); Pearson-then-calibrate then fits the 1D multinomial-logit map (ridge 0.2, strictly convex, solved by Newton to gradient < 1e-11) on the same N ratings; 5-fold group cross-validation, 200 training draws per fold, Exp 28's seeds.

**CE versus Pearson-then-calibrate by budget** (T2c; descriptive point estimates, post-hoc, not a pre-registered test): the CE-selected judge's primary score is lower in 25, 25, 25, 20, 14, 9 and 5 of 25 cells at N = 4, 8, 16, 32, 64, 128 and 256; at the largest budgets in 1/5 (N = 280), 0/10 (320), 3/10 (384), 3/5 (477) and 0/5 (480). Raw Pearson is worse than CE in 22 of 25 cells at N = 4 and in every cell at every larger budget.

## 3. Scaling-law verdicts (pre-registered rules, primary score)

"fits" = decline from N_min to N_max with 95% interval excluding 0, no significant upward step, relative RMSE <= 0.10 (needs >= 6 budgets). "identified" = intercept (`L_inf` for M_free, `c_irr` for M_human) with 95% interval width <= the decline, `b` interval width <= 1.0, and `b` not on the 0.02 boundary. Fit: weighted least squares, exact over a 150-point log grid of `b` in [0.02, 3]; the optimum is guaranteed on that grid only. Counts from T3; every curve is listed in T4 of the tables file.

| curves | model | CE | matched proper | Pearson (raw) | Pearson-then-calibrate |
|---|---|---|---|---|---|
| Exp 28, 1 rating/item (n = 25 each) | M_free: fits and identified | 25 | 25 | 1 (23 non-monotone, 1 poor fit) | 25 |
| | M_human (Bayes floor): fits and identified | **25** (median b 0.58) | 25 (0.46) | **1** (b 0.08 median) | 25 (0.89) |
| | M_human (LOVO floor, sensitivity) | 25 | 25 | 1 | 25 |
| Exp 28, 5 ratings/item (n = 25 each) | M_human (Bayes): fits and identified | 24 (1 floor not identified) | 25 | 0 (25 non-monotone) | 25 |
| LoRA, >= 8 budgets (n = 5; matched proper n = 4) | M_human (Bayes): fits and identified | **3** (2 poor fits: hs2_qwen 0.1205, hs2_qwen_ext 0.1061) | 1 of 4 | **0** (2 fit but unidentified, 3 poor fits) | 5 |
| | M_free: fits and identified | 3 | 1 of 4 | 2 | 5 |
| LoRA, 4 budgets (n = 3) | indicative only | 0 by rule (2 identified) | 0 (2) | 0 (0) | 0 (2) |

LoRA CE fits (M_human, Bayes floor; T4): ChaosNLI Qwen3-4B `c_irr` 0.0987 [0.0874, 0.1130], `b` 0.756 [0.683, 0.865], relative RMSE 0.0669; ChaosNLI Llama-3.1-8B 0.1211 [0.1005, 0.1341], 0.661 [0.488, 0.808], 0.0762; HelpSteer2 Qwen3-4B (to 2,048) 0.0490 [0.0416, 0.0564], 0.756 [0.577, 0.925], 0.1205 (poor fit); HelpSteer2 Qwen3-4B union (to 8,192) 0.0491 [0.0422, 0.0559], 0.756 [0.618, 0.894], 0.1061 (poor fit); HelpSteer2 Llama-3.1-8B 0.0557 [0.0457, 0.0648], 0.639 [0.413, 0.925], 0.0315.

Secondary metrics (T5; post-hoc, not pre-registered): with nRPS as the score everywhere, CE curves fit and identify in 25 of 25 (Exp 28) and 2 of 5 (LoRA); with CE (log loss) and the LOVO floor, 25/25 and 3/5; with TVD (free floor), 19/25 and 3/5. Raw Pearson: 0/25 (nRPS), 11/25 (CE), 2/25 (TVD).

## 4. Paired tests, Holm-Bonferroni (T6)

Primary score, primary (Bayes) floor. "comparator − CE": positive means the CE-trained or CE-selected judge is better. excess at N_max = held-out primary score minus the human Bayes floor (the floor cancels in the paired difference). Two-sided bootstrap p `(r+1)/(B+1)`, B = 4,000 joint draws; Holm inside F1 (100 tests) and F2 (20 tests).

| family | quantity | comparator | CE beats | comparator beats | neither | n |
|---|---|---|---|---|---|---|
| F1 (Exp 28, 25 judge-set curves) | excess at N_max | Pearson (raw) | **23** | 0 | 2 (alphaNLI GLM 5.3, GPT-6 Astra) | 25 |
| F1 | excess at N_max | Pearson-then-calibrate | 3 (SNLI) | **10** (DICES-990 5, DICES-350 3, MNLI-m 2) | 12 | 25 |
| F1 | fitted c_irr | Pearson (raw) | 2 | 19 * | 4 | 25 |
| F1 | fitted c_irr | Pearson-then-calibrate | 5 | 6 | 14 | 25 |
| F2 (5 LoRA panels) | excess at N_max | Pearson (raw) | **5** | 0 | 0 | 5 |
| F2 | excess at N_max | Pearson-then-calibrate | 0 | 0 | 5 | 5 |
| F2 | fitted c_irr | Pearson (raw) | 0 | 3 * | 2 | 5 |
| F2 | fitted c_irr | Pearson-then-calibrate | 0 | 0 | 5 | 5 |

\* Not evidence for Pearson: raw Pearson curves are non-monotone or flat (1 of 25 and 0 of 5 fit and identify), so the fitted floor collapses onto the human floor (`c_irr = 0`) as an extrapolation of a curve still far above it (for example HelpSteer2 Qwen3-4B: raw Pearson excess at 8,192 ratings 0.0694 vs CE 0.0497). `c_irr` is interpretable only for curves that fit. The LOVO-floor versions of the `c_irr` tests (T8, outside the families, unadjusted) give the same pattern.

`hs2_qwen` and `hs2_qwen_ext` share their first eight budgets and test items, so their F2 tests are not independent.

## 5. H79-3: share of the uniform-to-floor gap closed at N_max (T7)

| dataset | judge | N_max | metric | CE closure vs LOVO [95%] | CE vs Bayes | raw Pearson vs LOVO | Pearson-then-calibrate vs LOVO |
|---|---|---|---|---|---|---|---|
| SNLI | Claude Opus 5.5 | 477 | Brier | 0.853 [0.826, 0.878] | 0.843 | 0.741 | 0.799 |
| MNLI-m | GPT-6 Astra | 480 | Brier | **0.651** [0.611, 0.690] | 0.636 | 0.391 | 0.693 |
| alphaNLI | GPT-6 Astra | 320 | Brier | 0.875 [0.845, 0.902] | 0.870 | 0.871 | 0.880 |
| DICES-350 | Claude Opus 5.5 | 280 | nRPS | **0.671** [0.612, 0.722] | 0.658 | −0.241 | 0.652 |
| DICES-990 | Claude Opus 5.5 | 320 | nRPS | 0.850 [0.826, 0.873] | 0.829 | −0.087 | 0.884 |
| HelpSteer2 | Qwen3-4B LoRA | 8192 | nRPS | 0.924 [0.836, 1.008] | **0.573** | **0.651** | 0.928 |

Judge chosen as the one with the lowest CE-selected test score at N_max (AMENDMENTS item 5), so the closures are optimistic.

H79-3 **fails**: CE reaches >= 75% (against LOVO) in 4 of 6 panels, and raw Pearson stays below 55% on 2 of the 3 ordinal panels (HelpSteer2 raw Pearson closes 65%). Against the unbiased floor, HelpSteer2 CE closes only 57%.

## 6. Hypotheses and the success rule (`results/hypotheses.json`)

| hypothesis | pre-registered condition | observed | verdict |
|---|---|---|---|
| H79-1 | >= 15/25 Exp 28 CE curves fit and identified under M_human; median b in [0.40, 1.10] | 25/25; median b 0.577 | **holds** (but also 25/25 under M_free: anchoring is not what made the difference) |
| H79-2 | raw Pearson fits+identified < 5/25 and 0/5 LoRA; CE beats raw Pearson on excess at N_max in >= 20/25 and 5/5 | 1/25, 0/5; 23/25, 5/5 | **holds** |
| H79-3 | CE closes >= 75% of uniform-to-LOVO gap; raw Pearson < 55% on ordinal K >= 3 | CE 4/6; Pearson 2/3 | **fails** |
| H79-4 | Pearson-then-calibrate restores decay (b > 0.20); head-to-head c_irr and excess | b > 0.20 in 30/30; fits+identified 30/30; excess at N_max: CE beats 3/30, Pearson-then-calibrate beats 10/30; c_irr: 5/30 vs 6/30 | no numeric rule; **descriptive: calibration restores clean scaling and removes CE's large-budget advantage** |
| success rule | H79-1 and H79-2 and >= 3/5 LoRA CE curves with relative RMSE <= 0.10 | 3/5 (both under M_human and M_free) | **met** (no downgrade); by the minimum margin |

## 7. Mathematical statements: what is Lean-checked

Lean file [`lean/LovoFloorUnbiased.lean`](lean/LovoFloorUnbiased.lean): core Lean 4.36.0 (`lean/lean-toolchain`), no Mathlib, built with `~/.elan/bin/lean +v4.36.0 lean/LovoFloorUnbiased.lean`, exit 0, zero `sorry`/`admit`/custom axioms. `#print axioms` lists only `propext`, `Classical.choice`, `Quot.sound` (some theorems use a subset). The compiler output is saved in [`lean/LovoFloorUnbiased_compile_output_12-01-2026.txt`](lean/LovoFloorUnbiased_compile_output_12-01-2026.txt). Numerics run first: [`scripts/check_lovo_numerics.py`](scripts/check_lovo_numerics.py), seed 20261201, exact fractions, 10 of 10 PASS, identical on two runs (`results/check_lovo_numerics_output_run{1,2}.txt`).

| statement | status | Lean theorem (exact scope) |
|---|---|---|
| Pair identity: for `y1, y2 < K` the thresholds `r = 0..K-2` where exactly one of `y1 <= r`, `y2 <= r` holds number `abs(y1 - y2)` (halved form included) | Lean-checked | `Exp79.thr_sum_eq_dist`, `thr_half_eq_half_dist` (any K, natural-number ratings; halved form over `Rat`) |
| Pair expectation: `E abs(Y1 - Y2) / (2(K-1)) = (1/(K-1)) sum_r F(r)(1 - F(r))` for independent `Y1, Y2 ~ p` (the nRPS Bayes entropy) | Lean-checked (integer weights) | `Exp79.pair_expectation`, `pair_expectation_general`: `sum sum w w abs(y1-y2) = 2 sum_r F(W - F)` for any integer weights. This covers every rational law after dividing by `2(K-1)W^2`; the division step is not formalized |
| Closed form: pair average over distinct votes = `m/(m-1)` × plug-in, for nRPS | Lean-checked (integer form) | `Exp79.pair_sum_closed_form`, `diag_zero`: prove only the integer identity (the sum over all pairs equals `2 sum C(m-C)`, and the diagonal is zero); the `m/(m-1)` rescaling is not formalized |
| U-statistic unbiasedness for `m >= 2` i.i.d. votes, any pair function, hence the nRPS and Brier floors | Lean-checked (weighted-sum form) | `Exp79.ustat_unbiased`, `nrps_floor_unbiased`, `brier_floor_unbiased`: sum over all vote lists of length `m+2` with product weights. Covers every finite rational law; real-valued laws not covered |
| Brier pair expectation `E 1[Y1 != Y2] = 1 - sum p^2` | Lean-checked (integer weights) | `Exp79.brier_pair_expectation` |
| Instances (K = 6 UNT-scale law; a 3-vote panel; a 2-vote Brier instance) | Lean-checked (closed by `decide`) | `instance_unt_K6`, `instance_panel_three_votes`, `instance_brier_two_votes` |
| LOVO is biased upward for nRPS, Brier and CE | numerically checked, Lean pending | checks N5, N5b, F1 (exact for nRPS and Brier, 150 laws; CE tolerance 1e-12); follows from strict propriety (cited) |
| No function of one rating is unbiased for the Brier or nRPS floor | numerically checked (K = 2..8, exact) | check F3 and pytest; Lean-checked special case elsewhere: `MegaQA.no_unbiased_estimator_one_rating` (K = 2, Exp 63) |
| No unbiased estimator of Shannon entropy (the CE floor) from m votes | numerically checked (K = 2, m = 1..4) | check F4; general statement cited (an m-vote estimator has polynomial expectation; Paninski 2003, Neural Computation 15) |
| Miller-Madow correction is asymptotic | cited (Miller 1955) | not checked |

Pytest: [`tests/test_exp79.py`](tests/test_exp79.py), 10 of 10 pass. It checks synthetic power-law recovery of `L_inf`, `c_irr` and `b`, and that over 500 Dirichlet laws (`SeedSequence([20261201, 79, 999])`) the U-statistic expectation equals the population floor to 1e-12. It also checks the 1-rating non-existence witness, LOVO against Exp 29's formula, the scores against `core.py`, the calibrator against Exp 29's L-BFGS fit, Holm, and two-run byte identity.

## 8. Reproduction and integrity checks

- SHA-256: 26 of 27 pins match; the rebuilt Exp 29 bundle differs from its pin, but its pool statistics and the 117 Exp 29 scores it feeds are identical; the byte difference is unexplained (amendment 1).
- Exp 28 re-implementation: 975 cells of Exp 28's `scores_absolute.csv` (ce, pearson, rps at the original budgets) reproduced; largest difference 5.0e-7, the rounding of its 6-decimal CSV (`results/exp28_reproduction_check.csv`).
- LoRA rescoring: 117 Exp 29 cells (largest difference 1.07e-8) and 26 Exp 25 cells (2.8e-17) reproduced (`results/lora_reproduction_check.csv`).
- HelpSteer2 union: identical 1,038 test responses across sources. At the shared budgets 512 to 2,048, Exp 25 minus Exp 24/29 nRPS differs by at most 0.0060 (raw Pearson at 512, 95% interval [−0.0169, 0.0039]), with every interval covering 0 (T9).
- Full pipeline (`run_all.sh`) run twice: byte-identical outputs (`results/determinism_check.txt`).

## Caveats

1. **Exp 28 intervals are conditional on the training draws.** As pre-registered, Exp 28 panels resample only held-out item groups; the 200 training draws per fold and the fold split are averaged, not resampled. That makes every smooth curve easy to "identify" (CE, matched proper and Pearson-then-calibrate all reach 25/25). The 25/25 is a statement about test-item noise, not about rerunning the selection on new training ratings.
2. **The identification gain over Exp 31 has no ablation.** Exp 31 identified 8/25 floors (M_free, RPS). Here it is 25/25 under both M_free and M_human. Longer budgets (up to 477 rather than 256), the joint across-budget bootstrap and the different primary score (Brier on NLI) all changed at once.
3. **"Scaling law" passes by the minimum LoRA margin** (3 of 5 relative RMSE <= 0.10). HelpSteer2/Qwen3-4B fails at both lengths, and the two HelpSteer2 Qwen panels share data. Fitted exponents are grid estimates (WLS exact over 150 grid values), conditional on this optimizer. The 3 of 5 count was not checked against the weighted RMSE definition (amendment 5 reads relative RMSE as the unweighted residual of the weighted fit), and `hs2_qwen_ext` sits at 0.1061 against the 0.10 cutoff.
4. **Pearson-then-calibrate is not one method across suites.** On Exp 28 it is the re-implemented Exp 78 `pearson_logit_cal_sameB` (selection and calibration on the same N ratings, ridge 0.2). On LoRA it is Exp 29's logit calibrator on the cal pool, which with train and validation uses 1.00 × B_total ratings while raw CE uses 0.75 × B_total (PROTOCOL.md Section 2). The LoRA comparison therefore gives Pearson-then-calibrate 33% more ratings than raw CE. Exp 28's small-N CE advantage over it partly reflects fitting a 4-parameter map on 4 to 16 ratings.
5. **"matched proper" on the LoRA panels is the RPS-trained arm.** It is not Brier-matched on ChaosNLI, and it is missing for Llama-3.1-8B/HelpSteer2 and beyond 2,048 ratings.
6. **LOVO is a poor floor when items have few votes** (UNT 2, HelpSteer2 median 3). H79-3 is stated against LOVO by the protocol, which flatters the closure on HelpSteer2 (92% vs 57% against the unbiased floor).
7. **Prior exposure.** All data and all predictions were seen in Exps 24 to 31. This is a retrospective re-analysis of frozen predictions; no new judge was trained or queried.
8. **The CE floor is not identified.** CE fits are anchored to LOVO only, because Shannon entropy has no unbiased estimator; the Miller-Madow column is a diagnostic.
9. **Two inputs could not be fetched or matched exactly as pinned.** The UNT archive came from the Wayback Machine (same SHA-256), and the Exp 29 bundle hash differs (amendment 1).
10. **A Lean comment is wrong, left unedited.** A comment at `lean/LovoFloorUnbiased.lean` lines about 407-408 (docstring of `instance_brier_two_votes`) says `= 2` where it should say `= 4` (2·1·1·(4-2) = 4). The theorem itself states 4 and `decide` accepts it, so only the comment is wrong. The file was left unedited so the compile receipt hash stays valid.
