# Experiment 72 Protocol (Pre-Registered 11-30-2026)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/72_irt_properness_misspecification_validation_lean_start_30Nov2026/PROTOCOL.md>

**TLDR:** Pre-registered protocol (committed before any real-data script runs) auditing whether Item Response Theory (IRT) is proper in how it is fit, where its graphical-model assumptions (unidimensionality, rank-1 logit structure, stochastic ordering, local independence, affine/sign non-identifiability) break on synthetic and real human/LLM data, and whether correlation-based IRT validation or IRT discrimination ($a_j$) masks proper-score failure. Spend: \$0.00 (CPU only, existing frozen datasets, Lean 4.36.0 + Mathlib `v4.36.0`).

---

## 1. Research Questions

1. **Q1 (Fitting objective vs. latent parameters & judge rulers):** Is IRT maximum likelihood estimation (MLE) strictly proper on observable response probabilities when the model family is well-specified, while failing to identify the latent ability scale and sign up to affine transformations and making IRT item/judge discrimination ($a_j$) improper as a judge-quality ruler?
2. **Q2 (Graphical-model misspecification):** Do unidimensional IRT's structural restrictions (rank-1 logit differences, positive stochastic ordering, and conditional/local independence) fail measurably on synthetic misspecified data-generating processes and on real multi-annotator human rating matrices?
3. **Q3 (Validation blindness):** Does standard correlation-based validation of IRT LLM evaluations (system-ranking Pearson $r$ and Spearman $\rho$ against full-benchmark averages) mask item-level proper-loss failure, calibration bias, local-independence failure, and cross-dimension or cross-benchmark rank reversals?
4. **Q4 (IRT-GRM as a judge reliability ruler):** On real LLM judges (5 frozen frontier judges on DICES-350 and DICES-990), does an IRT Graded Response Model (GRM) reliability ruler (discrimination $\hat{a}_j$ or correlation with human IRT item trait $\hat{\theta}_i$) mask severe threshold bias and negative proper-score skill?

---

## 2. Measurement Contract (Trigger Rule 76)

Every reported metric, its exact formula, code path (implemented in `scripts/irt_models.py`), range, direction, and predicted behavior before running:

| Metric | Definition & Range | Code Path | Better | Oracle | Intended Model | Literal Compliance | Degenerate (Uniform / Constant / Shifted Threshold / Rank-1) | Base Rate |
|---|---|---|---|---|---|---|---|---|
| **Normalized Ranked Probability Score (`nRPS`)** (primary for ordinal human/SummEval) | $\frac{1}{K-1}\sum_{m=0}^{K-2}(Q_m - \mathbf{1}\{y \le m\})^2$, averaged over item ratings, then equally over items; $[0, 1]$ | `irt_models.score_matrix(..., "nrps")` | Lower | $\mathbb{E}[\text{nRPS}(p^*, Y)] > 0$ (irreducible noise floor) | $\le$ base rate; MIRT $\le$ 1D GRM on multi-factor data | Matches intended | Uniform: high; Shifted $\tau$: penalized heavily; Rank-1: capped above MIRT on multi-dim | Train marginal $\hat{p}_{\text{base}}$ |
| **Multiclass Brier Score (`Brier`)** (primary for ChaosNLI / binary Exp 46) | $\sum_{k=0}^{K-1}(q_k - \mathbf{1}\{y=k\})^2$, averaged over ratings then items; $[0, 2]$ | `irt_models.score_matrix(..., "brier")` | Lower | $\mathbb{E}[\text{Brier}(p^*, Y)] > 0$ | $\le$ base rate | Matches intended | Shifted/constant penalized | Train marginal $\hat{p}_{\text{base}}$ |
| **Cross-Entropy / Log Score (`CE`)** (secondary, MLE training objective) | $-\log q_y$ (evaluation floored at $\epsilon = 10^{-6}$); $[0, \infty)$ | `irt_models.score_matrix(..., "ce")` | Lower | Conditional entropy $H(Y \mid x)$ | Minimized by MLE when well-specified | Matches intended | Extreme confident wrong $\to$ huge penalty | $-\sum \hat{p}_{\text{base}} \log \hat{p}_{\text{base}}$ |
| **Total Variation Distance (`TVD`)** (secondary distribution diagnostic) | $\frac{1}{2}\sum_k |\hat{q}_k - \hat{p}_{\text{emp},k}|$ per item, averaged equally over items; $[0, 1]$ | `irt_models.tvd_items` | Lower | Finite-sample floor against empirical histogram | Tracks nRPS/Brier direction | Matches intended | Shifted $\tau$ gives large TVD | Marginal TVD |
| **Proper-Score Skill (`Skill_S`)** | $1 - \mathrm{Risk}_S(\text{model}) / \mathrm{Risk}_S(\text{base rate})$; $(-\infty, 1]$ | `irt_models.skill_score` | Higher ($>0$ beats base) | Max achievable $<1$ (when noise $>0$) | $> 0$ when informative | $> 0$ | Uniform/constant $\le 0$; shifted frontier judge $< 0$ | $0$ by construction |
| **System-Level Pearson $r$ & Spearman $\rho$** (usual IRT validation ruler) | Correlation of predicted system mean score $\hat{\mu}_s$ vs held-out mean score $\bar{y}_s$; $[-1, 1]$ | `scipy.stats.pearsonr`, `spearmanr` | Higher | $1.0$ | $\ge 0.80$ even under misspecification | High even when affine-distorted | Affine-shifted $c\hat{\theta}+d$ ($c>0$) keeps $r=1$; negative slope $c<0$ flips sign | Undefined ($0/0$) if constant |
| **Joint 4-Dimension Event `Brier`/`CE`** (SummEval local independence) | Binary proper score for $E = \mathbf{1}\{\min_{d \in \{1..4\}} Y_{s,a,d} \ge 4\}$ | `real_data_irt_study.eval_sumeval_joint` | Lower | True joint probability | Empirical/correlated $>$ 1D product | Matches intended | Locally-independent product $\prod_d P_d$ under-predicts joint agreement | Train base rate of $E$ |
| **IRT Discrimination $\hat{a}_j$** (Study C judge ruler) | Slope parameter of GRM fit to judge ratings on human $\hat{\theta}_i$ | `irt_models.fit_judge_grm` | N/A (not proper) | Invariant to threshold shift $\Delta$ | Ranks sharpness/monotonicity | Sensitive only to slope | Shifted judge ($\Delta \ne 0$) keeps same $\hat{a}_j$ while failing nRPS/CE | $\hat{a}_j = 0$ if constant |

---

## 3. Data Provenance & Prior Exposure Disclosure

All real datasets used in this experiment were already used in prior repository experiments (Experiments 23–69) and **carry prior exposure**; no new human ratings or language-model API calls are collected. Exact input paths (SHA-256 hashes verified at runtime and saved in `results/manifest_hashes.json`):

1. **Frozen Study A bundle (`study_a_bundle.npz`):** `experiments/39_proper_score_vs_d_study_budget_allocation_start_26Nov2026/data/processed/study_a_bundle.npz` (SHA-256 `a6271b7a601cebae16a5e7ca4e084312dafa861b98bb8645390cfd9f15326441`), loaded via `experiments/57_calibration_error_vs_resolution_split_frontier_judges_start_28Nov2026/scripts/frozen.py`.
   - `dices350`: `350` items $\times$ `123` unique raters = `43,050` ratings (`K = 3`: `0, 1, 2`).
   - `dices990`: `400` items $\times$ `170` unique raters = `29,132` valid ratings (`ratings >= 0`; `69–76` per item, `1–400` per rater; `K = 3`: `0, 1, 2`).
   - `chaosnli_snli` (`600` items, `K = 3`), `chaosnli_mnli` (`600` items, `K = 3`), `chaosnli_alphanli` (`400` items, `K = 2`), plus 5 frozen frontier judges (`gpt-6-astra`, `claude-opus-5-5`, `kimi-k3`, `glm-5.3`, `deepseek-v4.1-flash`, invalid forecasts uniform, floored at `1e-6`).
2. **POPQUORN datasets:** `experiments/36_sanmi_distributional_pitch_anti_proper_corr_start_26Nov2026/data_cache/`
   - `popquorn_offensiveness.csv` (SHA-256 `fb0589093d45da76bf4ef4d0abff679b540bdd5b17af5764913b3ccd0a069e1e`): `1,500` items $\times$ `262` raters = `13,036` unique `(item, rater)` ratings, 5 levels (`1..5` mapped to `0..4`).
   - `popquorn_politeness.csv` (SHA-256 `beb7c68c6366ab27819cdf40fec7eb76676f5903c99dad95c13d4bd2bc28365f`): `3,718` items $\times$ `506` raters = `25,042` unique `(item, rater)` ratings, 5 levels (`1..5` mapped to `0..4`).
3. **SummEval expert annotations:** `experiments/36_sanmi_distributional_pitch_anti_proper_corr_start_26Nov2026/data_cache/model_annotations.aligned.jsonl` (SHA-256 `f0d4166e0cdeb439b387c4449634b067b7e9f721b9ef4c2b722f6b7550d3d6ab`): `16` summarization systems $\times$ `100` articles $\times$ `4` dimensions (`coherence`, `consistency`, `fluency`, `relevance`) $\times$ `3` expert ratings each = `19,200` individual ratings (`1..5` mapped to `0..4`).
4. **Experiment 46 16-judge panel:** `experiments/46_real_llm_judge_rank_reversal_corr_vs_proper_scores_start_27Nov2026/subset_ids.json` (SHA-256 `a6d204a5c351c076bfa77f536c6aa25a7c908c13a0a3eaa248d32e4d84f93cde`, `150` items each from SNLI, MNLI, alphaNLI, DICES-350, DICES-990 = `750` items) + `localjudges/*.jsonl` (11 valid local judges; `llama3.2-1b_verbalized.jsonl` is **explicitly excluded** per Experiment 46 Mid QA's major finding of 100% parse failure) + the 5 frozen frontier judges = **16 valid real LLM judges**.

---

## 4. Real-Data Study Designs (Leak-Free)

### Study A: Human Rater $\times$ Item Matrices (`dices350`, `dices990`, `popquorn_offensiveness`, `popquorn_politeness`)

- **2$\times$2 block split:** Per dataset (`SeedSequence([20261130, 72, 1, ds_idx])`), split items 60% `I_train` / 40% `I_test` and raters 60% `R_train` / 40% `R_test`.
- **Zero-leakage fit/inference pipeline:**
  1. Hyperparameter tuning (`L2` penalty $\lambda \in \{0.01, 0.05, 0.2, 1.0, 5.0\}$ for IRT/MIRT; Dirichlet smoothing $\alpha \in \{0.1, 0.5, 1.0, 2.0, 5.0\}$ for `item_only`) uses an **inner 2$\times$2 validation sub-split** strictly inside `(R_train, I_train)` (75% sub-train / 25% sub-val items $\times$ raters), selecting $\lambda$ or $\alpha$ by inner-val `nRPS`.
  2. Refit item & rater parameters on all of `(R_train, I_train)`.
  3. Infer held-out rater traits $\hat{\theta}_{j}$ for $j \in R_{\text{test}}$ using **only** `(R_test, I_train)` with `(a_train, tau_train)` fixed (isolated rater with 0 anchor ratings defaults to prior mean `0`).
  4. Infer held-out item parameters $(\hat{a}_i, \hat{\tau}_i)$ for $i \in I_{\text{test}}$ using **only** `(R_train, I_test)` with `theta_train` fixed (isolated item defaults to base-rate logits).
  5. Evaluate strictly on the untouched **held-out test block `(R_test, I_test)`**.
- **Models compared:**
  1. `base_rate`: global train marginal over `(R_train, I_train)`.
  2. `item_only`: Dirichlet-smoothed empirical distribution from `(R_train, I_test)` only (ignores rater identity on `R_test`).
  3. `grm_1d_pos`: 1D Graded Response Model ($d = 1$, $a_i = \text{softplus}(\alpha_i) > 0$).
  4. `grm_1d_unrestricted`: 1D GRM ($d = 1$, $a_i \in \mathbb{R}$, ablation showing rank-1 impossibility holds even without $a_i > 0$).
  5. `mirt_2d`: 2D Multidimensional GRM ($d = 2$).
  6. `mirt_3d`: 3D Multidimensional GRM ($d = 3$).
  7. `grm_1d_item_marginal`: Marginalizes `grm_1d_pos` over the empirical distribution of $\hat{\theta}_{\text{train}}$ to predict the item population marginal on `I_test` against `R_test` ratings (direct comparison against `item_only`).
- **Optimizer:** Penalized MLE (exact analytic gradients, `L-BFGS-B`, `maxiter = 400`, 3 fixed deterministic starts per model, ordered thresholds via `softplus` gaps $+ 10^{-4}$). Because MIRT is non-convex, results reflect this optimizer, these starts, and this budget.
- **Inference & "beats" criterion:** Primary metric = held-out `(R_test, I_test)` **unbiased per-sample `nRPS`** (averaged over a test item's `R_test` ratings, then equally across test items having $\ge 1$ rating in `R_test`). Uncertainty = **item-clustered percentile bootstrap (`B = 2,000`, `SeedSequence([20261130, 72, 10, ds_idx])`)**, two-sided bootstrap $p$-values, **Holm-Bonferroni** across the 4 datasets per pre-registered contrast family:
  - Contrast A1: `nRPS(item_only) - nRPS(grm_1d_pos)` (positive = 1D GRM beats item-only).
  - Contrast A2: `nRPS(grm_1d_pos) - nRPS(mirt_val_selected)` (positive = val-selected MIRT $\in \{2\text{D}, 3\text{D}\}$ beats 1D GRM).
  - Contrast A3: `nRPS(grm_1d_unrestricted) - nRPS(mirt_val_selected)` (positive = MIRT beats unrestricted 1D GRM).
  - Contrast A4: `nRPS(grm_1d_item_marginal) - nRPS(item_only)` (positive = `item_only` beats marginalizing 1D GRM).
  **"Beats"** means strictly lower mean held-out primary proper score AND Holm-adjusted $p < 0.05$ (with 95% CI excluding 0).

### Study B: Real LLM / Summarization System Evaluation (`SummEval` & `Exp 46 16-Judge Panel`)

- **B1 (`SummEval`, 16 systems $\times$ 400 `(article, dimension)` items, 3 expert ratings each, `K = 5`):**
  - **Within-distribution CV:** 4-fold leave-4-systems-out CV (`SeedSequence([20261130, 72, 2, 0])`) $\times$ 50/50 article-grouped anchor/test split (`50` articles = `200` anchor items, `50` articles = `200` held-out test items; no article in both anchor and test). Inner validation inside training systems & anchor articles selects $\lambda \in \{0.05, 0.2, 1.0, 5.0\}$ by `nRPS`.
  - **Cross-dimension transfer:** Fit item params on training systems, infer held-out system $\hat{\theta}_s$ **only from `coherence` + `fluency`** anchor items, and evaluate on **`consistency` + `relevance`** held-out items!
  - **Local-independence test (on 1D `grm_1d_pos`):** On held-out `(system, article)` pairs, compute (i) pairwise Pearson correlations across the 4 dimensions of centered residuals $r_{s,a,d} = \bar{y}_{s,a,d} - \mathbb{E}_{\text{GRM1D}}[Y \mid \hat{\theta}_s, \hat{a}_{a,d}, \hat{\tau}_{a,d}]$ (article-clustered bootstrap CI over `50` test articles), and (ii) joint event `all_ge_4` ($\min_{d=1..4} \bar{y}_{s,a,d} \ge 4$ vs. actual all-3-raters $\ge 4$ indicator or per-article empirical event? Precise definition: per `(system, article)`, pick rater slot $r \in \{0,1,2\}$? Since SummEval expert annotations list 3 ratings per summary without cross-summary rater IDs, test the summary-level joint condition $\mathbf{1}\{\min_d \text{mean}_d \ge 3.5\}$ vs. **within-rater**? Wait—let's keep it exact and non-ambiguous: in `model_annotations.aligned.jsonl`, `expert_annotations` is a list of 3 dicts `[ea_0, ea_1, ea_2]` where each dict has all 4 keys `coherence, consistency, fluency, relevance` for the SAME expert! So for each expert $r \in \{0, 1, 2\}$ on `(system, article)`, $E_{s,a,r} = \mathbf{1}\{\min_d y_{s,a,r,d} \ge 4\}$ IS a real joint observable of a single human rater across the 4 dimensions! Compare 1D GRM's locally-independent joint probability $\prod_{d=1}^4 P_{\text{GRM1D}}(Y_d \ge 4 \mid \hat{\theta}_s, a_{a,d}, \tau_{a,d})$ against the empirical train system rate + residual-copula / train joint base rate using **joint binary Brier & CE**, article-clustered bootstrap `B = 2,000`).
- **B2 (`Exp 46 16-Judge Panel`, 16 valid judges $\times$ 750 items, binary top-1 human-majority match, primary metric = `Brier`):**
  - Target $Y_{j,i} \in \{0, 1\}$: whether judge $j$'s modal rating on item $i$ matches the human majority rating on item $i$ (tie-broken deterministically by lowest class index).
  - **Within-distribution CV:** 4-fold leave-4-judges-out CV $\times$ 50/50 group-clustered (SNLI image ID; item ID elsewhere) anchor/test split (`SeedSequence([20261130, 72, 2, 1])`).
  - **Cross-benchmark transfer:** Infer held-out judge $\hat{\theta}_j$ only from ChaosNLI (`snli + mnli + alphanli`, `450` items), evaluate on DICES (`dices350 + dices990`, `300` items).
  - Compare `base_rate`, `item_only`, `irt_2pl_1d_pos`, `irt_2pl_1d_unrestricted`, `mirt_2pl_2d`, `mirt_2pl_3d` on item-level `Brier` (primary), `CE`, and system-level Spearman/Pearson.

### Study C: IRT-GRM as a Judge Reliability Ruler vs. Proper Scores (`dices350`, `dices990`)

- 50/50 item-level train/test split (`SeedSequence([20261130, 72, 3, ds_idx])`).
- Fit human-rater `grm_1d_pos` item trait $\hat{\theta}_i$ on train items and test items separately (from human ratings only, zero judge leakage).
- For each of the 5 frozen frontier judges (`gpt-6-astra`, `claude-opus-5-5`, `kimi-k3`, `glm-5.3`, `deepseek-v4.1-flash`), fit a 3-level GRM response curve $(\hat{a}_j, \hat{\tau}_{j,1}, \hat{\tau}_{j,2})$ against $\hat{\theta}_i$ using the judge's soft forecast distribution $\mathbb{E}_{q_j}[\log P_{\text{GRM}}(Y \mid \hat{\theta}_i, a_j, \tau_j)]$ (and record modal-rating GRM fit as sensitivity).
- Compare judge rankings on held-out test items under: (i) IRT discrimination $\hat{a}_j$, (ii) Pearson/Spearman with human $\hat{\theta}_i$, and (iii) held-out proper scores (`nRPS`, `nRPS Skill`, `CE`, `Brier`, `TVD`) against individual human ratings. Also check IRT threshold recalibration (fitting judge thresholds on train vs. setting $\hat{\tau}_j$ to match human marginal thresholds).

---

## 5. Pre-Registered Hypotheses (H1–H6)

- **H1 (IRT helps over item-only on sparse rater-item matrices):** `nRPS(item_only) - nRPS(grm_1d_pos) > 0` with Holm-adjusted `p < 0.05` on $\ge 2/4$ Study A datasets.
- **H2 (Unidimensional 1D IRT is measurably misspecified on real human raters):** `nRPS(grm_1d_pos) - nRPS(mirt_val_selected) > 0` with Holm-adjusted `p < 0.05` on $\ge 2/4$ Study A datasets.
- **H3 (Marginal item distribution target):** When predicting the item marginal distribution `I_test`, `grm_1d_item_marginal` does NOT beat direct `item_only` empirical estimation (difference $\le 0$ or Holm $p \ge 0.05$ on $\ge 3/4$ Study A datasets).
- **H4 (Correlation validation hides 1D misspecification in LLM/system evaluation):** On SummEval (B1) and Exp 46 (B2), 1D IRT achieves overall system-level Spearman $\ge 0.80$, yet multidimensional MIRT significantly beats 1D IRT on held-out item-level primary proper score (`nRPS` on B1, `Brier` on B2; Holm `p < 0.05`), and cross-domain/cross-benchmark transfer degrades 1D IRT's proper score and ranking.
- **H5 (Local-independence failure on SummEval):** Conditional on 1D $\hat{\theta}_s$, the mean pairwise residual correlation across the 4 dimensions of the same `(system, article)` is significantly $> 0$ (article-clustered 95% CI $> 0$), and 1D IRT's locally-independent joint `all_ge_4` forecast has significantly worse joint `Brier` than the correlated joint baseline (article-clustered bootstrap `p < 0.05`).
- **H6 (IRT discrimination ruler masks threshold bias on real LLM judges):** On DICES-350, `gpt-6-astra` ranks top-2 of 5 judges on IRT discrimination $\hat{a}_j$ and correlation with human $\hat{\theta}_i$, while having significantly negative held-out `nRPS Skill < 0` (95% CI below 0) and a large positive threshold shift $\hat{\tau}_j$.

---

## 6. Lean 4 & Pytest Verification Plan

- **Lean 4.36.0 + Mathlib `v4.36.0`** (`lean/IrtAudit/Basic.lean`, `lean/IrtAudit.lean`, `lean/Axioms.lean`): zero `sorry`, zero custom axioms (`#print axioms` shows only `propext`, `Classical.choice`, `Quot.sound`), covering: (1) MLE/CE strict propriety on well-specified IRT observables, (2) 1PL/2PL/GRM affine & sign non-identifiability, (3) 1D graphical-model impossibility (stochastic dominance for $a>0$ AND rank-1 logit-difference determinant $=0$ for unrestricted $a \in \mathbb{R}$, yielding strictly positive KL floor), (4) local-independence KL Pythagorean identity & strict KL floor, (5) IRT discrimination shift-invariance & proper-score reversal, (6) correlation-validation order invariance under affine bias alongside unbounded MSE and subgroup rank reversal.
- **Deterministic numerics & `pytest`:** `scripts/check_irt_theorems.py` (fixed seed `20261130_72`, testing every theorem and every claimed-false statement as an explicit failing case, run twice with byte-identical output) + `tests/test_irt_theorems.py` (finite-difference gradient checks $< 10^{-6}$, synthetic controls, and theorem/refutation checks).
- **Deviations:** Any deviation discovered during execution will be logged as a dated amendment rather than rewriting these hypotheses or metrics.

---

## 7. Amendments (11-30-2026, Post-Stage-1 QA)

Per Section 6 ("Deviations"), the five methodological refinements identified during Mid QA Stage 1 (`gemini-4-carbon-high`) are logged here without altering pre-registered hypotheses H1–H6:

1. **Cluster bootstrap resolution & p-values:** Increased resamples from `B = 2,000` to `B = 10,000` using Phipson–Smyth `(r + 1) / (B + 1)` two-sided p-values (eliminating literal `p = 0.0` so `Holm p < 0.001` is valid at `m = 4`), and switched Study C `nrps_skill_ci` from fixed `base_nrps_mean` division to paired bootstrap ratios `1 - boot_a / boot_b`.
2. **Isolated item fallback under L2 regularization:** In Study A, the 1–3 held-out test items with zero ratings in `R_tr` (`POPQUORN` Offensiveness: `9` total inactive items leaving `591` active test items out of `600`, and `1` active test item observed only by held-out raters shrinks via L2 prior to symmetric logits `a_raw=0, tf=0, td=0`, rather than `base_p` log-odds; `POPQUORN` Politeness leaves `1,437` active test items out of `1,487`).
3. **Study B1 local-independence joint baselines:** Retained the 2-parameter Platt recalibration on `logit(prod P_1d)` renamed accurately to `platt_recalibrated_1d`, added a genuine 4D Gaussian copula (`gaussian_copula_1d`, estimating the `4x4` train-residual correlation matrix per fold while keeping exact 1D GRM marginals), and separated the total empirical-minus-1D joint rate gap into L2 marginal shrinkage vs. empirical conditional dependence (`prod emp_p(Y_d >= 4)`).
4. **Study B1 & B2 nested per-fold L2 tuning & matched-target H4 audit:** Following Mid QA Stages 1–2, inner validation `L2` selection runs separately inside each outer CV fold using ONLY that fold's training systems/judges and anchor items (`tr_sys` + `A_anch` in B1 within & cross-dim; `tr_j` + `I_anch` for B2 Within-CV and `tr_j` + `I_chaos` for B2 Cross-Benchmark, zero `I_dices` overlap). H4 transfer degradation is evaluated on matched target subsets (`within_dist_on_con_rel` vs `cross_dim_transfer` in B1; `within_dist_on_shared_dices` vs `xbench_on_shared_dices` across the `151` shared DICES test items in B2).
5. **Study C recalibration & descriptive `a_j`:** Judge recalibration (`cal_nrps`) optimizes multinomial temperature scaling + category biases (`z = scale * log(q) + bias`) directly on `nRPS` over training items via BFGS (`scipy.optimize.minimize`), and Study C discrimination plots/captions explicitly distinguish out-of-sample `irt_a_tr` from test-split descriptive `irt_a_te`.
