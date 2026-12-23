# Experiment 123 — Round 14 Corrections & Reading Record (2026-12-23)

This file records corrections and clarifications to the Round 13 (commit `939b91e`) evidence records for Experiment 123. Original frozen files (`PROTOCOL.md`, `RESULTS.md`, `results/exp123_results.json`) are preserved unchanged.

---

## Correction 1 — Exploratory / Post Hoc Status (Prior Exposure)

Both `PROTOCOL.md` and `RESULTS.md` first appeared together in commit `939b91e` (Round 13, 2026-12-23). The protocol was **not** committed before the analysis script ran. These results are **exploratory / post hoc** with **prior exposure**: the 7 primary corpora (Exp 94 Humicroedit, SBIC, DynaSent R1/R2; Exp 112b HelpSteer2 F6; Exp 113A FRANK CNN/DM F6; Exp 117 HelpSteer3-Preference F6) were all used in earlier experiments. They must not be cited as preregistered confirmatory evidence. See Correction 9 for the replicate-count and multiplicity disclosures.

## Correction 3 — Base Forecast Is Test-Plug-In Descriptive, Not Out-of-Sample Deployment

In `scripts/run_exp123.py`, the baseline forecast for skill-point (sp) normalization is:
```python
base_test_p = E116.floor_renorm(H[test_idx].mean(axis=0))
base_test_rps = float(np.mean(E116.rps_vec(np.broadcast_to(base_test_p, H[test_idx].shape), H[test_idx])))
```
The base forecast is fit from `H[test_idx]` (the **test** items' empirical human rating distributions) and evaluated on the **same** `H[test_idx]`. This is a **test-plug-in descriptive** value — the baseline has seen the test data. All skill-point (sp) values in Exp 123 are normalized by this in-sample test baseline and must be read as **descriptive plug-in skill scores**, not as out-of-sample deployment estimates. (By contrast, Exp 122's baseline uses `H[val_pool]` — all validation-pool items, not the n sampled votes — which is also not a held-out baseline but at least does not touch test items.)

## Correction 3 (continued) — Escalation Is Oracle Plug-In Sensitivity, Not Realized Human Escalation

In Exp 123B, "escalation" replaces a judge's forecast `Q[j]` with `self_uncertainty(H)` — the Bayes self-expected ordinal uncertainty of the **empirical human distribution** `H[i]` at each test item — and scores the result against the **same finite panel** `H[test_idx]`. The "oracle" is `oracle_item_all = self_uncertainty_vec(H)`, i.e., the plug-in self-uncertainty of the empirical human histogram, not a fresh independent human rating. No new human data was collected. All Exp 123B results are **oracle plug-in sensitivity analyses** on the same finite panel, not estimates of realized human-in-the-loop escalation performance. The phrase "human escalation" in `RESULTS.md` and `PROTOCOL.md` should be read as "oracle plug-in replacement sensitivity."

## Correction 4 — Unsupported "Bessel-unbiased 6/7" Sensitivity Claim

The claim that "6/7 remain positive under Bessel-unbiased $\frac{R_i}{R_i-1}U_{\text{RPS}}(\hat H_i)$" appears in the paper file `paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/B_overnight_appendix.tex` (line 427), **not** in this experiment folder. No script in `experiments/123…/` computes any Bessel-unbiased correction. This analysis was **never run** and the claim is **unsupported**. It is flagged here so the parent session can remove or correct it in the paper.

## Correction 9 — Disclosures: Replicate Count, Multiplicity, AURC, Corruption η

1. **80 outer replicate means are below the repo's 1,000-draw confirmatory standard.** Exp 123 uses `80 × 5` (80 outer bootstrap replicates × 5 inner splits). AGENTS.md requires **at least 1,000 draws** for item-clustered bootstrap 95% intervals. The reported intervals are exploratory.
2. **Symmetric multiplicity issues.** No Holm-Bonferroni or other multiplicity correction is applied across the many declared cells (3 corruption modes × 4 η values × 3 metrics in Part A; 7 metrics in Part B). With this many comparisons, some "significant" intervals are expected by chance.
3. **AURC is an unweighted six-endpoint mean, not a trapezoidal integral.** `selective_portfolio_risks` computes AURC as `np.mean` over the six α values {0.0, 0.1, 0.2, 0.3, 0.4, 0.5} — an unweighted grid mean, not the trapezoidal area under the risk-coverage curve.
4. **Corruption η is a selection probability, not a guaranteed realized changed-vote fraction.** `corrupt_votes` draws `mask = rng.random(len(y)) < eta`, so the realized fraction of changed votes is binomial with mean η, not exactly η.

---

## Files Changed / Added (Round 14, 2026-12-23)

| File | Change |
| --- | --- |
| `CORRECTIONS_round14_2026-12-23.md` | **New** this file |
| `README.md` | **New** experiment README |
| `HOW_TO_READ_RESULTS.md` | **New** results reading guide |

No scripts, Lean files, or frozen result JSONs were modified for Exp 123 in Round 14. The corrections are documentary (labeling, disclosure, scope clarification).

## Commands Run (Round 14)

```bash
# Pytest
python3 -m pytest experiments/123…/tests/test_exp123_guards.py -v   # 4/4 passed
```
