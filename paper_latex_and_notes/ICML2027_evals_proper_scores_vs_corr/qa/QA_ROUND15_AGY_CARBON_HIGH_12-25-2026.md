# Round 15 Antigravity QA — Lane 2 (`Gemini Carbon High`, Sanmi Koyejo Theory, Preregistration & Decision Audit)

**Date:** 12-25-2026  
**Overall Verdict:** `GO-AFTER-FIXES`

## Verified Strong
- **Exp 127A (`SingleRatingPairRPS127.lean`):** All 7 declarations compile with Lean 4.36.0 (`0 sorry`, `0` warnings, core axioms `[propext, Classical.choice, Quot.sound]` only, no vacuous hypotheses or degenerate holes) + `25,000/25,000` passing numerical checks (`0` violations, max error `2.78e-16`).
- **Exp 124 Preregistration & CR1:** Two-step Git freeze (`b121acb` -> `5ebdcf7`) cryptographically intact (`8/8` file SHA-256s and `7/7` pool fingerprints match byte-for-byte; `run_receipt.json` started after `5ebdcf7`); Cameron–Miller (2015) CR1 variance algebraically exact; all `8/14` SUPPORTED verdicts hold under both active-10 and full-14 Holm.
- **Exp 127B & 128A–B Algorithms:** Exact analytic gradients & monotone CDFs in `run_exp127.py`, exact trapezoidal `AUCSC` & exact random routing in `run_exp128.py` Part A, and per-copy cluster IDs (`f"{c}__rep{m_copy}"`) in Part B.

## Blockers
- **B1.** Three mis-transcribed per-benchmark `Simplex-J-Shrink` `nRPS` cells in `tab:exp128` (`B_overnight_appendix.tex:593-595`) and `Exp 128/RESULTS.md:22-24`: `+5.19/+7.22/+15.58` -> exact `+5.70/+6.75/+15.54` sp; extend `verify_numbers.py` to check `per_pool`.
- **B2.** 2x test-item denominator error in Exp 124: `"12,960 test items"` -> `"6,480 unique held-out test items (12,960 item-comparator rows)"` across all 6 prose locations.

## Major Issues
- **M1.** Exp 127B confounds selector (`Spearman` vs `Proper`) with recalibrator flexibility (`2p` vs `1p`) when claiming `Sp+2p` vs `Pr+1p` `"confirms Prop. 1"`, and flips the CI sign (`3/12 CI<0` for `Pr+1p - Sp+2p` -> `3/12 CI>0` for `Sp+2p - Pr+1p`, with median `-0.02` sp). Reframe accurately as 2p temperature+shift overtaking as-is / 1p-shift on mean skill, illustrating Section 2's deployment separation.
- **M2.** Exp 124 single-vote escalation draws `y_test` and `y_escalation` independently with replacement from empirical `H_i` (`1/R_i` same-vote collision). Qualify transparently without touching frozen `run_exp124.py`.
- **M3.** Exp 124 frozen `holm_adjust` steps down over `m=10` active non-tied cells out of 14. Clarify explicitly and note all `8/14` SUPPORTED cells also pass unconditional 14-cell Holm (`p_Holm <= 0.0047`, HS2 `0.2013`).

## Minor Polish (P1–P7)
- P1: Note `single_rating_emp_risk_unbiased` quantifies `Fin K` directly in `A_appendix.tex:17`.
- P2: Refresh `docs/LEAN_TODO.md:40` audit paragraph.
- P3: Note `hash(comparator)` bootstrap RNG seed in `Exp 124/results.md`.
- P4: Note complete-case `576/594` (FRANK) and `474/480` (HS3) in `B_overnight_appendix.tex:531`.
- P5: Clarify `cal. RMSE` as item-mean RMSE `||E_q[Y] - E_H[Y]||_2 / (K-1)` in `B_overnight_appendix.tex`.
- P6: Add `vs. Sp` to Exp 128B in `04b_stress_tests.tex:45` and fix `run_exp128.py:10` docstring `4 -> 3`.
- P7: Update stale `"Round 14 corrections in progress"` in `experiments/README.md:168-169` and `STATUS.md:1` date.
