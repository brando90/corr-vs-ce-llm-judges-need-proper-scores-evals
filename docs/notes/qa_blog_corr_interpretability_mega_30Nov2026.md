# Mega QA Receipt — Revised Blog Post: "Optimizing Correlation Might Not Mean What You Think It Means" (`30 Nov 2026`)

**Post file:** `~/brandomiranda/_posts/2026-11-30-why-optimizing-correlation-breaks-ai-judges.md`
**Live Stanford CS URL:** <https://cs.stanford.edu/people/brando9/2026/11/30/why-optimizing-correlation-breaks-ai-judges.html>
**GitHub Pages URL:** <https://brando90.github.io/brandomiranda/2026/11/30/why-optimizing-correlation-breaks-ai-judges.html>
**Supporting experiments:** Exps 40, 45, 68, 69, 70, 73, 74 in `brando90/corr-vs-ce-llm-judges-need-proper-scores-evals`

## Sequential 3-Stage Mega QA Summary

| Stage | Model & Harness | Verdict | Findings & Actions |
|---|---|---|---|
| **Stage 1** | `codex` CLI (`gpt-6.2-astra`, `reasoning_effort="ultra"`) | `FIXED` (0 critical, 0 major, 12 fixes, structural `IMPROVED`) | Cross-checked every figure, CI, p-value, Lean scope, and formula against Exps 40, 45, 68, 69, 70, 73, 74; clarified literature-census denominator (`12/14`, `9/25`, `4/9`), coupled `MSE=0` vs `\delta>0` third-moment counterexample, fair-binary/three-label independent-sampling witnesses, disagreement skill ceiling, and RMSE/skill ranking invariance; verified 128 MathJax expressions cleanly in headless Chromium (`1120px`, `390px`) and `check_site.py` (`81/81`). |
| **Stage 2** | `agy` CLI (`gemini-pro-orchestrator`) | `FIXED` (0 critical, 2 major, 6 fixes, structural `IMPROVED`) | Restored explicit closing answer to opening reliability-vs-validity question in *What I would optimize*, restored explicit ties to all four scratch-note mistakes, defined SNLI/elsewhere `groups`, named both DICES subsets before referencing all five sets, refined Lean scope attribution on `scaled_positive_mse_diff_third`, and clarified probability-tilt phrasing; rebuilt & passed `check_site.py` (`81/81`). |
| **Stage 3** (clean-eyes adversarial audit; Claude attempt + fallback) | Attempted `agy --model claude-opus-5-5-high` -> `RESOURCE_EXHAUSTED (code 429): Third-party quota reached... Resets in 4h29m48s.` Clean-eyes fallback: fresh-context `codex` CLI (`gpt-6.2-astra`, `ultra`) | `FIXED` (0 critical, 4 major, 9 fixes, structural `IMPROVED`) | Clarified taking square root *after* averaging for RMSE ("in stars"), what defines a *strictly* proper score, Figure 1's uniform `{-1,+1}` zero-crossing distribution, and the unregistered `\tau=e^4 \approx 54.60` temperature ceiling; tightened prose across all four scratch-note corrections; updated byline to match Jekyll's `~11 min read` (`2,211 words`); verified `120` MathJax expressions at `1280px`/`390px`/`320px` with `0` errors/overflow and `81/81` site check. |

## Stage 3 Claude Attempt Error (Verbatim)

```text
Command exited with code 3.
error: Third-party quota reached. Please switch to Gemini models or upgrade your subscription to increase your limits. Resets in 4h29m48s.
AGY_ERROR: {"short_error":"RESOURCE_EXHAUSTED (code 429): Third-party quota reached. Please switch to Gemini models or upgrade your subscription to increase your limits. Resets in 4h29m48s.","status":"RESOURCE_EXHAUSTED","error_code":429,"code_kind":"http","retryable":true,"error_id":"718a54e6-5507-4c3e-9a55-263c1f31211c-1"}
```

## Final Build & Site Check

- **Word count & read time:** `2,211` words (Liquid `strip_html | split`), byline `Brando Miranda — November 2026 · ~11 min read`.
- **Site build & checker:** `bash scripts/build_stanford_cs.sh` exited `0`; `python3 scripts/check_site.py --dir _site` -> `checked 81 paths, 0 failures`.
- **Browser MathJax & responsive check (Stage 3 Chromium):** `120` math regions (`7` display), `0` errors, `0` unknown elements, `0` overflow across `1280px`, `390px`, `320px`, Figure 1 image loaded `[1380, 1754, true]`.
