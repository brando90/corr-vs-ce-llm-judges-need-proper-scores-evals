# Experiment 110 Results: Complete Lean 4.36.0 Theory Closure for ICML 2027 Section 2

**Doc link:** <https://github.com/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/110_lean_full_theory_closure_label_noise_invariance_and_monotone_recalibration_start_21Dec2026/results.md>

**TLDR:** **Lean-checked (passed)** across all 18 declarations in `lean/TheoryClosure110.lean` (`Lean 4.36.0`, `Mathlib v4.36.0`, `[propext, Classical.choice, Quot.sound]` only, zero unproved stubs) and **Numerically checked (passed)** across `5/5` check groups (`40,200` total sampled cases + exact `Fraction` witnesses, `0` failed, `0` invalid, `0` skipped, byte-identical on rerun). Every mathematical claim in ICML 2027 `sections/02_theory.tex` (`Prop. 1`, `Remark 2`, `Prop. 3`, `Prop. 4`, `Prop. 5`) is now `[L]` machine-checked.

- **Status:** DONE
- **Completed:** 12-21-2026 17:43 CST
- **Harness / Environment:** Antigravity (AGY) on Mac arm64, `Lean (version 4.36.0, arm64-apple-darwin24.6.0, commit 611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9, Release)`, Python 3.11, `$0.00`.

## 1. Lean-Checked Declarations (`lean/TheoryClosure110.lean`)

**Command:**
```bash
cd experiments/110_lean_full_theory_closure_label_noise_invariance_and_monotone_recalibration_start_21Dec2026/lean
lake exe cache get   # downloads prebuilt Mathlib; never rebuild Mathlib from source
lake build
python3 ~/.gemini/config/skills/proof-lean-numeric/scripts/lean_check.py \
  --project . --file TheoryClosure110.lean \
  --decl TheoryClosure110.label_noise_cov_eq \
  --decl TheoryClosure110.label_noise_var_decomp \
  --decl TheoryClosure110.label_noise_corr_scale \
  --decl TheoryClosure110.label_noise_corr_orders_iff \
  --decl TheoryClosure110.label_noise_witness \
  --decl TheoryClosure110.pearson_pos_affine_inv \
  --decl TheoryClosure110.strictMono_order_iff \
  --decl TheoryClosure110.deployed_sq_risk_unbounded \
  --decl TheoryClosure110.simplex_rho_one_neg_skill_witness \
  --decl TheoryClosure110.gAff_strictMono \
  --decl TheoryClosure110.gMono_strictMono \
  --decl TheoryClosure110.toy_mono_recal_aff_zero \
  --decl TheoryClosure110.toy_mono_recal_mono_zero \
  --decl TheoryClosure110.toy_any_recal_cal_ge \
  --decl TheoryClosure110.toy_id_recal_cal_eq \
  --decl TheoryClosure110.toy_best_mono_orders \
  --decl TheoryClosure110.averaged_regret_Ici_le \
  --decl TheoryClosure110.averaged_regret_Ici_witness
```
**Outcome:** `"outcome": "passed"`, `"problems": []`, `"exit_code": 0` (`results/lean_check_report.json`). Every declaration depends exclusively on `[propext, Classical.choice, Quot.sound]`.

| Paper claim (`sections/02_theory.tex`) | Lean declarations (`TheoryClosure110.*`) | What is proved |
| --- | --- | --- |
| Prop. 1 (`\cref{prop:pearson}`) | `label_noise_cov_eq`, `label_noise_var_decomp`, `label_noise_corr_scale`, `label_noise_corr_orders_iff`, `label_noise_witness` | Under a finite two-stage label law with conditional label mean $p_i$ and conditional label variance $v_Y(i)\ge 0$, $\mathrm{Cov}(q,Y)=\mathrm{Cov}(q,p)$, $V_Y = V_p + \bar v_Y > 0$, $\mathrm{Corr}(q,Y)=\sqrt{V_p/V_Y}\cdot\mathrm{Corr}(q,p)$, and strict judge order is preserved. |
| Remark 1 (`\cref{rem:invariance}`) | `pearson_pos_affine_inv`, `strictMono_order_iff`, `deployed_sq_risk_unbounded`, `simplex_rho_one_neg_skill_witness` | Pearson correlation is invariant under $q \mapsto a + \beta q$ ($\beta > 0$); strictly increasing maps preserve all strict pairwise rank orders (leaving tie-free rank correlations unchanged); unconstrained scalar deployed squared risk exceeds any $B \in \mathbb{R}$ at fixed correlation; on $[0,1]^2$, $p=(2/5,3/5)$, $q=(4/5,1)$ has $\rho = 1$ yet Brier risk $2/5 > 1/4$ (skill $-3/5 < 0$). |
| Prop. 2 (`\cref{prop:toy}`) | `gAff_strictMono`, `gMono_strictMono`, `toy_mono_recal_aff_zero`, `toy_mono_recal_mono_zero`, `toy_any_recal_cal_ge`, `toy_id_recal_cal_eq`, `toy_best_mono_orders` | Explicit `StrictMono` maps $g_{\mathrm{Aff}}, g_{\mathrm{Mono}} : \mathbb{Q} \to \mathbb{Q}$ achieve `excess (gAff ∘ qAff) = 0` and `excess (gMono ∘ qMono) = 0`, while **every** rational map $g : \mathbb{Q} \to \mathbb{Q}$ satisfies `excess (g ∘ qCal) >= 1/100` (attained at `id`). |
| Prop. 4 (`\cref{prop:regret}`) | `averaged_regret_Ici_le`, `averaged_regret_Ici_witness` | Extends `averaged_regret_le` from $(0,\infty)$ to $[0,\infty)$ (`Set.Ici 0`) under integrability and exponential-envelope hypotheses, with concrete satisfiability witness at $N=16, w=2, f_{\max}=2$. |

## 2. Numerically Checked Verification (`scripts/numerical_check_exp110.py`)

**Command:**
```bash
python3 experiments/110_lean_full_theory_closure_label_noise_invariance_and_monotone_recalibration_start_21Dec2026/scripts/numerical_check_exp110.py
python3 experiments/110_lean_full_theory_closure_label_noise_invariance_and_monotone_recalibration_start_21Dec2026/scripts/numerical_check_exp110.py --check
python3 -m pytest -q experiments/110_lean_full_theory_closure_label_noise_invariance_and_monotone_recalibration_start_21Dec2026/tests/test_exp110.py
```
**Outcome:** `outcome: "passed"`, `5/5` check groups passed (`10,000` cases each for Prop. 1 covariance, Prop. 1 scaling, Remark 2 affine invariance, Prop. 3 universal `qCal` bound; `200` cases for Prop. 5 quadrature; `0` failed, `0` invalid, `0` skipped), exact `Fraction` witnesses `all_exact_match: true`, `BYTE_IDENTICAL_OK`, `pytest: 3 passed in 0.11s`.

## 3. Scope Boundaries (What This Check Does Not Cover)
- Prop. 1's label-noise scaling is a **conditional population** identity; finite-sample single draws fluctuate around $\sqrt{V_p/V_Y}\cdot\mathrm{Corr}(q, p^*)$.
- Prop. 1 and Prop. 3 are scalar squared-error statements; no ordering theorem is claimed for $K$-category $\nRPS$ under log-linear recalibration.
