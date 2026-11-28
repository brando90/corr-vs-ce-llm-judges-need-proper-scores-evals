# Experiment 62: Experiment 59 with SNLI inner folds grouped by image (post hoc sensitivity run)

**TLDR:** Experiment 59's path B (select the judge by the three-fold cross-validated recalibrated proper score) built its inner folds by item, although the outer split of ChaosNLI SNLI groups items by image, so an image's items could sit in different inner folds (in 20, 69, 157 and 200 of the 200 splits at 25, 50, 100 and 200 labeled items). Regrouping the inner folds by image (same splits, labeled items and sampled ratings) raises path B's mean regret at 25 labels by 0.0126 (95% interval over splits -0.0002 to +0.0251) and changes it by at most 0.0006 at the other three budgets. By the decision rule fixed before the run (an absolute change below 0.005 at all four budgets and an unchanged sign of path A minus path B) the issue is **material**, because of the 25-label cell alone. The paper's Experiment 59 statements about SNLI do not change: path A (correlation selection, then recalibration) still has lower mean regret than path B at all four budgets, with the interval below zero at 25, 50 and 100 labels and not at 200, as before. Post hoc, one data set, intervals over splits.

**Status:** results of a post hoc sensitivity run of a frozen experiment; it does not replace Experiment 59's frozen results. Protocol and its one dated amendment: [`PROTOCOL.md`](PROTOCOL.md). How to read the numbers: [`HOW_TO_READ_RESULTS.md`](HOW_TO_READ_RESULTS.md). Run: `python experiments/62_*/scripts/run_exp62.py --workers 2` (about thirty seconds, no model calls), `python experiments/62_*/scripts/count_shared_images.py`, tests `python -m pytest experiments/62_*/tests -q` (6 pass).

## What was done

Data: ChaosNLI SNLI, 600 items; items that share an image form one group; the frozen forecasts of five frontier judges (Experiments 44, 46, 57); 200 random splits per budget n in {25, 50, 100, 200}. The pool/test split (by image), the n labeled pool items and their one sampled human rating each are replayed from Experiment 59's random stream, so they are identical to Experiment 59's. Only the inner three-fold assignment of path B changes: the distinct images among the labeled items are put in random order (a separate random stream, `SeedSequence([20261128, 62, 0, n_index, draw])`, so nothing else moves) and dealt round robin into three folds. Every calibration fit, score and selection rule is Experiment 59's.

Integrity check (passed before any other output was read): for all 800 draws the replayed path A, path B (original folds) and path C regrets, the oracle pick and the oracle skill equal Experiment 59's `draws.csv` (identical picks; values identical after the ten-significant-digit rounding that file applies; the first run used a tolerance of 1e-12, failed at 5.0e-11 with identical picks, and the protocol was amended before the rerun, see `PROTOCOL.md`).

## Result (post hoc)

Regret = the calibrated test risk of the judge a path chose minus the calibrated test risk of the best judge on that split, divided by the base-rate risk (Brier score on SNLI; lower is better; 0.01 is one point of skill). "Grouped minus original" is path B's regret with image-grouped inner folds minus path B's regret with Experiment 59's item-level inner folds, on the same split; positive means image-grouped folds make path B choose worse judges. Intervals: 95% percentile intervals from 4,000 resamples of the 200 splits (Experiment 59's weights, seed `SeedSequence([20261128, 62, 99, n_index])`).

| Labeled items n | Splits with an image shared across inner folds (original assignment) | Mean number of the n labeled items whose image has an item in another inner fold | Mean regret of path B, original folds | Mean regret of path B, grouped folds | Mean paired difference, grouped minus original [95% interval] | Share of splits where path B's pick changes |
|---|---|---|---|---|---|---|
| 25 | 20 of 200 | 0.21 | 0.1043 | 0.1169 | +0.0126 [-0.0002, +0.0251] | 0.550 |
| 50 | 69 of 200 | 0.79 | 0.0459 | 0.0465 | +0.0006 [-0.0052, +0.0068] | 0.555 |
| 100 | 157 of 200 | 3.30 | 0.0222 | 0.0225 | +0.0003 [-0.0035, +0.0040] | 0.445 |
| 200 | 200 of 200 | 13.78 | 0.0105 | 0.0100 | -0.0005 [-0.0024, +0.0015] | 0.275 |

| Labeled items n | Mean regret of path A | Mean of path A minus path B, original folds [95% interval] | Mean of path A minus path B, grouped folds [95% interval] |
|---|---|---|---|
| 25 | 0.0689 | -0.0355 [-0.0515, -0.0203] | -0.0480 [-0.0636, -0.0340] |
| 50 | 0.0369 | -0.0090 [-0.0154, -0.0026] | -0.0097 [-0.0165, -0.0033] |
| 100 | 0.0185 | -0.0036 [-0.0071, -0.0003] | -0.0039 [-0.0078, -0.0002] |
| 200 | 0.0095 | -0.0010 [-0.0038, +0.0017] | -0.0005 [-0.0030, +0.0020] |

Reading it: (1) the original-fold A-minus-B values equal Experiment 59's saved means (for example -0.0355 at 25 labels) and their intervals differ from Experiment 59's in the third decimal only because this run draws its own resampling weights. (2) Grouping makes path B choose worse judges at 25 labels (+0.0126, interval touching zero from below at -0.0002) and is within 0.0006 of no change at 50, 100 and 200 labels, where the intervals include zero. (3) Path A minus path B stays negative (correlation selection has the lower regret) at every budget under both assignments; its interval excludes zero at 25, 50 and 100 labels and includes zero at 200 under both, the same pattern as Experiment 59's saved intervals. The 100-label upper end is within 0.0003 of zero in all three computations (-0.0003 original here, -0.0002 grouped here, -0.0002 in Experiment 59), so that cell's interval status is fragile to the resampling seed. (4) The decision rule's verdict is "material" because of the 25-label cell; I report that verdict and not a softer one.

## What changes in the paper

Nothing in the counts (path A has the lower mean regret in 20 of 20 cells; 17 of 20 intervals below zero). The supplement says that SNLI's inner folds were assigned by item in Experiment 59, gives the shared-image counts, and reports this run in one sentence (supplement section on Experiment 59).

## Limits

One data set: MNLI-m, alphaNLI, DICES-350 and DICES-990 have no shared groups, so grouped and item-level inner folds are the same kind of split there and were not rerun. 200 splits per budget; percentile intervals over splits, not item-clustered over the data; no multiplicity correction; post hoc. The share of splits in which path B picks a different judge (0.550, 0.555, 0.445, 0.275 in the table) is **not** a measure of leakage: the grouped assignment is also a different random partition, and any new partition changes some picks. The run tests one source of optimism (shared images across inner folds), not every way a small labeled pool can mislead selection.

## Files

`PROTOCOL.md`, `HOW_TO_READ_RESULTS.md`, `scripts/run_exp62.py`, `scripts/count_shared_images.py`, `tests/test_exp62.py`, `results/draws_exp62.csv`, `results/shared_images.csv`, `results/summary.json`, `results/summary.md`.

**TLDR (again):** [Experiment 62] Image-grouped inner folds raise path B's regret on SNLI at 25 labels by 0.013 (the preset rule calls this material) and leave every sign and interval status of path A versus path B unchanged.
