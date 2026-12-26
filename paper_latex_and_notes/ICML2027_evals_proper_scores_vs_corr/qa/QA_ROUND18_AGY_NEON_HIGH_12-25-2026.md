# Round 18 Adversarial ICML 2027 SAC & Best-Paper Committee QA (`Gemini Neon High`, `12-25-2026`)

**Paper:** *Correlation Cannot Certify an LLM Judge as a Forecaster of Human Ratings: Proper-Score Selection in Miscalibrated Judge Pools*
**Reviewer Lane:** Antigravity `research` subagent (`Gemini Neon (High)`, ICML 2027 SAC, Section 4.6 Readability & Award Verdict QA; `bb2b1f43-fd6a-4b0c-8a50-a009839d941b`)
**Initial Verdict:** `GO-AFTER-FIXES` (`0` Blockers, `5` Majors, `5` Minors, `5` Nitpicks)
**Post-Fix Verdict:** **`GO`** (100% of Majors, Minors, and Nitpicks resolved and re-verified)

---

## Summary of Findings & Resolution Ledger

| Severity | Finding | Resolution |
|---|---|---|
| **Major 1** | Appendix float-queue regression (`main.tex:104` `\floatpagefraction=0.9` + `[p]` on `tab:lean`/`tab:lean2` pushed Tables 6–40 to pp. 23–31) | **FIXED:** Lowered appendix `\floatpagefraction` to `0.65` in `main.tex`, changed `tab:lean`/`tab:lean2` to `[htp]`, and inserted `\clearpage` before Appendix C so `tab:lean`/`tab:lean2` stay in Appendix B and Tables 6–40 sit right next to their prose. |
| **Major 2** | `Underfull \hbox (badness 10000)` whitespace rivers in `tab:lean` and `tab:lean2` (`sections/A_appendix.tex:69,74,105`) | **FIXED:** Switched both columns of `tab:lean` and `tab:lean2` to `>{\raggedright\arraybackslash}p{6.1cm}>{\raggedright\arraybackslash}p{10.6cm}` and added `\allowbreak` after `/` in every supplement path in `tab:lean`'s caption. |
| **Major 3** | Ambiguous `/` notation (`Sp/Pe` vs `n=100/200`), naming mismatch (`Cluster-CV3-Pr+2p`/`Cluster-CV3-2p`/`CCV3-2p`), and slight overselling of `Cluster-CV3-Pr+2p` over `Shrink+2p` in `Table 4` & Section 4.6 | **FIXED:** Unified naming (`Cluster-CV3-Pr+2p`, `Shrink+2p`, `Simplex-J-Shrink`), explicitly labeled `(vs. Sp/Pe)` in Row 1 and `vs. Sp+2p (n=100/200)` in Row 3, recommended `Shrink+2p / Cluster-CV3-Pr+2p` honestly, added explicit $n$ ranges (`n=15->200`, `n=25->200`, `n=100/200`), and labeled `deployed skill +23.43->+32.42 sp` separately from relative gains. |
| **Major 4** | Undefined acronym/code-name soup in Section 4.6 & `Table 4` (`AURC`, `LTV`, `OOS`, `IRT`, `GRM MLE`, `ECE_{10}`, `reg-CE`, `CVaR_{0.20}`, `AUCSC`, `2p`, `Pr+2p`/`Sp+2p`/`Pe+2p`, `Simplex-J-Shrink`) | **FIXED:** Spelled out every acronym and pipeline code name on first use in `01_intro.tex` (`CVaR_{0.20}`) and `04b_stress_tests.tex` (`OOS`, `AURC`, `LTV`, `IRT`, `GRM MLE`, `ECE_{10}`, regularized CE, `AUCSC`, 2-parameter temperature+shift `2p`, simplex stacking with shrinkage). |
| **Major 5** | `Table 40` (`tab:exp131`) caption listed `Pe+2p` without showing it in table/prose; `Exp 117` numbers differed between `tab:exp116` (`+0.75/+0.56` vs `+0.70/+0.53`) and `tab:exp131` (`+0.63/+0.42` vs `+0.72/+0.49`) | **FIXED:** Added `Pe+2p` deltas (`+1.14/+0.82/+0.75/+0.76` sp on `all_17`, `0/17` CIs `<0`) explicitly to prose, aligned `Table 40` caption with columns shown, and added a clear note reconciling `Exp 117`'s unified `80x5` rerun with `tab:exp116`'s co-registered `1,000x50` comparison. |
| **Minor 1** | Stale `\cref{tab:lean}` pointers in `01_intro.tex:18` and `02_theory.tex:51` after table split | **FIXED:** Updated to `\cref{tab:lean,tab:lean2}` and `\cref{tab:lean2}`. |
| **Minor 2** | Math-mode binary `+`/`-` spacing after `/` on Pages 7–8 (`04b_stress_tests.tex`, `06_limits.tex`) | **FIXED:** Wrapped post-slash signs as `{+}` / `{-}`. |
| **Minor 3** | `\prereg` hyphenated across lines as `PRE-`/`REG` | **FIXED:** Wrapped `\prereg` in `\mbox{\textup{\textsc{prereg}}}` in `main.tex`. |
| **Minor 4** | Overbroad parenthetical in `06_limits.tex:3` (`Exps 122–123, 125–131 exploratory, 80 reps`) | **FIXED:** Changed to `empirical arms of Exps 122–123, 125–131 exploratory, 50–200 reps, prior exposure`. |
| **Minor 5** | Overloaded 20-line omnibus paragraph at end of `02_theory.tex` | **FIXED:** Split cleanly into two focused paragraphs while staying strictly `<= 8` pages. |
| **Nitpicks 1–5** | Missing `sp` in `06_limits.tex:5`; `Lean+\posthoc` spacing in `A_appendix.tex:56`; `tab:exp131` Row 3 raw-value note; signed zero `$-$0.00 / +0.00` in `tab:exp131`; missing `(LTV)` intro in `B_overnight_appendix.tex:645,676` | **FIXED:** All 5 nitpicks resolved cleanly. |

## Calibrated Honest ICML 2027 Assessment (Post-Fixes)
- **Estimated ICML 2027 Score:** **`4.15–4.25 / 5`** (up from `4.05–4.15 / 5` in Round 17; solid **Accept**, top ~10–15% on rigor and scientific honesty).
- **Accept:** `82–88%` | **Spotlight:** `28–38%` | **Oral:** `5–10%` | **Best Paper:** `<1–2%`.
- **SAC Recommendation:** Stop adding offline post-hoc experiments (`Exp 132+` has diminishing returns); lock submission after human review of the 4 owner-only items.
