# How to read the Experiment 78 results (12-01-2026)

**As of:** 12-01-2026. Applies to every file in `results/` and `figures/` of this folder.

## Which data

- **Everything is held-out test data.** No number in `results/` is computed on the ratings used to fit or select a judge.
  - **S1 (UNT homework, Experiment 26 judges):** leave-one-assignment-out. Each of the 10 homework assignments (16 student
    answers, 2 human grades each) is the test fold once; training ratings are drawn from the other 9 assignments (144 answers),
    200 random draws per fold (Experiment 26 seeds).
  - **S2 (ChaosNLI SNLI / MNLI-m / alphaNLI, DICES-350 / 990, Experiment 28 judges):** 5 folds over prompt/image groups (no group
    in two folds; Experiment 28 seeds), 200 training draws per fold; the test fold's items are scored against all of their
    human ratings (about 100 on ChaosNLI, 69-123 on DICES).
  - **S3 (LoRA judges of Experiments 24, 25, 29):** the fixed held-out test set of Experiment 29 (713 ChaosNLI items in 659 groups,
    412 alphaNLI, 300 DICES, 1,038 HelpSteer2 responses in 519 prompts), 10 training draws per budget.
- **Prior exposure:** all five public rating sets and the UNT homework set were analysed in Experiments 21 to 76, and the judges'
  forecasts and LoRA predictions are frozen archives from earlier experiments. No unseen prospective ratings are used. See the
  caveats at the end of `results.md`.

## Which metric

| name | definition | range / units | better |
|---|---|---|---|
| normalized ranked probability score (nRPS) | RPS divided by K-1: mean over the K-1 thresholds of (forecast CDF minus 1{rating <= threshold})^2 | 0 to 1 | lower |
| cross-entropy (CE) | -log q(rating), forecast floored at 1e-6 (q <- (1-K*1e-6) q + 1e-6) | nats, 0 to 13.8 | lower |
| total variation distance (TVD) | 0.5 * sum_r abs(q(r) - p_hat(r)) against the item's empirical rating distribution | 0 to 1 | lower |
| multiclass Brier | sum_r (q(r) - 1{rating = r})^2 | 0 to 2 | lower |
| Spearman, Pearson | correlation across held-out items between the forecast mean and the human mean rating | -1 to 1 | higher |
| ind. accuracy | expected individual-rating accuracy: probability that the forecast mode equals one random human rating (ties split) | 0 to 1 | higher |
| top-1 agreement | forecast mode equals the human majority label (ties split) | 0 to 1 | higher |
| mean bias | mean over items of forecast mean minus human mean | rating units | 0 ideal; positive = lenient |

nRPS, CE and Brier are reported as the unbiased per-sample individual-rating risk: each item's expected score over its own human
ratings, averaged equally over items. **The primary score is matched to the label encoding:** multiclass Brier (with CE beside it)
on unordered ChaosNLI SNLI / MNLI-m and binary alphaNLI; nRPS on ordinal UNT, DICES and HelpSteer2. nRPS on the unordered NLI sets
is a diagnostic only. Reference values: the `uniform` and `train_hist` (add-0.5 smoothed histogram of the training ratings) rows of
the score tables, and `base_raw` (the untrained base model) in S3.

## What is subtracted

Every difference subtracts the **same metric on the same held-out items**: `delta_comparator_minus_target` = score of the
comparator judge minus score of the target judge (the CE-trained or CE-fitted judge). **Positive means the CE judge is better**
for losses. Method names say how a judge was trained or chosen:

- `ce_fit` / `pearson_fit` / `matched_proper_fit` (S1, S2): the transform among 27 fixed temperature/shift/curvature transforms of
  the frozen frontier-judge forecast that minimizes training CE / maximizes training Pearson / minimizes the training matched
  proper score, on B human ratings. Exhaustive search over 27 candidates, ties to the transform closest to identity; when every
  Pearson value is undefined (constant ratings), Pearson falls back to the identity transform and the draw is counted in
  `pearson_select_fallback_draws`.
- `pearson_4bin_cal`: Pearson-selected transform, then Experiment 28's 4-quantile-bin add-0.5 histogram on the same B ratings.
- `pearson_logit_cal_sameB`: Pearson-selected transform, then a continuous ridge-regularized multinomial-logit map of its expected
  score (lambda 0.2, L-BFGS-B; convex, so the optimum is unique) fitted on the same B ratings (both stages see all B).
- `pearson_logit_cal_splitB`: Pearson selection on the first half of the drawn tasks, calibration on the disjoint second half; at
  fewer than 4 tasks it equals `sameB` and is counted in `splitB_n_lt_4_draws`.
- S3: `ce_raw`, `pearson_raw`, `rps_raw` are LoRA judges trained by that objective (checkpoint chosen on validation RPS in
  Experiment 29), using 0.75 b_total human ratings (train + validation pools). `*_logit_cal` / `*_scalar_cal` add Experiment 29's
  (K+2)-parameter / 1D calibrator fitted by CE on the calibration pool (4-fold CV over lambda in {0.05, 0.2, 1, 5}), using
  1.00 b_total ratings. E1 = `ce_logit_cal` vs `pearson_logit_cal` (equal 1.00 b_total); E2 = `ce_raw` (0.75 b_total) vs
  `pearson_logit_cal` (1.00 b_total); F5 = `ce_raw` vs `pearson_raw` (equal 0.75 b_total).

The LoRA results reflect the Experiment 29 optimizer (AdamW over a learning-rate grid, checkpoint selection on validation RPS),
start (the pretrained instruct model) and budget; they are not guaranteed optima.

## Uncertainty

- 95% percentile intervals of the paired difference from a cluster bootstrap with 4,000 draws: S1 resamples the 10 homework
  assignments; S2 resamples prompt/image groups; S3 resamples training draws and test groups (crossed, Experiment 29's estimator).
- p-values: two-sided, `min(1, 2 (min(#{Delta_b <= 0}, #{Delta_b >= 0}) + 1) / 4001)`. Holm-Bonferroni within each of the five
  pre-declared families F1-F5 (766 tests). "Beats" = positive point difference, Holm p < 0.05 and the interval excluding 0.
- Secondary columns: `t9_lo`, `t9_hi` (S1, Experiment 21/26 overlap-adjusted paired t interval over the 10 folds);
  `tests_s2_rater_resampling.csv` (S2, groups plus multinomial resampling of each item's human ratings). Secondary tests carry a
  Holm adjustment within the secondary set only and decide nothing.

## Files

| file | contents |
|---|---|
| `results/summary_tables.md` | hypothesis outcomes, family win counts, absolute score tables (generated) |
| `results/hypotheses.json` | the mechanical H78-1 to H78-4 evaluation and the overall decision rule |
| `results/tests.csv` | every paired test (family, hypotheses tag, delta, interval, raw and Holm p, beats flags) |
| `results/scores_s1.csv`, `scores_s2.csv`, `scores_s3.csv` | absolute held-out metrics per setting and method, with labels used, undefined-correlation draw counts, Pearson fallback counts, calibrator convergence counts |
| `results/e2_interpolation.csv` | E2 at equal actual human-rating counts (log-linear interpolation, secondary) |
| `results/draw_counts.csv` | draws per archive, budget and objective, read from the `.npz` key names |
| `results/input_sha256.json`, `exp29_bundle_equivalence.json` | input verification receipts |
| `results/parity_check.json` | agreement of this re-implementation with the committed Experiment 26 and 28 numbers |
| `figures/fig1`-`fig4` | difference curves (S2, S1, S3) and the H78-4 scatter |
