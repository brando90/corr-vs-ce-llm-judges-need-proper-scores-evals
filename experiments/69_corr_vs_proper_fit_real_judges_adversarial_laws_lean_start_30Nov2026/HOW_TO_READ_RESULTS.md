# How to read the results of experiment 69

- **Data (part 1):** ChaosNLI SNLI, MNLI-m and alphaNLI, plus DICES-350 and DICES-990 (400 items). Each set is split 50/50 by group into train and test, with no item in both. All numbers in the tables are **held-out test** values. The ratings were used in earlier experiments of this repository (prior exposure).
- **Metrics:**
  - Brier score: squared error of the forecast against the one-hot rating, range 0 to 2.
  - nRPS: ranked probability score divided by K - 1, range 0 to 1.
  - CE: cross-entropy (log score), 0 and up.
  - TVD: total variation distance to the item's empirical rating distribution, 0 to 1.
  - All four: lower is better. Each is the mean over an item's ratings, then over items.
  - Skill: 1 - risk / risk of the train base-rate forecast. Higher is better; 0 means no better than the base rate.
  - Pearson and Spearman correlations of the readout $`\mathbb{E}_{q}[r]`$ with the item's mean human rating are secondary.
- **Differences:** C1 is the test primary risk of the Pearson-trained map minus that of the map trained by the primary proper score. C2 is the same with the Pearson-trained map recalibrated by least squares on its readout and decoded by a mean-matched tilt. Positive means the proper-score-trained map is better. Reference scale: base-rate risks are in `results/real_data_main.md`, e.g. Brier 0.627 on SNLI.
- **Uncertainty:** percentile 95% intervals from 2,000 group-clustered bootstrap draws over test groups. p-values are two-sided bootstrap values with Holm–Bonferroni over 10 tests; the floor is 0.01.
- **How each map was chosen:** a 6-parameter family (five mixture logits and a log temperature, clipped to [-4, 4]) fit on train by Nelder–Mead from 8 fixed starts, at most 3,000 iterations each. Not convex, so there is no optimality guarantee. Judge selection is exhaustive over 5 judges.
- **Part 2:** "match" means the decoded forecast's expected Brier (or RPS) equals the optimum within 1e-12. Counts are out of the laws generated (degenerate laws with constant mean are skipped).
