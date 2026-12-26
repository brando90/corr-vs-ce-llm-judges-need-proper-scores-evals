# Two judge pools in the 16-panel synthesis (12-25-2026)

**Doc link** [Pool audit](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/132_source_grouped_selection_and_single_draw_triage_start_25Dec2026/POOL_AUDIT.md)

**TLDR** As of 12-25-2026, this post hoc audit found two distinct rosters of judge model identifiers among the 16 previously analyzed panels. Nine panels used the same five frontier judges. Four panels in Experiment 94 and three in Experiment 98 used the same seven open-weight judges.

## Held-out loss of the correlation choice minus the proper-score choice

The table weights every panel equally within its pool. Each entry is in skill points. Positive values favor proper selection. Ranges show the smallest and largest panel means. Positive counts refer to signs alone.

| Judge pool | Correlation selector | Mean | Median | Range | Positive panels |
|---|---|---:|---:|---:|---:|
| Frontier | Spearman | +5.42 | +4.60 | -0.43 to +12.55 | 8/9 |
| Frontier | Pearson | +3.45 | +2.86 | -0.10 to +11.38 | 8/9 |
| Open-weight | Spearman | +22.43 | +19.92 | -0.58 to +74.15 | 6/7 |
| Open-weight | Pearson | +16.31 | +5.33 | +0.21 to +71.99 | 7/7 |

The two fixed judge pools cover different tasks and elicitation settings. The open-weight mean is sensitive to Humicroedit. These summaries describe observed panels only. Two pools provide no basis here for between-pool inference. We calculated no new hypothesis tests or confidence intervals.

## Reading the differences

Every selector compared all judges in its pool without training. It used one sampled vote per distinct validation item, targeting 100 votes. Measuring Hate Speech averaged 88.647 votes with a minimum of 80. Each split evaluated both selections on the same held-out items. For that split, divide the correlation choice's loss minus the proper choice's loss by the held-out loss of the validation-half rating frequencies, then multiply by 100. One point represents 1% of that reference loss. The panel means average these differences over the original splits and bootstrap draws.

The proper selector minimizes normalized ranked probability score (mean squared cumulative probability error across nonterminal rating cutpoints, 0 to 1) or, for the three ChaosNLI panels, multiclass Brier score (summed squared probability error against the observed category, 0 to 2). Lower loss is better. The other selectors maximize Spearman or Pearson correlation of expected ratings with votes. The two nominal ChaosNLI panels (`chaosnli_snli` and `chaosnli_mnli`) average one-versus-rest correlations.

## Model identifiers and original panel means

- **Frontier** (5 judges) `gpt-6-astra`, `claude-opus-5-5`, `kimi-k3`, `glm-5.3`, `deepseek-v4.1-flash`.
- **Open-weight** (7 judges) `meta-llama/Llama-3.1-8B-Instruct`, `google/gemma-3-12b-it`, `Qwen/Qwen2.5-7B-Instruct`, `Qwen/Qwen2.5-1.5B-Instruct`, `microsoft/Phi-3.5-mini-instruct`, `mistralai/Mistral-7B-Instruct-v0.3`, `google/gemma-3-27b-it`.

| Pool | Experiment | Panel identifier | Spearman choice minus proper, points | Pearson choice minus proper, points |
|---|---:|---|---:|---:|
| Frontier | 93 | `chaosnli_snli` | +1.321 | +0.684 |
| Frontier | 93 | `chaosnli_mnli` | +4.597 | +2.861 |
| Frontier | 93 | `chaosnli_alphanli` | -0.425 | -0.102 |
| Frontier | 93 | `dices350` | +12.554 | +11.384 |
| Frontier | 93 | `dices990` | +10.164 | +4.769 |
| Frontier | 93 | `mhs_hate` | +6.584 | +3.855 |
| Frontier | 93 | `wiki_toxicity` | +11.299 | +6.026 |
| Frontier | 93 | `popquorn_offensiveness` | +2.285 | +1.426 |
| Frontier | 93 | `md_agreement` | +0.356 | +0.127 |
| Open-weight | 94 | `humicroedit` | +74.154 | +71.991 |
| Open-weight | 94 | `sbic_offensive` | +19.918 | +11.260 |
| Open-weight | 94 | `dynasent_r1` | +6.784 | +4.960 |
| Open-weight | 94 | `dynasent_r2` | -0.581 | +0.207 |
| Open-weight | 98 | `helpsteer2` | +21.802 | +18.688 |
| Open-weight | 98 | `summeval_consistency` | +32.426 | +5.326 |
| Open-weight | 98 | `mtbench_human` | +2.531 | +1.737 |

Experiment 93 reused previously examined panels. The Humicroedit row uses Experiment 94's original edit-level splits. The [source-headline reanalysis](results.md) is separate. An advantage over another selector can occur even when a constant forecast has lower loss than the selected judge.

## Reproduce

Run `python3 audit_pools.py` in this directory. The script checks all 32 source means against Experiment 101 before rounding and verifies roster membership for every panel. It checks the equal-weight means, medians and counts against the recorded subgroups. The original random-effects estimates use different weights.

- [Experiment 93 · part1_cells.csv](../93_calibrator_convergence_fix_and_nominal_association_rerun_nine_sets_start_13Dec2026/results/part1_cells.csv)
- [Experiment 93 · part3_selection.csv](../93_calibrator_convergence_fix_and_nominal_association_rerun_nine_sets_start_13Dec2026/results/part3_selection.csv)
- [Experiment 94 · part1_cells.csv](../94_confirmatory_h4_four_unused_rating_sets_open_weight_judges_snap_start_13Dec2026/results/part1_cells.csv)
- [Experiment 94 · part3_selection.csv](../94_confirmatory_h4_four_unused_rating_sets_open_weight_judges_snap_start_13Dec2026/results/part3_selection.csv)
- [Experiment 98 · primary_results.json](../98_confirmatory_h4_model_output_grading_sets_open_weight_judges_snap_start_14Dec2026/primary_cpu/results_12-17-2026/primary_results.json)
- [Experiment 101 · meta_analysis_16sets.json](../101_lodo_and_random_effects_meta_analysis_sixteen_sets_start_20Dec2026/results/meta_analysis_16sets.json)
