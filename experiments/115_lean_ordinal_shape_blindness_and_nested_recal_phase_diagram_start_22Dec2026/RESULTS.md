# Exp 115 Results (12-22-2026): Lean 4.36.0 $K \ge 3$ Ordinal Shape-Blindness Proof + Real-Judge Mean-Matched Dispersion Audit & Leak-Free 5-Fold Nested CV Recalibration Phase Diagram

## 1. Part 115A: Lean 4.36.0 Formal Theory Closure (`lean/OrdinalShape115.lean`)
- **Verification:** `6/6` declarations pass `lean_check_115.py` on Lean `4.36.0` + Mathlib `v4.36.0` with **`0 sorry`** and core axioms only (`propext`, `Classical.choice`, `Quot.sound`); `numerical_check_115.py` passes exact rational witnesses and `10,000` random cases (`max_decomp_err = 2.22e-16`, `min_mean_recal_excess = 0.062508 >= 1/16`).
- **Theorems:**
  1. `ordinalRPS_proper_decomp`, `ordinalRPS_strictly_proper`, `cdf_eq_imp_pmf_eq`: exact decomposition $\mathbb{E}_{Y\sim P}[\mathrm{RPS}(Q, e_Y)] = \mathbb{E}[\mathrm{RPS}(P, e_Y)] + \frac{1}{K}\sum_{c=0}^{K-1}(\mathrm{CDF}_Q(c) - \mathrm{CDF}_P(c))^2$ and strict propriety on the $(K+1)$-simplex.
  2. `mean_equiv_corr_and_scalar_recal_blind`: any two $(K+1)$-simplex forecasts with identical item-level expected grade $\mu_Q(i)$ tie identically on Pearson correlation, scalar MSE, and *every* mean-only simplex recalibrator $F(\mu_Q(i))$.
  3. `ordinal_k3_mean_matched_neg_skill_witness`: explicit $M = 2, K = 3$ witness (`P = [[1/2,0,1/2],[2/5,0,3/5]]`, `Q_pt = [[0,1,0],[0,4/5,1/5]]`) where `Q_pt` matches conditional means exactly (`trueCorr = 1`, `0` scalar MSE) yet has `nRPS = 9/20` vs base-rate `99/400` (**`-81.82%` skill**, whereas `P` achieves `+1.01%` skill).
  4. `ordinal_k3_any_mean_recal_lower_bound`: on equal-mean consensus `[0,1,0]` vs polarized `[1/2,0,1/2]`, *every* mean-only recalibrator $F : \mathbb{R} \to \Delta^2$ suffers excess `nRPS >= 1/16 = 0.0625`.

## 2. Part 115B Audit A: Real-Judge Mean-Matched Dispersion Audit ($K \ge 3$, exact `Full-Adj` $\Delta \mu = 0$, Pearson $\Delta \rho \le 2.2 \times 10^{-16}$, MaxEnt tie-break $\Delta \rho_s \le 4.1 \times 10^{-6}$)

| Dataset | $K$ | Full $-$ Sharp Adj (sp) | Judges Full $>$ Adj | Full $-$ MaxEnt (sp) | Judges Full $>$ MaxEnt | High-Disagreement Full $-$ Adj (sp) |
|---|---|---|---|---|---|---|
| `helpsteer2_frontier6` (Exp 112/112b) | 5 | **+25.85** | 6/6 | $-2.93$ | 0/6 | **+23.99** |
| `arena140k_frontier4` (Exp 114, `arena140k_frontier6` key in JSON) | 3 | **+24.93** | 4/4 | **+1.17** | 4/4 | — (1 vote/battle) |
| `codespec_s45_all11` (Exp 111) | 6 | **+5.63** | 11/11 | $-9.51$ | 4/11 | **+4.76** |
| `exp94_humicroedit` (OW-7) | 4 | +2.59 | 7/7 | $-32.75$ | 0/7 | +2.01 |
| `exp94_sbic_offensive` (OW-7) | 3 | +0.67 | 7/7 | $-12.48$ | 0/7 | +0.45 |
| `exp94_dynasent_r1` (OW-7) | 3 | $-0.65$ | 6/7 | $-0.06$ | 4/7 | +1.31 |
| `exp94_dynasent_r2` (OW-7) | 3 | $-0.32$ | 4/7 | $-1.60$ | 1/7 | +0.48 |

- **Takeaway:** Verbalized 2026 frontier simplexes carry **`+24.9` to `+25.9` sp** of genuine distributional spread skill beyond their conditional mean relative to mean-matched sharp collapse (and beat even maximum-entropy uniform-tilt by `+1.17` sp on `4/4` Arena frontier judges), whereas open-weight next-token logprob judges are severely under-dispersed (`-12.48` to `-32.75` sp vs mean-matched maxent on SBIC/Humicroedit).

## 3. Part 115B Audit B: Leak-Free Cluster-Grouped 5-Fold Nested CV Recalibration Phase Diagram (`n = 100`, `60 x 5 = 300` shared deterministic splits)

| Dataset | Raw Sp / Pe (sp) | CV5 1p Tilt Sp / Pe (sp) | In-Sample $-$ CV5 (1p, sp) | CV5 2p Temp+Tilt Sp / Pe (sp) | 2p $-$ 1p Abs Gain (sp) |
|---|---|---|---|---|---|
| `helpsteer2_frontier6` | +7.04 / +4.76 | +0.92 / +0.15 | $-0.01$ | +0.50 / +0.23 | +0.35 |
| `frank_cnndm_frontier6` | +3.94 / +2.86 | **+3.48 / +2.46** | +0.02 | $-0.00$ / +0.12 | $-0.03$ |
| `arena140k_frontier4` | +0.07 / +0.03 | +0.15 / +0.12 | $-0.01$ | $-0.11$ / $-0.11$ | +0.27 |
| `exp94_dynasent_r1` | +7.13 / +4.79 | +3.83 / +3.58 | +0.06 | +2.10 / +1.81 | **+19.21** |
| `exp94_dynasent_r2` | $-0.74$ / $-0.39$ | $-0.11$ / +1.02 | $-0.43$ | +2.00 / +2.66 | **+26.11** |
| `exp94_humicroedit` | +74.73 / +73.67 | +44.90 / +42.67 | $-0.28$ | +1.44 / +1.30 | **+13.91** |
| `exp94_sbic_offensive` | +20.44 / +11.89 | +28.56 / +17.77 | +0.00 | **+14.29 / +9.85** | **+4.60** |

- **Takeaways:**
  1. **Negligible in-sample vs. CV5 selection difference:** `In-Sample minus CV5` lies within `[-0.43, +0.06]` sp across all 7 datasets under strictly cluster-grouped inner folds.
  2. **Recalibration regime boundary (`FRANK` vs `HelpSteer2`):** `1`-parameter shift removes most of the gap on `HelpSteer2` (`+7.04 -> +0.92` sp), whereas `FRANK CNN/DM` retains `+3.48 / +2.46` sp under cluster-grouped 5-fold CV `1p` shift and drops to `-0.00 / +0.12` sp under `2`-parameter temperature+tilt (consistent with 2-parameter recalibration absorbing the residual selection gap).
  3. **Open-weight $K \ge 3$ pools:** `2p` temp+tilt boosts absolute held-out skill by `+4.60` to `+26.11` sp, yet `5-fold CV-nRPS` still beats correlation after `2p` recalibration on `SBIC` (`+14.29 / +9.85` sp) and `DynaSent R1/R2` (`+2.10/+1.81`, `+2.00/+2.66` sp).

## Addendum, 12-23-2026 (rechecked 12-25-2026): exact witness skill value and saved Lean build record

Sections 1 to 3 above are unchanged. This addendum records later additions to Part 115A.

- **New theorem `ordinal_k3_witness_skill_value`** (`lean/OrdinalShape115.lean`). Section 1 quoted `-81.82%` skill for the `K = 3` witness, but the Lean file proved only the strict inequalities (`ordinal_k3_mean_matched_neg_skill_witness`). The new theorem proves the value itself: the comparison forecast is the pooled base rate of the witness, the mean ranked probability score (RPS) risks are exactly `99/400` (base rate) and `9/20` (mean-exact collapsed forecast), and the skill `1 - risk / base-rate risk` is exactly `-9/11` (about `-81.82%`). Status: **Lean-checked**, an instance (2 items, 3 classes, `Real`).
- **Declaration count.** `scripts/lean_check_115.py` now checks **7** declarations (was 6); `results/lean_check_115_report.json` reports 7 of 7 passed, 0 `sorry`, standard axioms only.
- **Numerics.** `scripts/numerical_check_115.py` now asserts the exact fractions `skill_Qpt = -9/11` and `skill_P = 1/99` and that the base rate is the pooled mean; two runs give identical output.
- **Claimed-false case.** `lean/NegControl115.lean` states the wrong value `-4/5` and fails to compile, as it must (`lean/negative_control_output_12-23-2026.txt`, exit 1). `tests/test_exp115_guards.py` adds the matching Python checks (3 tests pass).
- **Build record.** `lean/build_output_12-23-2026.txt` (6,372 jobs, exit 0), `lean/axioms_output_12-23-2026.txt`, the Mathlib pin in `lean/lake-manifest.json`, and the exact commands and scope are in `lean/README.md`.
- **Scope correction in the file header.** `mean_equiv_corr_and_scalar_recal_blind` concerns the Pearson correlation of *expected grades*. The earlier header also named a "noisy single-draw" correlation, which the theorem does not state; the header now says only what is proved.
