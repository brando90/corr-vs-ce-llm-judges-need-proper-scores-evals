# Experiment 63, part 3: post hoc recount of Experiment 46's pairwise results

Data: Experiment 46's frozen `pairwise.csv`, panel `frontier_full|raw` (five frontier judges, five public rating sets, 10 judge pairs per set = 50 comparisons; item-clustered bootstrap p-values from the frozen run, 4,000 draws). A *reversal* is a comparison in which a correlation or agreement metric and the primary proper score (Brier on the NLI sets, normalized RPS on the DICES sets) prefer different judges of the pair; it is *significant* when both Holm-adjusted p-values are below 0.05. Step 1 is the frozen analysis; steps 2 and 3 are post hoc.

**Step 1 (reproduction of the frozen result): PASSED** (largest absolute difference between the recomputed and saved Holm-adjusted p-values 0.0e+00; recomputed counts equal `summary.json`).

| Metric | Point reversals, 50 comparisons | Significant reversals, 50 (frozen Holm over 50) | Point reversals, 30 order-free | Significant reversals, 30 (post hoc Holm over 30) | Both differences significant, 50 (frozen) | ... of which the two orders agree | Both differences significant, 30 (post hoc) | ... of which the two orders agree |
|---|---|---|---|---|---|---|---|---|
| pearson | 6 | 0 | 4 | 0 | 18 | 18 | 11 | 11 |
| spearman | 10 | 2 | 6 | 1 | 15 | 13 | 10 | 9 |
| top1 | 12 | 0 | 7 | 0 | 4 | 4 | 2 | 2 |
| kappa | 12 | 0 | 8 | 0 | 4 | 4 | 3 | 3 |

The 30 order-free comparisons are the 10 judge pairs on chaosnli_alphanli, dices350, dices990; the 20 excluded comparisons are on chaosnli_snli, chaosnli_mnli, whose three nominal classes were coded as ordered (entailment, neutral, contradiction) for the correlations and the RPS in Experiment 46.

Significant reversals among the 30 order-free comparisons (post hoc Holm over 30; the frozen Holm over 50 in the last two columns):

| Metric | Set | Judge A | Judge B | Metric difference A minus B [95% interval] | Proper-score difference A minus B [95% interval] (positive: A worse) | Holm p metric / score, over 30 | Holm p metric / score, frozen over 50 |
|---|---|---|---|---|---|---|---|
| spearman | dices350 | gpt-6-astra | glm-5.3 | +0.093 [+0.035, +0.155] | +0.0104 [+0.0041, +0.0166] | 0.036 / 0.030 | 0.052 / 0.050 |

All of steps 2 and 3 is post hoc: the 30-comparison family was chosen after the results were seen, and a Holm correction over fewer comparisons is less strict than the frozen one.
