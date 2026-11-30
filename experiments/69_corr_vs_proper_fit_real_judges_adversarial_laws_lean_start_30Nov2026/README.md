# Experiment 69: correlation-fit versus proper-score fit on real judges, adversarial finite laws, and the pending Lean items

**TLDR:** This experiment gives independent evidence for the Experiment 68 theory in three parts.

1. **Real data, pre-registered.** On five frozen frontier judges and five multi-annotator rating sets, fitting a 6-parameter post-hoc map by maximizing Pearson gives a worse held-out primary proper risk than fitting it by the proper score in 5 of 5 sets. Correlation followed by least-squares recalibration closes part of the gap. It is still worse in 4 of 4 three-level sets, and on the binary set it is within noise (interval includes 0). All four predictions held, and no claim was falsified.
2. **Adversarial finite laws.** Correlation-optimal plus affine least squares recovered the conditional mean exactly in every one of 10,763 laws. That pipeline, decoded to a full law, matched the Brier and RPS optimum in every binary law and, with three or more levels, only where every item's law is in the decoder's family (endpoint point masses or the decoder's own family). The Spearman variant does not even recover the mean, except when the mean takes at most 2 values.
3. **Lean.** Ten theorems, with zero `sorry` and standard axioms only:
   - the correlation argmax set is exactly the positive affine copies of the conditional mean;
   - the bounded-scale covariance maximizer is a threshold step;
   - laws with equal conditional means have proportional correlations.

Status: complete 11-30-2026. CPU only, \$0, no model calls (existing frozen forecasts). Pre-registration: [`PROTOCOL.md`](PROTOCOL.md), commit `69ba09f`, pushed before the part-1 script was written. Reading guide: [`HOW_TO_READ_RESULTS.md`](HOW_TO_READ_RESULTS.md).

## Part 1: real data (pre-registered)

**Setup.** The data, split, family, optimizer and metrics are those of `PROTOCOL.md`. Per set, 50/50 train/test by group (no item in both splits). Fitted family: a mixture of the five judges' forecasts plus a temperature (6 parameters). Optimizer: Nelder–Mead from 8 fixed starts, at most 3,000 iterations each. The objectives are not convex, so results reflect this optimizer, starts and budget. Test risk: the unbiased per-sample proper risk over all test ratings of each item. Intervals: group-clustered percentile bootstrap, 2,000 draws. Holm–Bonferroni across the ten primary tests. The ratings were used by earlier experiments (prior exposure).

**Headline.** The table gives test primary risk differences; positive means the fit by the primary proper score is better. Primary rule: Brier on ChaosNLI, normalized ranked probability score (nRPS) on DICES. With 2,000 draws the smallest attainable Holm p is 0.01.

| Set | test items | C1: Pearson-fit minus proper fit [95% CI] | C2: Pearson-fit, then LS, then tilt, minus proper fit [95% CI] | Holm p (C1, C2) | Proper-fit skill vs base rate |
|---|---|---|---|---|---|
| ChaosNLI SNLI (3 levels) | 302 | +0.0222 [+0.0172, +0.0270] | +0.0213 [+0.0168, +0.0255] | 0.01, 0.01 | +0.365 |
| ChaosNLI MNLI-m (3 levels) | 300 | +0.1335 [+0.1187, +0.1484] | +0.0309 [+0.0168, +0.0453] | 0.01, 0.01 | +0.180 |
| ChaosNLI alphaNLI (2 levels, control) | 200 | +0.0109 [+0.0063, +0.0150] | +0.0011 [-0.0017, +0.0038] | 0.01, 0.42 | +0.581 |
| DICES-350 (3 levels) | 175 | +0.0471 [+0.0356, +0.0583] | +0.0099 [+0.0081, +0.0118] | 0.01, 0.01 | +0.052 |
| DICES-990 (3 levels) | 200 | +0.0427 [+0.0354, +0.0498] | +0.0061 [+0.0048, +0.0074] | 0.01, 0.01 | +0.113 |

**Pre-registered hypotheses.**

| Hypothesis | Prediction | Outcome |
|---|---|---|
| H1 | C1 > 0, Holm p < 0.05, in at least 4 of 5 sets | **Supported**, 5 of 5 |
| H2 | C2 > 0, Holm p < 0.05, in at least 3 of 4 three-level sets | **Supported**, 4 of 4 |
| H3 | binary control: the 95% interval of C2 includes 0 | **Supported**, +0.0011 [-0.0017, +0.0038]. In the 10 sensitivity splits, C2 is between -0.0022 and -0.0000, so correlation plus least squares is equal or slightly better on binary. |
| H4 | the Pearson-fit's test Pearson is at least the proper fit's minus 0.02 | **Holds** in 5 of 5. The Pearson-fit has the higher test Pearson in 4 of 5 (alphaNLI: 0.947 vs 0.949) while having the worse proper risk in all 5. |

Sensitivity: in ten more random splits per set, C1 > 0 in 50 of 50 splits and C2 > 0 in 39 of 40 three-level splits (DICES-350 9 of 10) and 0 of 10 binary splits.

**What the numbers show.**
- Fitting by correlation leaves the level and spread of the forecast unconstrained. On MNLI-m and DICES-350 the Pearson-fit temperature ran to the implementation's cap ($`\tau = e^{4} = 54.6`$, a nearly flat forecast), with test skill below the base rate (-0.029 and -0.153) at near-best test Pearson.
- Least squares on the readout repairs the mean. On the binary set that is the whole distribution, and the gap vanishes. With three levels it is not, and a gap of 0.006 to 0.031 remains.
- The Spearman-fit is also worse than the proper fit in all 5 sets (+0.0038 to +0.0697). It is worst on binary alphaNLI, where rank invariance leaves even the mean free.
- The three selection rules choose the same raw judge in every set (Opus on four sets, Astra on alphaNLI), so with this many training ratings selection among the five judges is not affected by the criterion. This differs from Experiment 59, which used at most 200 single ratings.

**Deviations from the protocol, found when writing up.**
1. The code clips the log temperature to $`[-4, 4]`$. `PROTOCOL.md` does not state this. The Pearson-fit hits the upper cap on MNLI-m and DICES-350, and a wider cap would flatten its forecast further.
2. The rebuilt frozen bundle has SHA-256 `a6271b7a…`, not the `55935c4d…` recorded in Experiment 57. Its contents agree: the ten raw-judge risks of Experiment 57 (SNLI Brier and DICES-990 nRPS, five judges each) reproduce to all printed digits. The bundle was rebuilt from the checksum-verified raw files with Experiment 39's `prepare_data.py`.

Full per-method tables, covering Brier, nRPS, CE (cross-entropy, the repository's meaning of CE), TVD, skill, Pearson and Spearman: [`results/real_data_main.md`](results/real_data_main.md).

## Part 2: adversarial search over finite laws

`scripts/adversarial_laws.py` (seed 2026113069, exact fractions except the maximum-entropy decoder, which uses a tolerance of 1e-12) runs the pipeline on each law: the Pearson argmax readout $`a\,m + b`$, then least squares, then a mean-to-law decoder. The decoders are Bernoulli, binomial, maximum entropy, and an in-hindsight "oracle by mean" that averages $`p^{\ast}`$ over items sharing a mean. Each decoded forecast is compared with the Brier and RPS optimum $`p^{\ast}`$.

| Law family | Laws | LS recovers m exactly | Fixed decoders match (binomial, max-ent) | Oracle-by-mean matches |
|---|---|---|---|---|
| random, 2 levels (control) | 1,965 | 1,965 | 1,965, 1,965 | 1,965 |
| random, 3 levels | 1,996 | 1,996 | 5, 7 | 1,837 |
| random, 4 levels | 1,993 | 1,993 | 0, 0 | 1,897 |
| random, 5 levels | 1,998 | 1,998 | 0, 0 | 1,942 |
| binomial family, 3 levels (positive control) | 991 | 991 | 991, 0 | 991 |
| binomial family, 5 levels (positive control) | 999 | 999 | 999, 0 | 999 |
| equal-mean pairs, 3 levels (adversarial) | 821 | 821 | 0, 0 | 0 |

What the table shows:
- Every fixed-decoder match is a law whose every item is in the decoder's family. The 5 and 7 three-level matches are laws whose items are all endpoint point masses, where the mean fixes the law.
- The oracle-by-mean decoder sees $`p^{\ast}`$ in hindsight. It matches only when no two items share a mean, and it fails on every law built with equal-mean pairs (smallest Brier gap 0.0005).
- Spearman-optimal (an increasing nonlinear map of m) followed by least squares recovers m in 2,555 of 10,763 laws, and only when m takes at most 2 distinct values.

No counterexample to the theory was found. Full table: [`results/adversarial_laws.md`](results/adversarial_laws.md).

## Part 3: Lean

`lean/CorrArgmax/Basic.lean` imports Experiment 68's library. Lean 4.36.0, Mathlib `fc4f59e5`. All ten theorems depend only on `propext`, `Classical.choice`, `Quot.sound`. Outputs: `lean/build_output_30Nov2026.txt`, `lean/axioms_output_30Nov2026.txt`. The statements are over finite laws and the reals.

- **(a) Correlation argmax set.**
  - `corr_argmax_is_pos_affine`: if the item weights are strictly positive, Var f > 0 and Var m > 0, and f attains $`\mathrm{Corr}(m(X), Y)`$, then $`f = a\,m + b`$ with $`a > 0`$.
  - `pos_affine_attains_corr_max`: the converse.
  - `affine_of_cs_eq` and `wvar_sub_smul`: the Cauchy–Schwarz equality case.
- **(b) Bounded-scale covariance.**
  - `step_maximizes_cov`: on $`[0, B]`$, $`B \cdot 1\lbrace m > \mathbb{E}m \rbrace`$ maximizes $`\mathrm{Cov}(f, m)`$.
  - `cov_maximizer_is_step`: any maximizer equals the step at positive-mass items with $`m \ne \mathbb{E}m`$.
  - `wcov_eq_sum_f_centered`: a helper identity.
  - `instance_step_beats_mean`: covariance 5/2 against 5/4.
- **(c) Equal conditional means.**
  - `joint_cov_same_cmean`: equal joint covariance with every forecast.
  - `corr_proportional_same_cmean`: $`\sigma_{1}\,\mathrm{Corr}_{1}(f) = \sigma_{2}\,\mathrm{Corr}_{2}(f)`$ for every $`f`$.

## Reproduce

```bash
cd experiments/69_corr_vs_proper_fit_real_judges_adversarial_laws_lean_start_30Nov2026
python scripts/real_data_fit.py --sensitivity && python scripts/summarize.py   # about 4 minutes; needs the Experiment 39 bundle (see Experiment 57 README)
python scripts/adversarial_laws.py                                             # about 10 seconds
python -m pytest -q tests                                                      # 4 pass
cd lean && lake exe cache get && lake build && lake env lean Axioms.lean
```

`real_data_main.json` and `adversarial_laws.json` are byte-identical across two runs.
