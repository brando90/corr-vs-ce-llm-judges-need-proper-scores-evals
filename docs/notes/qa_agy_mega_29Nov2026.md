# Three-Stage Mega QA Record, 11-29-2026

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/docs/notes/qa_agy_mega_29Nov2026.md>

**TLDR:** Three-stage sequential cross-company **Mega QA** from base commit `918245cadc795339393657a16858d274333abbc4` through [`463b6e3`](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/commit/463b6e3) (covering Experiments 64–67, `f225490`, `b91215d`, paper updates, and docs; `slides/` kept untouched for separate slide rebuild + Mid QA) completed at **\$0.00** API spend. Stage 1 (`agy` `gemini-pro-orchestrator`, landed in `463b6e3`), Stage 2 (`codex` `gpt-6.2-astra` `ultra`, `FIXED`: 6 major issues / 14 fixes), and Stage 3 (`agy` `gemini-4-carbon-high` clean-eyes substitute after Anthropic `claude-opus-5-5-high` hit a 429 quota reset and standalone `~/.claude*` profiles reported logged out; `FIXED`: 0 critical, 0 major, 3 minor provenance/receipt syncs). Full scratch logs (`qa_29Nov_light_agy_carbon_orch.log`, `qa_29Nov_mega_stage2_codex_astra62_ultra.log`, `qa_29Nov_mega_stage3_agy_carbon_high.log`) remain untracked outside Git.

## Scope & Invocation Audit

- **Original base (`QA_BASE`):** `918245cadc795339393657a16858d274333abbc4`
- **Owned paths:** `paper_latex_and_notes/AAAI_2027_EvalAIScientists_JudgesKL`, `experiments/64_systematic_2025_2026_judge_and_agent_audit_mechanisms_and_lean_proofs_start_28Nov2026`, `experiments/65_elangovan_table6_recompute_binned_jsd_and_alpha_start_28Nov2026`, `experiments/66_sampled_vs_mean_readout_rank_correlations_counterexample_start_28Nov2026`, `experiments/67_audit_item_level_strict_scores_against_human_ratings_counts_start_28Nov2026`, `docs/STATE_OF_EVIDENCE.md`, `docs/LEAN_TODO.md`, `docs/notes`
- **Protected / untouched paths:** `experiments/01`–`63`, `slides/` (audited read-only in Stage 1 [`qa_agy_light_29Nov2026.md`](qa_agy_light_29Nov2026.md), rebuilt separately afterward), `~/agent-sync`, `Co-authors` line in paper `README.md`, and Brando's open paper choices (`E1`–`E6` abstract trim, `6p -> 4p` venue cut)
- **Paid API spend:** \$0.00 (`OPENAI_API_KEY` / `ANTHROPIC_API_KEY` unset; subscription CLIs only)

| Stage | Requested CLI / Model / Effort | Actual CLI / Model / Effort & Substitution Note | Role | Verdict & Counts | Untracked Scratch Log |
|---|---|---|---|---|---|
| 1 | `agy` `gemini-pro-orchestrator` `--effort high` | CLI rejected `--effort high` as unsupported; ran `agy --dangerously-skip-permissions --model gemini-pro-orchestrator -p ...` (landed in [`463b6e3`](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/commit/463b6e3)) | Acceptance (Google) | `FIXED` (crit 0, maj 2, fixed 3, struct `IMPROVED`) | `qa_29Nov_light_agy_carbon_orch.log` |
| 2 | `codex` `gpt-6.2-astra` `ultra` | `env -u OPENAI_API_KEY codex exec --dangerously-bypass-approvals-and-sandbox -m gpt-6.2-astra -c 'model_reasoning_effort="ultra"'` | Acceptance (OpenAI) | `FIXED` (crit 0, maj 6, fixed 14, struct `IMPROVED`) | `qa_29Nov_mega_stage2_codex_astra62_ultra.log` |
| 3 | `agy` `claude-opus-5-5-high` (since `~/.claude`, `~/.claude-vals`, `~/.claude-su` all `"loggedIn": false`) | `agy --model claude-opus-5-5-high` failed `RESOURCE_EXHAUSTED (code 429): Third-party quota reached` (resets in 26h40m); substituted fresh clean-eyes opposite-company reviewer relative to Stage 2 Codex: `agy --dangerously-skip-permissions --model gemini-4-carbon-high -p ...` | Clean-eyes verification (Google substitute; Anthropic unavailable) | `FIXED` (crit 0, maj 0, fixed 3, struct `PASS`) | `qa_29Nov_mega_stage3_agy_carbon_high.log` |

## Stage Verdicts (Verbatim)

### Stage 1 — `agy` (`gemini-pro-orchestrator`, committed in `463b6e3`)

```text
VERDICT: FIXED
CRITICAL_ISSUES: 0
MAJOR_ISSUES: 2
FIXES_APPLIED: 3
STRUCTURAL: IMPROVED
SUMMARY: Fixed the 32-vs-33-page arXiv count mismatch in paper README.md, clarified the 60-vs-57 denominator wording in 11-supplementary-related-work.tex (rebuilt both PDFs with 0 warnings/overfull boxes/anonymization hits), and appended the missing Experiments 65–67 ledger row in docs/STATE_OF_EVIDENCE.md; all 32 pytest checks, Lean 4.36.0 proofs, and slides SHA-256 verification pass, with slide-by-slide Google Slides recommendations listed above.
```

### Stage 2 — `codex` (`gpt-6.2-astra`, `ultra`)

```text
VERDICT: FIXED
CRITICAL_ISSUES: 0
MAJOR_ISSUES: 6
FIXES_APPLIED: 14
STRUCTURAL: IMPROVED
SUMMARY: The corrected census still yields 57/60 as a descriptive count, and correcting the scoring of tied verdicts preserves all four post-hoc findings. All 35 tests passed, all nine Lean declarations reproduced the saved compiler output, and both PDFs rebuilt with zero overfull boxes or undefined references. The venue PDF passed anonymization checks, and its main body extends onto page 7.
```

Key Stage 2 fixes across Experiments 64–67, Lean docs, and paper:
- Exp 64 audit & scripts: refined `NOT_TESTED_AS_REGISTERED` census hypothesis wording, re-scored tied verdicts uniformly in `hard_verdict_item_risk` (`-0.297 → -0.318`, `-0.315 → -0.341/-0.344`, `-0.437/-0.393/-0.320 → -0.443/-0.451/-0.367` across affected rows while preserving all four post-hoc findings), clarified mean DICES judge-to-human entropy ratio (`0.747`, range `0.560–0.966`), regenerated Exp 64 CSV/JSON/TXT/PNGs and expanded `test_exp64.py` (`35` total tests across Exps 64–67).
- Lean & docs: added Experiment 64 `T1` signed normalized ratio / converse scope row in `docs/LEAN_TODO.md`, updated `11-supplementary-related-work.tex` + `00_main.bib` + paper `README.md`, and rebuilt both PDFs (`16` pp. venue, `33` pp. arXiv, `0` warnings / `0` overfull boxes).

### Stage 3 — `agy` (`gemini-4-carbon-high`, fresh clean-eyes pass)

```text
VERDICT: FIXED
CRITICAL_ISSUES: 0
MAJOR_ISSUES: 0
FIXES_APPLIED: 3
STRUCTURAL: PASS
SUMMARY: Independently verified all Stage 2 fixes, Lean 4.36.0 proofs (`9` theorems, zero `sorry`), exact numerics, 35 pytest checks, primary citations, and both venue (`16` pp., anonymized) and arXiv (`33` pp.) PDFs with 0 critical or major issues. Applied 3 minor provenance/receipt syncs in Exp 64's fact-check headers, Exp 67's saved `pytest_output.txt`, and `docs/STATE_OF_EVIDENCE.md`'s 11-29-2026 $0.00 ledger row.
```

## Final Deterministic Verification (After Last Edit)

- `pytest -q experiments/64_*/tests experiments/65_*/tests experiments/66_*/tests experiments/67_*/tests` (`~/uv_envs/no-gold-ref-judge/bin/pytest`): `35 passed`.
- `experiments/64_*/lean/AgreementKappaAudit.lean`: compiles under Lean `4.36.0` matching `compile_output_28Nov2026.txt` (`9` public theorems, zero `sorry`, standard axioms `[propext, Quot.sound]` or empty).
- `python3 -I -B docs/notes/abstract_wordcount_28Nov2026.py`: `219` words; `latex_sentence_lines.py --check 1-abstract.tex`: pass.
- [`00_main_aaai_2027.pdf`](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/paper_latex_and_notes/AAAI_2027_EvalAIScientists_JudgesKL/00_main_aaai_2027.pdf) (`16` pages) and [`00_main_arxiv.pdf`](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/paper_latex_and_notes/AAAI_2027_EvalAIScientists_JudgesKL/00_main_arxiv.pdf) (`33` pages): `0` LaTeX errors, `0` overfull boxes, `0` undefined citations/references; double-blind anonymization check on venue PDF clean.
