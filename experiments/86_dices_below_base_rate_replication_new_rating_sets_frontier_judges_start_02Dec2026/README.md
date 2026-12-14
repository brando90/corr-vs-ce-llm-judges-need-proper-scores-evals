# Experiment 86: does the DICES below-base-rate finding replicate on new human-rating sets? | start 12-02-2026

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/86_dices_below_base_rate_replication_new_rating_sets_frontier_judges_start_02Dec2026/README.md>

**TLDR:** Status: DONE (12-13-2026). Preregistered H1 verdict: **mixed**. The DICES below-base-rate finding replicates on 1 of 4 new sets (Wikipedia Toxicity: 3 of 5 judges below the base rate, Holm-significant, with Pearson 0.75 to 0.83). On MHS, POPQUORN and MD-Agreement all judges beat the base rate. Calibration lifts all 20 cells above the base rate. Task PPCI-25. Run by Grok Bot for Brando Miranda. API spend USD 18.54 (ledger).

**Question.** On DICES-350, four of five frontier judges agreed with the human majority on 80-82% of items yet scored below the marginal base rate in raw normalized-RPS skill (Exp 46). Does that hold on four other public multi-rater safety-type sets: Measuring Hate Speech, Wikipedia Talk Toxicity, POPQUORN offensiveness and LeWiDi MD-Agreement?

| File | What |
|---|---|
| `PROTOCOL.md` | preregistration, committed `d0a9773` before any judge call |
| `AMENDMENT_01.md` | changes after preregistration QA and a label-free pilot, before any label join |
| `requests.jsonl`, `manifest.json` | 1,331 label-free requests and source hashes |
| `scripts/prepare.py`, `scripts/run_judges.py`, `scripts/analyze.py` | sample + prompts, gateway runner with spend ledger, analysis |
| `api/` | panel config, forecasts, receipts, spend ledger |
| `qa/` | raw mega-QA reviews |

## Decision log (decisions put to frontier models, majority followed)

Reviewers: GPT (Codex CLI, `codex exec`, read-only), Gemini (Antigravity `agy -p`, plan mode), Claude Opus 5.5 (Stanford gateway API, because the Claude CLI hit its usage limit). Grok: not available (Grok Build free-tier limit reached on 12-02-2026). Raw texts in `qa/`.

| decision | GPT | Gemini | Claude | outcome |
|---|---|---|---|---|
| D1 four datasets | KEEP | KEEP | KEEP (no objection) | keep |
| D2/E1 H1 rule (>=3/5 judges with raw skill CI < 0) vs also requiring top-1 >= 0.80 | first CHANGE (add top-1 >= 0.80), round 2 KEEP | KEEP | KEEP + descriptive top-1 vs marginal-mode | keep; add descriptive comparator |
| D3 200 items per set | KEEP | CHANGE (350; all 281 MHS) | CHANGE (same) | change: 1,331 items |
| D4 pooled-count base and calibrator | KEEP + equal-item sensitivity | CHANGE (equal items primary) | KEEP + equal-item sensitivity | keep; add sensitivity |
| D5 invalid -> uniform, 10% flag | KEEP | CHANGE (5% flag, refusals logged, common-valid sensitivity) | CHANGE (same) | change |
| E2 DeepSeek truncation | (a) keep 2,048 + re-query secondary | (not asked) | (a) | keep 2,048; re-query secondary |
| E3 multiplicity | (a) Holm secondary | (not asked) | (a), p = share of draws with skill >= 0 | Holm secondary |
| E4 implementation fixes | accept | (bugs raised in round 1) | accept | accept all |

## Results (analysis run 12-11-2026 on the frozen forecasts of commit `c30cec0`; rerun and committed 12-13-2026)

The analysis ran once, with `scripts/analyze.py` exactly as frozen in Amendment 01 (CPU, no model calls). The 12-13-2026 rerun (`python scripts/analyze.py <labels.json> api/forecasts results`) gave a `results/results.json` identical in all 2,861 values to the 12-11 output. `scripts/make_table.py` writes `results/primary_table.csv`. Every interval is a 95% item-bootstrap percentile interval with 4,000 draws, where items are the resampled clusters. Skill is raw or 5-fold cross-fitted calibrated nRPS skill over the cross-fitted pooled human base rate.

**Verdict (preregistered rule): mixed. The DICES below-base-rate finding replicates on 1 of 4 sets.**

| set | items | raters per item (mean) | judges with raw-skill CI below 0 (H1) | raw skill range over 5 judges | calibrated skill range | Pearson range | H1 |
|---|---|---|---|---|---|---|---|
| Measuring Hate Speech | 281 | 157.6 | 0 | +0.23 to +0.38 | +0.34 to +0.41 | 0.69 to 0.78 | does not replicate |
| Wikipedia Talk Toxicity | 350 | 10.0 | **3** (Kimi, GLM, DeepSeek; Holm-significant) | -0.45 to +0.01 | +0.15 to +0.19 | 0.75 to 0.83 | **replicates** |
| POPQUORN offensiveness | 350 | 8.7 | 0 | +0.09 to +0.17 | +0.17 to +0.18 | 0.79 to 0.81 | does not replicate |
| LeWiDi MD-Agreement | 350 | 5.0 | 0 | +0.17 to +0.22 | +0.21 to +0.25 | 0.65 to 0.72 | does not replicate |

- **H1 (primary):** replicates on Wikipedia Toxicity only. Kimi K3 scores -0.167 [-0.252, -0.092], GLM 5.3 -0.133 [-0.224, -0.054] and DeepSeek V4.1 Flash -0.451 [-0.570, -0.341]. GPT-6 Astra (-0.046 [-0.117, +0.021]) and Claude Opus 5.5 (+0.013 [-0.052, +0.072]) are not distinguishable from the base rate. Overall: **mixed** (1 of 4 sets; broad replication needed 3).
- **H2 (correlation hides it):** holds on the one set where H1 replicates. The below-base judges have a median Pearson of 0.77, and their Spearman is 0.63 to 0.68. Their top-1 agreement with the human mode (0.35 to 0.51) is also *below* the 0.59 of the marginal-mode forecast.
- **H3 (calibration remedy):** holds on all 4 sets. All 20 judge-set cells have calibrated skill with a CI entirely above 0.
- **H4 (level bias, descriptive):** on Wikipedia Toxicity all 5 judges put *more* mass on the toxic categories than humans do, so they over-call toxicity. On POPQUORN, 4 of 5 judges put less mass on the offensive categories than humans, and on MD-Agreement all 5 do. On MHS, 0 of 5 do.
- **Sensitivities** (exclude invalid outputs, common valid items, equal-item weights, truncation re-query): the H1 to H3 verdicts are the same in every read. No cell exceeds the 5% invalid flag.

**What this means for the paper.** Being below the base rate is not universal. It appeared on DICES and on Wikipedia Toxicity, and not on three sets where judges beat the base rate. Every claim that a judge falls below the base rate should be stated per set. The robust pattern is the dissociation: on Wikipedia Toxicity, correlations of 0.75 to 0.83 sit beside negative proper skill. A proper score detects this and correlation cannot. Calibration fixes it on every set. Pooled synthesis, agreement strata and the selection test: Experiment 92.

## Spend

Ledger `api/spend_ledger.jsonl` (configured list rates; open models at the 1.4/4.4 stand-in). Cap USD 150. Total: **USD 18.54** (`cum_usd_est` of the last ledger row, 6,883 calls, list-rate estimate). The analysis and the 12-13 rerun are CPU only, USD 0.
