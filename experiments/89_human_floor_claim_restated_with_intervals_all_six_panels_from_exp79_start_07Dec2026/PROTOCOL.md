# Experiment 89 protocol (12-07-2026, written before the restatement script is run)

**TLDR:** Restate Exp 79's human-floor claim (H79-3) with a 95% interval on **every one of the six panels and against both floors** (leave-one-vote-out, LOVO, and the unbiased U-statistic Bayes floor), instead of the point estimates and the LOVO-only headline. It is a restatement of stored Exp 79 output: no model call, no new fit, $0. Written by ub9sc (ultimate brando9 scalable coworker, the assistant `ultimate_brando9`) for Brando Miranda, task AT-3854 item 3 of the four next experiments; code by Claude Code (headless, claude-sonnet-5-5); numbers come from `scripts/restate89.py` on CPU.

## Why

Exp 79's `results.md` Section 5 reports CE closing at least 75% of the uniform-to-LOVO gap on 4 of 6 panels (missing on MNLI-m 0.651 and DICES-350 0.671) and notes HelpSteer2's 0.924 against LOVO is 0.573 against the unbiased floor, but the table shows an interval only for LOVO, none for the unbiased floor, and the 4-of-6 count is a point-estimate count. A claim "CE gets within 25% of the human floor" needs the interval and the floor named. The stored output (`closure_vs_bayes_lo/hi`) already has the unbiased-floor intervals.

## Inputs (pinned, SHA-256)

| file | SHA-256 |
|---|---|
| `experiments/79_*/results/h79_3_closure.csv` | 974c40a2a86ce7e7251dab45d2871942c22880389f7bebe9595981e7301fcf16 |
| `experiments/89_*/scripts/restate89.py` | 3665c03e2ac93a0153092d54515cc3fbd5ccb407c01032e0c0ab6803f6b5e5c6 |

Panels (Exp 79 choice, unchanged): SNLI (Claude Opus 5.5, N=477), MNLI-m (GPT-6 Astra, 480), alphaNLI (GPT-6 Astra, 320), DICES-350 (Claude Opus 5.5, 280), DICES-990 (Claude Opus 5.5, 320) and HelpSteer2 (Qwen3-4B LoRA, 8,192), each the judge with the lowest CE-selected test score at N_max (a selection that makes closures optimistic, stated in Exp 79). Closure = (uniform score minus method score) divided by (uniform score minus floor); primary score Brier on the K = 3 NLI sets and alphaNLI, normalized RPS on DICES and HelpSteer2. Intervals are Exp 79's stored bootstrap intervals (item or group clustered; for the Exp 28 panels they are conditional on the 200 training draws per fold, as Exp 79 caveat 1 says).

## Rules (fixed now)

- **Integrity:** the stored closure of every row must equal (uniform - score) / (uniform - floor) to within 1e-6, else stop and report.
- **CE status per panel and floor:** `reached` if the interval's lower end is at least 0.75; `missed` if the upper end is below 0.75; otherwise `unresolved`.
- **Raw Pearson on the three ordinal panels (DICES-350, DICES-990, HelpSteer2):** `below` if the upper end is below 0.55, `above` if the lower end is at least 0.55, otherwise `unresolved`.
- **Restated claim:** "CE closes at least 75% of the gap on k of 6 panels", stated separately for LOVO and for the unbiased floor, with k counting only `reached`, and `unresolved` and `missed` counts beside it. The old 4-of-6 (LOVO) wording is replaced by this.
- **Prior (from reading Exp 79's table, before this script):** LOVO reached 4, missed 2 (MNLI-m, DICES-350); unbiased floor reached 3 or 4, missed MNLI-m, DICES-350 and HelpSteer2.

## Limits

No new data, so this restatement inherits every Exp 79 caveat: judge chosen at N_max by lowest test score (closures optimistic); HelpSteer2 votes per item are few (median 3), so LOVO is biased there; the Exp 28 intervals are conditional on the training draws; the CE floor itself is unidentified (Exp 79 caveat 8); the LoRA row uses a different training design. A sensitivity over the judge choice was not run.
