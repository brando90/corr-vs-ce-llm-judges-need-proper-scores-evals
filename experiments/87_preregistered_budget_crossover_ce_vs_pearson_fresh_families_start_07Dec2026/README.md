# Experiment 87: preregistered rating-budget crossover of CE-fit vs Pearson-fit vs Pearson-then-calibrate on fresh task families | start 12-07-2026

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/87_preregistered_budget_crossover_ce_vs_pearson_fresh_families_start_07Dec2026/README.md>

**Status:** preregistered (`PROTOCOL.md`, committed before any label join). Results: done 12-07-2026, see `results.md` (corrected after QA; `../QA_87_88_89_12-07-2026.md`).

- **Question:** on four families nothing earlier used (Measuring Hate Speech, Wikipedia Toxicity, POPQUORN, MD-Agreement) and five frozen frontier judges ($0, no new judge call), does CE-fit beat Pearson-fit and Pearson-then-calibrate on held-out RPS at N = 8 to 512 ratings, and where does the advantage end?
- **Files:** `PROTOCOL.md`; `scripts/lib87.py` (copy of Exp 28 `lib28.py`, three documented changes), `scripts/fetch87.py`, `scripts/run87.py`, `scripts/hypotheses87.py`; `tests/test_exp87.py` (synthetic parity tests).
- **Run:** `python3 scripts/fetch87.py <repo> <raw_dir>`; build labels with `experiments/86_*/scripts/prepare.py <raw_dir> <out_dir>` (writes `<raw_dir>/labels.json`, must reproduce the Exp 86 `requests.jsonl` hash); `python3 scripts/run87.py experiments/86_*/api/forecasts <raw_dir>/labels.json results`; `python3 scripts/hypotheses87.py results`.
