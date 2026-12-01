# Experiment 82 Protocol: Continuous Ranked Probability Score (CRPS) vs. Correlation and MSE on Pavlick & Kwiatkowski (2019)

**Pre-registration date:** 12-01-2026 (originally committed as Experiment 78 at local commit `ed81fd1` before renumbering to 82 under `AGENTS.md` after `origin/main` `e092800` claimed 78–81)  
**Status:** Frozen before any analysis script (`run_exp82.py`) is written or run.  
**Random seed:** `20261201` (every data split, model initialization, and bootstrap draw).

## 1. Dataset and Exclusion Note

- **Dataset:** Pavlick & Kwiatkowski (TACL 2019, *"Inherent Disagreements in Human Textual Inferences"*, `epavlick/NLI-variation-data`, file `sentence-pair-analysis/preprocessed-data.jsonl`).
  - **Scope:** 496 Natural Language Inference (NLI) premise–hypothesis pairs across 5 sub-tasks (`mnli`, `dnc`, `rte2`, `joci`, `snli`), each carrying 15 to 45 continuous human plausibility ratings (median 40) on `[-50, +50]`.
  - **Source provenance:** Publicly retrieved from GitHub (`epavlick/NLI-variation-data/master/sentence-pair-analysis/preprocessed-data.jsonl`).
- **FairPrism exclusion:** `microsoft/FairPrism` (Fleisig et al., ACL 2023) is access-gated behind an email application (`fairprism@microsoft.com`) and is therefore excluded from this experiment.

## 2. Metrics

Let $F$ be a forecast cumulative distribution function (CDF) on $\mathbb{R}$ and $y \in \mathbb{R}$ a held-out individual human rating.

1. **Primary metric — Unbiased per-sample Continuous Ranked Probability Score (CRPS):**
   $$\mathrm{CRPS}(F, y) = \int_{-\infty}^{\infty} \big(F(t) - \mathbf{1}\{y \le t\}\big)^2 \, dt.$$
   Lower is better (range $[0, \infty)$; on `[-50, +50]`, typical scale is `0` to `100`).
   - For a finite discrete / empirical distribution $F = \frac{1}{M}\sum_{j=1}^M w_j \delta_{z_j}$ (weighted or uniform $w_j = 1/M$), we compute the exact piecewise-constant integral:
     $$\mathrm{CRPS}(F, y) = \sum_{j} w_j |z_j - y| - \frac{1}{2}\sum_{i, j} w_i w_j |z_i - z_j|.$$
   - For a point-mass forecast $\delta_\mu$, $\mathrm{CRPS}(\delta_\mu, y) = |y - \mu|$ (mean absolute error).
   - For a Gaussian forecast $\mathcal{N}(\mu, \sigma^2)$ ($\sigma > 0$), we use the exact closed form (Gneiting & Raftery, 2007):
     $$\mathrm{CRPS}(\mathcal{N}(\mu, \sigma^2), y) = \sigma \left[ \frac{y-\mu}{\sigma}\big(2\Phi\!\left(\tfrac{y-\mu}{\sigma}\right) - 1\big) + 2\phi\!\left(\tfrac{y-\mu}{\sigma}\right) - \frac{1}{\sqrt{\pi}} \right],$$
     falling back to $|y - \mu|$ if $\sigma = 0$.
   - We also report normalized CRPS ($\mathrm{nCRPS} = \mathrm{CRPS} / 100$ on `[-50, +50]`) and base-rate CRPS Skill Score ($\mathrm{CRPSS} = 1 - \mathrm{mean}(\mathrm{CRPS}(F)) / \mathrm{mean}(\mathrm{CRPS}(\text{Constant-Base}))$).
2. **Secondary metrics (computed on each forecast's scalar mean $\mu(F)$ vs. held-out $Y$):**
   - Mean Squared Error (MSE): $\frac{1}{n}\sum_{i=1}^n (Y_i - \mu(F_i))^2$ (lower is better).
   - Pearson linear correlation $r$, Spearman rank correlation $\rho$, and Kendall rank correlation $\tau_b$ (higher is better).

## 3. Experimental Designs

### Design A: Disjoint Rating-Split Identification on Real Continuous Human Ratings

For each item $i \in \{1, \dots, N\}$ ($N = 496$), randomly permute its $m_i$ human ratings (fixed seed `20261201`) and partition them into three conditionally independent, non-overlapping subsets:
- **$Y_i^{\text{single}}$** ($1$ rating): single held-out human rating per item (primary unbiased risk target).
- **$A_i$** ($\lfloor (m_i - 1)/2 \rfloor \ge 7$ ratings): estimation subset used to construct five forecasts:
  1. `Oracle-Emp`: empirical distribution $\hat{F}_{A,i}$ over $A_i$.
  2. `Oracle-Gauss`: Gaussian $\mathcal{N}(\hat{\mu}_{A,i}, \hat{\sigma}_{A,i}^2)$ matching the exact sample mean and population variance of $A_i$ ($\frac{1}{|A_i|}\sum_{z \in A_i} (z - \hat{\mu}_{A,i})^2$).
  3. `Point-Mean`: degenerate point mass $\delta_{\hat{\mu}_{A,i}}$ at the mean of $A_i$.
  4. `Sampled-1`: single random draw $Z_i \sim \hat{F}_{A,i}$ (point mass $\delta_{Z_i}$, fixed seed `20261201`).
  5. `Constant-Base`: leave-one-item-out equal-item-weighted mixture $\bar{F}_{-i} = \frac{1}{N-1}\sum_{j \neq i} \hat{F}_{A,j}$ (uses zero features of item $i$).
- **$B_i$** ($\lceil (m_i - 1)/2 \rceil \ge 7$ ratings): held-out panel subset used to evaluate low-variance panel-averaged unbiased risk $\frac{1}{|B_i|}\sum_{y \in B_i} \mathrm{CRPS}(F_i, y)$ as a secondary check.

**Leak-free disagreement stratification (secondary):** Split the $N=496$ items at the median of their $A_i$ sample standard deviation $\hat{\sigma}_{A,i}$ into `Low-Disagreement` and `High-Disagreement` halves (strictly independent of $Y_i^{\text{single}}$ and $B_i$).

### Design B: Premise-Grouped 5-Fold Item-Disjoint Text-Head Comparison

Group the 496 items by normalized `premise.strip().lower()` using 5-fold `GroupKFold` so **no premise appears in both training and test folds** (and no rater rating of any test item enters training or calibration). Each training item receives **one** observed rating $Y_i^{\text{train}} \in A_i$ (the first rating in $A_i$); test evaluation uses $Y_i^{\text{single}}$ (primary) and $B_i$ (secondary).

Inside each training fold only:
- Build lexical + NLI features: word 1–2 gram TF-IDF (`max_features=300` on `premise + " [SEP] " + hypothesis`), premise/hypothesis token lengths, Jaccard token overlap, negation-mismatch indicator, and task one-hot indicators, standardized to zero mean / unit variance inside the training fold.
- Compare five heads:
  1. `Pearson-linear`: linear score $w^T x$ trained by L-BFGS-B (`maxiter=200`, fixed nonzero unit-norm random initialization `seed=20261201`) to maximize $\mathrm{Corr}(X_{\text{tr}} w, Y_{\text{tr}}) - 0.01\|w\|_2^2$; outputs point mass $\delta_{w^T x}$.
  2. `MSE-linear`: ridge regression (`RidgeCV` over alphas `[0.1, 1.0, 10.0, 100.0, 1000.0]` via inner `GroupKFold`) outputting point mass $\delta_{\hat{y}}$.
  3. `Dist-CE-bins`: multinomial logistic regression (`LogisticRegression(C=0.5, max_iter=500)`) trained on 11 uniform bin centers `{-50, -40, ..., +50}` (nearest bin center to $Y_i^{\text{train}}$), outputting a discrete distribution over those 11 points evaluated by exact continuous CRPS.
  4. `Pearson-cal` and `MSE-cal`: 1D multinomial logistic regression (`LogisticRegression(C=1.0, max_iter=500)`) fitted on inner 4-fold out-of-fold raw scores vs. the 11 uniform bin centers, outputting a discrete distribution over `{-50, -40, ..., +50}`.
  5. `Constant-Base`: fold-training empirical distribution (equal item weight over training fold's $Y_i^{\text{train}}$).

## 4. Resampling Unit, Paired Tests, and Primary Hypotheses

- **Resampling unit:** Premise cluster (`premise.strip().lower()`), **2,000 bootstrap draws** with fixed seed `20261201`, reporting `mean [95% CI]` and two-sided paired permutation/bootstrap $p$-values (for correlation differences, recompute correlations on each cluster-bootstrap draw).
- **Definition of "beats":** A forecast $F$ beats comparator $G$ iff $F$ achieves a strictly lower held-out proper loss (CRPS) AND the pre-registered two-sided paired test is significant after **Holm–Bonferroni correction across the 6 primary endpoints** ($\alpha = 0.05$, 95% CI excluding 0).
- **Six pre-registered primary hypotheses (Design A & Design B, evaluated on `single` held-out rating $Y_i^{\text{single}}$):**
  - **H1:** `CRPS(Point-Mean) - CRPS(Oracle-Emp) > 0` (`Oracle-Emp` beats `Point-Mean` on CRPS while tying identically on $r, \rho, \tau_b, \text{MSE}$).
  - **H2:** `CRPS(Oracle-Gauss) - CRPS(Oracle-Emp) > 0` (`Oracle-Emp` beats `Oracle-Gauss` on CRPS, showing non-Gaussian shape beyond mean+variance matters, while tying identically on $r, \rho, \tau_b, \text{MSE}$).
  - **H3a (Pearson anti-properness):** `Pearson(Point-Mean) - Pearson(Sampled-1) > 0`.
  - **H3b (MSE vs. CRPS reversal):** `MSE(Sampled-1) - MSE(Point-Mean) > 0` (MSE favors point mean over a single draw, while CRPS favors `Oracle-Emp` over both).
  - **H4 (Positive CRPS skill):** `CRPS(Constant-Base) - CRPS(Oracle-Emp) > 0`.
  - **H5 (Design B text head):** `CRPS(Pearson-linear) - CRPS(Dist-CE-bins) > 0` on 5-fold premise-disjoint held-out `single` CRPS.
- **Secondary checks (explicitly labeled secondary):** Design A `panel` ($B_i$) CRPS comparisons, Low vs. High disagreement-half interaction on `CRPS(Point-Mean) - CRPS(Oracle-Emp)`, and Design B skill over `Constant-Base` + `Pearson-cal` vs. `Dist-CE-bins`. Null results will be reported explicitly.
