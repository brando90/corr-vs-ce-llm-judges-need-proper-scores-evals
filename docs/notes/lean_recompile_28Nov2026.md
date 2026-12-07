# Lean recompile of every Lean file the paper and notes cite, 11-28-2026

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/docs/notes/lean_recompile_28Nov2026.md>

**TLDR:** On 11-28-2026 I recompiled the 30 Lean files that the paper, the notes and `docs/LEAN_TODO.md` cite, from the committed sources at commit aafdfea, with Lean 4.36.0 and Mathlib `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`. 29 compile with exit code 0, no `sorry` or `admit`, and every printed `#print axioms` line (273 in total) lists only axioms among `propext`, `Classical.choice` and `Quot.sound`. One file fails: the frozen Experiment 18 file `math/CEvsCorr.lean`, written for Lean 4.22.0, now stops at line 41 with "No goals to be solved" (a trailing `ring` after a `field_simp` that now closes the goal); it was left as is. This note also **corrects an earlier statement**: the 11-28-2026 report and `docs/STATE_OF_EVIDENCE.md` said that no Lean toolchain was on the machine. The toolchain was installed at `/root/.elan/bin/lean`, which is not on the default `PATH`.

**As of:** 11-28-2026, Saturday, Pacific time. The run took 2026-11-28T19:23:39Z to 19:35:53Z. CPU only, $0.

## What was run

- Toolchain: `Lean (version 4.36.0, x86_64-unknown-linux-gnu, commit 611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9, Release)`; `lean-toolchain` of the Mathlib project used: `leanprover/lean4:v4.36.0`.
- Mathlib: revision `fc4f59e577feb1a4956671bc04ac18aaaf8cd842` (tag `v4.36.0`), the Mathlib build already present on this machine in the project `/tmp/leanproj` (file timestamps 2026-11-26 11:24 to 11:34; the toolchain `leanprover--lean4---v4.36.0` is under `/root/.elan/toolchains`); nothing was rebuilt in this run. Dependencies on `LEAN_PATH`: Cli, batteries, Qq, aesop, proofwidgets, importGraph, LeanSearchClient, plausible, mathlib (each package's `.lake/build/lib/lean`).
- Command per file: `LEAN_PATH=<the nine package paths> lean <file>`; the two multi-module projects (`Point2` and `ProperScoring`) were compiled module by module in dependency order with `lean -R . -o <module>.olean -i <module>.ilean`, then their `Axioms.lean` file. The exact script is [`lean_recompile_28Nov2026_outputs/compile_all.sh`](lean_recompile_28Nov2026_outputs/compile_all.sh); the per-file summary is [`summary.txt`](lean_recompile_28Nov2026_outputs/summary.txt); each file's compiler output is `lean_recompile_28Nov2026_outputs/<name>.txt` (84 KB in total).
- Source: the committed files at HEAD `aafdfea`, not edited.
- Scan of all outputs: no occurrence of `sorry` or `admit`; no `declaration uses` warning; the only warnings are linter notes (unused simp arguments and unused variable names in `ProperScoring/Basic.lean`, `ProperScoring/Counterexamples.lean`, `Point2/Encodings.lean`); 273 `depends on axioms` lines, each a subset of the three standard axioms (the core-Lean files `Point1Checks.lean` and `SanmiPitch.lean` use only `propext` and `Quot.sound`, which is a subset).

## Result per file

Columns: exit code of `lean` (0 means it compiled); seconds; number of `#print axioms` lines in the output; whether every such line lists only axioms among the standard three; whether the output mentions `sorry` or `admit`. A file with 0 `#print axioms` lines is a library module whose axioms are printed by its project's `Axioms.lean` row. A `*` in a path stands for the single folder of that experiment number (the folder names are in `experiments/`).

| File | Exit code | Seconds | `#print axioms` lines | Only standard axioms | `sorry` or `admit` |
|---|---|---|---|---|---|
| `paper_latex_and_notes/AAAI_2027_EvalAIScientists_JudgesKL/checks/HalfBrierRps.lean` | 0 | 2 | 6 | yes | no |
| `docs/notes/point1_support_27Nov2026/Point1Checks.lean` | 0 | 0 | 7 | yes | no |
| `docs/notes/point2_support_27Nov2026/Point2WorkedExamples.lean` | 0 | 1 | 6 | yes | no |
| `experiments/35_brier_vs_corr_math_l2_pearson_lean_start_26Nov2026/BrierCorr.lean` | 0 | 1 | 9 | yes | no |
| `experiments/36_sanmi_distributional_pitch_anti_proper_corr_start_26Nov2026/SanmiPitch.lean` | 0 | 2 | 20 | yes | no |
| `experiments/35_brier_vs_corr_math_l2_pearson_lean_start_26Nov2026/extended_checks_11-26-2026/gemini_plan_claims_audit_11-26-2026/PlanClaims.lean` | 0 | 358 | 21 | yes | no |
| `experiments/53_exp41_heads_as_skill_scores_with_item_bootstrap_cis_start_27Nov2026/lean/UncertaintyTerm.lean` | 0 | 16 | 4 | yes | no |
| `docs/notes/point2_support_27Nov2026/lean/Point2/Moments.lean` | 0 | 19 | 0 | yes | no |
| `docs/notes/point2_support_27Nov2026/lean/Point2/Encodings.lean` | 0 | 18 | 0 | yes | no |
| `docs/notes/point2_support_27Nov2026/lean/Point2/SampledReadout.lean` | 0 | 20 | 0 | yes | no |
| `docs/notes/point2_support_27Nov2026/lean/Point2/Murphy.lean` | 0 | 18 | 0 | yes | no |
| `docs/notes/point2_support_27Nov2026/lean/Point2/Ranks.lean` | 0 | 19 | 0 | yes | no |
| `docs/notes/point2_support_27Nov2026/lean/Point2.lean` | 0 | 17 | 0 | yes | no |
| `docs/notes/point2_support_27Nov2026/lean/Axioms.lean` | 0 | 17 | 43 | yes | no |
| `experiments/35_brier_vs_corr_math_l2_pearson_lean_start_26Nov2026/extended_checks_11-26-2026/lean/ProperScoring/Basic.lean` | 0 | 19 | 0 | yes | no |
| `experiments/35_brier_vs_corr_math_l2_pearson_lean_start_26Nov2026/extended_checks_11-26-2026/lean/ProperScoring/Counterexamples.lean` | 0 | 18 | 0 | yes | no |
| `experiments/35_brier_vs_corr_math_l2_pearson_lean_start_26Nov2026/extended_checks_11-26-2026/lean/ProperScoring.lean` | 0 | 17 | 0 | yes | no |
| `experiments/35_brier_vs_corr_math_l2_pearson_lean_start_26Nov2026/extended_checks_11-26-2026/lean/Axioms.lean` | 0 | 18 | 18 | yes | no |
| `experiments/35_*/extended_checks_11-26-2026/claims_audit_11-26-2026/AuditClaims.lean` | 0 | 22 | 0 | yes | no |
| `experiments/35_*/extended_checks_11-26-2026/brier_proper_6437_style_11-26-2026/Brier6437.lean` | 0 | 18 | 5 | yes | no |
| `experiments/35_*/extended_checks_11-26-2026/squared_difference_vs_distribution_11-26-2026/MeanMatching.lean` | 0 | 19 | 0 | yes | no |
| `experiments/37_*/CorrFirstMomentCCA.lean` | 0 | 1 | 35 | yes | no |
| `experiments/38_*/CkaOpd.lean` | 0 | 2 | 21 | yes | no |
| `experiments/39_*/checks/lean/VDelta.lean` | 0 | 1 | 12 | yes | no |
| `experiments/41_*/lean/AllocationAndClosedForms.lean` | 0 | 19 | 17 | yes | no |
| `experiments/41_*/lean/E40_theorems.lean` | 0 | 20 | 23 | yes | no |
| `experiments/40_*/theory/GTheory.lean` | 0 | 3 | 9 | yes | no |
| `experiments/42_*/theory/SimPop.lean` | 0 | 1 | 17 | yes | no |
| `experiments/18_*/math/CEvsCorr.lean` | **1** | 18 | 0 | yes | no |
| `experiments/18_*/conditional_shape_and_rating_budget/scripts/PearsonLoss.lean` | 0 | 30 | 0 | yes | no |

## What this changes

1. Every Lean-checked label in `docs/LEAN_TODO.md` that names one of the 29 files that compile is confirmed against the 4.36.0 and Mathlib `fc4f59e5` pins. The `Point2` and `ProperScoring` projects, `PlanClaims.lean` (`PlanAudit.Model.anti_proper`, the square-root form), `UncertaintyTerm.lean`, `Point1Checks.lean` and `HalfBrierRps.lean` all compile.
2. Experiment 18's `CEvsCorr.lean` is **not** confirmed under 4.36.0. Its theorem statements are unchanged and its documented environment is Lean 4.22.0 with Mathlib `79e94a093aff4a60fb1b1f92d9681e407124c2ca` (`experiments/18_*/MATH_11-21-2026.md`, "Reproduce the Lean check"); on 4.36.0 the proof breaks at one line (`field_simp` followed by `ring` in `scale_cancels`, line 41). The paper does not cite that file for a claim. Because the experiment is frozen, the file was not edited here; the repair is a one-line deletion that Brando can authorize.
3. The earlier sentence "Lean was not compiled in this session (no toolchain on the box)" (`docs/STATE_OF_EVIDENCE.md`, the 11-28-2026 report, section 9.1, and the session snapshot) was wrong and is replaced by this note. The file `MegaQA28Nov.lean` of [Experiment 63](../../experiments/63_claim_checks_after_second_mega_qa_start_28Nov2026/README.md) was compiled separately, with its output next to it.

## Not covered

- This is a compile check of the committed files. It does not check that a theorem's English statement in the paper matches the Lean statement; that comparison is in the `docs/LEAN_TODO.md` rows and in the Fable 5.2 review (`docs/notes/qa_fable52_mega_28Nov2026.md`), which read the statements but did not compile.
- The rows marked "numerically checked, Lean pending" and "paper proof, not yet Lean-checked" in `docs/LEAN_TODO.md` remain so.
