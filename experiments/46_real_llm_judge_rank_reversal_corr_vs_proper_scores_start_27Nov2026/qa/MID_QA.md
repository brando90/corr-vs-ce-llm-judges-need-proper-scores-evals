# Experiment 46 mid QA (medium depth), 30 Nov 2026 Pacific

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/46_real_llm_judge_rank_reversal_corr_vs_proper_scores_start_27Nov2026/qa/MID_QA.md>

Medium-depth QA of the completed local llama.cpp panel, not a full multi-model gauntlet. Scripted checks: `qa/forecast_qa.json` (row counts, distributions, prefix integrity) and an identical B = 4,000 rerun (`REPRODUCE PASS`). No second-model review: Claude/Codex subscription credits are excluded, and a shared Cursor/Grok Ultra pass was not started (Round Robin tracker was not edited).

## Scope

- Forecast jsonl in `localjudges/` (12 cells, 11,880 rows).
- `scripts/analyze_rank_reversal.py` outputs in `results_complete/`, compared to a second run with the same seeds.
- Directional consistency with the frozen frontier panel in `results/` and with [ERRATUM_11-27-2026.md](../ERRATUM_11-27-2026.md).
- Labels SHA-256 `0e0994a258f37e695925a0c164d42fedb6195e6e827cbfd21ade5417ccff31d4` (2,350 ids). SummEval npz SHA-256 match the frozen Experiment 23 values (consistency `bbd81648…d7d0`, relevance `e1f60c10…d7cdf`).

## Findings

### Critical

None.

### Major

1. **Llama-3.2-1B verbalized is a complete parse failure.** Invalid rate 1.000 on all five ChaosNLI/DICES sets (750/750). Completions are reasoning text without a JSON block, cut off at the protocol's 64-token cap (288 unique prefixes). Every row is the uniform fallback. Pearson and Spearman are undefined. **Do not treat this cell as a verbalized forecast, and do not treat any reversal that depends on it as evidence.** The QA script flagged this as minor ("known risk"); mid QA raises it to major because the cell has no valid verbalized content.

### Minor

1. **Qwen2.5-0.5B verbalized invalid rate 0.440 overall**, and ≥ 0.4 on SNLI (0.607), MNLI (0.520), DICES-350 (0.473), and DICES-990 (0.600). Invalid rows are uniform. The interim README already noted this; it is unchanged (this jsonl was already on `main`).
2. **Other elevated verbalized invalid rates:** Llama-3.2-3B 0.129 overall (DICES-350 0.380, DICES-990 0.260); Qwen2.5-3B 0.091 (DICES-350 0.187, DICES-990 0.220); Gemma-2-2B 0.027; Qwen2.5-1.5B 0.036. Native invalid rate is 0.000 for every model, including SummEval.
3. **Qwen2.5-0.5B verbalized on alphaNLI** has invalid rate 0 but undefined Pearson and skill +0.002: a valid, nearly constant forecast, not a parse failure.
4. **Holm floor on the 17-judge panel.** With 680 cells, B = 4,000 cannot produce Holm p < 0.05 (floor ≈ 0.340), and B = 20,000 still cannot (floor ≈ 0.068). Zero significant reversals and zero significant S differences on this panel are therefore uninformative. The SummEval (42) and frontier (50) panels can reach significance.
5. **`judge_skill_ci_all.json` scores G-Eval on 1,600 items**, while the reversal panel correctly uses the frozen 240-item subset. Use `judge_scores.csv` (n = 240) for panel comparisons. Subset vs full-set G-Eval point skill: consistency −1.778 vs −1.815; relevance −0.598 vs −0.460.
6. Several verbalized locals have **negative Pearson** on SNLI/MNLI (for example Gemma-2-2B verbalized SNLI −0.367). That is a performance result, not a schema error.

### Pass

- Expected row counts: 1,230 native (150 × 5 + 240 × 2) and 750 verbalized (150 × 5) in every cell; 11,880 total.
- Frozen subset coverage is complete; no duplicate ids; no subset ids missing from `labels.json`.
- Written forecasts are valid distributions: 0 wrong-K, 0 non-finite, 0 negative, 0 valid rows whose probabilities are not close to 1.
- Prefix integrity against committed interim files: Qwen2.5-0.5B native first 803 rows identical; Llama-3.2-1B native first 750 rows identical.
- B = 4,000 analysis rerun: `REPRODUCE PASS` (summary, scores, reversals, and pairwise files match).
- Frontier panel reproduces the published interim exactly: raw Pearson 0 / Spearman 2 / top-1 0 / kappa 0 (point 6 / 10 / 12 / 12); calibrated 0 / 0 / 0 / 0 (point 3 / 2 / 9 / 7). Valid-only raw Spearman drops from 2 to 1, as in the interim README. This is consistent with the erratum (Pearson null; Spearman secondary).
- SummEval comparisons use n = 240 for G-Eval and for every local native judge (same items).

## What was not done

- No second-model adversarial review.
- No edit of the frozen analysis script (no extra local-only panel). The Holm limitation is reported rather than worked around.
- Amendment A2 (API panel) was not run ($0, no gateway key used).
- B = 20,000 sensitivity finished 10:28:56 AM PT, 30 Nov 2026: reversal counts match B = 4,000 on every panel (frontier 0/2/0/0 raw, SummEval 2/2/0/0 raw, 17-judge panel 0/0/0/0). Holm p-values are sharper and are reported in [results.md](../results.md). The 17-judge panel remains uninformative (floor ≈ 0.068).
