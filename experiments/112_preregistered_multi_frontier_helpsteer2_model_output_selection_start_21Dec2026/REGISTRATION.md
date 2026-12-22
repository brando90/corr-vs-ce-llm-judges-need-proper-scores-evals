# Exp 112 REGISTRATION (PRE-FORECAST FREEZE)

- **Experiment:** `112_preregistered_multi_frontier_helpsteer2_model_output_selection_start_21Dec2026`
- **Registered Date:** 12-21-2026 (prior to any HelpSteer2 frontier elicitation or scoring)
- **Dataset:** `nvidia/HelpSteer2` @ `990b2711a36180dd19d9c94b8627844866f8982a` (`Exp 98` analysis split; `T = 240` prompt clusters, `N = 480` LLM responses, `seed = 20261221`)
- **Fixed 6-Judge Pool (3 Companies):**
  - `openai__gpt-6.3-astra` (`vals-codex`, `reasoning_effort=low`)
  - `openai__gpt-6.2-astra` (`vals-codex`, `reasoning_effort=low`)
  - `anthropic__claude-opus-5-5` (`stanford-claude`, `effort=low`)
  - `anthropic__claude-sonnet-5-5` (`stanford-claude`, `effort=low`)
  - `google__gemini-4-carbon-low` (`personal-google-agy`, `useG1Credits:false`)
  - `google__gemini-4-neon-low` (`personal-google-agy`, `useG1Credits:false`)
- **Primary Analysis:** `scripts/run_exp112.py` (`B = 1,000 × 50` prompt-cluster-disjoint splits, `n = 100`, `seed = 202612112`, two-sided Holm across `{Spearman, Pearson}` at $\alpha = 0.05$)
- **Freeze Commit:** `959071b31ef729918f408135cd46f13a69887804` (pushed to `origin/main` before any `HelpSteer2` forecast was elicited; `959071b` froze `PROTOCOL.md`, `scripts/build_manifest_exp112.py` with `seed=20261221` over `Exp 98`'s tracked manifest, `scripts/elicit_frontier_exp112.py`, and `scripts/run_exp112.py`; materialized `manifest/exp112_sample_manifest.json` was force-added post-QA after fixing `.gitignore:27` `MANIFEST` -> `/MANIFEST`; pre-freeze `agy` review `qa/prefreeze_protocol_review_agy.md` returned `VERDICT: GO`)
