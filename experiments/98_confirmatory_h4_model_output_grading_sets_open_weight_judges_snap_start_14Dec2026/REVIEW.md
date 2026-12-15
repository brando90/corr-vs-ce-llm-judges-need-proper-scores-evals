# Exp 98 draft v0: review (14 Dec 2026)

Reviewer: Claude Code (headless worker for ub9sc), claude-sonnet-5-5. Read PROTOCOL.md whole and checked it against Exp 94 and 96 on main. No data fetched, nothing run.

Verdict: **GO-AFTER-FIXES.** Commit as DRAFT v0 (done); do not run until items 1-4 are settled and a dated freeze note exists.

## Checked and correct
- The seven-judge pool equals `JUDGES` in Exp 94's `scripts/run_exp94.py` (lines 20-22, gemma-3-27b added by Exp 94 Amendment 02).
- The +1.0 RPS-skill-point margin and the REFUTED wording are inherited from Exp 94 `PROTOCOL.md` (line 51); 1,000 replicates x 50 splits matches Exp 94's 50,000 draws.
- Arithmetic: 519 prompts -> 103 pilot / 416 analysis; 100 articles -> 20/80; 80 questions -> 16/64; 1,038 + 1,600 + 1,814 = 4,452 tasks; 4,452 x 7 = 31,164 forecasts.
- Exp 96 Amendment 02 defines no quantitative dominance threshold (no match for "dominan" or "threshold"), so the draft's claim that the rule is new is right.

## Needs a decision before freeze
1. **The pilot dominance gate is untested on these sets, and is a new threshold.** In Exp 94 with this same pool, at n=100 the Spearman and Pearson selectors picked the RPS-best judge in only 6-25% of draws across the four sets (`results/part3_selection.csv`, `share_oracle_raw_A` and `_AP`), so that pool was not dominated there. Whether it is dominated on HelpSteer2, SummEval and MT-Bench is unknown: the gate (one judge best on RPS, Spearman and Pearson in at least 90% of pilot draws, on all three sets) may stop the experiment as INCONCLUSIVE before confirmatory scoring. Decide now whether that outcome is acceptable. The 90% threshold has no validation.
2. **SummEval is not a modern chat-LLM set** (the draft says so). Decide whether "raters grade model outputs" is the scope, or replace it before freeze; the draft forbids a silent swap after.
3. **Data and licences are unverified.** HelpSteer2 files at the pinned revision, SummEval annotations and the MT-Bench human parquet are not fetched; the SummEval and MT-Bench terms are UNVERIFIED. Readiness fails if any join fails.
4. **Wrapper is untested.** Section 7's five overrides (source-group IDs, CE postprocessor, one-Holm-family of six tests) need deterministic tests passing before registration.

## Smaller points
- Six Holm tests across three sets is stricter than Exp 94's per-comparator families; keep, but say it lowers power. No power estimate exists (draft says so).
- Only 80 SummEval and 64 MT-Bench independent source groups, so intervals will be wide.
- The Codex secondary stays secondary; cap and quota stops are well specified.

## Launch status
Not launchable now: blockers above, SNAP GPUs, and Nora's one-skampere-connection-an-hour rule. Next steps for ub9cw or gb are in section 11 of PROTOCOL.md.

TLDR-end: [corr vs ce: Exp 98] Draft v0 committed with review; the pilot dominance gate is untested and may stop it; no run.
