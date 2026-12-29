# Checkpoint: Experiment 147 (`CKPT_exp147.md`, `12-29-2026`)

- **Owner:** Antigravity Wave 2 (`e6e0c5e3-8a9b-4cf3-bbe8-b97010bd7adb`), building atop Wave 1 (`e7cb3057`, commit `79be13f`).
- **Cash API Spend:** `$0.00` (100% included subscriptions + local CPU Lean 4.36.0).
- **SNAP Cluster Check (`12-29-2026 13:09 CST`):** `Exp 109` (`FRANK CNN/DM` OW-7) confirmed already `DONE — CONFIRMED 4/4` (`12-23-2026`). Live `nvidia-smi` across `skampere1` (8x A100), `skampere2` (8x H200), `skampere3` (8x B200), `mercury1` (10x A4000), and `mercury2` (10x A4000) confirmed `44/44` GPUs actively utilized by sibling jobs — zero running jobs disturbed.
- **Included-Plan CLI Routing (`pick_account.py --snapshot ~/agent-sync/round-robin/accounts.json` + live health probes):**
  - OpenAI `gpt-6.3-astra`: `personal-codex` (`~/.codex`, 89% weekly) -> failover `vals-codex` (`~/.codex-vals`, 100% weekly, 1 job at a time). Note `stanford-codex` (`~/.codex-su`) returned workspace-out-of-credits on live probe.
  - Anthropic `claude-opus-5-5`: `vals-claude` (`~/.claude-vals`, 5h window resets `13:40 CST`) -> failover `stanford-claude` (`~/.claude-su`, 5h window resets `14:00 CST`). `personal-claude` (`~/.claude`) strictly untouched (`claude.hold`).
  - Google `gemini-4-neon-low`: `personal-google-agy` (`agy --settings '{"useG1Credits":false,"modelProvider":""}'`).
  - xAI `grok-4.7-high`: `cursor-ultra` (`agent --mode ask --sandbox enabled --trust -p --model grok-4.7-high`, 68% weekly).
- **Resumable Continuation Commands:**
  1. Verify pre-forecast freeze: `pytest experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/tests/test_exp147_guards.py`
  2. Resume elicitation (idempotent per-item JSONL checkpointing): `python3 experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/scripts/elicit_exp147.py --reg-commit <REG_COMMIT>`
  3. Run frozen analysis: `python3 experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/scripts/analyze_exp147.py`
