# Is Item Response Theory (IRT) Proper or Misspecified in LLM Evaluation and LLM Judges?

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/72_irt_properness_misspecification_validation_lean_start_30Nov2026/derivation/irt_properness_derivation_11-30-2026.md>

**As of:** 11-30-2026 · **Companion PDF:** [irt_properness_derivation_11-30-2026.pdf](irt_properness_derivation_11-30-2026.pdf) · **LaTeX source:** [irt_properness_derivation_11-30-2026.tex](irt_properness_derivation_11-30-2026.tex)

---

## What These Results Do and Do Not Show (Scope and Limits)

- **What IS true (Lean-checked):** When fitted by maximum likelihood estimation (MLE), Item Response Theory (IRT) optimizes conditional cross-entropy (log loss) over binary or ordinal observables. Because cross-entropy is strictly proper, *if* the true conditional law $p^*(Y_{j,i} \mid j,i)$ belongs to the IRT model family, expected negative log-likelihood is uniquely minimized at the true response probabilities $p^*$ (`IrtAudit.irt_mle_well_specified_unique_probs`).
- **What DOES NOT follow (Lean-checked):** Properness of the fitting objective on observables does **not** identify latent parameters $(\theta_j, a_i, b_i)$, does **not** make a unidimensional graphical model expressive enough for multidimensional or locally dependent data, does **not** make IRT discrimination ($a_j$) a proper judge ruler, and does **not** fix correlation-based validation of IRT outputs.
- **Explicit limits of each method/metric:**
  1. *1PL / 2PL / Graded Response Model (GRM) MLE:* Identifies observables only inside the assumed family; $\theta_j$ is identified only up to positive affine transformations $(c\theta_j + d, c>0)$ in GRM/positive-slope 2PL, and up to nonzero affine + sign-flip $(-c\theta_j + d)$ in unrestricted 2PL.
  2. *Unidimensional 1D graphical model:* Forces rank-1 logit differences ($\det_{2\times 2}(\Delta L) = 0$) even when negative discriminations $a_i \in \mathbb{R}$ are allowed, and forces conditional independence given $\theta_j$. Any matrix with nonzero $2\times 2$ logit-difference determinant or any correlated item pair incurs a uniform strictly positive Kullback–Leibler (KL) divergence floor ($\exists \varepsilon > 0$ across all $(\theta, a, b)$).
  3. *IRT discrimination $a_j$ as a judge ruler:* Invariant to threshold shifts $b_j \mapsto b_j + \Delta$; a high-$a_j$ shifted judge can incur arbitrarily worse cross-entropy and strictly positive Brier degradation relative to a calibrated lower-$a_j$ judge.
  4. *Correlation validation ($r, \rho$):* Positive affine shifts $s' = cs + d$ ($c > 0$) preserve $r = +1$ (when $\mathrm{Var}(s) > 0$) and exact ordering while allowing MSE to exceed any threshold $T \in \mathbb{R}$ (`affine_corr_one_unbounded_mse`) and hiding subgroup ranking reversals.

---

## 1. Group 1: Well-Specified MLE Strict Properness (`IrtAudit.irt_mle_well_specified_unique_probs`)

For any strictly positive categorical laws $p, q$ on $K$ categories:

$$D_{\mathrm{KL}}(p \,\|\, q) = \sum_{k=0}^{K-1} p_k \log\frac{p_k}{q_k} = -\sum_{k=0}^{K-1} p_k \log\frac{q_k}{p_k} \ge -\sum_{k=0}^{K-1} p_k \left(\frac{q_k}{p_k} - 1\right) = 0,$$

with equality iff $q = p$ (`catKL_nonneg`, `catKL_eq_zero_iff`). Because $\mathrm{NLL}(p,q) - \mathrm{NLL}(p,p) = D_{\mathrm{KL}}(p \,\|\, q)$, when $p^*_{j,i} = \sigma(a_{0,i}(\theta_{0,j} - b_{0,i}))$ lies in the 2PL family and weights $w_{j,i} > 0$:

$$\mathcal{L}_{\mathrm{NLL}}(\theta,a,b) - \mathcal{L}_{\mathrm{NLL}}(\theta_0,a_0,b_0) = \sum_{j,i} w_{j,i}\, D_{\mathrm{KL}}\!\big(p^*_{j,i} \,\|\, p_{\theta,a,b}(j,i)\big) \ge 0,$$

with equality iff $p_{\theta,a,b}(j,i) = p^*_{j,i}$ for all $(j,i)$.

---

## 2. Group 2: Latent Scale and Sign Non-Identifiability

1. **1PL shift (`rasch_shift_invariant`):** $\sigma((\theta_j + d) - (b_i + d)) = \sigma(\theta_j - b_i)$.
2. **2PL affine + sign-flip (`two_pl_affine_invariant`, `two_pl_sign_flip_reverses_ranking`):** For $c \neq 0$,

$$\sigma\!\left(\frac{a_i}{c}\big((c\theta_j + d) - (c b_i + d)\big)\right) = \sigma\!\big(a_i(\theta_j - b_i)\big).$$

Setting $c = -1, d = 0$ leaves all observable probabilities identical while reversing every ability ranking ($\theta_{j_1} < \theta_{j_2} \iff -\theta_{j_2} < -\theta_{j_1}$).
3. **GRM positive-affine (`grm_affine_invariant`, `grm_intercept_affine_invariant`):** For $c > 0$, transforming $(\theta_j, a_i) \mapsto (c\theta_j + d, a_i/c)$ preserves all cumulative probabilities and strict threshold ordering under location thresholds $b_{i,k} = \tau_{i,k}/a_i \mapsto c b_{i,k} + d$, or equivalently intercepts $\tau_{i,k} \mapsto \tau_{i,k} + (a_i / c) d$.

---

## 3. Group 3: Unidimensional Graphical-Model Impossibility

- **Positive $a_i > 0$ (`two_pl_pos_crossover_impossible`):** Implies strict stochastic dominance ($\theta_1 < \theta_2 \implies P_{1,i} < P_{2,i}$ for all $i$), ruling out any crossover $P_{0,0} > P_{1,0}$ and $P_{0,1} < P_{1,1}$.
- **Unrestricted $a_i \in \mathbb{R}$ (`two_pl_logit_diff_det_zero`, `two_pl_unrestricted_uniform_kl_floor`):** Even if negative discriminations are allowed, $L_{j,i} - L_{j_0,i} = a_i(\theta_j - \theta_{j_0})$ has rank 1, forcing

$$(L_{j_1,i_0} - L_{j_0,i_0})(L_{j_2,i_1} - L_{j_0,i_1}) - (L_{j_2,i_0} - L_{j_0,i_0})(L_{j_1,i_1} - L_{j_0,i_1}) = 0.$$

Any matrix with nonzero logit-difference determinant incurs a **uniform** strictly positive KL divergence floor $\exists\,\varepsilon > 0,\;\forall (\theta, a, b)$ (`two_pl_rank2_crossover_uniform_floor`: $L = \begin{pmatrix}0&0\\1&0\\0&1\end{pmatrix}$ gives $\det = 1$, numerical $\min_{1\mathrm{D}} \mathrm{KL} \approx 0.03998 > 0$).

---

## 4. Group 4: Local Independence KL Pythagorean Identity

For any positive $2\times 2$ joint law $P$ with marginals $m_1, m_2$ and any product law $q_1 \otimes q_2$ (`joint2x2_product_kl_pythagorean`, `joint2x2_local_indep_kl_ge_cmi`):

$$D_{\mathrm{KL}}(P \,\|\, q_1 \otimes q_2) = D_{\mathrm{KL}}(P \,\|\, m_1 \otimes m_2) + D_{\mathrm{KL}}(m_1 \,\|\, q_1) + D_{\mathrm{KL}}(m_2 \,\|\, q_2) \ge I(Y_1; Y_2 \mid \theta).$$

Witness `local_dep_strict_kl_floor_witness` ($p_{00}=p_{11}=2/5, p_{01}=p_{10}=1/10$): single-item marginals are both exact $1/2$, yet every product law incurs joint KL $\ge 0.19274$ nats.

---

## 5. Groups 5 & 6: IRT Discrimination and Correlation Validation

- **IRT discrimination (`irt_judge_disc_shift_invariant_kl_pos`, `irt_disc_rank_reversal_witness`):** Shifting $b_j \mapsto b_j + \Delta$ ($\Delta \neq 0$) preserves $a_j$ exactly while adding positive KL and Brier excess. Judge A ($a_A = 2, b_A = 3$) beats Judge B ($a_B = 1, b_B = 0$) by $2\times$ on discrimination while losing strictly on cross-entropy and Brier.
- **Correlation validation (`affine_score_preserves_order_and_corr_one`, `affine_pearson_eq_one_of_var_pos`, `affine_corr_one_unbounded_mse`, `overall_rank_preserved_subgroup_reversed_witness`):** Positive affine rescaling $s' = cs + d$ ($c > 0$) preserves order and $r = +1$ (when $\mathrm{Var}(s) > 0$) while MSE exceeds any threshold $T \in \mathbb{R}$ (`affine_corr_one_unbounded_mse`), and $r_{\text{overall}} = +1$ can coexist with strict subgroup rank reversal.

---

## 6. Empirical Summary (Experiment 72 Real-Data Tests, `B = 10,000` Cluster Bootstrap)

| Study / Dataset | Comparison | Primary Diff | 95% CI | Holm $p$ | Corr ($\rho / r$) | Outcome |
|---|---|---|---|---|---|---|
| Study A: DICES-350 | `1D GRM - 3D MIRT` (nRPS) | $+0.0064$ | $[+0.0040, +0.0089]$ | $< 0.001$ | $0.908 / 0.946$ | 3D MIRT wins |
| Study A: DICES-990 | `1D GRM - 3D MIRT` (nRPS) | $+0.0016$ | $[-0.0002, +0.0035]$ | $0.089$ | $0.915 / 0.934$ | Tied (ns) |
| Study A: POPQUORN Offens. | `1D GRM - 2D MIRT` (nRPS) | $-0.0115$ | $[-0.0143, -0.0088]$ | $< 0.001$ | $0.705 / 0.706$ | 1D wins (sparse) |
| Study A: POPQUORN Polite. | `1D GRM - 3D MIRT` (nRPS) | $-0.0177$ | $[-0.0202, -0.0154]$ | $< 0.001$ | $0.724 / 0.730$ | 1D wins (sparse) |
| Study B1: SummEval | `1D GRM - 3D MIRT` (nRPS) | $+0.0014$ | $[-0.0003, +0.0032]$ | $0.113$ | $0.941 / 0.980$ | Tied within-CV; 3D wins xdim ($+0.0033$) |
| Study B1: SummEval Joint | `1D Prod - Gauss. Copula` (Brier) | $+0.0198$ | $[+0.0166, +0.0230]$ | $< 0.001$ | resid $r=+0.237$ | Local indep. fails |
| Study B2: Exp 46 16-Judge | `1D 2PL - 3D MIRT` (Brier) | $+0.0594$ | $[+0.0499, +0.0691]$ | $< 0.001$ | $0.912 / 0.986$ | 3D wins; high $\rho$ |
| Study C: DICES-350 Judges | `nRPS(Astra) - nRPS(Opus)` ($\hat{a}_{\mathrm{te}}=1.08$ vs $0.54$) | $+0.0405$ | Skill $-0.110$ vs $+0.066$ | — | $\rho_\theta = 0.71$ vs $0.69$ | $\hat{a}_j$ inverts judge |
