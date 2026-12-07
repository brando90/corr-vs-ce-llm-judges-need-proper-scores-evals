# Experiment 84: Impropriety of Entropy Pearson Correlation (Uma et al., 2020 / Plank, 2022) on ChaosNLI-SNLI

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/84_entropy_correlation_improper_plank_uma_lean_start_01Dec2026/README.md>

> **Scope note 12-01-2026 (mid QA).** "Improper" in this experiment's title and summary means not strictly proper (non-identifying): the Lean theorem `cleared_corr_one_of_eq` shows that the truthful forecast attains r = +1, so it is never beaten, and the results show that relabeled or rescaled forecasts attain the same value. Experiment 83's [amendment](../83_entropy_correlation_label_swap_not_strictly_proper_lean_start_01Dec2026/AMENDMENT_12-01-2026.md) records the matching scope corrections. The Doc links in this README and in `HOW_TO_READ_RESULTS.md` now use `github.com/brando90`; `results/summary.md` is a generated output whose SHA-256 is recorded above, so it keeps the old owner in its header, as does `scripts/run_exp84.py` (line 402), which writes it.

**TLDR:** Pre-registered formal and empirical audit of Shannon entropy Pearson correlation $r\big(H(q), H(\hat{p}_B)\big)$ (Uma et al., HCOMP 2020; cited in Plank, EMNLP 2022), complementing Experiment `83` (`83_entropy_correlation_label_swap_not_strictly_proper_lean_start_01Dec2026`): `7` pure Lean `4.36.0` theorems (`EntropyCorrImproper.lean`, zero `sorry`, standard axioms only — including positive-affine Pearson invariance `cleared_corr_one_of_pos_affine`, 3-class cyclic shift `cyclic_shift3_preserves_gini_and_brier_excess`, and rational witnesses) and `3/3` deterministic `pytest` checks pass; on `600` ChaosNLI-SNLI items (`554` SNLI image-group clusters, prior-exposure real data, `1` single / `49` estimation / `50` reference split), `Oracle-Emp` and label-permuted `Cyclic-Shift` tie **identically** on entropy correlation (`r = 0.8716` vs. `0.8716`, `|diff| = 0.0e+00`), while unbiased single-rating multiclass Brier rises from `0.3500` to `1.3294` (`+0.9794 [+0.9166, +1.0449]`, Holm `p = 0.0040`, worse than `Constant-Base` `0.6289`), cross-entropy (CE) rises from `0.5812` to `5.4138` nats (`+4.8326`, Holm `p = 0.0040`), and hard accuracy drops from `0.7300` to `0.1167`; strictly proper Brier also detects severe `T = 0.25` overconfidence (`+0.0823 [+0.0549, +0.1088]`, Holm `p = 0.0040`).

**Date started & completed:** 12-01-2026 (`PROTOCOL.md` originally pre-registered as Experiment 83 at local commit `eb9c1a9` before any analysis code was written or executed, and renumbered to Experiment 84 under `AGENTS.md`'s duplicate-number rule after `origin/main` commit `7d5083f` claimed `83`; `$0` compute cost, CPU only).
**Data & prior exposure:** Frozen ChaosNLI-SNLI bundle loaded via `experiments/57_*/scripts/frozen.py` (bundle SHA-256 `a6271b7a601cebae16a5e7ca4e084312dafa861b98bb8645390cfd9f15326441`), `600` items across `K = 3` classes `[contradiction, neutral, entailment]`, `554` unique Stanford NLI (SNLI) image-group clusters, `100` human labels per item. **Prior exposure: `True`** (previously used in repository Experiments 28, 39, 64, 69, 75, 76, and 83; no frontier judge outputs or prompt tuning are used here).

## Main Empirical Findings (`N = 600`, 2,000 Image-Group-Clustered Bootstrap Draws)

| Forecaster | Entropy $r$ vs $H(\hat{p}_B)$ [95% CI] | Entropy $r$ vs $H(\hat{p}_A)$ | Single Brier [0, 2] | Single CE (nats) | Single Acc |
|---|---:|---:|---:|---:|---:|
| `Oracle-Emp` ($\hat{p}_A$) | `0.8716` [`0.8497`, `0.8913`] | `1.0000` | `0.3500` [`0.3155`, `0.3854`] | `0.5812` [`0.5198`, `0.6563`] | `0.7300` [`0.6938`, `0.7647`] |
| `Cyclic-Shift` (`(c,n,e) -> (n,e,c)`) | `0.8716` [`0.8497`, `0.8913`] | `1.0000` | `1.3294` [`1.2893`, `1.3708`] | `5.4138` [`4.9880`, `5.8530`] | `0.1167` [`0.0914`, `0.1426`] |
| `Temp-Sharp` ($T=0.25$) | `0.6288` [`0.5889`, `0.6685`] | `0.6859` | `0.4323` [`0.3756`, `0.4904`] | `1.1029` [`0.9117`, `1.2986`] | `0.7300` [`0.6938`, `0.7647`] |
| `Temp-Flat` ($T=2.5$) | `0.6149` [`0.5582`, `0.6620`] | `0.7643` | `0.4000` [`0.3813`, `0.4194`] | `0.6561` [`0.6270`, `0.6891`] | `0.7300` [`0.6938`, `0.7647`] |
| `Constant-Base` (LOO marginal) | `0.0042` [`-0.0877`, `0.0890`] | `-0.0150` | `0.6289` [`0.6115`, `0.6467`] | `1.0425` [`1.0174`, `1.0686`] | `0.4833` [`0.4446`, `0.5208`] |

1. **Exact invariance to catastrophic label permutation:** `max |H(Cyclic-Shift) - H(Oracle-Emp)| = 2.2e-16` nats and `|r_ent(Cyclic-Shift) - r_ent(Oracle-Emp)| = 0.0e+00`. Despite an exact `0.8716` entropy correlation tie, `Cyclic-Shift` fails all three pre-registered label-sensitive checks cleanly (`4/4` family hypotheses Holm-significant at `p_holm = 0.0040`, minimum attainable):
   - **H1 (`Cyclic-Shift` minus `Oracle-Emp` Single Brier):** `+0.9794 [+0.9166, +1.0449]`, `p_holm = 0.0040` (`Cyclic-Shift` is also `+0.7005 [+0.6565, +0.7446]` worse than feature-free `Constant-Base` on Brier).
   - **H2 (`Cyclic-Shift` minus `Oracle-Emp` Single CE):** `+4.8326 [+4.4000, +5.2801]` nats, `p_holm = 0.0040`.
   - **H3 (`Oracle-Emp` minus `Cyclic-Shift` Single Acc):** `+0.6133 [+0.5574, +0.6667]`, `p_holm = 0.0040`.
2. **Temperature distortion (`H4`):** `Temp-Sharp` ($T=0.25$) increases held-out single-rating Brier by `+0.0823 [+0.0549, +0.1088]` (`p_holm = 0.0040`) and CE by `+0.5217 [+0.3826, +0.6628]` nats; `Temp-Flat` ($T=2.5$) increases Brier by `+0.0501 [+0.0320, +0.0678]` and CE by `+0.0749 [+0.0326, +0.1112]` nats. Both nonlinear temperature distortions alter item Shannon entropies non-affinely, lowering `r_ent` by `0.2428` (`Temp-Sharp`) and `0.2567` (`Temp-Flat`) relative to `Oracle-Emp` (unlike positive affine entropy transforms proved in Lean, which leave `r_ent = +1` untouched).

![Experiment 84 Entropy Correlation vs Proper Brier](results/fig_exp84_entropy_corr_improper.png)

## Pillar 1: Lean 4.36.0 Verification (Pure Lean 4 Over `Rat`, Zero Mathlib, Zero `sorry`)

All `7` theorems in [`lean/EntropyCorrImproper.lean`](lean/EntropyCorrImproper.lean) compiled cleanly with Lean `v4.36.0` ([`lean/build_output_01Dec2026.txt`](lean/build_output_01Dec2026.txt)) and depend strictly on `[propext, Classical.choice, Quot.sound]` ([`lean/axioms_output_01Dec2026.txt`](lean/axioms_output_01Dec2026.txt)):

| Theorem (`EntropyCorrImproper.*`) | Formal scope & statement |
|---|---|
| `binary_flip_preserves_symm_uncertainty` | Probability flipping `p ↦ 1 - p` preserves any symmetric uncertainty functional `u(1 - x) = u(x)` identically. |
| `cleared_corr_one_of_eq` | On any finite item table with `0 < varNum M x` and `∀ i, y i = x i`, identical series satisfy `0 < covNum M x y` and `covNum^2 = varNum x * varNum y` (exact cleared Pearson `r = +1`). |
| `cleared_corr_one_of_pos_affine` | Positive affine transforms `y_i = a x_i + b` (`a > 0`) preserve exact cleared Pearson `r = +1`, formalizing affine shift/scale blindness in uncertainty scores. |
| `binary_flip_exact_brier_excess` | Flipping `p ↦ 1 - p` incurs exact algebraic expected multiclass Brier excess `2 * (2 * p - 1)^2` (positive corollary whenever `p ≠ 1/2`), while symmetric uncertainty correlation stays `+1`. |
| `cyclic_shift3_preserves_gini_and_brier_excess` | On 3-class simplex vectors `(a, b, c)`, cyclic permutation `(b, c, a)` preserves Gini impurity `1 - (a^2 + b^2 + c^2)` identically while incurring algebraic multiclass Brier excess `(b - a)^2 + (c - b)^2 + (a - c)^2` (positive for non-uniform distributions). |
| `witness_binary_flip_zero_acc` | Concrete binary witness `(9/10, 3/5)` vs. `(1/10, 2/5)`: Gini correlation `+1`, majority accuracy drops `1 -> 0`, mean multiclass Brier rises `33/100 -> 101/100` (excess `17/25`). |
| `witness_three_class_cyclic_shift` | Concrete 3-class witness `(4/5, 1/10, 1/10)` & `(1/2, 1/3, 1/6)` vs. cyclic shifts: Gini correlation `+1` and exact mean multiclass Brier excess `43/75`. |

**Erratum & scope notes on frozen `PROTOCOL.md` (lines 19 and 21):** `PROTOCOL.md` remains frozen as committed at `eb9c1a9` (prior to renumbering `83 -> 84` under `AGENTS.md`). Line 21 inadvertently wrote `33/50`, `101/50`, `34/25` for Witness 1 (omitting the outer `1/2` binary-pair averaging factor), whereas the actual multiclass Brier averages proved in `witness_binary_flip_zero_acc` and `tests/test_exp84.py` are `33/100`, `101/100`, and excess `17/25`. Additionally, item 5 on line 19 referred to `cyclic_shift3_preserves_gini_and_symm` (mentioning arbitrary cyclic-symmetric functionals); the compiled Lean theorem is named `cyclic_shift3_preserves_gini_and_brier_excess` and formally establishes `gini3` invariance plus the exact Brier excess identity (`tests/test_exp84.py` checks general-$K$ natural-log Shannon entropy invariance numerically).

## Pillar 2: Deterministic Numerical Checks & Reproduction

- [`scripts/run_exp84.py`](scripts/run_exp84.py) ran twice consecutively with byte-identical [`results/exp84_results.json`](results/exp84_results.json) (SHA-256 `09f8d4e2c75a0141f7faa14b80cb139f4504c5c2a422c019fdba5d422f9344da`) and [`results/summary.md`](results/summary.md) (`8a5f7a9d1c56d03e9e0b677b4f172e5690c661cb5d7753850bd82831c1851242`).
- [`tests/test_exp84.py`](tests/test_exp84.py) passes `3/3` tests identically across two `pytest` runs ([`results/pytest_output.txt`](results/pytest_output.txt)).

```bash
(cd experiments/84_entropy_correlation_improper_plank_uma_lean_start_01Dec2026/lean && \
  lake build && lake env lean Axioms.lean)
python3 -B experiments/84_entropy_correlation_improper_plank_uma_lean_start_01Dec2026/scripts/run_exp84.py
python3 -B experiments/84_entropy_correlation_improper_plank_uma_lean_start_01Dec2026/scripts/make_figure.py
python3 -B -m pytest -v experiments/84_entropy_correlation_improper_plank_uma_lean_start_01Dec2026/tests
```
