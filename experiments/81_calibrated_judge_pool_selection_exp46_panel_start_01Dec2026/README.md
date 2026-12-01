# Experiment 81: Judge-Pool Selection Regret Across Raw, Valid-Native, and Pre-Calibrated Pools Using the Complete Experiment 46 Panel

**Doc link:** <https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/main/experiments/81_calibrated_judge_pool_selection_exp46_panel_start_01Dec2026/README.md>

**As of:** 12-01-2026. **Status:** Stage 1 pre-registration complete ([`PROTOCOL.md`](PROTOCOL.md) written before any analysis script runs; awaiting protocol commit before Stage 2 execution).

- **Question:** On the complete 17-judge (`ChaosNLI`/`DICES`) and 7-judge (`SummEval`) Experiment 46 panels at feasible small label budgets $n \in \{10, 20, 40, 60\}$, does `raw proper-score selection then calibrate winner (path C)` or selection on a `domain-pre-calibrated pool (Regime R3)` beat `Pearson-then-calibrate (path A)`, or does `Pearson-then-calibrate` remain superior for discrete judge selection?
- **Pre-registered protocol:** [`PROTOCOL.md`](PROTOCOL.md)
- **Planned outputs (Stage 2):** `results.md` (bottom line first; tables with ranked probability score (`RPS`), cross-entropy (`CE`) and total variation distance (`TVD`) first, plus `Brier`, `regret_skill_pts`, `Spearman`, `Pearson`, `accuracy`; caveats at end), `HOW_TO_READ_RESULTS.md`, `scripts/`, `tests/test_exp81.py`, `results/*.csv`, `figures/*.png` (`ax.grid(True)`).
- **Hardware & spend:** `skampere1.stanford.edu` CPU only (host state not verified at Stage 1; the `15–25` minute wall time in `PROTOCOL.md` is an unverified estimate); planned `$0.00` API spend.
- **Not verified at Stage 1:** what Experiments 18 and 20 report is read from their stored result files in the repository, not re-run; the pool-dependence reading (`CE` selection ahead in the `15`-judge native pool, `Pearson` selection ahead in the `44`-judge historical pool, `Pearson` ahead in Experiment 59's own pool) is retrospective and is what this experiment tests, not a confirmed finding.
