# Exp 109: Confirmatory H4 on FRANK CNN/DM Summary Factuality (Draft + CPU Preflight Audit)

**Goal check (12-21-2026):** Exp 109 prepares a confirmatory test of the project goal (selecting as-is LLM judges by a bounded proper score rather than correlation) on an unseen CNN/DailyMail summary-factuality dataset (`artidoro/frank`).

- `DRAFT_REGISTRATION_109.md`: untouched draft registration authored by `ub9sc` (`NOT frozen, NOT registered, nothing run`).
- `PREFLIGHT_AUDIT_12-21-2026.md` & `results/preflight_audit_12-21-2026.json`: CPU-only (`$0.00`) preflight audit of `artidoro/frank` @ `80a88fb1` against Sections 4, 6, and 10. All core gates pass (MIT license, 3 per-annotator labels on `100%` of sentences, `250` CNN/DM articles / `1,250` summaries, `0.32 × N = 400 >= 150`, article texts bundled); `3` CNN/DM articles overlap `Exp 98` SummEval and must be excluded at freeze (leaving `247` clean articles / `1,235` summaries).
- `tests/test_preflight_exp109.py`: deterministic `pytest` checks (`2/2` pass).
