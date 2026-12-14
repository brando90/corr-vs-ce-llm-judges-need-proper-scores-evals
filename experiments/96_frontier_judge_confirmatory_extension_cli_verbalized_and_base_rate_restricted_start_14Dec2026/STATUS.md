# Exp 96 STATUS (updated 14 Dec 2026, 1:40 AM PST)

DONE
- PROTOCOL.md (a34e7fd); subset 4 x 300 seed 96 + scripts (c5f68a8).
- Plan QA, Cursor grok-4.5-high: GO-AFTER-FIXES (qa/plan_review_cursor_12-14-2026.txt). Fixes filed in AMENDMENT_01.md before any scoring.

RUNNING
- Mac: Codex elicitation, nohup python3 elicit_cli.py (dir ~/agent-tools/cevc96, output out/codex.jsonl, log codex_run.log). Resumable: rerun the same command.
- (finished) Part D on SNAP: results_partD_dynasent_r1/ r2/ and results_partD_combined.json (scripts/combine_partD.py). R1 n100 raw: vs Spearman +4.48 [2.26, 6.82], vs Pearson +3.71 [1.71, 5.67], Holm-2 p 0.004; R2: -0.77 [-3.04, 1.76] and -0.52 [-2.38, 1.27], n.s. Descriptive only.
- Mac PID 17380 (Exp 94 Gemini results review, scheduled about 3:30 AM).

NEXT
1. When Codex finishes: gate check (>= 95% valid per set, model pin in raw files), build forecasts dir (uniform fill), copy codex.jsonl to SNAP.
2. Gemini agy elicitation after about 3:10 AM if quota allows.
3. Run H4f (7 open-weight + usable frontier) and the open-weight-only arm on the subset with run_exp96.py --items subset96.jsonl.
4. Combine Part D (Holm over 2 sets), README, results QA.
