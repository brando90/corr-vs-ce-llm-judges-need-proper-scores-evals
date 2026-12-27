# Round 21 QA Lane 1 Audit Report — Antigravity `Gemini Carbon (High)` (`12-27-2026`)

- **Reviewer:** `Gemini Carbon (High)` (Role: `Round 21 Carbon High Theory & Exp 144/145 Audit`, subagent `eb99a77f-608f-4ef1-a7b6-4f528eec2e48`)
- **Pre-Fix Verdict:** `HOLD` (3 Blockers `B1`–`B3`, 4 Majors `M1`–`M4`, 4 Minors `N1`–`N4`)
- **Post-Fix Status (`12-27-2026`):** **100% RESOLVED & RE-VERIFIED**

## Summary of Findings & Exact Resolutions

1. **`B1` (Exp 145A `[L]` Theorem Misstatements & Regime-(ii) Buffer):**
   - *Finding:* `sections/02_theory.tex` and `tab:lean2` omitted `+\delta w` from `abstention_oracle_excess_regret_le`; Theorem 4's `R_const - R_best > τ` branch lacked the `2τ` concentration buffer needed for `p_err ≤ δ`; and `tab:lean2` wrote `(1-\alpha)` instead of `\alpha` (acceptance holdout fraction).
   - *Resolution:* Strengthened `AbstentionGate145.lean` (`abstention_oracle_excess_regret_le`) with the exact `2 * τ` concentration buffer (`≤ 2 * τ + δ * w` and `≤ δ * w`), re-verified `7/7` declarations via canonical `lean_check.py` (`outcome: "passed"`, `0` warnings, core axioms `[Classical.choice, Quot.sound, propext]` only) and `numerical_check_145.py` (`25,000/25,000` passed, `failures: 0`), and aligned `sections/02_theory.tex`, `sections/A_appendix.tex`, `README.md`, and `mega_tech_report` verbatim.
2. **`B2` (Exp 145B `Humicroedit` Headline Grouping & False `$G_{\text{val}}=10$` Prose):**
   - *Finding:* `run_exp145.py` used `E118`'s 3,024 edit IDs on `Humicroedit` instead of `1,031` source headlines (`85.8%` headline overlap), and prose falsely stated `HelpSteer2 ($G_{\text{val}}=10$)` instead of actual `~79.2` prompt clusters.
   - *Resolution:* Replaced `Humicroedit` clusters in `run_exp145.py` with `Exp 132A`'s `1,031` original source headlines (`assert len(np.unique(g_hum)) == 1031`), logged exact `mean_G_val` per panel (`Humicroedit 93.7`, `HelpSteer2 79.2`, `HANNA 46.7`), and updated `sections/C_deployment.tex` & `RESULTS.md`.
3. **`B3` (Exp 145B Plug-In `D_CDF` vs Individual-Vote `nRPS` Denominator Inflation):**
   - *Finding:* `run_exp145.py` omitted human rater self-uncertainty $U_{\text{RPS}}(H)$ on test, inflating skill points `1.15x–3.24x` relative to `Exps 137–144`.
   - *Resolution:* Added exact $U_{\text{RPS}}(H)$ to both `test_loss_jm` and `l_const_t` in `run_exp145.py` (exact individual-vote `nRPS`), bringing all 8 panels into exact alignment with `Exp 137` and `Exp 144` (`HANNA +13.82`, `HelpSteer2 +18.26`, `FRANK +35.83`, `HelpSteer3 +35.73`, `Humicroedit -2.47 -> -1.33 -> -0.00` sp).
4. **`M1`–`M4` & `N1`–`N4`:**
   - *Resolution:* Implemented genuine cluster-grouped 5-fold inner CV in Policy 4 (`60/40 split`), separated the empirical normal-SE Bonferroni heuristic from `AbstentionGate145.lean`'s Hoeffding guarantee, clarified that 63-map eliminates *frontier* saturation (`0.00–0.01`) while `Humicroedit` hits `slope=0.15` (`1.00`), qualified overlapping 50/50 multi-split 95% percentiles honestly, added sanitized `Exp 144` manifest/ratings/forecasts/`REGISTRATION.json` to `build_anonymous_supplement.py`, matched all `0.01` sp rounding, and added `HANNA` MIT license to `\paragraph{Data licenses.}`.
5. **Exp 144 (`HANNA`) Audit Receipt:** Confirmed **100% CLEAN** on MIT license, zero prior exposure, pre-forecast Git freeze (`6494501` / `76c8e7e`, all 5 SHA-256 digests intact, all 1,728 timestamps strictly post-freeze), 1-item/call untruncated elicitation (`288/288` valid across all 6 frontier judges), zero cluster leakage, and exact numerical match to `< 1e-12`.
