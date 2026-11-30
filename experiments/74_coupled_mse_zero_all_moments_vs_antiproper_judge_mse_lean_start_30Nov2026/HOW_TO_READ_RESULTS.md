# How to read the Experiment 74 results · 11-30-2026

**As of 11-30-2026.** Every reported risk is an expectation under a specified finite law. Scores are calculated exactly. This experiment uses neither a fitted judge nor a train, validation or test split.

## Which error is being measured?

| Quantity | Definition and units | Reference value |
|---|---|---|
| Coupled mean squared error (MSE) | Average squared difference for the specified joint pair $(X,Y)$, in squared rating units. Lower means closer paired values. | Zero exactly on diagonal support. In the scaled witness both joint laws have MSE $2\delta^2$. |
| Independent-draw judge MSE | Average squared difference between a judge sample and a fresh human rating drawn independently given the same item, in squared rating units. Lower is better under this loss. | Over the two equally weighted three-label items, the point forecast at $1$ scores $1/2$, and truthful sampling scores $1$. Point forecast minus truth is $-1/2$. |
| Deterministic scalar MSE | Average squared difference between a scalar report and the human rating, in squared rating units. | A permitted report at the conditional mean attains the conditional variance. For a fair binary target the scalar $1/2$ scores $1/4$, while each permitted binary label scores $1/2$. |
| Squared 2-Wasserstein distance | Minimum coupling MSE over two fixed finite marginal laws, in squared rating units. Lower means closer marginals. Python sorts the two atom lists after repeating each row according to its integer weight. | For the point forecast at the mean, the average squared distance to the two human laws above is $1/2$. |
| Multiclass Brier score | Sum of squared errors of the category probabilities against one-hot observed labels. Range $[0,2]$, lower is better. | On the single noisy three-label item, truthful risk is $1/2$, point forecast risk is $2$, and point forecast excess over truth is $3/2$. |
| Normalized ranked probability score (RPS) | Mean squared error of the $K-1$ cumulative probabilities against the corresponding observed threshold indicators. Range $[0,1]$, lower is better. | On that same noisy item, truthful risk is $1/4$, point forecast risk is $1/2$, and point forecast excess over truth is $1/4$. |

The first witness item has human probabilities $(1/2,0,1/2)$ and the second has $(0,1,0)$. A point forecast assigns all probability to label $1$. The fair binary example is a separate law on $\{0,1\}$. Each difference in the table compares forecasts using one score under one human law or item mixture.

## How the integer statements become probability statements

- **Joint tables.** Discard zero-weight rows. Divide by the total positive weight $W$ for expectations, including MSE, and by $W^2$ for variance and covariance numerators. The support theorem holds algebraically even for an empty list. A probability interpretation requires $W>0$.
- **One item, independent draws.** Judge and human count lists have nonnegative counts and positive masses $D_q,D_p$, which may differ. Direct pair risk has denominator $D_qD_p$. The decomposition uses the common squared denominator $D_q^2D_p^2$. For a deterministic rational action $a/b$ with $b>0$, the scalar identity clears $D_p^2 b^2$. The integer identities can hold on signed or empty lists as algebraic statements.
- **Several items.** The multi-item theorem uses common count mass $D>0$ across all judge and human tables, positive integer item weights $u_i$ and strictly positive aggregate human variance. Divide each aggregate by $D^2\sum_i u_i$. Omit zero-weight items before normalizing. If all items have zero weight, there is no item law. If there are positive-weight items and all their human ratings are deterministic, truthful sampling has zero risk. Python normalizes each count list separately. The same rational probabilities can be represented at a common denominator by rescaling the counts.
- **Brier.** The integer identity assumes aligned vectors of equal length. For a probability interpretation both must have nonnegative counts of the same positive mass $D$. The raw risk numerator divides by $D^3$ and the sum of squared count differences divides by $D^2$ to give excess risk. The normalized RPS calculation uses cumulative probabilities and divides the threshold sum by $K-1$, with $K\ge2$.

## What the Python and Lean checks establish

The numerical script uses seed `2026113074` and exact rational arithmetic. It checks 500 diagonal joint tables and 500 corresponding tables with one perturbed row. It checks the positive-MSE witness at three specified rational scales plus 100 seeded rational draws. The multi-item identities pass for 498/500 draws: two contained a zero-mass count list and none were excluded for zero aggregate variance. The Brier and normalized RPS identities pass for 296/300 forecast/human pairs, with four zero-mass exclusions. Each eligible human vector is tested with the generated forecast and with itself. Finite-law risks are exact, so sampling intervals and significance tests do not apply. The randomized checks exercise the implementation. Generality comes from the stated Lean theorems.

[Theorem map and derivation](MSE_Zero_All_Moments_vs_Antiproper_Judge_MSE_11-30-2026.md) · [Compiler and axiom output](results/lean_compile_output_30Nov2026.txt) · [Numerical output](results/numerics_output_30Nov2026.txt) · [pytest output](results/pytest_output_30Nov2026.txt).
