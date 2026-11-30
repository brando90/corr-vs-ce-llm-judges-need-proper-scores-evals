# Experiment 72 Results Ledger — IRT Properness, Misspecification, and Validation Audit

**Doc link:** <https://github.com/brandomiranda/judges-dont-need-psychometrics-or-corr/blob/main/experiments/72_irt_properness_misspecification_validation_lean_start_30Nov2026/results.md>

**Status:** RUNNING (started 11-30-2026 11:16 PT)
**Last updated:** 11-30-2026 11:16 PT
**Pre-registration:** `PROTOCOL.md` committed before any real-data analysis script runs.
**Spend:** \$0.00 (CPU only, frozen local datasets, Lean 4.36.0 + Mathlib `v4.36.0` cache).

## Phase Table

| Phase | Description | Status | Notes |
|---|---|---|---|
| 1 | Pre-register `PROTOCOL.md` and launch live `results.md` on `main` | IN PROGRESS | Committing protocol first |
| 2 | Lean 4.36.0 + Mathlib `v4.36.0` proofs (`IrtAudit.lean` + `Axioms.lean`) | PENDING | Zero `sorry`, standard axioms only |
| 3 | Core IRT library, finite-diff gradient checks, synthetic study, deterministic numerics & `pytest` | PENDING | Seed `20261130_72` |
| 4 | Real-data Study A (DICES + POPQUORN), Study B (SummEval + Exp 46), Study C (Frontier judges) + Figures | PENDING | Leak-free splits, `B=2,000` bootstrap, Holm |
| 5 | `HOW_TO_READ_RESULTS.md`, Rule 91 Derivation PDF, Rule 93 Mega Tech Report, Drive/Doc sync | PENDING | Visual inspection via `pdftoppm` |
| 6 | Explicit 2-stage Mid QA (Stage 1 Carbon -> fixes -> Stage 2 step-up ultra-critical) | PENDING | Hard Rule 3 |
| 7 | Final sync, commit, push to `main`, `agent-sync` log | PENDING | Zero Exp 71 files touched |

**TLDR-end:** [judges-dont-need-psychometrics-or-corr: exp72-irt-audit] Pre-registered `PROTOCOL.md` and launched live `results.md` before running any real-data IRT analysis; Lean 4 proofs, deterministic numerics, real-data studies, derivation PDF, and 2-stage Mid QA are queued next.
