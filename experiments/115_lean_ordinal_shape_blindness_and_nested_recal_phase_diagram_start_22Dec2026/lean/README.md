# Exp 115A Lean project: build record (12-23-2026, rechecked 12-25-2026)

**How this tests the main goal.** The theorems show that correlation and every mean-only recalibration are blind to the *shape* of an ordinal forecast, while a strictly proper score (the ranked probability score, RPS) is not. That is the theory half of the argument for using proper scores, not correlation, to choose LLM judges at evaluation time.

## Build and audit

| Item | Value |
|---|---|
| Toolchain | `leanprover/lean4:v4.36.0` (`lean-toolchain`) |
| Mathlib | `fc4f59e577feb1a4956671bc04ac18aaaf8cd842` (`lake-manifest.json`; `lakefile.toml` asks for tag `v4.36.0`) |
| Build command | `lake exe cache get && lake build` (Mathlib is fetched from the cache, never rebuilt) |
| Build output | `build_output_12-23-2026.txt`: "Build completed successfully (6372 jobs).", exit 0 |
| Axiom audit | `lake env lean Axioms115.lean` → `axioms_output_12-23-2026.txt`: 8 declarations (7 theorems plus the helper lemma `sum_mul_indCdf`), each depending only on `propext`, `Classical.choice`, `Quot.sound` |
| `sorry` / `admit` / new `axiom` | 0 |
| Negative control | `lake env lean NegControl115.lean` must fail: it claims the witness skill is `-4/5`; the true value is `-9/11`. Saved in `negative_control_output_12-23-2026.txt` (exit 1) |
| Script report | `../scripts/lean_check_115.py` → `../results/lean_check_115_report.json` (7 declarations, outcome `passed`) |
| Numerics | `../scripts/numerical_check_115.py` (exact fractions plus 10,000 seeded random cases; run twice with identical output) |

Recheck on 12-25-2026 (Linux x86-64, same toolchain and Mathlib revision): the build finished with 6,372 jobs and exit 0, the axiom output was byte-identical to the saved log, and the negative control failed as intended.

## Exact scope of each theorem

All statements are over `Real`, for finite laws: `M` items and `K + 1` ordered classes (`Fin (K + 1)`, so `K` cutpoints). The paper writes `K` for the number of classes, which is this file's `K + 1`.

1. `ordinalRPS_proper_decomp`: for any real vectors `q`, `p` with `sum p = 1`, expected RPS of `q` under `p` equals expected RPS of `p` under `p` plus the mean squared distance between the two cumulative distribution functions. Nonnegativity of `p` is not needed.
2. `ordinalRPS_strictly_proper` (needs `0 < K`) and `cdf_eq_imp_pmf_eq`: `p` minimizes its own expected RPS, with equality exactly when the cumulative distribution functions agree, which forces `q = p` when both sum to 1.
3. `mean_equiv_corr_and_scalar_recal_blind`: if two forecast families have the same expected grade on every item, they tie on (a) the Pearson correlation between the forecast's expected grade and the human expected grade, (b) the mean squared error between those expected grades, and (c) the mean expected RPS of `F(expected grade)` for every map `F`. Readout: **expected grades**. The correlation with a single sampled human rating is not formalized here.
4. `ordinal_k3_mean_matched_neg_skill_witness`: a concrete instance with 2 items and 3 classes (`Fin 3`) in which a forecast that matches every item's expected grade exactly has correlation 1 with the human expected grades and a strictly larger mean expected RPS than the constant pooled base rate.
5. `ordinal_k3_any_mean_recal_lower_bound`: for the equal-mean pair "consensus" `[0,1,0]` and "polarized" `[1/2,0,1/2]`, every map `F` from the mean to a vector has average excess RPS at least `1/16`. `F` need not return a probability vector.
6. `ordinal_k3_witness_skill_value` (added 12-23-2026): in the instance of item 4 the comparison forecast `Bbase` is the pooled base rate, the two mean risks are exactly `99/400` and `9/20`, and the skill `1 - risk / base-rate risk` is exactly `-9/11` (about `-81.82%`). This is the value the paper quotes.

Items 4 to 6 are instances (they show the hypotheses can hold and give the quoted numbers); items 1 to 3 are general statements.
