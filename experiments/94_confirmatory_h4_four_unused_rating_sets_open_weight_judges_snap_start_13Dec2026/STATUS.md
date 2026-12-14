# Exp 94 STATUS (updated 12-14-2026 01:25 PST)

- DONE: PROTOCOL (1c686f3), AMENDMENT_01 and 02 (both before scoring), forecasts for 7 judges, analysis (7f69897), README with the Cursor results-QA fixes applied. **Preregistered verdict: CONFIRMED vs Spearman and Pearson.**
- RUNNING: nothing.
- PENDING: Gemini via agy results QA. Its quota resets about 03:10 PST 12-14. Run it with the prompt in ~/agent-tools/cevc94rqa/qa_prompt.md on Brando's Mac, save the review to qa/results_review_gemini_carbon_<date>.txt, and apply any fixes.
- NEXT EXPERIMENT (proposed, not started): the same frozen decision rule on never-used data with frontier judges, or judges with raw skill of at least 0, to test external validity. Frontier API calls need Brando's OK for spend.
- SNAP working dir: /lfs/skampere2/0/brando9/cevc_overnight_13dec.
- SCHEDULED: Mac nohup PID 17380 (~/agent-tools/cevc94rqa/gemini_later.sh) runs the Gemini results QA at about 03:30 PST, then saves the review into qa/ and commits it. The fixes still need applying by hand afterward.
