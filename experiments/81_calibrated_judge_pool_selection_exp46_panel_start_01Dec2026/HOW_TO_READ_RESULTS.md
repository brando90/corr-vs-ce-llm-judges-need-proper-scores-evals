# How to read the Experiment 81 results (12-01-2026)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/81_calibrated_judge_pool_selection_exp46_panel_start_01Dec2026/HOW_TO_READ_RESULTS.md>

**As of:** 12-01-2026. Written by Claude Opus 5.5 (`claude-opus-5-5`) in the Claude Code CLI, effort high (personal lane, `skampere2`).

## What one number means

One **draw** = one random group-disjoint split of a rating set's items into parts, then `n` labeled items drawn from the selection
pool `P`, with **one** human rating drawn per labeled item. Each **selection path** uses those `n` single ratings to choose one judge
from the pool. The chosen judge is then scored on the **held-out test items `T`** of the same split against **every** human rating of
those items (the unbiased per-sample proper risk; the test items never enter selection or calibration). Every cell averages
**200 draws** (`PROTOCOL.md` Section 4.2).

- **Which data.** Held-out test items only (`T`, about half of the items in Regimes R1/R2: 75 of 150 on `ChaosNLI`/`DICES`, 8 of 15
  articles = 128 of 240 summaries on `SummEval`; about 35 percent in R3: 53 of 150 and 80 of 240). Items, not raters, are split; on
  `SummEval` all 16 summaries of a source article stay together. The ratings and the judge forecasts were seen in earlier experiments
  (23, 28, 46, 59): this is a retrospective re-analysis of frozen data (prior exposure declared in `PROTOCOL.md` Section 2).
- **Which judges.** Regime R1: all 17 judges on `ChaosNLI`/`DICES` (5 frontier + 12 local), all 7 on `SummEval` (`G-Eval GPT-4` + 6 local
  native), including the 100 percent invalid `llama3.2-1b|verbalized` (uniform forecast; undefined correlation = minus infinity).
  Regime R2: drops the 2 local verbalized entries with an overall invalid rate of at least 25 percent (15 judges; `SummEval` unchanged).
  `R2n` (descriptive): 5 frontier + 6 local native (11 judges). Regime R3: the R2 pool, every judge pre-calibrated on a disjoint 30
  percent `precal_pool`; `R3full` (descriptive): the same with the R1 pool.
- **Which paths.** `path_A` = Pearson correlation of the forecast mean with the single ratings, then recalibrate the winner on the `n`
  ratings; `path_B` = lowest 3-fold group cross-validated calibrated proper risk, then recalibrate; `path_C` = lowest raw proper risk,
  then recalibrate; `path_C_uncal` = the same winner without recalibration; `path_D` = highest individual-rating accuracy, then
  recalibrate; `path_E` = Spearman, then recalibrate; `random_pick` = a uniformly random judge, then recalibrate. In R3, `|nocal` = the
  winner's pre-calibrated forecast is used as is, and `|pooled` = the winner is refitted on the pooled `precal_pool` + `n` ratings.

## Metrics (all on held-out test items, items weighted equally)

| column | definition | range, direction | reference value |
|---|---|---|---|
| `nrps` | ranked probability score (RPS) divided by K - 1, expected over the item's own ratings; on nominal SNLI/MNLI-m a diagnostic in the order contradiction, neutral, entailment | [0, 1], lower better | the base rate's test risk is `mean_base_risk_T` on the ordinal sets |
| `ce` | cross-entropy (individual-rating log loss), nats, forecasts floored at 1e-6 | [0, 13.8], lower better | uniform forecast: ln 3 = 1.099 (K = 3), ln 5 = 1.609 (K = 5) |
| `tvd` | total variation distance, `0.5 sum_r abs(q(r) - p_hat(r))` against the item's empirical rating histogram; a sparse-histogram diagnostic, not a proper score | [0, 1], lower better | 0 only for a forecast equal to the histogram |
| `brier` | multiclass Brier score `sum_k (q_k - 1{y = k})^2`, expected over the item's ratings | [0, 2], lower better | primary on SNLI, MNLI-m, alphaNLI |
| `regret_skill_pts` | 100 x (primary test risk of the chosen judge - primary test risk of the calibrated test oracle) / primary test risk of the pool's base-rate forecast | 0 = picked the oracle; lower better; can be negative only for `path_C_uncal` | `random_pick` row of the same cell |
| `spearman`, `pearson` | rank and linear correlation of the forecast mean with the human mean rating over test items; undefined for a constant forecast (count in `cells.csv`) | [-1, 1], higher better | - |
| `ind_accuracy` | expected agreement of the forecast's mode with one random human rating (forecast ties split) | [0, 1], higher better | - |
| `top1_agreement` | agreement of the forecast's mode with the human majority (ties split on both sides) | [0, 1], higher better | - |
| `share_oracle_picked` | share of draws in which the path chose the calibrated test oracle | [0, 1], higher better | 1 / pool size for `random_pick` |

The **primary proper score** is matched to the label encoding: Brier on `ChaosNLI` (nominal / binary), normalized RPS on `DICES` and
`SummEval` (ordinal). The **oracle** is the pool judge with the lowest primary test risk after the same calibration (R1/R2: calibrated on
the same `n` ratings; R3: the same variant). Regret is in **skill points**: 10 points = 0.10 of the base rate's risk.

## Differences, intervals and tests

- `families.csv` rows are **X minus Y** in regret (skill points), paired on the same draws. **Negative = X (the first-named path)
  better.** Example: F1 `path_C` minus `path_A` = -2.0 means raw proper-score selection had 2.0 skill points less regret than
  Pearson-then-calibrate.
- **Primary (confirmatory) interval and p-value:** paired percentile bootstrap over the 200 splits (B = 4,000; resampling unit = split);
  two-sided `(r + 1)/(B + 1)` p-value; Holm-Bonferroni inside each family F1 to F6 (142 tests). A **formal win** ("beats",
  `winner` column) = lower mean primary score and regret, Holm p < 0.05, interval excluding zero.
- **Secondary interval** (outer group bootstrap, 4,000 draws per cell; resamples items or articles, then runs one split): `S-a` =
  percentiles of single replications (includes split and label noise, so it is wide by construction); `S-b` = interval for the mean
  from the variance decomposition in `ANALYSIS_DECISIONS.md` D4. Missing when fewer than 1,000 outer draws completed (all `SummEval`
  R3 cells: a resample has too few distinct articles for the 30/35/35 split).
- The intervals are over splits and label draws of **this** item set; the secondary layer adds item resampling. Neither covers other
  judges, other datasets or other calibrator families.

## How the judge was chosen

The search space is the fixed finite pool (7 to 17 frozen judges; no training). Each path's objective is computed on the `n` single
ratings only, and the choice is exhaustive over the pool (the argmax / argmin is exact; ties go to the first judge in the fixed pool
order). Recalibration is a multinomial logit on `[log q, 1]` (ridge 1e-3 toward the identity) fitted by L-BFGS-B from the identity
start (`judge_scores.fit_calibrator`); its objective is convex, so the fit is the optimum up to the optimizer's tolerance.

## Files

`results/families.csv` (the 142 confirmatory tests), `results/hypotheses.json` (decisions), `results/cells.csv` (every regime x set x
budget x path, all metrics with 95 percent intervals), `results/pairs.csv` (every within-cell path pair, primary and secondary
intervals), `results/draws_primary.csv.gz` (every draw), `results/summary_tables.md` (generated tables), `results/pins.json` (input
SHA-256 checks), `results/run_manifest.json`, `figures/*.png` and `figures/figure_values.csv`.
