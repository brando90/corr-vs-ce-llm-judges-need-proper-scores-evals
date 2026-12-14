# Experiment 92: main-hypothesis verdict on nine human-rating sets (agreement strata, selection test, Exp 59 path B rerun) | start 12-13-2026

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/92_main_hypothesis_verdict_nine_sets_strata_selection_h3_exp59_pathB_rerun_start_13Dec2026/README.md>

**TLDR:** Status: DONE (12-13-2026). CPU only on Brando's Mac, no model calls, **USD 0**. The data are 5 frozen frontier judges on 9 multi-rater sets (45 cells). The **preregistered verdict (Amendment 01) is INCONCLUSIVE**: no set reached Holm significance for H3, H4 or H5. The cause is that each bootstrap replicate averaged only 2 splits, and split noise made up more than 90% of the interval variance. A **post hoc** rerun (Amendment 02) used the same 1,000 item-clustered replicates with 10 splits each. Post hoc only, Amendment 02: at 100 single-rated items, choosing the judge by raw proper score beats choosing by Spearman for as-is deployment, Holm-significant in 5 of 9 sets under the one-sided Holm the script applied (4 of 6 families, but ChaosNLI counts on MNLI-m alone, 1 of its 3 sets). Under **two-sided** Holm it is significant in **3 of 9** (DICES-350, DICES-990, Wikipedia Toxicity), which by the 5-of-9 rule is inconclusive even post hoc. Correlation never wins significantly. The effect depends on the selector, and against Pearson selection it is significant in 1 of 9 sets. After recalibration there is no significant difference anywhere (H3 inconclusive), and Exp 59's path B result does not reproduce under this bootstrap (H5). Calibration cost is concentrated on low-agreement items (H2 supported, 7 of 9 sets). Task PPCI-25 (absorbed). Run by Grok Bot for Brando Miranda.

| File | What |
|---|---|
| `PROTOCOL.md` | preregistration, commit `0b5e80a`, written before any Part 2 or Part 3 number existed |
| `AMENDMENT_01.md` | fixes from the Cursor CLI and Gemini (agy) plan reviews, both GO-AFTER-FIXES (commit `49432e3`); made before any result was read |
| `AMENDMENT_02.md` | **post hoc** rerun with 10 splits per replicate (commit `3f53dfa`) |
| `scripts/run_exp92.py` | the whole analysis |
| `results/` | Amendment 01 run (preregistered): `hypotheses.json`, `part1_cells.csv`, `part2_strata.csv`, `part3_selection.csv`, `part3_draws.jsonl.gz` (commit `4d8dfe9`); `variance_decomposition.txt` (commit `3f53dfa`) |
| `results_a02/` | Amendment 02 run (post hoc), n = 25 and 100 (commit `3919289`) |
| `qa/` | raw reviews |

## Answer first
1. **Correlation does not validate a judge as a forecaster of p\*. This is shown on seen data and is descriptive (H1).** In 3 of 9 sets (DICES-350, DICES-990, Wikipedia Toxicity), judges with Spearman of 0.5 or higher have raw proper skill whose interval lies entirely below the human base rate. On DICES-990, GPT-6 Astra has Spearman 0.76 [0.71, 0.80] and raw nRPS skill -0.087 [-0.122, -0.053]. On Wikipedia Toxicity, DeepSeek has Spearman 0.63 [0.56, 0.70] and skill -0.450 [-0.564, -0.344]. Kendall's tau between the Spearman ranking and the raw-skill ranking of the 5 judges ranges from -0.6 (POPQUORN) to 0.8 (alphaNLI). Across the 45 cells, Spearman and raw skill have a rank correlation of 0.67. Correlation and skill are related, but correlation cannot certify skill. Calibrated skill is above 0 in every cell.
2. **Proper-score selection for as-is deployment (H4).**
   - **Preregistered (Amendment 01, 2 splits per replicate): inconclusive, 0 of 9 sets Holm-significant.**
   - **Post hoc (Amendment 02, 10 splits): 5 of 9 sets significant under one-sided Holm** (MNLI-m, DICES-350, DICES-990, MHS, Wikipedia Toxicity), so the coded decision reads "proper better". **Under two-sided Holm, 3 of 9 are significant** (DICES-350 and DICES-990 at p_Holm < 0.001, Wikipedia Toxicity at 0.014; MHS 0.06, MNLI-m 0.07), which is inconclusive. Neither PROTOCOL.md nor Amendment 01 stated the sidedness. No set favours correlation.
   - The table gives the as-is regret of Spearman selection minus that of raw-proper selection at n = 100, in skill points (100 x skill), with a 95% item-clustered interval (1,000 replicates x 10 splits).

| set | Spearman sel. regret | raw-proper sel. regret | difference [95% CI] | Pearson sel. minus proper [95% CI] |
|---|---|---|---|---|
| ChaosNLI SNLI | 3.58 | 1.95 | +1.63 [-0.52, +3.93] | +0.62 [-1.16, +2.54] |
| ChaosNLI MNLI-m | 6.26 | 1.00 | **+5.26 [+1.28, +9.35]** | +2.47 [-0.26, +5.93] |
| ChaosNLI alphaNLI | 1.69 | 2.11 | -0.42 [-2.16, +1.28] | -0.10 [-1.14, +0.80] |
| DICES-350 | 12.83 | 0.15 | **+12.68 [+6.93, +17.53]** | **+11.61 [+6.21, +17.11]** |
| DICES-990 | 10.44 | 0.28 | **+10.16 [+5.22, +15.47]** | +4.74 [+0.00, +10.35] (not Holm) |
| MHS (mean 88.7 labels, min 81: pool cap) | 7.07 | 0.22 | **+6.85 [+1.59, +12.55]** | +3.95 [+0.00, +9.37] (not Holm) |
| Wikipedia Toxicity | 12.06 | 0.86 | **+11.20 [+4.29, +20.36]** | +5.97 [+0.54, +13.52] (not Holm) |
| POPQUORN | 4.08 | 1.71 | +2.36 [+0.14, +4.99] (not Holm) | +1.36 [-0.30, +3.29] |
| MD-Agreement | 3.08 | 2.79 | +0.28 [-1.68, +2.26] | +0.08 [-1.44, +1.90] |

   Bold means Holm-significant. The differences are means of paired differences, so they can differ by 0.01 from the difference of the two rounded regret columns.

   **Framing.** Both reviewers note that H4 is criterion-matched: when the deployed loss is the raw proper score, selecting on it is what empirical risk minimization predicts. The result measures how much the standard practice costs at a realistic label budget. On the non-circular TVD target, which neither selector optimizes, the same 5 sets are Holm-significant for Spearman versus raw proper. Agreement-based selectors were also compared with raw proper on the as-is target. Accuracy selection loses in 5 of 9 sets (verdict "proper better"); kappa selection loses in 4 of 9 (inconclusive). **Pearson selection loses Holm-significantly only on DICES-350 (1 of 9, inconclusive).** The size of the advantage therefore depends on which correlation is used. Point estimates favour proper selection in 8 of 9 sets for both correlations.
3. **After recalibration, no significant difference, and equivalence is not shown either (H3, inconclusive in both runs).** The numbers below are from the post hoc Amendment 02 run. The preregistered intervals are wider; for example, DICES-350 is -1.10 [-6.19, +2.66]. Spearman-then-recalibrate minus cross-validated calibrated proper selection (B) at n = 100 is between -1.06 and -0.00 points in all 9 sets, and every interval includes 0. Examples: DICES-350 -1.06 [-3.11, +0.73]; MNLI-m -0.53 [-2.37, +1.09]. No interval fits inside +/-1 point, so equivalence is not shown either. The sensitivities agree. Compared with raw-proper-then-recalibrate (C), Spearman selection is worse on DICES-990 (+1.65 [+0.18, +3.40]) and MHS (+1.70 [+0.06, +3.86]) without Holm significance (post hoc).
4. **Exp 59 path B rerun (H5): not reproduced in either run.** The numbers below are from the post hoc run; the preregistered value for DICES-990 is -4.83 [-23.10, +7.69]. At n = 25, Pearson-then-recalibrate minus path B is between -1.2 and -4.8 points in every set, with all intervals including 0. One example is DICES-990, at -4.80 [-12.15, +1.09]. Exp 59's split-percentile intervals overstated the certainty of that result, although the direction (path B is a poor selector at 25 labels) is the same.
5. **Agreement strata (H2, supported; confirmatory, unseen).** Calibration cost, as a share of full-set base risk, is higher on the lowest-agreement third of items than on the highest third in 8 of 9 sets by point estimate, and Holm-significant in 7. The largest gaps are on DICES-350 (+37.6 points [29.8, 43.8]) and DICES-990 (+41.6 [37.7, 45.2]). The exceptions are MHS (+3.5 [-5.2, +11.8]) and Wikipedia Toxicity (-5.0 [-15.7, +7.1]). Judges are miscalibrated mostly where humans disagree.

## Verdict on the project's main hypothesis
- **"Correlation cannot validate a judge as a forecaster of p\*": shown descriptively, not tested.** In 3 of 9 sets, Spearman of 0.5 or higher sits beside proper skill below the base rate. These cells were seen before preregistration, and H1 was removed from the rule. Whether a proper score *can* validate rests on its strict propriety and on the Exp 90 theory, not on this experiment.
- **"Proper scores choose better judges for as-is deployment, even with one rating per item": preregistered verdict INCONCLUSIVE.** In the post hoc higher-precision rerun, proper selection beats Spearman selection in 5 of 9 sets under one-sided Holm and 3 of 9 under two-sided Holm. Against Pearson selection it wins in 1 of 9 (DICES-350), which is inconclusive.
- **"After recalibration, correlation is as good": not distinguishable, and equivalence is not shown.** Point estimates range from -1.06 to 0.00 points. Every interval includes 0, and none lies inside +/-1 point.

## Limits
- Five temperature-0 judges, and 9 sets in 6 families.
- Kappa and accuracy use the argmax. Spearman and Pearson on SNLI and MNLI-m use the 0/1/2 label codes (nominal labels).
- Calibrator fits that end with an L-BFGS failure flag: Wikipedia Toxicity 81% at n = 100 and 64% at n = 25; POPQUORN 5% at n = 100 and 52% at n = 25; 0 elsewhere. This affects the recalibrated targets (H3, H5) on those sets, not H4.
- POPQUORN at n = 100 in `results_a02/` has 9,994 of 10,000 draws. One replicate lost 6 split records when the run was restarted after the Mac disk filled; it is kept with the 4 splits it has.
- Part 3 point estimates average over bootstrap worlds, in which about 63% of groups are distinct, not over the original sample.
- The Exp 86 truncation sensitivities were not repeated here.
- Pooled-count base rates weight MHS items by their many raters, as in Exps 46 and 86.

## Decision log (Cursor CLI + Gemini via agy; both reviewers agreed unless noted)
| decision | Cursor | Gemini | outcome |
|---|---|---|---|
| H1 already seen | report as synthesis | drop from verdict | descriptive only, removed from the rule |
| H3 residual label | inconclusive, not "catches up" | require CI within +/-0.01 | inconclusive unless equivalence is shown |
| H5 selector | Pearson as in Exp 59 | Pearson | Pearson |
| replicates / duplicates | — | 1,000 reps, distinct labeled items | adopted |
| ties, undefined correlation | report | random ties | random, logged (tie rate 0 for A at n = 100) |
| TVD target, kappa/accuracy | kappa missing | add both | added |
| Holm, families | set dependence | Holm + family counts | added |
| post hoc 10-split rerun | (not asked) | (not asked) | run as labeled sensitivity; the preregistered verdict is kept |
| final write-up review (Gemini also: two-sided Holm gives 3/9, label H3/H5 numbers post hoc, fit-failure and draw-count notes) | GO-AFTER-FIXES: label the post hoc verdict, demote H1, say H3 equivalence not shown, rounding, MHS labels, family count | see `qa/` | all applied |

## Spend
USD 0: no model calls. Compute was CPU on Brando's MacBook Pro (about 12 min for Amendment 01 and about 26 min for Amendment 02). SNAP SSH from the Mac failed at 12-13 19:00 PST; the fallback is recorded in the agent-sync claim.
