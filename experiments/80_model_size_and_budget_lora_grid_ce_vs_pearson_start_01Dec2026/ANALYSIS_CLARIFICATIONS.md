# Experiment 80 — Analysis Clarifications and Deviations (12-01-2026)

**As of:** 12-01-2026, 14:55 PST. Written **before** any Experiment 80 held-out test score was computed or looked at (only a
smoke test of the scorer on one draw of `qwen3_0p6b` / `chaos3` had been run, to check that the code executes). `PROTOCOL.md` is
not altered. This file resolves points that `PROTOCOL.md` leaves open and records every deviation from it, so that the
analysis choices are fixed before the results are seen. Executed by Claude Opus 5.5 (Claude Code CLI, personal lane, effort high).

## A. Deviations from PROTOCOL.md (host facts that differed)

1. **GPU.** `PROTOCOL.md` names GPUs 3 and 4. A live `nvidia-smi` check at 14:33 PST on 12-01-2026 showed GPUs 3 and 4 busy
   (12–16 GB used, 3–4 compute processes each, other users) and **GPU 0** (`GPU-4a898d48-860a-9abc-bda7-59057400018e`,
   A100-SXM4-80GB) at 0 MiB with no compute apps. All Experiment 80 GPU work runs on GPU 0, pinned by
   `CUDA_VISIBLE_DEVICES=0` and re-checked immediately before each launch. `scripts/run_queue_exp80.py` may add another
   skampere1 GPU only if it sees that GPU at 0 MiB with no compute apps in two checks at least 5 minutes apart (GPU 2 is never used).
2. **Bundle bytes.** Rebuilding the bundle with Experiment 29's unchanged `prepare_exp29_bundle.py` (all 8 raw-file SHA-256
   pins pass; the Experiment 24 HelpSteer2 SHA-256 assertion passes) gives `exp29_bundle.json` SHA-256
   `a04287e74fca03c97bf600d112540fc9d953eba17b1619068dd443737dc5ebca`, not the pinned `301869bb...`; the rebuilt
   `data_manifest.json` differs from the pinned one only in that `prepared_bundle_sha256` line (every split count, group count
   and LOVO value is identical). The same bytes come out under numpy 2.2.6 and numpy 1.26.4. A semantic check
   (`scripts/verify_bundle_semantics_exp80.py`) recomputes Experiment 29's `uniform`, `training_histogram` and
   `all_dev_histogram` baselines from the rebuilt draws for every study and budget in Experiment 29's `scores.csv` and
   reproduces all `324` archived values exactly (max abs difference `0.0`). These baselines depend on the train / val / cal
   orders, the sampled votes and the held-out test histograms and slices, so the draws and splits used here are the ones
   Experiment 29 used. The byte difference was not explained; it is reported, not hidden.
3. **Reuse of archived predictions.** `PROTOCOL.md` *allows* (does not require) reusing archived Experiment 24/25/29 arrays for
   `qwen3_4b` and `llama31_8b` after a draw-0 parity test. All `112` settings are trained fresh on one harness and one GPU type,
   so no cell mixes A4000 and A100 runs or two harnesses (Experiment 29's own HelpSteer2 parity check against Experiment 24
   found max abs probability differences of `0.48`, so archive arrays are not interchangeable). The archives are compared to
   the fresh runs as a parity diagnostic only.
4. **Llama-3.2 chat template.** It inserts today's date through `strftime_now`; Experiment 80 passes
   `date_string="26 Jul 2024"` (the template's own fallback, and the value Llama-3.1's template always uses), so prompts do
   not depend on the run date. For Llama-3.1 this leaves the rendered prompt unchanged.
5. **Calibrator convergence.** Experiment 29 aborted the run if an L-BFGS-B calibrator ended with gradient norm `>= 1e-6`.
   Experiment 80 keeps the fitted map, flags it in `calibration_logs.csv` (`converged = False`) and counts the flags in
   `scoring_meta.json`, so no setting is dropped.
6. **Pearson runs with no defined batch.** Experiment 29 asserted a nonzero weight change. Experiment 80 records
   `zero_weight_delta` and the undefined-Pearson batch count for every run instead of aborting; such runs stay in all denominators.

## B. Resolved details (fixed before scoring)

1. **p-values.** "Two-sided `(r+1)/(B+1)`" is implemented as `r = #{b : |D*_b - D_hat| >= |D_hat|}` over the `B = 4,000`
   crossed-bootstrap replicates `D*_b` (centered percentile bootstrap test), minimum `1/4001`. The doubled one-sided form
   `2 (min(#{D* <= 0}, #{D* >= 0}) + 1)/(B + 1)` has minimum `2/4001 = 5.0e-4`, larger than the first Holm threshold
   `0.05/112 = 4.46e-4`, so under it no F1, F2 or F4 test could ever be rejected; it is not used.
2. **Bootstrap.** Per panel, `rng = default_rng(SeedSequence([20261201, 80, suite_id]))`; first the group counts
   `multinomial(G, 1/G)` (`4,000 x G`), then the draw weights `multinomial(5, 1/5)/5` (`4,000 x 5`). A replicate of an
   item-equal mean is `sum_d w_d sum_g c_g S_{d,g} / sum_g c_g n_g` (ratio estimator, as in Experiment 29's crossed bootstrap).
   The same replicates are used for every model, budget and method of a panel, so all contrasts and slopes are paired.
   95% intervals are percentile intervals.
3. **"Beats"** as `PROTOCOL.md` Section 5: lower point score, Holm-adjusted `p < 0.05` within the family, and the 95% interval
   of `S(Y) - S(X)` excluding zero.
4. **F3 slope.** `P` = exact parameter count from the loaded state dict (`p_exact` in `results/sanity/*.json`), slope of
   `Delta = S(pearson_X) - S(ce_X)` on `log10 P` by ordinary least squares over the `15` points (`5` Qwen3 sizes x budgets
   `64, 256, 1024`), in score units per decade of parameters.
5. **H80-1 counting.** "At least 4 of 5 Qwen3 sizes on each of `chaos3`, `dices3`, `hs2`" at `B_total in {256, 1024}` is
   required **separately for each (suite, budget)** pair (6 pairs). The `B = 64` clause counts the `20` (Qwen3 size x suite)
   settings over all four suites.
6. **Success rule.** A (Qwen3 size, suite, budget) cell is a win if the F2 contrast beats **or** the F4 contrast beats; a size
   counts if it wins in at least `3` of its `6` cells (`chaos3`, `dices3`, `hs2` x `256, 1024`); success needs H80-1 and at
   least `3` counting sizes including `qwen3_8b` or `qwen3_14b`.
7. **Failure / qualification rule.** Evaluated at `B_total in {256, 1024}`: a suite qualifies if at both `qwen3_8b` and
   `qwen3_14b` and both budgets the F2 contrast has `|Delta_hat| < 0.003` and Holm `p >= 0.05`; the rule fires if H80-1 holds
   and at least `3` of `4` suites qualify. Per-budget detail is reported either way.
8. **H80-3 surface.** `N = B_total`; `P` in billions (exact count); per suite and method the `20` point risks are fitted as
   `L - L_floor = c_inf + a_N N^-beta_N + a_P P^-beta_P` with `c_inf, a_N, a_P >= 0` and `beta in [0, 3]` (multi-start bounded
   least squares, `9` starts). A beta whose amplitude is `<= 1e-9` counts as `0`. "95% CI > 0" = the 2.5% bootstrap quantile of
   beta (refitted on every crossed-bootstrap replicate, with the floor recomputed on the same resampled groups) is `> 0`.
   Relative RMSE = surface RMSE divided by the mean observed excess risk `L - L_floor` (the quantity the law models); RMSE
   divided by the mean risk is also reported. `pearson_raw` "violates monotonicity" if any point risk increases from one
   Qwen3 size to the next larger one at a fixed budget, or from one budget to the next larger one at a fixed size. `L_floor`
   for H80-3 is LOVO (as `PROTOCOL.md` H80-3 states); the U-statistic Bayes floor fit is reported as the sensitivity analysis.
9. **H80-4 counting.** A suite counts if (a) `llama31_8b` has lower point primary risk than `llama32_3b` for both `ce_raw`
   and `ce_logit_cal` at both `B_total = 256` and `1024`, and (b) `ce_raw` beats `pearson_raw` (F1) at both sizes and both
   budgets; H80-4 needs at least `3` of `4` suites.
10. **Labels used.** Raw trained judges use train + val ratings (`0.75 B_total`); `scalar_cal` / `logit_cal` add `cal_pool`
    (`1.00 B_total`); F4 compares `ce_raw` and `pearson_logit_cal` at the same `B_total`.
11. **Validation selection.** `chaos3` and `alpha2` select by validation Brier, `dices3` and `hs2` by validation nRPS (each
    against the one sampled validation vote per item, which is the unbiased per-sample score). Ties within `1e-10` go to the
    smaller learning rate, then the earlier step (Experiment 29's rule). On `chaos3` the validation-nRPS choice is also saved
    (`*_rpssel`) for the Experiment 29 parity check only.
12. **Calibration λ selection.** Unchanged from Experiment 29: 4-fold cross-validation on `cal_pool` by the fold RPS, on every
    suite (this includes unordered `chaos3`, as in Experiment 29).
