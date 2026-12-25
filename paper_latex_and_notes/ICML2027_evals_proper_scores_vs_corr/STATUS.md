# ICML 2027 Paper Draft STATUS (12-22-2026)
- Official ICML 2027 two-column anonymized format (icml2027.sty, 44th ICML Rio de Janeiro).
- Integrated four standalone preregistered confirmatory LLM-output grading studies: Exp 99 (Arena 140k, 4,800 battles, CONFIRMED), Exp 100 (XSumFaith, 1,494 summaries, CONFIRMED), Exp 112 (HelpSteer2, 240p/480i, 5 frontier judges across 3 companies, 3/5 > base rate, CONFIRMED: +7.14/+4.76 sp, p_Holm=0.0040), and **Exp 113A (unseen FRANK CNN/DM, 198a/594s, 6/6 frontier judges across 3 companies > base rate by +26 to +37 sp, CONFIRMED: +4.42/+2.77 sp as-is, p_Holm=0.0040; +3.78/+1.18 sp after 1-parameter logit-intercept recalibration, p_Holm=0.0040/0.0060)**, plus post hoc Exp 113B (HelpSteer2 recalibration/downstream audit) and Exp 101e (`unseen_19` zero-reuse sensitivity: DL +12.43/+8.57 sp, HKSJ p=0.0064/0.0213, 0/19 CIs < 0).
- Integrated Exps 98 & 101-108 verified results, Exp 110 Lean 4.36.0 closure of all numbered Section 2 propositions/remark (18 declarations, 0 sorry), Exp 111 post hoc multi-frontier (3 companies) and above-base-rate CodeSpec-A/B study (+ Exp 101c 20-set & Exp 101d 21-set descriptive sensitivities), Impact Statement, AI Disclosure Statement, Appendices, and double-blind anonymized supplement builder (`scripts/build_anonymous_supplement.py`, 0 leaks).
- Round 4 Light QA (`vals-codex gpt-6.3-astra high`, `qa/round4_vals_codex_exp110_111.md`) passed; Round 5 two-pass Antigravity (`agy`) QA (`qa/round5_agy_carbon_high.md` + `qa/round5_agy_neon_high.md`) resolved all verified findings; Round 6 Light QA (`vals-codex gpt-6.3-astra high`, `qa/round6_vals_codex_exp109_112b.md`) passed Exp 112b (`Frontier-6` `+6.45/+4.66` sp, `p_Holm=0.0040`, frozen Exp 112 untouched), ICML 2027 `main.pdf` (`219/219`, `0` overfull, `0` leaks), and anonymous supplement (`66` files, `0` leaks), while keeping Exp 109 `PENDING_FREEZE` awaiting SNAP VPN access.
- Round 7 Adversarial QA (`personal-codex`, `qa/round7_personal_codex_1036cd7.md`): fixed clean-checkout anonymous supplement reproducibility (tracked Exp 111's two de-identified exports), hardened Exp 109 `launch109.sh` + `run_exp109.py` (registered-freeze verification, full pilot provenance binding, separate exploratory output path, fail-closed GPU ledger parser), and refined the 79/1,250 FRANK edge-case breakdown (`53` single-tag + `8` multi-tag = `61` `Counter.most_common(1)` recoveries; `18` residual / `19` non-`mc1` rows across `12` articles). Exp 109 remains `PENDING_FREEZE` awaiting Stanford Cisco VPN access to SNAP (`skampere2`) for `pilot/token_stats.json` and Exp 99/100 `gpu_ledger.tsv` reconciliation.

---

## Rounds 8–14 addendum — 12-23-2026 (through commit `0339c28`)

### Round 8 (commit `2db2e54`, 12-22-2026)
- Completed Exps 114/114b (Arena 140k frontier boundary: preregistered Exp 114 **REFUTED** under +1.0 sp practical-absence margin, +0.14/+0.12 sp, p_Holm=1.0; 4/4 frontier judges > base rate, 70.25% joint dominance — confirms pool-dominance boundary from Exp 106 with genuine falsifiability), Exp 101f (23-set meta), Exp 115A/B (Lean 4.36.0 ordinal shape-blindness proof: 6/6 declarations, zero sorry, standard axioms; real-judge mean-matched dispersion audit + leak-free 5-fold nested CV recalibration phase diagram). Round 8 two-family QA (`qa/QA_ROUND8_CODEX_12-22-2026.md`, `qa/QA_ROUND8_GEMINI_NEON_HIGH_12-22-2026.md`).

### Round 9 (commit `f0a91d6`, 12-22-2026)
- Completed Exp 114c (Frontier-6 sensitivity), camera-ready Figure 2 phase diagram. Round 9 Reviewer 2 mock review + 2-family QA fixes (`qa/QA_ROUND9_CODEX_REVIEWER2_12-22-2026.md`, `qa/QA_ROUND9_GEMINI_NEON_HIGH_12-22-2026.md`).

### Round 10 (commit `55a8c3a`, 12-22-2026)
- Exps 116-117 integrated: Exp 116 (validation-only prospective pool diagnostic & LODFO prediction: 13/13 regime accuracy, r=0.992, zero test-label access); Exp 117 (preregistered HelpSteer3-Preference K=7: **INCONCLUSIVE**, +0.70/+0.53 sp, p_Holm=0.3716; REG_COMMIT `eafd574`, pointer `70452ff`). Exp 101g (24-set meta). ICML 2027 paper/Figure 2/supplement/mega-report updated. Round 10 two-pass agy QA (293/293, 0 leaks; `qa/QA_ROUND10_AGY_CARBON_HIGH_12-22-2026.md`, `qa/QA_ROUND10_AGY_NEON_HIGH_12-22-2026.md`).

### Round 11 (commit `966cd13`, 12-23-2026)
- Exp 118 (budget scaling n∈{25..200}, Top-2 proper ensemble, paired tier transition; 12 pools, 6 families; exploratory/post hoc with prior exposure). Exp 109 status updated. Tightened abstract. Round 11 two-pass agy QA (304/304, 0 leaks; `qa/QA_ROUND11_AGY_CARBON_HIGH_12-23-2026.md`, `qa/QA_ROUND11_AGY_NEON_HIGH_12-23-2026.md`).

### Round 12 (commit `b03607f`, 12-23-2026)
- **Exp 109 harvested: CONFIRMED 4/4** (supported by `experiments/109_.../RESULTS.md` and `STATUS.md`): preregistered confirmatory study on unseen FRANK CNN/DM (7 open-weight judges, 247 unseen articles, 198 analysis articles / 990 summaries / 2,970 human votes). All 4 primary Holm tests positive and significant at p_Holm=0.0080, 0 reversals: as_is|spearman **+21.24** [+12.64,+31.67] sp, as_is|pearson **+12.15** [+4.96,+20.05] sp, recal|spearman **+15.30** [+9.38,+22.30] sp, recal|pearson **+7.84** [+3.85,+12.43] sp. Pre-forecast two-step freeze: REG_COMMIT `c1f0f88`, POINTER_COMMIT `730a2a9` (14/14 hashes verified). GPU: 1,256 s = 0.349 GPU-h under 1.500 GPU-h cap, $0.00 cash. Also: Exps 101h (25-set meta), 118C, 119-121 integrated; Lean 4.36.0 proofs (Exp 119A StackingRegret119.lean); paper <=8p body (349/349 checks); 2-lane QA.

### Round 13 (commit `939b91e`, 12-23-2026)
- Exps 122-123 integrated. **Exp 122A Lean 4.36.0** (SimplexArgmin122.lean: 7/7 declarations, zero sorry, standard axioms — J-simplex ambiguity, ERM argmin bridge, self-uncertainty identity). Exp 119A upgraded to 7 declarations with non-zero regret witness. Exp 122B/122C and Exp 123A/123B are **exploratory/post hoc with prior exposure** (below the 1,000-draw confirmatory standard). Paper <=8p body (395/395 checks); 2-lane QA. **Round 13 reported `supplement: leaks=0` — this was a false negative** (see Round 14 correction below).

### Round 14 (commit `0339c28`, 12-23-2026)
- **Supplement anonymization correction** (`qa/QA_ROUND14_SUPPLEMENT_ANONYMIZATION_CORRECTION_12-23-2026.md`): Round 13's zero-leak result for the Desktop archive (SHA-256 `9bf10676...`) was a **false negative**. Direct member inspection found the Exp 114 registration commit `21a64203...`, the Exp 117 registration commit `eafd5745...`, and repeated registration fields in optional forecast JSONL. The correction rewrites `build_anonymous_supplement.py` to enumerate all reachable project commits, sanitize full and abbreviated commit IDs (prefix lengths 7–40) in every staged UTF-8 member, reject binary/PDF matches, scan raw bytes and decoded PDF Flate streams, and delete the candidate archive and raise on any finding. The numerical helper is now required from tracked `src/numeric_check.py`. Verification: new archive SHA-256 `e3681684...`; 146 members; 6,471 registration-hash occurrences replaced; builder findings: 0; independent scanner (642 project commits, prefix 7–40, 79 decoded PDF streams): 0 findings; independent `pdfinfo`/`pdftotext` scan: 0 findings; two builds byte-identical; `pytest tests/test_anonymous_supplement.py`: 6 passed. Receipts in `build_receipts/round14_*`.
- **Central Exp 90/94/95/99/100 supplement curation and verifier hardening are in progress** (not yet complete).

### Current bundle status — DO NOT SUBMIT
The Desktop bundle remains on **DO NOT SUBMIT** hold pending all of:
1. **Claim corrections** for Exp 122–123 (exploratory/post hoc provenance and prior-exposure labeling; Round 14 corrections in progress).
2. **Exp 124 registration and outcomes** — Exp 124 is scaffolding/registration pending with **NO outcomes** (`scripts/run_exp124.py` never executed; no REGISTRATION.json yet).
3. **PDF rebuilds** after all corrections land.
4. **Exactly one final Antigravity `gemini-4-carbon-high` effort-high light-QA pass** — this QA has **not** been run yet. Do not represent any QA as having cleared the bundle.

The Round 14 correction closes the confirmed anonymization blocker but does not clear the separate Exp 122–123 claim/provenance corrections or the requested final light QA.

---

## Round 15 readability pass — 12-25-2026 (cloud Claude Code session)

**Scope.** Readability, claim precision and citations of the paper. No new experiment and no new result. The evidence paragraphs of Rounds 10–14 are kept as written; the **DO NOT SUBMIT** hold above still stands (Exp 124 has a registration and no outcome; the final light QA has not been run).

**What changed (paper).**
1. **Abstract.** One paragraph of about 330 words and about 60 numbers became ten short sentences (233 words by `split()` of the source, one sentence per source line, six CS197 moves marked in comments). It states the thesis, the two Lean-checked theory facts, the 16-set meta-analysis with Hartung–Knapp–Sidik–Jonkman 95% intervals, the verdict tally (eleven preregistered tests: six CONFIRMED, four INCONCLUSIVE, one REFUTED) and the pool-dependence boundary. **Rule for later rounds:** when an experiment lands, update the counts in the tally sentence and put its numbers in Section 4 or the appendix, not in the abstract. `scripts/verify_numbers.py` now fails if the abstract exceeds 10 sentences, 35 words in a sentence, or 240 words.
2. **Verdict tally** added to the introduction and the conclusion and checked against the verdict field of each of the eleven result files (Exps 92, 94, 96, 98, 99, 100, 109, 112, 113A, 114, 117).
3. **Citations.** `refs.bib` has 63 entries (metadata checked against publisher or arXiv records on 12-23-2026 and 12-25-2026). Added citations for MT-Bench, Chatbot Arena and Arena 140k, CNN/DailyMail, Wikipedia Toxicity, SemEval-2020 Task 7, DerSimonian–Laird, Hartung–Knapp, Sidik–Jonkman, prediction intervals, I², Cohen's kappa (plain and weighted), Cramér's V, Kendall's tau and the open-weight judge model families. Related work now states what Han et al., Guerdan et al., Li et al., Chen et al., Lyu et al. and Elangovan et al. did.
4. **Lean scope.** Section 2 tags a step [L] only where a compiled theorem proves it; theorem names and exact scope are in the appendix table (`tab:lean`). The Exp 115A row states the exact witness (risk 9/20 against 99/400, skill −9/11 ≈ −81.82%, theorem `ordinal_k3_witness_skill_value`, added in commit `fe3db71`). Untagged inferences are called paper arguments.
5. **Limitations and Conclusion** rewritten: Exp 117 (INCONCLUSIVE) and the Exp 116 diagnostic (post hoc) are named, the post hoc list is complete through Exp 126, and the text says that no ordering theorem is proved for Spearman, the ranked probability score or the log-linear recalibrator.
6. **Sections 4.5–4.6.** Upstream wording kept. Added citations and first-use definitions; the 3,300-character list item is split into four labelled items; in the meta-analysis table the Exp 93 Spearman row sits in the Spearman block.
7. **Sections 3–4.4.** Shortened; the nine-set table and per-set detail moved to Appendix A (`tab:nine`, `app:results_detail`); Appendix B gained `app:stress_detail`. Forest figure has gridlines (repository figure rule).
8. **AI Disclosure Statement** reworded to describe the actual use of AI agents (experiment code, preregistration documents, Lean proofs, figures, tables, text, QA). **Authors must confirm this wording.** The hard-coded check count was removed from the paper.

**Checks run on 12-25-2026 (Linux, pdfTeX 1.40.25).**
- `pdflatex`, `bibtex`, `pdflatex` ×2: 0 undefined references or citations, 0 overfull boxes, 0 BibTeX warnings; 25 pages; Section 6, the Impact Statement and the AI Disclosure Statement are on page 8.
- `scripts/verify_numbers.py`: **475 checks, 0 errors** (447 upstream checks plus 28 new ones scoped to the abstract, introduction, Section 6 and the appendices). This run used a stand-in for one missing file, see the next item.
- `scripts/make_tables.py` and `scripts/make_phase_figure.py` reproduce the committed `generated/*.tex` and figure sources byte for byte.

**Open items found (not fixed here).**
1. **`experiments/126_*/data/exp126_cohort_ids.json` is not in the repository** (the `data/` ignore rule excluded it). On a clean clone `verify_numbers.py` exits 2, `tests/test_verify_numbers.py::test_check_count_drift_fails_closed` and `tests/test_anonymous_supplement.py::test_build_and_zero_leaks` fail, and the Exp 126 runner cannot start. `.gitignore` now un-ignores the file; it must be committed from the machine that has it. The 475/475 result above was obtained with a placeholder file in a scratch overlay (existence only; the checker does not read its content).
2. Opposite-model-family QA and mega QA were **not** run for this round (the cloud session has one model family and no attached machine). Treat this round as unreviewed by a second family.
3. Format items still open from the 12-23-2026 audit: Table 1 and Figure 2 render below a legible size; the body uses negative `\vspace` and reduced list spacing (the ICML instructions forbid compressing vertical space); section headings are not title case; the bundled `icml2027.sty` should be compared with the official "version 2 of 2026-12-02".
4. Owner decisions before the 14 Jan 2027 abstract deadline (AoE): the public repository and its folder names label this work as an ICML 2027 submission while the paper is under double-blind review; an ethics statement for the CodeSpec human ratings (consent, review board) can only be written by the authors; the ICML contribution type is not recorded.

---

## Round 15 experiments, Exp 126 data fix & two-lane opposite-family Antigravity QA — 12-25-2026

- **Closed Open Item 1 of `8456775`:** Committed `experiments/126_cost_aware_pareto_frontier_judge_routing_and_leaderboard_system_ranking_regret_start_23Dec2026/data/exp126_cohort_ids.json` (newly un-ignored by `.gitignore`), restoring clean-clone `verify_numbers.py` and `build_anonymous_supplement.py` execution.
- **Exp 124 (Preregistered Reanalysis on 7 Prior-Exposed Corpora):** Completed two-step Git freeze (`PROTOCOL_COMMIT` `b121acb`, `REGISTRATION.json` `5ebdcf7`, `64/64` pre-outcome pytest, `7/7` fingerprints matched) and executed `run_exp124.py` (`$0.00` offline). Across `6,480` unique held-out test items (`6,172` test clusters; `12,960` item–comparator rows), fixed-split Cameron–Miller (2015) CR1 $t$-tests + active-10 Holm in the 14-cell family support **8/14 cells** (`8/10` non-tied; all 8 also pass unconditional 14-cell Holm at $p \le 0.0047$), `2/14` positive `NOT_SUPPORTED` (HelpSteer2 F6 `+6.28` sp, raw $p=0.0336$, active-10 $p_{\text{Holm}}=0.0671$), `4/14` exact-zero ties, and **0/14 significant negative reversals**. With-replacement single-vote empirical-histogram escalation achieves 6-endpoint AURC `+4.08` sp (`5/7` pos) and $\alpha=0.20$ `+3.87` sp (`6/7` pos, `0/7` CI `< 0`).
- **Exp 127A–B:** Lean 4.36.0 `SingleRatingPairRPS127.lean` proves `7/7` declarations (`0 sorry`, `0` warnings, core axioms only; `25,000/25,000` numeric checks, `0` violations) closing `02_theory.tex` single-rating empirical-risk unbiasedness and general-$K$ pair-$L_1$ RPS self-uncertainty unbiasedness + 1-rating impossibility. Exp 127B matched-budget shootout (`12` pools, $n \in \{25,50,100,200\}$): `Simplex-J-Shrink` as-is beats `Spearman + 1p` at every budget (`+6.71..+12.58` sp, `0/12` CI `< 0`), while 2p `Spearman + 2p` overtakes 1p-only `Proper + 1p` on mean skill (`+6.57` sp at $n=100$, `3/12` CI `> 0`, median `-0.02` sp).
- **Exp 128A–B:** Full $\alpha \in [0, 1]$ 8-pool Pareto `AUCSC`: `Proper + U_RPS` (`+27.13` sp) beats Spearman (`+10.16`), Pearson (`+8.08`), and Exact Random (`+3.01`, all `0/8` CI `< 0`; $U_{\text{RPS}}$ within `0.02` sp of entropy/least-confidence). 3-benchmark within-cluster preference vs Spearman: `Top-1 Proper` `-0.07` pp (`0/3` CI `< 0`, `+8.46` sp $\mathrm{nRPS}$); `Simplex-J-Shrink` `+1.05` pp (`0/3` CI `< 0`, `+9.33` sp $\mathrm{nRPS}$).
- **Closed Open Item 2 of `8456775` (Opposite-Family Two-Lane Antigravity QA):** Both `Gemini Neon High` (`qa/QA_ROUND15_AGY_NEON_HIGH_12-25-2026.md`, `7 -> 8/10`) and `Gemini Carbon High` (`qa/QA_ROUND15_AGY_CARBON_HIGH_12-25-2026.md`) returned `GO-AFTER-FIXES`; all Blockers, Majors, and Minors were fixed and re-verified (`539/539` checks, `0` leaks, `18`-fragment `mega_tech_report.pdf`, full pytest green). Technical holds 1–4 are cleared; remaining format/owner items (Open Items 3–4 from `8456775`) await Brando's human review.

---

## Round 16 legibility pass — 12-25-2026 (cloud Claude Code session, on top of `d59284b`)

**Scope.** Legibility and layout of tables and figures. No new experiment, no new result, no change to an evidence paragraph. Every value shown is unchanged: rows either moved verbatim between the body and the appendix or are generated by `scripts/make_tables.py` from the result files. The **DO NOT SUBMIT** hold above still stands.

**Why.** ICML asks for legible tables and figures and forbids compressing the format. In `d59284b`, 5,288 characters on pages 1–8 were rendered below 7 pt, because `\resizebox` scaled the floats: Table 1 to 3.2 pt, Tables 2–3 to 4.3 pt, Figure 1 to 4.4 pt, the meta-analysis table to 5.4 pt and Figure 2 to 3.8–4.5 pt (measured by `scripts/audit_font_sizes.py`). Now 18 characters are below 7 pt, all of them math subscripts or superscripts.

**What changed.**
1. **Table 1** (`tab:prereg`, introduction) lists the eleven preregistered tests only: experiment, data and judge pool, verdict, result. Its rows are generated (`generated/tab_prereg.tex`) from the verdict field of each result file. 8 pt, not scaled.
2. **Status ledger** (`tab:status`, 22 rows, unchanged) moved to Appendix A as a full-width 8 pt table. **Add new ledger rows there, not in the introduction.**
3. **Exp 94 and Exp 96** share one body table with the primary cells only (regret against Spearman and against Pearson; labels `tab:exp94` and `tab:exp96` both point to it; rows in `generated/tab_exp94_main.tex` and `generated/tab_exp96_main.tex`). The full tables with every column are `tab:exp94full` and `tab:exp96full` in Appendix C.
4. **Meta-analysis table** (`tab:meta16`): the body shows 8 rows and 4 columns at 7.5 pt; the full 10-row, 7-column table is `tab:meta16full` in Appendix D.
5. **Figure 1** (forest) is drawn at its final one-column size with 7 pt text, grouped by experiment; the axis label names the metric, the order of the difference and the unit.
6. **Figure 2** is the pool-alignment panel alone, at final size, with the six preregistered model-output studies labelled by experiment ID. The dispersion and recalibration bars are the new appendix figure `fig:dispersion` (`figures/fig_dispersion_recal.tex`), next to `tab:exp115`. `scripts/make_phase_figure.py` writes both files.
7. **No scaling and no negative space in the body:** all 6 `\resizebox` and all 6 negative `\vspace` commands are gone.
8. **Appendix.** All appendix tables used to print after the last page of text (one tall `[ht]` table held back every later one). Appendix-only float limits in `main.tex` now place each table at or just after its paragraph. The result tables that sat under "B. Lean statements" have their own section, "C. Additional Results for the Main Experiments (Exps 92–97)"; the stress-test appendix is now D and its title says Exps 98–128 (it said 98–126).
9. **Limitations.** The list of post hoc experiment numbers is replaced by one sentence that points to Table 1 and the ledger; the caveat for Exps 122–123 and 125–128 (80 outer repetitions, prior-exposed data) is kept.
10. **Headings.** The 13 section and subsection headings of the body and the first two appendix sections are in title case (ICML: content words capitalized). The 17 subsection titles of Appendix D follow (same commit day); the rebuilt PDF differs from the previous one only in the letter case of those titles, and pages 1–9 are unchanged.
11. **Lean recompile (QA only).** The Lean files of Exps 119A, 122A, 125A and 127A were recompiled in a separate Lake project (Lean 4.36.0, Mathlib `fc4f59e5`): 4 of 4 compile with 0 warnings; 48 theorems and lemmas depend only on `propext`, `Classical.choice` and `Quot.sound`; no `sorry`, `admit`, `axiom` or `native_decide`; all 28 theorem names cited in the paper's Lean table exist. Record: `qa/lean_recompile_round16_12-25-2026/`. The 28 cited statements were then read against the paper's Lean table and the Section 2 sentence that cites them: 28 of 28 match (`qa/lean_recompile_round16_12-25-2026/STATEMENT_SCOPE_AUDIT_12-25-2026.md`, five scope notes, one reader, no second reviewer).
12. **Two small text fixes from that reading.** Section 2 wrote the two-rating sample space as `(Fin(K+1))^2`, the Lean index, in a sentence that uses the paper's `K` (number of classes); it is now `{1, ..., K}^2`. The appendix sentence that calls the Spherical score strictly proper now cites Gneiting and Raftery (2007), because the Lean theorem proves properness only.

**Checks run on 12-25-2026 (Linux, pdfTeX 1.40.25).**
- `pdflatex`, `bibtex`, `pdflatex` ×2: 29 pages; 0 undefined references or citations, 0 overfull boxes, 0 BibTeX warnings, 0 font warnings (`\prereg` and `\posthoc` are now wrapped in `\textup`, because Times has no italic small capitals; the print is unchanged). Section 6 starts and ends on page 8; the Impact Statement and the AI Disclosure Statement are on page 9 (ICML does not count them toward the 8 pages).
- `scripts/verify_numbers.py`: **565 checks, 0 errors** (539 upstream checks plus 26 new ones, listed below).
- `python3 -m pytest -q tests`: 8 passed.
- `scripts/audit_font_sizes.py`: PASS, 18 characters below 7 pt on pages 1–8 (5,288 in `d59284b`).
- Fresh clone of the pushed commit with full history: same results for the build, the 565 checks, the 8 tests and the font audit. A `--depth 1` clone fails 4 supplement tests, which need the Exp 114 registration commit in the history.
- `verify_numbers.py` now also passes on a fresh clone before any build: its page check reads the tracked PDF when the untracked `main.aux` is absent (before, it reported a false page overrun).
- Report: `qa/QA_ROUND16_LEGIBILITY_PASS_12-25-2026.md`; paste-ready list of changes: `qa/CHANGELOG_ROUND16_LEGIBILITY_PASS_12-25-2026.md`; before/after picture of the five body floats: `qa/before_after_round16_legibility_12-25-2026.png`.
- `scripts/make_tables.py` and `scripts/make_phase_figure.py`, run again, reproduce all 12 generated table and figure files byte for byte.

**New guard checks in `verify_numbers.py` (26).**
- 9 checks: no body section (`sections/0*.tex`) and no body figure uses `\resizebox`, `\scalebox`, `\tiny`, a `\fontsize` below 7 pt or a negative `\vspace`.
- 12 checks: Table 1 has one row per preregistered test and each row shows the verdict stored in that test's result file.
- 5 checks: Table 1 is read from `generated/tab_prereg.tex`; `tab:status`, `tab:exp94full`, `tab:exp96full` and `tab:meta16full` are in the appendix.

**How to keep the paper legible in later rounds.**
1. The body is full to the last line of page 8. New body text needs a cut of equal length.
2. When a float does not fit, shorten it or move rows and columns to the appendix. Do not scale it and do not add negative space; the guard checks fail if you do.
3. When a preregistered verdict lands: add the test to `PREREG` in `scripts/make_tables.py` and to `PREREG_VERDICTS` in `scripts/verify_numbers.py`, rerun `make_tables.py`, and update the tally sentences (abstract, introduction, Section 6).
4. New analyses get a row in the appendix ledger (`tab:status` in `sections/A_appendix.tex`).

**Open items.**
1. **Owner decision, recommended:** move item 5 of Section 4.6 (exploratory audits, Exps 118–123 and 125–128, about 35 body lines) to Appendix D and keep a two-sentence summary. It frees about 30 lines for the argument and removes the densest paragraph of the body. Not done here because it restructures the evidence text of the other session.
2. Two lists still set `\itemsep` and `\parskip` to 0–1 pt (`01_intro.tex`, `04b_stress_tests.tex`). Restoring the default spacing costs about 6 lines.
3. This round was **not** reviewed by a second model family (the cloud session has one family and no attached machine).
4. Unchanged from the Round 15 readability pass: the bundled `icml2027.sty` differs from the official kit in its version lines and in "PMLR XXX" (8 lines); the owner decisions (public repository labelled as an ICML 2027 submission during double-blind review, ethics statement for the CodeSpec ratings, ICML contribution type, AI Disclosure wording).
