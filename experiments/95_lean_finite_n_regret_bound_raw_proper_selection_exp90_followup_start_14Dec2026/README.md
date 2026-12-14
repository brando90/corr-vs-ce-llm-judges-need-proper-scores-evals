# Experiment 95: Lean-checked finite-N regret bound for raw-proper-score selection (follow-up to Exp 90) | start 12-14-2026

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/95_lean_finite_n_regret_bound_raw_proper_selection_exp90_followup_start_14Dec2026/README.md>

**TLDR:** Status: DONE (12-14-2026 00:10 PST). Exp 90 left one statement as "numerically checked, Lean pending": pairwise regret is about f(0) sigma^2 / (4N). That is an asymptotic approximation. This experiment proves, in Lean 4, the two pieces behind a rigorous finite-N counterpart (the final averaging step is a paper proof) (Mathlib, Lean 4.36.0, **zero sorry**; axioms only propext, Classical.choice, Quot.sound). Numerical checks ran first and passed. SNAP CPU, USD 0. Run by Grok Bot for Brando Miranda.

## Statements
Setting: two judges. The raw-proper-score ruler picks the wrong one with probability at most exp(-2 N Delta^2 / w^2). This is Exp 90's Lean-checked Hoeffding bound `wrong_pick_hoeffding`, where Delta is the true score gap and w is the range of the per-item loss gap.

| statement | Lean name | status |
|---|---|---|
| for a > 0 and x >= 0, x exp(-a x^2) <= 1 / sqrt(2 e a) (equality at x = 1 / sqrt(2a) is calculus, not part of the Lean statement) | `mul_exp_neg_sq_le` | Lean-checked |
| for N > 0, w > 0, Delta >= 0 and any number pw <= exp(-2 N Delta^2 / w^2) (pw stands for P(wrong); the link to Exp 90's Hoeffding theorem is by hypothesis), Delta pw <= w / (2 sqrt(e N)) | `pairwise_regret_le` | Lean-checked |
| for b > 0, the integral over (0, inf) of x exp(-b x^2) equals 1 / (2b) | `integral_mul_exp_neg_sq` | Lean-checked |
| if the unsigned gap Delta >= 0 has density at most f_max on [0, inf), then E[Delta P(wrong)] <= f_max w^2 / (4N) | Exp 90's Hoeffding bound plus row 3 at b = 2N/w^2 | paper proof, not Lean-checked; numerically checked |

The last row is the rigorous version of Exp 90's f(0) sigma^2 / (4N) heuristic. The Hoeffding range w^2 replaces the Gaussian variance sigma^2, and the bound holds at every N, not just asymptotically. The worst-case rate over gaps is N^(-1/2) (row 2). Averaged over a bounded gap density it is N^(-1) (row 4).

## Numerical checks (run before Lean): `results/numerical_checks.json`
- Row 1: largest ratio of left side to right side over 200,000 random (a, x) is 1.0, reached at the maximiser.
- Row 2: largest ratio 0.99999992.
- Row 3: quadrature relative error 6e-15.
- Row 4, simulation (w = 2, Delta ~ U[0, 0.5], so f_max = 2; 4,000 runs per N): mean regret 0.0297, 0.0081, 0.0021 and 0.0004 at N = 16, 64, 256 and 1024, against bounds 0.125, 0.031, 0.0078 and 0.0020. The bound holds and has the right 1/N slope.

## Reproduce
The file uses the Exp 90 Lean project (same Mathlib rev): `cd experiments/90_*/lean && lake exe cache get && lake build && lake env lean ../../95_*/lean/Regret95.lean`.

Since sigma^2 <= w^2/4 for a gap in a range of width w, this bound is at least 4 times the Gaussian heuristic f(0) sigma^2 / (4N); it trades tightness for holding at every N. Results QA (Cursor CLI, Gemini via agy): both GO-AFTER-FIXES on README wording (applied); raw reviews in `qa/`.
