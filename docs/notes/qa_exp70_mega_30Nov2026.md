# Three-Stage Mega QA Record (Experiment 70 — 3-Page Handwritten Notes Audit), 11-30-2026

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/docs/notes/qa_exp70_mega_30Nov2026.md>

**TLDR:** Saved Brando's 3 uploaded handwritten page images (`2026-11-30`) in both GitHub ([`experiments/70_.../sources/`](../experiments/70_corr_cov_mse_zero_distribution_audit_lean_start_30Nov2026/sources/)) and Google Drive `Agent Sync (human-readable)/judges-dont-need-psychometrics-or-corr/`, transcribed them faithfully, verified Brando's arguments in standalone core Lean `4.36.0` (`30` public theorems, zero Mathlib, zero `sorry`, standard axioms only) plus exact-fraction Python & a synthetic finite-$N$ Wasserstein check (`8/8` groups twice, `9/9` pytest), and completed a **3-stage sequential Mega QA** at **\$0.00** API spend. Stage 1 (`agy` `gemini-pro-orchestrator`) returned `VERDICT: FIXED` (`0` critical, `4` major, `6` fixes), Stage 2 (`codex` `gpt-6.2-astra` `ultra` with all 3 `.jpg` pages + Figure 1 attached via `-i`) returned `VERDICT: FIXED` (`0` critical, `7` major, `10` fixes), and Stage 3 (`agy` `gemini-4-neon-xhigh` clean-eyes substitute after **Fable 5.2** / Anthropic was verified unavailable — `~/.claude`, `~/.claude-vals`, `~/.claude-su` all `"loggedIn": false` and `agy claude-opus-5-5-high` returned `429 RESOURCE_EXHAUSTED`) returned `VERDICT: FIXED` (`0` critical, `4` major, `4` fixes). Renumbered local draft `68` → **`70`** per [`AGENTS.md`](../AGENTS.md#research-workflow-no-branches) after fast-forwarding `origin/main` (`f10e22f`–`053d167`, which added upstream Exps 68 & 69).

## Scope & Invocation Audit

- **Baseline `origin/main` after fast-forward:** [`053d167810dbe85e2ee101f789880c81e47232ae`](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/commit/053d167)
- **Owned paths:** `experiments/70_corr_cov_mse_zero_distribution_audit_lean_start_30Nov2026/`, `experiments/README.md`, `docs/LEAN_TODO.md`, `docs/STATE_OF_EVIDENCE.md`, `docs/notes/qa_exp70_mega_30Nov2026.md`, and Google Drive `Agent Sync (human-readable)/judges-dont-need-psychometrics-or-corr/` (`2026-11-30_*`)
- **Protected / untouched paths:** `experiments/01`–`69` (including upstream `68_corr_cov_mse_optimization_notes_check_start_30Nov2026` and `69_corr_vs_proper_fit_real_judges_adversarial_laws_lean_start_30Nov2026`), `paper_latex_and_notes/`, `~/agent-sync`
- **Paid API spend:** \$0.00 (`OPENAI_API_KEY` / `ANTHROPIC_API_KEY` unset; subscription CLIs only)

| Stage | Requested Model / Harness | Actual CLI / Model / Effort & Substitution Note | Images Inspected Directly | Verdict & Counts | Untracked Scratch Log |
|---|---|---|---|---|---|
| 1 | `carbon orchestrator high` (`agy`) | `agy --dangerously-skip-permissions --model gemini-pro-orchestrator` | Yes (`read_file` on 3 `.jpg` pages + `fig1`) | `FIXED` (crit `0`, maj `4`, fixed `6`, struct `IMPROVED`) | `qa_30Nov_exp68_stage1_agy_carbon_orch.log` |
| 2 | `astra 6.2 max` (`codex`) | `env -u OPENAI_API_KEY codex exec --dangerously-bypass-approvals-and-sandbox -m gpt-6.2-astra -c 'model_reasoning_effort="ultra"' -i ...` | Yes (`-i` attached all 3 `.jpg` pages + `fig1`; Drive bytes re-verified) | `FIXED` (crit `0`, maj `7`, fixed `10`, struct `IMPROVED`) | `qa_30Nov_exp68_stage2_codex_astra62_ultra.log` |
| 3 | `fable 5.2 max` (`claude`) | **Unmet Anthropic gate:** `~/.claude`, `~/.claude-vals`, `~/.claude-su` all `"loggedIn": false`, `claude-fable-5-2` absent from `agy models`, and `agy claude-opus-5-5-high` returned `RESOURCE_EXHAUSTED (429)` resetting in `6h41m26s`. Substituted fresh clean-eyes pass: `agy --dangerously-skip-permissions --model gemini-4-neon-xhigh` | Yes (`read_file` on 3 `.jpg` pages + `fig1`) | `FIXED` (crit `0`, maj `4`, fixed `4`, struct `PASS`) | `qa_30Nov_exp70_stage3.log` |

## Stage Verdicts (Verbatim)

### Stage 1 — `agy` (`gemini-pro-orchestrator`)

```text
VERDICT: FIXED
CRITICAL_ISSUES: 0
MAJOR_ISSUES: 4
FIXES_APPLIED: 6
STRUCTURAL: IMPROVED
SUMMARY: Inspected all 3 handwritten page images and fig1; fixed Brier normalization (expBrierDirectNum), standardized MSE centering, non-trivial Corr=+1 skewness/kurtosis Lean proofs (27 public theorems, 0 sorry, standard axioms), continuous 1-Wasserstein evaluation + y-label clipping in check_math_numerics.py/fig1 (8/8 PASS twice, 5/5 pytest passed), and minor transcription/doc mismatches with SHA-256 sync to Google Drive.
```

### Stage 2 — `codex` (`gpt-6.2-astra`, `model_reasoning_effort="ultra"`, 4 images attached)

```text
VERDICT: FIXED
CRITICAL_ISSUES: 0
MAJOR_ISSUES: 7
FIXES_APPLIED: 10
STRUCTURAL: IMPROVED
SUMMARY: Inspected all three handwritten pages and Figure 1, corrected the transcription, and verified the Drive copies byte for byte. Lean 4.36.0 compiled all 30 public theorems with zero placeholders and only standard axioms; all 8 numerical check groups passed twice with byte-identical output and figure, and all 9 pytest tests passed.
```

### Stage 3 — `agy` (`gemini-4-neon-xhigh`, clean-eyes substitute after Fable 5.2 / Anthropic 429)

```text
VERDICT: FIXED
CRITICAL_ISSUES: 0
MAJOR_ISSUES: 4
FIXES_APPLIED: 4
STRUCTURAL: PASS
SUMMARY: Inspected all 3 handwritten page images and Figure 1 directly, verified SHA-256 parity with Google Drive, confirmed all 30 core-Lean 4.36.0 theorems compile with standard axioms only (exact match to saved output), and confirmed byte-identical numerics across two runs plus 9/9 pytest passing. Fixed 4 remaining renumbering/documentation issues (Stage 2 receipt `# Experiment 68` header, broken `../68_...` link, and stale `test_exp68` `.pyc`; inaccurate `69ba09f..053d167` commit range in README and Stage 2 receipt; missing Experiment 70 special-case row in `docs/LEAN_TODO.md`; and index/date alignment in `experiments/README.md` and `docs/STATE_OF_EVIDENCE.md`) with upstream Exps 68–69 untouched and all checks re-verified green.
```

## Final Deterministic Verification (After Stage 3 Final Edit)

- **Lean 4.36.0 (`elan run leanprover/lean4:v4.36.0 lean experiments/70_.../lean/CorrCovMseAudit.lean`):** Exit `0`, `30` public theorems, zero `sorry`, standard axioms `[propext, Classical.choice, Quot.sound]` / subset, diff-identical to `results/lean_compile_output_30Nov2026.txt` (`LEAN_EXACT_MATCH`).
- **Numerics (`scripts/check_math_numerics.py` twice):** `8/8` check groups PASS, byte-identical across runs and matching `results/math_numerics_output_30Nov2026.txt` (`NUMERICS_EXACT_MATCH`).
- **Pytest (`~/uv_envs/no-gold-ref-judge/bin/pytest -q experiments/70_.../tests`):** `9 passed in 7.72s`.
- **Image & transcription SHA-256 parity (GitHub `sources/` == Google Drive `Agent Sync`):**
  - `2026-11-30_page1_conjectures_mse_zero_limit.jpg`: `d814a95e0f665f58467c7b4342d203ce6a64df0cb8e36ae33f9626ba414a31f2` (`490,188` bytes)
  - `2026-11-30_page2_corr_cov_indep_moments.jpg`: `584cf880ebbcea3d70d6575345393c40c914ef5af583cb5d3ada24d7c441f6ea` (`490,774` bytes)
  - `2026-11-30_page3_conclusion_always_wrong.jpg`: `9e0b46aa6e68a103e07309206e12362084841af4c5e4c1b948c84f0d07a01ccf` (`329,938` bytes)
  - `2026-11-30_TRANSCRIPTION_corr_cov_mse_notes.md`: `e91a666c91d7d3ebdd6b9850d61739b03ad6c069d248e1df87627d11b0c1f1ca`
