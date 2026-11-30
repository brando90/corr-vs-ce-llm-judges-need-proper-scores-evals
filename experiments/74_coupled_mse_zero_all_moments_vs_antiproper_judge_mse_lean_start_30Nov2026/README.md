# Experiment 74 · What zero paired mean squared error identifies, and when judge sampling rewards a point forecast

**As of 11-30-2026.** Finite-law calculations with core Lean 4.36.0 and exact-fraction Python.

1. **A coupled pair.** If the mean squared error (MSE) between $X$ and $Y$ is zero, their values agree on every positive-weight row. Their marginal distributions and all natural-number moments agree. At arbitrarily small positive MSE, two joint laws can have the same human marginal, means, variances, covariance, Pearson correlation and MSE yet different third raw moments of $X$. Lean checks the two laws for every positive **rational** noise scale.
2. **An independently sampled judge.** Given item $I$, draw $\hat Y$ from the judge and $Y$ independently from the human law. Truthful sampling costs twice the mean conditional human variance. This variance is a lower bound for every judge and is positive under disagreement. A point forecast at each conditional mean attains the bound when those means are admissible outputs. On a fixed category scale a mean may fall between labels. For a fair binary human law, every binary forecast ties. A separate three-label example gives a strict improvement over truth, which establishes that independent-draw MSE is improper as a distribution score.
3. **A probability forecast.** Multiclass Brier score and normalized ranked probability score (RPS) each have a unique optimal forecast on every positive-weight item, the conditional human probability vector. Brier excess measures squared errors in category probabilities. Normalized RPS excess averages squared errors in cumulative probabilities. On the single noisy three-label item, Brier risk is $1/2$ for the human law and $2$ for the point forecast. Normalized RPS is $1/4$ and $1/2$, respectively.

## Derivation and evidence

- [Derivation PDF](MSE_Zero_All_Moments_vs_Antiproper_Judge_MSE_11-30-2026.pdf) · [LaTeX source](MSE_Zero_All_Moments_vs_Antiproper_Judge_MSE_11-30-2026.tex) · [Markdown derivation and theorem map](MSE_Zero_All_Moments_vs_Antiproper_Judge_MSE_11-30-2026.md)
- [Lean proof file](lean/MseMomentsAndJudgeAudit.lean) · [Compiler and axiom output](results/lean_compile_output_30Nov2026.txt). All 17 public theorems compile with the pinned toolchain and only standard axioms. The local proofs use integer count tables and a rational family. The RPS proof is in [Experiment 40](../40_g_d_theory_dollar_pareto_crps_start_27Nov2026/theory/GTheory.lean).
- [Exact-fraction Python](scripts/check_mse_moments_and_antiproperness.py) · [Numerical output](results/numerics_output_30Nov2026.txt) · [pytest checks](tests/test_exp74.py) · [pytest output](results/pytest_output_30Nov2026.txt). Seed `2026113074`, six check groups, identical output across two runs.
- [Results](results.md) gives the exact forecast comparisons. [How to read the results](HOW_TO_READ_RESULTS.md) gives the score units, denominators and exclusions. Experiment 74 uses constructed finite laws. [Experiment 69](../69_corr_vs_proper_fit_real_judges_adversarial_laws_lean_start_30Nov2026/README.md) addresses a separate empirical comparison of judge-fitting objectives.

## Reproduce from the repository root

Use Python 3.10 or later with pytest installed, and Elan with the pinned Lean toolchain.

```bash
exp=experiments/74_coupled_mse_zero_all_moments_vs_antiproper_judge_mse_lean_start_30Nov2026
elan run "$(cat "$exp/lean/lean-toolchain")" lean -DwarningAsError=true "$exp/lean/MseMomentsAndJudgeAudit.lean"
python3 "$exp/scripts/check_mse_moments_and_antiproperness.py"
python3 -m pytest -q "$exp/tests"
```
