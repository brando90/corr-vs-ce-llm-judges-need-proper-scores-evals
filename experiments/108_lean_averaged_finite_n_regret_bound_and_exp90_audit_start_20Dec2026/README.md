# Experiment 108: Complete Lean 4 Formalization of Averaged Finite-$N$ Regret Bound (Closing Exp 95) & Exp 90 Axiom Audit | start 12-20-2026

**TL;DR:** Closes the single remaining unformalized paper-proof step in Exp 95 (`Regret95.lean`) and verifies the axiom footprint in Lean 4.36.0 (Mathlib `v4.36.0`, **zero `sorry`**):
- **Numerical pre-check:** Passed 36/36 test cases ($N \in \{10, 25, 100, 400\}$, $w \in \{0.5, 1, 2\}$, 3 densities; max integral/bound ratio = 1.000000).
- **Lean 4 theorem (`averaged_regret_le` in `lean/Regret108.lean`):** If $0 \le f(x) \le f_{\max}$ and $p_w(x) \le \exp(-(2 N x^2 / w^2))$ on $(0, \infty)$ with $f(x) \cdot x \cdot p_w(x)$ integrable on $(0, \infty)$, then
```math
\int_0^\infty f(x) \, x \, p_w(x) \, dx \le \frac{f_{\max} w^2}{4N}.
```
- **Verified axioms (`results/lake_build_and_axioms.txt`):**
  - `integral_mul_exp_neg_sq_108`: `[propext, Classical.choice, Quot.sound]`
  - `integrableOn_mul_exp_neg_sq_108`: `[propext, Classical.choice, Quot.sound]`
  - `averaged_regret_le`: `[propext, Classical.choice, Quot.sound]`
- **Exp 90 axiom audit:** All 16 Lean theorems in Exp 90 (`experiments/90_.../lean/axioms_output_07Dec2026.txt`) depend exclusively on `[propext, Classical.choice, Quot.sound]` (zero `sorryAx`).

## Reproduce
```bash
python3 experiments/108_lean_averaged_finite_n_regret_bound_and_exp90_audit_start_20Dec2026/scripts/numerical_check.py
cd experiments/108_lean_averaged_finite_n_regret_bound_and_exp90_audit_start_20Dec2026/lean && lake exe cache get && lake build Regret108
```
