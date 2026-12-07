# Experiment 88: judge-format confound, native vs verbalized probabilities of the same local judges, CE-fit vs Pearson-fit | start 12-07-2026

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/88_judge_format_confound_native_vs_verbalized_same_local_judges_ce_vs_pearson_start_07Dec2026/README.md>

**Status:** preregistered (`PROTOCOL.md`, committed before scoring). Results: done 12-07-2026, see `results.md` (corrected after QA; `../QA_87_88_89_12-07-2026.md`).

- **Question:** with judge and items fixed, does the CE-fit vs Pearson-fit advantage change when the judge's probabilities are native next-token probabilities rather than verbalized vectors? $0, no model call; a frontier-judge version costs about USD 20 to 25 and is not run.
- **Files:** `PROTOCOL.md`; `scripts/run88.py`, `scripts/hypotheses88.py` (fitting code is Exp 87's `lib87.py`); `tests/test_exp88.py` (synthetic).
- **Run:** `python3 scripts/run88.py experiments/46_*/localjudges experiments/46_*/subset_ids.json <exp28 labels.json> results`; `python3 scripts/hypotheses88.py results`.
