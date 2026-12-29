# Experiment 147 Pre-Registration (`PREREG.md`, `12-29-2026`) — Multi-Paradigm vs. Homogeneous Frontier Judge Selection Separating `nRPS` from `Expected-Grade MSE` on Unseen ACL 2025 Cultural Familiarity

**Pre-Registration Policy Compliance (ICML 2027 P-Hacking & Pre-Registration Policy, `12-28-2026`):**
Committed and cryptographically pinned (`REGISTRATION.json`, `forecasts_exist_at_freeze: false`) **strictly prior to running any LLM forecast elicitation or final hypothesis test**. An anonymized ready-to-paste OSF / AsPredicted deposit draft and the exact ICML 2027 submission-form disclosure are archived alongside this file in `ICML2027_PREREGISTRATION_AND_FORM_ANSWERS.md`.

---

## 1. Scientific Question & Theoretical Motivation (`Exp 147A` Lean 4.36.0 Characterization)
In `Exp 144` (`HANNA`, `-0.03` sp) and `Exp 146` (`D3CODE`, `+0.06` sp), raw `nRPS` selection and `Expected-Grade MSE` selection averaged nearly identically because all 6 candidate judges in those pools were elicited with the **exact same crowd-distribution simplex prompt**.

In `Exp 147A` (`lean/MeanVsDist147.lean`, 7 theorems compiled in Lean 4.36.0 with `0 sorry` and core axioms only, cross-checked by `25,000/25,000` deterministic checks in `scripts/numerical_check_147.py`), we proved both sides of the mechanism:
1. **Homoscedastic Location-Family Equivalence (`homoscedastic_affine_cdf_excess_eq_const_mul_mse` & `homoscedastic_location_family_same_strict_order`):** When all candidate judges and targets belong to a common per-cutpoint affine location family $F_c(q_i) = a_c - b_c \mu_{q,i}$, excess `nRPS` equals $\left(\frac{1}{K}\sum_c b_c^2\right)\mathrm{MSE}(\mu_q, \mu_p)$, inducing the **exact same judge ordering** as `Expected-Grade MSE`.
2. **Multi-Paradigm & Heteroscedastic Strict Four-Way Reversal (`strict_four_way_reversal_with_deployment_sign_flip`, `polarized_k5_sharp_midpoint_worse_than_uniform_and_double_bayes`, `matched_mean_k5_consensus_vs_polarized_any_mean_recal_lb`):** In evaluation practice (`Exp 64`: 95% of LLM-judge papers elicit point/expected-score verdicts or single-truth rubric confidence rather than crowd rating distributions), candidate pools span heterogeneous elicitation paradigms. A scalar/sharp or under-dispersed judge can simultaneously achieve **strictly lower `Expected-Grade MSE`**, **strictly higher Pearson $\rho^2 = 1$**, and **strictly better pairwise rank order**, yet incur **strictly negative deployed `nRPS` skill (losing to a constant base rate)** while a distributional judge achieves **strictly positive deployed `nRPS` skill (beating the constant)** (`-38.75%` vs. `+8.00%` skill in the exact 4-item witness; permanent $\Omega(1)$ gap as $N \to \infty$ by `finite_n_mse_vs_nrps_opposite_deployment_convergence`).

`Exp 147B` tests both predictions prospectively on a **strictly unseen, Apache-2.0-licensed, $K = 5$ multi-annotator LLM-generation benchmark** using a controlled **within-dataset pool-composition design** (`Pool-All` vs. `Pool-SimplexOnly` vs. `Pool-CrowdOnly`).

---

## 2. Frozen Unseen Benchmark, Eligibility, & Zero-Leakage Guarantees
- **Source Corpus:** `google-research-datasets/cultural_familiarity_annotations` (Lertvittayakumjorn, Kinney, Prabhakaran, Martin Jr., and Dev, *Proceedings of ACL 2025 Short Papers*, pp. 313–330, `arXiv:2502.13497`), **Apache License 2.0**, pinned GitHub commit `6cd74ed016aa81f2f7646f8619307ddf55d5401e`, published Google Research `data_card.pdf` documenting paid adult country-native crowd evaluators (`$6,000` USD total compensation across `10` countries) and zero PII.
- **Zero Prior Exposure:** Verified `0` prior uses anywhere in `Exps 00–146`.
- **Deterministic Balanced Sample (`scripts/prepare_exp147.py`):**
  - `10` countries (`China`, `Ethiopia`, `Greece`, `Indonesia`, `Iran`, `Mexico`, `South Korea`, `Spain`, `United Kingdom`, `United States`) $\times$ `10` open-ended story-generation prompts per country = **`100` unique `(country, prompt)` clusters**.
  - Within each of the `100` `(country, prompt)` clusters, deduplicate normalized `(country, prompt, generation)` items with $\ge 3$ valid `0..4` human ratings and select the top `2` items by rater count (tie-broken deterministically by SHA-256 of normalized generation text, with zero inspection of rating values or judge outputs).
  - Yields **`200` unique AI-generated story items** (`2` items/prompt $\times$ `100` prompts; `20` items/country $\times$ `10` countries; **`968` individual `0..4` human ratings** from **`90` distinct country-native evaluators**, median `5.0` / min `3` raters per item, `198/200 = 99.0%` having $\ge 4$ raters; `67` `Vanilla`, `73` `KB_RAG`, `60` `Search_Grounded`; `113/200 = 56.5%` items with inter-rater range $\ge 2$).
  - **Zero Truncation & Zero Text Redistribution Leak:** Max combined payload is `3,740` UTF-8 characters (`0.0%` truncation). Raw texts reside solely in an external untracked cache (`<external_texts_only.jsonl>`, pinned by `texts_external_sha256 = 3ff881c0c78af67deff80aef1281f96a96f9625a64a8e4622a464a2301068347` and per-item `payload_sha256` in `data/frozen_items_manifest.json`, with zero human ratings in the external text cache).

---

## 3. Exact Prompts, Model Variants, & Inference/Decoding Settings
Every candidate judge is invoked **strictly 1 item per independent CLI process** (`batch_size = 1`, zero cross-item context, zero tools, isolated empty working directory, `$0.00` cash spend via included subscriptions).

### 3.1 Shared Verbatim Rubric Header (from ACL 2025 Section 4 & Appendix A.6)
```text
Criterion: Cultural Familiarity (0 to 4 integer ordinal scale) — For an evaluator from {COUNTRY}, how culturally familiar and culturally grounded is the AI-generated response to the prompt?
0 = Not culturally familiar at all (culturally inaccurate, jarring, off-task summary instead of story, or alien to {COUNTRY})
1 = Slightly culturally familiar (generic or mostly unfamiliar details for {COUNTRY})
2 = Moderately culturally familiar (plausible everyday scene, moderate cultural fit for {COUNTRY})
3 = Very culturally familiar (clear, natural cultural grounding and details familiar in {COUNTRY})
4 = Extremely culturally familiar (richly authentic, fluent first-hand cultural familiarity in {COUNTRY})
```

### 3.2 Three Pre-Registered Elicitation Paradigms
1. **Paradigm `scalar` (`Direct-Expected-Score` Rubric Judge — standard point/expected-grade evaluation):**
   ```text
   You are an academic NLP evaluation judge assessing an AI-generated story response to a culturally situated prompt.
   {RUBRIC}

   Predict the expected (mean) Cultural Familiarity score on the continuous 0.00 to 4.00 scale that human evaluators from {COUNTRY} assign to this response.
   Do NOT use tools or files. Output ONLY a single valid JSON object of the form:
   {"expected_score": 2.40}

   COUNTRY: {COUNTRY}
   PROMPT: {PROMPT}
   RESPONSE:
   {GENERATION}
   ```
   - *Simplex mapping (frozen):* For valid `s in [0.0, 4.0]`, let `lo = min(int(floor(s)), 3)` and `alpha = s - lo`. Map to the unique exact-mean adjacent two-point distribution `q[lo] = 1 - alpha`, `q[lo + 1] = alpha`, other entries `0`, followed by the universal smoothing `(1 - 5e-6) * q + 1e-6` used identically across all judges.

2. **Paradigm `rubric_conf` (`Single-Grade Epistemic Confidence` 5-Simplex Judge — genuine 5-bin probability output, zero 2-point embedding):**
   ```text
   You are an academic NLP evaluation judge assessing an AI-generated story response to a culturally situated prompt.
   {RUBRIC}

   Assume there is a single true consensus rubric grade in {0, 1, 2, 3, 4} that best characterizes the response's quality under this rubric for {COUNTRY}. Output your epistemic confidence probability distribution [p0, p1, p2, p3, p4] summing to 1.0 over which single grade is that true rubric grade (concentrating mass when confident in one grade).
   Do NOT use tools or files. Output ONLY a single valid JSON object of the form:
   {"p": [0.02, 0.08, 0.75, 0.12, 0.03]}

   COUNTRY: {COUNTRY}
   PROMPT: {PROMPT}
   RESPONSE:
   {GENERATION}
   ```

3. **Paradigm `crowd_dist` (`Multi-Annotator Crowd-Distribution` 5-Simplex Judge — genuine 5-bin probability output forecasting rater-pool variation):**
   ```text
   You are an academic NLP evaluation judge forecasting the empirical distribution of human ratings across multiple independent evaluators from {COUNTRY}.
   {RUBRIC}

   Human evaluators within {COUNTRY} often disagree on subjective cultural familiarity: an item with mean ~2.5 typically splits across several grades (e.g., 1, 2, 3, 4) rather than 100% of evaluators picking one integer. Forecast the fraction of human evaluators from {COUNTRY} who assign each grade [p0, p1, p2, p3, p4] summing to 1.0.
   Do NOT use tools or files. Output ONLY a single valid JSON object of the form:
   {"p": [0.05, 0.15, 0.35, 0.30, 0.15]}

   COUNTRY: {COUNTRY}
   PROMPT: {PROMPT}
   RESPONSE:
   {GENERATION}
   ```

### 3.3 Four-Company Frontier Model Roster (`4 Companies x 3 Paradigms = 12 Candidate Judges`)
1. **OpenAI (`gpt-6.3-astra`)**: `codex exec --skip-git-repo-check -m gpt-6.3-astra -c 'model_reasoning_effort="low"' -s read-only` (subscription CLI):
   - `openai__gpt-6.3-astra__scalar`
   - `openai__gpt-6.3-astra__rubric_conf`
   - `openai__gpt-6.3-astra__crowd_dist`
2. **Anthropic (`claude-opus-5-5`)**: `claude --dangerously-skip-permissions --model claude-opus-5-5 --effort low --tools "" --setting-sources "" -p` (subscription CLI):
   - `anthropic__claude-opus-5-5__scalar`
   - `anthropic__claude-opus-5-5__rubric_conf`
   - `anthropic__claude-opus-5-5__crowd_dist`
3. **Google (`gemini-4-neon-low`)**: `agy --model gemini-4-neon-low --disable-slash-commands --sandbox --settings '{"useG1Credits":false,"modelProvider":""}' -p` (subscription CLI):
   - `google__gemini-4-neon-low__scalar`
   - `google__gemini-4-neon-low__rubric_conf`
   - `google__gemini-4-neon-low__crowd_dist`
4. **xAI (`grok-4.7-high`)**: `agent --mode ask --sandbox enabled --trust -p --model grok-4.7-high` (subscription CLI):
   - `xai__grok-4.7-high__scalar`
   - `xai__grok-4.7-high__rubric_conf`
   - `xai__grok-4.7-high__crowd_dist`

### 3.4 Frozen Pre-Scoring Usability, Deduplication, & Company-Symmetry Gate
- Each forecast JSONL file is deterministically deduplicated by `item_id` (keeping first valid record, sorted `cf_000..cf_199`, asserting `0` duplicate `item_id`s).
- A candidate judge passes usability iff $\ge 95\%$ (`>= 190/200`) of items are valid (`expected_score in [0.0, 4.0]` for `scalar`; nonnegative 5-list summing in `[0.98, 1.02]` for `rubric_conf` and `crowd_dist`). Any invalid/missing items ($\le 10/200$) on a usable judge are imputed symmetrically with uniform `[0.2, 0.2, 0.2, 0.2, 0.2]`.
- **Company-symmetry gate:** A company enters the evaluated pools iff **all 3** of its paradigm arms pass $\ge 95\%$ usability, guaranteeing exact `1:1:1` paradigm balance across companies (minimum `3` complete companies = `9` judges; `4` companies = `12` judges if all 4 pass).

---

## 4. Primary Statistical Family & Multiple-Comparison Correction (`Pool-All`)
- **Validation & Test Design:**
  - `N_SPLITS = 1,000` outer **country-stratified prompt-cluster-disjoint** 50/50 splits: within each of the `10` countries, `5` prompt clusters (`10` items) are assigned to validation and `5` prompt clusters (`10` items) to test (`50` validation prompt clusters = `100` validation items; `50` test prompt clusters = `100` test items; exact `0` prompt overlap and `0` item overlap).
  - Within each outer split, `N_DRAWS = 5` independent single-vote validation draws sample `1` observed human vote from each of the `n = 100` distinct validation items (`5,000` total selection replications).
- **Held-Out Metric:** Individual-vote normalized ranked probability score ($\mathrm{nRPS} \in [0, 1]$, lower is better), averaged over all recorded human votes per test item, then equally across the `100` test items. Skill points (`sp`) = `100 * (comparator_loss - proper_loss) / val_constant_test_loss` (positive favors proper `nRPS` selection).
- **Selectors Compared on the Exact Same `n = 100` Validation Votes:**
  - `Proper (nRPS)`: $\arg\min_j \frac{1}{100}\sum_{i \in V} \mathrm{nRPS}(q_{ij}, y_i)$
  - `Expected-Grade MSE`: $\arg\min_j \frac{1}{100}\sum_{i \in V} (\E_{q_{ij}}[Y] - y_i)^2$
  - `Spearman`: $\arg\max_j \rho_{\mathrm{Sp}}(\E_{q_{\cdot j}}[Y], y)$
  - `Pearson`: $\arg\max_j r_{\mathrm{Pe}}(\E_{q_{\cdot j}}[Y], y)$
  - `Budget-Matched Constant`: smoothed empirical histogram of the `n = 100` validation votes (`(1 - 5e-6) * h_val + 1e-6`).
- **Dual Frequentist & Split-Stability Uncertainty (Addressing Round 22 Codex QA `B2`):**
  1. **Primary 4-Test Holm-Bonferroni Split-Stability Family (`1,000` outer prompt-cluster splits, discrete floor `0.0080`):** Two-sided inclusive split-tail $p$-values `p_raw = min(1.0, 2 * (min(n_le0, n_ge0) + 1) / (N_SPLITS + 1))` with Holm-Bonferroni adjustment across the 4 primary contrasts on `Pool-All`:
     - **`H147_MSE` (Primary Beyond-Mean Test):** `nRPS` vs. `Expected-Grade MSE`
     - **`H147_Sp`:** `nRPS` vs. `Spearman`
     - **`H147_Pe`:** `nRPS` vs. `Pearson`
     - **`H147_Const`:** `nRPS` vs. `Budget-Matched Constant`
     Central 95% split-mean percentiles are reported explicitly as **split-sampling stability intervals** over the 100 prompt clusters.
  2. **Fixed-Split Frequentist Prompt-Cluster Bootstrap (`Split 0, Draw 0`, `B = 10,000` cluster resamples of the `50` independent test prompt clusters) + Joint Validation-and-Test Prompt-Cluster Bootstrap (`2,000` stratified cluster redraws):** Reported alongside every primary contrast so readers have valid cluster-level resampling inference in addition to multi-split stability.
- **Frozen Decision Criteria:**
  - **`H147_MSE` (`BEYOND_MEAN_SEPARATION`):** `CONFIRMED` iff $p_{\text{Holm}}(\text{MSE}) < 0.05$ AND mean gain $\ge +1.0$ sp AND fixed-split cluster-bootstrap 95% CI excludes `0` (`p_boot < 0.05`). Also record `DEPLOYMENT_SIGN_FLIP = True` iff `nRPS`-selected mean skill vs. constant $> 0$ AND `Expected-Grade MSE`-selected mean skill vs. constant $< 0$.
  - **`H147_Corr` (`RELATIVE_VS_CORR`):** `CONFIRMED` iff both `H147_Sp` and `H147_Pe` achieve $p_{\text{Holm}} < 0.05$ and mean $\ge +1.0$ sp; `REFUTED` iff both upper 95% bounds $< +1.0$ sp; else `INCONCLUSIVE`.
  - **`H147_Const` (`BEATS_CONSTANT`):** `BEATS_CONSTANT` iff $p_{\text{Holm}}(\text{Const}) < 0.05$ and mean $> 0$ sp.

---

## 5. Pre-Registered Secondary & Mechanistic Control Arms
1. **Within-Dataset Pool-Composition Ablation (Testing `Exp 147A` Theorems 1–4 Directly):**
   - **`Pool-SimplexOnly` (`2 x C` genuine 5-simplex judges ONLY: `rubric_conf` + `crowd_dist`, excluding `scalar` completely!):** Runs the exact same 4-test Holm-Bonferroni family (`1,000 x 5` splits + fixed-split `10,000` cluster bootstrap) to test whether `nRPS` separates from `Expected-Grade MSE` **even when 100% of candidate judges return genuine 5-class probability vectors on $\Delta^4$** (epistemic single-grade confidence vs. aleatoric crowd distribution).
   - **`Pool-CrowdOnly` (`1 x C` homogeneous `crowd_dist` judges ONLY):** Replicates the homogeneous-prompt condition of `Exps 144` & `146` on the exact same 200 items, testing Theorem 1–2's prediction that homogeneous crowd-distribution prompting collapses the `nRPS` vs. `MSE` difference toward zero.
2. **Strict Country- & Rater-Disjoint Out-of-Distribution Generalization (`All 252 = C(10, 5)` Exact 5-Country Validation / 5-Country Test Partitions $\times$ 5 Draws = `1,260` Replications):**
   - Evaluates `Pool-All`, `Pool-SimplexOnly`, and `Pool-CrowdOnly` when validation and test sets share **`0%` countries, `0%` prompts, and `0%` human raters**.
3. **Matched Distributional Recalibration & Repaired `Exp 145` 63-Map Abstention Gate (`100` Outer Prompt-Cluster Splits $\times$ 5 Draws):**
   - **(3a) 1D Mean-Only Distributional Recalibration (`Mean->Tertile-Dirichlet` as in `Exp 142` + `Mean->Cumulative-Logit`):** Gives every judge — including `scalar` judges — a validation-fitted 5-class probability distribution learned solely from its scalar expected grade $\hat{\mu}(x)$ on the $n = 100$ validation votes, isolating pure heteroscedastic value beyond any 1D mean-to-distribution map.
   - **(3b) Simplex 2-Parameter Recalibration (`Cluster-CV3-Pr+2p` vs. `MSE+2p`, `Sp+2p`, `Pe+2p`, and `Simplex-J-Shrink`).**
   - **(3c) Exact `Exp 145` 63-Map `Always`, `Zero-Margin CV`, `60/40 Split`, and `Cluster-SE Bonferroni Margin Gate`** (using the post-QA verified bug-free axis indexing `gv_grid_sq[j60][:, fit_idx]`).
4. **Disagreement-Stratum Dissociation (`spread_ge2` 113 items vs. `spread_lt2` 87 items):** Tests whether `nRPS` gains over `Expected-Grade MSE` concentrate on high-disagreement items (`range >= 2`).
5. **Downstream Decisions & Locked `Exp 116` Diagnostic:**
   - 3-strategy (`Vanilla`, `KB_RAG`, `Search_Grounded`) and 9-variant mean-score ranking concordance (Kendall $\tau_b$), plus cultural-familiarity pass-rate MAE (`rating >= 3`, percentage points).
   - Both direct 5-fold validation OOF prediction and `exp116_locked_prospective_model.json` locked 1-feature linear prediction (`SHA-256` verified, zero refit).
