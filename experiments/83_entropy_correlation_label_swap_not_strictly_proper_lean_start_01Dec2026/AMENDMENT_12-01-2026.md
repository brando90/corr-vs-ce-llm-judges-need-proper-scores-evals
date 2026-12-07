# Experiment 83 amendment, 12-01-2026 (additive; nothing frozen was changed)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/83_entropy_correlation_label_swap_not_strictly_proper_lean_start_01Dec2026/AMENDMENT_12-01-2026.md>

**TLDR:** A two-reviewer QA pass over the pushed state found no error in the Lean files, the numerics or the real-data table, and six wording or counting problems around them. This file corrects them without touching `PROTOCOL.md`, the Lean sources, `scripts/numeric_checks.py`, `scripts/run_exp83_real.py` or any stored result: (1) the exploratory H3 line miscounts pairs, (2) the A7 witness mixes a label swap into its gap, (3) "a forecast and its swap both score 1" holds for the truthful forecast only, (4) the pre-registration wording is stronger than git shows, (5) the bundle hash differs from the file the reviewers loaded, (6) two secondary results were computed but not stated.

## 1. Exploratory H3: recount

The stored line in `results/exp83_real_results.json` (and `results/real_summary.md`, `README.md`) is `{'discordant_pairs': 68, 'ec_exact_ties': 18, 'kendall_tau_EC_vs_negBrier': 0.0273, 'untied_pairs': 140}`. It reads as 18 exact ties, yet 18 + 140 = 158 exceeds the 153 pairs of 18 forecasters. Only 13 pairs have exactly equal entropy correlation (EC); five more pairs of relabeled copies differ by about 1e-16.

`scripts/h3_recount_01Dec2026.py` reads only the committed JSON and counts a pair as tied on a metric when the two values differ by at most 1e-12. Output: `results/h3_recount_01Dec2026_output.txt`; two runs are byte-identical.

| subset | pairs | EC ties | untied | concordant | discordant | Kendall tau-b, EC vs minus panel Brier |
|---|---|---|---|---|---|---|
| all 18 forecasters (6 bases times identity, cyclic, reverse) | 153 | 18 | 135 | 68 | 67 | 0.007 |
| the 6 identity forecasters (5 judges and the 49-rating oracle) | 15 | 0 | 15 | 13 | 2 | 0.733 |
| the 5 judges | 10 | 0 | 10 | 8 | 2 | 0.600 |

Reading: entropy correlation is partly informative about honest judges (tau-b 0.60 among five judges, 0.73 with the oracle) and blind to relabeling by construction. Each cyclic or reverse copy shares its base forecaster's EC and has a much worse panel Brier, so the pooled value over all 18 is near zero because the design includes those copies on purpose. It does not estimate how well EC ranks judges in practice. H3 was exploratory in `PROTOCOL.md`; H1, H2 and every Lean theorem are unchanged.

## 2. A7 witness: the 0.882 gap includes a label swap

The README says a forecast whose entropies are a positive affine function of the human entropies has EC = 1 "yet max|q - p| = 0.882", and `PROTOCOL.md` (A7) says this holds "even without label permutation". `scripts/numeric_checks.py` builds q by bisection with the inverse binary entropy, which always returns q at most 1/2. Every item with p above 1/2 is therefore also label-swapped, and the 0.882 mixes that swap with the non-identification the check is meant to show.

`scripts/a7_same_side_witness_01Dec2026.py` puts q on the same side of 1/2 as p (`q = where(p > 0.5, 1 - q, q)`), over 20 seeds of 50 items each. Output: `results/a7_same_side_witness_01Dec2026_output.txt` (6/6 PASS, byte-identical twice). EC is 1 to within 1e-9 for both constructions, no label is swapped in the same-side version, and its gap max|q - p| is 0.311 to 0.333, against 0.825 to 0.898 for the original construction (0.44 to 0.58 of items have p above 1/2). So non-identification without any permutation holds, with a gap about a third as large as the README says. The 0.882 figure in the README and `numeric_checks_output.txt` stays as printed, and it should be read as "includes label swaps".

## 3. Scope of "a forecast and its swap both score 1"

The Lean theorem `entCorr_truth_eq_swap_eq_one` is about the truthful forecast p and its swap 1 - p, with non-constant human entropies. It does not say that an arbitrary forecast q and its swap 1 - q both score 1. For a non-truthful q they score the same as each other, and that common score need not be 1: with p = (0.5, 0.9, 0.7) and q = (0.5, 0.6, 0.9), EC(p, q) = EC(p, 1 - q) = -0.2574 (checked in the same-side witness script). The index row in `experiments/README.md` and the memo's Appendix F row 83 said "a binary forecast and its swap 1 - q both score 1"; both were corrected in this commit to "the truthful binary forecast p and its swap 1 - p". Likewise `brier_swap_strict` and `logloss_swap_strict` are statements about the swap of the truthful forecast: for a non-truthful forecast, permuting labels can improve Brier or log loss. Strictness for K above 2 is shown on real data (cyclic and reverse relabelings), not in Lean.

## 4. Pre-registration wording

`PROTOCOL.md` and `results.md` say the protocol was written "before any analysis script was written or run". Git shows the protocol commit (`7790e18`, 13:32:43) first and the scripts, results and index row (`df4cf7f`, `f00b071`, `7d5083f`) together at 13:43:06. What the record supports is "protocol committed first (`7790e18`); scripts and results committed afterwards in the same session". Those two files are frozen and unchanged; README line 3 now uses the supported wording.

## 5. Bundle hash

`PROTOCOL.md` and `results/exp83_real_results.json` record the ChaosNLI-SNLI bundle SHA-256 `a6271b7a601cebae16a5e7ca4e084312dafa861b98bb8645390cfd9f15326441`. The file a reviewer loaded from the shared `experiments/39_*/data/processed/study_a_bundle.npz` path has SHA-256 prefix `55935c4d` (the file Experiments 44 and 57 use). Reviewer A reproduced every number in `real_summary.md`, the README and the memo row from that file with zero difference, so the hash recorded here is of a rebuilt copy of the bundle that gives identical numbers. The bundle is not in this checkout; I could not re-run the real-data script on the machine that made this amendment.

## 6. Computed but not stated

1. The pre-registered secondary single-label panel metrics (`H2[*].single` in the JSON) agree with the primary ones: all 24 relabeled-minus-base differences have a lower 95% bound above 0 (smallest lower bound +0.693) and a raw p of at most 0.0005.
2. Among the five honest judges entropy correlation ranks `gpt-6-astra` first and panel Brier ranks `claude-opus-5-5` first (README). Reviewer A's paired bootstrap, not re-run here, puts the EC difference (Astra minus Opus) at -0.039 to +0.090, within noise, against +0.039 [+0.027, +0.051] for panel Brier. So the ordering difference is not a demonstrated reversal.
3. Uma et al. (HCOMP 2020, Sec. 4) present entropy correlation as a soft evaluation metric for whether a model's uncertainty tracks human uncertainty; README now says that instead of "diagnostic".

## 7. Not changed, and open

Unchanged: `PROTOCOL.md`, `results.md`, `lean/`, `scripts/numeric_checks.py`, `scripts/run_exp83_real.py`, `scripts/finite_d_exploratory.py`, `results/exp83_real_results.json`, `results/real_summary.md`, `results/numeric_checks_output.txt` and every other stored output. Open Lean items, not done in this pass (`docs/LEAN_TODO.md` now lists the K-class corollary and points the A7 row at the same-side witness): `entCorr_const_zero` proves `cov = 0`, not a statement about `entCorr`; the instance `p = (1/2, 9/10)` has two items, for which any non-constant pair has |r| = 1; the K-class corollary (`entCorrK p p = 1` and `entCorrK p (permuted p) = 1`) follows from `pearson_self` and `entCorrK_perm` and was only checked numerically; `Axioms.lean` prints 12 of the 19 theorems (all 19 use the standard axioms when checked by reviewer A). The README's finite-d range is corrected to the printed values (+0.0006 to +0.0025 for d = 2, 3, 5, 10).
