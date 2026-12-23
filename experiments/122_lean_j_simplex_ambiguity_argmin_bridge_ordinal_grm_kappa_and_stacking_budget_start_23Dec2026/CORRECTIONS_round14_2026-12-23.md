# Experiment 122 — Round 14 Corrections & Reading Record (2026-12-23)

This file records corrections and clarifications to the Round 13 (commit `939b91e`) evidence records for Experiment 122. Original frozen files (`PROTOCOL.md`, `RESULTS.md`, `results/exp122_results.json`, `results/lean_check_122_report.json`, `results/numerical_check_122_report.json`) are preserved unchanged. New Round 14 receipts are saved alongside them.

---

## Correction 1 — Exploratory / Post Hoc Status (Prior Exposure)

Both `PROTOCOL.md` and `RESULTS.md` first appeared together in commit `939b91e` (Round 13, 2026-12-23). The protocol was **not** committed before the analysis script ran. These results are **exploratory / post hoc** with **prior exposure**: the same 12 pools (and the 7 primary corpora) were used in earlier experiments (Exps 94, 96, 112, 112b, 113A, 116, 117, 118, 119, 120). They must not be cited as preregistered confirmatory evidence. The repo's confirmatory standard (AGENTS.md, "Three-pillar research standard") requires `PROTOCOL.md` committed before analysis, item-clustered bootstrap with **at least 1,000 draws**, and Holm-Bonferroni across declared cells — none of which this experiment satisfies (see Correction 9).

## Correction 2 — Adverse Brier Results for Regularized CE (Previously Omitted)

The Round 13 `RESULTS.md` Part B table reported only nRPS and W1 columns and stated unqualified "beats" language (e.g., "`Ordinal nRPS` also beats … even regularized log-score (`+2.63` sp, `0/12` CIs `< 0` on both nRPS and W1)"). The frozen `results/exp122_results.json` contains Brier-score results (`part_b_summary_brier_sp`) that were **not reported** in `RESULTS.md` and that are **adverse** to the nRPS selector:

**Brier score (sp), subtraction = alternative selector minus nRPS selector; negative favors the alternative (regularized CE):**

| Subset | reg-CE Brier mean (sp) | n CI below 0 | n CI above 0 |
| --- | ---: | ---: | ---: |
| all-12 | **−0.69** | **1** | 0 |
| dedup-11 | −0.77 | 1 | 0 |
| primary-7 | **−1.20** | **1** | 0 |

On held-out Brier score, the regularized cross-entropy selector (ε=0.01) **outperforms** the nRPS selector on average (negative mean = alternative has lower Brier = better), with one below-zero interval in each subset. This is an order-blind proper score on which reg-CE leads.

**nRPS (sp), subtraction = alternative minus nRPS; positive favors nRPS:**

| Subset | reg-CE nRPS mean (sp) | n CI above 0 | n CI below 0 |
| --- | ---: | ---: | ---: |
| all-12 | +2.63 | **1** | 0 |
| primary-7 | +4.46 | 1 | 0 |

On nRPS, only **1/12** pools have a reg-CE interval entirely above zero (i.e., only 1/12 intervals favor nRPS with certainty). The Round 13 "`0/12` CIs `< 0`" framing was technically true (no interval favored reg-CE on nRPS) but misleadingly omitted that only 1/12 intervals favored nRPS, and omitted the adverse Brier result entirely. All unqualified "beats" claims in `RESULTS.md` Part B should be read as "has a higher mean on this metric across these pools" — not as statistically confirmed superiority.

## Correction 3 — Base Forecast Construction (Exp 122)

The baseline forecast used for skill-point (sp) normalization in Exp 122 Part B is `E116.floor_renorm(H[val_pool].mean(axis=0))` — the mean empirical human rating distribution over **all** items in the validation pool (`val_pool`), **not** the `n` sampled votes (`vi`) used for selector fitting. The baseline is therefore fit on a larger set than the selector training data. In Exp 123 (see its correction record), the baseline is fit from `H[test_idx]` and evaluated on the same `H[test_idx]`, making those skill values **test-plug-in descriptive** rather than out-of-sample deployment estimates.

## Correction 4 — Unsupported "Bessel-unbiased 6/7" Sensitivity Claim

The claim that "6/7 remain positive under Bessel-unbiased $\frac{R_i}{R_i-1}U_{\text{RPS}}(\hat H_i)$" appears in the paper file `paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/B_overnight_appendix.tex` (line 427), **not** in this experiment folder. No script in `experiments/122…/` or `experiments/123…/` computes any Bessel-unbiased correction. This analysis was **never run** and the claim is **unsupported**. It is flagged here so the parent session can remove or correct it in the paper. No Bessel correction exists in any experiment script; do not cite it.

## Correction 5 — `ordinal_grm_discrimination` Is a Pooled Cumulative Binary-Logit Common-Slope Proxy, Not Samejima GRM MLE

The function `ordinal_grm_discrimination` in `scripts/run_exp122.py` fits a **single common slope** `a` shared across all active cumulative binary logits `P(Y > c) = logit⁻¹(a·z + b_c)`, with per-cutpoint intercepts `b_c`, by minimizing the pooled negative log-likelihood plus L2 penalty (λ=0.05) using BFGS (`gtol=1e-5`, `maxiter=40`). This is a **GRM-style proportional-odds common-slope proxy** on z-standardized judge means. It is **not** Samejima's Graded Response Model category-likelihood MLE (which would model `P(Y = k)` via differences of cumulative logits with per-item discrimination). **BFGS convergence is not checked** (`res.success` is never inspected); optimizer-failure and missingness impact on the reported discrimination slopes is **unknown**. No convergence diagnostics, failure counts, or missingness analysis were recorded.

## Correction 6 — Lean (K+1 categories / K thresholds) vs. Python/Paper (K categories / K−1 thresholds)

The Lean file `lean/SimplexArgmin122.lean` uses `Fin (K+1) → ℝ` for distributions (K+1 categories indexed 0…K) and `Fin K` for thresholds (K thresholds indexed 0…K−1), dividing by `(K : ℝ)` (the number of thresholds). Python and the paper use K categories (0…K−1) and K−1 thresholds, dividing by K−1. The mapping is: **Lean K = Python (K−1)**, **Lean (K+1) = Python K**. For example, the Lean `simplex_argmin_witness` uses `Fin 3 → ℝ` (3 categories, K_Lean=2 thresholds, divisor 2), corresponding to Python K=3 categories with K−1=2 thresholds and divisor 2. The exact-fraction witness in `numerical_check_122.py` (Round 14) uses divisor `n_categories − 1` to match. Both conventions compute the same normalized RPS value; only the index naming differs.

## Correction 7 — Lean Unused-`Rhat` Warning Fixed (Round 14 Receipt)

The Round 13 `results/lean_check_122_report.json` `output_tail` contained:
```
warning: Variable name 'Rhat' is not explicitly referenced.
```
at line 428, contradicting the "`0` warnings" claim in `RESULTS.md`. The `let Rhat` binding in `simplex_argmin_witness` was shadowed by the explicit `(Rhat := …)` argument at the `end_to_end_argmin_regret_bound` call site and was never referenced. Applied the nonsemantic cleanup `let Rhat` → `let _Rhat` (line 428). Reran the pinned Lean 4.36.0 check: **0 warnings, 0 errors, 0 `sorry`, 0 `admit`, 0 custom axioms**, all 7 declarations depend only on `[propext, Classical.choice, Quot.sound]`. New receipt: `results/lean_check_122_report_round14_2026-12-23.json`. Old receipt preserved at `results/lean_check_122_report.json`.

## Correction 8 — Numerical Check Tautological Witness Replaced (Round 14 Receipt)

The Round 13 `numerical_check_122.py` computed `avg_r_exact = r_bar + amb_exact`, making the check `r_bar == avg_r_exact - amb_exact` **tautological** (it defined `avg_r` in terms of `r_bar` and `amb`, then "verified" the identity by subtracting back). The Round 14 version computes `r_bar`, `avg_r`, and `ambiguity` **independently** from their exact-fraction definitions, then verifies the Krogh–Vedelsby identity `r_bar = avg_r − ambiguity` as an equality of independently-derived values: **r_bar = 2/9, avg_r = 4/9, ambiguity = 2/9**, identity holds.

Additionally, the Round 13 argmin bridge check artificially clipped `pw_raw = min(sel_p, exp(−2NΔ²/w²))`, making the regret-bound check tautological in a different way. The Round 14 version:
- Verifies `argmin_suboptimal_probs_valid` (selProb ≥ 0, sum ≤ 1, selProb ≤ pairTail) directly from ERM — **0 violations in 5,000 cases** (this part ERM does prove).
- Measures how often the `hpair` hypothesis actually holds for random instances: **249/5,000 hold, 4,751/5,000 fail** (~5% hold rate).
- Verifies the end-to-end regret bound **only on the 249 hpair-satisfying instances**: **0 violations**.

**Scope note:** `end_to_end_argmin_regret_bound` **assumes** `hpair` as an explicit hypothesis. ERM (`herm`) alone does **not** prove the pairwise-tail condition `pairTail ≤ exp(−2NΔ²/w²)`. The ~5% hold rate confirms this is a strong additional assumption, not a consequence of ERM. New receipt: `results/numerical_check_122_report_round14_2026-12-23.json`. Old receipt preserved at `results/numerical_check_122_report_round13_frozen.json`. Script run twice with identical output (deterministic, seed 202612201).

## Correction 9 — Disclosures: Replicate Count, Multiplicity, Pool Duplication, AURC, Corruption η

1. **80 outer replicate means are below the repo's 1,000-draw confirmatory standard.** Both Exp 122 and Exp 123 use `80 × 5` (80 outer bootstrap replicates × 5 inner splits). AGENTS.md requires **at least 1,000 draws** for item-clustered bootstrap 95% intervals. The reported intervals are exploratory and likely understate uncertainty.
2. **Symmetric multiplicity issues.** No Holm-Bonferroni or other multiplicity correction is applied across the many declared cells (7 selectors × 3 subsets × 3 metrics in Part B; 5 budgets × 5 comparisons in Part C; 3 modes × 4 η × 3 metrics in Exp 123A; 7 metrics in Exp 123B). With this many comparisons, some "significant" intervals are expected by chance.
3. **Duplicated HelpSteer2 F5/F6 in all-12 counts.** The all-12 pool set includes both `exp112_helpsteer2_f5` and `exp112b_helpsteer2_f6`, which are two feature variants of the same underlying HelpSteer2 corpus. The `dedup_11` subset drops F5; the `primary_7` subset uses only F6. All-12 counts therefore double-count HelpSteer2.
4. **AURC is an unweighted six-endpoint mean, not a trapezoidal integral.** In Exp 123B, `selective_portfolio_risks` computes AURC as `np.mean` over the six α values {0.0, 0.1, 0.2, 0.3, 0.4, 0.5} — an unweighted grid mean, not the trapezoidal area under the risk-coverage curve.
5. **Corruption η is a selection probability, not a guaranteed realized changed-vote fraction.** In Exp 123A, `corrupt_votes` draws `mask = rng.random(len(y)) < eta`, so the realized fraction of changed votes is a binomial random variable with mean η, not exactly η. The realized fraction varies across replicates.

---

## Files Changed / Added (Round 14, 2026-12-23)

| File | Change |
| --- | --- |
| `lean/SimplexArgmin122.lean` | `let Rhat` → `let _Rhat` (line 428), nonsemantic |
| `scripts/numerical_check_122.py` | Independent exact-fraction witness; hpair hold/fail split; removed tautological `pw_raw` clipping |
| `tests/test_exp122_guards.py` | Updated to handle both Round 13 and Round 14 report schemas |
| `results/lean_check_122_report_round14_2026-12-23.json` | **New** Round 14 Lean receipt (0 warnings) |
| `results/numerical_check_122_report_round14_2026-12-23.json` | **New** Round 14 numerical receipt |
| `results/numerical_check_122_report_round13_frozen.json` | **New** frozen copy of Round 13 numerical receipt |
| `results/numerical_check_122_report.json` | Overwritten by Round 14 script run (Round 13 version preserved as `…_round13_frozen.json`) |
| `CORRECTIONS_round14_2026-12-23.md` | **New** this file |
| `README.md` | **New** experiment README |
| `HOW_TO_READ_RESULTS.md` | **New** results reading guide |

## Commands Run (Round 14)

```bash
# Lean check (pinned v4.36.0)
cd …/122…/lean
cp SimplexArgmin122.lean .proofcheck_round14_SimplexArgmin122.lean
# append #print axioms for all 7 declarations
lake env lean .proofcheck_round14_SimplexArgmin122.lean
# → exit 0, 0 warnings, all axioms [propext, Classical.choice, Quot.sound]

# Numerical check (run twice, identical output)
cd …/122…
python3 scripts/numerical_check_122.py   # run 1: exit 0
python3 scripts/numerical_check_122.py   # run 2: exit 0, diff identical

# Pytest
python3 -m pytest experiments/122…/tests/test_exp122_guards.py -v   # 4/4 passed
python3 -m pytest experiments/123…/tests/test_exp123_guards.py -v   # 4/4 passed
```
