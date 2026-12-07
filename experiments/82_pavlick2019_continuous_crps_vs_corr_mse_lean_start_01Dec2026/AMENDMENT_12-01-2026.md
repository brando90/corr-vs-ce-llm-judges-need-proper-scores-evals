# Experiment 82 amendment, 12-01-2026 (additive; nothing frozen was changed)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/82_pavlick2019_continuous_crps_vs_corr_mse_lean_start_01Dec2026/AMENDMENT_12-01-2026.md>

**TLDR:** A two-reviewer QA pass found the Lean file, the pytest checks and every README number consistent with `results/exp82_results.json`, and five disclosure gaps around them. This file records them without touching `PROTOCOL.md`, the scripts or the stored results: two arms are post hoc, Design A's "5/5 pass" is mostly by construction, the Pearson-linear arm did not converge, the cited local commit is not in the repository, and the README and reading guide linked to the wrong GitHub owner (the generated summary and its generator script still do).

## 1. Two arms were added after the protocol

`PROTOCOL.md` (commit `def10b5`) lists five head types. `Pearson-linear-aff` (an ordinary-least-squares, training-fold affine recalibration of the `Pearson-linear` scores) and `Constant-Point-Mean` (a feature-free point-mass forecast at the training-fold mean) are not in it, and neither is in the pre-registered Holm family (H1 to H5). Both are post hoc diagnostics. They were disclosed in `HOW_TO_READ_RESULTS.md` and in the summary heading; this file is the amendment those disclosures lacked. They were added to explain why every feature-fitted head loses to the distributional `Constant-Base` (22.70): a point-mass forecast pays a large CRPS dispersion penalty regardless of features (`Constant-Point-Mean` 36.79), and the affine arm (60.56) shows what happens when a noisy fit is rescaled to its training correlation.

## 2. How to read "Design A passes 5 of 5"

All five Design A hypotheses pass at Holm p = 0.0060. Read them as follows.

1. The scalar ties (`Oracle-Emp`, `Oracle-Gauss` and `Point-Mean` share a mean, so MSE, Pearson, Spearman and Kendall tie at exactly 0) hold by construction.
2. H1, H3a, H3b and H4 follow from the Lean-checked properties of CRPS and of Pearson whenever the held-out half-sample is close to the item's rating law. They illustrate the theorems on real continuous ratings and were expected to pass.
3. The one empirical result is H2's size: the mean-and-variance-matched Gaussian loses 1.50 CRPS points to the empirical distribution (11.69 vs 13.19), so these slider ratings are not Gaussian.
4. `Constant-Base` has a Pearson correlation of -0.774 in the Design A table. That sign is by construction: its mean for item i is the leave-one-item-out mean, `(sum - mu_i) / (n - 1)` (`scripts/run_exp82.py:489`), a decreasing affine function of the item's own mean.

## 3. Design B: the Pearson-linear arm did not converge

In the H5 contrast (`Pearson-linear` minus `Dist-CE-bins`, +1.95 [-0.93, +4.80], Holm p = 0.198, null) the `Pearson-linear` optimizer stopped at its 200-iteration cap in all five folds (`nit = 200` in the JSON), with the weight norm shrunk to 0.13 to 0.20 because Pearson is scale invariant. The H5 null is therefore a null for a truncated non-convex fit as well as for Pearson training in principle; it should not be cited as support for training with proper losses. This was stated only in `HOW_TO_READ_RESULTS.md` and is now also noted in the README beside H5.

## 4. Commit reference

The README and `HOW_TO_READ_RESULTS.md` cited pre-registration "at local commit `ed81fd1`". That object is not in the repository (the frozen `PROTOCOL.md`, line 3, and `scripts/run_exp82.py`, line 5, still name it; the two documents now cite `def10b5`). What `main` shows: the protocol commit is `def10b5` (13:29:22), under `AGENTS.md`'s duplicate-number rule (it was Experiment 78 before the renumbering), and the Lean, script, results and README commit is `ab08cd6` (13:31:48). The protocol was committed before the analysis code and results; the repository cannot show when the code was first written or run.

## 5. Wrong GitHub owner

`README.md`, `HOW_TO_READ_RESULTS.md` and `results/summary.md` of this experiment (and of Experiment 84) linked to `github.com/brandomiranda/...`; every other file in the repository uses `github.com/brando90/...`. `README.md` and `HOW_TO_READ_RESULTS.md` of both experiments are corrected in this commit. `results/summary.md` is a generated output (the Experiment 84 README records its SHA-256 and the Experiment 82 README records a byte-identical rerun), so it keeps the old owner in its header, as do `scripts/run_exp82.py` (line 1056) and `scripts/run_exp84.py` (line 402), which write it; a rerun reproduces the typo.

## 6. Not changed

`PROTOCOL.md`, `lean/`, `scripts/`, `tests/`, `data/` and `results/exp82_results.json` and the figures are unchanged.
