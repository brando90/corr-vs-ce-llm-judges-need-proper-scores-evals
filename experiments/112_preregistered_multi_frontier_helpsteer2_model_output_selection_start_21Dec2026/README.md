# Exp 112: Preregistered Multi-Frontier (3-Company) & Leak-Free Above-Base-Rate Selection on HelpSteer2

**Goal check (12-21-2026):** Exp 112 directly tests the project goal (selecting as-is LLM judges by bounded proper score `nRPS` rather than Spearman or Pearson correlation) on a well-powered (`T = 240` prompt clusters, `N = 480` LLM responses, `K = 5` grades `0..4`) model-output grading benchmark (`nvidia/HelpSteer2`, `Exp 98` analysis split) using a homogeneous-elicitation `6`-judge frontier pool spanning `3` companies (`OpenAI`, `Anthropic`, `Google`) at `$0.00` cash spend.

- **Protocol & Registration (frozen before any HelpSteer2 forecast):** `PROTOCOL.md`, `REGISTRATION.md`, `manifest/exp112_sample_manifest.json`.
- **Live results ledger:** `results.md` and one-page summary `HELPSTEER2_FRONTIER_RESULTS_12-21-2026.md`.
- **Scripts & Tests:** `scripts/build_manifest_exp112.py`, `scripts/elicit_frontier_exp112.py`, `scripts/run_exp112.py`, `tests/test_exp112.py`.
