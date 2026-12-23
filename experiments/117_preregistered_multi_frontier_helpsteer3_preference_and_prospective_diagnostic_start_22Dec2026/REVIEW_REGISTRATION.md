# Pre-Freeze Registration Review & Resolution: Experiment 117

**Reviewer:** Independent Antigravity (`agy`) Registration Reviewer (`Gemini Carbon High`, read-only subagent `207a59af-ab84-4a8a-b6c0-699e33fba272`)  
**Date:** `2026-12-22` (prior to `REG_COMMIT` and `0` forecasts elicited)  
**Initial Verdict:** `GO-AFTER-FIXES` (3 BLOCKERS, 5 MINORS; core math, sign orientation, and zero-leakage design verified clean)  
**Post-Fix Pre-Freeze Status:** **ALL 3 BLOCKERS and ALL 5 MINORS RESOLVED PRIOR TO FREEZE**

## Summary of Findings & Pre-Freeze Resolutions

| ID | Severity | Finding | Pre-Freeze Resolution Applied |
| :--- | :--- | :--- | :--- |
| `BLOCKER-1` | Blocker | `PROTOCOL.md` line 9 specified `kappa_quad` and 5 downstream metrics (`win_a_mae`, `tie_mae`, `win_b_mae`, `acc_3way`, `aurc`) not yet wired in `run_exp117.py`. | Implemented `kappa_quad`, `aurc_1d`, `win_a_mae`, `tie_mae`, `win_b_mae`, `acc_3way_gain`, `aurc_gain`, and disagreement-stratified dispersion in `scripts/run_exp117.py`. |
| `BLOCKER-2` | Blocker | `load_prior_prompt_hashes()` in `prepare_exp117_data.py` checked `prompt_sha256` on `Exp 112` (which uses `group_id`) and compared `"USER: "`-prefixed `HelpSteer3` contexts against unprefixed `Arena 140k` prompts. Empirical check across all `2,017` rows confirmed only 1 non-English (`sql`) overlap and `0` overlaps in the `480` English sample. | Updated `load_prior_prompt_hashes()` to load committed `group_id`s from `Exp 112` and `Exp 98` plus `Exp 114` `prompt_sha256`s (`1,480` hashes checked), added `candidate_context_hashes()` checking raw & normalized unprefixed/prefixed turns, and rebuilt `manifest/sample_audit.json` (`prior_overlap_checked: 1480`, `prior_overlap_dropped: 0`, unchanged `counts_sha256`). |
| `BLOCKER-3` | Blocker | `verify_freeze()` only verified `EXP117_DIR` files and did not pin SHA-256 digests of external `Exp 116` (`exp116_locked_prospective_model.json`, `run_exp116_prospective_diagnostic.py`) and `Exp 115` (`run_exp115_synthesis.py`) dependencies. | Added `PINNED_EXTERNAL_SHA256` to `scripts/run_exp117.py` and verified both working-tree SHA-256 and `git show <REG_COMMIT>:<path>` blob SHA-256 inside `verify_freeze()`. |
| `MINOR-1` | Minor | Claude quota failover `p_idx` was batch-local and `range(2)` could not reach the 3rd profile; `"rate limit"` was checked before parsing JSON. | Shared `shared_p_idx` under `lock`, increased to `range(4)`, and parsed `stdout` JSON before checking rate-limit strings. |
| `MINOR-2` | Minor | Add `--sandbox --disable-slash-commands` to `agy` CLI and isolate manifest `task_id`s from prompts. | Added `--disable-slash-commands --sandbox` to `agy`, replaced `hs3/...` with batch-local anonymous IDs `p1..p6` in prompts, and parsed `stdout` first. |
| `MINOR-3` | Minor | Verify `task_id` membership and `batch_id` match in `run_exp117.py` `load_data()`. | Enforced `tid in expected_batch and obj.get("batch_id") == expected_batch[tid]`. |
| `MINOR-4` | Minor | Also report `locked_model_2feat` predictions from `Exp 116`. | Added `locked_2feat_pred_sp` and `locked_2feat_pred_pe` to `h117_prospective_exp116_test`. |
| `MINOR-5` | Minor | Expand `tests/test_exp117_guards.py` with `rps_vec` linearity, `swap` symmetry, and `aurc_1d` tests. | Added all 3 unit tests to `tests/test_exp117_guards.py`. |

## Audited Clean Dimensions (Confirmed by Reviewer)
- `480/480` unique `group_id`s, `3` human raters/pair (`1,440` votes), `min(len(val_u)) = 140 >= 100` across `1,000` bootstrap replicates (`PRIMARY_SEED = 202612117`).
- Exact `swap=True` negation (`-sc + 3`) verified on raw `HelpSteer3` rows (`row=627`, `row=1493`, `row=1352`).
- Zero test leakage in `Exp 116` prospective validation-only diagnostic, `val_skill > 0`, and CV5 recalibration; `0/480` items match `\[\s*\{`.
