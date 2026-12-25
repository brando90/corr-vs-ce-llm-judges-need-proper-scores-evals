# CKPT — Experiment 124: Validation-fitted skill and single-rating escalation

**Date:** 23 Dec 2026 (revised after parent review)
**Session:** Preregistration scaffolding revision (sub-session of parent)
**Status:** Scaffolding revised per parent review. Ready for parent re-review and two-step registration freeze.

---

## What changed (parent review response)

### 1. Sign test removed from confirmatory verdicts

The sign test over 1,000 outer bootstrap replicate means (`paired_p_value`) was removed. Replicates resample the same items and are dependent, making the sign test invalid as a frequentist paired test. The function is no longer called anywhere in the confirmatory path.

### 2. Actual frozen vote equivalence documented and tested

`sample_ratings(H)` draws Y ~ Categorical(H) via inverse-CDF. For an item with frozen count vector c, P(Y=r) = c_r/sum(c), which is mathematically identical to uniformly selecting one of the sum(c) actual frozen votes. Documented in:
- Code: `sample_ratings` docstring in `run_exp124.py`
- Protocol: PROTOCOL.md section 3.5 (full proof)
- Tests: `test_actual_vote_equivalence_category_probabilities`, `test_actual_vote_equivalence_one_vote_per_item`, `test_actual_vote_equivalence_matches_uniform_selection`, `test_actual_vote_equivalence_deterministic_counts`, `test_actual_vote_disjoint_items_across_splits`

### 3. PRIMARY fixed-split confirmatory analysis added

New functions in `run_exp124.py`:
- `fixed_split()`: one deterministic permutation of ALL unique clusters, half/half, cluster-disjoint, no bootstrap multiplicities. Gates: >=100 val items, >=100 test items, >=50 test clusters.
- `cluster_robust_t_test()`: two-sided CR1 cluster-robust t test. Formula: `var = [G/(G-1)] * sum_g u_g^2 / N^2`, `t = mean/sqrt(var)`, `df=G-1`, `p = 2*stats.t.sf(|t|, df)`. Inconclusive if var <= 1e-15 or G < 2.
- `cluster_bootstrap_ci()`: 1,000 whole-cluster bootstrap draws on the FIXED test set. Resamples clusters with replacement, preserves all items in drawn clusters, recomputes item-weighted mean d. Percentile 95% CI.
- `primary_fixed_split_analysis()`: full confirmatory pipeline per pool. Outputs per-item differences with cluster IDs for `primary_items.csv`.
- `primary_verdict()` / `primary_significant_negative()`: verdict logic using cluster-robust t + bootstrap CI + Holm. No sign test.

### 4. Existing bootstrap runs demoted to SECONDARY DESCRIPTIVE

- `evaluate_replicate()` and `evaluate_pool_secondary()`: retained but stripped of all inference. No p-values, no Holm, no verdicts.
- `build_summary()`: secondary cells labeled `"analysis_type": "SECONDARY_DESCRIPTIVE_STABILITY"` with explicit note "These replicates resample the same corpora and are NOT independent confirmatory draws."
- Test `test_secondary_evaluate_replicate_no_pvalues` verifies no p-value/verdict/Holm fields exist.

### 5. Escalation reworked (fixed split, secondary descriptive)

- Now computed on the fixed test set from the primary analysis (not per-bootstrap-replicate).
- Uses **exact random-k-subset expectation**: `E[random-k risk] = (sum(judge_risks) + (k/m)*sum(delta)) / m`. Verified against brute-force enumeration in `test_exact_random_subset_expectation` and `test_exact_random_subset_nonzero_delta`.
- 1,000 whole-cluster bootstrap CIs recompute the uncertainty ranking on each draw.
- No Monte Carlo random controls (replaced by exact expectation).
- No Holm verdicts. AURC remains six-endpoint descriptive mean.
- One actual frozen vote as one-hot escalation forecast; independent actual frozen vote for scoring.

### 6. Cluster-robust t test formula validated

The CR1 formula `[G/(G-1)] * sum_g u_g^2 / N^2` is the standard bias-reduced cluster-robust variance for the sample mean (Cameron & Miller 2015). The `2*stats.t.sf(|t|, df)` pattern matches experiment 101's HKSJ implementation. Hand-computed tests:
- `test_cluster_robust_t_test_hand_computed`: 4 items, 2 clusters, exact values verified.
- `test_cluster_robust_t_test_single_item_per_cluster`: reduces to standard variance when G=N.
- `test_cluster_robust_t_test_perfectly_opposite_clusters`: known p=0.5 case.
- `test_cluster_robust_t_test_matches_manual_computation`: random data vs direct computation.
- `test_cluster_robust_t_test_zero_variance_inconclusive`: zero variance -> inconclusive.
- `test_cluster_robust_t_test_fewer_than_two_clusters`: G<2 -> inconclusive.

---

## Test results

**64 tests, all passing, deterministic across runs.**

```
python3 -m pytest tests/test_exp124.py -v
# 64 passed in 1.97s
# Run twice: identical results
```

Coverage:
- Hand-computed metrics (nRPS, CE, TVD, self-uncertainty, floor_renorm)
- Actual frozen vote equivalence (4 tests)
- Fixed disjoint splits (5 tests: cluster-disjoint, no multiplicities, gates, deterministic, half-half)
- Cluster-robust t test (6 tests: hand-computed, single-item-per-cluster, zero-variance, <2 clusters, empty, opposite-clusters, manual match)
- Cluster bootstrap CI (4 tests: deterministic, preserves clusters, all valid, multiplicities)
- Exact random-k expectation (2 tests: brute-force verification)
- Per-item difference signs (2 tests)
- Holm known answers (5 tests)
- Primary verdict logic (9 tests)
- Strict missing/invalid/duplicate handling (6 tests)
- Correlation and selection (5 tests)
- Deterministic synthetic smoke runs (8 tests)

---

## What is NOT done (by design)

- `run_exp124.py` has **NEVER been executed**. No outcome analysis.
- `REGISTRATION.json` does not exist. Parent creates it during the two-step freeze.
- No commit or push. All changes uncommitted.
- Preflight manifest from the original scaffolding may need regeneration if pool_io.py changed (it did not in this revision — only run_exp124.py and tests changed).

---

## What remains (parent session)

1. Re-review the revised scripts, tests, README, PROTOCOL, and this checkpoint.
2. Verify preflight manifest is still valid (pool_io.py unchanged, so fingerprints should match).
3. Create `REGISTRATION.json` with:
   - `protocol_commit`: commit hash of the commit adding PROTOCOL.md and frozen scripts.
   - `files`: SHA-256 of each script file.
   - `pools`: name + fingerprint for each of the 7 pools.
   - `analysis`: `{seed: <value>, min_unique_items: <value>, n_budget: 100, secondary_replicates: 1000, alphas: [0.0, 0.10, 0.20, 0.30, 0.40, 0.50]}`.
4. Commit step 1: PROTOCOL.md + scripts + tests + README + CKPT + results.md + manifest.
5. Commit step 2: REGISTRATION.json (the freeze).
6. Only then run `python3 scripts/run_exp124.py`.

---

## Remaining statistical limitations (for parent awareness)

1. **Cluster-robust t test with small G**: The minimum gate is 50 test clusters (df=49). The t distribution with df=49 is adequate but not exact for very small G. Pools with fewer clusters will be INCONCLUSIVE_LOW_COMPLETENESS.
2. **Fixed split is one draw**: The primary analysis uses one deterministic split per pool. Split-to-split variability is not captured in the confirmatory analysis (it is partially captured by the secondary descriptive bootstrap). This is a deliberate design choice for confirmatory validity — one pre-registered split, not a search over splits.
3. **Actual frozen vote resampling**: While mathematically equivalent to uniform frozen-vote selection, the analysis still resamples from frozen counts rather than observing new human ratings. The inferential target is the frozen empirical distribution, not the population rating law.
4. **Prior exposure**: All corpora were used in earlier analyses. This is a reanalysis, not a fresh replication.
