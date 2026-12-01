# Experiment 76 protocol (pre-registered 12-01-2026, before any analysis script was written or run)

**TLDR:** On real SNLI data, test whether L1 distance (equivalently twice the total variation distance, TVD) to a **single one-hot human label** is improper, so that sharpening a forecast to its argmax lowers it, while the Brier score and log loss are strictly proper and penalize that sharpening. Spend: \$0. The experiment uses existing frozen judge forecasts and public ratings, and makes no model calls.

## Quantity scored

For a forecaster $`q(\cdot \mid x)`$ on $`K = 3`$ classes and a scoring rule $`S`$, the target is
$`R(q) = \mathbb{E}_{x \sim D}\, \mathbb{E}_{Y \sim p(\cdot \mid x)}\, S(q(\cdot \mid x), Y)`$.
Both expectations are explicit:
- the outer one is the mean over items;
- the inner one is estimated either by one held-out label per item (the realistic single-label evaluation) or by the mean over a held-out panel of ratings (the unbiased per-sample risk).

Rules, for a label $`y`$ and one-hot vector $`e_{y}`$:
- **single-label L1:** $`\sum_{k} |q_{k} - e_{y,k}| = 2\,\mathrm{TVD}(q, e_{y}) = 2(1 - q_{y})`$;
- **Brier:** $`\sum_{k} (q_{k} - e_{y,k})^{2}`$;
- **log loss:** $`-\log q_{y}`$, natural log, with every forecast floored as $`(1 - K\epsilon)q + \epsilon`$, $`\epsilon = 10^{-6}`$ (the repository convention);
- **RPS (secondary):** ranked probability score in the order contradiction < neutral < entailment. NLI labels are nominal, so RPS is reported only as a secondary rule.

Distributional reference: **TVD to the estimated label distribution**, $`\frac{1}{2}\sum_{k} |q_{k} - \hat{p}_{k}|`$, which needs many ratings per item.

Theory (to be checked in Lean): $`\mathbb{E}_{Y \sim p} \sum_{k} |q_{k} - e_{Y,k}| = 1 + \sum_{k} q_{k}(1 - 2p_{k})`$. This is linear in $`q`$, so it is minimized at the vertex $`e_{\arg\max p}`$, strictly when the maximum is unique. Brier: $`\sum_{k} (q_{k} - p_{k})^{2} + \sum_{k} p_{k}(1 - p_{k})`$, minimized only at $`q = p`$.

## Data

The 600 ChaosNLI-SNLI items in the frozen Experiment 39 bundle (`study_a_bundle.npz`, SHA-256 `a6271b7a…`, the bundle rebuilt for Experiment 69). Each item has:
- 100 ChaosNLI ratings;
- the original SNLI annotator labels (`old_labels`: 5 per item, 4 for two items), read from `chaosNLI_snli.jsonl` in the same raw folder;
- forecasts from the five frozen frontier judges: `gpt-6-astra`, `claude-opus-5-5`, `kimi-k3`, `glm-5.3`, `deepseek-v4.1-flash`. Invalid forecasts become uniform, and all forecasts are floored at 1e-6 (Experiment 57 loader).

Label codes follow the bundle: 0 contradiction, 1 neutral, 2 entailment. These items were used by earlier experiments, so they carry prior exposure.

**Rating split (primary design A).** Per item, the 100 ChaosNLI ratings are permuted with seed `SeedSequence([20261201, 76, item_index])` and split into three disjoint parts, independent given the item:
- **Y:** 1 rating, the single label;
- **A:** 49 ratings, the oracle forecaster $`\hat{p}_{A}`$;
- **B:** 50 ratings, the reference $`\hat{p}_{B}`$ for TVD-to-distribution and for the panel version of the inner expectation.

**Secondary designs.**
- **B-SNLI:** Y is one original SNLI label (seeded), the oracle forecaster is the 100-rating ChaosNLI distribution, and the TVD reference is the same ChaosNLI distribution. The original and ChaosNLI annotator pools differ, so a population shift is possible.
- **C-SNLI-only:** Y is one original SNLI label, and the oracle forecaster is the remaining 3 or 4 SNLI labels (floored).

## Forecasters

Twelve base forecasters:
- each judge's forecast and its argmax one-hot (10 forecasters);
- $`\hat{p}_{A}`$ and its argmax one-hot (2 forecasters).

Temperature family for every base distribution: $`q^{(T)} \propto q^{1/T}`$ for $`T \in \lbrace 0, 0.25, 0.5, 0.75, 1, 1.5, 2, 4, \infty \rbrace`$. $`T = 0`$ is the argmax one-hot (ties split evenly) and $`T = \infty`$ is uniform. Every forecast is floored as above before scoring. "Calibrated" temperature: $`T^{\ast}`$ minimizing log loss of the judge on the Experiment 39 dev split (420 items) against all 100 ChaosNLI ratings, over a fine grid $`\log T \in [-3, 3]`$, step 0.01. It is reported on the test split (180 items) only.

## Uncertainty

Percentile bootstrap clustered by SNLI image group (items sharing an image resample together), 2,000 draws, paired across forecasters. Two-sided bootstrap p-values, Holm–Bonferroni within each declared family.

## Predictions (design A, single-label inner expectation unless stated)

- **H1 (L1 rewards sharpening).** For each of the 6 base distributions (5 judges and $`\hat{p}_{A}`$), mean single-label L1 decreases as $`T`$ decreases through the grid, and $`T = 0`$ has the lowest L1. Prediction: strictly monotone for at least 5 of the 6, under the panel inner expectation (lower variance). In particular, argmax($`\hat{p}_{A}`$) has lower single-label L1 than $`\hat{p}_{A}`$, with the 95% interval excluding 0.
- **H2 (proper rules punish it).** $`\hat{p}_{A}`$ has lower Brier and lower log loss than its argmax and than its $`T = 0.5`$ and $`T = 2`$ versions, with intervals excluding 0. For every judge, the grid temperature minimizing Brier and the one minimizing log loss are both above 0 (not argmax).
- **H3 (ranking reversals).** For the pair ($`\hat{p}_{A}`$, argmax $`\hat{p}_{A}`$) and for each judge's (honest, argmax) pair, 6 pairs in all: L1 prefers the argmax and Brier prefers the honest forecast, both Holm-significant (Holm over 6 pairs times 2 rules = 12 tests). Prediction: the oracle pair and at least 3 of 5 judge pairs reverse. Among the 45 pairs of the 10 judge forecasters (honest and argmax), count the pairs where L1 and Brier disagree in sign with both Holm-significant (Holm over 90 tests). This count is exploratory, with no prediction.
- **H4 (distributional reference behaves properly).** TVD to $`\hat{p}_{B}`$ is lower for $`\hat{p}_{A}`$ than for its argmax (interval excluding 0), and its grid minimum over $`T`$ is at $`T \in \lbrace 0.75, 1, 1.5 \rbrace`$. For at least 4 of 5 judges, the honest forecast has lower TVD to $`\hat{p}_{B}`$ than its argmax.
- **H5 (calibrated temperature).** On the test split, each judge's $`T^{\ast}`$ version has lower log loss and lower Brier than its argmax version for all 5 judges.

**Secondary designs B-SNLI and C-SNLI-only:** report the signs of the H1 to H3 contrasts. Their outcomes do not change the verdict.

## Lean 4 (Lean 4.36.0, Mathlib v4.36.0)

1. On a finite simplex, $`\mathbb{E}_{Y \sim p} \sum_{k} |q_{k} - e_{Y,k}| = 1 + \sum_{k} q_{k}(1 - 2p_{k})`$.
2. Its minimizer over the simplex is the vertex at the argmax of $`p`$, strictly if the maximum is unique; hence the truthful forecast is strictly beaten when $`p`$ is not a vertex.
3. Brier identity $`\mathbb{E}_{Y \sim p} \sum_{k} (q_{k} - e_{Y,k})^{2} = \sum_{k} (q_{k} - p_{k})^{2} + \sum_{k} p_{k}(1 - p_{k})`$ and strict propriety. Existing repository results are cited where they exist; log-loss strict propriety is cited from Experiment 71.

Exact-fraction numerical checks run before the Lean proofs.

## Mega QA

- Every script is run twice, and the outputs are compared by hash.
- `pytest`.
- An adversarial review goes in the README.
- No second-model pass is planned.

Failures and deviations are reported as found.
