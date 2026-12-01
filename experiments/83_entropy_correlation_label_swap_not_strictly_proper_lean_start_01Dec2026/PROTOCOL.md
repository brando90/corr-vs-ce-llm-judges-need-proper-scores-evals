# Experiment 83 protocol (pre-registered 12-01-2026, before any analysis script was written or run)

**TLDR:** Test the claim that the *entropy correlation* of Uma et al. (2020), one of the soft evaluation metrics listed by Plank (EMNLP 2022, Section 4), does not identify the human label distribution: permuting a forecast's labels item by item (for two labels, $`q \mapsto 1 - q`$) leaves every item's Shannon entropy, and hence the entropy correlation, unchanged, while the Brier score and log loss strictly worsen. Spend: \$0. No model calls; existing frozen judge forecasts and public ratings only.

## Definitions

- Items $`i = 1, \dots, n`$, human label distribution $`p_{i}`$ over $`K`$ labels, forecast $`q_{i}`$.
- Shannon entropy $`H(q) = -\sum_{k} q_{k} \log q_{k}`$ (natural log).
- **Entropy correlation** $`\mathrm{EC}(p, q) = \mathrm{Pearson}_{i}\big(H(p_{i}), H(q_{i})\big)`$ across items (Uma et al., 2020, as described by Plank, 2022: "Pearson's correlation between instance-level entropy scores of human soft labels and model predictions"). Higher is better. It is undefined when either entropy vector is constant across items (zero variance).
- **Expected Brier score** of $`q`$ under $`p`$: $`\mathbb{E}_{Y \sim p} \sum_{k} (q_{k} - 1[Y = k])^{2} = \sum_{k} (q_{k} - p_{k})^{2} + \sum_{k} p_{k}(1 - p_{k})`$. Lower is better.
- **Expected log loss**: $`\mathbb{E}_{Y \sim p}[-\log q_{Y}]`$. Lower is better.

## Claims (Part A: mathematics; numerics first, then Lean 4)

- **A1.** $`H(1 - q) = H(q)`$ for binary forecasts; more generally $`H(q \circ \sigma) = H(q)`$ for any label permutation $`\sigma`$.
- **A2.** For any forecasts $`q_{i}`$ and per-item permutations $`\sigma_{i}`$, $`\mathrm{EC}(p, q \circ \sigma) = \mathrm{EC}(p, q)`$.
- **A3.** If the human entropies $`H(p_{i})`$ are not all equal, then $`\mathrm{EC}(p, p) = \mathrm{EC}(p, 1 - p) = 1`$ (binary). If they are all equal, EC is undefined for both (the condition is necessary).
- **A4.** Binary: expected Brier of $`1 - p_{i}`$ minus that of $`p_{i}`$ is $`(1 - 2p_{i})^{2}`$, positive iff $`p_{i} \neq 1/2`$; summed over items it is positive iff some $`p_{i} \neq 1/2`$.
- **A5.** Binary, $`0 < p_{i} < 1`$: expected log loss of $`1 - p_{i}`$ minus that of $`p_{i}`$ is $`(2p_{i} - 1)\log\frac{p_{i}}{1 - p_{i}}`$, positive iff $`p_{i} \neq 1/2`$.
- **A6.** On items with $`p_{i} \neq 1/2`$ the swapped forecast puts its mode on the human minority label, so its top-1 agreement with the human majority label is 0 on those items.
- **A7.** EC is invariant to any forecast whose entropies are a positive affine function of the human entropies (it is a Pearson correlation), so EC $`= 1`$ does not imply $`q = p`$ even without label permutation.
- **Claimed-false checks (must fail):** "EC $`= 1`$ implies $`q_{i} = p_{i}`$"; "EC $`= 1`$ implies minimal Brier"; "the swap result holds with constant human entropies" (EC undefined).

Status label until Lean compiles: "numerically checked, Lean pending". Lean target: binary case over `ℝ` with Mathlib's `Real.binEntropy` (A1 binary, A2 binary swap, A3, A4, A5 as general theorems over `Fin n`, plus one concrete instance with non-constant entropies). The $`K`$-class permutation statement A1/A2 is checked numerically; if it is also compiled, the README says so.

**Exploratory (numerics only, no prediction):** with only $`d`$ human labels per item, EC is computed against plug-in entropies $`\hat H_{i}`$. Is the truthful forecast still the maximizer of expected EC, or can another forecast beat it? Simulated on stated synthetic laws; labeled as a synthetic check.

## Part B: real data illustration (pre-registered)

**Data.** The 600 ChaosNLI-SNLI items of the frozen Experiment 39 bundle (`study_a_bundle.npz`, SHA-256 `a6271b7a…`, loaded with the Experiment 57 loader), 100 ChaosNLI ratings per item, $`K = 3`$ (0 contradiction, 1 neutral, 2 entailment), and the five frozen frontier judge forecasts (`gpt-6-astra`, `claude-opus-5-5`, `kimi-k3`, `glm-5.3`, `deepseek-v4.1-flash`). These items were used by earlier experiments (prior exposure).

**Split.** Per item, the 100 ratings are permuted with seed `SeedSequence([20261201, 83, item_index])`: rating 0 is the single held-out label $`Y`$; ratings 1–49 give $`\hat p_{A}`$ (an oracle forecaster); ratings 50–99 give $`\hat p_{B}`$, the reference for human entropies and for the panel version of each proper score. All forecasts are floored as $`(1 - K\epsilon)q + \epsilon`$, $`\epsilon = 10^{-6}`$ (repository convention).

**Forecasters.** Six bases ($`\hat p_{A}`$ and the five judges). For each base $`q`$, two entropy-preserving relabelings:
- **reverse**: within each item, the largest probability moves to the label with the smallest, and so on (sorted-order reversal; ties broken by label index);
- **cyclic**: $`q'_{k} = q_{(k + 1) \bmod 3}`$.

**Metrics.** EC against $`H(\hat p_{B, i})`$ (primary for H1); panel Brier and panel log loss (mean over the 50 B ratings of each item; primary for H2); single-label Brier and log loss on $`Y`$ (secondary); top-1 agreement with the B majority (secondary).

**Uncertainty.** Percentile bootstrap clustered by SNLI image group (the bundle's `groups`), 2,000 draws, paired across forecasters, seed `SeedSequence([20261201, 83, 0])`. Two-sided bootstrap p-values; Holm–Bonferroni over the declared family.

**Hypotheses.**
- **H1 (EC blind).** For all 6 bases and both relabelings (12 pairs), $`|\mathrm{EC}(q') - \mathrm{EC}(q)| < 10^{-12}`$.
- **H2 (proper scores see it).** For all 12 pairs, panel Brier of $`q'`$ minus panel Brier of $`q`$ is positive, and the same for panel log loss, with 95% intervals excluding 0, Holm over 24 tests at 0.05.
- **H3 (exploratory, no prediction).** Across the 18 forecasters, count the forecaster pairs ordered differently by EC (higher better) and by panel Brier (lower better), and report the rank correlation between the two orderings. Report each judge's EC.

**Failure reporting.** Any hypothesis that fails is reported as failed; no amendment after seeing results without a dated amendment file.
