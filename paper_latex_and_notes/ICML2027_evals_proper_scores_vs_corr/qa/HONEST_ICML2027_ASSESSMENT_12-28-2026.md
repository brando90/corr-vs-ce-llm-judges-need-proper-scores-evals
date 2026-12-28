# Honest ICML 2027 Readiness & Award Assessment (`12-28-2026`, Post-Round 22)

**Paper:** *"Correlation Cannot Certify an LLM Judge as a Forecaster of Human Ratings: Proper-Score Selection in Miscalibrated Judge Pools"*
**Artifacts audited:** Blinded review edition (`review.pdf`, 40p, strict 8.0p main body, Impact + AI Disclosure on p. 9), internal edition (`main.pdf`, 43p, `764/764` `verify_numbers.py`, `0` errors/overfull/undefined), synced anonymous + review supplement archives (`0` leaks), `mega_tech_report.pdf` (36 fragments, deterministic `PASS`), and `Exps 90–146`.

## Executive Verdict (Brutally Honest)
- **Is it ready to submit to ICML 2027 Main Track?** **YES — Conditional GO (Borderline-to-Solid Accept, `~3.6–3.9 / 5.0`, estimated Accept probability `~62%–70%`)**, *provided* Brando signs off on the blinded `review.pdf` edition (which cleanly excludes the CodeSpec permission-hold material), reviews the AI Disclosure Statement, and decides whether to submit the current conservative, honest empirical framing directly to ICML 2027 or do one light prose-tightening pass on the 8-page main body.
- **Is it a Spotlight / Oral / Best Paper Award contender at ICML 2027?**
  - **Spotlight:** Low-to-modest (`~10%–15%`).
  - **Oral:** Very low (`~1%–2%`).
  - **Best Paper / Award:** **No (`< 0.3%`)**.
- **True highest-probability venue fit:**
  1. **ICML 2027 Main Track (Poster):** Very credible, defensible methodological/evaluation paper with unusually high scientific integrity (13 preregistered tests, Lean 4 proofs, honest negative/inconclusive/refuted boundaries, zero-leakage blinded supplement, rater-disjoint verification).
  2. **TMLR (backup / fast-path):** Very strong accept (`~80%–90%`, likely eligible for Certification/Reproducibility praise).

## What Round 21 + Round 22 Actually Fixed (And Why This Moved the Needle from Round 20's Unanimous `HOLD`)
In Round 20 (`qa/round20/`), all four independent reviewers (`Codex GPT-6 Astra ultra`, `Claude Fable 5.1 max`, `Gemini 4 Neon xhigh`, `Grok 4.7 xhigh`) returned `HOLD` on three core issues:
1. **No unconfounded, untruncated, 1-item/call unseen $K \ge 3$ frontier study with MSE + constant comparators (`B3`):** **CLOSED** by **two** independent preregistered unseen frontier studies:
   - **`Exp 144` (`HANNA`, MIT, $K=5$, 288 stories / 96 prompts, 1/call, 0 truncation):** Clean H1 frontier reversal (`+12.06/+10.38` sp vs Sp/Pe, `+6.24` sp vs constant, `99.5%/99.0%/98.5%` positive splits, `INCONCLUSIVE` under `N_SPLITS=200` Holm-4 floor).
   - **`Exp 146` (`D3CODE`, CC-BY-4.0, $K=5$, 300 items, 9,627 votes, 4,309 raters / 21 countries, 1/call, 0 truncation, `N_SPLITS=1,000`):** Eliminates the discrete Holm-4 floor (`p_min=0.0080`), decisively passes **`BEATS_CONSTANT` (`+5.81 [+3.28,+8.51]` sp, `1,000/1,000` pos, $p_{\text{Holm}}=0.0080$)**, AND passes **strict rater-disjoint verification** (`97.79%` test votes retained, `0%` rater overlap: **`+5.83 [+2.41,+9.08]` sp**, $p_{\text{Holm}}=0.0160$).
2. **Winner's-curse constant-fallback lacked theory & multi-split evaluation (`B1`/`M1`/`M2`/`M5`):** **CLOSED** by **`Exp 145`** (7 Lean 4.36.0 theorems with `2\tau_G + \delta w` oracle excess regret bound and cluster-effective Hoeffding $G$, plus 8-panel 100-split 63-map individual-vote `nRPS` evaluation + prospective 9th panel on unseen `D3CODE` in `Exp 146`).
3. **Supplement sync & double-blind hygiene:** **CLOSED** — both `build_anonymous_supplement.py` and `build_review_supplement.py` now cover `Exps 144–146` with automated audits and `0` leaks.

## Why It Is NOT an ICML Award Paper (Be Brutally Honest)
1. **Expected-Grade MSE ties `nRPS` on EVERY unconfounded frontier pool (`Exp 133`, `Exp 142`, `Exp 144` `-0.03` sp, `Exp 146` `+0.06` sp):** Even on `D3CODE` where an oracle sharp mean predictor loses `-14.91` sp (`+30.89` sp dispersion ceiling), all 6 frontier judges *already* verbalize spread (`+18.52` to `+27.10` sp over sharp collapse) when prompted for `[p0..p4]`. Thus, while distributional prompting and proper-score evaluation are essential, *selecting among* equally distributional frontier judges by `nRPS` vs `Expected-Grade MSE` rarely changes the pick — meaning the main practical separation is **proper scores / MSE vs. correlation's affine blindness**, not full-distribution shape beating mean error in competent pools.
2. **Narrower theoretical novelty than an Oral/Best Paper:** The core mathematical ingredients (Murphy/Brier decomposition, Hoeffding, affine invariance of Pearson) are classical; our formal Lean 4 theorems (`Exps 90–145A`) give rock-solid precision and finite-sample witnesses, not a breakthrough new estimator or paradigm shift.
3. **Pool-dependence & conservatism boundaries remain real:** Only `6/13` preregistered tests confirm a relative win over correlation (`2/6` frontier-only pools; `HANNA` & `D3CODE` are `INCONCLUSIVE` under strict Holm-4); on `D3CODE`'s `40.3%` polarized items, even the proper-selected frontier judge still trails the constant (`-1.95` sp); and our Bonferroni margin gate (`Exp 145`) cures false deployments (`0/100` bad splits) at the cost of conservatism on moderate-signal pools (`-4.07` to `-5.94` sp vs zero-margin).
4. **Main-body manuscript density (structural, not empirical):** The 8-page main body evolved over 22 rounds and still carries substantial historical scaffolding (`Exps 92–101`) while relegating the cleanest unconfounded frontier evidence (`Exps 144–146`) mostly to Appendix E/F. Reviewers will appreciate the rigor, and a human-led structural edit promoting `Exps 144–146` more prominently into Section 4 could easily add `+0.3–+0.5` points on presentation clarity before the ICML deadline.

## Summary Recommendation for Brando
- **Submit `review.pdf` + `icml2027_review_supplement.zip` to ICML 2027** after one final author review of (a) the AI Disclosure Statement & data-license paragraph, and (b) whether to trim 0.5 pages of historical `Exps 92–97` detail in Section 4 to elevate `Exps 144–146` into the main body. Do **not** chase additional ad-hoc experiments unless collecting a brand-new multi-roster human-annotated benchmark with mixed point-mass vs. distributional judges.
