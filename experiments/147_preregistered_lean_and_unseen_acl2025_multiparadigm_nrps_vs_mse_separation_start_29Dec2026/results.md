# Experiment 147 Live Results Ledger (`12-29-2026`)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/147_preregistered_lean_and_unseen_acl2025_multiparadigm_nrps_vs_mse_separation_start_29Dec2026/results.md>

**Status:** RUNNING (started `12-29-2026 13:25 CST`)
**Last updated:** `12-29-2026 13:43 CST`

## Phase Table
| Phase | Status | Details & Numbers Obtained So Far |
|---|---|---|
| `Exp 109` & SNAP 5-Host GPU Audit | `DONE` | Verified `Exp 109` (`FRANK CNN/DM` OW-7) already completed `CONFIRMED 4/4` (`p_Holm = 0.0080`) on `12-23-2026`; live `nvidia-smi` across `skampere1..3` & `mercury1..2` shows `44/44` GPUs occupied (`61%–100%`), so zero duplicate/crowding GPU jobs launched. |
| `Exp 147A` Numerical Verification | `DONE` | `scripts/numerical_check_147.py`: `25,000 / 25,000` checks `PASSED` (`failures = 0`, `max_abs_err = 3.14e-18`, byte-identical SHA-256 `bb9459c69516e063...` across two runs). |
| `Exp 147A` Lean 4.36.0 Proofs | `DONE` | `lean/MeanVsDist147.lean`: `7 / 7` declarations `PASSED` `lean_check.py` (`outcome = "passed"`, `problems = []`, `exit_code = 0`, core axioms `[Classical.choice, Quot.sound, propext]` only). |
| `Exp 147B` Data Freeze & `PREREG.md` | `DONE` | Frozen `200`-item balanced sample (`100` prompt clusters, `10` countries, `968` votes, `90` raters, `0.0%` truncation) from Apache-2.0 ACL 2025 `cultural_familiarity_annotations` (`6cd74ed0...`), `5/5` `pytest` guards `PASSED`, committing `PREREG.md` + `REGISTRATION.json` with `0` forecasts. |
| `Exp 147B` Multi-Paradigm Frontier Elicitation | `IN PROGRESS` | Launching `12` candidate judges (`4` companies $\times$ `3` paradigms: `scalar`, `rubric_conf`, `crowd_dist`), `1` item/call, `$0.00` cash spend. |
| `Exp 147B` Analysis, Paper/Supplement Sync & Dual QA | `PENDING` | Run `analyze_exp147.py`, rebuild `review.pdf`/`main.pdf`/supplements/`mega_tech_report.pdf`, update Ranked `README.md`, run dual-family QA. |

**TLDR-end:** [corr-vs-ce-llm-judges-need-proper-scores-evals: exp147-nrps-vs-mse-separation] `Exp 147A` (`7/7` Lean 4.36.0 theorems + `25,000/25,000` numerical checks) and `Exp 147B` pre-forecast `PREREG.md`/`REGISTRATION.json` freeze (`0` forecasts, `5/5` pytest guards) completed; launching 1-item/call 4-company multi-paradigm frontier elicitation.
