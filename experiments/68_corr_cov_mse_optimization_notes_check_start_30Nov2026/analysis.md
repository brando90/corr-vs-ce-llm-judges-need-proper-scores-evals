# What optimizing correlation, covariance and squared error identifies: claim check

**Date:** 11-30-2026. **Scope:** five claims (C1 to C5) made in reply to Brando's three handwritten pages (transcribed in `transcription.md`) on what optimizing correlation, covariance or mean squared error (MSE) achieves when the target is a judge's conditional rating distribution, and the steps of the pages as quoted in that reply. Self-contained: it can be read without the chat.

**TLDR:** All five claims hold, with five precision fixes. (1) Correlation is maximized by the conditional mean only when that mean is not constant. (2) "Covariance has no maximizer" holds only for a forecast class closed under scaling; on a bounded scale such as 0 to 5, the covariance maximizer is a threshold step, not the conditional mean. (3) The standardized identity holds exactly with population (1/n) standard deviations. (4) A perfect sampling judge has raw squared difference exactly 2 E Var(Y|x), but other judges can score as low as E Var(Y|x), and a point mass at the mean reaches that floor, so raw sample MSE ranks a degenerate judge above the perfect one. (5) The set of correlation maximizers is exactly the positive affine copies of the conditional mean: this equality case is checked numerically only. Brando's conclusion is correct: optimizing correlation or covariance does not identify the target, even with infinite data and a perfect optimizer. Four of his intermediate steps are wrong; one is a squared-difference identity that lacks the mean term (table below, checked against `transcription.md`).

## Status labels

Labels follow `AGENTS.md`: "Lean-checked" (file and theorem cited), "numerically checked, Lean pending", "paper proof, not yet Lean-checked".
All Lean statements are over finite laws or finite samples with real numbers (`Real`), in `lean/CorrCovMse/` (Lean 4.36.0, Mathlib `fc4f59e5`, zero `sorry`, all 45 theorems depend only on `propext`, `Classical.choice`, `Quot.sound`; outputs in `lean/build_output_30Nov2026.txt` and `lean/axioms_output_30Nov2026.txt`).
Numerics: `numerics/check_claims.py` (seed 20261130, exact fractions where rational, tolerance 1e-9 otherwise), 35 of 35 checks PASS, identical output on two runs (`numerics/output_run1.txt`, `numerics/output_run2.txt`).

## Notation

Item `x` with law `p(x)`, rating `Y` with conditional law $`p^{\ast}(\cdot \mid x)`$ on a finite scale, conditional mean $`m(x) = \mathbb{E}[Y \mid x]`$, point forecast `f(x)`, distributional forecast $`q(\cdot \mid x)`$.

## C1. Squared-error decomposition; properness is about the argmin

Claim: $`\mathbb{E}[(f(x)-Y)^{2}] = \mathbb{E}[(f(x)-m(x))^{2}] + \mathbb{E}[\mathrm{Var}(Y \mid x)]`$; the unique (almost-sure) minimizer is `f = m`; the minimum is positive under rater noise; the expected Brier score and ranked probability score (RPS) are minimized iff $`q = p^{\ast}`$.

**Verdict: correct.** Precision: "MSE never 0" holds iff $`\mathbb{E}[\mathrm{Var}(Y \mid x)] > 0`$, that is, if some item of positive probability has positive conditional variance. Uniqueness is up to items of probability zero.

$$\mathbb{E}_{p}[S_{\mathrm{Brier}}(q)] - \mathbb{E}_{p}[S_{\mathrm{Brier}}(p)] = \sum_{k} (q_{k} - p_{k})^{2}, \qquad \mathbb{E}_{p}[S_{\mathrm{RPS}}(q)] - \mathbb{E}_{p}[S_{\mathrm{RPS}}(p)] = \sum_{k} (Q_{k} - P_{k})^{2},$$

where `Q` and `P` are cumulative distribution functions (CDFs). Both gaps are zero iff `q = p` (for RPS because a CDF on a finite ordered scale determines the probability mass function).

- Lean-checked: `sq_decomp`, `risk_decomp`, `risk_cmean`, `risk_cmean_le`, `risk_argmin_unique` (agreement at every item of positive mass), `risk_pos` (`Basic.lean`); `expBrier_gap`, `brier_strictly_proper`, `expRps_gap`, `cdf_eq_range`, `pmf_eq_of_cdf_eq`, `rps_strictly_proper` (`Scores.lean`; RPS unnormalized, all `K` thresholds; the usual `1/(K-1)` factor does not change the argmin).
- Numerics: decomposition exact on 500 random laws; strict propriety of Brier and RPS on 500 random pairs of probability mass functions.

## C2. Zero squared difference versus equal distributions

Claim: $`\mathbb{E}[(X-Y)^{2}] = 0 \Rightarrow X = Y`$ almost surely $`\Rightarrow p_{X} = p_{Y}`$; the converse fails (independent copies of one law have $`\mathrm{Cov} = 0`$ and $`\mathbb{E}[(X-Y)^{2}] = 2\,\mathrm{Var}(X) > 0`$); "$`p_{X} = p_{Y} \Rightarrow \mathrm{Cov}[X,Y] = \mathrm{Var}[X]`$" is false.

**Verdict: correct.** Sharper form: with equal first and second moments, $`\mathbb{E}[(X-Y)^{2}] = 2\,\mathrm{Var}(X) - 2\,\mathrm{Cov}(X,Y)`$, so $`\mathrm{Cov}(X,Y) \le \mathrm{Var}(X)`$, with equality iff `X = Y` almost surely. Equal marginals say nothing about the coupling.

- Lean-checked: `eq_of_wsum_sq_eq_zero` (strictly positive weights force pointwise equality), `sq_diff_eq_two_var_sub_two_cov`, explicit counterexample `coin_marginals_equal` and `coin_counterexample` (two independent fair coins: means 1/2, $`\mathrm{Var} = 1/4`$, $`\mathrm{Cov} = 0 \ne \mathrm{Var}`$, $`\mathbb{E}[(X-Y)^{2}] = 1/2 = 2\,\mathrm{Var}`$).
- Numerics: the coin example exactly; 500 random symmetric couplings (equal marginals) satisfy the identity, $`\mathrm{Cov} \le \mathrm{Var}`$, and $`\mathrm{Cov} = \mathrm{Var}`$ iff zero squared difference.

## C3. Standardized squared difference

Claim: $`\mathbb{E}[(Z_{X} - Z_{Y})^{2}] = 2(1-\rho)`$, zero iff $`\rho = 1`$ iff `Y = aX + b` almost surely with `a > 0`; the step "correlation 0 gives standardized MSE 0" reverses the direction.

**Verdict: correct**, given $`\mathrm{Var}(X), \mathrm{Var}(Y) > 0`$ and population standardization. With sample standard deviations (divisor `n-1`) and a `1/n` average, the identity becomes $`2\frac{n-1}{n}(1-r)`$. At $`\rho = 0`$ the standardized MSE is 2, not 0.

- Lean-checked: `std_sq_diff` (unit-vector form for any nonzero vectors; equals the identity for centered vectors), `zscore_msd` (population z-scores, $`(1/n)\sum_{i}(z_{x,i} - z_{y,i})^{2} = 2(1-r)`$), `cos_eq_one_imp_pos_multiple` (`r = 1` forces centered `y` to be a positive multiple of centered `x`, so `y = ax + b`, `a > 0`), `cos_pos_multiple` (converse).
- Numerics: 500 random samples (tolerance 1e-9); the affine case; `r = 0` gives 2 (claimed-false case); the `n-1` caveat.

## C4. Correlation and covariance as objectives

Claim: $`\mathrm{Corr}(f(x), Y)`$ is maximized by `m` and by every $`a\,m + b`$, `a > 0` (a set-valued, non-identifying argmax); $`\mathrm{Cov}(f, Y)`$ is unbounded under $`f \mapsto a f`$, so it has no maximizer; both depend only on first and second moments; "optimizing correlation is always wrong" is too strong, "non-identifying" is right.

**Verdict: correct, with four precisions.**

1. **Nonconstant mean needed.** The argument uses $`\mathrm{Cov}(f(X), Y) = \mathrm{Cov}(f, m)`$ and Cauchy–Schwarz: $`\mathrm{Corr}(f(X),Y) \le \mathrm{sd}(m)/\mathrm{sd}(Y) = \mathrm{Corr}(m(X), Y)`$. This needs $`\mathrm{Var}(m) > 0`$. If `m` is constant, every forecast has correlation 0 (or undefined) and covariance 0, so every `f` is a covariance maximizer.
2. **Bounded scales.** "No maximizer" holds for a forecast class closed under scaling. On a bounded output range (judge scores in `[0, 5]`), $`\mathrm{Cov}(f, Y) = \mathbb{E}[f\,(m - \mathbb{E}m)]`$ is maximized by the step $`f = 5 \cdot 1\lbrace m(x) > \mathbb{E}m \rbrace`$, not by `m`. Example: four equally likely items with `m = (1,2,3,4)`. The step `(0,0,5,5)` has covariance 5/2, against $`\mathrm{Cov}(m, Y) = \mathrm{Var}(m) = 5/4`$. Covariance stays non-identifying and pushes forecasts to the ends of the scale.
3. **Exactly the affine copies.** The set of maximizers is exactly $`\lbrace a\,m + b : a > 0 \rbrace`$, by the equality case of Cauchy–Schwarz. Status: Lean-checked in Experiment 69 (`corr_argmax_is_pos_affine`, `pos_affine_attains_corr_max`); at the time of this note it was numerically checked, Lean pending. Lean proves the inequality and that these copies attain it.
4. **What correlation sees.** $`\mathrm{Corr}(f(X), Y)`$ depends on $`p^{\ast}(\cdot \mid x)`$ only through `m(x)` and the scalar $`\mathrm{Var}(Y)`$, and its argmax depends only on `m`. Two conditional laws with the same means give proportional correlations for every `f` (numerics) and the same argmax set.

"Always wrong" is too strong. Correlation recovers `m` up to an affine map, and a two-parameter recalibration (least-squares `a, b`) then recovers `m`. That is still only the conditional mean, not the distribution.

- Lean-checked: `pcorr_affine` ($`\mathrm{Corr}(a x + b, y) = \mathrm{Corr}(x, y)`$, `a > 0`), `pcorr_neg` (sign flip for `a < 0`), `pcov_smul`, `pcov_unbounded` (for every `M` some scaling has covariance above `M`, when the covariance is nonzero), `wcov_sq_le` (weighted Cauchy–Schwarz), `cov_tower`, `joint_mean_fx`, `joint_var_fx`, `corr_le_corr_cmean`, `joint_corr_le_cmean` (finite joint law: $`\mathrm{Corr}(f(X), Y) \le \mathrm{Corr}(m(X), Y)`$ when $`\mathrm{Var} f > 0`$ and $`\mathrm{Var} m > 0`$) (`CorrCov.lean`).
- Numerically checked here; Lean-checked later in Experiment 69 (`lean/CorrArgmax/Basic.lean` there): equality only for positive affine copies (`corr_argmax_is_pos_affine`), the bounded-scale covariance step (`step_maximizes_cov`, `cov_maximizer_is_step`), and proportionality across laws with equal conditional means (`corr_proportional_same_cmean`).
- Numerics: 300 random laws times 50 random forecasts, with no forecast above $`\mathrm{Corr}(m, Y)`$ (tolerance 1e-9).

## C5. Raw sample MSE, forecast MSE and indicators

**(a)** For a judge sample $`X \sim q(\cdot \mid x)`$ drawn independently of a human rating $`Y \sim p^{\ast}(\cdot \mid x)`$:

$$\mathbb{E}[(X-Y)^{2} \mid x] = (\mathbb{E}_{q}X - m(x))^{2} + \mathrm{Var}_{q}(X) + \mathrm{Var}(Y \mid x).$$

A perfect judge ($`q = p^{\ast}`$) gets exactly $`2\,\mathbb{E}[\mathrm{Var}(Y \mid x)] > 0`$, so this score cannot serve as an identification criterion. **Correction to the wording:** "$`\ge 2\,\mathbb{E}[\mathrm{Var}(Y \mid x)]`$" is true for the perfect judge only (with equality); it is false for judges in general. Every judge has at least $`\mathbb{E}[\mathrm{Var}(Y \mid x)]`$, and a point mass at `m(x)` (when `m(x)` is on the scale) attains it. Raw sample MSE therefore ranks a zero-variance judge strictly above the perfect one: for distributions it is not merely uninformative, it rewards collapse.

**(b)** Forecast MSE $`\mathbb{E}[(f(x)-Y)^{2}]`$ identifies only `m(x)`. Two different laws with the same conditional means have the same minimizer. **Correct.**

**(c)** The Brier score is squared error on one-hot indicators: $`\sum_{k} \mathbb{E}[(q_{k} - 1\lbrace Y = k \rbrace)^{2}]`$. Each term is minimized at $`q_{k} = \mathbb{E}[1\lbrace Y=k \rbrace \mid x] = p^{\ast}(k \mid x)`$. So the means of `K-1` indicators identify a law on `K` categories, the last being $`1 - \sum`$. RPS is the same construction on CDF indicators $`1\lbrace Y \le k \rbrace`$. **Correct.**

- Lean-checked: `indep_sq_diff`, `perfect_judge_sq_diff`, `judge_sq_diff_ge_var`, `instance_perfect_vs_point` (ratings $`\lbrace 0,1,2 \rbrace`$, `p = (1/2, 0, 1/2)`: perfect judge 2, point mass at 1 gives 1, $`\mathrm{Var} = 1`$, equal means, different laws), `forecast_mse_same_minimizer` (same instance: risks $`(c-1)^{2} + 1`$ and $`(c-1)^{2}`$, both minimized at `c = 1`), `expBrier_as_indicator_sq`, `indicator_mean`, `expBrier_decomp`, `threshold_decomp` (`Scores.lean`).
- Numerics: 500 random pairs `(p, q)`; the claimed-false "$`\ge 2\,\mathrm{Var}`$ for every judge" fails as expected; the point mass reaches $`\mathrm{Var} < 2\,\mathrm{Var}`$; Brier equals the indicator sum on 300 random pairs.

## Brando's pages, checked line by line against `transcription.md`

The quotes are from [`transcription.md`](transcription.md), the agent's reading of the three photos. Checks for the new rows are in `lean/CorrCovMse/Pages.lean` (`sq_diff_full`, `cov_zero_laws_differ`) and in the "Page" lines of `numerics/output_run1.txt`.

| Page | Step (quoted or paraphrased) | Verdict | Corrected statement and check |
|---|---|---|---|
| 1 | Conjecture (A): "if $`\mathbb{E}_{X,Y}[(X-Y)^{2}] = 0 \Rightarrow p_X(\cdot) = p_Y(\cdot)`$" | **Correct**, but too strong to use | Zero squared difference forces $`X = Y`$ almost surely, so the laws are equal (C2; `eq_of_wsum_sq_eq_zero`). The condition is sufficient, not necessary, and it can never hold between a judge sample and an independent noisy human rating. Even the perfect judge gets $`2\,\mathbb{E}[\mathrm{Var}(Y \mid x)] > 0`$ (C5a; `perfect_judge_sq_diff`). It is the wrong criterion, not a criterion that is merely hard to reach. |
| 1 | "Minimizing MSE unless exactly at the limit doesn't 'work' ... You are fucked! except at the limit"; (A) "only holds when ... $`N=\infty`$ ... + perfect optimizer" | **Wrong** | Properness is about the argmin of the expected score, not about reaching 0. The expected forecast squared error is uniquely minimized at $`m(x)`$, and the expected Brier or ranked probability score (RPS) at $`p^{\ast}`$, with a positive minimum (C1; `risk_argmin_unique`, `risk_pos`, `brier_strictly_proper`, `rps_strictly_proper`). Finite $`N`$ and an imperfect optimizer raise consistency and optimization-error questions, the same as for any learning objective. |
| 1 | Step 2: "$`N=\infty`$ & imperfect optimizer ... 'MSE' $`\neq 0`$. So $`p_X(\cdot) \neq p_Y(\cdot)`$? or at least we can't conclude" | Second reading correct; first wrong | (A) has no converse, so a nonzero value implies nothing about the laws. A nonzero value is also what the truth itself scores (C5a). |
| 2 | "$`\mathbb{E}_{Z_X,Z_Y}[(Z_X-Z_Y)^{2}] = 2(1-\text{corr})`$" | **Correct** (population standardization) | C3; `std_sq_diff`, `zscore_msd`. |
| 2 | "it nearly looks like Corr $`=0 \Rightarrow`$ 'MSE$`_Z`$' $`=0 \Rightarrow p_X(\cdot)=p_Y(\cdot)`$. But that's false due to standardization" | **Both arrows fail**, for different reasons | First arrow: the direction is reversed. $`\mathrm{MSE}_Z = 0`$ iff $`\mathrm{corr} = 1`$; at $`\mathrm{corr} = 0`$, $`\mathrm{MSE}_Z = 2`$ (C3; numerics "corr=0 => MSE_z=0 FAILS"). Second arrow: he is right that standardization breaks it. $`\mathrm{corr} = 1`$ gives only $`Y = aX + b`$ with $`a > 0`$ (`cos_eq_one_imp_pos_multiple`), so the standardized laws agree but the raw laws need not. |
| 2 | "$`\mathbb{E}_{X,Y}[(X-Y)^{2}] = \mathrm{Var}_X[X] + \mathrm{Var}_Y[Y] - 2\,\mathrm{Cov}[X,Y]`$" | **Incomplete** (new finding) | The mean term is missing: $`\mathbb{E}[(X-Y)^{2}] = (\mathbb{E}X - \mathbb{E}Y)^{2} + \mathrm{Var}X + \mathrm{Var}Y - 2\,\mathrm{Cov}(X,Y)`$. His version holds only when $`\mathbb{E}X = \mathbb{E}Y`$. Lean `sq_diff_full`; numerics: 500 laws, and the version without the mean term fails when the means differ. |
| 2 | "Q: if Covariance is zero, is $`p_X(\cdot)=p_Y(\cdot)`$?" | **No** | Covariance 0 says nothing about the marginals. Take $`X \equiv 0`$ and an independent fair coin $`Y`$: covariance 0, different laws (Lean `cov_zero_laws_differ`). |
| 2 | "If $`X \perp Y`$ ... they don't covary" | **Correct** (the converse is false) | Independence gives covariance 0, as in the coin example in C2. |
| 2 | "if $`p_X(\cdot)=p_Y(\cdot)`$, $`\mathrm{Cov}[X,Y] \Rightarrow \mathrm{Var}[X]`$ ... MSE' $`= 0`$. Weird." | **Wrong**: the source of the "weird" | With equal marginals, $`\mathrm{Cov} \le \mathrm{Var}`$, with equality iff $`X = Y`$ almost surely. Independent copies give $`\mathrm{Cov} = 0`$ and $`\mathbb{E}[(X-Y)^{2}] = 2\,\mathrm{Var}`$ (C2; `sq_diff_eq_two_var_sub_two_cov`, `coin_counterexample`). |
| 2 | "Cov should only capture limited moments, def not moment $`n \geq 3`$ ... affine (scale + offsets) can't be detected" | **Correct**, sharpened | Correlation and covariance use only the second-order moments of the joint law. For a judge forecast $`f(x)`$, the correlation argmax depends on $`p^{\ast}`$ only through the first conditional moment $`m(x)`$ (C4.4). Affine blindness: `pcorr_affine`. |
| 2 | "even optimizing for Covariance$`[X,Y]`$ doesn't actually lead to 'MSE' $`=0`$ ... cuz of the terms $`\mathrm{Var}[X] + \mathrm{Var}[Y]`$" | **Correct**, with the mean term added | Maximizing covariance leaves the mean difference and both variances free. It has no maximizer on a scalable class, and on a bounded scale its maximizer is a step function (C4.2). |
| 3 | "it does seem optimizing Correlation & Covariance is always wrong ... never guarantees properness ... Even with $`N \to \infty`$ & perfect optimizer over $`\mathrm{Cov}[X,Y]`$, is 'wrong'?" | **Yes for identification**; "always wrong" is too strong | With $`N \to \infty`$ and a perfect optimizer, correlation returns the set $`\lbrace a\,m + b : a > 0 \rbrace`$, not $`p^{\ast}`$, and covariance returns no maximizer or a step function. Neither guarantees $`p^{\ast}`$, even in the limit. But the correlation set contains the truth's mean. Least-squares recalibration of any member recovers $`m`$ exactly, and for binary ratings $`m(x) = p^{\ast}(1 \mid x)`$ is the whole distribution (numerics: exact on 200 laws). For $`K \ge 3`$, laws with equal $`m`$ stay unseparated, for example $`(1/2, 0, 1/2)`$ and $`(0, 1, 0)`$ on $`\lbrace 0,1,2 \rbrace`$ (`instance_perfect_vs_point`). |

**Verdict on the pages.** The overall conclusion is correct: even with infinite data and a perfect optimizer, optimizing correlation or covariance does not identify the target distribution. Four steps are wrong:
- the "unless MSE is exactly 0" argument on page 1;
- the arrow "Corr = 0 ⇒ MSE_Z = 0" on page 2;
- "equal marginals ⇒ Cov = Var" on page 2;
- the squared-difference identity on page 2, which lacks the mean term.

The "Cov = 0 ⇒ equal laws?" question has the answer no. "Always wrong" should be "non-identifying". Correlation does recover the conditional mean up to an affine map, which is the whole distribution when ratings are binary.

## Errors found in the reply (C1 to C5 as sent)

None changes a conclusion. These are the missing conditions:

1. C4 "the truth $`\mathbb{E}[Y \mid x]`$ does maximize correlation" needs $`\mathrm{Var}(\mathbb{E}[Y \mid x]) > 0`$.
2. C4 "covariance ... has no maximizer at all" needs a scale-closed forecast class and a nonconstant `m`. On a bounded scale a maximizer exists, but it is a threshold step.
3. C3 "$`2(1-\rho)`$" needs population standardization; with `n-1` standard deviations the factor is `(n-1)/n`.
4. C5(a) "$`\ge 2\,\mathbb{E}[\mathrm{Var}(Y \mid x)]`$" is an equality for the perfect judge; the bound over all judges is $`\mathbb{E}[\mathrm{Var}(Y \mid x)]`$, reached by a degenerate judge.

## Reproduce

```bash
python3 experiments/68_corr_cov_mse_optimization_notes_check_start_30Nov2026/numerics/check_claims.py
pytest -q experiments/68_corr_cov_mse_optimization_notes_check_start_30Nov2026/tests
cd experiments/68_corr_cov_mse_optimization_notes_check_start_30Nov2026/lean && lake exe cache get && lake build && lake env lean Axioms.lean
```
