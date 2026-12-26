# Twelve-judge selection and validation uncertainty, 12-26-2026

**Doc link** [Experiment 140 protocol](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/140_twelve_judge_selection_with_validation_uncertainty_start_26Dec2026/PROTOCOL.md)

**TLDR** Choose among twelve frozen judges using 100 individual helpfulness ratings. Assess whether the selected judge improves over a constant and how often new validation samples change the decision. The only formal tests condition on 2,000 fixed validation draws. A separate stability analysis resamples both validation and test prompts.

## Population and inputs

This prospective extension uses the [Experiment 138 protocol](../138_full_text_individual_judges_start_26Dec2026/PROTOCOL.md), the same forecasts, items and vote lists. Register before seeing the Experiment 138 outcomes. These shared inputs yield one comparison on a previously studied public corpus. Neither the two studies nor their candidate pools constitute independent replications.

Use HelpSteer2 helpfulness, grades 0 through 4. Each item is a single model response to a distinct prompt, with at least two ratings. Use the first 100 prompts for validation and the final 400 for testing. Leave the 100 calibration items unused. There is no model training, parameter fitting, calibration, truncation, performance-based exclusion or substitution. No prompt crosses splits. Previously identified exposures are excluded by the original preparation code. Unknown exposure and pretraining overlap remain possible. Stable rater identities across prompts are unavailable.

Use every frozen raw model forecast. The 12-file roster, item hashes, full-text preparation and identifiers match Experiment 138. Require all 600 rows in each file exactly once. Align to the item manifest. Use the same forecast checks and floor as Experiment 138, clipping probabilities below one millionth and then normalizing. The input file checks cover even the unused calibration forecasts. The analysis never reads calibration votes. It verifies the hashes of vote partitions against the registered file.

## Decisions using validation votes alone

For each draw, use one uniformly sampled recorded ballot from each of the 100 original validation prompts. Give the four selectors exactly the same sample. Search the full set of twelve models exhaustively, ignoring the six pair boundaries used in Experiment 138.

1. Minimize normalized ranked probability score (RPS), the average squared cumulative probability error over the four nonterminal grade cutoffs against an individual vote. Range 0 to 1, lower is better.
2. Maximize Spearman correlation of the forecast mean with the vote. Use average ranks for ties.
3. Maximize Pearson correlation of the forecast mean with the vote.
4. Minimize mean squared error of the forecast mean against the vote, in squared grade units.

Treat a correlation as undefined for an underlying variable with standard deviation below 1e-12. Prefer a defined correlation. Use the lowest roster index when all are undefined or scores are within 1e-12 of best.

Also evaluate a constant forecast equal to the empirical 100-vote marginal with the same floor and normalization. For each selector compare deploying its winner unconditionally with the following fallback. Deploy the constant if and only if the winner's validation RPS is at least the constant's validation RPS. The gate, constant and judge choice all reuse these labels. The selected judge may look unusually good on the same validation prompts, especially after searching twelve candidates. The constant also benefits from in-sample fitting. Only the independent test prompts assess deployment.

## Registered test comparisons

Generate 2,000 validation draws as above, holding all 100 original prompts fixed and present once per draw. Freeze every decision and constant in the lock before opening test votes. Each test item receives equal weight. Within item, average the RPS of the deployed probability vector across every observed human vote. Average the resulting losses over draws, keeping each draw's forecast intact when scoring. This estimates loss averaged over the specified ballot draws for these prompts. No ensemble forecast is evaluated.

Use six primary contrasts on the same test items. The first four subtract the RPS-selected judge's loss from the losses of the Spearman-selected judge, Pearson-selected judge, mean-squared-error-selected judge and constant, respectively. The last two subtract the loss of RPS selection with fallback from the losses of unconditional RPS selection and the constant. Positive favors the subtracted policy. Report raw RPS differences and 100 times each difference divided by the constant's draw-averaged test RPS. This ratio is a percentage of constant risk, recomputed within each resample.

Draw 10,000 paired test-only bootstrap samples of 400 prompts with replacement. Use the same multiplicities for every policy, retaining all votes within a test prompt, and keep the 2,000 validation decisions fixed. Report pointwise percentile 95% intervals. For raw RPS differences count the resampled differences at or below zero and at or above zero. Add one to each count, divide by 10,001, double the smaller tail and cap at one. Adjust all six tests together by Holm's procedure at 0.05. Report a positive finding only for a positive difference with adjusted probability below 0.05. Negative differences satisfying the same test count against the stated direction. Treat differences within 1e-12 of zero as zero to avoid roundoff in ties. A nonsignificant result does not establish equivalence. Claim a gain over the constant only when that specific constant comparison passes.

These intervals and tests concern new test prompts conditional on this particular validation set, ballot draws, model roster and scoring scheme. They do not cover uncertainty from new validation prompts or new rosters. They give no guarantee of performance for an optimal judge or selection rule.

## Descriptive stability

Report the empirical distribution over the 2,000 validation draws on the unchanged test set. Separately produce 10,000 joint replicates. In each replicate resample 100 validation prompts with replacement. Draw one ballot per distinct original prompt and give every duplicate the same ballot. Recompute all four selections, constant and fallback decisions with full multiplicity. For Spearman use ranks of the replicated observations. Pair the resulting policies with the corresponding test bootstrap sample. Recompute all losses and ratios per replicate.

For both distributions report means, medians and central 95% ranges, model selection counts, frequency of constant fallback, pairwise choice agreement before and after fallback, and fractions with lower, equal or higher RPS for the second policy in each contrast. The fractions measure benefit, ties and harm under these draws. A joint replicate may represent fewer than 100 distinct validation prompts. This is a stability check under finite resampling. Its ranges have no confidence-interval interpretation, no adjusted tests and no claim about the value of a population-optimal selection rule.

The remaining comparisons are descriptive, including fallback for each alternative selector, comparison to the same constant, and comparison to RPS with fallback. Other metrics match Experiment 138. Cross-entropy in nats averages individual-vote losses. Total variation distance is half the absolute probability discrepancy summed over grades against the observed vote histogram. Lower is better for both. Pass rate is the probability of grade at least 3. Report the predicted pass rate, forecast minus empirical pass rate and the absolute error of that rate. Take the absolute value after averaging items, within each validation draw, then average over draws.

## Reproduction

Use Python 3.11 and NumPy 2.2.6. Keep Experiment 138's `analyze.py`, `roster.json`, `prep_manifest.json` and `vote_hashes.json` together in its existing sibling directory or in `../exp138/`. Use its input directory and forecast directory unchanged. Use a separate output directory for Experiment 140. Run the commands below from this directory.

```sh
python3 -B -m pytest -q -p no:cacheprovider test_analyze.py
python3 -B analyze.py lock --data "$DATA" --pred "$PRED" --out "$OUT"
```

Commit `$OUT/lock.json` before reading test votes. The file includes input and script digests, four model indices per draw in selector order, flags for replacing each choice with the constant, and the five counts needed to reconstruct each constant. It includes only digests of the underlying validation ballot indices and prompt multiplicities.

```sh
python3 -B analyze.py score --data "$DATA" --pred "$PRED" --out "$OUT"
```

The second command recomputes and compares the entire lock before it opens the test vote partition. Git publication is a separate workflow step so detached copies can replay. The output `$OUT/scores.json` contains the lock digest, the six primary comparisons, conditional estimates and the two descriptive summaries. It records SHA-256 digests of the aggregate loss arrays in little-endian 64-bit floating point, row-major order, using policy and metric order in [analyze.py](analyze.py). Tiny numerical differences across environments may change these digests. There is no per-item output.

Use `SeedSequence(202612260140).spawn(4)` with NumPy's default PCG64 generator. The streams in order determine fixed-draw ballot indices, joint validation counts, joint ballot indices and shared test counts. Each ballot stream samples for every original prompt in manifest order. Zero-weight observations do not affect any calculation. Test and validation counts come from separate uniform multinomial draws. The [tests](test_analyze.py) use synthetic fixtures only, including a check against physically repeating rows, a full-size in-memory run and a lock tampering check.
