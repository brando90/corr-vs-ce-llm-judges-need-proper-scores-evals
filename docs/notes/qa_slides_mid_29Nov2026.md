# Two-Stage Slide Mid QA Record (17-Slide Defense + Backup Deck), 11-29-2026

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/docs/notes/qa_slides_mid_29Nov2026.md>

**TLDR:** Updated the 17-slide Stanford PhD-defense-style deck (`12` main slides + `5` `BACKUP · 1/5`–`5/5` slides) in [`slides/aaai27_phd_defense_style/`](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/tree/main/slides/aaai27_phd_defense_style) against Phase 1 Mega QA baseline [`f63bc83`](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/commit/f63bc83a1bc0fea82c942f026656779e1664b63f) (`experiments/64..67`, `.tex`/`.bib`, `STATE_OF_EVIDENCE.md`, `LEAN_TODO.md`), rendered via LibreOffice `26.8.3.1`, visually inspected across all 17 rendered slide PNGs, mirrored to Google Drive `Agent Sync (human-readable)/judges-dont-need-psychometrics-or-corr/`, and completed a **2-stage sequential Mid QA** at **\$0.00** API spend. Stage 1 (`agy` `gemini-pro-orchestrator`) returned `VERDICT: FIXED` (`0` critical, `4` major, `10` fixes applied), and Stage 2 stepped-up ultra critical pass (`codex` `gpt-6.2-astra`, `model_reasoning_effort="ultra"`) returned `VERDICT: FIXED` (`1` critical, `14` major, `21` fixes applied, catching a reversed DICES 64/128 recalibrated-Pearson comparison on Slide 16 alongside Lean/proof-scope, empirical, citation, terminology, and layout fixes). Live Google Slides [`1q8mMb8Sz2CeSwYttd0EitcJlE9gojnKyzDYGPjz9UeI`](https://docs.google.com/presentation/d/1q8mMb8Sz2CeSwYttd0EitcJlE9gojnKyzDYGPjz9UeI/edit) was left untouched because slides 18–36 belong to a separate paper and CLI `gslides` OAuth is absent.

## Scope & Invocation Audit

- **Scientific baseline (`HEAD` before slides commit):** [`f63bc83a1bc0fea82c942f026656779e1664b63f`](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/commit/f63bc83a1bc0fea82c942f026656779e1664b63f)
- **Owned paths modified:** `slides/aaai27_phd_defense_style/` (`.pptx`, `.pptx.pdf`, `.pptx.md`, `.txt`, `.sha256.json`), `.slide-sync.json`, `docs/notes/qa_slides_mid_29Nov2026.md`, and Google Drive `Agent Sync (human-readable)/judges-dont-need-psychometrics-or-corr/2026-11-29_judges-psychometrics-corr-slides.{pptx,pdf}`
- **Protected / untouched paths:** `experiments/01`–`67`, `paper_latex_and_notes/AAAI_2027_EvalAIScientists_JudgesKL`, `~/agent-sync`, and live Google Slides `1q8mMb8Sz2CeSwYttd0EitcJlE9gojnKyzDYGPjz9UeI`
- **Paid API spend:** \$0.00 (`OPENAI_API_KEY` / `ANTHROPIC_API_KEY` unset; subscription CLIs only)

| Stage | CLI / Model / Effort | Role | Verdict & Counts | Untracked Scratch Log |
|---|---|---|---|---|
| 1 | `agy --dangerously-skip-permissions --model gemini-pro-orchestrator` | Independent slide & numeric QA (Google) | `FIXED` (crit `0`, maj `4`, fixed `10`, struct `IMPROVED`) | `qa_29Nov_slides_mid_stage1_agy_carbon.log` |
| 2 | `env -u OPENAI_API_KEY codex exec --dangerously-bypass-approvals-and-sandbox -m gpt-6.2-astra -c 'model_reasoning_effort="ultra"'` | Stepped-up critical verification pass (OpenAI) | `FIXED` (crit `1`, maj `14`, fixed `21`, struct `IMPROVED`) | `qa_29Nov_slides_mid_stage2_codex_ultra.log` |

## Stage Verdicts (Verbatim)

### Stage 1 — `agy` (`gemini-pro-orchestrator`)

```text
VERDICT: FIXED
CRITICAL_ISSUES: 0
MAJOR_ISSUES: 4
FIXES_APPLIED: 10
STRUCTURAL: IMPROVED
SUMMARY: Audited all 17 slides (faces, speaker notes, Lean/Exp 64–67 scope, citations, acronyms, directions, and sync hashes) against the paper LaTeX/bib, STATE_OF_EVIDENCE.md, LEAN_TODO.md, and experiment READMEs, finding and fixing 4 major issues (Slide 16 inverted KonIQ correlation arms, Slide 6 wrong figure number Fig. 2 vs. Fig. 1, Slide 4 missing finite-law Lean scope qualifier, and Slide 12 stale page-status quote) plus 6 acronym/comparator/direction improvements across Slides 3, 8, 13–17. Rebuilt, resynced, hash-verified, and visually inspected all modified slides with zero overflow and `all 1 slide deck(s) in sync`.
```

### Stage 2 — `codex` (`gpt-6.2-astra`, `model_reasoning_effort="ultra"`, critical pass)

```text
VERDICT: FIXED
CRITICAL_ISSUES: 1
MAJOR_ISSUES: 14
FIXES_APPLIED: 21
STRUCTURAL: IMPROVED
SUMMARY: Audited all 17 slide faces and notes, correcting the reversed DICES result, proof scope, empirical comparisons, citations, terminology, and layout. Both text companions, the rendered PDF, the manifests, and the Drive copies passed final verification.
```

## Key Findings Fixed Across Stages

- **Critical (Stage 2, Slide 16):** Corrected the reversed DICES-350/990 finding (`raw CE won from 4–8 ratings in 25/25 pairs; recalibrated Pearson had lower mean held-out ranked probability score (RPS) from 64 ratings on DICES-350 and 128 on DICES-990`, naming both comparators rather than attributing the 64/128 sustained advantage to cross-entropy (CE)).
- **Major (Stage 1, Slides 4, 6, 12, 16):** Fixed inverted KonIQ test correlation arms (`r = 0.645` CE vs. `0.685` Pearson at `0.1068` vs. `0.3072` RPS on Slide 16), corrected `Fig. 2.` → `Fig. 1.` on Slide 6, restored `(finite laws)` scope on Slide 4, and replaced Slide 12's stale `'until the restructure'` note.
- **Major (Stage 2, Slides 2–4, 7–9, 11–17):**
  - Tightened Lean vs. numerical vs. cited scope distinctions (finite-law `Point2.FinLaw.r_sq_identity`, binary polynomial identities/witnesses, numerical checks, and cited log-score strict propriety; distinct wrong forecasts can tie).
  - Separated majority-agreement, individual human–human agreement, chance-corrected Cohen's kappa, and negative skill branches on Experiments 46, 58, and 64 (`0/25` pre-registered kappa branch, `7/25` raw-agreement branch with negative soft skill, `4/25` post-hoc hard-verdict branch; `15/25` point errors > 5 percentage points with `13/25` intervals entirely above 5).
  - Refined Experiment 64 `N = 60` coded sample wording (`57/60 = 95.0%` papers from 2026 within the 2025–2026 search; descriptive count due to `NOT_TESTED_AS_REGISTERED` eligibility/coding limits) and the `49`-paper convenience sample details.
  - Clarified base-risk-normalized selection regret (Pearson minus cross-validated calibrated proper-risk regret; `20/20` lower means, `17/20` intervals below zero), `53/82` transfer reopenings vs. `0/10` between DICES sets, KonIQ/SummEval details, and `100` tested calibration ratings.
- **Minor & Visual Hygiene:** Distinguished Elangovan's stated Jensen–Shannon divergence vs. square-root Jensen–Shannon distance, expanded acronyms/units/directions across faces and speaker notes, adjusted native table frame extents and subtitle wrapping, and re-verified all 17 rendered PNGs with LibreOffice `26.8.3.1` + `pdftoppm`.

## Verified Artifacts & SHA-256 Checksums

- [`slides/aaai27_phd_defense_style/judges-psychometrics-corr-slides.pptx`](../slides/aaai27_phd_defense_style/judges-psychometrics-corr-slides.pptx): `401,760` bytes, SHA-256 `c0e8d86033cf4cec61bcdb3efe849f26fdf26df7ab13d4ae0da4fa29ca6e2435`
- [`slides/aaai27_phd_defense_style/judges-psychometrics-corr-slides.pptx.pdf`](../slides/aaai27_phd_defense_style/judges-psychometrics-corr-slides.pptx.pdf): `1,017,994` bytes, SHA-256 `fb3fda37352e353a22c71678b8b05650c6ecb08162d9f4c744720e76c08e9f`
- [`slides/aaai27_phd_defense_style/judges-psychometrics-corr-slides.pptx.md`](../slides/aaai27_phd_defense_style/judges-psychometrics-corr-slides.pptx.md): `68,075` bytes, SHA-256 `65cdc89e349fc08d91b9e1bdb31ed93ba8647af5904cf18b435e83cb230337b1`
- [`slides/aaai27_phd_defense_style/judges-psychometrics-corr-slides.txt`](../slides/aaai27_phd_defense_style/judges-psychometrics-corr-slides.txt): `69,350` bytes, SHA-256 `93469d119d424ce07adc9859525f58e8956b51c72b50e40a6c98b7a1037551ee`
- Google Drive `Agent Sync (human-readable)/judges-dont-need-psychometrics-or-corr/`:
  - `2026-11-29_judges-psychometrics-corr-slides.pptx` (SHA-256 `c0e8d86033cf4cec61bcdb3efe849f26fdf26df7ab13d4ae0da4fa29ca6e2435`)
  - `2026-11-29_judges-psychometrics-corr-slides.pdf` (SHA-256 `fb3fda37352e353a22c71678b8b05650c6ecb08162d9f4c744720e76c08e9f`)
- Freshness gate: `python3 ~/agents-config/scripts/sync_slide_decks.py --check slides/aaai27_phd_defense_style/judges-psychometrics-corr-slides.pptx` → `all 1 slide deck(s) in sync`.
