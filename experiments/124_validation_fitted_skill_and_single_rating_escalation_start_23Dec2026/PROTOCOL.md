# PROTOCOL — Experiment 124: Validation-fitted skill and single-rating escalation

**Preregistered:** 23 Dec 2026 (revised after parent review same day)
**Status:** FROZEN before any outcome analysis. `run_exp124.py` must not execute until `REGISTRATION.json` is committed on `main` as part of the two-step registration freeze.

This protocol matches the implemented design in `scripts/run_exp124.py` and `scripts/pool_io.py` exactly. Any deviation after registration must be labeled as a deviation.

---

## 1. Research question

When selecting an LLM judge at evaluation time, does selecting by validation correlation (Pearson or Spearman) produce a judge with higher (worse) held-out proper risk than selecting by validation proper score (normalized RPS)?

## 2. Connection to the main goal

The project's main goal is an argument, theory and evidence for using proper scores at evaluation time, not correlation, to choose LLM judges. This experiment provides direct confirmatory evidence: it compares correlation-based vs proper-score-based judge selection on the same held-out actual frozen human votes, using the proper score (normalized RPS) as the evaluation metric, with cluster-robust frequentist inference on a fixed cluster-disjoint split.

## 3. Data: seven frozen pools

All inputs are strict local readers. No network access. No downloads. No paid calls.

| # | Pool name | Family | Items source | Forecasts source | Judges |
| --- | --- | --- | --- | --- | --- |
| 1 | `exp94_humicroedit` | Humicroedit | `experiments/94_.../data_frozen/items.jsonl.gz` | `experiments/94_.../data_frozen/forecasts/*.jsonl.gz` | 7 frozen in Exp 94 |
| 2 | `exp94_sbic_offensive` | SBIC | same | same | 7 frozen in Exp 94 |
| 3 | `exp94_dynasent_r1` | DynaSent | same | same (4-class collapsed to 3) | 7 frozen in Exp 94 |
| 4 | `exp94_dynasent_r2` | DynaSent | same | same (4-class collapsed to 3) | 7 frozen in Exp 94 |
| 5 | `exp112b_helpsteer2_f6` | HelpSteer2 | `experiments/112_.../manifest/exp112_sample_manifest.json` | `experiments/112_.../forecasts/*.jsonl` + sensitivity file | 6 frontier (F6) |
| 6 | `exp113a_frank_f6` | FRANK_CNNDM | `experiments/113_.../manifest/exp113_sample_manifest.json` | `experiments/113_.../forecasts/*.jsonl` | 6 frontier (F6) |
| 7 | `exp117_helpsteer3_f6` | HelpSteer3_Preference | `experiments/117_.../manifest/exp117_sample_manifest.json` | `experiments/117_.../forecasts/*.jsonl` | 6 frontier (F6) |

The six frontier judges (F6) are: `openai__gpt-6.3-astra`, `openai__gpt-6.2-astra`, `anthropic__claude-opus-5-5`, `anthropic__claude-sonnet-5-5`, `google__gemini-4-carbon-low`, `google__gemini-4-neon-low`.

### 3.1 Prior exposure

All seven corpora had prior exposure in earlier project analyses (Experiments 94, 112, 113, 117 and others). This is a preregistered reanalysis of frozen data, not a new unseen-corpus replication.

### 3.2 Complete-case rule

An item enters the analysis only if ALL of the following hold:
1. Its rating counts are finite, nonnegative, and sum to a positive value.
2. Its cluster ID is non-empty.
3. Its item ID is not duplicated in the items list.
4. Every judge has a valid forecast for it: present in the forecast file, with at least 2 categories, all finite, all nonnegative, positive sum, and exactly K categories (matching the pool's K).

Missing or invalid forecasts are counted per judge and never uniform-filled. Duplicate item IDs invalidate all occurrences of that ID. Duplicate forecast IDs within a file invalidate that ID for that judge.

All exclusion counts are reported in `input_report.excluded_reason_counts_before_overlap` with keys: `invalid_counts`, `empty_cluster`, `duplicate_item_ids`, `missing_or_invalid_forecast`. The sorted list of duplicate item IDs is in `input_report.duplicate_item_ids`.

### 3.3 Probability floor

Every forecast row is normalized to sum to 1, then floored: `p = (1 - K*eps)*p + eps` with `eps = 1e-6`, then renormalized. This guarantees strictly positive forecasts for CE.

### 3.4 Input fingerprinting

Each pool receives a SHA-256 fingerprint over: pool name, judge list, complete item IDs hash, Q/C/H array hashes, cluster array hash, and source file records (path, scope, bytes, sha256). Recorded in `input_report.fingerprint` and in `manifest/input_manifest.json`.

### 3.5 Actual frozen vote equivalence (PROOF)

**Claim.** `sample_ratings(H)` draws are mathematically equivalent to uniformly selecting one actual frozen vote per item. They are NOT synthetic new human ratings.

**Proof.** For an item with frozen count vector `c = (c_0, ..., c_{K-1})` where `sum(c) = n_votes > 0`:

- The empirical distribution is `H = c / sum(c)`, so `H_r = c_r / n_votes`.
- `sample_ratings` draws `U ~ Uniform(0,1)` and returns `Y = min{r : U <= cumsum(H)_r}` (inverse-CDF).
- `P(Y = r) = P(cumsum(H)_{r-1} < U <= cumsum(H)_r) = H_r = c_r / n_votes`.
- Uniformly selecting one of the `n_votes` actual frozen votes gives `P(category = r) = c_r / n_votes` (there are `c_r` votes of category `r`).
- Therefore `P(Y = r) = P(uniform vote selection returns category r)` for all `r`. The two procedures are distributionally identical.

**Consequences tested in `tests/test_exp124.py`:**
- `test_actual_vote_equivalence_category_probabilities`: empirical frequencies match `c_r/sum(c)`.
- `test_actual_vote_equivalence_one_vote_per_item`: exactly one rating per item per draw.
- `test_actual_vote_equivalence_matches_uniform_selection`: direct numerical comparison against uniform selection from the explicit vote list.
- `test_actual_vote_disjoint_items_across_splits`: fixed split ensures disjoint items and clusters across validation/test.

**TVD remains a sparse empirical-distribution diagnostic.** TVD is computed against the full empirical distribution `H`, not against sampled votes. It measures distributional distance, not per-sample proper loss.

---

## 4. Metrics

### 4.1 Normalized ranked probability score (nRPS) — PRIMARY

For forecast `q` over K ordinal categories `0..K-1` and observed rating `y`:

```
F_k = sum_{r<=k} q_r          for k = 0..K-2
G_k = 1[y <= k]               for k = 0..K-2
nRPS(q, y) = (1/(K-1)) * sum_{k=0}^{K-2} (F_k - G_k)^2
```

Range: [0, 1]. Lower is better.

### 4.2 Cross-entropy (CE) — SECONDARY DESCRIPTIVE

```
CE(q, y) = -log(q_y)
```

Natural log, nats. Lower is better.

### 4.3 Total variation distance (TVD) — SECONDARY DESCRIPTIVE

```
TVD(q, h) = 0.5 * sum_r |q_r - h_r|
```

Against the full empirical distribution `h`. Range: [0, 1]. Lower is better. This is a sparse empirical-distribution diagnostic, not a per-sample proper loss.

### 4.4 Base forecast and skill points

Base forecast = empirical marginal of validation votes (with 1e-6 floor). Fitted on validation only.

```
skill_points = 100 * raw_difference / base_risk_on_same_test_set
```

### 4.5 Self-uncertainty (for escalation ranking)

```
self_uncertainty(q) = (1/(K-1)) * sum_{k=0}^{K-2} F_k * (1 - F_k)
```

Equals `E_{y~q}[nRPS(q, y)]`. Higher = more spread = more uncertain.

---

## 5. PRIMARY CONFIRMATORY ANALYSIS (fixed split)

### 5.1 Fixed cluster-disjoint split

For each pool:
1. Take ALL unique clusters. Apply one deterministic random permutation (seeded by `seed + crc32(pool_name) % 100000`).
2. Assign first half to validation, second half to test. **Cluster-disjoint**: no cluster in both splits.
3. **No bootstrap multiplicities**: each item appears at most once per split.

### 5.2 Completeness gates

- `n_val_unique >= 100` unique validation items
- `n_test_unique >= 100` unique test items
- `n_test_clusters >= 50` test clusters

If any gate fails: `INCONCLUSIVE_LOW_COMPLETENESS` for all cells in that pool.

### 5.3 Validation procedure

1. Sample `n_val_use = min(100, len(val_indices))` validation items without replacement.
2. Draw one actual frozen vote per selected validation item (via `sample_ratings`, equivalent to uniform frozen-vote selection).
3. Select judges using validation only:
   - **proper**: lowest mean nRPS on validation votes
   - **spearman**: highest Spearman correlation between forecast mean and validation votes
   - **pearson**: highest Pearson correlation between forecast mean and validation votes
4. Fit base forecast on validation votes only.

### 5.4 Test scoring

1. Draw one actual frozen vote per test item, independent across items conditional on frozen counts.
2. Compute per-item nRPS for proper-selected and each correlation-selected judge.
3. **Primary endpoint**: per-item difference `d_i = nRPS(corr-selected_i, y_i) - nRPS(proper-selected_i, y_i)`. Positive favors proper.
4. Save per-item differences and cluster IDs to `primary_items.csv`.

### 5.5 Uncertainty: cluster bootstrap on fixed test set

- 1,000 bootstrap draws. Each draw: resample G whole clusters with replacement from the G test clusters, preserving every item in a drawn cluster.
- Recompute the item-weighted mean d for each draw.
- Report percentile 95% CI (2.5th and 97.5th percentiles).
- Selection and validation stay fixed across all draws.
- Require all 1,000 draws valid (finite means).

### 5.6 Paired test: cluster-robust t test

Two-sided cluster-robust t test on the original item differences:

```
N = number of test items, G = number of test clusters
mean_d = mean(d_i)
u_g = sum_{i in cluster g} (d_i - mean_d)
var(mean_d) = [G/(G-1)] * sum_g u_g^2 / N^2     (CR1 finite-sample correction)
t = mean_d / sqrt(var(mean_d))
df = G - 1
p = 2 * P(T_{df} >= |t|) = 2 * scipy.stats.t.sf(|t|, df)
```

This is the standard CR1 cluster-robust (sandwich) variance estimator for the sample mean (Cameron & Miller 2015), matching implementations in fixest (R), linearmodels (Python), and statsmodels `cov_type='cluster'`. The `2*stats.t.sf(|t|, df)` pattern matches experiment 101's HKSJ test.

**Inconclusive handling**: if `var <= 1e-15` or nonfinite, or `G < 2`, the test is marked `INCONCLUSIVE_TEST` rather than claiming significance.

### 5.7 Holm-Bonferroni and verdicts

- **Family**: 14 cells (7 pools x 2 comparators: spearman, pearson).
- Holm-adjusted p-values computed across all 14 simultaneously.
- **SUPPORTED** only if ALL:
  1. Completeness gates met
  2. `mean_d > 0`
  3. Bootstrap CI lower bound > 0
  4. Holm-adjusted p < 0.05
  5. All 1,000 bootstrap draws valid
  6. Cluster-robust t test conclusive
- **Significant negative**: `mean_d < 0`, CI upper < 0, Holm p < 0.05.
- **INCONCLUSIVE_LOW_COMPLETENESS**: gates failed.
- **INCONCLUSIVE_TEST**: variance zero/nonfinite or G < 2.
- **INCONCLUSIVE_BOOTSTRAP**: not all 1,000 draws valid.
- Otherwise: **NOT_SUPPORTED**.

**No sign test.** The sign test over outer bootstrap replicates was removed because replicates resample the same items and are dependent, making it invalid as a frequentist paired test.

---

## 6. SECONDARY DESCRIPTIVE ANALYSIS

### 6.1 Bootstrap stability replicates

The existing 1,000 full bootstrap/re-split/re-selection runs are retained as **secondary descriptive stability analysis only**:

- Each replicate: bootstrap resample clusters with replacement (symmetric multiplicities), re-split distinct clusters half/half, re-sample validation votes, re-select judges, re-score on test.
- Reported: valid/invalid counts, invalid reasons, percentile summaries (mean, sd, 2.5/97.5 percentiles) of raw and skill-point differences.
- **NOT reported**: p-values, Holm adjustments, verdicts, or any confirmatory language.
- **Labeling**: "These replicates resample the same corpora and are NOT independent confirmatory draws."

### 6.2 Escalation (fixed split, secondary descriptive)

Computed on the fixed test set from the primary analysis, for the proper-selected judge:

- `judge_item_risks[i]` = nRPS of proper-selected judge on item i
- `y_escalation` = independent actual frozen vote per test item
- `escalation_forecast[i]` = one-hot of `y_escalation[i]`
- `escalation_item_risks[i]` = nRPS of one-hot forecast against `y_test[i]`
- `delta[i]` = `escalation_item_risks[i] - judge_item_risks[i]`
- `uncertainty[i]` = self-uncertainty of proper-selected judge on item i

For each alpha in (0.0, 0.10, 0.20, 0.30, 0.40, 0.50):
- `k = floor(alpha * m)` where m = number of test items
- **Uncertainty-ranked risk**: sort by descending uncertainty, escalate top-k, compute mean risk
- **Exact random-k expectation**: `E[random-k mean risk] = (sum(judge_risks) + (k/m)*sum(delta)) / m`
  - This is exact (not Monte Carlo): by symmetry, each item has probability k/m of being in a random k-subset
  - Verified against brute-force enumeration in tests
- `raw_difference = exact_random_risk - uncertainty_risk`. Positive favors uncertainty-ranked.
- **1,000 whole-cluster bootstrap CIs**: resample test clusters with replacement, recompute the uncertainty ranking and both risks on each draw, report percentile 95% CI.

**AURC**: simple mean of `raw_difference` across all six alpha endpoints. Declared six-endpoint descriptive mean.

**No Holm verdicts for escalation.** Secondary descriptive only.

---

## 7. Registered analysis parameters

| Parameter | Value | Source |
| --- | --- | --- |
| `seed` | (set at registration) | `expected["seed"]` |
| `min_unique_items` | (set at registration; for secondary descriptive only) | `expected["min_unique_items"]` |
| `n_budget` | 100 | `expected["n_budget"]` |
| `secondary_replicates` | 1,000 | `expected["secondary_replicates"]` |
| `alphas` | (0.0, 0.10, 0.20, 0.30, 0.40, 0.50) | Checked against `ALPHAS` |
| Primary gates | 100 val items, 100 test items, 50 test clusters | Constants in code |
| Primary bootstrap draws | 1,000 | Constant `PRIMARY_N_BOOTSTRAP` |

Per-pool seed derivation:
- Primary: `seed + (crc32(pool_name) % 100000)`
- Secondary replicate r: `seed + (crc32(pool_name) % 100000) + r * 1009`

---

## 8. What is NOT computed (no outcomes yet)

As of 23 Dec 2026, **no outcome analysis has been run**:
- AST parse check on all scripts: done.
- 64 deterministic pytest tests: done, all passing.
- Strict preflight (input hashes only): done.
- `run_exp124.py`: **NEVER executed**. No CSV or JSON outcome file exists.
- `REGISTRATION.json`: does not yet exist. Parent will create it during the two-step freeze.

---

## 9. Limitations

1. All seven corpora had prior exposure; this is a preregistered reanalysis, not a new unseen-corpus replication.
2. Sampled ratings are actual frozen votes resampled via inverse-CDF (equivalent to uniform frozen-vote selection), not synthetic new human ratings. The analysis does not know the population rating laws beyond the frozen counts.
3. Escalation uses one actual frozen vote as a one-hot forecast and an independent actual frozen vote for scoring; it is not consensus escalation.
4. TVD is computed against the full empirical distribution H (sparse empirical-distribution diagnostic), while nRPS and CE use single actual frozen votes.
5. Complete-case exclusions are reported; no missing forecast is uniform-filled.
6. Secondary descriptive bootstrap replicates reuse the same corpora and are not independent confirmatory draws.
7. The cluster-robust t test assumes G is large enough for the t distribution with G-1 df to be a reasonable approximation. With G=50 (the minimum gate), df=49, which is adequate.
