# Experiment 110: Complete Lean 4.36.0 Theory Closure for ICML 2027 Section 2

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/110_lean_full_theory_closure_label_noise_invariance_and_monotone_recalibration_start_21Dec2026/README.md>

**TLDR:** **Lean-checked (passed)** and **Numerically checked (passed)**: formalizes all four remaining paper-proof (`[P]`) items in `paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/02_theory.tex` (`Prop. 1` conditional population label-noise scaling, `Remark 2` positive-affine/monotone invariance + unbounded scalar risk + bounded simplex negative-skill witness at $\rho = 1$, `Prop. 3` explicit monotone recalibrators and universal lower bound on `qCal`, and `Prop. 5` `[0, \infty)` domain bridge) in Lean 4.36.0 (`Mathlib v4.36.0`, 18 public declarations, core axioms only, zero unproved stubs).

- **Date:** 12-21-2026
- **Status:** Complete (DONE)
- **Spend:** `$0.00` (local Mac CPU, Lean 4.36.0 + Python 3)

## Files
- `PROTOCOL.md` — target statements and verification gates.
- `lean/TheoryClosure110.lean` — 18 Lean 4.36.0 declarations (`14` theorems + `4` concrete satisfiability witnesses).
- `results/lean_check_report.json` — full `lean_check.py` JSON axiom report (`"outcome": "passed"`).
- `scripts/numerical_check_exp110.py` & `results/numerical_check_report.json` — seeded (`20261221`) numerical and exact `Fraction` checks (`5/5` passed, byte-identical across reruns).
- `tests/test_exp110.py` — automated `pytest` verification (`3/3` passed).
- `results.md` — full theorem-by-theorem verification ledger and commands.
