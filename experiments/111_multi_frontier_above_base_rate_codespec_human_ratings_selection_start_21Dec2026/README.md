# Experiment 111: Multi-Frontier (3-Company) & Above-Base-Rate Model-Output Human-Rating Judge Selection (`CodeSpec-A` / `CodeSpec-B`)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/111_multi_frontier_above_base_rate_codespec_human_ratings_selection_start_21Dec2026/README.md>

**TLDR:** Post hoc (`\posthoc`) leak-free task-disjoint selection study (`$0.00`, `B = 1,000 × 50` splits) on two 6-class formal code-specification model-output human-rating sets (`CodeSpec-A`: 25 tasks / 100 outputs / 318 ratings; `CodeSpec-B` clean `S20`: 20 tasks / 60 outputs / 165 ratings; pooled `S45`: 45 tasks / 160 outputs / 483 ratings) across `11` judges (`4` frontier models from `3` companies + `4` API + `3` open-weight). In `All-11`, proper-score (`nRPS`) selection saves **+11.56 `[+0.16, +35.75]` sp** vs Spearman on `S45` (`m_val=28`; `+14.63` `[+2.41, +36.32]` at `m_val=22`, `+18.35` `[+7.18, +33.40]` at `m_val=12`), **+5.71 / +4.27 sp** when restricted strictly to above-base-rate (`skill > 0`) judges, and **+3.64 sp** (`S45`) / **-4.19 sp** (`CodeSpec-A`, null) / **+3.15 sp** (`CodeSpec-B`) within `Frontier-4` alone (`0` Holm-significant across 8 primary cells due to small task counts `T = 20–45`; `0` CIs `< 0`).

- **Date:** 12-21-2026
- **Status:** Complete (DONE)
- **Protocol freeze commit:** `47730f13813bb9d70e83c9b0e2d292d9a3ae187e`
- **Spend:** `$0.00` (local Mac CPU, frozen forecasts and de-identified rating histograms)

## Files
- `PROTOCOL.md` — pre-analysis protocol committed prior to scoring (`47730f1`).
- `data/codespec_items.csv`, `data/forecasts_11judges.json`, `data/provenance_sha256.json` — self-contained, double-blind-safe de-identified arrays (zero PII, zero benchmark/author names).
- `scripts/export_deidentified_data.py` & `scripts/run_exp111.py` — data exporter and leak-free task-disjoint selection runner.
- `results/exp111_results.json` & `results/exp111_summary.csv` — complete bootstrap results.
- `tests/test_exp111.py` — `pytest` suite (`3/3` passed: anonymization, simplex validity, zero task overlap across 500 splits, finite metrics).
- `results.md` — full tables, caveats, and 20-set meta-analysis sensitivity (`Exp 101c`).
