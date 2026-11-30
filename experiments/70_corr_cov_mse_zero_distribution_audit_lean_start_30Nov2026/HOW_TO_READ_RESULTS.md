# Reading the results of Experiment 70 · 11-30-2026

**As of 11-30-2026.** Figure 1 measures how closely a fitted forecast reproduces a known synthetic rating distribution. Each point evaluates a fit against the same two population distributions. There are no human ratings, held-out test samples, or estimated target histograms. [Figure 1](results/fig1_finite_n_brier_vs_scalar_mse_and_cov.png) · [Numerical receipt](results/math_numerics_output_30Nov2026.txt)

## What was fitted?

Each training pair consists of an independently chosen context (two equally likely contexts) and one rating in $\{0,1,2\}$. In context order, the rating probabilities are $(0.25,0.50,0.25)$ and $(0.10,0.20,0.70)$. At each training size $N$ in $\{10,50,200,1000,5000\}$, all three methods use the same 60 training samples. The seed is 20261130.

| Training objective | Candidate predictions and exact empirical optimum | Rule where the optimum is nonunique |
|---|---|---|
| Minimize multicategory Brier score | Any probability vector per context. Use the observed category frequencies. | Use a uniform forecast for an unobserved context. |
| Minimize scalar mean squared error (MSE) | Any scalar in $[0,2]$ per context. Use the sample context mean. For Figure 1, place all forecast mass at this scalar, including when it lies between ratings. | Use the midpoint 1 for an unobserved context. |
| Maximize covariance with the rating | Any scalar in $[0,2]$ per context. The objective is linear in each output. Choose 2 where the sample context mean is above the pooled sample mean and 0 where it is below. | Choose 2 for an equal mean or an unobserved context. Both have zero coefficient in the objective. |

Each row gives a global empirical optimum. There is no optimizer initialization, tuning budget, or validation selection.

## What distance and uncertainty does Figure 1 show?

For a context $i$, let $F_{q_i}$ and $F_{p_i}$ be the cumulative distribution functions of its forecast and its true rating distribution. Its plotted distance is the 1-Wasserstein distance divided by the rating range:

$$
d_i(q_i,p_i)=\frac{1}{2}\int_0^2 |F_{q_i}(t)-F_{p_i}(t)|\,dt.
$$

Figure 1 averages $d_i$ equally over the two contexts, then averages over the 60 independent training samples. For histograms on $\{0,1,2\}$ the per-context integral is the sum of the absolute cumulative-probability differences at cutoffs 0 and 1. For a point mass at $m$, the per-context distance is $\sum_{r=0}^2 p_i(r)|r-m|/2$. This includes noninteger $m$ without rounding. Zero means exact distribution recovery, 1 is the largest possible distance, and lower is better.

The error bars are **pointwise 95% confidence intervals for the mean distance over new training samples**. For Brier and scalar MSE, each uses the sample mean plus or minus 1.96 standard errors across 60 samples. For covariance, the first context is equally far from either endpoint. Consequently the two-context distance has just two possible values, 0.35 and 0.65. We transform the two-sided exact Clopper–Pearson interval for the probability of 0.65 to the distance scale. Even if every observed value equals 0.35, the upper limit exceeds 0.35. The curves share training samples; their individual intervals are not paired difference tests.

| Training sample count | Brier fit | Scalar MSE fit | Covariance fit |
|---|---|---|---|
| 10 | 0.1554 [0.1409, 0.1699] | 0.2905 [0.2806, 0.3004] | 0.3800 [0.3613, 0.4115] |
| 5000 | 0.0062 [0.0056, 0.0068] | 0.2666 [0.2662, 0.2670] | 0.3500 [0.3500, 0.3679] |
| Population-optimal fit on this law (exact distance) | 0 | 0.2650 | 0.3500 |

The last row uses the true distributions, the two population means, or the two population covariance-maximizing endpoints, respectively. At the truth the population Brier **risk** is 0.5425 on its 0–2 scale. At the conditional means the population scalar MSE is 0.4700 in squared rating units. The figure plots distribution distance; its Brier curve can reach zero distance while the corresponding score still has positive risk.

## What was formally or numerically checked?

The [theorem table](README.md#what-lean-compiled) gives the mathematical domain and hypotheses of each Lean result. Finite counterexamples disprove universal claims with a single admissible law. The [Python script](scripts/check_math_numerics.py) uses exact rational arithmetic for weights and algebraic comparisons, and a named floating-point tolerance for the square roots in standardization and for the plotted distances. The simulation illustrates five finite sample sizes on one law. It establishes neither a general statistical convergence rate nor performance on human ratings. [Compiler output](results/lean_compile_output_30Nov2026.txt) · [Pytest output](results/pytest_output_30Nov2026.txt)
