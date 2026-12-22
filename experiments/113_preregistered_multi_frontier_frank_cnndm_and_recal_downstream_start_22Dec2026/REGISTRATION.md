# Exp 113A REGISTRATION (PRE-FORECAST FREEZE)

- **Experiment:** `113_preregistered_multi_frontier_frank_cnndm_and_recal_downstream_start_22Dec2026`
- **Registered Date:** 12-22-2026 (prior to any FRANK CNN/DM frontier elicitation or scoring)
- **Dataset:** `artidoro/frank` @ `80a88fb12cc0bfc17ff6ee2c5ebb0c4f4dd8a5f4` (MIT), unseen CNN/DM `analysis` split (`T = 198` articles × `3` systems = `N = 594` summaries, `1,782` individual human votes; `0` overlap with SummEval or XSumFaith; `0` prior forecasts on this corpus; `0/594` articles truncated at `max_chars = 6,500`).
- **Fixed 6-Judge Pool (3 Companies, `round-robin` included-plan CLIs, `$0.00` cash spend):**
  - `openai__gpt-6.3-astra` (`vals-codex`, `reasoning_effort=low`, serialized)
  - `openai__gpt-6.2-astra` (`vals-codex`, `reasoning_effort=low`, serialized)
  - `anthropic__claude-opus-5-5` (`personal-claude`, `effort=low`)
  - `anthropic__claude-sonnet-5-5` (`stanford-claude`, `effort=low`)
  - `google__gemini-4-carbon-low` (`personal-google-agy`, `useG1Credits:false`)
  - `google__gemini-4-neon-low` (`personal-google-agy`, `useG1Credits:false`)
- **Pre-Freeze Review:** `REVIEW_REGISTRATION.md` (`vals-codex gpt-6.3-astra medium`); all findings resolved prior to freeze (untruncated `6,500`-char inputs, independent per-stratum shuffles, distinct `n=100` validation draws, multiplicity-weighted `top1_article_acc`, mutually exclusive decision rule, isolated CWD, git-verified `REGISTRATION.json` enforcement in both elicitation and analysis).
- **Primary Analysis:** `scripts/run_exp113.py` (`B = 1,000 × 50` article-cluster-disjoint splits, `n = 100` distinct validation items, `seed = 202612113`, two-sided Holm across `{Spearman, Pearson}` at $\alpha = 0.05$).
- **Freeze Commit:** `fe72b3e0ad062e9a237b50e6d8b60242b28561dd` (pushed to `origin/main` before any FRANK CNN/DM forecast was elicited).
