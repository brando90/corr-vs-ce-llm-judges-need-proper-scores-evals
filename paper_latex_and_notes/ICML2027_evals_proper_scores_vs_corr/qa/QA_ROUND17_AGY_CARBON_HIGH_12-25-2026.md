# Round 17 Antigravity QA — Sanmi Koyejo Lean 130A & CV-2p Theory/Stats Audit (`Gemini Carbon (High)`)

- **Date:** 2026-12-25
- **Reviewer:** Independent Antigravity `research` subagent (`Gemini Carbon (High)`, conversation `24871631-abea-4380-b378-6a122d4fcf6e`)
- **Verdict:** **GO-AFTER-FIXES** (`0` blockers, `0` proof defects, `0` data leakage, `0` numerical discrepancies, `0` edits to frozen Exp 124; `3` text-only precision fixes + `3` minors, all resolved).

## Verification Highlights
- **Exp 130A (`OrdinalCutpoint130.lean`, 7/7 declarations):** Every definition (`cdf`, `indCdf`, `rpsSingle`, `expectedRPS`, `expScore`, `smean`, `scov`, `svar`, `rhoSq`) and all 7 theorems verified exact on `leanprover/lean4:v4.36.0` / Mathlib `v4.36.0`, `0 sorry`, core axioms `[Classical.choice, Quot.sound, propext]` only; `25,000/25,000` numeric checks (`max_abs_err=2.66e-15`) + exact rational witness `2047/403712 < 3/320 < 1/52 < 7/128` (`1/52 - 2*3/320 = 1/2080 > 0`) verified.
- **Exp 130B (`run_exp130.py` Part B):** Zero validation-to-test leakage (`assert not (set(clusters[vi_all]) & set(clusters[test_idx]))`), exact `_fit_cumlogit_2p_from_z` parity with `E127.fit_cumlogit_2p`, 100% numeric match to `tab:exp130`.
- **Exp 130C (`run_exp130.py` Part C):** Strictly read-only on `experiments/124_*`, exact sample LTV in raw $\mathrm{nRPS}$ (`93.9%` mean / `97.5%` median), expected-histogram ratio-plug-in skill share (`93.4%` mean / `97.4%` median).

## Resolved Findings
- **M1:** Clarified unconstrained per-cutpoint affine CDF maps $\tilde{F}_k \in \mathbb{R}$ (lower bound holds *a fortiori* for simplex-valid maps, so `qMeanW` excess $\ge 1/52$), defined $V_{p,k}, \rho_k$ ($V_{q,k},V_{p,k}>0$) and $\rho_\mu$ inline in `sections/02_theory.tex`, and added `(for $Y\in\{0,\dots,K\}$)` in `tab:lean`.
- **M2:** Removed `"without clamping"` (0/14 cells clamped in Exp 129B) and stated explicitly that `Exp 130C` isolates all non-test-vote (split+selection) variance on fixed $T_r$, whereas `Exp 129B` (`81.0%`) additionally subtracts CR1 between-cluster test heterogeneity.
- **M3 & m2:** Qualified `Exp 130B`'s $K=2$ stratum as the single frontier pool (`FRANK`, `+0.23/+0.19` sp at $n=100/200$, consistent with 130A's single-cutpoint collapse) and specified `"in mean skill"` for `CV3-Pr+2p` vs. `Shrink+2p` on `ordinal_k_ge_3`.
