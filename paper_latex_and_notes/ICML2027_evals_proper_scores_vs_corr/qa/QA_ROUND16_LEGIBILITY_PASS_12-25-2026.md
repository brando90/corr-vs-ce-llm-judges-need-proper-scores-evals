# QA report: Round 16 legibility pass (12-25-2026)

**Verdict.** The legibility pass is complete and checked by scripts. It was **not** reviewed by a second model family. The **DO NOT SUBMIT** hold in `STATUS.md` still stands for the reasons listed there.

**Scope.** Tables and figures of the ICML 2027 paper (`paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/`), commit `6603cf5` and the follow-up commits of the same day (title-case headings in the body and the appendix, this report, the checker fix, the font-warning fix, and the two text fixes of Section 3). No experiment was run and no result changed.

**Method.** One cloud session, one model family, no sub-agents. Every check below is a deterministic script or a compiler run; the pages were also read at 200 dpi.

## 1. Results

| # | Check | Command (from the paper folder) | Result |
|---|---|---|---|
| 1 | Paper builds | `pdflatex`, `bibtex`, `pdflatex` ×2 (pdfTeX 1.40.25) | 29 pages; 0 undefined references, 0 undefined citations, 0 multiply defined labels, 0 overfull boxes, 0 BibTeX warnings, 0 font warnings |
| 2 | Page limit | page check inside `scripts/verify_numbers.py` | Section 6 starts and ends on page 8; no body text on page 9; Impact Statement and AI Disclosure Statement on page 9 |
| 3 | Numbers against result files | `python3 scripts/verify_numbers.py` | **565 checks, 0 errors** (539 before this pass, 26 new) |
| 4 | Unit tests | `python3 -m pytest -q tests` | 8 passed |
| 5 | Rendered font sizes, pages 1–8 | `python3 scripts/audit_font_sizes.py` | PASS: 18 characters below 7 pt, all math subscripts or superscripts (5,288 in commit `d59284b`: pages 2, 5, 6, 7 and 8 failed) |
| 6 | Generated files reproduce | `python3 scripts/make_tables.py`; `python3 scripts/make_phase_figure.py` | all 12 files in `generated/` and `figures/` identical after a second run |
| 7 | Fresh clone of each pushed commit (`6603cf5` and each follow-up, last `0ef34d8`; full history) | rows 1, 3, 4, 5 repeated in the clone; row 6 repeated for `0ef34d8` | same results; the text of the committed PDF equals the text of the PDF rebuilt from the committed sources |
| 8 | Lean files of Exps 119A, 122A, 125A, 127A | independent recompile and statement-against-text reading, see Section 3 | 4 of 4 files compile; 48 theorems and lemmas; standard axioms only; 28 of 28 cited statements match the paper's wording |

A clone made with `--depth 1` fails 4 tests in `tests/test_anonymous_supplement.py` because they need the Exp 114 registration commit in the history. With the full history all 8 pass.

The page check of `verify_numbers.py` read `main.aux`, a build output that is not tracked, so on a fresh clone it reported that the body exceeds 8 pages until the paper was built. It now reads the page of the Section 6 heading from the tracked PDF when `main.aux` is absent (tested with and without the file, and with a negative control in which the heading is moved to page 9).

## 2. What the pass changed, and what stayed the same

Smallest rendered text of each body float, before (commit `d59284b`) and after (picture: `qa/before_after_round16_legibility_12-25-2026.png`):

| Float | Before | After |
|---|---|---|
| Table 1 | 3.2 pt (22-row status ledger) | 8 pt (the eleven preregistered tests); ledger at 8 pt in Appendix A |
| Exp 94 and Exp 96 tables | 4.3 pt (two tables, 8 and 6 columns) | 8 pt (one table, primary cells); full tables in Appendix C |
| Figure 1 (forest) | 4.4 pt | 7 pt |
| Meta-analysis table | 5.4 pt (10 rows, 7 columns) | 7.5 pt (8 rows, 4 columns); full table in Appendix D |
| Figure 2 | 3.8–4.5 pt (two panels) | 7 pt (pool-alignment panel); the other panel is appendix Figure 3 |

Unchanged: every number, every verdict, every evidence paragraph of Sections 4.5–4.6. The rows of the status ledger and of the full meta-analysis table moved verbatim. The compact rows are written by `scripts/make_tables.py` from the same result files as the full tables.

Body text edits outside captions: (a) two cross-references to the full tables; (b) one Limitations sentence, where the list of post hoc experiment numbers became a pointer to Table 1 and the ledger, with the caveat for Exps 122–123 and 125–128 kept; (c) 13 section and subsection headings set in title case, as the ICML instructions ask; (d) one formula in Section 2 rewritten in the paper's class index (Section 3).

## 3. Lean recompile (Exps 119A, 122A, 125A, 127A)

Independent of the repository's own build records: a separate Lake project pinned to Lean 4.36.0 and Mathlib `fc4f59e5` (cache downloaded, Mathlib not rebuilt). Record: `qa/lean_recompile_round16_12-25-2026/`.

| File | Compile | Theorems and lemmas | Outside `propext`, `Classical.choice`, `Quot.sound` | `sorry` / `admit` / `axiom` / `native_decide` | Names cited in the paper's Lean table found in the file |
|---|---|---|---|---|---|
| `experiments/119_*/lean/StackingRegret119.lean` | exit 0, 0 warnings | 11 | 0 | 0 | 7 of 7 |
| `experiments/122_*/lean/SimplexArgmin122.lean` | exit 0, 0 warnings | 12 | 0 | 0 | 7 of 7 |
| `experiments/125_*/lean/BesselSpherical125.lean` | exit 0, 0 warnings | 12 | 0 | 0 | 7 of 7 |
| `experiments/127_*/lean/SingleRatingPairRPS127.lean` | exit 0, 0 warnings | 13 | 0 | 0 | 7 of 7 |

**Statement against text.** All 28 cited statements were then read against their rows in the paper's Lean table and against the Section 2 sentence that cites them: 28 of 28 match. Two edits followed: the body wrote the two-rating sample space with the Lean index (`(Fin(K+1))^2`) in a sentence that uses the paper's `K` everywhere else, now `{1, ..., K}^2`; and the appendix sentence that calls the Spherical score strictly proper now cites Gneiting and Raftery (2007), because Lean proves properness only. Table of all 28 statements and five scope notes: `qa/lean_recompile_round16_12-25-2026/STATEMENT_SCOPE_AUDIT_12-25-2026.md`. One model read the statements; there was no second reviewer.

## 4. Findings

1. **Fixed (major, format).** Five body floats were below a legible size; the ICML instructions ask for legible tables and figures. Fixed as in Section 2; guard checks now fail if a body float is scaled, uses `\tiny` or a `\fontsize` below 7 pt, or if negative `\vspace` returns.
2. **Fixed (major, format).** The body used 6 negative `\vspace` commands; the ICML instructions forbid reducing vertical space. All removed.
3. **Fixed (minor, layout).** All appendix tables were printed after the last page of appendix text. Each is now at or just after its paragraph.
4. **Fixed (minor, format).** Section and subsection headings were in sentence case; all are now in title case (13 in the body and the first two appendix sections, 17 in Appendix D). After the Appendix D change the PDF differs from the previous build only in the letter case of those 17 titles; pages 1–9 are identical.
5. **Open (minor).** Two lists set `\itemsep` and `\parskip` to 0–1 pt. Default spacing costs about 6 body lines.
6. **Open (owner decision).** The body is full to the last line of page 8. Moving item 5 of Section 4.6 (exploratory audits) to Appendix D would free about 30 lines.
7. **Fixed (cosmetic).** Two font-shape warnings in the appendix (`\posthoc` inside `\emph`; Times has no italic small capitals). `\prereg` and `\posthoc` are now wrapped in `\textup`; the print is unchanged and the log has no font warning.
8. **Fixed (minor, notation).** Section 2 used the Lean class index in one formula of a sentence written in the paper's index; fixed (Section 3 above).
9. **Not done.** Review by a second model family.
