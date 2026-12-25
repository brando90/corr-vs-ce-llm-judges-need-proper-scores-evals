# Experiment 124: Validation-fitted skill and single-rating escalation

**Start date:** 23 Dec 2026
**Status:** PREREGISTERED — scaffolding revised after parent review, no outcome analysis run
**Prior exposure:** All seven corpora had prior exposure in earlier project analyses. This is a preregistered reanalysis, not a new unseen-corpus replication.

## How this tests the main goal

This experiment tests the main goal (proper scores at evaluation time, not correlation, to choose LLM judges) by directly comparing, on held-out actual frozen human votes, the test normalized ranked probability score (nRPS) of the judge selected by validation correlation (Pearson and Spearman) against the judge selected by validation proper score (nRPS), using a fixed cluster-disjoint split with cluster-robust inference across seven real multi-annotator corpora. If correlation-selected judges have significantly higher (worse) held-out proper risk than proper-selected judges, that is evidence that proper scores are the better evaluation-time selection instrument.

## Design summary (revised 23 Dec 2026 after parent review)

| Element | PRIMARY CONFIRMATORY | SECONDARY DESCRIPTIVE |
| --- | --- | --- |
| Split | One deterministic permutation of ALL unique clusters, half/half, cluster-disjoint. No bootstrap multiplicities. | 1,000 bootstrap/re-split/re-selection replicates |
| Validation | n=100 items without replacement, one actual frozen vote each | n=100 per replicate (multiplicity-weighted) |
| Test scoring | One actual frozen vote per test item | One sampled rating per test item (multiplicity-weighted) |
| Primary endpoint | Mean over test items of d_i = nRPS(corr-selected, y_i) - nRPS(proper-selected, y_i) | Same difference, averaged per replicate |
| Uncertainty | 1,000 whole-cluster bootstrap draws on FIXED test set (percentile 95% CI) | Percentile summaries over 1,000 replicates |
| Paired test | Two-sided cluster-robust t test (CR1 variance, df=G-1) | None (no p-values) |
| Multiple comparisons | Holm across 14 pool-by-comparator cells | None (no Holm) |
| Verdicts | SUPPORTED / NOT_SUPPORTED / INCONCLUSIVE | None (descriptive only) |
| Per-item data | `primary_items.csv` with d_i and cluster_id per item | `secondary_replicates.csv` |

### Escalation (SECONDARY DESCRIPTIVE on fixed split)

| Element | Value |
| --- | --- |
| Design | Uncertainty-ranked vs exact random-k-subset expectation |
| Random control | Exact: E[random-k risk] = (sum(judge_risks) + (k/m)*sum(delta)) / m (no Monte Carlo) |
| Uncertainty | 1,000 whole-cluster bootstrap CIs recomputing the ranking |
| Alpha grid | (0.0, 0.10, 0.20, 0.30, 0.40, 0.50) — six endpoints |
| AURC | Six-endpoint descriptive mean |
| Forecast | One actual frozen vote as one-hot; independent actual frozen vote for scoring |
| Inference | None (no Holm verdicts) |

### Completeness gates (PRIMARY)

- At least 100 unique validation items
- At least 100 unique test items
- At least 50 test clusters
- Otherwise: INCONCLUSIVE_LOW_COMPLETENESS

### Support rule (PRIMARY)

SUPPORTED only if ALL of:
1. Completeness gates met
2. Positive mean d
3. Bootstrap 95% CI lower bound > 0
4. Holm-adjusted p < 0.05 (from cluster-robust t test)
5. All 1,000 bootstrap draws valid
6. Cluster-robust t test is conclusive (variance > 1e-15, G >= 2)

Significant negative: mean < 0, CI upper < 0, Holm p < 0.05.

## Actual frozen vote equivalence

`sample_ratings(H)` draws Y ~ Categorical(H) via inverse-CDF. For an item with frozen count vector c, H = c/sum(c), so P(Y=r) = c_r/sum(c). This is **mathematically identical** to uniformly selecting one of the sum(c) actual frozen votes and recording its category. The sampled rating IS one of the item's actual frozen votes, not a synthetic new human rating. See PROTOCOL.md section 3.5 for the proof and `tests/test_exp124.py::test_actual_vote_equivalence_*` for numerical verification.

## The seven pools

| # | Pool name | Family | Source experiment |
| --- | --- | --- | --- |
| 1 | `exp94_humicroedit` | Humicroedit | Exp 94 frozen data |
| 2 | `exp94_sbic_offensive` | SBIC | Exp 94 frozen data |
| 3 | `exp94_dynasent_r1` | DynaSent | Exp 94 frozen data |
| 4 | `exp94_dynasent_r2` | DynaSent | Exp 94 frozen data |
| 5 | `exp112b_helpsteer2_f6` | HelpSteer2 | Exp 112b manifest + forecasts |
| 6 | `exp113a_frank_f6` | FRANK_CNNDM | Exp 113a manifest + forecasts + raw annotations |
| 7 | `exp117_helpsteer3_f6` | HelpSteer3_Preference | Exp 117 manifest + forecasts |

## Files

| Path | What it is |
| --- | --- |
| `scripts/pool_io.py` | Strict offline input loading; complete-case pool construction; fingerprinting |
| `scripts/preflight_inputs.py` | Hashes and validates inputs; writes `manifest/input_manifest.json`; computes no outcomes |
| `scripts/run_exp124.py` | The preregistered analysis. **DO NOT RUN until REGISTRATION.json is committed.** |
| `tests/test_exp124.py` | 64 deterministic tests covering all aspects of the revised design |
| `PROTOCOL.md` | The full preregistered protocol, matching the implemented design exactly |
| `CKPT_validation_fitted_reanalysis.md` | Checkpoint: what is done, what is frozen, what remains |
| `results.md` | **No outcomes exist yet.** Placeholder until the parent runs the analysis post-registration. |
| `manifest/input_manifest.json` | Input hashes and pool fingerprints from strict preflight (no outcomes) |

## Key changes from original scaffolding (parent review, 23 Dec 2026)

1. **Sign test removed**: The sign test over 1,000 outer bootstrap replicate means was not a valid frequentist paired test (replicates resample the same items and are dependent). Removed from all confirmatory verdicts.
2. **Primary fixed-split confirmatory analysis added**: One deterministic cluster-disjoint split per pool with cluster-robust t test (CR1 variance) and 1,000 whole-cluster bootstrap CIs on the fixed test set.
3. **Actual frozen vote equivalence documented**: `sample_ratings(H)` is mathematically equivalent to uniformly selecting one actual frozen vote. Tested numerically.
4. **Existing bootstrap runs demoted to secondary descriptive**: No p-values, no Holm, no verdicts. Labeled as stability analysis, not independent confirmatory draws.
5. **Escalation reworked**: Now on the fixed split, uses exact random-k-subset expectation (not Monte Carlo controls), 1,000 whole-cluster bootstrap CIs, secondary descriptive only.
6. **Cluster-robust t test**: CR1 variance formula `[G/(G-1)] * sum_g u_g^2 / N^2`, df=G-1, matching Cameron & Miller (2015) and the `2*stats.t.sf(|t|, df)` pattern used in experiment 101.

## Reproduction

```bash
# From this directory:

# 1. AST parse check (no execution)
python3 -c "import ast; [ast.parse(open(f).read()) for f in ['scripts/pool_io.py','scripts/preflight_inputs.py','scripts/run_exp124.py']]"

# 2. Run the deterministic test suite (no outcomes)
python3 -m pytest tests/test_exp124.py -v

# 3. Strict preflight: input hashes and manifest only (no outcomes)
python3 scripts/preflight_inputs.py

# 4. NEVER run scripts/run_exp124.py until the parent commits REGISTRATION.json
#    as part of the two-step registration freeze.
```

## Prior exposure statement

All seven corpora (Humicroedit, SBIC, DynaSent R1/R2, HelpSteer2, FRANK, HelpSteer3) were used in earlier project experiments (94, 112, 113, 117 and others). The forecast files and rating manifests are frozen artifacts from those experiments. This experiment is a **preregistered reanalysis** of existing frozen data with a new analysis pipeline. It is not a new data collection and not an unseen-corpus replication. The preregistration freezes the analysis code and input hashes before any outcome is computed.
