# Exp 97 (POST HOC, descriptive): Cramér's V selector and 4-class Brier check on DynaSent | 14 Dec 2026

**TLDR:** On the seen Exp 94 DynaSent data (R1, R2; 7 open-weight judges), a nominal-association selector (Cramér's V between the judge's argmax label and a single human rating) is beaten by selection on a strictly proper score in the 4-class Brier analysis (+11.22 and +12.27 points at n = 100, both p_Holm 0.004). In the 3-class nRPS analysis the difference is smaller (+1.80 on R1, +1.25 on R2, neither Holm-significant). This is post hoc, descriptive, on 2 sets of 1 family. It is not a confirmatory result and the Exp 94 decision labels printed in these `hypotheses.json` files are not meaningful here.

## What was run
- `scripts/run_exp97.py` patches the frozen Exp 94 code by text substitution: it adds the selector **V** (Cramér's V, nominal association of argmax q with the sampled rating) and, with `--fourway`, keeps the 4 DynaSent classes (negative, neutral, mixed, positive; `counts4`, no collapse) and scores with the Brier rule, since nRPS assumes an ordinal scale. Bootstrap, splits, seeds, calibrator and regret are unchanged: 1,000 replicates × 50 splits per set and n.
- `scripts/summarize97.py` recomputes two-sided p values and Holm over the 2 sets (`results_summary_holm2.json`).
- SNAP CPU, USD 0. The first 4-class run died at 3,400 of 4,000 tasks and a resume left an unreadable draws file, so it was discarded. The clean rerun from scratch gives a summary **identical** to the resumed one in every field (0 differing keys), so the provisional numbers reported earlier stand.

## Results (n = 100, raw target, difference = regret of the named selector minus regret of raw proper selection C, skill points; positive favours proper scoring; Holm over 2 sets)

| analysis | selector | DynaSent R1 [95% CI], p_Holm | DynaSent R2 [95% CI], p_Holm |
|---|---|---|---|
| 3-class nRPS | V | +1.80 [0.08, 3.63], 0.076 | +1.25 [−0.63, 3.64], 0.244 |
| 3-class nRPS | Spearman | +6.68 [3.78, 9.71], 0.004 | −0.52 [−3.04, 2.30], 0.669 |
| 3-class nRPS | Pearson | +4.81 [2.40, 7.59], 0.004 | +0.28 [−1.79, 2.58], 0.825 |
| 4-class Brier | V | +11.22 [7.29, 15.32], 0.004 | +12.27 [6.65, 17.95], 0.004 |
| 4-class Brier | Spearman | +21.39 [17.55, 25.48], 0.004 | +15.79 [9.47, 22.18], 0.004 |
| 4-class Brier | Pearson | +16.06 [12.01, 20.50], 0.004 | +18.20 [12.47, 24.21], 0.004 |

At n = 25 the 3-class V difference is +2.73 [0.15, 5.51] (p_Holm 0.04) on R1 and +3.83 [0.86, 7.27] (0.012) on R2. Full tables, kappa, accuracy and TVD rows are in `results_summary_holm2.json`. The 3-class Spearman row differs slightly from Exp 94's +6.78 because the added selector changes the random stream.

## Reading
- Choosing a judge by a nominal-association measure does worse than choosing by a proper score, most clearly when the labels are treated as unordered (Brier, 4 classes). V is a hard-label measure, so it also ignores the judge's confidence and calibration.
- The 3-class V gap is small and not Holm-significant at n = 100. The 4-class gap is large, partly because the Brier rule on 4 classes penalizes miscalibration of the mixed and neutral probabilities that the 3-class collapse merged.
- Caveats: seen data, 1 family, 2 sets, 7 judges, no preregistration, and Brier and nRPS regrets are on different scales, so the 3-class and 4-class rows should not be compared as magnitudes.

## Files
`scripts/`, `results_3way_with_V/`, `results_4way_brier_with_V/`, `results_summary_holm2.json`, `STATUS.md`.
