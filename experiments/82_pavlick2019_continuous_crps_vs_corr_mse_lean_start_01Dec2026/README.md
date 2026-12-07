# Experiment 82: Continuous Ranked Probability Score (CRPS) vs. Correlation and MSE on Pavlick & Kwiatkowski (2019)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/82_pavlick2019_continuous_crps_vs_corr_mse_lean_start_01Dec2026/README.md>

**TLDR:** Pre-registered continuous CRPS benchmark on `496` Pavlick & Kwiatkowski (2019) Natural Language Inference (NLI) pairs (`490` unique premises; `microsoft/FairPrism` excluded due to email gate): `7` pure Lean `4.36.0` theorems (`CrpsProper.lean`, zero `sorry`, standard axioms only) and `4/4` deterministic `pytest` checks pass; on Design A real distributions, CRPS strictly separates the empirical distribution (`11.69`) from mean-and-variance-matched Gaussian (`13.19`, `+1.50`, Holm `p = 0.0060`) and point mean (`18.74`, `+7.05`, Holm `p = 0.0060`) while `Oracle-Emp`, `Oracle-Gauss`, and `Point-Mean` tie identically on scalar metrics (`r = 0.774`, `rho = 0.735`, `tau_b = 0.531`, `MSE = 671.2`); on Design B `5`-fold premise-disjoint `309`-feature TF-IDF + lexical heads at `396`–`397` single-rating training items, H5 is null (`+1.95 [-0.93, +4.80]`, Holm `p = 0.1979`), point heads pay a point-dispersion penalty (`36.46`–`36.73` vs. `36.79` for feature-free `Constant-Point-Mean`), and `Dist-CE-bins` (`34.78`) loses to distributional `Constant-Base` (`22.70`).

**Date started & completed:** 12-01-2026 (`PROTOCOL.md` was pre-registered as Experiment 78 and renumbered to Experiment 82 under `AGENTS.md`'s duplicate-number rule after `origin/main` commit `e092800` claimed `78`–`81`; the protocol commit on `main` is `def10b5`, made before the analysis code and results (`ab08cd6`); see [AMENDMENT_12-01-2026.md](AMENDMENT_12-01-2026.md); `$0` compute cost, CPU only).
**Data & exclusion:** `496` Natural Language Inference (NLI) premise–hypothesis pairs from Pavlick & Kwiatkowski (TACL 2019, `epavlick/NLI-variation-data`, [`data/preprocessed-data.jsonl`](data/preprocessed-data.jsonl), SHA-256 `ce1724dc0139e26d5e4769025e45fb1d4b6ccd4e5445d96825c34212f765dd13`), across `490` unique normalized premises and `15`–`45` filtered, preprocessed slider ratings per item on `[-50, +50]` (median `40.0`). `microsoft/FairPrism` (Fleisig et al., ACL 2023) is excluded because access is gated behind an email application (`fairprism@microsoft.com`).

## Main Empirical Findings (`N = 496`, 2,000 Premise-Clustered Bootstrap Draws)

1. **Design A (Disjoint rating split — real continuous NLI distributions):** All `5` pre-registered Design A hypotheses (`H1`, `H2`, `H3a`, `H3b`, `H4`) pass step-down Holm–Bonferroni at `p_holm = 0.0060` (read as in the amendment, section 2: the scalar ties hold by construction, `H1`, `H3a`, `H3b` and `H4` illustrate the theorems and were expected to pass, and the empirical result is the size of `H2`):
   - **H1 (`Point-Mean` minus `Oracle-Emp` CRPS):** `+7.05 [+6.46, +7.64]` (`18.74` vs. `11.69`, `p_holm = 0.0060`), while `Oracle-Emp`, `Oracle-Gauss`, and `Point-Mean` **tie identically** (`0.0e+00` difference) on Mean Squared Error (`MSE = 671.2`), Pearson correlation (`r = 0.774`), Spearman rank correlation (`rho = 0.735`), and Kendall rank correlation (`tau_b = 0.531`).
   - **H2 (`Oracle-Gauss` minus `Oracle-Emp` CRPS):** `+1.50 [+1.21, +1.80]` (`13.19` vs. `11.69`, `p_holm = 0.0060`), even though `Oracle-Gauss` matches both the mean and exact population variance of $A_i$. Real human NLI disagreement contains non-Gaussian bimodality and skewness invisible to mean-and-variance summaries.
   - **H3a & H3b (Pearson/MSE anti-properness & collapse):** `Point-Mean` beats truthful single draw `Sampled-1` on Pearson correlation (`0.774` vs. `0.602`, diff `+0.172 [+0.123, +0.222]`, `p_holm = 0.0060`) and MSE (`671.2` vs. `1301.9`, diff `+630.68 [+466.96, +798.38]`, `p_holm = 0.0060`), whereas CRPS strongly prefers `Oracle-Emp` (`11.69`) over both `Point-Mean` (`18.74`) and `Sampled-1` (`23.39`).
   - **H4 (`Constant-Base` minus `Oracle-Emp` CRPS):** `+11.03 [+9.58, +12.47]` (`22.72` vs. `11.69`, `p_holm = 0.0060`; Continuous Ranked Probability Skill Score `CRPSS = +0.4857`).
   - **Disagreement stratification (secondary):** `Point-Mean - Oracle-Emp` nearly doubles from `+4.67 [+4.21, +5.12]` in the Low-Disagreement half (`sd_A <= 23.34`) to `+9.44 [+8.46, +10.39]` in the High-Disagreement half (interaction `+4.76 [+3.67, +5.85]`, raw `p = 0.0010`).

2. **Design B (5-fold premise-disjoint shallow 309-feature TF-IDF + lexical heads, `396`–`397` training items, `1` rating/item — Null & Dispersion/Overfitting Finding):**
   - **H5 (`Pearson-linear` minus `Dist-CE-bins` CRPS):** `+1.95 [-0.93, +4.80]` (`36.73` vs. `34.78`, `p_raw = 0.1979`, `p_holm = 0.1979`) — **not statistically significant (null)**. The `Pearson-linear` optimizer stopped at its 200-iteration cap in all five folds, so this is a null for a truncated non-convex fit (amendment, section 3).
   - **Separating point-dispersion penalty from bag-of-words overfitting:** Every feature-fitted model loses to or ties the distributional `Constant-Base` (`22.70`), but for two distinct reasons: first, any **point-mass forecast** incurs a large CRPS dispersion penalty (even the feature-free fold point-mean baseline `Constant-Point-Mean`, a post hoc arm not in `PROTOCOL.md`, scores CRPS `36.79` at the same MSE `1674.7` as `Constant-Base`, and `MSE-linear` `36.46` / `Pearson-linear` `36.73` perform similarly to `Constant-Point-Mean`, while the post hoc OLS-rescaled `Pearson-linear-aff` (also not in `PROTOCOL.md`) blows up to `60.56` because noisy fold fits with `r_tr = 0.8032–0.8462` drop to `r_test = 0.077` under slopes `426.5–606.5`); second, the 11-bin softmax head `Dist-CE-bins` (`34.78`, `CRPSS = -0.5320`) overfits `309` sparse TF-IDF features on `396`–`397` single-rating items, whereas the 1D regularized calibrators `MSE-cal` (`22.78`, `CRPSS = -0.0036`) and `Pearson-cal` (`22.70`, `+0.0003`) shrink back to the distributional marginal.

![Experiment 82 CRPS Comparison](results/fig_exp82_crps_pavlick.png)

## Pillar 1: Lean 4.36.0 Verification (Pure Lean 4 Over `Rat`, Zero Mathlib, Zero `sorry`)

All `7` theorems in [`lean/CrpsProper.lean`](lean/CrpsProper.lean) compiled cleanly with Lean `v4.36.0` ([`lean/build_output_01Dec2026.txt`](lean/build_output_01Dec2026.txt)) and depend strictly on the standard three axioms `[propext, Classical.choice, Quot.sound]` ([`lean/axioms_output_01Dec2026.txt`](lean/axioms_output_01Dec2026.txt)):

| Theorem (`CrpsProper.*`) | Formal scope & statement |
|---|---|
| `grid_crps_eq_kernel` | Exact equivalence of squared-CDF integral CRPS and kernel/energy CRPS for any finite monotone grid over `Rat` with $\sum q = 1$. |
| `grid_crps_expected_excess` | Exact Bregman excess formula $\mathbb{E}_p[\mathrm{CRPS}(q)] - \mathbb{E}_p[\mathrm{CRPS}(p)] = \sum_{k=0}^{n-1}(z_{k+1}-z_k)(F_q(k)-F_p(k))^2$. |
| `grid_crps_strictly_proper` | Expected CRPS excess is $\ge 0$ and equals $0 \iff q = p$ on any strictly increasing finite grid over `Rat`. |
| `same_mean_crps_strictly_separates` | Distributions sharing identical conditional means tie on mean-only summaries while CRPS strictly separates any $q \neq p$. |
| `crps_single_rating_unbiased` | Over any finite joint scenario law with item marginals `p m`, the expected empirical single-rating average CRPS across $M$ items equals `(1 / M) ∑_m expectedCrps z (p m) (q m)`. |
| `witness_bimodal_vs_point_mass` | Concrete witness on `(-50, 0, 50)`: bimodal `(1/2, 0, 1/2)` vs. point mass `(0, 1, 0)` share mean `0`, expected CRPS `25` vs. `50`. |
| `witness_same_mean_and_var_shape` | Concrete witness on `(-50, -25, 0, 25, 50)`: `(1/8, 0, 3/4, 0, 1/8)` vs. `(0, 1/2, 0, 1/2, 0)` share mean `0` AND variance `625`, excess CRPS `125/16`. |

## Pillar 2: Deterministic Numerical Checks & Reproduction

- [`scripts/run_exp82.py`](scripts/run_exp82.py) ran twice consecutively with byte-identical [`results/exp82_results.json`](results/exp82_results.json) and [`results/summary.md`](results/summary.md) (`309` Design B features matching `PROTOCOL.md`: `300` word 1–2 gram TF-IDF features plus `9` dense columns: premise/hypothesis token lengths, Jaccard overlap, negation mismatch, and `5` task one-hots, with TF-IDF/scaling refitted inside every inner and outer training fold).
- [`tests/test_exp82.py`](tests/test_exp82.py) passes `4/4` tests identically across two `pytest` runs ([`results/pytest_output.txt`](results/pytest_output.txt)): `fractions.Fraction` propriety across `50` random non-uniform grids, both exact rational witnesses, joint-law unbiasedness, plus claimed-false failing cases, numerical CRPS kernel/CDF & Gaussian quadrature + Pearson gradient finite-difference checks, and zero-leakage / Design A CRPS reconstruction from raw data.

```bash
(cd experiments/82_pavlick2019_continuous_crps_vs_corr_mse_lean_start_01Dec2026/lean && \
  lake build && lake env lean Axioms.lean)
python3 -B experiments/82_pavlick2019_continuous_crps_vs_corr_mse_lean_start_01Dec2026/scripts/run_exp82.py
python3 -B experiments/82_pavlick2019_continuous_crps_vs_corr_mse_lean_start_01Dec2026/scripts/make_figure.py
python3 -B -m pytest -v experiments/82_pavlick2019_continuous_crps_vs_corr_mse_lean_start_01Dec2026/tests
```

