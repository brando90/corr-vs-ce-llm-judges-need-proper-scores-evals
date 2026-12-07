# Experiment 89 results: the human-floor claim (H79-3) restated with 95% intervals on all six panels, against both floors

**As of:** 12-07-2026 (reviewed and clarified after QA the same day; every change is listed in `../QA_87_88_89_12-07-2026.md`; no number changed). `PROTOCOL.md` (commit c475895) was committed before the script ran. This is a restatement of stored Exp 79 output (`results/h79_3_closure.csv`, SHA-256 in the protocol), run on CPU with code written with Claude Code (headless worker, claude-sonnet-5-5); no model call, no new fit, \$0. Integrity check passed: the stored closure equals (uniform - score) / (uniform - floor) to 1e-6 on all 18 rows.

## Bottom line (restated claim)

- **Against the leave-one-vote-out (LOVO) floor, the CE judge closes at least 75% of the uniform-to-floor gap on 4 of 6 panels with the whole 95% interval above 75%** (SNLI 0.853 [0.826, 0.878]; alphaNLI 0.875 [0.845, 0.901]; DICES-990 0.850 [0.826, 0.873]; HelpSteer2 0.924 [0.836, 1.008]) and **misses on 2 of 6 with the whole interval below 75%** (MNLI-m 0.650 [0.611, 0.689]; DICES-350 0.670 [0.612, 0.722]). No panel is unresolved. This confirms Exp 79's 4-of-6 count with intervals.
- **Against the unbiased (U-statistic Bayes) floor it is 3 of 6, not 4:** reached on SNLI 0.843 [0.816, 0.868], alphaNLI 0.870 [0.840, 0.897], DICES-990 0.829 [0.803, 0.851]; missed on MNLI-m 0.636 [0.597, 0.674], DICES-350 0.658 [0.600, 0.709] and **HelpSteer2 0.573 [0.519, 0.624]**. HelpSteer2's 0.924 against LOVO is an artifact of the floor: with about 3 votes per item LOVO is biased upward (0.1457 vs 0.1015 normalized RPS), so the corrected sentence is "the Qwen3-4B LoRA CE judge closes 57% [52%, 62%] of the gap to the unbiased floor at 8,192 ratings (92% against LOVO)". LOVO and the unbiased floor agree to within about 0.02 closure on the five ChaosNLI/DICES panels.
- **Raw Pearson on the three ordinal panels (the "below 55%" half of H79-3):** against the unbiased floor it is below 55% on all three (DICES-350 -0.237 [-0.337, -0.148]; DICES-990 -0.085 [-0.167, -0.005]; HelpSteer2 0.404 [0.336, 0.469]); against LOVO it is below on two and unresolved on HelpSteer2 (0.651 [0.543, 0.755]).
- Pearson-then-calibrate (here Exp 79's continuous logit calibration after Pearson selection, not Exp 87's four-bin version) is at or above CE against the LOVO floor on four panels (point estimates: MNLI-m 0.693 vs 0.650, alphaNLI 0.880 vs 0.875, DICES-990 0.884 vs 0.850, HelpSteer2 0.928 vs 0.924; the marginal intervals overlap in every case; no paired test was run here, so overlap neither shows nor rules out a difference; Exp 79's own paired Holm tests found Pearson-then-logit-calibration significantly better than CE at N_max in 10 of 25 Exp 28 cells, DICES-990 5 of 5, DICES-350 3 of 5, MNLI-m 2 of 5, and CE better in 3 of 25, all SNLI), so "CE reaches the floor" is not specific to CE.
- **Replacement wording for the paper and READMEs:** "At the largest budget and for the best frontier judge per set, the CE-fit judge closes at least 75% of the gap between the uniform forecast and the unbiased human floor on 3 of 6 panels (SNLI, alphaNLI, DICES-990; 95% intervals above 75%) and 64% [60%, 67%] on MNLI-m and 66% [60%, 71%] on DICES-350 (unbiased floor); the HelpSteer2 LoRA closes 57% [52%, 62%] (92% against the leave-one-vote-out floor, which is biased there). Judges were chosen by lowest test score at the largest budget, so these closures are optimistic."

## Table (closure of the uniform-to-floor gap at N_max, primary score, 95% interval from Exp 79's bootstrap)

| panel | judge | N_max | metric | CE vs LOVO [95%] | CE vs unbiased floor [95%] | raw Pearson vs LOVO [95%] | raw Pearson vs unbiased [95%] | Pearson-then-cal vs LOVO | vs unbiased |
|---|---|---|---|---|---|---|---|---|---|
| SNLI | claude-opus-5-5 | 477 | brier | 0.853 [0.826, 0.878] | 0.843 [0.816, 0.868] | 0.741 [0.718, 0.762] | 0.733 [0.709, 0.754] | 0.799 [0.765, 0.829] | 0.791 [0.756, 0.820] |
| MNLI-m | gpt-6-astra | 480 | brier | 0.650 [0.611, 0.689] | 0.636 [0.597, 0.674] | 0.391 [0.332, 0.447] | 0.383 [0.324, 0.438] | 0.693 [0.661, 0.723] | 0.677 [0.646, 0.707] |
| alphaNLI | gpt-6-astra | 320 | brier | 0.875 [0.845, 0.901] | 0.870 [0.840, 0.897] | 0.871 [0.842, 0.896] | 0.866 [0.838, 0.891] | 0.880 [0.844, 0.913] | 0.875 [0.839, 0.909] |
| DICES-350 | claude-opus-5-5 | 280 | nrps | 0.670 [0.612, 0.722] | 0.658 [0.600, 0.709] | -0.241 [-0.344, -0.150] | -0.237 [-0.337, -0.148] | 0.652 [0.584, 0.711] | 0.639 [0.573, 0.698] |
| DICES-990 | claude-opus-5-5 | 320 | nrps | 0.850 [0.826, 0.873] | 0.829 [0.803, 0.851] | -0.087 [-0.172, -0.006] | -0.085 [-0.167, -0.005] | 0.884 [0.858, 0.908] | 0.862 [0.835, 0.886] |
| HelpSteer2 | Qwen3-4B LoRA | 8192 | nrps | 0.924 [0.836, 1.008] | 0.573 [0.519, 0.624] | 0.651 [0.543, 0.755] | 0.404 [0.336, 0.469] | 0.928 [0.840, 1.013] | 0.576 [0.522, 0.627] |

Figure (grid on): `results/fig1_closure_vs_floors.png`. All numbers: `results/closure_restated.csv`, `results/summary.json`.

## Caveats

1. No new data: every Exp 79 caveat holds. The judge per panel is the one with the lowest CE-selected test score at N_max, so closures are optimistic; a sensitivity over the judge choice, or a nested analysis that repeats the selection inside each bootstrap replicate, was not run.
2. The 95% intervals are pointwise, not simultaneous across the six panels (or the two floors), so "4 of 6 with the whole interval above 75%" is a count of six separate interval checks, not a jointly validated 95% statement. Exp 28 panel intervals are conditional on the 200 training draws per fold (items resampled, draws averaged), so they are narrower than a rerun-the-selection interval; the HelpSteer2 interval reaches above 1.0 because the LOVO floor itself carries bootstrap noise at about 3 votes per item.
3. The CE floor itself is not identified (Exp 79 caveat 8); the closure here is in the primary proper score (Brier or normalized RPS), not CE.
4. The LoRA row uses a different training design (8,192 ratings, one model) from the five frontier-judge rows.
5. Exp 79's own table rounds two closures to 0.651 and 0.671; the stored values are 0.65049 and 0.67047, so the 0.650 and 0.670 here are the correct roundings (no difference in any count).
6. Exp 79's own `results.md` and README still show the point-estimate wording; this restatement does not edit them. Replacing the wording there is a follow-up that touches Exp 79's committed text.
7. Combined QA record for experiments 87 to 89: `../QA_87_88_89_12-07-2026.md`.
