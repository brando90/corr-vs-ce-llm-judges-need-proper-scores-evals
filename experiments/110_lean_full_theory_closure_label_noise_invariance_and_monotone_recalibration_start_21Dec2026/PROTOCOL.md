# Experiment 110 Protocol: Complete Lean 4.36.0 Theory Closure for ICML 2027 Section 2

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/110_lean_full_theory_closure_label_noise_invariance_and_monotone_recalibration_start_21Dec2026/PROTOCOL.md>

**TLDR:** Formalizes all four remaining paper-proof (`[P]`) items in `paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/02_theory.tex` in Lean 4.36.0 with Mathlib v4.36.0 (core axioms only, zero unproved stubs) plus paired Python numerical checks.

- **Date:** 12-21-2026
- **Scope:** Pure mathematics + numerical verification (`$0.00`, CPU only, no model calls, no human ratings).
- **Target claims in `sections/02_theory.tex`:**
  1. **Prop. 1 (`\cref{prop:pearson}`):** Conditional population label-noise correlation scaling ($\mathrm{Cov}(q,Y)=\mathrm{Cov}(q,p^*)$, $V_Y = V_p + \bar v_Y$, $\mathrm{Corr}(q,Y) = \sqrt{V_p/V_Y}\cdot \mathrm{Corr}(q,p^*)$, and strict order preservation across judges).
  2. **Remark 2 (`\cref{rem:invariance}`):** Positive-affine invariance of Pearson correlation, strict-order invariance under strictly increasing maps, unbounded deployed squared risk at fixed Pearson correlation, and a concrete bounded simplex ($[0,1]^2$) witness with $\rho = 1$ and strictly negative Brier skill ($-3/5$).
  3. **Prop. 3 (`\cref{prop:toy}`):** Explicit strictly increasing maps $g_{\mathrm{Aff}}, g_{\mathrm{Mono}} : \mathbb{Q}\to\mathbb{Q}$ achieving zero excess Brier risk on `qAff` and `qMono`, together with a universal lower bound $\forall g : \mathbb{Q}\to\mathbb{Q},\ \mathrm{excess}(g \circ q_{\mathrm{Cal}}) \ge 1/100$ (attained at $g = \mathrm{id}$).
  4. **Prop. 5 (`\cref{prop:regret}`):** Extension of Experiment 108's `averaged_regret_le` from $(0, \infty)$ (`Ioi 0`) to $[0, \infty)$ (`Ici 0`), plus a named satisfiability witness.
- **Verification gates:**
  1. `lake build` in `lean/` exits `0`.
  2. `lean_check.py` returns `"outcome": "passed"` for every public theorem and witness declaration with axioms restricted to `propext`, `Classical.choice`, and `Quot.sound`.
  3. `scripts/numerical_check_exp110.py` passes all numerical checks (`numeric_check.py`, fixed seed `20261221`, byte-identical across two runs) and `pytest tests/test_exp110.py` exits `0`.
