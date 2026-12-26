# Round 18 Sanmi Koyejo Theory, Lean 131A & Out-of-Sample/Cluster-CV QA (`Gemini Carbon High`, `12-25-2026`)

**Paper:** *Correlation Cannot Certify an LLM Judge as a Forecaster of Human Ratings: Proper-Score Selection in Miscalibrated Judge Pools*
**Reviewer Lane:** Antigravity `research` subagent (`Gemini Carbon (High)`, Sanmi Koyejo Statistical ML & Decision-Theory Auditor; `e914c67d-b9f0-466e-a334-1dc0d97a0c8f`)
**Initial Verdict:** `GO-AFTER-FIXES` (`0` Blockers, `1` Major, `3` Minors, `3` Nitpicks)
**Post-Fix Verdict:** **`GO`** (100% of Majors, Minors, and Nitpicks resolved and re-verified)

---

## Executive Verification Summary
- **`Exp 131A` Lean 4.36.0 (`SimplexMonotoneSeparation131.lean`) & Numeric Check:** Independently live-checked (`lake env lean --stdin`): all 7 declarations compile with exit code `0`, `0 sorry`, `0` warnings, zero vacuous hypotheses, and core axioms `[propext, Classical.choice, Quot.sound]` only. Simplex-constrained lower bound `77/3952 > 1/52` (`qMeanW`), simplex attainment at $a=(-3/13, 5/19), b=(14/13, 16/19)$, simplex-valid `qCutW` witness `2307/320000 < 3/320`, non-parametric summary-collision bound, finite-$N$ ERM sample complexity, and $\Omega(\sqrt{N})$ infinite-$N$ separation (`29/640` raw, $\ge 799/79040$ / $\ge 970171/79040000$ simplex-recalibrated) all verified; `25,000/25,000` numeric checks pass (`failures=0`, SLSQP QP matches `77/3952` to `9.02e-17`).
- **`Exp 131B` Out-of-`Exp 116` Diagnostic Expansion:** Frozen `Exp 116` model SHA-256 verified untouched; zero parameter refits; empty family intersection between the 4 OOS families (`ChaosNLI`, `CodeSpec`, `DICES`, `HelpSteer3_Preference`) and `Exp 116`'s 6 training families; 100% of available OOS pools included (zero cherry-picking); transparent separation of 1 pre-outcome prospective pool (`Exp 117`) vs. 7 prior-exposed zero-refit archive pools.
- **`Exp 131C` Strictly Cluster-Grouped `Cluster-CV3-Pr+2p`:** Deterministic size-balanced 3-fold cluster assignment asserts zero inner and outer cluster overlap (`len(uniq_cl) >= 7 >= 3` on every pool so fallback never triggers); all numbers match `exp131_summary.json` and `exp131c_cluster_cv2p_per_pool.csv` to 2 decimal places.

---

## Findings & Resolution Ledger

| Severity | Finding | Resolution |
|---|---|---|
| **Major M1** | `results/lean_check_131_report.json` truncated Lean's 80-column wrapped axiom list to `["propext"]` instead of `["Classical.choice", "Quot.sound", "propext"]` and omitted canonical `lean_check.py` fields (`file`, `toolchain_pin`, `command`, `lean_version`, `exit_code`, `output_tail`) | **FIXED:** Regenerated `results/lean_check_131_report.json` using canonical `proof-lean-numeric/scripts/lean_check.py` across all 7 declarations; updated `build_anonymous_supplement.py` to sanitize `project`, `file`, and `command`; added `exit_code == 0` and `"warning:" not in output_tail` checks in `verify_numbers.py`. |
| **Minor m1** | `verify_numbers.py` (`Exp 131` block) used unscoped `source=None` checks, hardcoded rational strings instead of reading `e131_n["exact_rational_witness"]`, and omitted `970171/79040000`, the 7 Lean declaration names, live SHA-256 verification of `exp116_locked_prospective_model.json`, `archive_oos_7`, `orig_12`, and `n=25` `+2.09` checks | **FIXED:** Refactored `verify_numbers.py` `Exp 131` block with file-scoped `source=...` checks, dynamic `e131_n["exact_rational_witness"]` lookups, live SHA-256 check, all 7 Lean declaration checks in `sections/A_appendix.tex`, `archive_oos_7` / `orig_12` / `n=25` checks, and updated `EXPECTED_CHECKS`. |
| **Minor m2** | `B_overnight_appendix.tex:701` conflated the zero-parameter direct OOF rule (`MAE 0.50/0.46` sp, `8/8`) with the frozen 1-feature linear shrinker (`MAE 0.69/0.51` sp); `run_exp131.py` hardcoded `1.0` instead of reading `locked_model["triage_threshold_sp"]` | **FIXED:** Clarified direct zero-parameter OOF rule vs. frozen 1-feature linear shrinker (`MAE 0.69/0.51` sp) in `B_overnight_appendix.tex:701` and read `thresh = float(locked_model["triage_threshold_sp"])` in `run_exp131.py`. |
| **Minor m3** | Unexplained `Exp 117` shift between `tab:exp116` (`+0.75/+0.56` vs `+0.70/+0.53`) and `tab:exp131` (`+0.63/+0.42` vs `+0.72/+0.49`) | **FIXED:** Added explicit 1-clause note in `B_overnight_appendix.tex:701` explaining the unified `80x5` rerun (and nominal Brier + macro-OvR correlation on SNLI/MNLI) vs. `tab:exp116`'s co-registered `1,000x50` comparison. |
| **Nitpick N1** | `B_overnight_appendix.tex:701`: specify `2/15 CIs >0 at n>=100` | **FIXED:** Updated to `2/15 CIs >0 at n>=100`. |
| **Nitpick N2** | Redundant identical `if/else` branch in `run_exp131.py:514-518` | **FIXED:** Collapsed to a single assignment. |
| **Nitpick N3** | Stale docstring line in frozen `Exp 116` script mentioning `Exp 111` (not loaded) | **NOTED:** Left frozen `Exp 116` untouched; confirmed `CodeSpec` is 100% out-of-`Exp 116` training. |
