# Mega QA Record · Experiment 73 & Personal Blog Post (`2026-11-30-why-optimizing-correlation-breaks-ai-judges.md`)

**As of:** 11-30-2026. **Scope:**
- `/Users/brandomiranda/judges-dont-need-psychometrics-or-corr/experiments/73_r2_vs_mse_vs_corr_decomposition_lean_start_30Nov2026/` (originally drafted as Experiment 71; renumbered to `73` in Stage 3 after concurrent local experiments `71_irt_propriety_llm_evals_start_30Nov2026` and `72_irt_properness_misspecification_validation_lean_start_30Nov2026`) + row in `experiments/README.md`
- `/Users/brandomiranda/brandomiranda/_posts/2026-11-30-why-optimizing-correlation-breaks-ai-judges.md`
- `/Users/brandomiranda/brandomiranda/assets/corr_cov_mse_r2/r2_vs_corr_and_real_judges.png`

**Chain order (Trigger Rule 10):** Opposite-company strongest reviewer (`codex` `gpt-6.2-astra` `ultra`) $\to$ Builder-company strongest orchestrator (`agy` `gemini-pro-orchestrator`) $\to$ Clean-eyes fresh pass (attempted `agy` `claude-opus-5-5-high` once, hit `429 RESOURCE_EXHAUSTED` resetting in `5h48m58s`; completed with fresh-context `codex` `gpt-6.2-astra` `ultra`, critical-review prompt).

---

## Stage 1 — Opposite-Company Reviewer (`codex` `gpt-6.2-astra`, `ultra`)

- **Verdict:** `FIXED` (`CRITICAL_ISSUES: 0`, `MAJOR_ISSUES: 8`, `FIXES_APPLIED: 14`, `STRUCTURAL: IMPROVED`)
- **Key findings & fixes:**
  1. Corrected cleared-denominator wording in Lean theorem docstrings (`W^4 * Var(f) * Var(Y)`), added field theorem `sd_penalty_identity`, and generalized `r2_monotone_equivalent_to_mse_le` / `_lt` to linearly ordered fields covering distinct sample masses (`11` public theorems, zero `sorry`, standard axioms only).
  2. Tightened mathematical hypotheses in the blog post (finite items with positive probability, nonconstant conditional mean for correlation argmax, `Var(f) > 0` and `Var(Y) > 0` for `R^2` decomposition, exact distinction between correlation reporting vs. judge selection vs. mixture fitting, and honest binary `alphaNLI` CI interpretation `[−0.0017, +0.0038]`).
  3. Stacked Figure 1 cleanly for desktop and mobile widths (`ax.grid(True)`, zero overlap) and verified 89 MathJax expressions rendered in headless Chrome at desktop (`1280px`) and mobile (`390px`), `~8 min read`, `check_site.py` `0 failures` across `81` paths.

## Stage 2 — Builder-Company Orchestrator (`agy` `gemini-pro-orchestrator`)

- **Verdict:** `FIXED` (`CRITICAL_ISSUES: 0`, `MAJOR_ISSUES: 3`, `FIXES_APPLIED: 7`, `STRUCTURAL: IMPROVED`)
- **Key findings & fixes:**
  1. Nudged Figure 1 Panel A's `"Mean baseline\n($R^2 = 0$)"` label rightward to `(2.76, 0.08)` so it clears the blue parabola cleanly, and tightened Panel A's title to fit within the axes box.
  2. Restored Brando's thesis headings and direct voice (`Minimizing MSE is R^2 without standardizing the judge`), split overly dense paragraphs to 2–5 sentences, added links to Lean 4 and the public repository, and kept all Stage 1 precisions intact.
  3. Re-verified idempotent `normalize_post_headers.py`, Jekyll build (`~8 min read`), `check_site.py` (`81 paths, 0 failures`), Lean 4.36.0 (`11` theorems, standard axioms), `check_r2_mse_corr.py` (`6/6` check groups twice byte-identical), and `pytest` (`2 passed`).

## Stage 3 — Clean-Eyes Final Pass (`codex` `gpt-6.2-astra`, `ultra`, fresh context)

- **Attempted cross-company Claude pass:** `agy --model claude-opus-5-5-high --dangerously-skip-permissions` returned exit `3`: `RESOURCE_EXHAUSTED (code 429): Third-party quota reached. Please switch to Gemini models or upgrade your subscription to increase your limits. Resets in 5h48m58s.`
- **Executed Stage 3 (`codex` `gpt-6.2-astra`, `ultra`, fresh context):**
  - **Verdict:** `FIXED` (`CRITICAL_ISSUES: 0`, `MAJOR_ISSUES: 4`, `FIXES_APPLIED: 9`, `STRUCTURAL: PASS`)
  - **Key findings & fixes:**
    1. Resolved folder collision cleanly (`experiments/71_...` $\to$ `experiments/73_r2_vs_mse_vs_corr_decomposition_lean_start_30Nov2026/`, updating `experiments/README.md` row and internal `Reproduce` paths).
    2. Tightened blog prose so truthful conditional means are explicitly noted inside the correlation maximizer set, covariance unboundedness specifies positive starting covariance and arbitrary positive scaling, minimizing MSE explicitly specifies fixed positive target variance to maximize predictive `R^2`, literature-census framing reflects the purposive 40-paper denominator, Figure 1 caption explicitly records training-set OLS clipping + tilt + `10^-6` probability floor, and `check_r2_mse_corr.py` checks both squared terms of `sd_penalty_identity` with signed correlation.
    3. Re-ran all deterministic checks after final edits: Lean 4.36.0 (`11` theorems, zero `sorry`, standard axioms only), Python checks (`6/6` twice identical), `pytest` (`2 passed`), `normalize_post_headers.py` (twice unchanged), `build_stanford_cs.sh`, `check_site.py --dir _site` (`81 paths, 0 failures`), and headless Chrome MathJax 3 verification across **94 rendered expressions** (`~8 min read`, desktop `1280px` & phone `390px`, Figure 1 loaded cleanly).
