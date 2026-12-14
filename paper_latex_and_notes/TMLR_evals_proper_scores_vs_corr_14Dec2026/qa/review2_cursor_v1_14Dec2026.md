# Cursor CLI second-round review of v1 (14 Dec 2026). Raw output, local paths removed.

First-round must-fixes are largely landed; remaining issues are soft conclusion wording, an unverifiable Exp 90 write-up gap, and one soft H3 phrase—not fabricated numbers.

1) **First-round must-fixes.** Fixed: title scoped to miscalibrated pools; abstract scopes CONFIRMED + Humicroedit 76–84% / Acc-tie / Exp 96 INCONCLUSIVE; Contribution 1 and status table split pairwise regret `[L]` vs averaged \(f_{\max}\) `[P]`; Prop.~1 population noise `[P]` and toy monotone risk-0 `[P]`; H3 no longer “matters little / as Prop.~1 implies”; Murphy 1973/1988 and Baan et al. 2022 cited; Exp 96 \(n{=}25\) Pearson “2 of 4” in Table~1 and prose; Exp 94 design informed by 92/93 disclosed in intro, results, and limits. **Not fully closed:** Exp 90 README still absent from `exp_readmes.txt` (Prop.~1 Lean names still self-attested). **New soft issue:** conclusion drops the pool caveats that the abstract now carries.

2) **Overclaims / prereg vs post hoc.** Status table and Part D labeling are honest. Residual: conclusion’s “ruler that matches that target … 3 of 4 sets and every dataset family” reads broader than Exp 94’s below-base-rate open-weight pool; “recalibration removes most of the measured gap” sits awkwardly next to SBIC Spearman H3 \(+3.75\) Holm-significant. “Confirmatory” is protocol-OK once the design-informed disclosure is kept (it is).

3) **Spot-check (≥12; no mismatches).** Match `numbers.json` / readmes (rounding only): DICES-990 Astra \(0.76/-0.087\), Opus \(0.81/+0.091\), Kimi \(0.71\), DeepSeek \(0.75\); Wiki DeepSeek \(0.63/-0.450\); Exp 94 \(+74.15/+19.92/+6.78\), \(+4.96\), \(p_{\mathrm{Holm}}=0.008\); pooled \(+32.4/+28.6\), 76%/84%; \(18/28\), \(5\) CIs\(>0\); H3 range \([-0.53,+0.57]\), POPQUORN only \(\pm1\); H2 \(8/9\), \(7/9\), \(+37.6/+41.6\); Part D \(+4.48/+3.71\); Exp 96 \(+31.37\), \(n\ge85\), \(n{=}25\) 4/4 vs Sp., 2/4 vs Pear.; sim regrets / \(0.25513\) / \(384{,}580\). **Mismatches: none.**

4) **Math / Lean / citations.** Body `[L]/[P]` labels match Exp 95; OLS \(\rho^2\) vs signed AP \(\rho\) noted. Cannot re-verify Exp 90 theorem list without its README. Guo/Cronbach/li2025 uses look fair. Hossain 2019 is the correct Humicroedit dataset cite (SemEval-2020 is the shared-task reuse).

5) **Blocking clarity.** External validity (no LLM-output grading; Humicroedit-dominated; mixed elicitation in Exp 96) is disclosed but still the acceptance risk. Primary tables are `\tabinput` stubs in this review folder (cells exist in the tarball).

**MUST-FIX**
1. Re-scope the conclusion CONFIRMED sentence to match the abstract (pool / Humicroedit / Exp 96).
2. Soften “removes most of the gap” or foreground SBIC’s significant residual.
3. Attach Exp 90 README/axiom log to the evidence bundle.

**Verdict: GO-AFTER-FIXES** (evidence hygiene is submission-grade; claim packaging still needs one pass).

[p 9/10] Patch conclusion + H3 “most of the gap” before any submit.  
[p 7/10] Add Exp 90 write-up to the review bundle.  
[p 5/10] Optional: paste key `\tabinput` cells into the paper appendix for offline readers.  
[p 4/10] Feasible mind-changer: prereg H4 on ≥3 LLM-output grading sets without a single dominant judge.

**TLDR-end:** [cevcpaper: TMLR r2] GO-AFTER-FIXES — first-round blockers mostly fixed; soft conclusion/H3 wording and missing Exp 90 README remain.
