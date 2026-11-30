# Mega QA Receipt — Experiment 75 & ICML Technical Memo Revision (`30 Nov 2026`)

**Experiment 75:** [`experiments/75_direct_mse_cov_indep_sample_vs_proper_real_judges_start_30Nov2026/`](../../experiments/75_direct_mse_cov_indep_sample_vs_proper_real_judges_start_30Nov2026/README.md) (pre-registered at [`139b90b`](../../experiments/75_direct_mse_cov_indep_sample_vs_proper_real_judges_start_30Nov2026/PROTOCOL.md))
**ICML Technical Memo:** [`paper_latex_and_notes/ICML_format_tech_memo_11-25-2026/memo_11-25-2026.pdf`](../../paper_latex_and_notes/ICML_format_tech_memo_11-25-2026/memo_11-25-2026.pdf) (`47` pages; `deposit/` v1 archive SHA-256 verified untouched)
**Detailed formal-claim & audit register:** [`QA_AND_DERIVATION_REVIEW_11-30-2026.md`](../../paper_latex_and_notes/ICML_format_tech_memo_11-25-2026/QA_AND_DERIVATION_REVIEW_11-30-2026.md)

## Sequential 3-Stage Mega QA Summary

| Stage | Model & Harness | Verdict | Findings & Actions |
|---|---|---|---|
| **Stage 1** | `codex` CLI (`gpt-6.2-astra`, `reasoning_effort="ultra"`) with 12 PNGs attached | `FAIL` (0 critical, 9 major [8 fixed, 1 open], 12 fixes, structural `IMPROVED`) | Fixed `HOW_TO_READ_RESULTS.md` rater-overlap vs item/group-disjoint wording, full-precision JSON weights + strict JSON nulls + `1e-12` tolerance, independent per-rating/bootstrap/Holm reconstruction in `test_exp75.py`, Figure 18 legend & `fig_scaling.pdf` spacing, `make_memo_assets.py` integration, Exp 18 & 20 historical attributions, `check_legacy_propositions.py`, and explicit `Lean pending` scope markers in `03_identification.tex` & `B_moments.tex`. Left 1 open major issue: pre-existing general v1 memo statements (Props 3.2, 3.3 centered RPS, 3.4–3.5) still lack full-generality Lean theorems (`numerically checked, Lean pending`). |
| **Stage 2** | `agy` CLI (`gemini-pro-orchestrator`) | `PASS` (0 critical, 0 major, 0 fixes, structural `PASS`) | Verified `pytest -q` (`2/2` at `atol=1e-12`), byte-identical `tab_exp75_real_judges.tex` & `fig_exp75_real_judges.pdf`, `check_numbers.py` (`0` newly flagged lines across `335` lines), all 29 referenced Lean declarations (`Exps 35, 40, 68, 69, 71, 73, 74`), and 47-page rendered PDF layout; flagged two minor locator/scope notes for clean-up. |
| **Stage 3** (clean-eyes adversarial audit; Claude attempt + fallback) | Attempted `agy --model claude-opus-5-5-high` -> `RESOURCE_EXHAUSTED (code 429): Third-party quota reached... Resets in 3h34m55s.` Clean-eyes fallback: fresh-context `codex` CLI (`gpt-6.2-astra`, `ultra`) with 12 PNGs attached | `FAIL` (0 critical, 7 major [6 fixed, 1 open], 16 fixes, structural `IMPROVED`) | Fixed secondary Spearman tie handling (constructed human item means from integer label totals, updating `24/30` secondary Spearman values while leaving all `20` registered comparisons unchanged), binary H3 interval precision (`+2.39e-10`), `base_rate` defined $R^2$ vs undefined $r$, Exp 11/20/02 attributions, rational witness domain in Prop 3.6, and Exp 35 locator prefixes. Verified `251` PDF links, `0` undefined refs/overfull boxes across 47 pages, `0` new `check_numbers.py` flags (`338` lines), and byte-identical `deposit/`. Experiment 75 **passes**; general-theorem Lean requirement on pre-existing v1 memo propositions (Props 3.2, 3.3 centered RPS, 3.4–3.5) remains honestly recorded as open (`numerically checked, Lean pending`). |

## Stage 3 Claude Attempt Error (Verbatim)

```text
Command exited with code 3.
error: Third-party quota reached. Please switch to Gemini models or upgrade your subscription to increase your limits. Resets in 3h34m55s.
AGY_ERROR: {"short_error":"RESOURCE_EXHAUSTED (code 429): Third-party quota reached. Please switch to Gemini models or upgrade your subscription to increase your limits. Resets in 3h34m55s.","status":"RESOURCE_EXHAUSTED","error_code":429,"code_kind":"http","retryable":true,"error_id":"4c6821de-cec1-4c43-9caf-2e73f0fb630e-1"}
```

## Final Independent Post-Stage-3 Verification

- **Experiment 75 (`tests/test_exp75.py`):** `2 passed in 0.96s` (strict `1e-12` algebraic identities, raw rating reconstruction, `2,000` group-clustered bootstrap draws, Holm–Bonferroni across `20` contrasts).
- **`real_judges_main.json` SHA-256:** `3f2ee30712a6e39fa948978f1cfc46a08f8fb2f436365844b4dfc0d8a357f05b`.
- **`real_judges_report.md` SHA-256:** `96ee91992966e152f38789c2f3babd94274e4c62c514747ae54ff4e722102621`.
- **`check_numbers.py`:** Screened `338` lines; `0` new flagged lines (only the `4` pre-existing legacy flags).
- **ICML memo PDF (`memo_11-25-2026.pdf`):** `47` pages compiled cleanly, key modified pages rendered at `100` DPI and visually inspected via `read_file`, `deposit/` v1 archive untouched.
