# Experiment 62: Experiment 59 with SNLI inner folds grouped by image (post hoc sensitivity run) — protocol

Frozen on 11-28-2026 in the commit that adds this file, before `scripts/run_exp62.py` is run. Authors of the idea: two independent reviews of commit aafdfea (Codex gpt-6.2-astra at ultra effort, finding 4; the replay count below is theirs and is re-counted here by `scripts/count_shared_images.py`). This is a post hoc sensitivity run of a frozen experiment. It is not a pre-registered test, and it does not replace Experiment 59's frozen results.

## Question

Experiment 59 selects one of five frontier judges from a small labeled pool and scores the choice on a held-out half of the data. Its outer split groups ChaosNLI SNLI items by image, so no image appears in both the pool and the test half. Path B (select by the cross-validated recalibrated proper score) uses an *inner* three-fold split of the labeled items, and `run_exp59.py` builds it as `rng.permutation(n) % 3`, by item, ignoring images. Items that share an image can therefore be in different inner folds, so the calibration map of path B can be fitted on an item whose image-mate it is scored on. Does assigning inner folds by image change path B's regret, or the comparison of correlation selection (path A) with path B, on SNLI?

## Data and what is reused

- Data: the frozen bundle that Experiments 44, 46, 57, 59 use (loaded by `57_*/scripts/frozen.py`); dataset `chaosnli_snli` only (600 items; items that share an image form one group).
- Draws: the same 200 draws at the budgets n = 25, 50, 100 and 200. The random stream of Experiment 59 is replayed up to the inner-fold assignment, so the pool/test split, the labeled items and their single sampled ratings are identical to Experiment 59's.
- Not rerun: MNLI-m, alphaNLI, DICES-350 and DICES-990. In those sets the group of an item is the item itself, so a grouped split is the same kind of split as the original one.

## Change (the only one)

- Inner folds: the distinct image groups among the n labeled items are put in random order and dealt round robin into three folds, using a separate generator, `SeedSequence([20261128, 62, 0, n_index, draw])`, so nothing in the replayed stream changes. Every calibration fit, every score and every selection rule is exactly Experiment 59's.

## Integrity check (reported first, must pass before any other output is read)

The replayed path A regret, path C regret, oracle pick, oracle skill and the original-fold path B regret must equal Experiment 59's `results/draws.csv` for all 800 SNLI draws: identical picks, and regrets and oracle skill identical after the same rounding that `frozen.write_csv` applies (ten significant digits, `f"{v:.10g}"`). If this fails, the run is invalid and nothing else is reported.

**Amendment 11-28-2026 (before the successful run; changes only the equality test).** The first run of `run_exp62.py` used the tolerance "absolute differences of at most 1e-12" written above and reported `integrity FAILED, max abs diff 5.00e-11` with all 800 picks identical. The cause is that `draws.csv` stores ten significant digits, so a value near 0.2 is rounded by up to 5e-11, a limit I had not looked up when writing the tolerance. The test is therefore changed to equality after the same ten-digit rounding. No other part of this protocol, no draw and no outcome definition changed, and that first run reported no other output.

## Outcomes (descriptive; all on the 200 draws per budget)

1. Shared-image count (`scripts/count_shared_images.py`): in how many of the 200 draws at each budget does at least one image have items in two or more inner folds under the original assignment (Codex's replay: 20, 69, 157 and 200).
2. Mean regret of path B with the original folds and with the grouped folds, the mean paired difference (grouped minus original) and its 95% percentile interval from 4,000 draw-level bootstrap resamples (Experiment 59's weights, `boot_weights`, seed `SeedSequence([20261128, 62, 99, n_index])`), and the share of draws in which the two assignments pick different judges.
3. The paired difference of path A minus path B (grouped), with the same interval type, next to Experiment 59's value for the original folds.

Regret is Experiment 59's: the calibrated test risk of the chosen judge minus that of the oracle judge, divided by the base-rate risk (a fraction; 0.01 is one point of skill). Lower is better for every regret. A positive "grouped minus original" difference means grouped folds make path B choose worse judges.

## Decision rule (fixed now)

The inner-fold issue is **immaterial for the paper's statements** if at all four budgets the absolute mean paired difference (grouped minus original) for path B is below 0.005 (Experiment 59's margin, half a point of skill) and the sign of the mean difference of path A minus path B is the same as in Experiment 59. Otherwise it is **material**, and the paper's Experiment 59 statements about SNLI must be restated with the grouped result. Either outcome is reported.

## Limits to state with the result

One data set, 200 draws per budget, percentile intervals over splits (not item-clustered over the data), no multiplicity correction, and a post hoc run. It tests one source of leakage (shared images across inner folds), not every way a small labeled pool can be optimistic.
