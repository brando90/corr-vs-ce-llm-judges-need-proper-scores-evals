# Changelog: Round 16 legibility pass (12-25-2026)

Paper: `paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/main.pdf` (29 pages; main body 8 pages).

1. Table 1 now shows the eleven preregistered tests with verdict and result (8 pt). The 22-row status ledger moved unchanged to Appendix A (Table 4).
2. The Exp 94 and Exp 96 tables are one table with the primary cells (8 pt). The full tables are Tables 7 and 8 in Appendix C.
3. The meta-analysis table shows 8 rows and 4 columns (7.5 pt). The full table is Table 11 in Appendix D.
4. Figure 1 (forest) and Figure 2 (pool alignment against gain) are drawn at final size with 7 pt text. The dispersion and recalibration bars are appendix Figure 3.
5. Removed from the body: 6 `\resizebox` and 6 negative `\vspace` commands.
6. Appendix tables now sit next to their text; the extra result tables have their own section (Appendix C); the stress-test appendix is D.
7. Section and subsection headings are in title case (body and appendix).
8. One Limitations sentence shortened (pointer to Table 1 and the ledger; caveat for Exps 122–123 and 125–128 kept).
9. `scripts/verify_numbers.py`: 565 checks, 0 errors (26 new guard checks). New `scripts/audit_font_sizes.py`.
10. Characters below 7 pt on pages 1–8: 5,288 before, 18 after (math subscripts and superscripts).
11. Lean files of Exps 119A, 122A, 125A and 127A recompiled independently: 48 theorems and lemmas, standard axioms only (`qa/lean_recompile_round16_12-25-2026/`). The 28 cited statements were read against the paper's wording: 28 of 28 match.
12. Section 2: the two-rating sample space is written `{1, ..., K}^2` (was `(Fin(K+1))^2`, the Lean index, in a sentence that uses the paper's `K`).
13. Appendix D: the sentence that calls the Spherical score strictly proper cites Gneiting and Raftery (2007); Lean checks properness only.
14. `scripts/verify_numbers.py` passes on a fresh clone before any build (its page check reads the tracked PDF when `main.aux` is absent).
15. The build log has no font warning (`\prereg` and `\posthoc` wrapped in `\textup`; the print is unchanged).

No experiment was run. No number, verdict or evidence result changed.
