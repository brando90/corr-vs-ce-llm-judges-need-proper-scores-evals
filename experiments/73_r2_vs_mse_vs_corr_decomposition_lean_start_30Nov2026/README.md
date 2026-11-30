# Experiment 73 · 11-30-2026 · Coefficient of Determination ($R^2$) vs. Unstandardized Mean Squared Error vs. Squared Pearson Correlation ($r^2$)

**As of 11-30-2026.** CPU only, \$0.00. Proves in core Lean 4.36.0 (zero Mathlib, `11` public theorems, zero `sorry`, standard axioms only) and checks numerically in Python (`6/6` check groups passing identically over two runs, `2/2` pytest tests passing) why optimizing unnormalized mean squared error (MSE) on a fixed target of positive variance is strictly equivalent to maximizing predictive $R^2(f, Y) = 1 - \mathrm{MSE}(f, Y)/\operatorname{Var}(Y)$ without standardizing the predictor, whereas maximizing squared Pearson correlation $r^2$ drops both the offset penalty and the scale penalty.

The prepublication draft used number 71. That number was subsequently assigned to the item response theory study on main. The numerical seed remains 2026113071.

## Core identity (Lean-checked)

For finite tables of integer forecast and target values with nonnegative integer weights, positive total mass, $\operatorname{Var}(f) > 0$ and $\operatorname{Var}(Y) > 0$, `r2_vs_corr_sq_identity_general` in [`lean/R2MseCorrAudit.lean`](lean/R2MseCorrAudit.lean) proves the cleared-denominator form of:

$$R^2(f, Y) \;\equiv\; 1 - \frac{\mathrm{MSE}(f, Y)}{\operatorname{Var}(Y)} \;=\; r(f, Y)^2 \;-\; \frac{(\mathbb{E}[f] - \mathbb{E}[Y])^2}{\operatorname{Var}(Y)} \;-\; \frac{(\operatorname{Var}(f) - \operatorname{Cov}(f, Y))^2}{\operatorname{Var}(f)\,\operatorname{Var}(Y)}.$$

The integer identity is divided by $W^4\operatorname{Var}(f)\operatorname{Var}(Y)$, with $W$ the total weight. The separate algebraic lemma `sd_penalty_identity` holds in any field when both scale factors are nonzero. Substituting the two standard deviations and signed Pearson correlation gives the scale penalty $(\operatorname{sd}(f)/\operatorname{sd}(Y) - r(f, Y))^2$.

- $R^2(f, Y) \le r(f, Y)^2$ always (`r2_le_corr_sq_general`).
- Equality $R^2 = r^2$ holds if and only if $f$ is already calibrated by ordinary least squares ($\mathbb{E}[f] = \mathbb{E}[Y]$ and $\operatorname{Cov}(f, Y) = \operatorname{Var}(f)$, i.e. regressing $Y$ on $f$ gives slope $1$ and intercept $0$, `r2_eq_corr_sq_iff_calibrated_general`).
- For losses in any linearly ordered field and fixed target variance $\operatorname{Var}(Y) > 0$, maximizing $R^2$ is strictly equivalent to minimizing unnormalized MSE (`r2_monotone_equivalent_to_mse_le`, `r2_monotone_equivalent_to_mse_lt`).
- Pure scale distortion ($f = 3Y$ on $\{-1, 1\}$ uniform), pure offset distortion ($f = Y + 2$ on $\{-1, 1\}$ uniform), and affine distortion ($f = 2Y + 5$ on $\{0, 2\}$ uniform) all retain $r^2 = 1$ while driving $R^2$ to $-3, -3, -36$ respectively (`r2_negative_at_corr_one_*_witness`).

The numerical check uses exact fractions for the identity, its cleared integer version, the equality criterion, forecast ordering and the witnesses. It also checks both squared terms in `sd_penalty_identity` using signed correlation and floating-point square roots at absolute tolerance $10^{-11}$.

## Reproduce from repository root

```bash
exp=experiments/73_r2_vs_mse_vs_corr_decomposition_lean_start_30Nov2026
elan run leanprover/lean4:v4.36.0 lean "$exp/lean/R2MseCorrAudit.lean"
~/uv_envs/no-gold-ref-judge/bin/python "$exp/scripts/check_r2_mse_corr.py"
~/uv_envs/no-gold-ref-judge/bin/python "$exp/scripts/make_blog_figure.py"
~/uv_envs/no-gold-ref-judge/bin/pytest -q "$exp/tests"
```

Receipts: [Lean output](results/lean_compile_output_30Nov2026.txt) · [Numerics output](results/r2_mse_corr_output_30Nov2026.txt) · [Pytest output](results/pytest_output_30Nov2026.txt) · [HOW_TO_READ_RESULTS.md](HOW_TO_READ_RESULTS.md)
