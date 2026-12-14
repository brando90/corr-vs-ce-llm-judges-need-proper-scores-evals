# Exp 97 STATUS (updated 14 Dec 2026, 3:00 AM PST)

POST HOC, descriptive. DynaSent R1/R2, Exp 94 data, 7 open-weight judges, frozen Exp 94 code patched to add a Cramer's V selector (V) and an optional 4-way Brier mode.

DONE
- 3-way (nRPS, as Exp 94) with V: results_3way_with_V/ (1000 reps x 50 splits per set and n); summary in results_summary_holm2.json (scripts/summarize97.py).
- 4-way Brier with V: first run died at 3400/4000 tasks (cause unknown, no traceback); a resume gave complete in-memory results, but the on-disk draws file was unreadable past the resume point. That directory (results_4way_brier_with_V_resumed_corrupt_draws) is NOT committed.

RUNNING
- SNAP skampere2: clean 4-way rerun from scratch, setsid nohup run_exp97.py --fourway --workers 32 --outdir results_4way_brier_with_V, log cevc_overnight_13dec/logs/exp97_4way_clean.log.

NEXT: when the clean run finishes, check it matches the resumed numbers, rerun summarize97.py, write README, commit.
