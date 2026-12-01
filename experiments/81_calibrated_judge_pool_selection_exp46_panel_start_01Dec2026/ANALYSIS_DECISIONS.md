# Experiment 81: implementation decisions for details `PROTOCOL.md` leaves open (12-01-2026)

**As of:** 12-01-2026, 13:40 PST. Written **before** the first real-data run of `scripts/run_exp81.py`, after the input pins were checked
(`scripts/verify_pins.py`, 29 of 29 pass, `results/pins.json`) and after only these label-free or label-count facts were looked at:
group counts per set (every `ChaosNLI`/`DICES` subset item is its own group, 150 groups per set; `SummEval` has 15 articles x 16
systems), ratings per item, and the invalid-output rate per judge. No selection, regret or judge score was computed before this file.
`PROTOCOL.md` (committed in `e092800`) is not edited; where the two differ, `PROTOCOL.md` wins and the difference is reported in
`results.md`.

Author: Claude Opus 5.5 (`claude-opus-5-5`) in the Claude Code CLI, effort high (personal lane, `skampere2`).

## D1. Data and pools

- Items: the `150`-item subsets of `experiments/46_*/subset_ids.json` for `ChaosNLI` SNLI/MNLI-m/alphaNLI and `DICES-350/990`
  (labels from the rebuilt Experiment 28 `labels.json`), and the `240`-item `SummEval` subsets (labels and the `G-Eval GPT-4` 20-sample
  histogram from the rebuilt Experiment 23 `summeval_*.npz`). Every forecast is floored with `judge_scores.floor_probs` (1e-6), as in
  Experiment 46. Invalid outputs are already stored as the uniform forecast in the frozen files (`invalid_uniform`); they are kept.
- Groups: `labels.json` `group` (SNLI image id; the item id elsewhere) and the source article on `SummEval`.
- Pool order (fixes ties, as Experiment 59 Amendment A1 (i)): the 5 frontier judges in the order `gpt-6-astra`, `claude-opus-5-5`,
  `kimi-k3`, `glm-5.3`, `deepseek-v4.1-flash`, then the local judges sorted by name; on `SummEval`, `g-eval-gpt-4|sampled20` then the 6
  local `native` judges sorted by name.
- R1: 17 judges (`ChaosNLI`/`DICES`), 7 (`SummEval`). R2: drops every local entry whose overall invalid rate in
  `experiments/46_*/qa/forecast_qa.json` is `>= 0.25` (read by the script, not typed in); the check asserts that exactly
  `llama3.2-1b|verbalized` and `qwen2.5-0.5b|verbalized` are dropped. Frontier judges are kept (their overall invalid rates are 0 to
  7.1 percent). R2 on `SummEval` equals R1 (all 7 judges are valid), but runs with its own pre-registered R2 seeds, so its draws differ.
- R2 native-only + frontier sub-table (`R2n`, 11 judges, `ChaosNLI`/`DICES` only; descriptive, in no family): uses the R2 seeds, so its
  splits, labeled items and single ratings are identical to R2's; only the pool differs.
- R3 candidate pool: the R2 valid pool (15 / 7 judges), because every confirmatory family other than F3 is in R2 and `PROTOCOL.md` does
  not name the R3 pool. A descriptive sensitivity `R3full` reruns R3 on the full R1 pool (17 / 7 judges) with the R3 seeds (identical
  splits and ratings), primary layer only, in no family.

## D2. Splits, labels and paths

- RNG order inside one draw (from the pre-registered `SeedSequence([20261201, 81, 1, regime_idx, set_idx, n_idx, draw_idx])`):
  (1) permutation of the sorted unique groups; (2) R3 only: one rating per `precal_pool` task; (3) the labeled tasks `L`
  (`rng.choice(P, n, replace=False)`); (4) one rating per task of `L`, uniform over that task's ratings; (5) the `path_B` fold
  permutation; (6) the `random_pick` index. Seeds do not depend on the worker count.
- R1/R2 split: `floor(G/2)` groups to the pool `P`, the rest to the test set `T` (Experiment 59 Amendment A1 (iv)).
- R3 split: `round_half_up(0.30 G)` groups to `precal_pool`, `floor(0.35 G)` to the selection pool `P`, the rest to `T`
  (G = 150: 45/52/53; G = 15: 5/5/5, matching the counts in `PROTOCOL.md`). Small-part rule: a draw with fewer than 5 groups in any
  part is skipped and counted as missing (never replaced).
- If `n > |P|` (only possible in the secondary layer) the cell uses `n_used = |P|`, and the count of clipped draws is reported.
- Single ratings: the rating is drawn uniformly from the task's human ratings (equivalently from its rating histogram).
- Selection statistics on `L` (`y_L` = rating index 0..K-1; `mu_q = q @ [0..K-1]`): `path_A` Pearson of `mu_q` with `y_L`;
  `path_E` Spearman (Pearson of average ranks); undefined correlation (constant `mu_q` or constant `y_L`) is minus infinity (Experiment
  59 A1 (i)). `path_C` raw risk of the floored forecast under the matched primary rule with one-hot `y_L`. `path_D` individual-rating
  accuracy `mean_i w_mode(q_i)[y_i]` (forecast ties split evenly). `path_B` group-grouped 3-fold CV: the unique groups of `L` are
  permuted and assigned `position mod 3`; each fold's items are scored by `judge_scores.fit_calibrator` fitted on the other folds; if
  `L` has only 2 unique groups, 2 folds are used; with 1 unique group the CV risk is replaced by the raw risk (counted as
  `path_B_fallback`). Ties and all-undefined statistics go to the first judge in pool order (`np.argmax` / `np.argmin`).
- R1/R2 final forecast of every path: the winner recalibrated on all of `L` (`fit_calibrator`, ridge 1e-3), evaluated on all ratings of
  `T`; `path_C_uncal`: the raw winner of `path_C`. The calibrated test oracle is the judge with the lowest primary test risk after
  calibration on `L`.
- R3: each judge is pre-calibrated on `precal_pool` (one rating per task); selection uses the pre-calibrated forecasts on `L`. Two
  evaluation variants: `nocal` (the winner's pre-calibrated forecast, no post-selection recalibration; F3 compares `path_C` and
  `path_A` in this variant) and `pooled` (the winner refitted from its raw forecasts on the pooled `precal_pool` + `L` single ratings).
  Each variant's oracle is the best judge on `T` under that same variant. `path_B` in R3 runs its inner 3-fold CV recalibration on top of
  the pre-calibrated forecasts. `path_C_uncal` is not separate in R3 (it equals `path_C` `nocal`).
- Regret: `(S_T(path) - S_T(oracle)) / S_T(base_rate_P)`, with `base_rate_P` the floored histogram of all ratings of the items of `P`
  (the R3 selection pool), as in Experiment 59; reported as skill points (`100 x regret`). `path_C_uncal` regret is measured against the
  calibrated oracle and can be negative.

## D3. Held-out metric panel of the chosen judge (on `T`, every rating, items weighted equally)

`nRPS` (ordinal ranked probability score / (K - 1); on nominal SNLI/MNLI-m it is computed in the fixed label order
contradiction, neutral, entailment and labeled diagnostic; on binary alphaNLI it equals Brier / 2), `CE` (nats, floor 1e-6), `TVD`
(`0.5 sum_r |q(r) - p_hat(r)|`), multiclass `Brier`, `regret_skill_pts`, `Spearman` and `Pearson` of `mu_q` with the human mean rating
over `T` items (undefined on a constant forecast; reported as the mean over defined draws with the count of undefined draws),
`ind_accuracy` (`sum_r w_mode(q)(r) p_hat(r)`), `top1_agreement` (`sum_r w_mode(q)(r) w_mode(p_hat)(r)`), `share_oracle_picked`.

## D4. Uncertainty, tests and decisions

- Primary layer: `judge_scores.boot_weights(R_completed, 4000, SeedSequence([20261201, 81, 0, regime_idx, set_idx, n_idx]))`, one
  weight matrix per cell shared by every path (paired). Interval: percentile 95 percent of the bootstrap mean. p-value: two-sided
  `judge_scores.boot_p` (`2 min((1 + #{d <= 0}), (1 + #{d >= 0})) / (B + 1)`). Test statistic: per-draw regret difference.
  "Beats": lower mean primary held-out score AND lower mean regret AND Holm p < 0.05 AND interval excluding 0 (a disagreement between
  the two point signs would be reported; with one normalizer per draw they can differ only through the normalizer).
- Holm-Bonferroni inside each family F1 to F6 exactly as listed in `PROTOCOL.md` Section 5 (28, 28, 21, 28, 16, 21 tests).
- Secondary layer (`B_outer = 4000` per `(regime, set, n)` cell, `SeedSequence([20261201, 81, 2, regime_idx, set_idx, n_idx,
  outer_idx])`): groups are resampled with replacement; the distinct drawn groups are split (copies of a group stay together and act
  as separate tasks with the same human ratings); one split and one labeled draw are run exactly as above. `PROTOCOL.md` does not say how
  the interval is formed from the outer draws, so two are reported, both fixed now:
  (S-a) "single-replication interval": the 2.5 and 97.5 percentiles of the 4,000 outer paired differences (the literal two-stage
  bootstrap with one inner replicate; it includes split and label noise of a single experiment, so it is wider than an interval for
  the mean);
  (S-b) "item-sampling interval for the mean": `mean_primary +- 1.96 sqrt(max(0, Var_outer - Var_inner) + Var_inner / R)`, where
  `Var_outer` is the variance of the outer differences, `Var_inner` the variance of the per-split differences of the primary layer and
  `R` its number of completed draws (variance decomposition: outer variance = item-sampling variance + split/label variance).
  The robustness check of Section 5 (secondary interval includes zero where the primary excludes it) is reported for both. A cell with
  fewer than 1,000 completed outer draws gets no secondary interval and is listed as missing (expected for `SummEval` R3, where a
  resample has about 9.5 distinct articles and the 30/35/35 split then leaves fewer than 5 articles in a part).
- Hypothesis decisions (from the primary layer only):
  H81-1 = (point count of R2 settings with mean regret `path_C` < `path_B`) >= 18 AND (F4 settings where `path_C` beats `path_B`) >= 10
  AND (F6 settings where `random_pick` beats `path_C`) = 0.
  H81-2 = (F1 settings where `path_C` beats `path_A`) >= 14 (the formal "beats"; the point count is reported beside it).
  H81-3 = (point count of R3 settings with mean regret raw-proper-score selection < Pearson selection, `nocal`) >= 12 AND (F3 settings
  where it beats Pearson selection) >= 6.
  H81-4 = (F5 point count with mean regret `path_C` < `path_D`) >= 12 (the Holm-significant count reported beside it).
  Verdict precedence: (1) failure if H81-2 and H81-3 both fail; else (2) success for Mechanism M1 if H81-1 holds AND (H81-2 or H81-3)
  AND F1 does not contain Holm-significant wins in both directions; else (3) mixed / inconclusive. The verdicts under the other readings
  of the overlapping clauses are also printed.

## D5. Determinism and compute

`OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS` and `MKL_NUM_THREADS` are set to 1 before numpy is imported. Outputs are written with
fixed formatting (10 significant digits); compressed per-draw files use gzip with `mtime=0`. The full run is executed twice, with
`--workers 1` and `--workers 8`, and every output file is compared by SHA-256. CPU only, `CUDA_VISIBLE_DEVICES=""`, the four provider
API keys unset, no model calls.
