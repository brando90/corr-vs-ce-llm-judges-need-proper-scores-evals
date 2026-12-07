# Mid QA Report — Experiment 72 (11-30-2026)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/72_irt_properness_misspecification_validation_lean_start_30Nov2026/qa/MID_QA_REPORT_11-30-2026.md>

**Scope reviewed:** Strictly Experiment 72 (`experiments/72_irt_properness_misspecification_validation_lean_start_30Nov2026/`, `paper_latex_and_notes/mega_tech_report/results/72_irt_properness_misspecification.tex`, `docs/LEAN_TODO.md`, `docs/STATE_OF_EVIDENCE.md`, and Experiment 72's row in `experiments/README.md`). Zero modifications or reads of `experiments/71_*` or lines `73_`/`74_` in `experiments/README.md`.

---

## Stage 1 Review — `gemini-4-carbon-high` (Read-Only CLI Audit)

- **Command:** `env -u ANTHROPIC_API_KEY -u OPENAI_API_KEY -u GEMINI_API_KEY agy --dangerously-skip-permissions --model gemini-4-carbon-high --print="$QA_PROMPT_S1" < /dev/null`
- **Raw log:** `qa/stage1_carbon_raw.txt`
- **Verdict:** **FAIL** (`2` Blockers, `6` Majors, `3` Minors)

| # | Severity | Finding | Resolution Applied & Verified |
|---|---|---|---|
| 1 | **Blocker** | Stale/mismatched Study A & C numbers (`active_test_items = 591 / 1437`, Brier, Spearman, 95% CIs) across `results.md`, `72_*.tex`, `GDOC_COMPANION`, and derivation | Wrote `scripts/verify_doc_numbers.py` (`--print-tables` and `--check`); regenerated all tables verbatim from JSON and verified `0` mismatches |
| 2 | **Blocker** | Broken `github.com/brandomiranda/...` URLs (should be `brando90`) + missing `qa/MID_QA_REPORT_11-30-2026.md` | Fixed all `brandomiranda` URLs to `brando90`; enforced in `verify_doc_numbers.py --check`; wrote this report |
| 3 | **Major** | Lean Group 3 (`two_pl_unrestricted_strict_kl_floor`) proved pointwise `0 < KL` rather than uniform infimum `∃ ε > 0` | Proved elementary uniform infimum `two_pl_unrestricted_uniform_kl_floor` and `two_pl_rank2_crossover_uniform_floor` in `Basic.lean` (zero `sorry`, standard axioms) |
| 4 | **Major** | Derivation Section 1 used $\tau_{i,m-1}$ while Section 3 transformed undefined $b_{i,k}$ | Defined $b_{i,k} = \tau_{i,k}/a_i$, proved `grm_intercept_affine_invariant` in Lean, and wrote both transforms explicitly in derivation |
| 5 | **Major** | Bootstrap `p = 0.0` without `(r + 1)/(B + 1)` and invalid `Holm p < 0.001` at `B = 2,000` | Switched `item_clustered_bootstrap_diff` to Phipson–Smyth `(r + 1)/(B + 1)` at `B = 10,000` (`min p_raw ≈ 0.0002`, valid `Holm < 0.001` at `m = 4`) |
| 6 | **Major** | S1 saved train-rater correlation (`0.9531`) as `"theta_test_pearson_r"` | Split into `"theta_train_pearson_r"` (`0.9531`) and genuine held-out `"theta_test_pearson_r"` (`0.9738`) |
| 7 | **Major** | Study B1 `"copula"` was univariate Platt scaling; empirical cell-product axis/causal confusion | Added genuine 4D Gaussian copula (`joint_brier = 0.4012` vs 1D `0.4211`) holding exact 1D GRM marginals fixed, plus renamed Platt (`0.3981`) |
| 8 | **Major** | Study B2 cross-benchmark (`ChaosNLI -> DICES`) tuned `L2` on fold-0 `I_anch` overlapping `I_dices` | Nested per-fold `L2` selection strictly on `(tr_j, I_chaos)` only (zero `I_dices` overlap) |
| 9 | **Minor** | Population 2PL MLE scope & `0 < vecVar s` for `r = +1` | Tightened docstring (`irt_mle_well_specified_unique_probs`) and proved `affine_pearson_eq_one_of_var_pos` in Lean |
| 10 | **Minor** | Unlogged `PROTOCOL.md` deviations, Study C `a_te` labeling, Skill CI formula | Logged Section 7 Amendments in `PROTOCOL.md`, added out-of-sample `irt_a_tr`, labeled `irt_a_te` descriptive, switched Skill CI to paired bootstrap draws |
| 11 | **Minor** | Incompatible single-axis Fig 1B/1C/3A, Table 2 row 8 metric order, xdim `—` fields | Rebuilt Fig 1B/1C/3A with dual y-axes, labeled Table 2 row 8 `nRPS(Astra) - nRPS(Opus)`, filled `Skill`/`Brier`/`TVD` for SummEval `xdim` |

---

## Stage 2 Review — Codex `gpt-6-astra` (`ultra` effort, Cross-Company Read-Only Audit)

- **Command:** `env -u ANTHROPIC_API_KEY -u OPENAI_API_KEY -u GEMINI_API_KEY codex exec --dangerously-bypass-approvals-and-sandbox -m gpt-6-astra -c 'model_reasoning_effort="ultra"' "$QA_PROMPT_S2" < /dev/null`
- **Raw log:** `qa/stage2_astra_raw.txt`
- **Verdict:** **FAIL** (`6` Majors, `2` Minors; Stage 2 confirmed clean Lean build, `8/8` pytest, deterministic `check_irt_theorems.py`, `15/15` gradient checks `< 4.39e-10`, Study A/C JSON consistency, and all 3 figures + 5 PDF pages)

| # | Severity | Finding | Resolution Applied & Verified |
|---|---|---|---|
| 1 | **Major** | Study B1 still used fold-0 non-nested `L2` selection reused across folds 1–3 | Nested Study B1 `L2` inside every outer CV fold separately for within-CV and cross-dim on `(tr_sys, A_anch)`; re-ran `real_data_irt_study.py` (`236.43s`) |
| 2 | **Major** | 3-expert empirical cell-product decomposition mixes finite-$m=3$ variance with L2 shrinkage (`0.1412` on pure dependent binary test) | Removed causal shrinkage/dependence labels; kept `cell_emp_marginal_product_mean` descriptive and grounded the local-independence comparison on the **fixed-marginal** 4D Gaussian copula vs 1D independent product (`0.4211 -> 0.4012`, `p < 0.001`) |
| 3 | **Major** | Headline misstated uniform floor hypothesis (`any rank-2 logit matrix` vs nonzero logit-difference determinant `det(ΔL) != 0`) | Updated prose across `results.md`, `README.md`, `derivation/`, `GDOC_COMPANION` to require nonzero $2\times 2$ **logit-difference** determinant $\det(\Delta L) \neq 0$ |
| 4 | **Major** | Derivation page 1 wrote `"arbitrarily worse cross-entropy and Brier risk"`, though Brier is bounded in $[0, 2]$ | Changed to `"arbitrarily worse cross-entropy and strictly positive Brier degradation"` |
| 5 | **Major** | Unbounded MSE labeled Lean-checked while `Basic.lean` had only fixed witness `365/3 > 100` | Proved universally quantified `affine_corr_one_unbounded_mse` (`∀ T, ∃ c d, 0 < c ∧ order ∧ r=1 ∧ T < vecMSE s' s`) in `Basic.lean` + `Axioms.lean` (`44` declarations) |
| 6 | **Major** | H4 omitted matched-target transfer degradation check | Added `within_dist_on_con_rel` (`0.0919 -> 0.0965`, `+0.0045`, `p < 0.001`) and Exp 46 `within_dist_on_shared_dices` (`0.3726 -> 0.4716`, `+0.0989`, `p < 0.001`), and updated H4 verdict honestly to **PARTIALLY SUPPORTED** (SummEval nested Within-CV `1D - 3D` is `+0.0014`, `p_holm = 0.113`) |
| 7 | **Minor** | `check_irt_theorems.py` missed assertions on `max_err_grm_int` and `max_pyth_err` | Added both assertions against `TOL = 1e-12`; verified re-run |
| 8 | **Minor** | H3 said `4/4` even though `1D marginal` significantly beat `item_only` on Offensiveness (`-0.0030`, `p_holm = 0.0024`) | Corrected H3 count to `3/4` (`>= 3/4` threshold still met -> **SUPPORTED**) |

---

## Final Deterministic Verification (After All Stage 2 Fixes)

- **Lean 4.36.0 (`lake build && lake env lean Axioms.lean`):** Passed cleanly (`44/44` declarations depend only on `[propext, Classical.choice, Quot.sound]`, zero `sorry`; saved in `lean/build_output_30Nov2026.txt` & `lean/axioms_output_30Nov2026.txt`).
- **Deterministic numerics (`scripts/check_irt_theorems.py` run twice + `diff -u`):** Byte-identical `6/6 groups passed (ALL_OK=True)` (saved in `results/theorem_numerics_output_30Nov2026.txt`).
- **Unit & gradient tests (`pytest -q tests`):** `8 passed in 1.81s` (saved in `results/pytest_output_30Nov2026.txt`).
- **JSON-to-Doc consistency (`scripts/verify_doc_numbers.py --check`):** Passed (`0` discrepancies across all Study A/B/C/Synthetic/URL/`B=10,000` checks).
- **PDF builds & visual inspection:** Both `derivation/irt_properness_derivation_11-30-2026.pdf` (5 pages, zero `Overfull \hbox`) and `paper_latex_and_notes/mega_tech_report/mega_tech_report.pdf` built with exit 0 and visually verified.
