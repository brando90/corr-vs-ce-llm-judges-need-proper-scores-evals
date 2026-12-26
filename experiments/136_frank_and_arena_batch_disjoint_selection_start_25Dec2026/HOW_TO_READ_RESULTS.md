# Reading the whole-batch sensitivity (12-25-2026)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/136_frank_and_arena_batch_disjoint_selection_start_25Dec2026/HOW_TO_READ_RESULTS.md>

**TLDR:** As of 12-25-2026 the [results](results.md) address one fixed split per analysis. These panels have prior exposure. The three FRANK strata reuse the same 198 articles.

In [results136.json](results136.json), `inventory` describes whether any two batches share an article or prompt, including indirect links through other batches. A single connected component means retaining every row would force all batches onto the same side. Reconstructed batch numbers start at zero. The two HelpSteer panels contribute inventory only.

Each FRANK stratum has 108 validation and 90 test summaries. Arena has 270 validation and 270 test battles. Every selection draw exhaustively searches six frozen judges on FRANK or four on Arena with the same 100 individual validation votes for each method. The first three entries of `methods` give the order of selection counts, ties and fallback counts. Within each selector the count order follows `judges`. Each selected judge is evaluated without recalibration.

- `losses` gives held-out normalized ranked probability score (RPS). Average squared cumulative probability errors over nonterminal thresholds, then individual votes within item, then equally over items and selection draws. Lower is better on [0, 1].
- `skill` gives 100 times the fraction of constant test loss saved by selection. The constant predicts the rating frequencies in the same 100 validation votes. Higher is better and zero matches the constant.
- `gain` gives 100 times the difference in test loss between the correlation-selected judge and the RPS-selected judge, divided by the mean constant loss. Positive favors RPS selection. The [protocol](PROTOCOL.md) defines the two Holm families.

Intervals are paired pointwise 95% percentiles from 10,000 resamples of whole test batches. The allocation and 2,000 validation draws remain fixed. Five test batches on each FRANK stratum make even apparently small tail estimates fragile. This check covers neither variation over splits nor collection of new human judgments.
