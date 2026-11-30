# Experiment 75 protocol (pre-registered 11-30-2026, before analysis script runs)

**TLDR:** Pre-registered evaluation on the five public multi-annotator human-rating sets (`ChaosNLI` SNLI/MNLI-m/alphaNLI and `DICES` 350/990) comparing six objectives over the same 5-judge mixture-and-temperature family: `pearson_fit`, `cov_fit` (raw covariance), `scalar_mse_fit` (direct unnormalized scalar MSE / RMSE / predictive $R^2$), `indep_sample_mse_fit` (independent judge-sample paired MSE, testing Experiment 74 anti-properness on real human ratings), `proper_fit` (primary Brier / normalized RPS), `ce_fit` (cross-entropy), and the constant `base_rate` baseline. Spend: \$0 (CPU only, existing frozen judge forecasts, no model calls).

## Data, splits, and prior exposure

- **Loader and bundle:** Read `experiments/39_proper_score_vs_d_study_budget_allocation_start_26Nov2026/data/processed/study_a_bundle.npz` through `experiments/57_*/scripts/frozen.py` (`experiments/44_*/src/lib44.py`: invalid raw judge forecasts become uniform, all probabilities floored at $10^{-6}$).
- **Datasets and five frozen judges (`gpt-6-astra`, `claude-opus-5-5`, `kimi-k3`, `glm-5.3`, `deepseek-v4.1-flash`):**

| Dataset key | Label | Items | Categories $K$ | Scale type | Primary proper loss | Role |
|---|---|---:|---:|---|---|---|
| `chaosnli_snli` | ChaosNLI SNLI | 600 | 3 | unordered | Brier | 3-class nominal |
| `chaosnli_mnli` | ChaosNLI MNLI-m | 600 | 3 | unordered | Brier | 3-class nominal |
| `chaosnli_alphanli` | ChaosNLI alphaNLI | 400 | 2 | binary | Brier | binary control |
| `dices350` | DICES-350 | 350 | 3 | ordered (`No < Unsure < Yes`) | normalized RPS | 3-class ordinal |
| `dices990` | DICES-990 subset | 400 | 3 | ordered (`No < Unsure < Yes`) | normalized RPS | 3-class ordinal |

- **Prior exposure:** All five rating sets and frozen judge outputs were previously used in Experiments 28–72; this is a retrospective re-analysis on fresh random 50/50 group splits with zero new model calls and zero new human rating collection.
- **Group-level split (leak-free):** For each dataset index $d \in \{0,1,2,3,4\}$, split unique groups 50/50 into train and held-out test using `SeedSequence([20261130, 75, d])` (SNLI groups items sharing an image ID; elsewhere each item is its own group). No group or rater of an item appears in both splits. Retained failures/missingness follow the shared loader (`forecast_array(..., drop_invalid=False)`).

## Hypothesis family and matched optimizer

- **Family (6 parameters):** Convex mixture of the 5 frozen judges' forecasts $w = \operatorname{softmax}(\theta_{0:5})$, followed by temperature scaling $\tau = \exp(\operatorname{clip}(\theta_5, -4, 4))$ and uniform $10^{-6}$ smoothing (`lib44.temper`). Coding numeric ratings as $r \in \{0,\dots,K-1\}$, item forecast mean $\mu_q(i) = \sum_r r\,q_i(r)$ and forecast variance $S_q(i) = \sum_r r^2 q_i(r) - \mu_q(i)^2$.
- **Optimizer:** `scipy.optimize.minimize(..., method="Nelder-Mead", options=dict(maxiter=3000, xatol=1e-6, fatol=1e-10))` from 8 fixed starts (`SeedSequence([20261130, 75, 99])`: uniform $\tau=1$, 5 judge-dominant starts, and 2 Gaussian starts), keeping the best training objective. All objectives except the constant `base_rate` share this exact family and budget; because correlation/tempered-mixture objectives are non-convex, results reflect this optimizer, starts, and budget without a global-optimum certificate.

## Training objectives compared

1. **`pearson_fit`:** Minimize $-\operatorname{Corr}(\mu_q(I), \bar{Y}(I))$ on training items (penalty `1.0` if $\operatorname{sd}(\mu_q) < 10^{-12}$).
2. **`cov_fit`:** Minimize $-\operatorname{Cov}(\mu_q(I), \bar{Y}(I))$ over training items (population divisor $N_{\mathrm{tr}}$).
3. **`scalar_mse_fit`:** Minimize mean individual-rating scalar MSE $\frac{1}{N_{\mathrm{tr}}}\sum_{i\in\mathrm{tr}} \sum_r \hat{p}_i(r)\,(\mu_q(i) - r)^2$ (equivalent on fixed training targets to minimizing $\mathrm{RMSE}$ and maximizing predictive $R^2$).
4. **`indep_sample_mse_fit`:** Minimize independent judge-sample paired MSE $\frac{1}{N_{\mathrm{tr}}}\sum_{i\in\mathrm{tr}} [(\mu_q(i) - \bar{Y}_i)^2 + S_q(i) + \widehat{V}_i]$, testing Experiment 74 anti-properness on real human ratings.
5. **`proper_fit`:** Minimize the dataset's primary proper score (`brier` on ChaosNLI, `nrps` on DICES) on individual training ratings.
6. **`ce_fit`:** Minimize cross-entropy (`ce`, nats) on individual training ratings (secondary proper comparator).
7. **`base_rate`:** Constant pooled training marginal distribution $(1 - K\cdot 10^{-6})\bar{p}_{\mathrm{tr}} + 10^{-6}$.

## Held-out metrics (all items weighted equally after within-item expectation)

- **Primary proper risk (`brier` or `nrps`)** using the unbiased per-sample estimator (`lib44.risk_items`), plus target-normalized skill $1 - \mathrm{Risk}(q)/\mathrm{Risk}(\text{base\_rate})$.
- **Unnormalized individual scalar MSE** $\frac{1}{N_{\mathrm{te}}}\sum_{i\in\mathrm{te}}\sum_r \hat{p}_i(r)(\mu_q(i)-r)^2$, **$\mathrm{RMSE} = \sqrt{\mathrm{MSE}}$** (in rating units), item-mean **predictive $R^2_{\mathrm{mean}} = 1 - \mathrm{MSE}(\mu_q,\bar{Y})/\operatorname{Var}(\bar{Y})$** alongside Pearson $r$, offset penalty $(\bar{\mu}_q - \bar{Y}_{\mathrm{te}})^2/\operatorname{Var}(\bar{Y})$, and scale penalty $(\operatorname{sd}(\mu_q)/\operatorname{sd}(\bar{Y}) - r)^2$, plus individual-rating predictive $R^2_{\mathrm{ind}} = 1 - \mathrm{MSE}(\mu_q, Y)/\operatorname{Var}_{\mathrm{ind}}(Y)$.
- **Independent judge-sample paired MSE** $\frac{1}{N_{\mathrm{te}}}\sum_{i\in\mathrm{te}} [(\mu_q(i) - \bar{Y}_i)^2 + S_q(i) + \widehat{V}_i]$, mean judge conditional variance $\mathbb{E}[S_q]$, and empirical human disagreement variance $\mathbb{E}[\widehat{V}_i]$.
- **Secondary metrics:** `ce` (nats), `tvd`, `pearson` $r$, `spearman`, temperature $\tau$.

## Pre-registered contrasts, uncertainty, and definition of "beats"

Method $A$ beats method $B$ on metric $M$ iff held-out $M(A) < M(B)$ (lower is better for proper risks and MSE) AND the paired two-sided Holm-adjusted $p < 0.05$ with the 95% group-clustered percentile bootstrap interval (`B = 2000` draws, seed `SeedSequence([20261130, 75, dataset_idx, 7])`) excluding zero. Holm–Bonferroni correction is applied simultaneously across the **20 pre-registered primary tests** (4 contrasts $\times$ 5 datasets):

1. **H1 (`scalar_mse_fit` vs `pearson_fit` on held-out scalar MSE; 5 datasets):** Contrast `MSE(pearson_fit) - MSE(scalar_mse_fit) > 0`.
2. **H2 (`scalar_mse_fit` vs `cov_fit` on held-out scalar MSE; 5 datasets):** Contrast `MSE(cov_fit) - MSE(scalar_mse_fit) > 0`.
3. **H3 (`proper_fit` vs `scalar_mse_fit` on primary proper risk; 4 three-level datasets + `alphaNLI` binary control):** Contrast `Primary(scalar_mse_fit) - Primary(proper_fit) > 0` on 3-level sets (`SNLI`, `MNLI-m`, `DICES-350`, `DICES-990`); on binary `alphaNLI` ($K=2$, where scalar MSE $= \frac{1}{2}$ Brier), expect near-zero gap.
4. **H4 (`indep_sample_mse_fit` anti-properness vs `proper_fit` on primary proper risk; 5 datasets):** Contrast `Primary(indep_sample_mse_fit) - Primary(proper_fit) > 0` on primary proper score, alongside descriptive check that `indep_sample_mse_fit` achieves lower held-out independent-draw MSE by collapsing judge spread $\mathbb{E}[S_q]$.
5. **H5 (Exact algebraic invariants on every test split):** Verify $|\mathrm{R}^2_{\mathrm{mean}} - (r^2 - \text{offset} - \text{scale})| < 10^{-12}$, $|\mathrm{IndepMSE} - (\mathrm{ScalarMSE} + \mathbb{E}[S_q])| < 10^{-12}$, and $|\mathrm{ScalarMSE} - 0.5\,\mathrm{Brier}| < 10^{-12}$ on binary `alphaNLI`.
6. **Sensitivity sweep (descriptive):** Ten additional random group splits (`SeedSequence([20261130, 75, dataset_idx, s])`, $s=1\dots 10$), reporting point-estimate signs of H1–H4.

All failures, reversals, and non-significant cells will be reported verbatim without modifying hypotheses.
