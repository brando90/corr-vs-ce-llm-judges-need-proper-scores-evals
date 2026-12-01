# Experiment 83 Protocol: Impropriety of Entropy Pearson Correlation (Uma et al., 2020 / Plank, 2022) on ChaosNLI-SNLI

**Pre-registration date:** 12-01-2026  
**Status:** Frozen and committed to `main` before any analysis script (`run_exp83.py`) or Lean proof is written or run.  
**Random seed:** `20261201`.

## 1. Research Question

Barbara Plank (EMNLP 2022, *"The 'Problem' of Human Label Variation: On Ground Truth in Data, Modeling and Evaluation"*, Section 4, p. 10675) surveys soft-label evaluation metrics and cites **entropy correlation** (Uma et al., HCOMP 2020, *"A Case for Soft-Loss Functions"*): Pearson's linear correlation $r\big(H(q), H(\hat{p}_B)\big)$ between the instance-level Shannon entropies of model predictions $q_i$ and human soft labels $\hat{p}_{B,i}$.
This experiment tests whether entropy correlation is an improper evaluation criterion that assigns maximal correlation ($r = +1$ / identical to the empirical oracle) to catastrophic label-permuted distributions and stays tolerant to severe temperature distortion, whereas item-level strictly proper scoring rules (multiclass Brier score and cross-entropy / log loss) cleanly penalize both failures using a single held-out rating per item.

## 2. Formal Verification Plan (Lean 4.36.0, Pure Lean over `Rat`, Zero Mathlib)

Formalize in `lean/EntropyCorrImproper.lean` (`lean/lean-toolchain` = `leanprover/lean4:v4.36.0`, zero `sorry`, standard axioms `[propext, Classical.choice, Quot.sound]` only):
1. `binary_flip_preserves_symm_uncertainty`: any symmetric uncertainty functional $u(1 - x) = u(x)$ assigns identical scores under probability flipping $q_i = 1 - p_i$.
2. `cleared_corr_one_of_eq`: on any finite item table with positive variance $\mathrm{Var}(x) > 0$, identical series ($y_i = x_i$) achieve strictly positive covariance and $\mathrm{Cov}(x, y)^2 = \mathrm{Var}(x)\mathrm{Var}(y)$ (exact Pearson $r = +1$).
3. `cleared_corr_one_of_pos_affine`: positive affine transforms $y_i = a x_i + b$ ($a > 0$) preserve Pearson $r = +1$, proving shift/scale blindness to systematic overconfidence or underconfidence in entropy.
4. `binary_flip_exact_brier_excess`: using multiclass Brier convention $\sum_{k=1}^K (q_k - \mathbf{1}\{y=k\})^2 \in [0, 2]$ ($= 2(q_1 - p_1)^2 + 2p_1(1-p_1)$ for $K=2$), probability flipping incurs exact per-item expected multiclass Brier excess $2(2p_i - 1)^2 > 0$ whenever $p_i \neq 1/2$, while symmetric uncertainty correlation remains $+1$.
5. `cyclic_shift3_preserves_gini_and_symm`: on 3-class simplex vectors $(a, b, c)$, cyclic label permutation $(b, c, a)$ preserves Gini/quadratic entropy $1 - (a^2 + b^2 + c^2)$ (and any cyclic-symmetric functional) identically, yielding cleared entropy Pearson $r = +1$ while incurring strictly positive multiclass Brier excess $(b-a)^2 + (c-b)^2 + (a-c)^2 > 0$ on every non-uniform distribution.
6. Concrete rational witnesses:
   - `witness_binary_flip_zero_acc`: two binary items `p = (9/10, 3/5)` vs. `q = (1/10, 2/5)` give exact Gini entropy correlation $+1$, majority accuracy dropping from `1` (`100%`) to `0` (`0%`), and mean multiclass Brier rising from `33/50` to `101/50` (excess `34/25`).
   - `witness_three_class_cyclic_shift`: two 3-class items `(4/5, 1/10, 1/10)` and `(1/2, 1/3, 1/6)` vs. their cyclic shifts give exact Gini entropy correlation $+1$ and strictly positive exact rational multiclass Brier excess.

## 3. Real-Data Evaluation Design (ChaosNLI-SNLI, Prior-Exposure Bundle)

- **Dataset & prior-exposure disclosure:** The frozen `600`-item ChaosNLI-SNLI bundle (`100` human labels per item across `K = 3` classes `[contradiction, neutral, entailment]`, `554` unique Stanford NLI image-group clusters) loaded via the Experiment 57 frozen loader (`experiments/57_*/scripts/frozen.py`). These ratings have prior exposure across earlier repository experiments (e.g., Experiments 28, 39, 64, 69, 75, 76); no frontier judge outputs or prompt tuning are used here.
- **Disjoint per-item rating partition (seed `20261201`):** For each item $i \in \{1, \dots, 600\}$, expand its `100` human class counts into a label array, permute deterministically (`rng = np.random.default_rng(20261201)`), and partition cleanly into three non-overlapping subsets:
  - $Y_i^{\text{single}}$ (`1` rating): single held-out human rating for primary unbiased proper-risk evaluation.
  - $A_i$ (`49` ratings): estimation subset forming empirical distribution $\hat{p}_{A,i}$.
  - $B_i$ (`50` ratings): independent held-out reference subset forming $\hat{p}_{B,i}$ for computing Uma et al.'s (2020) Shannon entropy target $H(\hat{p}_{B,i}) = -\sum_{k=1}^3 \hat{p}_{B,i}(k)\ln \hat{p}_{B,i}(k)$ (with $0 \ln 0 = 0$) and secondary panel-averaged scores.
- **Five forecasters evaluated on identical $Y_i^{\text{single}}$ and $B_i$:**
  1. `Oracle-Emp`: $\hat{p}_{A,i}$.
  2. `Cyclic-Shift`: deterministic cyclic label permutation of $\hat{p}_{A,i}$, `(c, n, e) -> (n, e, c)` — preserves Shannon entropy $H(q_i) = H(\hat{p}_{A,i})$ on every item identically.
  3. `Temp-Sharp`: overconfident temperature-scaled distribution $\propto (\hat{p}_{A,i} + \epsilon)^{1 / 0.25}$ with $\epsilon = 10^{-6}$, normalized to sum to 1.
  4. `Temp-Flat`: underconfident temperature-scaled distribution $\propto (\hat{p}_{A,i} + \epsilon)^{1 / 2.5}$ with $\epsilon = 10^{-6}$, normalized to sum to 1.
  5. `Constant-Base`: leave-one-item-out marginal distribution $\bar{p}_{-i} = \frac{1}{N-1}\sum_{j \neq i} \hat{p}_{A,j}$.
- **Metrics:**
  - **Primary improper diagnostic:** Uma et al. (2020) **Shannon entropy Pearson correlation** $r_{\text{ent}}(q) = \mathrm{Corr}\big(H(q), H(\hat{p}_B)\big)$ across the `600` items (natural log `nats`; higher appears better under entropy correlation).
  - **Primary strictly proper scores (unbiased single-rating risk against $Y_i^{\text{single}}$):**
    - Multiclass Brier score: $\sum_{k=1}^3 (q_{i,k} - \mathbf{1}\{Y_i^{\text{single}} = k\})^2 \in [0, 2]$ (lower is better).
    - Cross-Entropy (CE / log loss): $-\ln \max(q_{i, Y_i^{\text{single}}}, \epsilon)$ with $\epsilon = 10^{-6}$ (nats, lower is better).
  - **Secondary metrics:** Panel-averaged multiclass Brier and CE over $B_i$, single-rating hard accuracy $\mathbf{1}\{\arg\max_k q_{i,k} = Y_i^{\text{single}}\}$ (higher is better), and self-entropy correlation $\mathrm{Corr}\big(H(q), H(\hat{p}_A)\big)$.

## 4. Resampling Unit and Pre-Registered Hypotheses

- **Resampling unit:** `554` SNLI image-group clusters (`B = 2,000` cluster-bootstrap draws, seed `20261201`), reporting `mean [95% percentile CI]` and two-sided bootstrap $p$-values (`p = min(1, 2 * min((1 + #{d <= 0})/(B+1), (1 + #{d >= 0})/(B+1)))`, minimum attainable raw $p = 2/2001$).
- **Multiplicity control:** Step-down Holm–Bonferroni across the **4 pre-registered primary contrasts** ($\alpha = 0.05$, minimum attainable Holm $p = 4 \times 2/2001 = 0.0040$):
  - **H1:** `Brier(Cyclic-Shift) - Brier(Oracle-Emp) > 0` (Brier cleanly detects the catastrophic label permutation while `|r_ent(Oracle-Emp) - r_ent(Cyclic-Shift)| == 0` to machine precision).
  - **H2:** `CE(Cyclic-Shift) - CE(Oracle-Emp) > 0` (CE cleanly detects the label permutation).
  - **H3:** `Acc(Oracle-Emp) - Acc(Cyclic-Shift) > 0` (accuracy collapses under the permutation while entropy correlation stays tied).
  - **H4:** `Brier(Temp-Sharp) - Brier(Oracle-Emp) > 0` (Brier penalizes severe overconfidence while entropy correlation remains substantially higher than `Constant-Base` and nonlinear scaling shifts are reported honestly).
- **Secondary contrasts:** `Temp-Flat` vs. `Oracle-Emp`, `Constant-Base` vs. `Oracle-Emp`, exact panel ($B_i$) Brier/CE differences, and `r_ent(Temp-Sharp)` / `r_ent(Temp-Flat)` vs. `r_ent(Oracle-Emp)`.
