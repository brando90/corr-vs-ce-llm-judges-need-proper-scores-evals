# Exp 96: frontier-judge extension of the Exp 94 confirmatory H4 test, plus a base-rate-restricted check

Started 14 Dec 2026. Preregistration: `PROTOCOL.md` (a34e7fd), `AMENDMENT_01.md` (38c9b76, after the Cursor plan review), and `AMENDMENT_02.md` (ed6b91f, which fixed the primary pool before any output was opened). Analysis code: the frozen Exp 94 `run_exp94.py` (Amendment 02 rule), wrapped by `scripts/run_exp96.py`. The wrapper changes only the judge list, the set list and the item file. All compute ran on Brando's subscription Codex CLI and SNAP CPU. API spend: USD 0.

## What was run

- **Subset.** 300 items per set from the 4 Exp 94 sets (Humicroedit, SBIC, DynaSent R1, DynaSent R2), drawn with `numpy.random.default_rng(96)` (`scripts/make_subset.py`, `data_frozen/subset96.jsonl.gz`).
- **Frontier judge.** Codex CLI `gpt-6.3-astra` at reasoning effort low. It returned *verbalized* annotator distributions as JSON, 30 items per call (`scripts/elicit_cli.py`).
  - 1,200 of 1,200 items were valid on the first attempt, so the 95% gate passed on all 4 sets. The 40 calls used 384,580 tokens.
  - Raw outputs: `codex_raw_outputs.tar.gz`.
  - Gemini (agy) quota was held back for the pending Exp 94 review. Claude Code was at its weekly limit. So Codex is the only frontier judge.
- **Estimand caveat (Amendment 01).** The pool mixes next-token label probabilities (the 7 open-weight judges) with verbalized distributions (Codex). This is a test of the H4 claim in a mixed-elicitation pool, not a replication of Exp 94's estimand.
- **Primary cell.** n = 100 labeled items. With 300 items per set, the realized n is the number of distinct pool items, at least 85 (`n_used_min` is 85 or 86). Each set used 1,000 item-clustered bootstrap replicates × 50 splits; p values are two-sided and Holm-corrected across the 4 sets.

## Results

Units are skill points (×100) of regret, Spearman-selected (or Pearson-selected) minus raw-proper-score-selected, measured against the oracle judge on the test half. Positive means proper-score selection did better. Brackets are 95% bootstrap intervals.

### H4f primary: 7 open-weight judges + Codex (AMENDMENT_02). Verdict: **INCONCLUSIVE**, against both Spearman and Pearson

| set | vs Spearman | p_Holm | vs Pearson | p_Holm |
|---|---|---|---|---|
| Humicroedit | +31.37 [9.50, 60.24] | 0.008 | +21.73 [4.51, 47.56] | 0.024 |
| SBIC | 0.00 [0.00, 0.00] | 1.0 | 0.00 [0.00, 0.00] | 1.0 |
| DynaSent R1 | +1.38 [0.00, 4.98] | 1.0 | +0.41 [0.00, 2.36] | 1.0 |
| DynaSent R2 | +0.10 [0.00, 1.44] | 1.0 | +0.02 [0.00, 0.00] | 1.0 |

Pooled over sets (family-weighted): +10.71 [3.40, 20.25] vs Spearman and +7.31 [1.50, 15.86] vs Pearson.

**Why it is inconclusive.** Codex is the best judge on every set by raw nRPS skill against the human base rate. The skills and Spearman correlations below are full-subset point estimates from results_h4f_ow7_codex/part1_cells.csv. They differ slightly from the test-half oracle_raw_skill in part3_selection.csv (for example, 0.621 on DynaSent R2). The open-weight column is the best open-weight judge on the full Exp 94 sets.


| set | Codex raw skill | Codex Spearman | best open-weight raw skill |
|---|---|---|---|
| Humicroedit | 0.057 | 0.52 | all open-weight judges below 0 |
| SBIC | 0.593 | 0.86 | below 0, except 1 judge |
| DynaSent R1 | 0.570 | 0.89 | 0.153 (gemma-3-27b) |
| DynaSent R2 | 0.617 | 0.91 | 0.090 (gemma-3-27b) |

Its correlation is also high enough that Spearman almost always picks it, as the selection shares below show. Raw-score selection picked the oracle judge in essentially 100% of draws (share 0.9999 to 1.0). Spearman picked it in 99.996% of draws on SBIC, 97.2% on DynaSent R1, 99.8% on DynaSent R2, and 78.3% on Humicroedit (share_oracle_raw_A in results_h4f_ow7_codex/part3_selection.csv). When one judge is both the best calibrated and the most correlated, the two selectors agree, and there is no regret left for proper scoring to remove.

The H4 claim is about cases where correlation and calibration disagree. Adding a judge that dominates on both removes that disagreement on 3 of the 4 sets. On Humicroedit, Codex has the best skill but not always the best correlation, and the proper-score advantage remains large and significant.

**What this means.** This is not evidence against H4: no set favours correlation, and the decision is not REFUTED. It does show that the size of the advantage depends on the judge pool. Proper scoring buys the most when the pool contains judges that are well correlated but miscalibrated.

### Secondary results (all descriptive)

- **n = 25, vs Spearman:** proper-score selection is better on all 4 sets after Holm correction. With fewer labels, Spearman picks Codex less reliably. **n = 25, vs Pearson:** significant on 2 of 4 sets (Humicroedit, DynaSent R1).
- **Open-weight judges only, same 300-item subset:** INCONCLUSIVE.
  - vs Spearman: Humicroedit +82.96 [65.06, 102.61], SBIC +18.65 [10.68, 26.91] (both p_Holm 0.008); DynaSent R1 +4.29 [−1.69, 12.52]; DynaSent R2 −1.78 [−5.87, 3.33].
  - On the full sets, Exp 94 found DynaSent R1 significant (+6.78 [3.85, 10.19]). The 300-item subset is underpowered for the DynaSent effect size.
  - Pooled (family-weighted): +34.29 [27.55, 41.21] vs Spearman and +29.67 [23.77, 36.24] vs Pearson.
- **Frontier-only pool:** not run, because only one frontier judge was usable (AMENDMENT_02).

### Part D: judges that beat the human base rate (DESCRIPTIVE, post hoc on seen Exp 94 data)

For this check, each set's pool keeps only the judges whose full-set raw skill point estimate is above 0. Humicroedit (no such judge) and SBIC (one judge) are skipped. The full Exp 94 items and analysis are used, with Holm correction across 2 sets (`results_partD_combined.json`).

| set | judges | n = 100 vs Spearman | vs Pearson | p_Holm (2 sets) |
|---|---|---|---|---|
| DynaSent R1 | 5 | +4.48 [2.26, 6.82] | +3.71 [1.71, 5.67] | 0.004 / 0.004 |
| DynaSent R2 | 4 | −0.77 [−3.04, 1.76] | −0.52 [−2.38, 1.27] | 0.49 / 0.53 |

DynaSent R1 keeps a significant advantage even after the miscalibrated judges below the base rate are removed (Exp 94 with all 7 judges: +6.78). So the R1 effect is not only "avoid judges worse than the base rate". DynaSent R2 stays null, as it was in Exp 94. TVD target on R1: +2.19 [1.32, 3.12] vs Spearman.

## Honest summary

- The frozen rule gives **INCONCLUSIVE** for the mixed pool with a frontier judge. The reason is a ceiling: one dominant judge makes the selectors agree. No set favours correlation.
- The 300-item subset is also too small to reproduce Exp 94's DynaSent R1 result, even with open-weight judges only.
- The Exp 94 confirmatory result stands as stated for its 7-judge open-weight pool. The paper should report that the advantage depends on the pool, and is largest when calibration and correlation disagree (Humicroedit).

## QA

- Plan review: Cursor (grok-4.5-high), GO-AFTER-FIXES; fixes are in AMENDMENT_01.
- Results review: Cursor (grok-4.5-high), GO-AFTER-FIXES (qa/results_review_cursor_12-14-2026.txt). It agreed that INCONCLUSIVE is correct. Its three must-fixes (the R1 selection share, the source of the Codex skill numbers, and citing the source of the table) are applied.
- R2 vs Pearson has a CI of [0.00, 0.00] with point +0.02. This comes from degenerate draws in which both selectors pick Codex.

## Files

- `scripts/`: make_subset.py, elicit_cli.py, run_exp96.py, run_h4f.sh, run_ow_par.sh, run_partD.sh, combine_partD.py
- `results_h4f_ow7_codex/`: primary
- `results_ow7_only_subset_p/`: open-weight arm
- `results_partD_*`: Part D
- `qa/`: reviews
