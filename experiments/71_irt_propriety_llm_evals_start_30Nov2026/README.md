# Experiment 71: is IRT, as used in LLM evaluation, improper like correlation?

**TLDR:** No. Item response theory (IRT) has a proper objective inside a restrictive model family. Maximum-likelihood IRT minimizes log loss, which is strictly proper (Lean-checked). With a well-specified family, the fitted per-item probabilities converge to the truth. Correlation never does that, even with unlimited data. Brando's objection still holds in a precise form, as a statement about the model, not the objective:

- Unidimensional IRT (1PL/2PL) is a rank-1 logistic latent-variable model. When the truth is outside that family, the fit converges to the Kullback–Leibler (KL) projection, not the truth. In simulations that gap stays at 0.06 to 0.10 nats per cell however much data is added.
- On a public matrix of 65 LLMs by 27 benchmarks, the 2PL beats the Rasch model (1PL) on held-out cells in 24 of 27 matrices. Multidimensional IRT (MIRT) beats the 2PL in 8 of 27 under the pre-registered baseline and in 18 of 27 when its prior strength is also tuned on validation cells (post hoc). The gains are small, about 0.003 to 0.046 nats per cell.
- The usual validation ruler cannot see any of this. Rank correlation between the 1PL score and full-benchmark accuracy averages 0.996 to 0.998 under misspecification (scenarios S3 to S6), at or above the oracle's 0.992 to 0.997. For Rasch on a complete matrix it equals 1 by construction (Lean).

Status: complete 11-30-2026. CPU only, \$0, no model calls. Pre-registration: [`PROTOCOL.md`](PROTOCOL.md), commit `650f24f`, pushed before any simulation or fit ran. Generated tables: [`results/summary.md`](results/summary.md). An independent IRT check by another agent is Experiment 72 (human-rating and judge matrices, graded response model); this experiment uses LLM-by-item correctness data and does not share data or code with it.

## Verdict

| Statement | Verdict | Evidence |
|---|---|---|
| IRT fit by MLE optimizes a strictly proper objective | **Holds** | Lean `logLoss_strictly_proper`, `bernoulli_logLoss_strictly_proper`; well-specified simulations: excess log loss 0.028 → 0.008 → 0.002 (1PL) as size grows, KL-projection gap about 1e-13 |
| (a) The latent scale is identified only up to an affine map | **Holds** | Lean `logit2PL_affine_invariant`, `twoPL_not_identified`, `sign_not_identified`; on a fitted 2PL, three transforms change predictions by at most 4.4e-16 and the log-likelihood by at most 1.8e-12. Meanwhile the share of models with positive ability moves from 0.53 to 0.67, 0.00 or 0.47, and the top/median ability ratio from 42.0 to 7.05 or 0.40 |
| (b) Under misspecification MLE converges to the KL projection, not the truth | **Holds** | Lean `misspecified_projection_gap` (finite family); post-hoc simulation: fitted excess approaches a positive projection gap (S3 2PL: 0.117 → 0.073 → 0.063 against a gap of 0.053 → 0.057 → 0.059) |
| (c) Rank-correlation validation can hide (b) | **Holds** | Spearman at least 0.95 in 100% of replicates in S3 to S6 while the 1PL mean absolute probability error is 0.13 to 0.15 (S3, S4, S6); Lean `rasch_rank_eq_score_rank` |
| "IRT is improper / wrong like correlation" | **Falsified as stated** | Correlation's population optimum fails to identify the truth even in a well-specified world (Experiments 68 and 69); IRT's population optimum is the truth when the family contains it |
| "Unidimensional IRT is too limited a model for LLM evaluation" | **Partially supported** | Real data: Rasch is clearly too limited (beaten by 2PL in 24 of 27). The 2PL is beaten by MIRT in 8 of 27 (pre-registered) or 18 of 27 (post hoc), with small gains. The pre-registered H5 failed |

**Precise defensible wording for the paper or blog:** "IRT is a proper procedure applied to a restrictive model. Its log-likelihood objective is strictly proper, so it recovers the per-item success probabilities when the model is right. But unidimensional IRT is a rank-1 latent-variable model, and when the truth is outside it, the fit converges to the closest member of the family, not to the truth. The rank-correlation checks used to validate IRT-based LLM evaluations cannot detect this. The fix is the same as for judges: report held-out proper scores (log loss or Brier on held-out item responses) against a flexible baseline."

## Pre-registered hypotheses

| Hypothesis | Prediction | Outcome |
|---|---|---|
| H1 | Well-specified excess log loss decreases across sizes; excess Brier at 400 x 1600 below 0.002 | **Supported.** S1 (1PL): 0.0279, 0.0083, 0.0022, excess Brier 0.0009. S2 (2PL): 0.0577, 0.0156, 0.0040, excess Brier 0.0015 |
| H2 | S3 and S6: 1PL and 2PL worse than MIRT with CI excluding 0. S3 to S6: 2PL excess CI excludes 0 and is larger than in S2 | **Supported.** S3 2PL−MIRT +0.0457 [+0.0398, +0.0510], S6 +0.0381 [+0.0312, +0.0440] nats per cell. S5 passes only by the letter (see QA item 1) |
| H3 | Spearman of the 1PL score with full-benchmark accuracy at least 0.95 in at least 90% of replicates (S3 to S6); 1PL mean absolute error at least 0.05 in S3 and S6 | **Supported.** 20 of 20 replicates in every scenario (minimum 0.995); mean absolute error 0.127 (S3), 0.154 (S6) |
| H4 | Affine transforms change predictions and log-likelihood by less than 1e-9 | **Supported.** Maximum 4.4e-16 and 1.8e-12 |
| H5 | Real data: MIRT beats 2PL with Holm p < 0.05 in at least half of 27 matrices, pooled gain above the median; 1PL Spearman at least 0.95 everywhere | **Not supported.** 8 of 27 significant; pooled matrix selected k = 1 (gain 0); 1PL Spearman at least 0.95 in 26 of 27 (MuSR, 250 items: 0.943) |

## Headline numbers

**Simulations, 100 models by 1,000 items, mean over 20 replicates (test cells).** Excess is measured against the oracle $`p^{\ast}`$, in nats per cell. "Spearman" is the 1PL ability (or MIRT predicted accuracy) against full-benchmark accuracy.

| Scenario | 1PL excess log loss | 2PL excess | MIRT excess (k) | 1PL mean abs prob error | 1PL ECE | Spearman: 1PL / oracle |
|---|---|---|---|---|---|---|
| S3 multidimensional (3 skills) | 0.0689 | 0.0732 | 0.0336 (3) | 0.127 | 0.008 | 0.998 / 0.997 |
| S4 item clusters | 0.0806 | 0.0882 | 0.0882 (1) | 0.143 | 0.009 | 0.997 / 0.996 |
| S5 guessing and slipping | 0.0108 | 0.0158 | 0.0158 (1) | 0.052 | 0.013 | 0.996 / 0.992 |
| S6 LLM-like mixture | 0.0984 | 0.1002 | 0.0742 (3) | 0.154 | 0.011 | 0.997 / 0.995 |
| S6, 10% of cells observed (secondary) | 0.1197 | 0.1704 | 0.1704 (1) | 0.173 | 0.025 | 0.959 / 0.995 |

**Post hoc: the gap is structural.** The population target of maximum likelihood on a fixed design is the KL projection of $`p^{\ast}`$ onto the family. It was computed by fitting the family to $`p^{\ast}`$ itself; 5 replicates.

| Scenario, family | fitted excess (25x100 → 100x400 → 400x1600) | KL-projection gap (same sizes) |
|---|---|---|
| S1, 1PL (well-specified) | 0.0261 → 0.0086 → 0.0022 | about 1e-13 |
| S2, 2PL (well-specified) | 0.0557 → 0.0165 → 0.0041 | about 1e-12 |
| S3, 2PL | 0.117 → 0.073 → 0.063 | 0.053 → 0.057 → 0.059 |
| S4, 2PL | 0.133 → 0.090 → 0.078 | 0.065 → 0.072 → 0.074 |
| S5, 2PL | 0.072 → 0.016 → 0.0048 | 0.0007 (all sizes) |
| S6, 2PL | 0.150 → 0.097 → 0.099 | 0.073 → 0.080 → 0.095 |

**Real data: WILD, 65 LLMs, held-out cells.** Item-clustered bootstrap, 1,000 draws. The 1,000 draws set a smallest attainable Holm p of 0.027 across 27 matrices.

| Comparison | Pre-registered (N(0,1) prior) | Post hoc (prior strength chosen on validation) |
|---|---|---|
| 1PL worse than 2PL (log loss CI above 0) | 24 of 27 | not rerun |
| 2PL worse than MIRT, Holm p < 0.05 | 8 of 27 | 18 of 27 |
| Pooled 26-benchmark matrix, 2PL − MIRT | 0 (k = 1 selected) | +0.0091 [+0.0071, +0.0110] |
| Largest gains (2PL − MIRT log loss) | PAWS +0.043, MuSR +0.030, SQuAD +0.027 | PAWS +0.046, MuSR +0.040, SQuAD +0.035 |
| 1PL Spearman with accuracy | 0.943 to 0.999 (26 of 27 at least 0.95) | n/a |

The per-matrix tables are in [`results/summary.md`](results/summary.md). Under the pre-registered N(0,1) prior, validation loss rose steeply with k (65 models leave about 45 training cells per item), so that baseline overfit. That is why the post-hoc run tuned the prior strength. Its result is labeled post hoc and does not rescue H5.

## Lean 4 (Lean 4.36.0, Mathlib `v4.36.0` / `fc4f59e5`, zero `sorry`, standard axioms only)

File: [`lean/IrtPropriety/Basic.lean`](lean/IrtPropriety/Basic.lean); build output [`lean/build_output_30Nov2026.txt`](lean/build_output_30Nov2026.txt); `#print axioms` output [`lean/axioms_output_30Nov2026.txt`](lean/axioms_output_30Nov2026.txt) (all 15: `propext`, `Classical.choice`, `Quot.sound`).

| Theorem | Statement |
|---|---|
| `expLogLoss_sub_self`, `kl_nonneg`, `kl_pos` | Expected log loss minus entropy equals KL; Gibbs' inequality; KL is positive when the forecast differs from the truth (finite outcomes, full support) |
| `logLoss_strictly_proper` | Log loss is strictly proper on a finite outcome set |
| `bernoulli_logLoss_strictly_proper` | Binary (one IRT cell) case |
| `logit2PL_affine_invariant`, `likelihood_affine_invariant` | $`a_{j}(\theta_{i} - b_{j})`$ is unchanged by $`\theta \mapsto c\theta + d`$, $`a \mapsto a/c`$, $`b \mapsto cb + d`$ ($`c \neq 0`$), so every likelihood is |
| `twoPL_not_identified`, `sign_not_identified` | The parameter-to-prediction map is not injective; the sign of ability is not identified |
| `logLoss_le_iff_kl_le`, `misspecified_projection_gap` | Over a finite family, the log-loss minimizer is the KL minimizer, and its KL is positive when the truth is not in the family |
| `sigm_strictMono`, `penScore_strictMono`, `rasch_rank_eq_score_rank`, `rasch_tie_iff` | For fixed difficulties, solutions of the (penalized, prior weight at least 0) Rasch score equation are ordered exactly as raw scores. On a complete matrix, the 1PL ranking is the accuracy ranking whatever the truth |

Not in Lean: that the empirical MLE converges to the population projection (the law of large numbers part), and that the Rasch score equation is the likelihood's stationarity condition (standard calculus; numerically checked in `tests/test_exp71.py`, residual below 1e-3).

## Mega QA

**Reproducibility.** `simulate.py`, `realdata.py`, `affine_demo.py`, `summarize.py`, `projection_posthoc.py` and `realdata_posthoc_prior.py` were each run twice. Every output file is byte-identical across the two runs (SHA-256 compared).

**Sanity checks.**
- The oracle has the lowest test log loss and Brier score in 220 of 220 simulated replicates.
- All fits report L-BFGS-B convergence.
- Analytic gradients match finite differences to 1e-5.
- The well-specified 1PL error falls more than threefold from 25 x 100 to 200 x 800.
- The Rasch score equation holds at the fitted optimum, and the fitted ability ranking equals the raw-score ranking on a complete misspecified matrix.
- `pytest`: 9 of 9 pass (`tests/test_exp71.py`).

**Adversarial review of the conclusions.**
1. **H2 on S5 passes only by the letter.** Its pre-registered comparator (S2 at 100 x 400) is a different size. The post-hoc projection shows that guessing and slipping at g = 0.25, s = 0.05 cost the 2PL only 0.0007 nats per cell, so most of the S5 excess is estimation error. Guessing is nearly absorbed by the 2PL here.
2. **"Excess against the oracle has a CI excluding 0" is weak evidence by itself.** It also holds for well-specified fits at finite size. The meaningful test of (b) is the post-hoc projection table, where the well-specified gap is about 1e-13 and the misspecified gap does not shrink.
3. **"Badly miscalibrated" was the wrong word in the brief.** Misspecified IRT stays calibrated on average (ECE 0.008 to 0.013, the same as the oracle's 0.007), while its per-cell probabilities are off by 0.13 to 0.15. Its failure is resolution: probabilities that are right on average and wrong item by item. So ECE hides it too, not just rank correlation.
4. **The ruler prefers a wrong model.** In S3 the misspecified 1PL scores a higher Spearman (0.998) than the oracle (0.997), because 1PL ability is nearly a monotone function of the observed raw score (Lean `rasch_rank_eq_score_rank`). That is the correlation-as-ruler failure in IRT form.
5. **The real-data baseline was handicapped as pre-registered.** H5 is reported as failed. The post-hoc prior tuning shows the 2PL is beaten in 18 of 27 matrices, but the gains are small (median 0.0076 nats per cell, against 2PL log losses of 0.18 to 0.49). On real LLM correctness matrices, the 2PL is a reasonable first approximation; the Rasch model is not.
6. **Scope.**
   - The real comparison holds out random cells. It does not test new models or new items (the tinyBenchmarks-style setting of estimating accuracy from a few anchor items), and that setting was not run.
   - Real LLM outputs are mostly deterministic, so the per-cell truth $`p^{\ast}`$ is not observable there; the real-data comparison is relative between families.
   - The simulated scenarios and their magnitudes are this experiment's choices.
   - The claim that IRT-based LLM evaluations are "often" validated by rank correlation was not audited here.
7. **Fitting is penalized (standard normal prior), not pure MLE.** The prior picks one scale (its penalty changes under $`c \neq \pm 1`$) but not the sign ($`c = -1`$ leaves it unchanged). Either way, the scale is a convention, which is point (a).
8. **No second-model QA pass was run** (no subscription credits), so the Round Robin tracker was not consulted.

## Deviations from the protocol

- **Post-hoc additions, labeled as such:**
  - `projection_posthoc.py`, the KL-projection gap, for 5 replicates per cell;
  - `realdata_posthoc_prior.py`, the prior strength chosen on validation.
  
  Both were written after the pre-registered results were seen.
- **A prior-weight argument was added to `fit`.** `irt_core.fit` gained a `prior` argument, default 1.0, after the pre-registered runs started. With the default, the objective and gradient are bit-identical (multiplication by 1.0), and the rerun of the pre-registered scripts with the final code reproduced every output byte for byte.
- **Duplicate cells are averaged.** WILD has 85,410 duplicate (model, item) cells; they were averaged as the protocol specified. In the pooled matrix 53 cells are missing and were excluded.

## Data

WILD (`kensho/WILD`, `data.parquet`, Apache-2.0, SHA-256 `a05b82039576b994143f4fc2660dd2f2765099e0442315a18a84c3a945cd4aca`), downloaded 11-30-2026. Raw data are not committed. To reproduce, download it and run `python scripts/realdata.py --parquet <path>`.

## Reproduce

```bash
python scripts/simulate.py            # part 1, about 5 min on 8 cores
python scripts/affine_demo.py
python scripts/realdata.py --parquet <WILD data.parquet>
python scripts/projection_posthoc.py  # post hoc
python scripts/realdata_posthoc_prior.py --parquet <WILD data.parquet>  # post hoc
python scripts/summarize.py
python -m pytest -q tests
cd lean && lake exe cache get && lake build && lake env lean Axioms.lean
```

**TLDR-end:** IRT is not improper the way correlation is: its objective is strictly proper (Lean). What fails is the model. Unidimensional IRT converges to the KL projection, not the truth (gap 0.06 to 0.10 nats per cell in simulation, persistent with more data). On real LLM matrices, the Rasch model is clearly too limited and the 2PL slightly so. Rank-correlation validation (and ECE) cannot see either failure. Report held-out proper scores against a flexible baseline instead.
