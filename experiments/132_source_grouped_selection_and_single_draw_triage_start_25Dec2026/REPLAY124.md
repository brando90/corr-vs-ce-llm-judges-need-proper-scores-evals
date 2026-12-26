# Experiment 124 bootstrap reproducibility, 12-25-2026

**Doc link** [Experiment 124 replay](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/132_source_grouped_selection_and_single_draw_triage_start_25Dec2026/REPLAY124.md)

**TLDR** The archived fixed-split bootstrap is reproducible with comparator offsets 768 for Spearman and 477 for Pearson. These offsets reproduced the bootstrap mean and both interval endpoints exactly in all 14 comparisons with NumPy 2.2.6.

Across all 1,000 possible offsets per comparator, all 14 decisions stayed the same. Eight comparisons met the support rule, two fell short and four were inconclusive because the judges tied on every test item. Each of the ten non-tied comparisons identified a unique offset. The tied comparisons carry no information about the seed.

## Why the offsets matter

The [original script](../124_validation_fitted_skill_and_single_rating_escalation_start_23Dec2026/scripts/run_exp124.py#L498) seeded its fixed-test bootstrap with the pool seed plus 777 plus `hash(comparator) % 1000`. Python can change that last term across processes. The archived run receipt omits it. The offset affects the interval, while the original split, selection, paired test scores and Holm-adjusted cluster-robust tests stay fixed. A positive lower interval endpoint is one requirement for support.

This post hoc replay holds the seven previously analyzed panels and their 6,480 held-out items fixed. The paired difference is the normalized ranked probability score of the correlation-selected judge minus that of the proper-score-selected judge on the same human vote. Both losses range from zero to one. Positive differences favor proper-score selection.

## Reproduce

From the repository root with NumPy 2.2.6 installed, run

```sh
python3 experiments/132_*/replay124.py
```

Append `--quick` to check the two recovered offsets for exact agreement without writing files.

[The script](replay124.py) reads the original registration, per-item differences and summaries. It draws whole test clusters with replacement 1,000 times per offset and reports the 2.5th and 97.5th percentiles of the item-weighted means. For each panel it checks the vectorized resampling against 1,000 sequential draws at offset zero. It searches for a common offset across panels for each comparator using absolute tolerance `1e-14` on the mean and both endpoints. All-zero differences give zero for every offset. The [aggregate output](replay124.json) lists the endpoint ranges and verdict counts. The replay measures sensitivity to the bootstrap seed alone. It leaves validation and judge selection fixed and adds no independent data.
