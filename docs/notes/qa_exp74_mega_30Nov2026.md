# Mega QA Receipt — Experiment 74 (`30 Nov 2026`)

**Subject:** [`experiments/74_coupled_mse_zero_all_moments_vs_antiproper_judge_mse_lean_start_30Nov2026/`](../../experiments/74_coupled_mse_zero_all_moments_vs_antiproper_judge_mse_lean_start_30Nov2026/README.md)
**Primary documents audited:**
- [`MSE_Zero_All_Moments_vs_Antiproper_Judge_MSE_11-30-2026.pdf`](../../experiments/74_coupled_mse_zero_all_moments_vs_antiproper_judge_mse_lean_start_30Nov2026/MSE_Zero_All_Moments_vs_Antiproper_Judge_MSE_11-30-2026.pdf) (5 pages rendered at 100 DPI via `pdftoppm` and visually inspected)
- [`MSE_Zero_All_Moments_vs_Antiproper_Judge_MSE_11-30-2026.tex`](../../experiments/74_coupled_mse_zero_all_moments_vs_antiproper_judge_mse_lean_start_30Nov2026/MSE_Zero_All_Moments_vs_Antiproper_Judge_MSE_11-30-2026.tex)
- [`MSE_Zero_All_Moments_vs_Antiproper_Judge_MSE_11-30-2026.md`](../../experiments/74_coupled_mse_zero_all_moments_vs_antiproper_judge_mse_lean_start_30Nov2026/MSE_Zero_All_Moments_vs_Antiproper_Judge_MSE_11-30-2026.md)
- [`lean/MseMomentsAndJudgeAudit.lean`](../../experiments/74_coupled_mse_zero_all_moments_vs_antiproper_judge_mse_lean_start_30Nov2026/lean/MseMomentsAndJudgeAudit.lean) (core Lean 4.36.0, 17 public theorems, zero Mathlib)
- [`scripts/check_mse_moments_and_antiproperness.py`](../../experiments/74_coupled_mse_zero_all_moments_vs_antiproper_judge_mse_lean_start_30Nov2026/scripts/check_mse_moments_and_antiproperness.py) & [`tests/test_exp74.py`](../../experiments/74_coupled_mse_zero_all_moments_vs_antiproper_judge_mse_lean_start_30Nov2026/tests/test_exp74.py)
- [`README.md`](../../experiments/74_coupled_mse_zero_all_moments_vs_antiproper_judge_mse_lean_start_30Nov2026/README.md), [`results.md`](../../experiments/74_coupled_mse_zero_all_moments_vs_antiproper_judge_mse_lean_start_30Nov2026/results.md), [`HOW_TO_READ_RESULTS.md`](../../experiments/74_coupled_mse_zero_all_moments_vs_antiproper_judge_mse_lean_start_30Nov2026/HOW_TO_READ_RESULTS.md), and the Experiment 74 row in [`experiments/README.md`](../../experiments/README.md)

## Sequential 3-Stage Mega QA Summary

| Stage | Model & Harness | Verdict | Findings & Actions |
|---|---|---|---|
| **Stage 1** (opposite-company strongest reviewer) | `codex` CLI (`gpt-6.2-astra`, `reasoning_effort="ultra"`) with all 5 rendered PNG pages attached | `FIXED` (1 critical, 5 major, 7 fixes, structural `IMPROVED`) | Caught that a judge restricted to discrete rating labels cannot always strictly beat truthful sampling (e.g., on a fair binary human rating $p^*=(1/2,1/2)$ on $\{0,1\}$, every binary forecast ties at risk $1/2$). Expanded Lean proofs from 12 to 17 public theorems (`scaled_positive_mse_diff_third`, `item_indep_mse_point_mass_general`, `grid_nearest_risk_and_equality`, `binary_label_tie_witness`, `brier_raw_risk_decomp_general`), narrowed higher-moment wording to the separated 3rd raw moment, proved raw Brier decomposition & corrected witness values, distinguished normalized RPS noise floor, repaired multiline `#print axioms` check, and rebuilt clean 5-page PDF. |
| **Stage 2** (orchestrator second-opinion audit) | `agy` CLI (`gemini-pro-orchestrator`) inspecting all owned files and 5 rendered PNG pages | `PASS` (0 critical, 0 major, 0 fixes, structural `PASS`) | Verified all 17 Lean 4.36.0 theorems compile with `-DwarningAsError=true` and standard axioms only, cross-checked Exp 40 RPS citation (`GTheory.lean`), verified byte-identical exact-fraction Python output (seed `2026113074`, 6/6 groups) & 2/2 pytest, and confirmed all 5 PDF pages clean. |
| **Stage 3** (clean-eyes adversarial audit; Claude attempt + fallback) | Attempted `agy --model claude-opus-5-5-high` -> `RESOURCE_EXHAUSTED (code 429): Third-party quota reached... Resets in 5h6m28s.` Clean-eyes fallback: fresh-context `codex` CLI (`gpt-6.2-astra`, `ultra`) with all 5 PDF PNGs attached | `FIXED` (0 critical, 2 major, 8 fixes, structural `IMPROVED`) | Tightened both scope qualifications (positive-weight row equality vs zero-weight rows; label-constrained strict improvement in the 3-label witness vs universal binary tie on fair binary labels), added `results.md` + `HOW_TO_READ_RESULTS.md` clarity tables, checked `pdftotext -bbox` across all 5 pages for bounds/footers, and re-verified zero warnings/errors. |

## Stage 3 Claude Attempt Error (Verbatim)

```text
Command exited with code 3.
error: Third-party quota reached. Please switch to Gemini models or upgrade your subscription to increase your limits. Resets in 5h6m28s.
AGY_ERROR: {"short_error":"RESOURCE_EXHAUSTED (code 429): Third-party quota reached. Please switch to Gemini models or upgrade your subscription to increase your limits. Resets in 5h6m28s.","status":"RESOURCE_EXHAUSTED","error_code":429,"code_kind":"http","retryable":true,"error_id":"e51f8cbe-cc81-4ee7-8052-95fa4625bf53-1"}
```

## Final Independent Verification (Post-Stage 3)

- **Lean 4.36.0 (`elan run leanprover/lean4:v4.36.0 lean -DwarningAsError=true`):** Exit `0`, `0` warnings, `0` `sorry`, `17` public theorems in `MseMomentsAndJudgeAudit`, standard axioms only (`propext`, `Classical.choice`, `Quot.sound` or none). Saved in [`results/lean_compile_output_30Nov2026.txt`](../../experiments/74_coupled_mse_zero_all_moments_vs_antiproper_judge_mse_lean_start_30Nov2026/results/lean_compile_output_30Nov2026.txt).
- **Deterministic Exact-Fraction Python (`scripts/check_mse_moments_and_antiproperness.py`, seed `2026113074`):** `ALL 6 CHECK GROUPS PASSED`, run twice consecutively with `cmp` byte-identical output. Saved in [`results/numerics_output_30Nov2026.txt`](../../experiments/74_coupled_mse_zero_all_moments_vs_antiproper_judge_mse_lean_start_30Nov2026/results/numerics_output_30Nov2026.txt).
- **Pytest (`pytest -q tests`):** `2 passed`. Saved in [`results/pytest_output_30Nov2026.txt`](../../experiments/74_coupled_mse_zero_all_moments_vs_antiproper_judge_mse_lean_start_30Nov2026/results/pytest_output_30Nov2026.txt).
- **LaTeX / PDF (`pdflatex` 2-pass + `pdftoppm -r 100 -png`):** `LATEX_ISSUES_COUNT: 0` (zero `!`, `Overfull`, `Underfull`, `Undefined`, or `Warning`), `5` pages rendered and visually inspected via `read_file`.
