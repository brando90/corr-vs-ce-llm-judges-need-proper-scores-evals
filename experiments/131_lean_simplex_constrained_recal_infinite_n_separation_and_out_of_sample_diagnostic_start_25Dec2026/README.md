# Experiment 131: Simplex-Constrained Per-Cutpoint Recalibration & Infinite-Sample Separation (Lean 4.36.0), Out-of-Sample Diagnostic Expansion, and Cluster-Grouped CV-2p Audit

- **Folder:** `experiments/131_lean_simplex_constrained_recal_infinite_n_separation_and_out_of_sample_diagnostic_start_25Dec2026`
- **Status:** Active (Lean 4.36.0 theory + `$0.00` offline CPU post hoc exploratory audits; zero modifications to frozen `Exp 116` model or frozen `Exp 124`).

## Parts
1. **Exp 131A (`lean/SimplexMonotoneSeparation131.lean`, `scripts/numerical_check_131.py`):**
   - 7 Lean 4.36.0 declarations (`0 sorry`, `0` warnings, standard axioms `[Classical.choice, Quot.sound, propext]` only) + 25,000 randomized numerical & exact-rational (`fractions.Fraction` / SciPy SLSQP) checks (`seed=20261225`):
     1. `pmfFromCdf_simplex_valid_and_cdf_eq`: Monotone `[0,1]` CDFs reconstruct valid probability vectors in $\Delta^K$ with exact CDF recovery.
     2. `k3_simplex_constrained_cutpoint_affine_qMean_ge`: Every simplex-valid per-cutpoint affine CDF map on `qMeanW` has excess $\mathrm{nRPS} \ge 77/3952 > 1/52$ (strictly above unconstrained OLS).
     3. `k3_simplex_constrained_cutpoint_affine_attainment_and_reversal`: Exact simplex attainment of `77/3952` on `qMeanW` vs. simplex-valid `2307/320000 < 3/320` on `qCutW`.
     4. `nonparametric_summary_collision_excess_ge`: General-$K$, general-$M$ non-parametric lower bound for *any* (nonlinear, simplex-constrained, log-linear, cumulative-logit, or isotonic) summary recalibrator $H(s(q))$ on colliding items.
     5. `proper_erm_sample_complexity_eps`: Explicit finite-$N$ sample-complexity threshold for $J$-judge single-rating proper-score ERM.
     6. `oracle_corr_selector_infinite_sample_regret_floor`: Permanent infinite-sample ($N \to \infty$) oracle correlation regret floor (`29/640` raw, $\ge 799/79040$ vs. raw `qCutW`, $\ge 970171/79040000$ vs. simplex-recalibrated `qCutW`).
     7. `asymptotic_regret_ratio_unbounded`: Unbounded $\Omega(\sqrt{N})$ asymptotic separation over single-rating proper-score ERM.
2. **Exp 131B (`scripts/run_exp131.py`):**
   - Zero-refit evaluation of `Exp 116`'s strictly frozen validation-only 5-fold OOF diagnostic (SHA-256 verified) across 8 out-of-`Exp 116` pools spanning 4 unseen dataset families (`HelpSteer3`, `CodeSpec`, `DICES`, `ChaosNLI`), keeping the 1 truly pre-outcome prospective pool (`Exp 117`) strictly separated from the 7 zero-refit out-of-training archive pools (`Exp 57`, `Exp 111`).
3. **Exp 131C (`scripts/run_exp131.py`):**
   - Strictly cluster-grouped 3-fold inner CV 2p proper selection (`Cluster-CV3-Pr+2p`) vs. `Item-CV3-Pr+2p`, `Pr+2p`, `Shrink+2p`, `Sp+2p`, and `Pe+2p` across 17 ordinal/binary pools (15 ordinal $K \ge 3$ pools and 2 binary $K = 2$ pools: `FRANK F6` + `ChaosNLI-alphaNLI F5`) at $n \in \{25, 50, 100, 200\}$.

## Reproduction
```bash
cd lean && lake build
python3 scripts/numerical_check_131.py
python3 scripts/run_exp131.py
pytest tests/test_exp131_guards.py
```
