# Experiment 96 PROTOCOL (preregistration): frontier-judge extension of Exp 94's frozen H4 rule, plus a base-rate-restricted descriptive check | 12-14-2026

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/96_frontier_judge_confirmatory_extension_cli_verbalized_and_base_rate_restricted_start_14Dec2026/PROTOCOL.md>

Written and committed before any frontier forecast exists. Run by Grok Bot for Brando Miranda. USD 0: only Brando's own subscription CLIs, no paid API calls, no Cursor cloud credits.

## Why
Exp 94 confirmed H4 (proper-score selection beats Spearman and Pearson selection for as-is deployment) with 1.5B-27B open-weight judges, most of them below the human base rate. The open question is whether the result survives when better, frontier judges are in the candidate pool.

## Frontier judges reachable tonight (quota-limited)
- **Codex CLI, gpt-6.3-astra** (`codex exec`, reasoning effort low to save quota).
- **Gemini via agy, gemini-4-carbon** (low effort), only after its quota resets (about 03:10 PST). It is used if it completes.
- **Claude Code** is unavailable: weekly limit hit at 01:27 PST, resets 23:00. Not used.

## Items
A fixed random subset of the Exp 94 items: **300 per set** (Humicroedit, SBIC, DynaSent R1, DynaSent R2), 1,200 in total. They are drawn with `numpy.random.default_rng(96)` without replacement within each set (`scripts/make_subset.py`). The labels and set definitions are Exp 94's.

## Elicitation (verbalized distributions)
CLIs return text, not token probabilities. Each call gets 30 items of one set, with the same rubric as Exp 94's prompt, and asks for a JSON list `[{"id": ..., "p": [p_0, ..., p_{K-1}]}]` with probabilities over the K labels that sum to 1. DynaSent uses the 4 options, collapsed to 3 as in Exp 94.
- **Parse rule:** an item is valid if p has K finite non-negative numbers whose sum is in [0.98, 1.02]. It is then renormalized.
- Invalid or missing items in a batch are retried once, in a new call.
- **Gate:** a judge is usable on a set only if at least 95% of that set's items are valid. Remaining invalid items get the uniform forecast, which is logged and penalizes the judge.
- **Stop rule:** if no frontier judge passes the gate on at least 3 sets, the frontier part stops and is reported as "elicitation not usable". Nothing is improvised.

## Primary (H4f): Exp 94's frozen rule, with the candidate pool = the 7 Exp 94 open-weight judges + every usable frontier judge
- Analysis: Exp 94 `run_exp94.py` as amended (AMENDMENT_02), changed only in the judge list and the item subset.
  - 1,000 item-clustered replicates x 50 splits; n = 100 (primary) and n = 25.
  - With 300 items per set, the pool half has about 95 distinct items per replicate, so "n = 100" uses about 95. The per-set minimum is logged.
  - Raw nRPS target, two-sided p with the +1 floor, Holm over the 4 sets.
- **CONFIRMED vs comparator c:** at least 3 of 4 sets Holm-significant for proper selection, covering all 3 families, and none significant the other way.
- **REFUTED vs c:** at least 1 set significant the other way, or in at least 3 of 4 sets the 95% upper bound is below +1 point.
- **INCONCLUSIVE vs c:** otherwise. The overall labels are symmetric, as in Exp 94 AMENDMENT_02.
- If a frontier judge is usable on only some sets, it joins the pool on those sets only.

## Secondary
1. **Frontier-only pool**, if at least 2 frontier judges are usable on a set (same rule; reported per set).
2. **Same subset, open-weight pool only.** This separates the effect of the smaller subset from the effect of adding frontier judges.
3. Descriptive raw skill and Spearman per judge, n = 25, and TVD.

## Part D (descriptive, seen data, not confirmatory): Exp 94 rule restricted to judges that beat the human base rate
On the full Exp 94 items, keep in each set only the judges whose full-set raw nRPS skill point estimate is above 0 (from Exp 94 `part1_cells.csv`).
- That leaves DynaSent R1 (Gemma-3-12B, Qwen2.5-7B, Phi-3.5-mini, Mistral-7B, Gemma-3-27B) and DynaSent R2 (Llama-3.1-8B, Gemma-3-12B, Qwen2.5-7B, Gemma-3-27B).
- SBIC has 1 such judge and Humicroedit has none, so they are skipped.
- Same replicate settings, Holm over the 2 remaining sets. This is labelled descriptive, because the restriction uses already-seen Exp 94 results.

## QA
Cursor CLI (and Gemini via agy if its quota allows) review this plan before any frontier forecast is scored, and the results before the README verdict is final.
