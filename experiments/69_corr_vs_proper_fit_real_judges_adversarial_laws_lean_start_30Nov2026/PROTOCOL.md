# Experiment 69 protocol (pre-registered 11-30-2026, before any part-1 script was written or run)

**TLDR:** This file fixes the data, the split, the fitted family, the objectives, the optimizer, the metrics and the predictions for part 1 (real data) before the analysis runs. Parts 2 (adversarial search over finite laws) and 3 (Lean) are mathematics and need no pre-registration. Spend: \$0. The experiment uses the existing frozen forecasts and makes no model calls.

## Part 1: fit a post-hoc forecast map by maximizing correlation or by minimizing a proper score

**Data.** The five frozen frontier judges (`gpt-6-astra`, `claude-opus-5-5`, `kimi-k3`, `glm-5.3`, `deepseek-v4.1-flash`, temperature 0) on five public multi-annotator rating sets, read through the Experiment 57 loader (`experiments/57_*/scripts/frozen.py`; invalid forecasts become uniform, and every forecast is floored at 1e-6). The sets are:

| Set | Items | Rating levels | Role |
|---|---|---|---|
| ChaosNLI SNLI | 600 | 3, nominal | main |
| ChaosNLI MNLI-m | 600 | 3, nominal | main |
| ChaosNLI alphaNLI | 400 | 2 | binary control |
| DICES-350 | 350 | 3, ordinal | main |
| DICES-990 subset | 400 | 3, ordinal | main |

Each item has 69 to 123 human ratings. These ratings were used by Experiments 28 to 62, so they carry prior exposure; no new ratings are collected.

**Split.** Per set, one split: groups go 50/50 to train and test, seed `SeedSequence([20261130, 69, set_index])`. SNLI items that share an image form one group; elsewhere each item is its own group. No item is in both splits. The fit uses all train ratings and the evaluation all test ratings.

**Family.** The fitted forecast is $`q_{\theta}(x) = \mathrm{temper}(\sum_{j} w_{j} P_{j}(x), \tau)`$. The weights $`w`$ are a softmax over 5 logits, and $`\tau = e^{t}`$, so the family has 6 parameters.

**Objectives on train.** All five use the same family, optimizer and budget.
- **Pearson-fit:** maximize Pearson's r between the readout $`s_{\theta}(x) = \mathbb{E}_{q_{\theta}}[r]`$ (ratings coded $`0, \dots, K-1`$, the loader's level order) and the item's mean human rating.
- **Spearman-fit:** the same with Spearman's rank correlation.
- **Brier-fit, RPS-fit, CE-fit:** minimize the mean train Brier score, normalized ranked probability score (RPS) or cross-entropy (CE, the log score). Each is the unbiased per-sample risk, averaged over an item's ratings and then over items.
- **Primary proper fit:** Brier-fit on the ChaosNLI sets and RPS-fit on DICES (the repository's primary rule per set).

**Correlation, then least-squares recalibration.** Take the Pearson-fit $`\theta`$. Fit $`\hat{s} = a + b\,s_{\theta}`$ by least squares to the train item means, then clip to $`[0, K-1]`$. Decode by the mean-matched exponential tilt of the Pearson-fit forecast, $`q'(r) \propto q_{\theta}(r)\,e^{\lambda r}`$ with $`\mathbb{E}_{q'}[r] = \hat{s}`$. This uses only the mean information correlation recovers and changes the forecast as little as possible in Kullback–Leibler divergence. For $`K = 2`$ the tilt is exactly $`(1-\hat{s}, \hat{s})`$. Secondary decoder: the maximum-entropy law with mean $`\hat{s}`$.

**Selection variants (secondary).** Choose one raw judge out of the five by train Pearson, train Spearman or train primary proper risk (exhaustive search), and report its raw test metrics.

**Optimizer.** Nelder–Mead (scipy), from 8 fixed starts: uniform weights with $`\tau = 1`$; each judge dominant (logit 3, others 0) with $`\tau = 1`$; and two starts from `SeedSequence([20261130, 69, 99])`. Each start runs at most 3,000 iterations, and the best train objective is kept. The objectives are not convex, so results reflect this optimizer, these starts and this budget.

**Test metrics.**
- Brier, normalized RPS, CE, mean total variation distance (TVD) to each item's empirical rating distribution, and Pearson and Spearman of the readout with the item mean.
- Skill $`= 1 - \mathrm{risk}/\mathrm{risk}_{\mathrm{base}}`$, where the base-rate forecast is the train marginal rating distribution.
- "CE" is cross-entropy throughout (repository convention), not calibration error.

**Primary comparisons.** Five sets times two comparisons, ten tests in all:
- (C1) test primary risk of the Pearson-fit forecast minus that of the primary proper fit;
- (C2) test primary risk of correlation-then-least-squares-then-tilt minus that of the primary proper fit.

Positive means the proper fit is better. Uncertainty: item-clustered (group-clustered on SNLI) percentile bootstrap over test groups, 2,000 draws, with two-sided bootstrap p-values and Holm–Bonferroni across the ten.

**Predictions (from the theory in Experiment 68).**
- **H1.** C1 is positive with Holm-adjusted p < 0.05 in at least 4 of the 5 sets. Reason: correlation ignores level and scale, and the shape of the distribution beyond its mean.
- **H2.** C2 is positive with Holm-adjusted p < 0.05 in at least 3 of the 4 three-level sets. Reason: least squares recovers only the mean, and with three levels the mean does not determine the law.
- **H3 (binary control).** On alphaNLI, the 95% interval of C2 includes 0, because with two levels the recovered mean is the whole distribution. A positive and significant C2 on alphaNLI falsifies H3. It would mean the remaining gap comes from the family or the optimizer rather than from identification.
- **H4 (secondary, descriptive).** The Pearson-fit forecast has test Pearson at least that of the primary proper fit minus 0.02 in every set. Correlation does not penalize the proper fit much on its own metric.

**Sensitivity (reported, not used for the hypotheses).** Ten more split seeds (`SeedSequence([20261130, 69, set_index, s])`, s = 1..10): signs of C1 and C2 only.

**Failures and deviations** are reported as found. No outcome-dependent change is made to the hypotheses.

## Part 2 and part 3

Part 2 (`scripts/adversarial_laws.py`) searches random and adversarial finite laws with K = 2, 3, 4, 5 for cases where correlation-optimal plus affine least squares plus a fixed mean-to-law decoder matches the Brier and RPS optimum. Theory predicts matches only when the laws are determined by their means (binary, the decoder's own family, or endpoint point masses). Part 3 (`lean/`) proves the items Experiment 68 left pending.
