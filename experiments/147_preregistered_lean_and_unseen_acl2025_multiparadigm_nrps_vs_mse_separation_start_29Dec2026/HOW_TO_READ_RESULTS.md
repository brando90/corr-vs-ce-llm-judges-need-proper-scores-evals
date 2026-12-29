# How to Read Results — Experiment 147 (Multi-Paradigm `nRPS` vs. `Expected-Grade MSE` Separation)

This guide defines every dataset split, metric, unit, subtraction direction, uncertainty interval, and selection procedure reported in `RESULTS.md`, `results.md`, and `results/exp147_results.json`.

## 1. Which Data, What Was Held Out, and Prior Exposure

- **Source corpus:** `google-research-datasets/cultural_familiarity_annotations` (Lertvittayakumjorn et al., *Proceedings of the 63rd Annual Meeting of the Association for Computational Linguistics (Volume 2: Short Papers)*, 2025, pp. 313–330; **Apache License 2.0**, pinned commit `6cd74ed016aa81f2f7646f8619307ddf55d5401e`).
- **Prior exposure:** **Zero (`0` items / `0` prompts)** used anywhere in Experiments `00–146`.
- **Frozen evaluation set:** `200` balanced AI-generated story responses across `100` unique `(country, prompt)` clusters (`2` system generations per prompt cluster across `10` countries: `10` prompts per country; `67` `Vanilla`, `73` `KB_RAG`, `60` `Search_Grounded`), with `968` individual human Cultural Familiarity ratings on the `0..4` integer ordinal scale ($K = 5$) from `90` distinct evaluators (median `5.0`, minimum `3` raters per item; `0.0%` prompt/story truncation, maximum `3,740` characters).
- **Held-out splits:**
  1. **Primary country-stratified prompt-cluster-disjoint splits (`1,000` outer splits $\times$ `5` single-vote validation draws):** Each outer split partitions the `10` prompt clusters within each of the `10` countries `5` validation / `5` test (`50` validation prompt clusters = `100` validation items; `50` test prompt clusters = `100` test items; `0%` prompt-cluster overlap between validation and test). Within each validation split, `5` independent single-vote draws sample `1` human rating per validation item ($n = 100$ single human votes on `100` distinct items). Held-out test evaluation scores all individual human ratings on the `100` unseen test items, weighted equally across test items.
  2. **Fixed-split prompt-cluster bootstrap (`split 0, draw 0`):** Holds the first `50`-cluster validation draw fixed and resamples the `50` held-out test prompt clusters with replacement (`10,000` draws).
  3. **Joint validation-plus-test prompt-cluster bootstrap:** Resamples `50` validation prompt clusters (redrawing `1` validation vote per sampled item) and `50` disjoint test prompt clusters (`2,000` draws).
  4. **Exact country- and rater-disjoint splits (`252 = C(10, 5)` exact splits):** Holds out `5` entire countries (`50` prompts, `100` items, `45` evaluators) for validation and evaluates on the remaining `5` countries (`50` prompts, `100` items, `45` evaluators), guaranteeing **0% country overlap, 0% prompt overlap, and 0% human-rater overlap** between validation and test.

## 2. Which Metrics, Range, Units, and Direction

- **Normalized Ranked Probability Score (`nRPS`, primary deployment loss):**
  $$\mathrm{nRPS}(q, y) = \frac{1}{K - 1}\sum_{k=0}^{K-2}\Big(F_k(q) - \mathbf{1}[y \le k]\Big)^2, \quad F_k(q) = \sum_{r=0}^{k} q_r, \quad K = 5.$$
  Range: `[0, 1]`; **lower is better**. Before scoring, every 5-class probability forecast $q \in \Delta^4$ is smoothed as $(1 - 5\cdot 10^{-6})q + 10^{-6}$ so every bin is strictly positive and sums to `1`. On an item with $R_i$ human votes, item risk averages $\mathrm{nRPS}(q_i, y_{ir})$ across $r = 1,\dots,R_i$, and corpus risk averages equally across items.
  - *Reference baselines on full 200-item corpus:* Uniform forecast `(0.2, 0.2, 0.2, 0.2, 0.2)` has `nRPS = 0.2389`; pooled constant human base rate has `nRPS = 0.2194`; leak-free leave-one-vote-out (LOVO) truthful empirical distribution floor is `0.1574` (`+28.25` skill points).
- **Skill Points (`sp`, primary normalized unit):**
  $$\text{Skill (sp)} = 100 \times \left(1 - \frac{R_{\text{test}}(q)}{R_{\text{test}}(b_{\text{val}})}\right),$$
  where $b_{\text{val}} \in \Delta^4$ is the constant forecast equal to the empirical marginal histogram of the `100` validation votes in that split/draw (`0` skill points = tied with the budget-matched constant forecast; `+10` sp = `10%` lower held-out test `nRPS` than the constant forecast; **higher skill is better**).
- **Validation selection objectives (comparators):**
  - **Raw `nRPS` selector:** Minimizes validation single-vote `nRPS`.
  - **Expected-Grade Mean Squared Error (`MSE`) selector:** Minimizes $\frac{1}{n}\sum_{i \in S_{\text{val}}} (\mu(q_i) - Y_i)^2$, where $\mu(q_i) = \sum_{r=0}^4 r\,q_{ir} \in [0, 4]$ and $Y_i \in \{0,1,2,3,4\}$ is the single validation vote (**lower validation MSE is selected**).
  - **Spearman rank correlation ($\rho_{\text{Sp}}$) selector:** Maximizes Spearman rank correlation between $\mu(q_i)$ and $Y_i$ on the `100` validation votes (**higher correlation is selected**).
  - **Pearson linear correlation ($r_{\text{Pe}}$) selector:** Maximizes Pearson correlation between $\mu(q_i)$ and $Y_i$ on the `100` validation votes (**higher correlation is selected**).
- **Secondary downstream metrics:**
  - **3-system leaderboard Kendall $\tau_b$:** Rank correlation between judge-predicted and human mean scores across the 3 generation systems (`Vanilla`, `KB_RAG`, `Search_Grounded`); range `[-1, 1]`, **higher is better**.
  - **Pass-rate Mean Absolute Error (`MAE`, percentage points `pp`):** $| \hat{P}(Y \ge 3) - P_{\text{human}}(Y \ge 3) | \times 100$ on held-out test items; range `[0, 100]` pp, **lower is better**.

## 3. What Is Subtracted (Exact Sign Convention)

Every paired selector difference subtracts **held-out test `nRPS` of the `nRPS`-selected judge from held-out test `nRPS` of the comparator-selected judge**, normalized by the budget-matched validation constant's held-out test `nRPS`:
$$\Delta_{\text{comp vs.\ nRPS}}\text{ (sp)} = 100 \times \frac{R_{\text{test}}(\hat{j}_{\text{comp}}) - R_{\text{test}}(\hat{j}_{\text{nRPS}})}{R_{\text{test}}(b_{\text{val}})}.$$
- **Positive (`+`) values always mean the `nRPS`-selected judge has LOWER held-out test `nRPS` (is BETTER) than the comparator** (`Expected-Grade MSE`-selected judge, `Spearman`-selected judge, `Pearson`-selected judge, or `Constant` validation marginal forecast).
- **Negative (`-`) values mean the comparator has lower held-out test `nRPS` than the `nRPS`-selected judge.**
- The same metric (`held-out test nRPS`) on the exact same held-out test items is subtracted on both sides; two different metrics are never subtracted.

## 4. Uncertainty Intervals, Resampling Units, and Multiplicity

- **Multi-split central 95% intervals (`[p2.5, p97.5]` across `1,000` outer splits):** Summarize split-sampling stability of the split-averaged paired gain across `1,000` country-stratified `50/50` prompt-cluster splits of the fixed 200-item corpus (with two-sided conservative split-tail $p_{\text{raw}} = \min(1, 2 \cdot \frac{\min(n_{<0}, n_{>0}) + 1}{1000 + 1})$, minimum achievable raw $p = 0.001998$). As noted in `PREREG.md` and the manuscript, repeated splits of a finite 200-item corpus share items across splits and quantify split-sampling stability rather than independent superpopulation coverage.
- **Fixed-split prompt-cluster bootstrap 95% CIs (`10,000` draws on `50` held-out test prompt clusters):** Standard paired percentile 95% confidence interval conditional on validation `split 0, draw 0`, resampling the `50` held-out test `(country, prompt)` clusters with replacement so both responses to a prompt stay together.
- **Exact country- and rater-disjoint range (`252 = C(10, 5)` splits):** Reports the exact mean, central 95% range `[p2.5, p97.5]`, and exact positive-split count across all `252` possible `5`-country validation / `5`-country test partitions.
- **Multiple-comparison control:** Primary inference uses **Holm-Bonferroni step-down adjustment across all `4` primary contrasts** (`nRPS` vs. `Expected-Grade MSE`, `Spearman`, `Pearson`, and `Constant`; family-wise $\alpha = 0.05$, minimum achievable Holm-4 $p_{\text{Holm}} = 0.007992$).

## 5. How Judges Were Chosen (Search Space, Optimizer, and Optimality Guarantee)

- **Candidate judge search spaces (finite exhaustive enumeration — global optimum guaranteed on every validation sample):**
  - `Pool-All` (`12` candidates = `4` frontier companies [`openai__gpt-6.3-astra`, `anthropic__claude-opus-5-5`, `google__gemini-4-neon-low`, `xai__grok-4.7-high`] $\times$ `3` elicitation paradigms [`scalar` 2-point mean-preserving embedding, `rubric_conf` 5-bin consensus rubric confidence distribution, `crowd_dist` 5-bin human-crowd disagreement distribution]).
  - `Pool-SimplexOnly` (`8` candidates = `4` companies $\times$ `{rubric_conf, crowd_dist}`, containing **only genuine 5-bin probability distributions** on $\Delta^4$ and zero 2-point scalar embeddings).
  - `Pool-CrowdOnly` (`4` candidates = `4` companies $\times$ `{crowd_dist}`, homogeneous crowd-distribution control matching `Exps 144` and `146`).
- **Selection procedure:** On each validation draw ($n = 100$ single human votes), every selector evaluates its objective on all candidates in the pool (`12`, `8`, or `4`) and picks the exact global `argmin` (or `argmax` for correlation), breaking exact floating-point ties deterministically by lexicographic judge ID.
- **Secondary post-hoc recalibration & abstention maps (`200` splits, draw 0):**
  - `1D Mean -> Cumulative-Logit` (`4` cutpoints + `1` slope fitted by L-BFGS-B on inner 3-fold prompt-cluster CV of the `100` validation votes; non-Guaranteed local optimizer only if numerical tolerances intervene, though cumulative-logit negative log-likelihood with ridge $0.1$ is strictly convex).
  - `1D Mean -> Tertile-Dirichlet` (`Exp 142` closed-form empirical tertile bins shrunk with `20` pseudo-votes toward the validation marginal — exact closed form).
  - `Cluster-CV3-2p` & `Exp 145` `63`-map grid (`9` temperature $\times$ `7` bias logit shifts evaluated exhaustively across all `63` maps on 3-fold prompt-cluster CV — exact global grid optimum).
