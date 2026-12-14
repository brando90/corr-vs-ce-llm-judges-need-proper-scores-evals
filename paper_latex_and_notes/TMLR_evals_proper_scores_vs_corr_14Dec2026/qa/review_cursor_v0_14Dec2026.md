# Cursor CLI review of draft v0 (14 Dec 2026). Raw output, local paths removed.

**TASK [cevc: TMLR review]:** Skeptical read-only audit of the draft against `numbers.json` and `exp_readmes.txt`.  
**PREDICTED TIME [cevc: TMLR review]:** Done (~25 min actual).

Draft for Brando (not a submitted review). Strength: the prereg/post-hoc map and Exp 94 caveats are unusually honest.

1) **Overclaims.** Title’s second clause (“Proper Scores Can Select One”) reads as a general recipe; evidence is Exp 94 CONFIRMED on 7 open-weight judges with 18/28 cells skill&lt;0, Humicroedit = 76–84% of pooled gain, accuracy tying C on 3/4 sets, Exp 96 INCONCLUSIVE once a dominant frontier judge is added. Abstract’s bare “verdict CONFIRMED” is protocol-correct but under-scoped without that pool caveat in the same breath. Contribution 1 says a “finite-$N$ regret bound” is Lean-checked; body/Exp 95 correctly mark only the pairwise piece [L] and the $f_{\max}$ average [P]. Conclusion’s “the right ruler” is normative beyond H3 (mixed after recalibration) and Exp 96 (selectors agree). Exp 94 is fairly labeled prereg on unused data, but “confirmatory” soft-sells that Amendment 02’s bar/splits/calibrator/judge were informed by seen Exp 92/93. H1 “cannot certify” is fine as descriptive+theory, not a tested hypothesis.

2) **Numeric errors.** Spot-checked ≥15 prose figures vs `numbers.json` / readmes: DICES-990 GPT/Claude/Kimi/DeepSeek cells; Wiki Toxicity DeepSeek; Humicroedit skill $[-1.99,-0.65]$; Exp 94 $+74.15/+19.92/+6.78$, $p_{\mathrm{Holm}}=0.008$; pooled $+32.4/+28.6$ and 76%/84%; 18/28 &amp; 5/28; Acc/kappa sig sets; H3 Exp 93 $[-0.53,+0.57]$, POPQUORN only for $\pm1$; H2 8/9 point, 7/9 Holm, $+37.6/+41.6$; Part D $+4.48/+3.71$, $p=0.004$; Exp 96 $+31.37$, $n\ge85$, Codex Spearman $0.52$ / $0.86$–$0.91$, pick shares; sim regrets $0.0297\ldots$ vs bounds; calibrator $0.25513$; tokens $384{,}580$. **No mismatches** (only standard rounding, e.g. $0.759\to0.76$).

3) **Theory.** Exp 95 labels match the paper: Hoeffding / `pairwise_regret_le` / integral [L]; $f_{\max}w^2/(4N)$ [P]+[N]; Remark invariance [P]. Status-table note on the averaging step is accurate. **Gap:** Exp 90 README is absent from `exp_readmes.txt`, so Prop.~Pearson / toy [L] names are unverified against a write-up (only self-labels + Exp 95’s Hoeffding cross-ref). No incorrect math spotted in the displayed identities or sim check ($f_{\max}=2$, $w=2$ ⇒ bound $2/N$).

4) **Related work.** Elangovan/Guerdan uses look fair. Missing obviously close work: preference-distribution / proper-score autorater calibration (e.g. “Judging with Confidence…”, 2025) and broader LLM-judge meta-eval suites (e.g. Judge-Bench). Cronbach is ornamental, not wrong.

5) **Structure blockers.** (i) H4 is criterion-matched; TVD is only a partial non-circular check. (ii) External validity: no LLM-output grading tasks; confirmatory mass from a below-base-rate open-weight pool. (iii) Title/abstract can still be read as frontier-general despite Exp 96. Those would stall acceptance more than prose polish.

**MUST-FIX**
1. Retitle / lead abstract so CONFIRMED is scoped to as-is selection in miscalibrated pools; put Acc-tie + Humicroedit dominance + Exp 96 INCONCLUSIVE in the claim sentence.  
2. Fix Contribution 1 Lean wording to match Exp 95 ([L] pairwise vs [P] average).  
3. Cite closest proper-score / distributional-judge work.  
4. Attach or quote Exp 90 README/axiom log for Prop.~1 Lean claims.  
5. Keep (or harden) the “design informed by Exp 92/93” disclosure next to “CONFIRMED.”

**Verdict: GO-AFTER-FIXES** (numbers and prereg hygiene are solid; claim packaging and scope are not yet TMLR-safe).

Checks not done: recompile Lean; open cited PDFs beyond search snippets; recompute tables from raw draws.

[p 9/10] Narrow title + abstract claim sentence before any submission.  
[p 8/10] Align Contribution 1 with Exp 95 [L]/[P] split.  
[p 7/10] Add Exp 90 write-up to the evidence bundle and cite preference-distribution proper-score work.  
[p 6/10] One feasible mind-changer: prereg H4 on ≥3 LLM-output grading sets with a frontier-heavy pool that is not ceilinged by one dominant judge.  
[p 4/10] Optional: demote pooled means to appendix only.

**TLDR-end:** [cevc: TMLR review] GO-AFTER-FIXES — numbers clean; overclaim is scope/Lean contribution/title, not fabricated cells.
