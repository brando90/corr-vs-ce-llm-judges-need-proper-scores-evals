# Experiment 91 protocol (pre-registration): how fast do CE-fit and correlation-fit judges approach the truth as the number of ratings N grows?

**Written:** 12-07-2026 (America/Los_Angeles), before any run of `scripts/toy91.py` beyond a 4-seed, 3-N smoke test (3 scenarios; the smoke output was looked at to check that the code runs and that the theory constants of `scripts/theory91.py` are the right order of magnitude; no hypothesis below was changed after it). Author of the design: ub9sc (ultimate brando9 scalable coworker) for Brando Miranda, with Claude Code (`claude-sonnet-5-5`) as the harness. Plan review before the run: Vals Codex CLI (`gpt-6.2-astra`, ultra; fallback listed in `qa/`), recorded in `qa/PLAN_QA_12-07-2026.md`.

**Source of the question.** Brando's capture line (11-27-2026 notebook, Day 5): "Corr vs CE: +1 ex. to the synthetic/toy examples; -> theoretical derivation; -> empirics & sample complexity, N; ~ scaling laws."

**Division of work with Experiment 90** (Grok Bot, claimed 12-07-2026 in agent-sync, its own PROTOCOL.md): Exp 90 asks how many labeled items a *ruler* needs to pick the better judge (selection), with its own toy example and Lean theorems. This experiment asks the fitting side: how the held-out error of a *fitted* judge falls with N for a CE-fit versus a correlation-fit, in a world where the truth is known exactly. It does not touch Exp 90's files.

**AMENDED 12-07-2026 (before the full run): see `AMENDMENT_01_12-07-2026.md` and `AMENDMENT_02_12-07-2026.md`; where the two differ, the amendment rules.**

**Spend:** CPU only; no model calls; API spend $0.

## 1. What the new toy example adds (one line)
The existing toys (Exps 06, 07, 08, 11, 20, 42) ask *at which N the CE-trained judge wins*. This toy computes the excess error **exactly** (no test-set noise) for three truths, so the floor and the exponent of `error = floor + a * N^-b` are identified, and the fitted constants are checked against closed-form theory (the derivation in `derivation/`). Real rating sets cannot do this: their human floor is not computable at these N (Exp 79).

## 2. Setup (frozen)
- Items `x ~ U[-1,1]`; one rating per item (N items = N ratings); K = 5 ratings (0..4).
- Judge class (all methods): `q_W(y|x) = softmax_y(W_y . phi(x))`, `phi(x) = (1, x, x^2, x^3)`, W is 5x4 (16 identifiable parameters). Optimizer: L-BFGS-B, 400 iterations, 600 evaluations; start at the training histogram (+0.5 Laplace) plus a seeded 0.01 N(0,1) perturbation; ridge `(c/N)||W||^2`, c = 1 (the conventions of Experiments 08 and 13).
- Truths: **S1** `p*(.|x) = Binomial(4, sigmoid(1.2x + 0.6x^3))`, inside the judge class, mean-sufficient. **S2** the same mean as S1, but with mass `w(x) = 0.6 sigmoid(4x)` moved to the polarized pair {0, 4} (same mean): outside the class, mean-insufficient. **S3** `Binomial(4, sigmoid(1.5 sin 4x))`: mean-sufficient but not representable by cubic features.
- Methods: `ce_fit` (empirical CE); `pearson_raw` (maximise the sample Pearson correlation of `E_q[y|x]` with y; its probabilities used as is; scale not identified, so its output depends on start and optimizer, as in Exps 08 and 80); `pearson_cal` (Pearson-fit, then four training-quantile bins of its expected score, each bin's smoothed histogram as the forecast: the Exp 28 / Exp 87 "Pearson-then-calibrate"); `histogram` (training histogram, reference); `pearson_raw_alt_start` (exploratory: perturbation 1.0 instead of 0.01).
- Grid: N in {8, 16, 32, 64, 128, 256, 512, 1024, 2048, 4096}; 200 seeds per (scenario, N) (`numpy` `SeedSequence([20261207, 91, ...])`); all methods share the same data in a seed.
- Held-out metrics, **exact** against `p*` on a fixed 2001-point grid of x (uniform weights): excess cross-entropy `E_x KL(p*||q)` (nats); excess normalized RPS `E_x sum_k (F_q(k) - F_p(k))^2 / (K-1)`; TVD `E_x 0.5 sum |q - p*|`; then Pearson and Spearman between `E_q[y|x]` and the true mean (secondary).
- Curves: per (scenario, method, metric) the mean over seeds at each N; fit `L(N) = c + a N^-b` (c in [0, min L], a >= 0, b in [0, 3]) by least squares on relative residuals, multi-start; 95% intervals from 500 seed-bootstrap replicates (seeds resampled independently inside each N). **Floor identified** when the bootstrap interval of `c` excludes 0 and the fit's relative RMSE <= 0.10; **no power law** when relative RMSE > 0.10 or the b interval touches 3 or 0.
- Theory constants (S1, CE-fit, no data): `scripts/theory91.py` gives `a_CE = 8.000` (= 16/2), `a_nRPS = 0.5390`, `a_TVD = 1.3778` in `E[excess CE] ~ a_CE/N`, `E[excess nRPS] ~ a_nRPS/N`, `E[TVD] ~ a_TVD/sqrt(N)`.

## 3. Hypotheses and decision rules (fixed now; each is reported as met / not met)
- **H1 (CE-fit, S1, regular rate).** For excess CE and excess nRPS: the interval of `c` includes 0, the interval of `b` includes 1 and lies within [0.8, 1.2]; and `N x mean excess` at N = 2048 and 4096 is within a factor [0.8, 1.25] of `a_CE` and `a_nRPS`.
- **H2 (TVD is a square-root law).** CE-fit, S1: the interval of `b` for TVD includes 0.5 and lies within [0.4, 0.6]; `sqrt(N) x mean TVD` at N = 4096 within [0.8, 1.25] of `a_TVD`.
- **H3 (raw correlation-fit has no N-law).** In S1, S2 and S3: for `pearson_raw`, the log-log slope of mean excess CE and of mean excess nRPS between N = 1024 and 4096 is > -0.25, and in S1 its excess CE at N = 4096 is at least 10x that of `ce_fit`.
- **H4 (correlation-then-calibrate has a higher floor).** nRPS floor `c`: interval excludes 0 for `pearson_cal` in S1, S2 and S3; for `ce_fit` it includes 0 in S1 and excludes 0 in S2 and S3; and in S2 the `pearson_cal` floor is at least 3x the `ce_fit` floor (point estimates).
- **H5 (crossover).** Let N* be the smallest grid N from which the mean nRPS excess of `ce_fit` is below that of `pearson_cal` at every larger N. Prediction: N* <= 128 in S1 and S2, and N* <= 1024 in S3. Reported with the share of seeds in which `ce_fit` beats `pearson_cal` at each N.
- **H6 (correlation cannot tell them apart; proper scores can).** At N = 4096 in S1 and S2: |Pearson(ce_fit) - Pearson(pearson_cal)| < 0.05 while the nRPS excess of `pearson_cal` is at least 10x that of `ce_fit`.
- Not predicted (reported, labeled exploratory): `b` for misspecified cases (S2, S3), Spearman, `pearson_raw_alt_start`, pooled-over-N slopes.

## 4. Part B: consolidation of saved real-data curves (descriptive, no new model call)
Refit `L(N) = c + a N^-b` per method with the same fit rule on the saved per-N tables of Exp 87 (20 cells; CE-fit, Pearson-fit, Pearson-then-calibrate, RPS, CE, TVD; N = 8..512), and report medians of `b` and the share of cells with a power-law fit (relative RMSE <= 0.10, b inside (0, 3)), with 95% intervals from a bootstrap over cells. Quote, with no refit, the already-published bootstrap fits of Exp 79 (Exps 26/28/29, human-floor referenced) and the Exp 80 scaling surfaces (1,260 LoRA trainings). Everything labelled with model and harness as in those experiments' own results files. Dollars: the Exp 41 price assumptions ($0.05 crowd, derived; $5 expert, assumed; $30,000 per researcher-month, assumed) applied to the N values found; no new price is measured.

## 5. Anything not listed is exploratory. Deviations will be logged in `results.md` with the reason.
