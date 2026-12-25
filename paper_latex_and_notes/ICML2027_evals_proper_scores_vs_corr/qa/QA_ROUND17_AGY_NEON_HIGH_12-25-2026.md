# Round 17 Antigravity QA — ICML 2027 SAC & Full-PDF Typography (`Gemini Neon (High)`)

- **Date:** 2026-12-25
- **Reviewer:** Independent Antigravity `research` subagent (`Gemini Neon (High)`, conversation `837055f2-68ba-4b95-8c69-413f4a478a26`)
- **Verdict:** **GO-AFTER-FIXES** (1 typography blocker on Page 16 + 2 major framing/count fixes + 3 minor polish items; once fixed, clean **GO**).

## Findings
- **Blocker 1:** `tab:lean` (`sections/A_appendix.tex:65-96`) overflowed Page 16 vertically by `54.53pt` (`p{6.2cm}p{8.0cm}` wasted ~84 pt of the 486 pt one-column textwidth), touching page number 16. **Fix:** Widen columns to `p{5.5cm}p{11.0cm}` (within 486 pt textwidth) so `tab:lean` fits cleanly on Page 16 with zero vertical or horizontal overflow.
- **Major 1:** `Exp 130C` (`93.4%` sp / `93.9%` nRPS) conditions on both the validation draw and the realized test-item set $T_r$, integrating out only test-vote noise $Y_i \sim H_i$. Thus `93.9%` (exact LTV on raw $\mathrm{nRPS}$) and `93.4%` (ratio-plug-in sp analogue) measure **total split+selection variance vs. vote-only noise** (an upper bound on the CR1-uncaptured share), whereas `Exp 129B`'s `81.0%` subtracts full within-split CR1 variance (which includes test-item composition variance). **Fix:** State this exact relationship in `04b_stress_tests.tex`, `A_appendix.tex`, `B_overnight_appendix.tex`, `RESULTS.md`, and mega-report fragment 20.
- **Major 2:** `04b_stress_tests.tex:42` said `Thirteen \posthoc\ audits` for `118--123, 125--130` (12 experiments, excluding preregistered 124), and `06_limits.tex:5` said `Exps~118--130` (sweeping preregistered 124 into post-hoc). **Fix:** Change to `Twelve` and `Exps~118--123, 125--130`.
- **Minors 1–3:** Add `"unconstrained"` to per-cutpoint affine CDF maps in `02_theory.tex:36` & `tab:lean`; qualify `Exp 130B` $K=2$ stratum as the single binary pool (`FRANK F6`, noting small-$n$ CV variance $-1.00/-0.10$ sp at $n=25/50$, CIs span 0) and note item-level 3-fold inner CV (with strictly cluster-disjoint outer splits).

## Updated Honest ICML 2027 SAC Verdict (post-fixes)
- **Score:** **4.05–4.15 / 5** (up from ~3.7–3.9 / 5 in Round 16B).
- **Probabilities:** Accept **82–88%**, Spotlight **25–35%**, Oral **6–10%**, Best Paper **1–2%**.
- **Audit Summary:** 0 `\resizebox`/`\scalebox` across the entire 30-page PDF, 0 overfull hboxes, 8 pages exact main body, native ICML list spacing, 11-row `Table 1`, 100% numeric match on all `Exp 130A–C` claims.
