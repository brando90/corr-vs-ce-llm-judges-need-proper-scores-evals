# Honest ICML 2027 Readiness & Award Assessment (`12-28-2026`, Post-Round 22 Dual-Family QA & Amendment 01)

**Paper:** *"Correlation Cannot Certify an LLM Judge as a Forecaster of Human Ratings: Proper-Score Selection in Miscalibrated Judge Pools"*
**Artifacts audited:** Blinded review edition (`review.pdf`, 40p, strict 8.0p main body, Impact + AI Disclosure on p. 9), internal edition (`main.pdf`, 43p, `764/764` `verify_numbers.py`, `0` errors/overfull/undefined), synced standalone-executable review supplement archive (`0` leaks, unique forecast + Holm recomputation audited), `mega_tech_report.pdf` (36 fragments, deterministic `PASS`), and `Exps 90–146`.

## Executive Verdict (Brutally Honest, Calibrated Against Opposite-Family Codex QA)
- **Pre-fix Round 22 opposite-family Codex (`gpt-6.3-astra high`) verdict:** **`HOLD`** (`2.8 / 5.0`, `5.6 / 10`, `35%` Accept, `3%` Spotlight, `< 0.1%` Award) — catching 3 genuine blockers (`B1` NumPy fancy-indexing axis bug in `Exp 146`'s 60/40 comparator reversing `+2.25` to `-4.40` sp on the exact Exp 145 grid; `B2` overstated superpopulation inference language for repeated 300-item split stability; `B3` non-executable supplement dependency paths & hardcoded Holm audit) and 5 majors (`M1`–`M5`).
- **Post-fix Round 22 status (all `B1`–`B3` and `M1`–`M5` fixed and deterministically re-verified):**
  - **ICML 2027 Main Track:** **Borderline / Weak Accept (`~3.1–3.5 / 5.0`, `~6.2–6.8 / 10`, estimated Accept probability `~45%–55%`)**. Scientifically clean, unusually transparent, and reproducible, **but NOT a slam-dunk accept** without author-led prose tightening of the 8-page main body.
  - **Spotlight:** Low (`~5%–8%`).
  - **Oral:** Very low (`~1%`).
  - **Best Paper / Award:** **No (`< 0.1%`)**.
- **True highest-probability venue fit:**
  1. **TMLR (highest-confidence fit: `~80%–90%` Accept):** Natural home for a thorough, heavily audited, preregistered methodological/evaluation study with formal Lean 4 checks and candid boundary results.
  2. **ICML 2027 Main Track (Poster — viable `~45%–55%`):** Worth submitting *only* with realistic expectations (Poster ceiling, not Spotlight/Oral) and using strictly the blinded `review.pdf` + `icml2027_review_supplement.zip` (never internal `main.pdf` or the unredacted archive containing CodeSpec).

## What Round 21 + Round 22 Actually Established (Without Overclaiming)
1. **Two unconfounded, untruncated, 1-item/call unseen $K=5$ frontier studies (`Exp 144` HANNA MIT & `Exp 146` D3CODE CC-BY-4.0):**
   - `HANNA` (`Exp 144`): stark raw level-miscalibration reversal (`+12.06/+10.38` sp vs Sp/Pe, `+6.24` sp vs constant, `INCONCLUSIVE` under `N_SPLITS=200` Holm-4 floor; ties MSE `-0.03` sp).
   - `D3CODE` (`Exp 146`): passes `BEATS_CONSTANT` (`+5.81 [+3.28,+8.51]` sp across `1,000/1,000` splits; fixed-split item-clustered bootstrap on split 0: `+5.05 [+1.50,+8.56]` sp $p_{\text{boot}}=0.0044$; full 5,000-draw strict rater-disjoint `+5.70 [+3.15,+8.14]` sp; last-valid duplicate sensitivity `+5.59` sp), while returning `INCONCLUSIVE` vs correlation (`+1.05/+0.82` sp) and `NOT_SUPPORTED` vs MSE (`+0.06` sp, with `1,014/5,000 = 20.3%` draw-level disagreements).
   - **Important mechanistic boundary:** On `D3CODE`, all 6 frontier judges already capture `+18.52` to `+27.10` sp of spread over sharp mean-matched collapse (out of the `+30.89` sp oracle ceiling), yet **still trail the constant on the 40.3% polarized items (`-1.95` sp vs `+12.45` sp on non-polarized)**.
2. **Winner's-curse abstention theory & honest conservatism boundary (`Exp 145` + `Exp 146` Post-QA Amendment 01):**
   - 7 Lean 4.36.0 theorems (`2\tau_G + \delta w` oracle excess regret, cluster-effective Hoeffding $G$) + 8-panel individual-vote `nRPS` multi-split evaluation (`Exp 145B`, curing Humicroedit from `-1.33` to `-0.00` sp, though 6/9 rare deployments still lose on Humicroedit).
   - On unseen `D3CODE` (post-QA repaired 60/40 comparator on exact Exp 145 grid), `60/40 Split` (`+6.39` sp, `0.5%` bad deploys) **beats** the conservative Bonferroni margin gate (`+1.99` sp, `0.0%` bad deploys; `Margin - 60/40 = -4.40 [-8.72, -0.64]` sp) — confirming that Bonferroni abstention is a safety-first tradeoff, not a free lunch.
3. **Standalone-executable, audited review supplement (`build_review_supplement.py`):** Zero leaks, excludes CodeSpec completely, remaps archive paths so `analyze_exp144.py`/`analyze_exp146.py` execute inside the extracted zip, and audits unique `(judge, item_id)` coverage + exact Holm-4 recomputation.

## Why It Is Still Borderline at ICML 2027 (And Definitely Not an Award Paper)
1. **Distributional selection (`nRPS`) vs. expected-grade `MSE` remains unresolved in competent pools:** Across `Exp 133`, `Exp 142`, `Exp 144` (`-0.03` sp), and `Exp 146` (`+0.06` sp), `nRPS` does not establish a reliable advantage over `Expected-Grade MSE` when selecting among equally distributional frontier judges (even on polarized D3CODE). The clearest practical takeaway is therefore **distributional elicitation + proper-score/MSE evaluation vs. correlation + independent constant-baseline testing**, NOT that full-distribution selection beats mean-error selection in every frontier pool.
2. **Split-stability vs. superpopulation inference:** Repeatedly splitting 288 (`HANNA`) or 300 (`D3CODE`) fixed items measures split-sampling stability, not independent superpopulation replications; genuine cross-roster generalization still rests on two historical rosters plus one 6-judge frontier roster across `112/113A/114/117/144/146`.
3. **Theoretical novelty is incremental:** Classical Murphy/Brier/Hoeffding foundations formalized cleanly in Lean 4, rather than a novel learning algorithm or deep statistical breakthrough.
4. **Main-body narrative density:** The 8-page main body still carries heavy historical scaffolding (`Exps 92–101`) while keeping `Exps 144–146` primarily in Appendix F; a human structural pass elevating `Exps 144–146` and tightening Section 4 is the single highest-ROI polish remaining before submission.

## Summary Recommendation for Brando
- **Use strictly `review.pdf` + `icml2027_review_supplement.zip`** (NEVER `main.pdf` or the internal anonymous archive, which retain CodeSpec).
- **Decision:** If targeting **ICML 2027**, do one human editorial pass tightening Section 4 to spotlight the clean decision story (relative selection vs. deployment utility, `Exps 144–146` + `Exp 145` abstention tradeoff) and verify the AI Disclosure Statement + licenses. If wanting a **high-probability accept with minimal extra editing**, submit directly to **TMLR**.
