# How to read Experiment 79's results (12-01-2026)

**As of:** 12-01-2026. Companion to [`results.md`](results.md), [`results/tables_exp79_12-01-2026.md`](results/tables_exp79_12-01-2026.md) and `figures/`. Answers the five reporting questions of the repository's `AGENTS.md` for every number here.

## 1. Which data

- **Held-out test data only.** Every judge score is on items the judge, its transform selection and its calibrator never saw.
  - **Exp 28** (panels 0-9): 5-fold group cross-validation over the five rating subsamples (SNLI 600 items in 554 image groups, MNLI-m 600, alphaNLI 400, DICES-350 350, DICES-990 400). Each item is scored once, when its fold is held out. Training uses N ratings (1 or 5 per item) drawn from the other four folds, with 200 draws per fold.
  - **LoRA** (panels 11-18): the fixed Exp 29/24/25 test sets (ChaosNLI 713 items, alphaNLI 412, DICES 300, HelpSteer2 1,038 responses over 519 prompts). The HelpSteer2 test set is identical across Exps 24, 25 and 29 (checked).
  - **UNT** (panel 10): 160 homework answers, human floors only.
- **What is held out:** items (grouped by premise image on SNLI and by prompt on HelpSteer2). No rater identity is used.
- **Prior exposure:** all ratings and all judge predictions were analysed in Experiments 21 to 31. This is a retrospective re-analysis; no judge was trained or queried.
- **Human floors** use every human vote of each item (Exp 28 sets and UNT: all items; Exp 29 suites: test items).

## 2. Which metric

All are held-out proper-score risks, averaged first over an item's human votes (unbiased per-sample risk) and then equally over items. Forecasts are floored at `1e-6`.

| name | definition | range, direction | reference value |
|---|---|---|---|
| ranked probability score, normalized (nRPS) | `(1/(K-1)) sum_{r<K-1} (F_q(r) - 1[y <= r])^2` averaged over the item's votes | [0, 1], lower is better | uniform forecast: DICES 0.267 to 0.269, HelpSteer2 0.218 |
| cross-entropy (CE) | `-log q(y)` averaged over the item's votes, nats | [0, 13.8], lower is better | uniform: `log K` (1.099 for K = 3) |
| total variation distance (TVD) | `0.5 sum_r abs(q(r) - p_hat(r))` against the item's vote histogram (a diagnostic, not a proper score) | [0, 1], lower is better | split-half human TVD (T1), a reference only |
| multiclass Brier | `sum_r (q(r) - 1[y = r])^2` averaged over votes | [0, 2], lower is better | uniform 0.667 (K = 3), 0.500 (K = 2) |
| accuracy (ind_accuracy) | probability that one random human vote equals the forecast's mode (ties split) | [0, 1], higher is better | — |
| Spearman, Pearson | correlation of the forecast's expected rating with the item's mean human rating, held-out items | [-1, 1], higher is better | — |

- **Primary score** (the encoding-matched proper score): Brier on SNLI, MNLI-m and alphaNLI; nRPS on DICES, UNT and HelpSteer2.
- **Human Bayes floor:** the expected score of the true per-item distribution against itself, estimated without bias by a U-statistic over distinct vote pairs. It is the lowest achievable expected score; no judge can beat it in expectation.
- **LOVO floor:** the score of a crowd forecast built from the other `m - 1` votes, with Laplace smoothing 0.5. It is biased upward, strongly so when `m` is small.

## 3. What is subtracted

- **"excess risk" or "minus the human Bayes floor":** the same metric on the same items, judge minus the human floor.
- **"comparator − CE" (T6, F1/F2):** the same metric on the same items, the comparator judge minus the CE-trained or CE-selected judge, both at N_max. Positive means the CE-trained judge is better. For example, "held-out Brier of the Pearson-selected judge minus held-out Brier of the CE-selected judge".
- **`c_irr` differences:** the comparator's fitted irreducible gap minus the CE judge's, from the same bootstrap draw.
- **Closure (T7):** `(uniform − judge) / (uniform − floor)`, all on the same metric and items.
- No table subtracts two different metrics.

## 4. Uncertainty

- **95% percentile intervals from a joint across-budget cluster bootstrap with B = 4,000 draws per panel**, seeded with `SeedSequence([20261201, 79, panel_id])`.
- Held-out item groups are resampled once per draw and shared by every budget, judge, method and the human floors. LoRA panels also resample the training draws, once per bootstrap draw (10 or 20 draws; separately within each source on `hs2_qwen_ext`).
- Exp 28 panels do **not** resample their 200 training draws per fold. Those intervals reflect test-item sampling only.
- **Tests:** two-sided bootstrap p-values, with Holm-Bonferroni inside family F1 (100 tests) and family F2 (20 tests).

## 5. How each judge was chosen and how the curves were fitted

- **Exp 28:** one of 27 fixed logit transforms of a frozen frontier-judge forecast is selected by exhaustive search on N training ratings. The criterion is minimum CE, minimum matched proper score, or maximum Pearson r. "Pearson-then-calibrate" then fits a 1D multinomial-logit map of the selected transform's expected rating on the same N ratings. That map has ridge 0.2, is strictly convex and is solved by Newton's method, so it is the exact optimum.
- **LoRA:** the selected checkpoints of Exps 24/25/29 are fixed: Qwen3-4B or Llama-3.1-8B low-rank adapters trained by CE, RPS or Pearson loss. Their optimizer, start and budget are those experiments' own, and the networks are non-convex, so results reflect those runs. Pearson-then-calibrate is Exp 29's `(K+2)` logit calibrator on the cal pool, with lambda chosen by 4-fold cross-validated RPS.
- **Power-law fits:** `L(N) = L_inf + a (N/N_min)^(-b)` (M_free) and `L(N) = (floor + c_irr) + a (N/N_min)^(-b)` (M_human).
  - Fitted by weighted least squares (weights 1/bootstrap variance), solved exactly for the intercept and `a` at each of 150 log-spaced `b` values in [0.02, 3].
  - The fit is therefore guaranteed optimal on that grid only.
  - "fits" and "identified" are the pre-registered rules of `PROTOCOL.md` Section 5, with the readings recorded in `AMENDMENTS_12-01-2026.md` item 5.

## Figures

Every axis is labelled with its metric and split and has gridlines.

- `fig1`: the two human floors per rating set.
- `fig2`: the eight LoRA learning curves, with the Bayes floor (solid) and LOVO floor (dashed). The x axis is the nominal budget B_total; raw arms use 0.75 × B_total.
- `fig3` and `fig4`: the Exp 28 excess curves (judge minus Bayes floor), at one and five ratings per item.
- `fig5`: the fitted exponents with 95% intervals.
