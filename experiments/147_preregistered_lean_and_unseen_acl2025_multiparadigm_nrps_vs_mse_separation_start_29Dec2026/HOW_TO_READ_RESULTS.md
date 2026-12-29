# How to Read Results — Experiment 147 (Multi-Paradigm `nRPS` vs. `Expected-Grade MSE` Study)

This guide defines every dataset split, metric, unit, subtraction direction, uncertainty interval, and selection procedure reported in `results.md`, `AMENDMENT_01_POSTQA.md`, `results/exp147_results.json`, and `results/exp147_postqa_amendment.json`.

*(Notation & archive-path note on frozen `PREREG.md` / `PROTOCOL.md`: in `PREREG.md` line 12, Lean's parameter $K$ denotes the number of cutpoints for `Fin (K + 1)` rating categories, corresponding to $K_{\text{paper}} - 1 = 4$ cutpoints for $K_{\text{paper}} = 5$ rating categories `0..4`; `ICML2027_PREREGISTRATION_AND_FORM_ANSWERS.md` lives in `paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/` and is excluded from the double-blind supplement.)*

## 1. Which Data, What Was Held Out, and Dependence Structure

- **Source corpus:** `google-research-datasets/cultural_familiarity_annotations` (Lertvittayakumjorn et al., *Proceedings of the 63rd Annual Meeting of the Association for Computational Linguistics (Volume 2: Short Papers)*, 2025, pp. 313–330; **Apache License 2.0**, pinned commit `6cd74ed016aa81f2f7646f8619307ddf55d5401e`).
- **Prior exposure:** **Zero (`0` items / `0` prompts)** used anywhere in Experiments `00–146`.
- **Prompt operationalization:** Whereas the ACL 2025 human study left "cultural familiarity" open to native evaluators' judgment on a 1–5 scale (mapped to `0..4`), our judge prompts (`scalar`, `rubric_conf`, `crowd_dist`) supply investigator-authored 5-level operational rubric anchors to elicit well-defined ratings and distributions.
- **Frozen evaluation set:** `200` balanced AI-generated story responses across `100` unique `(country, prompt)` clusters (`2` system generations per prompt cluster across `10` countries $\times$ `10` underlying cross-cultural question templates; `67` `Vanilla`, `73` `KB_RAG`, `60` `Search_Grounded`), with `968` individual human ratings on `0..4` ($K = 5$) from `90` country-scoped evaluator IDs (`9` evaluators per country rating that country's `10` prompts; median `5.0`, minimum `3` raters per item; `0.0%` truncation, max `3,740` chars).
- **Held-out splits and exact overlap structure:**
  1. **Primary country-stratified prompt-cluster-disjoint splits (`1,000` outer splits $\times$ `5` single-vote validation draws):** Partitions the `10` `(country, prompt)` clusters within each country `5` validation / `5` test (`50` validation clusters = `100` items; `50` test clusters = `100` items). Has **`0` shared `(country, prompt)` clusters**, while sharing all `10` countries, `89–90` country-scoped evaluators (because each country's 9-rater panel rated all 10 prompts in that country), and `9–10` of the 10 underlying cross-country question templates.
  2. **Fixed-split prompt-cluster bootstrap (`Split 0, Draw 0`, `10,000` resamples):** Holds the first `50`-cluster validation sample and its first single-vote draw fixed, and resamples the `50` held-out test `(country, prompt)` clusters with replacement.
  3. **Joint validation-plus-test prompt-cluster bootstrap (`2,000` resamples):** Resamples `50` validation clusters (retaining their `Split 0, Draw 0` sampled validation votes without country stratification) and `50` test clusters with replacement.
  4. **Exact country- and rater-disjoint splits (`252 = C(10, 5)` partitions):** Holds out `5` entire countries (`50` clusters, `100` items, `45` country-scoped evaluators) for validation and evaluates on the remaining `5` countries (`0` shared countries, `0` shared country-scoped evaluator IDs, `10` shared underlying question templates).
  5. **Exact template-disjoint splits (`252 = C(10, 5)` partitions, Post-QA Amendment 01):** Holds out `5` of the `10` underlying semantic question templates across all countries (`50` clusters, `100` items) for validation and evaluates on the remaining `5` unseen question templates (`0` shared question templates, `0` shared `(country, prompt)` clusters).

## 2. Which Metrics, Range, Units, and Reference Baselines

- **Normalized Ranked Probability Score (`nRPS`, primary deployment loss):**
  $$\mathrm{nRPS}(q, y) = \frac{1}{K - 1}\sum_{k=0}^{K-2}\Big(F_k(q) - \mathbf{1}[y \le k]\Big)^2, \quad F_k(q) = \sum_{r=0}^{k} q_r, \quad K = 5.$$
  Range: `[0, 1]`; **lower is better**. Every probability vector $q \in \Delta^4$ is smoothed as $(1 - 5\cdot 10^{-6})q + 10^{-6}$. Item risk averages $\mathrm{nRPS}(q_i, y_{ir})$ across all $R_i$ votes on item $i$, and corpus risk averages equally across items.
  - *Verified full-sample 200-item reference baselines:* Uniform forecast `(0.2, 0.2, 0.2, 0.2, 0.2)` has **`nRPS = 0.1769`**; vote-weighted pooled constant human marginal has **`nRPS = 0.1559`**; leave-one-vote-out (LOVO) empirical plug-in histogram risk is **`0.1494`**; and Bessel-unbiased truthful population floor $\frac{1}{N}\sum_i \frac{R_i}{R_i - 1} U_{\mathrm{RPS}}(\hat{H}_i)$ is **`0.1173`** (`+24.75` skill points above the pooled constant).
- **Skill Points (`sp`, primary normalized unit):**
  $$\text{Skill (sp)} = 100 \times \left(1 - \frac{R_{\text{test}}(q)}{R_{\text{test}}(b_{\text{val}})}\right),$$
  where $b_{\text{val}} \in \Delta^4$ is the smoothed empirical marginal of the `100` validation votes in that split/draw (`0` sp = tied with the budget-matched constant; **higher skill is better**).
- **Validation selection objectives:** Raw `nRPS` (minimizes validation single-vote `nRPS`), `Expected-Grade MSE` (minimizes $\frac{1}{n}\sum_{i \in S_{\text{val}}}(\mu(q_i) - Y_i)^2$), `Spearman` $\rho$, and `Pearson` $r$.
- **Downstream metrics:** 3-strategy and 9-variant mean-score Kendall $\tau_b$ (`[-1, 1]`, higher is better) and held-out pass-rate (`score >= 3`) Mean Absolute Error (`MAE` in percentage points `pp`, lower is better).

## 3. What Is Subtracted (Exact Sign Convention)

Every paired selector difference subtracts **held-out test `nRPS` of the `nRPS`-selected judge from held-out test `nRPS` of the comparator-selected judge**, divided by the budget-matched validation constant's held-out test `nRPS` and multiplied by `100`:
$$\Delta_{\text{comp vs.\ nRPS}}\text{ (sp)} = 100 \times \frac{R_{\text{test}}(\hat{j}_{\text{comp}}) - R_{\text{test}}(\hat{j}_{\text{nRPS}})}{R_{\text{test}}(b_{\text{val}})}.$$
**Positive (`+`) values always favor `nRPS` selection** (lower held-out test `nRPS` than the comparator); negative (`-`) values favor the comparator. The same metric (`held-out test nRPS`) on the exact same test items is subtracted on both sides.

## 4. Uncertainty Intervals, Inclusive Split-Tail Formula, and Multiplicity

- **Multi-split central 95% intervals (`[p2.5, p97.5]` across `1,000` outer splits):** Quantify split-sampling stability of the 5-draw split-mean gain across repeated 50/50 partitions of the fixed 200-item corpus (not independent superpopulation coverage). The frozen two-sided conservative split-tail statistic uses **inclusive** non-favorable counts (`arr <= 0.0` vs. `arr >= 0.0`), counting exact `0.00` ties against rejection:
  $$p_{\text{raw}} = \min\!\left(1,\; 2 \cdot \frac{\min(n_{\le 0},\, n_{\ge 0}) + 1}{n_{\text{splits}} + 1}\right)$$
  (minimum achievable raw $p = 2 / 1001 = 0.001998$; minimum Holm-4 $p_{\text{Holm}} = 0.007992$).
- **Primary `Pool-All` sign accounting & bootstrap CIs:** Across the `1,000` outer splits, `nRPS` vs. `Expected-Grade MSE` is positive on `932` splits, exactly `0.00` on `56` splits, and negative on `12` splits (down to `-1.40` sp; `n_{<= 0} = 68`, yielding $p_{\text{Holm}} = 0.1379$). Both fixed-split (`Split 0, Draw 0`, `10,000` test-cluster resamples) and joint (`2,000` cluster resamples) bootstrap 95% intervals are reported alongside all four primary contrasts.
- **Multiple-comparison control:** Holm-Bonferroni step-down adjustment across the `4` primary contrasts (`vs. MSE`, `vs. Spearman`, `vs. Pearson`, `vs. Constant`; $\alpha = 0.05$).

## 5. How Judges and Recalibrators Were Chosen

- **Candidate judge search spaces (exhaustive finite enumeration):**
  - `Pool-All` ($J = 12$: `4` companies $\times$ `3` paradigms [`scalar` minimum-spread adjacent-grade embedding, `rubric_conf` $\Delta^4$ vector, `crowd_dist` $\Delta^4$ vector]), `Pool-SimplexOnly` ($J = 8$: `rubric_conf + crowd_dist`), and `Pool-CrowdOnly` ($J = 4$: `crowd_dist` only). In the frozen script, the three nested pools use seed offsets `0, 10, 20`; Post-QA Amendment 01 additionally evaluates all pools and all `36` size-matched 4-company mixed $J = 4$ pools on identical validation votes (`seed_offset = 0`). Ties within `1e-12` are broken pseudorandomly via `rng.choice` (`pick_max`).
- **Pre-registered secondary recalibration & abstention arm (`splits_1000[:100]`):**
  - *Continuous recalibrators (`100` outer splits, `Draw 0` = `100` evaluations):* `Cluster-CV3-2p` (`3`-fold prompt-cluster CV selecting and fitting a 2-parameter logit slope+shift via unconstrained `BFGS`, `maxiter=70`, squared-CDF `nRPS` loss with L2 ridge `1e-3`); `1D Mean -> Cumulative-Logit` (`1` slope + `4` ordered thresholds fitted on all `100` validation votes of `j_mse` via `BFGS`, `maxiter=70`, squared-CDF loss with ridge `1e-3`, non-convex); and closed-form `1D Mean -> Tertile-Dirichlet` (`20` pseudo-votes).
  - *`Exp 145` `63`-map grid & abstention gates (`100` outer splits $\times$ `5` draws = `500` evaluations):* Exhaustive search over **`7` slopes $\times$ `9` shifts = `63` maps** (`EXP145_SLOPES x EXP145_SHIFTS`) on **5-fold** prompt-cluster CV (`Zero-Margin CV` and `Cluster-SE Bonferroni Margin Gate`). In frozen `analyze_exp147.py`, the `60/40 Split` comparator takes the first `30` sorted validation cluster IDs (`6` alphabetical countries: China..Mexico) for fitting and last `20` (`4` countries: South Korea..United States) for acceptance; Post-QA Amendment 01 adds `Exp 145`'s randomized-cluster `60/40` permutation alongside full deployment and harmful-deployment counts.
