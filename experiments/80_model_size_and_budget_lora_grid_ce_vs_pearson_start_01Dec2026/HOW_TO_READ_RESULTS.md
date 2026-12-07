# How to Read Experiment 80 Results (12-01-2026)

**As of:** 12-01-2026. Applies to `results.md`, `results/tables_main.md`, `results/tables_full.md`, `results/scored/*.csv`,
`results/hypotheses.json` and `figures/*.png`.

## Which data

- **Held-out test sets** (never used for training, checkpoint selection or calibration): `chaos3` `713` items / `659` groups
  (ChaosNLI SNLI + MNLI-m, `100` votes per item; also split into its `chaos3_snli` and `chaos3_mnli` halves, descriptive only),
  `alpha2` `412` / `412` (ChaosNLI alphaNLI, `100` votes), `dices3` `300` / `300` (DICES-350 + DICES-990, `70`–`123` votes),
  `hs2` `1,038` / `519` prompt groups (HelpSteer2 helpfulness, `2`–`5` votes, `3,610` in total). Splits are group-disjoint (Experiment 29 bundle).
- **Training data:** `B_total` human ratings at one rating per item: `B/2` train items, `B/4` validation items (checkpoint
  selection), `B/4` calibration items (`cal_pool`, used only by `scalar_cal` / `logit_cal`). Draws `0..4` of the `10` stored
  draws (different item orders and sampled votes).
- **Prior exposure:** the same splits and draws were used by Experiments 24, 25 and 29 with `Qwen3-4B-Instruct-2507` and
  `Llama-3.1-8B-Instruct`, whose held-out results were seen before this protocol was written. The other five checkpoints
  had never been trained or evaluated on these suites.

## Which metric

All scores are losses on the held-out test set, **lower is better**, averaged equally over items, then over the `5` draws.
Every forecast `q` is floored `q <- (1 - K 1e-6) q + 1e-6` and scored against each item's full human rating histogram
`p_hat` (the expected score of one random human rating, an unbiased per-sample proper risk).

| Metric | Definition | Range | Role |
|---|---|---|---|
| ranked probability score (RPS), normalized: nRPS | `(K-1)^-1 sum_{r<K-1} (F_q(r)^2 - 2 F_q(r) F_p(r) + F_p(r))` | `[0, 1]` | primary on ordinal `dices3`, `hs2` |
| cross-entropy (CE) | `-sum_r p_hat(r) log q(r)`, nats | `[0, 13.8]` | secondary |
| total variation distance (TVD) | `0.5 sum_r abs(q(r) - p_hat(r))` | `[0, 1]` | sparse-histogram diagnostic, not proper |
| Brier (multiclass, unbiased per-sample) | `sum_r (q(r)^2 - 2 q(r) p_hat(r)) + 1` | `[0, 2]` | primary on unordered `chaos3` and binary `alpha2` |
| Spearman, Pearson | rank / linear correlation of the forecast mean `sum_r r q(r)` with the human mean | `[-1, 1]`, higher better | scalar diagnostics |
| ind_accuracy | probability that the forecast's mode equals one random human rating | `[0, 1]`, higher better | diagnostic |
| top1_agreement | agreement of the forecast's mode with the human modal label (ties split) | `[0, 1]`, higher better | diagnostic |
| mean_bias | mean of (forecast mean minus human mean), in label units | signed, `0` best | diagnostic |

**Reference values** per suite (in `results.md` and `results/tables_main.md`): the human leave-one-vote-out (LOVO) floor
(each held-out vote scored against a `+0.5`-smoothed forecast built from the item's other votes; upward-biased), the unbiased
U-statistic Bayes floor (Brier, nRPS), the uniform forecast, the training-vote histogram and the untrained base model.

## What is subtracted

Every difference subtracts **the same metric on the same test items and draws** for two judges, written
"comparator minus target", for example "test Brier of the Pearson-trained judge minus test Brier of the CE-trained judge":
**positive means the CE-trained (target) judge is better**.

- **F1:** Pearson-trained raw minus CE-trained raw.
- **F2:** Pearson-trained + `(K+2)` `logit_cal` minus CE-trained + `logit_cal` (both use all `B_total` labels).
- **F4 (E2, equal label count):** Pearson-trained + `logit_cal` (`1.00 B_total` labels) minus CE-trained raw (`0.75 B_total`
  labels, it does not use `cal_pool`).
- **F3:** ordinary-least-squares slope of the F1 (raw) or F2 (`logit_cal`) difference on `log10` of the exact Qwen3 parameter
  count, pooled over `B_total in {64, 256, 1024}`, in score units per decade of parameters; positive = the CE advantage grows
  with size.

## Uncertainty

Crossed `(draw x test_group)` ratio cluster bootstrap, `B = 4,000` replicates (`SeedSequence([20261201, 80, suite_id])`),
the same replicates for all judges of a suite (paired). 95% percentile intervals; two-sided `p = (r+1)/(B+1)` with
`r = #{|D* - D| >= |D|}`; Holm–Bonferroni inside each family (F1 `112`, F2 `112`, F3 `8`, F4 `112` tests). "Beats" = lower
point score AND Holm `p < 0.05` AND interval excluding `0` (`✓` in the tables; `✗` = the comparator beats the target).
With only `5` draws the draw component of the interval is coarse.

## How each judge was chosen

LoRA (rank `8`, alpha `16`) on all `7` projections of the top `4` transformer blocks plus the RMSNorm and a `K`-way
digit-token head initialized from the language-model head; frozen lower blocks (cached bf16 prefix states). AdamW
(weight decay `0.01`, gradient clip `1.0`), `3` learning rates (`5e-5, 2e-4, 8e-4`) x `4` checkpoints (`25/50/75/100%` of
`max(16, min(160, 6 ceil(N_train/32)))` steps, mini-batch `min(N_train, 32)`), deterministic seeds. The objective is the
training loss of the judge's name (CE on the one-hot training vote; negative mini-batch Pearson correlation of the forecast mean
with the vote, skipping a step when either side is constant). The checkpoint is the candidate with the lowest **validation
Brier** (`chaos3`, `alpha2`) or **validation nRPS** (`dices3`, `hs2`). This is a small non-convex search: results reflect this
optimizer, start and budget; the selected judge is not guaranteed optimal. Calibration maps (`scalar_cal`: `K+1` parameters on
the standardized forecast mean; `logit_cal`: `K+2` parameters, adding the centered log-forecast) are convex
cross-entropy fits on `cal_pool` with a 4-fold cross-validated L2 penalty, so they are optimal for their family up to solver tolerance.
