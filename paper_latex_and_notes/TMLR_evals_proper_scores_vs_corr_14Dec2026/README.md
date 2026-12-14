# TMLR draft: correlation cannot certify an LLM judge; proper-score selection in miscalibrated judge pools (14 Dec 2026)

Scoped evals paper draft (TMLR style, single author). Sources only; this folder does not touch the ICML memo or the AAAI paper.

- `main.tex`: entry point; `sections/`: text; `refs.bib`: references (memo entries reused plus new, each checked against its publisher or arXiv page).
- `scripts/make_tables.py`: regenerates **every** table, the TikZ figure and `generated/numbers.json` from the committed results in `experiments/92_*`, `93_*`, `94_*`, `96_*`, `97_*`. Tables are read by `main.tex` from `generated/`.
- Build: `python3 scripts/make_tables.py && latexmk -pdf main.tex` (needs `tmlr.sty`/`tmlr.bst`, included, and TikZ).

Status of claims: see Table 1 in the paper (preregistered vs post hoc).
