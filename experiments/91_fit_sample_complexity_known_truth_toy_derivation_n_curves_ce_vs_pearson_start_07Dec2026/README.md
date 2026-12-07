# Experiment 91 (12-07-2026): fit-side sample complexity, known-truth toy, derivation, N curves (CE-fit vs correlation-fit)

Question (Brando's capture line, 11-27-2026 notebook Day 5: "Corr vs CE: +1 ex. to the synthetic/toy examples; -> theoretical derivation; -> empirics & sample complexity, N; ~ scaling laws"): how does the error of a CE-fit and of a correlation-fit fall with the number of ratings N, in a world where the truth is known exactly?

- Results: [`results.md`](results.md) (bottom line first; harness `claude-sonnet-5-5` in Claude Code, CPU, no LLM judge).
- Pre-registration: [`PROTOCOL.md`](PROTOCOL.md), [`AMENDMENT_01_12-07-2026.md`](AMENDMENT_01_12-07-2026.md), [`AMENDMENT_02_12-07-2026.md`](AMENDMENT_02_12-07-2026.md); committed before the full run.
- Derivation (typeset PDF, 6 pages): [`derivation/derivation91.pdf`](derivation/derivation91.pdf).
- Code: `scripts/toy91.py` (simulation), `scripts/theory91.py` (closed-form constants), `scripts/analyze91.py` (curves, fits, hypotheses, figures), `scripts/partB91.py` (Exp 87 refits), `scripts/dollars91.py`, `scripts/diag91.py`; `tests/test_exp91.py`.
- Reproduce: `python3 scripts/toy91.py results/raw_exp91_seeds1000_1199.csv --seeds 200 --seed0 1000 --procs 24`, then `python3 scripts/analyze91.py results/raw_exp91_seeds1000_1199.csv results --boot 500` (about 45 minutes on one core), `scripts/diag91.py`, `scripts/dollars91.py`.
- Reviews: `qa/` (plan reviews 1 and 2, result review).
- Division of work: Exp 90 (Grok Bot) covers the selection side (how many labelled items a ruler needs); this experiment covers the fit side.
