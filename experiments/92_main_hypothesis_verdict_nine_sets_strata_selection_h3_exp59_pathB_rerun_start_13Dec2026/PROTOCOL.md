# Experiment 92 preregistration: main-hypothesis verdict on nine human-rating sets (agreement strata, selection test H3, Exp 59 path B rerun) | 12-13-2026

**TLDR:** Exp 92 asks whether the main hypothesis holds on all frozen frontier-judge forecasts in the repo: correlation cannot validate a judge as a forecaster of the human label distribution, while item-level strictly proper scores can, and those scores choose better judges for as-is deployment. The data are 5 judges on 9 sets, 45 cells. We also test whether correlation catches up after recalibration, and rerun Exp 59 path B under an item-clustered bootstrap. CPU only, no model calls, USD 0. Task PPCI-25 (absorbed). Run by Grok Bot for Brando Miranda.

## What was already seen before this file was written (disclosure)
- Full-data raw and calibrated skill, Pearson and Spearman for the 25 cells of Experiments 46/57 (ChaosNLI SNLI, MNLI-m, alphaNLI, DICES-350, DICES-990) and for the 20 cells of Experiment 86 (MHS, Wikipedia Toxicity, POPQUORN, MD-Agreement). This includes the fact that DICES and Wikipedia Toxicity have judges below the base rate with high correlation. H1 below is therefore a **synthesis of seen numbers**, not a confirmatory test.
- The Experiment 59 selection result (split-percentile intervals, Pearson selection, calibrated target only, five sets).
- **Not seen:** any agreement-stratified number; any selection result on the four Exp 86 sets; any selection result with Spearman selection, with an item-clustered bootstrap, with the as-is (raw) deployment target, with grouped inner folds plus that bootstrap, or with the temperature-only selector.

## Data (frozen, no new calls)
- Sets 1-5: frozen bundle `experiments/39_*/data/processed/study_a_bundle.npz` through `experiments/57_*/scripts/frozen.py`. Invalid outputs become uniform, and forecasts are floored at 1e-6. Each SNLI item is grouped with the other items that share its image.
- Sets 6-9: Experiment 86 forecasts in `experiments/86_*/api/forecasts/` (primary read: invalid outputs become uniform) and the label counts it joined (`labels.json`, not tracked; sha256 prefix recorded in `results/`).
- Scoring rule: Brier on the three NLI sets (nominal labels) and nRPS on the six ordinal sets, as in Experiments 57 and 86. Per-rating risk of forecast q on an item with human distribution h is the expected score of one random rating, which is unbiased.
- Judges: GPT-6 Astra, Claude Opus 5.5, Kimi K3, GLM 5.3, DeepSeek V4.1 Flash.

## Part 1: full-data synthesis (H1, descriptive)
For each cell we report the following, each with a 95% item-clustered bootstrap percentile interval (2,000 draws that resample groups with replacement):
- raw skill, `1 - S(q)/S(base)`, where base is the 5-fold cross-fitted pooled human marginal;
- 5-fold cross-fitted calibrated skill, using the Experiment 86 calibrator (multinomial affine map on log q, ridge 1e-3 toward identity);
- Spearman and Pearson between the judge's expected label value and the human mean label value.

**H1 (dissociation, synthesis).** Count the sets with at least one judge whose Spearman is 0.5 or higher and whose raw-skill interval lies entirely below 0. The validation claim is *supported* if this count is at least 2. We also report, per set, Kendall's tau between the judge ranking by Spearman and the ranking by raw skill. Across all 45 cells we report the Spearman correlation between a cell's Spearman and its raw skill.

## Part 2: agreement strata (H2, confirmatory, unseen)
- Item agreement is `a_i = max_k h_ik`. Items are split into within-set terciles by rank of a_i, with ties broken by item order after a seeded shuffle.
- The calibration cost of a judge in a stratum is `(mean S(q_raw) - mean S(q_cal)) / mean S(base)` over that stratum's items, using the cross-fitted q_cal and base from Part 1. Per stratum we also report raw skill and Spearman.
- **H2:** the median-judge calibration cost is larger in the low-agreement tercile than in the high-agreement tercile in at least 6 of 9 sets. A set counts as significant when the bootstrap interval of the median-judge difference (low minus high) lies above 0. Verdict: supported if the point direction holds in 6 or more sets; refuted if the opposite direction holds in 6 or more; otherwise mixed.

## Part 3: selection with few single ratings (H3, H4, H5; confirmatory, unseen except the Exp 59 cells as noted)
Per draw: assign the set's groups half to a pool and half to a test set. Draw n labeled items from the pool and one random human rating per item, drawn from that item's human distribution. Budgets n are 25, 50, 100 and 200, capped at the pool size.

Selectors:
- **A: correlation.** Pick the judge with the highest Spearman between its expected label value and the single ratings. Sensitivity A_P uses Pearson.
- **C: raw proper.** Pick the judge with the lowest raw per-rating proper risk on the labeled set.
- **B: Exp 59 path B rerun.** Pick the judge with the lowest 3-fold cross-validated calibrated proper risk, using the full calibrator, with inner folds grouped by group (the Exp 62 fix). Run on all nine sets.
- **B2 (new selector).** Same as B, but with a 1-parameter temperature calibrator, `q^(1/T)` renormalized, with T fitted by log loss on a bounded interval.

Deployment targets on the test items (scored with all ratings):
- **As-is.** The raw test risk of the chosen judge minus that of the best judge on the test items, divided by the base-rate test risk (pool marginal). This is regret in skill units.
- **Recalibrated.** The chosen judge is recalibrated on the labeled set with the full calibrator, as in Exp 59. Its calibrated test risk is compared with the best calibrated test risk, where every judge is calibrated on the same labeled set.

Uncertainty is an **item-clustered bootstrap**. Each of 100 replicates resamples groups with replacement, and each copy follows its original group into the pool or test set. Within each replicate we average over 10 random splits. Intervals are 95% percentile intervals over replicates of the mean paired difference, and point estimates are the mean over all 1,000 split draws per cell. Seeds: `SeedSequence([20261213, 92, set, n, rep])`.

**Primary budget n = 100.**
- **H4 (as-is deployment, decides the main hypothesis).** Let D_raw be the as-is regret of A minus that of C, so positive means proper selection is better. *Confirmed* if the interval lies above 0 in at least 5 of 9 sets. *Refuted* if it lies below 0 in at least 5 of 9. Otherwise *inconclusive*.
- **H3 (secondary: does correlation catch up after recalibration?).** Let D_cal be the recalibrated regret of A minus that of C. Proper selection is *better* if the interval lies above 0 in at least 5 of 9 sets. Correlation is *better* if it lies below 0 in at least 5 of 9. Otherwise correlation *catches up*: report the number of sets whose interval lies within [-0.01, +0.01] skill (1 point) as equivalent. The same rule applied to A minus B and A minus B2 is reported, as sensitivities.
- **H5 (Exp 59 path B rerun).** Exp 59's falsification of path B is *reproduced* if, at n = 25, the interval of the recalibrated regret of A minus that of B lies below 0 in at least 3 of the 5 Exp 59 sets under this bootstrap. The four Exp 86 sets are reported beside them.

## Main-hypothesis decision rule (fixed now)
- **CONFIRMED** if H1 is supported and H4 is confirmed.
- **REFUTED** if H4 is refuted, or if H1 is not supported.
- **INCONCLUSIVE** otherwise.

H3 is reported separately. It decides only the secondary claim and does not enter the main verdict.

## Not claimed
No new mathematical claim is made, so no Lean is needed. The Pearson identity and the Brier-gap results are already proved in Exp 90. Results are specific to these 5 judges at temperature 0 and these 9 sets.
