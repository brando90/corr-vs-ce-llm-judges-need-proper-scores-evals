# Experiment 83 results (12-01-2026)

**Bottom line.** Entropy correlation (Uma et al. 2020; listed by Plank 2022) is blind to label identity: permuting each item's labels leaves it unchanged (Lean-checked, `entCorrK_perm`; binary main theorem `entCorr_truth_eq_swap_eq_one`, which needs non-constant human entropies), while Brier and log loss strictly worsen (Lean-checked, `brier_swap_strict`, `logloss_swap_strict`). On 600 ChaosNLI-SNLI items the 49-rating oracle and its label-reversed copy both have entropy correlation 0.850, while panel Brier goes from 0.358 to 1.440 (+1.08, 95% CI [+1.04, +1.12]) and top-1 agreement from 0.927 to 0.003. All 24 pre-registered proper-score differences are positive and Holm-significant.

| claim | status | where |
|---|---|---|
| Permutation keeps entropy and entropy correlation (any finite K) | Lean-checked | `lean/EntropyCorr/Basic.lean`: `entropy_comp_perm`, `entCorrK_perm` |
| Binary: truthful and swapped both score 1 if human entropies are non-constant | Lean-checked | `entCorr_truth_eq_swap_eq_one` |
| Constant human entropies: undefined | Lean-checked (zero variance) | `entCorr_const_zero` |
| Brier gap $`(1 - 2p)^{2}`$, strict if some $`p \neq 1/2`$ | Lean-checked | `brier_swap_gap`, `brier_swap_strict` |
| Log-loss gap $`(2p - 1)\log\frac{p}{1 - p} > 0`$ | Lean-checked | `logloss_swap_gap`, `logloss_swap_strict` |
| Affine-entropy forecasts also score 1 | numerically checked (Pearson affine invariance; not separately Lean-checked) | `scripts/numeric_checks.py` A7 |
| With $`d \le 10`$ labels/item, a non-truthful forecast beats truthful in expected EC | numerics only, one synthetic law, exploratory | `results/finite_d_exploratory_output.txt` |
| Real data H1, H2 | pre-registered, PASS | `results/real_summary.md` |

Full tables: [results/real_summary.md](results/real_summary.md). Spend: \$0.
