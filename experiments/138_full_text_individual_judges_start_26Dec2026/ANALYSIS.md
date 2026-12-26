# Fixed-pair analysis plan, 12-26-2026

**Doc link** [Experiment 138 analysis](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/138_full_text_individual_judges_start_26Dec2026/ANALYSIS.md)

**TLDR** The primary comparison asks how much held-out loss changes when we use 100 individual human votes to choose between two frozen judges. We average the paired differences across six fixed pairs sharing the same 400 test items. The [protocol](PROTOCOL.md) states the sampling restrictions and interpretation. The [program](analyze.py) implements this plan.

## Lock before scoring

Use Python 3.11 and NumPy 2.2.6. Run from this directory. The shell variables below point to the input directory, forecast directory and output directory, respectively.

```sh
python3 analyze.py lock --data "$DATA" --pred "$PRED" --out "$OUT"
```

The [input builder](prepare.py) freezes 600 distinct prompt and response pairs from the public HelpSteer2 training split. Earlier studies used this corpus. The [preparation manifest](prep_manifest.json) lists prior exposure exclusions. There is no model training here. [Partition the votes](partition.py) before selection and verify the three hashes against [vote_hashes.json](vote_hashes.json). The lock reads the ordered item manifest and only the validation and calibration vote files. It records the expected test digest from the existing hash record. It never reads test votes or the combined vote export.

Require exactly twelve forecast files named `00.jsonl` through `11.jsonl` in the order of [roster.json](roster.json), with all 600 identifiers exactly once per file. Align by identifier. Each forecast contains five finite probabilities in [0, 1], with sum within 0.02 of one. Replace values below 0.000001 by that floor, then divide by the sum. Retain every prediction regardless of digit mass. Report available token counts and total probability on the five digit tokens as descriptive minima, medians and maxima across all 600 items. Fail on missing, duplicate or foreign items. There is no imputation or judge replacement.

Commit the decision record `lock.json` and the forecast digests before scoring. The scoring command reconstructs the decisions and requires a byte-identical lock before it opens test votes. It checks the test digest and the digest of the three vote files concatenated in split order. The check of Git publication is separate from the program so an offline reviewer can use a frozen copy.

```sh
python3 analyze.py score --data "$DATA" --pred "$PRED" --out "$OUT"
```

Both stages refuse to overwrite different results. The lock contains all input digests, the script digest, validation scores, choices, grid fits and switching predictions. The aggregate `scores.json` records the decision lock digest. No prompts, individual votes or item identifiers appear in either result.

## Votes, pairing and choice

Order the first 100 items as validation, the next 100 as calibration and the remaining 400 as test. A single NumPy `SeedSequence(20261226).spawn(5)` creates five independent pseudorandom streams in the order below. Each uses `default_rng` with PCG64. All pairs and selectors see the same sampled ballots and test items.

1. Draw one uniform index in each validation item's observed vote list, in file order. For the secondary 50-by-two arm, retain the first vote for each of the first 50 items and draw one more vote index uniformly without replacement within item. Different indices can carry equal votes.
2. Draw one uniform vote from each of 100 distinct calibration items. Reuse this sample in every calibrated analysis.
3. Assign validation items to five folds in the primary arm by a permutation of 0 through 99 modulo five.
4. Assign the first 50 validation items similarly in the secondary arm with a separate permutation.
5. Draw 10,000 shared test-item bootstrap resamples.

For every consecutive pair (00 and 01, 02 and 03, through 10 and 11), compare both models exhaustively on the raw forecasts. Each item has equal weight. There are four selection rules.

- Minimize the normalized ranked probability score (RPS). Average squared errors of cumulative predicted probabilities against indicators that a vote is at most each cutoff from 0 through 3. Average over votes within each item. The range is 0 to 1, lower is better.
- Maximize Spearman correlation between predicted expected rating and observed item mean using average ranks for ties.
- Maximize Pearson correlation of the same two quantities.
- Minimize mean squared error between predicted expected rating and observed item mean, in squared rating units.

If either underlying variable has standard deviation below 0.000000000001, treat its correlation as undefined. Prefer a defined score. Choose the first model when both correlations are undefined or objective values tie within absolute tolerance `1e-12`. For each budget the raw constant predicts the empirical distribution of the 100 selection votes, with the same floor and normalization.

## Secondary policies

**Switching.** For each correlation separately and within each pair, select on four validation folds and score the chosen judges on the held-out fifth. Pool all five held-out folds by item. Divide correlation-selected minus RPS-selected loss by the loss of the 100-vote constant on validation, then multiply by 100. If this predicted gain is strictly greater than one point, deploy the full-validation RPS winner. Otherwise deploy the full-validation correlation winner. Freeze this decision before opening the test votes. Compare the prediction to the realized raw test gain above one point and to always predicting no such gain. Report the differences in loss between each fixed selector and the switch. This uses a single validation sample for each budget.

**Independent recalibration.** For each candidate, search all nine cumulative-logit maps used in Experiment 133. At every cutoff apply the logistic function to slope times the forecast log odds plus an intercept. Try identity first, then the remaining pairs in lexicographic order with slopes 0.5, 1, 2 and intercepts −0.5, 0, 0.5. The first exact minimum of average normalized RPS on the 100 calibration votes wins. Difference successive cumulative probabilities to recover class probabilities. Apply the selected judge's map without changing any selection or switching decision. The calibrated comparison uses a constant estimated from all 200 selection and calibration votes, floored after pooling.

## Held-out estimation

Average loss over all observed human votes within each test item, then equally over 400 test items. Report normalized RPS, cross-entropy in natural-log units and total variation distance from the empirical vote histogram (half the sum of absolute probability differences). Lower is better. Total variation describes a sparse empirical histogram. Pass rate is the average forecast probability of a rating at least 3. Report the human fraction passing with equal item weights, predicted minus human rate and its absolute value. For aggregate absolute error average the six absolute pair-level errors.

Every comparison uses the same metric for both methods. For loss differences a positive value favors the second method. Skill points equal 100 times the raw RPS difference divided by the test RPS of the corresponding constant. The four primary comparisons are Spearman, Pearson, mean squared error and the constant, each minus RPS selection in the raw 100-by-one arm. Each contrast is an equal average across the six pairs.

For each bootstrap draw resample 400 test items with replacement, keeping each item's votes and all policies together. Use identical multinomial item counts across all pairs, budgets and policies. Recompute the ratio and absolute errors within each resample. Report pointwise percentile 95% intervals. For primary raw RPS differences take twice the smaller inclusive tail probability at zero, adding one to each tail count and dividing by 10,001, capped at one. Apply Holm to the four tests together. A positive difference with adjusted probability below 0.05 supports RPS selection. A significant negative difference counts against it. Require a positive result against the constant before recommending raw deployment. A nonsignificant result cannot establish equivalence.

Individual pairs, recalibration, switching, alternate budgets and other metrics are descriptive. Inference conditions on these specific checkpoints, the split, observed validation and calibration draws and frozen choices. The intervals capture variation across test items. They do not estimate uncertainty over training runs, new judge pools, validation samples, human populations or other datasets.

## Software checks

```sh
python3 -B -m pytest -q -p no:cacheprovider test_analyze.py
```

[Tests](test_analyze.py) use synthetic fixtures only. They check direct per-vote scoring, ties and undefined correlations, grid transforms, ballot sampling, held-out isolation, lock tampering, shared resampling, aggregation, multiplicity and repeatability.
