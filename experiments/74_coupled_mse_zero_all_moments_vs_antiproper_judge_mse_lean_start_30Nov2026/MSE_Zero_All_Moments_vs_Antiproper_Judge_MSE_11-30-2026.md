# What Zero Coupled Mean Squared Error Identifies and What Independent Judge Samples Minimize

**As of 11-30-2026.** Brando Miranda · Experiment 74 · `corr-vs-ce-llm-judges-need-proper-scores-evals`. [Typeset derivation](MSE_Zero_All_Moments_vs_Antiproper_Judge_MSE_11-30-2026.pdf)

Mean squared error (MSE) depends on how two observations are paired. A coupled pair with zero error agrees on every positive-weight row. For an independently sampled judge, human disagreement puts a positive lower bound on the population risk. Whether a judge can attain that bound depends on its allowed outputs.

## 1. Coupled observations

Let $(X,Y)$ have a nonempty finite joint law with rows $(w_\omega,x_\omega,y_\omega)$, positive weights and total weight $W$. Then

$$
\mathbb E[(X-Y)^2]=0
\iff \sum_\omega w_\omega(x_\omega-y_\omega)^2=0
\iff x_\omega=y_\omega\ \text{for every row}.
$$

Each summand is nonnegative and every weight is positive. Substituting the equal coordinates into a test function $\phi$ gives identical expectations. Taking an indicator for each atom gives equal marginal distributions. Taking $\phi(z)=z^k$ gives equal raw moments for every natural $k$. The Lean theorem uses integer rows and integer-valued tests. Substitution also explains the result for real-valued functions on the same finite support.

The squared 2-Wasserstein distance $W_2^2(p_X,p_Y)$ is the infimum of MSE over couplings of the two marginals. The given coupling is one candidate. Its cost can be positive even when another coupling of the same marginals has cost zero. This interpretation uses the definition of $W_2$.

### A positive-MSE counterexample

Keep $Y$ uniform on $\{-1,1\}$ throughout. Take $\varepsilon_j$ independent of $Y$. The table gives the probability of each noise value and its first three raw moments.

| Noise | $-2$ | $-1$ | $0$ | $2$ | $\mathbb E[\varepsilon_j]$ | $\mathbb E[\varepsilon_j^2]$ | $\mathbb E[\varepsilon_j^3]$ |
|---|---:|---:|---:|---:|---:|---:|---:|
| $\varepsilon_1$ | $1/4$ | $0$ | $1/2$ | $1/4$ | $0$ | $2$ | $0$ |
| $\varepsilon_2$ | $0$ | $2/3$ | $0$ | $1/3$ | $0$ | $2$ | $2$ |

For any positive rational $\delta$, set $X_j=Y+\delta\varepsilon_j$. Independence factors the mixed moments. Centering then gives $\mathbb E[Y\varepsilon_j]=0$, $\mathbb E[Y^2\varepsilon_j]=\mathbb E[Y^2]\mathbb E[\varepsilon_j]=0$ and $\mathbb E[Y\varepsilon_j^2]=\mathbb E[Y]\mathbb E[\varepsilon_j^2]=0$. Hence

$$
\begin{aligned}
\mathbb E[X_j]&=0, &
\operatorname{Var}(X_j)&=1+2\delta^2, &
\operatorname{Cov}(X_j,Y)&=1,\\
\mathbb E[(X_j-Y)^2]&=2\delta^2, &
\mathbb E[X_1^3]&=0, &
\mathbb E[X_2^3]&=2\delta^3.
\end{aligned}
$$

Both pairs have the same Pearson correlation: their common covariance is positive, $\operatorname{Var}(Y)=1$, and their common squared correlation is $1/(1+2\delta^2)$. Nevertheless, the third raw moments and hence the $X$ marginals differ. This family gives arbitrarily small positive MSE on varying finite supports. The witness separates one specific higher moment.

## 2. Independent judge samples and deterministic scalar predictions

Keep the items of positive weight $u_i$ and sample item $I=i$ with probability $u_i/\sum_j u_j$. At least one such item is required. The risk places no restriction on forecasts at zero-weight items. On item $i$, let $Y$ be a fresh human draw from $p_i^*$, and let $\hat Y$ be an independent judge draw from $q_i$. Denote their conditional means by $m_i,\mu_i$ and their conditional variances by $V_i,S_i$, respectively. A deterministic scalar report is $f(i)$.

Conditioning on item $i$, center both draws. The centered terms have mean zero, and conditional independence makes their cross product have mean zero. Consequently

$$
R_i(q_i)=\mathbb E[(\hat Y-Y)^2\mid I=i]=(\mu_i-m_i)^2+S_i+V_i.
$$

Averaging gives $R(q)\ge\mathbb E_I[V_I]$. Truthful sampling gives $R(p^*)=2\mathbb E_I[V_I]$. Under disagreement on at least one positive-weight item, both numbers are strictly positive.

- **Scalar reports.** Substituting the point mass $\delta_{f(i)}$ gives $R_i(\delta_{f(i)})=V_i+(f(i)-m_i)^2$. If every $m_i$ is an allowed action, reporting it exactly attains the lower bound, at half the risk of truthful sampling under disagreement. The optimal scalar alone need not identify the human law. On $\{0,1,2\}$ the laws $(1/2,0,1/2)$ and $(0,1,0)$ have the same mean but different second moments. On $\{0,1\}$ the mean determines the law.
- **Samples restricted to labels.** On a finite alphabet $A$, averaging the scalar risks over $a\sim q_i$ gives $R_i(q_i)=V_i+\sum_{a\in A}q_i(a)(a-m_i)^2$. The minimum is $V_i+\min_{a\in A}(a-m_i)^2$. Any distribution supported on the nearest labels attains it. For a fair binary human law, both labels are nearest, so every binary forecast scores $1/2$. The scalar action $1/2$ would score $1/4$.
- **Strict improvement on an admissible example.** Give equal weight to two items with respective human laws $(1/2,0,1/2)$ and $(0,1,0)$. Both have mean $1$. Always reporting label $1$ scores $1/2$ on average, versus $1$ for truthful sampling. A proper distribution score must make truth optimal for every human law, so this single example establishes impropriety. For a point forecast at the mean, $W_2^2(\delta_{m_i},p_i^*)=V_i$ because there is only one coupling with that constant coordinate.

## 3. Probability forecasts scored against a single rating

Fix one item and abbreviate $p=p_i^*$ and $q=q_i$. The forecast is a probability vector on $K\ge2$ ordered labels $0,\ldots,K-1$. For a binary indicator $Z$ of mean $b$, $\mathbb E[(a-Z)^2]=(a-b)^2+b(1-b)$.

**Multiclass Brier score.** Apply the identity to the indicators of the individual labels and sum. The one-hot vector of the observed label is $\mathbf e_Y$. The expected score is

$$
\mathbb E_p\lVert q-\mathbf e_Y\rVert_2^2
=\sum_{k=0}^{K-1}(q_k-p_k)^2+1-\sum_{k=0}^{K-1}p_k^2.
$$

**Normalized ranked probability score (RPS).** Let $F_q(t)=\sum_{k=0}^t q_k$. Apply the identity to the indicators of $Y\le t$ and average over the $K-1$ nontrivial thresholds. The expected score is

$$
\mathbb E_p[\mathrm{RPS}(q,Y)]=\frac{1}{K-1}\sum_{t=0}^{K-2}
\left[(F_q(t)-F_p(t))^2+F_p(t)(1-F_p(t))\right].
$$

Brier excess is zero exactly when the probability vectors agree. RPS excess is zero exactly when the cumulative probabilities agree. Successive differences and total mass one then recover the entire vector. Thus both scores identify the distribution and all its conditional moments. On the noisy three-label item alone, truth and the point forecast score $1/2$ and $2$ under Brier, and $1/4$ and $1/2$ under normalized RPS.

## 4. What was checked

| Result | Evidence and scope |
|---|---|
| Zero coupled MSE | **Lean-checked** on positive-weight integer rows. `mse_zero_iff_eq_on_support`, `mse_zero_implies_all_expectations_equal` and `mse_zero_implies_all_moments_equal` cover all integer-valued tests and all natural powers. |
| Positive-MSE family | **Lean-checked** for every positive rational scale by `scaled_positive_mse_diff_third`. `same_marginal_first_two_moments_diff_third_witness` and `positive_mse_same_joint_second_moments_diff_third_witness` also check the explicit integer tables. Pearson follows from the proved moments. |
| Independent judge and scalar risk | **Lean-checked** in cleared count units by `item_indep_mse_decomp_general`, `item_indep_mse_ge_cond_var_general` and `item_indep_mse_truthful_eq_twice_var_general`. `item_indep_mse_point_mass_general` covers a rational report. For a nearest admissible integer label, `grid_nearest_risk_and_equality` characterizes all forecasts that tie its risk using their positive-count support. `sampled_judge_mse_strictly_antiproper_general` gives the multi-item lower bound and the truthful risk. `sampled_judge_mse_antiproper_concrete_witness` gives an admissible strict comparison, and `binary_label_tie_witness` covers every binary count forecast for the fair target. |
| Multiclass Brier | **Lean-checked** for equal-length category counts. `brier_raw_risk_decomp_general` decomposes the raw risk, `brier_zero_excess_implies_all_cond_moments_equal` covers integer-valued tests of category indices, and `brier_positive_floor_yet_unique_witness` evaluates the example. |
| Ranked probability score | **Lean-checked** for normalized rational probability vectors in `rps_risk_decomposition` and `rps_strictly_proper` in [Experiment 40](../40_g_d_theory_dollar_pareto_crps_start_27Nov2026/theory/GTheory.lean). Those results use the sum over thresholds. Dividing by $K-1>0$ gives the normalization here. [Compiler receipt](../40_g_d_theory_dollar_pareto_crps_start_27Nov2026/lean_check.txt) |
| Wasserstein distances | Definition and unique-coupling observations above. The Python script checks the 1D sorted-atom costs. The Experiment 74 Lean file contains no optimal transport theorem. |

[Experiment 74 Lean source](lean/MseMomentsAndJudgeAudit.lean) · [Compiler and axiom receipt](results/lean_compile_output_30Nov2026.txt) · [Exact-fraction checks](scripts/check_mse_moments_and_antiproperness.py) · [Numerical receipt](results/numerics_output_30Nov2026.txt) · [pytest receipt](results/pytest_output_30Nov2026.txt). [The reading guide](HOW_TO_READ_RESULTS.md) records the positive-mass assumptions, cleared denominators and excluded draws.
