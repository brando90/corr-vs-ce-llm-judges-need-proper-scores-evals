# How to Read Experiment 123 Results

**Read `CORRECTIONS_round14_2026-12-23.md` first.** It contains required context for interpreting every number in this folder.

## Result Files

| File | Status | Description |
| --- | --- | --- |
| `results/exp123_results.json` | Frozen (Round 13) | Raw per-pool and summary results for Parts A and B |

## Critical Scope Notes (Round 14)

1. **All skill-point (sp) values are test-plug-in descriptive.** The denominator `base_test_rps` is computed from `H[test_idx].mean(axis=0)` — fit on and evaluated against the same test items. These are NOT out-of-sample deployment estimates.
2. **Part B "escalation" is oracle plug-in sensitivity.** The "oracle" is `self_uncertainty(H)` — the plug-in self-uncertainty of the empirical human histogram — not a fresh independent human rating. No new human data was collected.
3. **Corruption η is a selection probability**, not a guaranteed realized changed-vote fraction. The realized fraction is binomial with mean η.
4. **AURC is an unweighted six-endpoint mean** over α ∈ {0.0, 0.1, 0.2, 0.3, 0.4, 0.5}, not a trapezoidal integral.
5. **80 outer replicates** — below the repo's 1,000-draw confirmatory standard. Intervals are exploratory.
6. **No multiplicity correction** across the many declared cells.

## Understanding the JSON Schema (`exp123_results.json`)

### Top-Level Fields

```json
{
  "experiment": "123_...",
  "n_pools": 7,
  "n_budget": 100,
  "reps": 80,
  "splits": 5,
  "denominator": "clean_test_base_rate_nrps"
}
```

### Part A (`part_a_summary`)

Keyed by corruption mode (`uniform_spammer`, `midpoint_clicker`, `contrarian_flip`), then by η (`"0.00"`, `"0.10"`, `"0.20"`, `"0.30"`), then by metric:

| Metric | Subtraction | Positive means |
| --- | --- | --- |
| `top1_pr_vs_sp` | test_r[Spearman] − test_r[Proper] | Proper selection better |
| `top1_pr_vs_pe` | test_r[Pearson] − test_r[Proper] | Proper selection better |
| `shrink_vs_sp` | test_r[Spearman] − test_r[Shrink] | Shrink better than Spearman |

Each metric has: `mean`, `median`, `frontier3_mean`, `n_pos`, `n_ci_above_0`, `n_ci_below_0` (out of 7 pools).

**Formula:** `sp = 100 × (test_r[correlation] − test_r[proper]) / base_test_rps`

### Part B (`part_b_summary`)

Keyed by metric:

| Metric | Subtraction | Positive means |
| --- | --- | --- |
| `aurc_pr_vs_sp` | aurc[Spearman] − aurc[Proper] | Proper has lower AURC (better) |
| `aurc_pr_vs_pe` | aurc[Pearson] − aurc[Proper] | Proper has lower AURC (better) |
| `aurc_simplex_vs_sp` | aurc[Spearman] − aurc[Simplex] | Simplex has lower AURC (better) |
| `esc20_pr_vs_sp` | risk20[Spearman] − risk20[Proper] | Proper better at 20% escalation |
| `esc20_pr_vs_pe` | risk20[Pearson] − risk20[Proper] | Proper better at 20% escalation |
| `esc20_simplex_vs_sp` | risk20[Spearman] − risk20[Simplex] | Simplex better at 20% escalation |
| `esc20_urps_vs_random_within_pr` | random20 − urps20 (within Proper) | U_RPS gating better than random |

Each metric has: `mean`, `median`, `frontier3_mean`, `n_pos`, `n_ci_above_0`, `n_ci_below_0` (out of 7 pools).

### Per-Pool Data (`per_pool`)

Each pool entry has `pool`, `family`, `pool_type`, `K`, `J`, `N`, `part_a` (same structure as summary but per-pool), and `part_b` (same).

## What "CI < 0" and "CI > 0" Mean

- `n_ci_below_0`: number of pools (out of 7) where the entire 95% bootstrap interval is below zero. For Part A metrics (where positive = proper better), CI < 0 means the correlation selector is significantly better — a **reversal**.
- `n_ci_above_0`: number of pools where the entire 95% interval is above zero. For Part A, this means proper selection is significantly better.

## What Was NOT Done

- No Bessel-unbiased correction was computed (the paper's "6/7 remain positive under Bessel-unbiased" claim is unsupported — see Corrections).
- No new human data was collected for "escalation."
- No trapezoidal AURC integration was performed.
- No multiplicity correction (Holm-Bonferroni) was applied.
- BFGS convergence for any optimizer was not checked (Exp 123 does not use BFGS; this note applies to Exp 122's `ordinal_grm_discrimination`).
