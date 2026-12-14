# Experiment 93: calibrator convergence fix and nominal-label correlations, rerun of the Exp 92 selection cells | start 12-13-2026

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/93_calibrator_convergence_fix_and_nominal_association_rerun_nine_sets_start_13Dec2026/README.md>

**TLDR:** Status: DONE (12-13-2026 23:58 PST). SNAP CPU, no model calls, **USD 0**. This is a corrected re-analysis of the 9 frozen sets from Exp 92. Those sets were already seen, so it is not confirmatory; Exp 94 is the confirmatory test. Two known defects were fixed.
- **Calibrator.** The Exp 92 calibrator failures were non-convergence. L-BFGS hit its 500-iteration cap on the two K = 5 sets, where log q reaches the 1e-6 floor and small samples miss classes. The calibrator F3 (log q clipped at 1e-3, ridge 0.1) was chosen by a rule fixed in advance. The rule uses labeled draws only, not any regret, but those draws come from all items of the same seen sets, not a held-out half. It has **0 fit failures** (Exp 92: up to 81%).
- **Nominal labels.** Correlation selectors on SNLI and MNLI-m now use macro one-vs-rest correlations, which do not depend on how the labels are coded.

Results, two-sided Holm across the 9 sets:
- **H4** (as-is selection): proper selection beats Spearman selection in **3 of 9** sets and Pearson selection in **1 of 9**. This is unchanged from the Exp 92 post hoc run, so those two defects did not drive the Exp 92 picture.
- **H3** (after recalibration): no significant difference in any set. Intervals are narrower (median 0.65 times the Exp 92 A02 width), but equivalence (95% interval inside +/-1 point) is shown in only 1 of 9 sets.
- **H5** (Exp 59 path B): not reproduced.

Run by Grok Bot for Brando Miranda.

| File | What |
|---|---|
| `PROTOCOL.md` | diagnosis, candidate calibrators and selection rule, nominal fix; committed (0d1e2a6) before any rerun outcome |
| `scripts/diag93.py`, `results/diag93.log` | fit diagnostics (no outcomes) |
| `scripts/sel93.py`, `results/calibrator_choice.json`, `results/sel93.log` | calibrator choice by the PROTOCOL rule |
| `scripts/run_exp93.py` | Exp 92 script with the two fixes, 1,000 item-clustered replicates x 10 splits, n = 25 and 100 |
| `scripts/summarize93.py`, `results/summary_two_sided_holm.json` | two-sided Holm tables next to Exp 92 Amendment 02 |
| `results/` | part1-3 CSVs, draws, `hypotheses.json` (its coded labels use Exp 92's one-sided rule; the two-sided summary is the one reported) |

## Calibrator choice (rule fixed in PROTOCOL)
| candidate | converged share | mean 3-fold CV proper score within the labeled draws |
|---|---|---|
| F0 (Exp 92: ridge 1e-3, maxiter 500) | 0.881 | 0.28498 |
| F1 (F0 with maxiter 10,000) | 1.000 | 0.28498 |
| F2 (log q clipped at 1e-3, ridge 1e-2) | 1.000 | 0.26949 |
| **F3 (log q clipped at 1e-3, ridge 1e-1)** | 1.000 | **0.25513** (chosen) |

F1 matches F0's CV score to 5 decimals. The Exp 92 failure flags therefore marked unfinished optimisation, not different fits. The clipping and stronger ridge help because they stop overfitting at n = 25 to 100.

## H4: as-is selection, n = 100
Values are regret of the correlation-selected judge minus regret of the raw-proper-selected judge, in skill points, with 95% item-clustered intervals; * marks Holm two-sided p < 0.05.

| set | vs Spearman (Exp 93) | Exp 92 A02 (post hoc) | vs Pearson (Exp 93) |
|---|---|---|---|
| ChaosNLI SNLI (one-vs-rest) | +1.32 [-0.59, +3.64] | +1.63 | +0.68 [-0.58, +2.38] |
| ChaosNLI MNLI-m (one-vs-rest) | +4.60 [+0.96, +8.36], p_Holm 0.11 | +5.26 | +2.86 [+0.00, +6.51] |
| ChaosNLI alphaNLI | -0.43 [-2.25, +1.47] | -0.42 | -0.10 [-1.12, +0.88] |
| DICES-350 | **+12.55 [+6.94, +17.66]*** | +12.68 | **+11.38 [+5.35, +17.27]*** |
| DICES-990 | **+10.16 [+4.76, +15.62]*** | +10.16 | +4.77 [+0.00, +10.32] |
| MHS | +6.58 [+1.46, +12.26], p_Holm 0.07 | +6.85 | +3.85 [+0.00, +9.06] |
| Wikipedia Toxicity | **+11.30 [+4.18, +20.56]*** | +11.20 | +6.03 [+0.32, +13.05] |
| POPQUORN | +2.29 [-0.12, +4.80] | +2.36 | +1.43 [-0.23, +3.60] |
| MD-Agreement | +0.36 [-1.62, +2.54] | +0.28 | +0.13 [-1.44, +1.80] |

No set significantly favours correlation (alphaNLI's point estimates are slightly negative). On the non-circular TVD target, the same 3 sets are Holm-significant against Spearman (DICES-350 +7.13, DICES-990 +5.98, Wikipedia Toxicity +3.70 TVD points).

## H3: after recalibration, n = 100 (Spearman-then-recalibrate minus cross-validated calibrated proper selection B)
All 9 differences lie between -0.53 and +0.57 points, and none is significant. Interval widths are 1.63 to 3.50 points, against 3.07 to 6.06 in Exp 92 A02, a median ratio of 0.65; the intervals halve only on POPQUORN and Wikipedia Toxicity. Eight of 9 intervals extend past +/-1 point, so the result is "not distinguishable", not "no difference". Equivalence within +/-1 point holds only on POPQUORN (-0.14 [-0.97, +0.66]). The Pearson version is similar (-0.53 to +0.06), again with equivalence only on POPQUORN.

## H5: Pearson-then-recalibrate minus path B, n = 25
All 9 sets fall between -1.16 and -0.06, every interval includes 0, and the result is not reproduced. With the fixed calibrator the point estimates also shrink toward 0 (Exp 92 A02: -1.2 to -4.8).

## Limits
- Seen data. Everything here is descriptive and does not replace the Exp 92 preregistered INCONCLUSIVE verdict.
- The first rerun was killed to fix BLAS thread oversubscription on the shared node. Its resumed draws file had a corrupted gzip member, so it was discarded and the run was redone from scratch. Its coded labels (H4 "inconclusive" under Exp 92's rule) were visible, but no table was read.
- The macro one-vs-rest correlation is one reasonable nominal measure; Cramer's V was not run. The descriptive Part 1 cells (`part1_cells.csv`) still use the 0/1/2 coding for SNLI and MNLI-m; only the Part 3 selectors were changed.
- p-values here are k/1000 (no +1 floor); Holm decisions do not change with the floor. `sel93.py` counts convergence on the full-n fits only, not the CV-fold fits; the rerun itself logged 0 failures over all fits.
- Results QA: Cursor CLI and Gemini via agy, both GO-AFTER-FIXES on wording (applied: "significantly favours", interval-width numbers, the labeled-draw description); raw reviews in `qa/`.
