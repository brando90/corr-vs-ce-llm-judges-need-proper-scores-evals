# Experiment 71 protocol (pre-registered 11-30-2026, before any simulation or real-data fit was run)

**TLDR:** Is item response theory (IRT), as used to evaluate large language models (LLMs), improper in the way correlation is? This file fixes the claim under test, the simulations, the real data, the fitted families, the metrics and the predictions before any analysis script runs. Spend: \$0 (CPU simulations, one public response matrix, Lean). No model calls.

## The claim under test

IRT fit by maximum likelihood (MLE) minimizes the log loss of the binary outcome, and log loss is strictly proper. So the **objective** is proper. The claimed weaknesses are elsewhere:

- **(a) Scale.** The 2PL logit $`a_{j}(\theta_{i} - b_{j})`$ is unchanged by $`\theta \mapsto c\,\theta + d`$, $`a \mapsto a/c`$, $`b \mapsto c\,b + d`$ ($`c \neq 0`$). The latent scale is identified only up to an affine map, so absolute statements about $`\theta`$ are conventions.
- **(b) Misspecification.** If the true success probability $`p^{\ast}_{ij}`$ is not in the IRT family, MLE converges to the Kullback–Leibler (KL) projection of $`p^{\ast}`$ onto the family, not to $`p^{\ast}`$. A proper objective only recovers the truth inside a well-specified family.
- **(c) Ruler.** IRT-based LLM evaluations are often validated by rank correlation (Spearman, Kendall) between the IRT score and the full-benchmark score. Rank correlation is not a proper score for the per-item probabilities, so it can stay high while (b) is large.

The alternative view to test against (and possibly support): unidimensional IRT is an extremely limited latent-variable (graphical) model, so "IRT is wrong" for LLM evaluation.

## Part 1: simulations (truth $`p^{\ast}`$ known)

**Response model.** $`I`$ models by $`J`$ items, one binary outcome per cell, $`Y_{ij} \sim \mathrm{Bernoulli}(p^{\ast}_{ij})`$.

**Scenarios.**
- **S1, well-specified 1PL (Rasch).** $`\mathrm{logit}\,p^{\ast} = \theta_{i} - b_{j}`$, $`\theta \sim N(0,1)`$, $`b \sim N(0,1)`$.
- **S2, well-specified 2PL.** $`\mathrm{logit}\,p^{\ast} = a_{j}\theta_{i} - d_{j}`$, $`a \sim \mathrm{LogNormal}(0, 0.3)`$, $`d \sim N(0,1)`$.
- **S3, multidimensional ability.** 3 skills, $`\theta_{i} \sim N(0, \Sigma)`$ with off-diagonal correlation 0.3; each item loads mainly on one skill (main loading $`\mathrm{LogNormal}(0.3, 0.3)`$, other loadings $`|N(0, 0.15)|`$); $`\mathrm{logit}\,p^{\ast} = a_{j}^{\top}\theta_{i} - d_{j}`$.
- **S4, item clusters (local dependence).** 1PL plus a model-by-cluster effect: 40 clusters of items, $`\mathrm{logit}\,p^{\ast} = \theta_{i} - b_{j} + \gamma_{i, c(j)}`$, $`\gamma \sim N(0, 1)`$.
- **S5, guessing and slipping.** $`p^{\ast} = g + (1 - g - s)\,\sigma(a_{j}(\theta_{i} - b_{j}))`$ with $`g = 0.25`$ (four-option multiple choice), $`s = 0.05`$, 2PL parameters as in S2.
- **S6, LLM-like heterogeneity.** Combines the above: 4 model families with family-specific skill means on 3 skills; items load on one skill; 30 item clusters with $`\gamma \sim N(0, 0.7)`$; 60% of items are four-option multiple choice ($`g = 0.25`$), the rest free response ($`g = 0`$); slip $`s = 0.03`$; and contamination, where a random 30% of models have memorized a random 10% of items ($`p^{\ast} = 0.98`$ on those cells).

**Sizes.** S1 and S2: $`(I, J) \in \lbrace (25, 100), (100, 400), (400, 1600) \rbrace`$ (consistency curve). S3 to S6: $`(I, J) = (100, 1000)`$, roughly the size of public LLM response matrices. Secondary sparse variant of S6: each model observes only 10% of cells for training.

**Split.** Cells are split at random 70/10/20 into train, validation and test (seeded). Secondary sparse variant: 10/10/80.

**Fitted families (all fit by penalized MLE on train cells; standard normal prior on every parameter, i.e. MAP, which also pins the scale; L-BFGS-B, analytic gradients).**
- **1PL:** $`\theta_{i} - b_{j}`$.
- **2PL:** $`a_{j}\theta_{i} - d_{j}`$.
- **MIRT-k (multidimensional IRT, equivalently low-rank logistic matrix factorization, the flexible baseline):** $`a_{j}^{\top}\theta_{i} - d_{j}`$ with $`\theta_{i}, a_{j} \in \mathbb{R}^{k}`$, $`k \in \lbrace 1, 2, 3, 4, 6, 8 \rbrace`$ chosen by validation log loss. ($`k = 1`$ is the 2PL.)
- **Oracle:** $`p^{\ast}`$ (simulation only).

**Metrics on test cells.**
- Unbiased per-sample proper risk: mean log loss (natural log, probabilities clipped to $`[10^{-6}, 1 - 10^{-6}]`$) and mean Brier score.
- Excess risk against the oracle, computed exactly from $`p^{\ast}`$: $`\mathrm{KL}(p^{\ast}_{ij} \Vert q_{ij})`$ and $`(q_{ij} - p^{\ast}_{ij})^{2}`$ averaged over test cells.
- Mean absolute probability error $`|q_{ij} - p^{\ast}_{ij}|`$ and expected calibration error (ECE, 10 equal-width bins of $`q`$, against observed outcomes). "ECE" is calibration error; "CE" in this repository means cross-entropy and is not used for calibration.
- **Validation ruler:** Spearman and Kendall tau-b between each fitted model's IRT score and its full-benchmark accuracy (mean of $`Y_{ij}`$ over all $`J`$ items, all splits). IRT score = $`\hat{\theta}_{i}`$ for 1PL and 2PL; predicted accuracy $`J^{-1}\sum_{j} q_{ij}`$ for all families (reported for both).

**Replicates and intervals.** 20 replicate seeds per scenario and size. On replicate 0, paired item-clustered percentile bootstrap (1,000 draws, resampling items) for test-risk differences 1PL minus MIRT, 2PL minus MIRT and IRT minus oracle. Across replicates: mean, and 2.5/97.5 percentiles.

**Affine non-identifiability (part 1 iii).** On a fitted 2PL (S2 replicate 0, written in the $`a_{j}(\theta_{i} - b_{j})`$ form), apply $`(c, d) \in \lbrace (2, 1), (0.5, -3), (-1, 0) \rbrace`$ and report the maximum change in predicted probabilities and in the log-likelihood, and how $`\theta`$-scale statements (sign of $`\theta_{i}`$, ratios $`\theta_{i}/\theta_{i'}`$, differences) change.

## Part 2: real data (public, \$0)

**Data.** WILD (Wide-scale Item Level Dataset, Hugging Face `kensho/WILD`, `data.parquet`, Apache-2.0): binary item scores for 65 LLMs on 27 benchmarks. Duplicate (model, item) rows are averaged; the per-cell target is then a fraction in $`[0, 1]`$ and the proper losses are averaged per-sample losses. Raw data are not committed; the file's SHA-256 is recorded.

**Benchmarks.** Every benchmark with at least 250 items (26 of 27; AIME has 60). Items are capped at 2,000 per benchmark by a seeded sample. Plus a **pooled** matrix: 150 seeded items from each of the 26 benchmarks (3,900 items), where cross-benchmark multidimensionality should be largest.

**Split, families, metrics.** As in part 1 (cell split 70/10/20; 1PL, 2PL, MIRT-k with $`k`$ chosen on validation; test log loss, Brier, ECE; item-clustered bootstrap, 1,000 draws). No oracle exists, so the comparison is relative: a significant held-out improvement of MIRT over 2PL is a lower bound on the 2PL's misspecification gap. Ruler: Spearman and Kendall between IRT score and full-benchmark accuracy. Holm–Bonferroni across the 27 matrices for the primary comparison.

## Predictions

- **H1 (well-specified consistency).** In S1 (1PL fit) and S2 (2PL fit), mean excess log loss against the oracle decreases strictly across the three sizes, and at $`(400, 1600)`$ the mean excess Brier is below 0.002.
- **H2 (misspecification gap).** In S3 and S6, both 1PL and 2PL have higher test log loss than validation-selected MIRT on replicate 0, with the bootstrap 95% interval excluding 0. In S3, S4, S5 and S6, the 2PL's excess log loss against the oracle has a 95% interval excluding 0 and is larger than in S2 at the same scale. No direction is predicted for MIRT against 2PL in S4 and S5 (MIRT is also misspecified there).
- **H3 (the ruler hides it).** In every misspecified scenario (S3 to S6), Spearman between the 1PL score and full-benchmark accuracy is at least 0.95 in at least 90% of replicates, while the 1PL mean absolute probability error is at least 0.05 in S3 and S6.
- **H4 (affine).** All three transforms change predicted probabilities and the log-likelihood by less than $`10^{-9}`$, while $`\theta`$-scale statements change.
- **H5 (real data).** In at least half of the 27 matrices, validation-selected MIRT has lower test log loss than the 2PL with Holm-adjusted p < 0.05; in the pooled matrix the improvement is larger than the median per-benchmark improvement. Spearman between the 1PL score and full-benchmark accuracy is at least 0.95 in every matrix.
- **Falsifiers.** If H2 fails (IRT matches MIRT and the oracle under misspecification), claim (b) has no practical bite. If H3 fails (rank correlation drops when the probabilities are off), claim (c) is wrong. If H5's first part fails, real LLM matrices are close to unidimensional and "IRT is extremely limited" is not supported on this data.

## Part 3: Lean 4 (finite case; Lean 4.36.0, Mathlib v4.36.0)

1. Log loss is strictly proper on a finite outcome set with full-support truth.
2. Affine non-identifiability of the 2PL logit.
3. MLE over a finite family minimizes KL to the truth (log loss and KL differ by the entropy), and the minimum is positive when the truth is not in the family.
4. Rasch ruler lemma: for fixed difficulties the expected score $`\sum_{j}\sigma(\theta - b_{j})`$ is strictly increasing in $`\theta`$, so the solution of the 1PL score equation is strictly increasing in the raw score. Consequence: on a complete matrix, the 1PL ability ranking equals the raw-score ranking whatever the truth, so its Spearman with full-benchmark accuracy is 1 by construction. (The score equation itself is the stationarity condition of the Rasch likelihood; numerically checked, not derived in Lean.)

Anything not compiled is labeled "numerically checked, Lean pending".

## Mega QA

Reproducibility rerun (every script twice, identical outputs by hash); sanity checks (oracle has the lowest test risk in every simulation; gradient check against finite differences; 1PL fitted row sums against observed row sums); adversarial review of the conclusions in the README. No second-model pass is planned (no subscription credits); if one is added, it follows the Round Robin tracker.

**Failures and deviations** are reported as found. No outcome-dependent change is made to the hypotheses.
