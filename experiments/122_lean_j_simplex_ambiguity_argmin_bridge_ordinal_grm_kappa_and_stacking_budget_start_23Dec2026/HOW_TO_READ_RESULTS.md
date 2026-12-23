# How to Read Experiment 122 Results

**Read `CORRECTIONS_round14_2026-12-23.md` first.** It contains required context for interpreting every number in this folder.

## Result Files

| File | Status | Description |
| --- | --- | --- |
| `results/exp122_results.json` | Frozen (Round 13) | Raw per-pool and summary results for Parts B and C |
| `results/lean_check_122_report.json` | Frozen (Round 13) | Lean receipt with unused-Rhat warning |
| `results/lean_check_122_report_round14_2026-12-23.json` | Round 14 | Lean receipt after `let _Rhat` fix; 0 warnings |
| `results/numerical_check_122_report.json` | Round 14 (latest) | Numerical verification with independent exact fractions |
| `results/numerical_check_122_report_round13_frozen.json` | Frozen (Round 13) | Original numerical receipt (tautological witness) |
| `results/numerical_check_122_report_round14_2026-12-23.json` | Round 14 | Copy of Round 14 numerical receipt |

## Understanding the JSON Schema (`exp122_results.json`)

### Part B (`part_b_summary_nrps_sp`, `part_b_summary_w1_x100`, `part_b_summary_brier_sp`)

Each metric has three summary blocks, keyed by selector name (`ordinal_grm_disc`, `kappa_quad`, `kappa_lin`, `krippendorff_alpha`, `reg_ce_1e2`, `spearman`, `pearson`), each with three pool subsets (`all_12`, `dedup_11`, `primary_7`):

```json
{
  "n_pools": 12,           // number of pools in this subset
  "mean": 10.24,           // mean skill points across pools
  "median": 2.90,          // median skill points
  "n_pos": 10,             // pools with mean > 0
  "n_ci_above_0": 4,       // pools where entire 95% CI > 0
  "n_ci_below_0": 0        // pools where entire 95% CI < 0
}
```

**Subtraction order:** `sp = 100 × (test_metric[alternative_selector] − test_metric[nRPS_selector]) / base_test_metric`

- **Positive sp** = alternative selector has **higher** (worse) test metric than nRPS → nRPS is better.
- **Negative sp** = alternative selector has **lower** (better) test metric than nRPS → alternative is better.

**Critical:** For Brier (`part_b_summary_brier_sp`), `reg_ce_1e2` has **negative** mean (−0.69 all-12, −1.20 primary-7), meaning regularized CE has **lower** (better) Brier score than nRPS. This adverse result was omitted from Round 13 `RESULTS.md`.

### Part C (`part_c_summary`)

Keyed by budget (`"15"`, `"25"`, `"50"`, `"100"`, `"200"`), then by comparison key:

| Key | Subtraction | Positive means |
| --- | --- | --- |
| `convex2_vs_top1_pr` | top1_pr − convex2 | Convex-Top2 better |
| `simplex_vs_top1_pr` | top1_pr − simplex | Simplex-J better |
| `shrink_vs_top1_pr` | top1_pr − shrink | Simplex-J-Shrink better |
| `shrink_vs_top1_sp` | top1_sp − shrink | Shrink better than Top-1 Spearman |
| `simplex_vs_top1_sp` | top1_sp − simplex | Simplex better than Top-1 Spearman |

Each has `all12_mean`, `all12_n_ci_below_0`, `dedup11_mean`, `primary7_mean`, `dom4_mean`.

### Per-Pool Data (`part_b_per_pool`, `part_c_per_pool`)

Each pool entry has `pool`, `family`, `pool_type`, `K`, `J`, `N`, and per-selector `{mean, sd, lo, hi}` where `lo`/`hi` are the 95% bootstrap interval bounds across 80 outer replicates.

## Understanding the Lean Receipt

- `outcome: "passed"` — all declarations compiled
- `problems: []` — no errors
- `axioms` — must list only `propext`, `Classical.choice`, `Quot.sound` for each declaration
- Round 13 receipt has an `output_tail` containing an `unusedVariables` warning for `Rhat`; Round 14 receipt has zero warnings

## Understanding the Numerical Check Receipt

- `j_simplex_cases: 20000` — random J-simplex mixture tests
- `max_ambiguity_abs_err` — max |lhs − (avg_r − amb)| across cases (should be < 1e-12)
- `jensen_violations` — count of cases where Jensen inequality fails (should be 0)
- `exact_fraction_j3_k3` — independent exact-fraction witness (Round 14: r_bar=2/9, avg_r=4/9, ambiguity=2/9)
- `argmin_erm_violations` — violations of ERM-provable structural facts (should be 0)
- `argmin_hpair_holds` / `argmin_hpair_fails` — how often the hpair hypothesis holds for random instances (Round 14: 249 hold, 4751 fail)
- `argmin_regret_bound_violations_on_hpair_subset` — regret bound violations on hpair-satisfying subset (should be 0)

**Scope note:** `end_to_end_argmin_regret_bound` assumes `hpair` as a hypothesis. ERM alone does not prove it. The ~5% hold rate (249/5000) confirms hpair is a strong additional assumption.
