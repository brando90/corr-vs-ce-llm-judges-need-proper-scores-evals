# How to read Experiment 46 results

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/46_real_llm_judge_rank_reversal_corr_vs_proper_scores_start_27Nov2026/HOW_TO_READ_RESULTS.md>

This folder holds two layers of results. Do not mix them.

1. **`results/`** (and **`results_B20000/`**). Frozen interim analysis from 27 Nov 2026: frontier panel complete, local panel only 3 of 12 model-by-style cells. Leave these files unchanged.
2. **`results_complete/`** (and **`results_B20000_complete/`** when present). Analysis of the finished 12-cell local panel, 30 Nov 2026, same script and seeds. Narrative: [results.md](results.md). Forecasts: `localjudges/*.jsonl`.

## Direction and metrics

- **Primary proper score S** is lower-better: multiclass or binary Brier on ChaosNLI, nRPS = RPS/(K−1) on DICES and SummEval. The `primary` column names which one.
- **Skill** SS = 1 − S / S_base is higher-better. Zero is the group-cross-fitted base-rate histogram. Negative skill is worse than the base rate.
- **CE** (nats) and **TVD** (\(0.5\sum_r |q-\hat p|\), averaged over items) are secondary; lower is better. TVD is a distribution diagnostic, not the primary individual-rating loss.
- **Pearson, Spearman, top-1, kappa** are higher-better. Pearson/Spearman compare E_q[score] to the mean human score. A constant forecast has undefined correlation (blank or NaN, not zero).
- A **significant reversal** is a judge pair where the correlation or agreement metric favors A, the primary score favors B, and both Holm-adjusted bootstrap p-values are < 0.05. A **point reversal** uses only the signs of the point estimates.
- Δ columns in `reversals.csv`: `d_metric` is metric(A) − metric(B); `d_S` is S(A) − S(B) when `versus=primary_S` (positive means A is worse on S) and skill(A) − skill(B) when `versus=skill_nrps`.

## Files in `results_complete/`

| file | what |
|---|---|
| `summary.json` | Per-panel judge lists, cell counts, significant and point reversal counts, significant S-difference counts |
| `judge_scores.csv` | Per panel, set, and judge: n, invalid fraction, S, nRPS, CE, Brier, skill, correlations, skill_nrps |
| `reversals.csv` | Every pair × set × metric, with bootstrap CIs, Holm p, and the significant flag |
| `pairwise.csv` | Underlying paired deltas |
| `kendall.csv` | Kendall tau-b between the ranking by each metric and by S, per set |
| `judge_skill_ci_all.json` | Per-judge skill CIs, plus raw/calibrated TVD, CE, nRPS, and correlations. Local cells use the frozen subset (`on_subset=true`). G-Eval rows are the full 1,600 items (`on_subset=false`) |

`qa/forecast_qa.json` has row counts, invalid rates, distribution checks, and prefix-integrity checks against the committed interim jsonl files.

## Holm floor

The smallest attainable Holm-adjusted p in a panel is (number of set-pair cells) × 2 / (B+1). With B = 4,000, that floor is about 0.025 on the 50-cell frontier panel, 0.021 on the 42-cell SummEval panel, and 0.340 on the 680-cell local+frontier panel. B = 20,000 lowers the 680-cell floor only to about 0.068, still above 0.05. A "0 significant reversals" on the large panel is therefore not a precise null.

## Panels

- `frontier_full`: five Experiment 28 judges, all ChaosNLI/DICES items (not the 150-item subset).
- `frontier_full_valid_only`: same, dropping items where any frontier judge was invalid.
- `local_plus_frontier_subset`: five frontier judges plus 12 local model×style cells, on the frozen 150-item subset of ChaosNLI and DICES (no SummEval; verbalized was not run there).
- `summeval_geval_plus_local_subset`: G-Eval GPT-4 (sampled20) plus six local *native* judges, 240 items per dimension. Verbalized local judges are not in this panel.
