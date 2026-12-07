# Experiment 86: does the DICES below-base-rate finding replicate on new human-rating sets? | start 12-02-2026

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/86_dices_below_base_rate_replication_new_rating_sets_frontier_judges_start_02Dec2026/README.md>

**TLDR:** Status: RUNNING (results section filled in when the run finishes). Task PPCI-25. Run by Grok Bot for Brando Miranda.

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

## Spend

Ledger `api/spend_ledger.jsonl` (configured list rates; open models at the 1.4/4.4 stand-in). Cap USD 150.
