# Experiment 93 PROTOCOL: calibrator convergence fix (Wikipedia Toxicity, POPQUORN) and a nominal-label association for ChaosNLI SNLI and MNLI-m, rerun of the Exp 92 selection cells | 12-13-2026

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/93_calibrator_convergence_fix_and_nominal_association_rerun_nine_sets_start_13Dec2026/PROTOCOL.md>

Written before any rerun outcome (H3, H4, H5 regret) was computed. These 9 sets were already analysed in Exp 92, so this is a **corrected re-analysis of seen data, not a confirmatory test**. The confirmatory test is Exp 94. Run by Grok Bot for Brando Miranda. CPU on SNAP, no model calls, USD 0.

## Defect 1: calibrator fit failures
Exp 92 reported L-BFGS failure flags on 52-81% of calibrator fits on Wikipedia Toxicity and POPQUORN.

**Diagnosis (done before this protocol; it reads only fit diagnostics, not any regret).** `scripts/diag93.py` refits the Exp 92 calibrator (multinomial affine map on log q, ridge 1e-3 toward identity, L-BFGS-B, maxiter 500) on 60 random labeled draws x 5 judges per set and budget. Log: `results/diag93.log`.

| set, n | failure share | main stop reason | share of fits where a class is missing from the labels | median smallest log q |
|---|---|---|---|---|
| Wikipedia Toxicity, 25 | 0.76 | iteration limit (229 of 300) | 0.88 | -13.8 (the 1e-6 floor) |
| Wikipedia Toxicity, 100 | 0.69 | iteration limit (207 of 300) | 0.35 | -13.8 |
| POPQUORN, 25 | 0.47 | precision loss / iteration limit | 0.48 | -7.6 |
| POPQUORN, 100 | 0.02 | | 0.00 | -8.1 |
| DICES-990 and MHS, 25 and 100 | 0.00 | | 0.25-0.30 at n = 25 | -4.6 to -5.3 |

**Root cause.** On the two K = 5 sets, judges put near-zero probability on some classes, so the log q features reach the 1e-6 floor (-13.8) and the design is badly scaled. With a class missing from a small labeled sample, the likelihood pushes that class's logit toward minus infinity, and the weak ridge (1e-3) barely stops it. L-BFGS then runs out of its 500 iterations on a flat, ill-conditioned valley (median max gradient about 2e-4). The failures are non-convergence, not crashes.

**Fix, chosen by a fixed rule that uses only the labeled half.** Candidates:
- F0: Exp 92 calibrator (ridge 1e-3, maxiter 500).
- F1: same objective, maxiter 10,000 and gtol 1e-8 (does more optimisation alone fix it?).
- F2: features log(max(q, 1e-3)) (clip the floor), ridge 1e-2, maxiter 2,000.
- F3: features as in F2, ridge 1e-1, maxiter 2,000.

Rule: for each candidate, on 60 fresh random labeled draws x 5 judges per set at n = 25 and n = 100 (seed differs from Exp 92 and from this rerun), compute (a) the share of fits that L-BFGS reports as converged and (b) the 3-fold cross-validated proper score (Brier for ChaosNLI, nRPS otherwise) **within the labeled draw only**. Keep the candidates with at least 99% converged fits pooled over all 9 sets and both budgets; among those, pick the lowest mean CV score pooled over all 9 sets and both budgets. Ties within 1e-4 go to the simpler (lower-numbered) candidate. If no candidate reaches 99%, pick the highest converged share. The chosen calibrator is used for all 9 sets. The temperature-scaling path (B2) is unchanged.

## Defect 2: Spearman and Pearson on nominal labels
Exp 92 correlated E_q[y] with label codes 0/1/2 on ChaosNLI SNLI and MNLI-m (entailment, neutral, contradiction), which are nominal. alphaNLI is binary, so a 0/1 code is fine there.

**Fix.** On SNLI and MNLI-m only, selectors A and AP become **macro one-vs-rest correlations**: for each class c, the Spearman (A) or Pearson (AP) correlation between q_c and the indicator 1[y = c] over the n labeled items, averaged over the classes where both vectors vary (undefined if none). The value does not change when labels are relabelled. On every other set A and AP are as in Exp 92. Kappa and accuracy are unchanged.

## Rerun
- Same frozen data and judges as Exp 92 (bundle and labels hashes logged).
- Exp 92 Amendment 02 settings: 1,000 item-clustered replicates x 10 splits, n = 25 and 100. Seed 20261293.
- Same targets (raw, calibrated, TVD) and selectors (A, AP, K, Acc, C, B, B2).
- **Two-sided** p = min(1, 2 min(p_up, p_dn)), Holm across the 9 sets, stated now.
- Reported: H4 (raw target, A minus C and AP minus C, n = 100), H3 (calibrated target, A minus B and AP minus B, n = 100; equivalence only if the 95% interval is inside +/-1 point), H5 (calibrated target, AP minus B, n = 25), fit-failure shares per set.
- Decision labels follow Exp 92 (at least 5 of 9 sets Holm-significant), but because the data are seen, **any label here is descriptive** and does not replace the Exp 92 preregistered verdict.
