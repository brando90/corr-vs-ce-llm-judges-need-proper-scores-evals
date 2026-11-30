# Memo QA and derivation review, 30 Nov 2026

Scope: `memo_11-25-2026.tex` and its `sections/`, rebuilt from the sources on main at 259b774. The deposited v1 in `deposit/` (DOI 10.25740/pr787bn6444) is untouched and still byte-fixed; the main-folder PDF is now a revised version and differs from v1.

## Derivation sources
- **In (already on main since 25-26 Nov):** Appendix B (`sections/B_moments.tex`): tower-property factorization of Corr, Pinsker-based bounds on moment and variance error, Vandermonde argument, exponential-family moment matching, logit gradients, Pearson as squared error, exact finite-sample threshold example.
- **In (this pass):** precision fixes in Appendix B: scope of the correlation, the population-limit and forecast-class condition on every "CE constrains all moments" statement, constant for the variance bound, basis dependence of the Vandermonde condition number (5.77e4 raw nodes, 4.92e3 scaled nodes, recomputed), Brier and RPS optimum, the exact squared-error identity for Pearson, tie-breaking cases of the threshold example (1/3 < pi < 3/4 when the tie goes to the more frequent spread), and a limits paragraph (K = 2, restricted classes, finite-N reversals in exp 28: 25 of 325 cells, 19 significant).
- **In (this pass):** the two correlation figures of the Claude artifact (experiments 06 and 08), byte-identical PNGs, added to Appendix C with adapted captions.
- **Not copied:** the artifact's HTML layout and prose; its text was already covered by Appendix B and the main text. The zip is kept in `artifact_source/`.

## Artifact numbers vs repo
No mismatch found: every number in the artifact brief matched the repo result files and the memo tables.

## Writing QA (about 60 edits)
Defined acronyms at first use (CE, LoRA, NLI, SNLI, MNLI-matched, alphaNLI, Brier, SE, L-BFGS-B, REML, SLSQP, USR); fixed notation clashes (`p` vs `\tilde q`, P vs p); corrected the "ten with five" to "twenty with five"; exp 20 attribution; exp 21 judge labels; "21 of 25 ... significantly worse in 17" in limits; added experiments 11 and 15 to the artifact-reuse lists; caption takeaways on E and F tables; replaced "unfitted judge" with "raw forecast"; consistent "humans" for raters.

## Sundial
The Sundial workspace compiled the sources cleanly. Its AI, claim and stale modules need an account token and returned 401 on an anonymous workspace, so the QA is the compile plus full reader passes over every section.

## Build
`latexmk -pdf memo_11-25-2026.tex`: 43 pages (was 40), 0 undefined references or citations.
