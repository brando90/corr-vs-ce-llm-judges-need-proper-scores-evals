import Mathlib.Tactic

/-!
# Experiment 145A: Finite-Sample Winner's-Curse Constant-Abstention Decision Theory
and Cluster-Effective Sample-Size Concentration

Proves 7 core declarations (complete proofs, zero unproved holes, core axioms only):
1. `winners_curse_zero_margin_false_deploy_gt`: For `p ∈ (0, 1)` and `J ≥ 2`,
   `1 - (1 - p)^J > p` and `1 - (1 - p)^(J + 1) > 1 - (1 - p)^J`.
2. `margin_gate_false_deploy_union_le`: Union-bounded false-deployment control `≤ δ`
   for any `J ≥ 1` candidate judges with per-judge tail `p_j ≤ δ / J`.
3. `margin_gate_hoeffding_threshold_suff`: Explicit closed-form margin
   `τ ≥ w * sqrt(log(J / δ) / (2 * n))` guarantees `exp(-2 * n * τ^2 / w^2) ≤ δ / J`.
4. `abstention_oracle_excess_regret_le`: Finite-sample oracle excess-regret bound
   relative to `min R_const R_best` under a margin-corrected abstention gate.
5. `sample_split_vs_margin_width_ratio`: Exact algebraic equivalence showing when
   full-`n` union-bounded margin `τ_n(J, δ)` is strictly tighter than split-sample
   holdout acceptance `τ_{α n}(1, δ)`: iff `α < log(1 / δ) / log(J / δ)`.
6. `cluster_average_hoeffding_effective_g`: Explicit effective cluster-count threshold
   `G ≥ w_G^2 * log(1 / δ) / (2 * Δ^2)` for independent cluster averages.
7. `shared_label_n100_counterexample`: Exact counterexample showing `n = 100`
   perfectly correlated binary votes (`Z ~ Bern(3/5)`, forecasts `3/5` vs `2/5`)
   have error `2/5 > exp(-2)` while `G = 1` gives valid bound `exp(-1/50) > 2/5`.
-/

namespace AbstentionGate145

open Real Finset

/-- Theorem 1: Under a zero-margin same-vote acceptance gate on `J` independent
inferior judges with per-judge false-pass probability `p ∈ (0, 1)`, the pool-level
false-deployment probability `1 - (1 - p)^J` strictly exceeds `p` for every `J ≥ 2`
and strictly increases with every added judge. -/
theorem winners_curse_zero_margin_false_deploy_gt
    (p : ℝ) (hp0 : 0 < p) (hp1 : p < 1) (J : ℕ) (hJ : 2 ≤ J) :
    p < 1 - (1 - p) ^ J ∧ 1 - (1 - p) ^ J < 1 - (1 - p) ^ (J + 1) := by
  have h1p_pos : 0 < 1 - p := sub_pos.mpr hp1
  have h1p_lt1 : 1 - p < 1 := by linarith
  have hpow_pos : 0 < (1 - p) ^ J := pow_pos h1p_pos J
  have hstep : (1 - p) ^ (J + 1) < (1 - p) ^ J := by
    rw [pow_succ]
    nlinarith
  have hJ1 : 1 < J := by omega
  have hpow_lt : (1 - p) ^ J < (1 - p) ^ 1 := pow_lt_pow_right_of_lt_one₀ h1p_pos h1p_lt1 hJ1
  rw [pow_one] at hpow_lt
  exact ⟨by linarith, by linarith⟩

/-- Theorem 2: Union-bounded false-deployment control for a margin-corrected same-vote
constant-abstention gate across `J ≥ 1` candidate judges. -/
theorem margin_gate_false_deploy_union_le
    (J : ℕ) (hJ : 0 < J) (δ : ℝ) (p : Fin J → ℝ)
    (hp : ∀ j : Fin J, p j ≤ δ / (J : ℝ)) :
    (∑ j : Fin J, p j) ≤ δ := by
  have hJpos : (0 : ℝ) < (J : ℝ) := Nat.cast_pos.mpr hJ
  calc
    (∑ j : Fin J, p j) ≤ ∑ _j : Fin J, (δ / (J : ℝ)) := Finset.sum_le_sum (fun j _ => hp j)
    _ = (J : ℝ) * (δ / (J : ℝ)) := by simp
    _ = δ := mul_div_cancel₀ δ (ne_of_gt hJpos)

/-- Theorem 3: Closed-form Hoeffding margin `τ ≥ w * sqrt(log(J / δ) / (2 * n))`
suffices to make each candidate judge's false-deployment tail `≤ δ / J`. -/
theorem margin_gate_hoeffding_threshold_suff
    (J : ℕ) (hJ : 1 ≤ J) (n w δ τ : ℝ)
    (hn : 0 < n) (hw : 0 < w) (hδ0 : 0 < δ) (hδ1 : δ ≤ 1)
    (hτ : w * Real.sqrt (Real.log ((J : ℝ) / δ) / (2 * n)) ≤ τ) :
    Real.exp (-2 * n * τ ^ 2 / w ^ 2) ≤ δ / (J : ℝ) := by
  have hJpos : (0 : ℝ) < (J : ℝ) := by exact_mod_cast (lt_of_lt_of_le Nat.zero_lt_one hJ)
  have hJge1 : (1 : ℝ) ≤ (J : ℝ) := by exact_mod_cast hJ
  have hratio_ge1 : 1 ≤ (J : ℝ) / δ := (one_le_div hδ0).mpr (le_trans hδ1 hJge1)
  have hlog_nn : 0 ≤ Real.log ((J : ℝ) / δ) := Real.log_nonneg hratio_ge1
  have harg_nn : 0 ≤ Real.log ((J : ℝ) / δ) / (2 * n) := div_nonneg hlog_nn (by linarith)
  have hsqrt_nn : 0 ≤ Real.sqrt (Real.log ((J : ℝ) / δ) / (2 * n)) := Real.sqrt_nonneg _
  have hprod_nn : 0 ≤ w * Real.sqrt (Real.log ((J : ℝ) / δ) / (2 * n)) := mul_nonneg (le_of_lt hw) hsqrt_nn
  have hτ_nn : 0 ≤ τ := le_trans hprod_nn hτ
  have hsq : (w * Real.sqrt (Real.log ((J : ℝ) / δ) / (2 * n))) ^ 2 ≤ τ ^ 2 :=
    sq_le_sq' (by linarith) hτ
  rw [mul_pow, Real.sq_sqrt harg_nn] at hsq
  have hdiv : Real.log ((J : ℝ) / δ) / (2 * n) ≤ τ ^ 2 / w ^ 2 := by
    rw [div_le_div_iff₀ (by linarith : (0 : ℝ) < 2 * n) (sq_pos_of_pos hw)]
    have hmul : w ^ 2 * (Real.log ((J : ℝ) / δ) / (2 * n)) * (2 * n) ≤ τ ^ 2 * (2 * n) :=
      mul_le_mul_of_nonneg_right hsq (by linarith)
    have hsimp : w ^ 2 * (Real.log ((J : ℝ) / δ) / (2 * n)) * (2 * n) = Real.log ((J : ℝ) / δ) * w ^ 2 := by
      field_simp
    linarith
  have hexp_le : -2 * n * τ ^ 2 / w ^ 2 ≤ -Real.log ((J : ℝ) / δ) := by
    have h2n : 2 * n * (Real.log ((J : ℝ) / δ) / (2 * n)) ≤ 2 * n * (τ ^ 2 / w ^ 2) :=
      mul_le_mul_of_nonneg_left hdiv (by linarith)
    have hL : 2 * n * (Real.log ((J : ℝ) / δ) / (2 * n)) = Real.log ((J : ℝ) / δ) := by field_simp
    have hR : 2 * n * (τ ^ 2 / w ^ 2) = 2 * n * τ ^ 2 / w ^ 2 := by ring
    have hN : -2 * n * τ ^ 2 / w ^ 2 = -(2 * n * τ ^ 2 / w ^ 2) := by ring
    linarith
  calc
    Real.exp (-2 * n * τ ^ 2 / w ^ 2) ≤ Real.exp (-Real.log ((J : ℝ) / δ)) :=
      Real.exp_le_exp.mpr hexp_le
    _ = ((J : ℝ) / δ)⁻¹ := by
      rw [Real.exp_neg, Real.exp_log (div_pos hJpos hδ0)]
    _ = δ / (J : ℝ) := by field_simp

/-- Theorem 4: Finite-sample oracle excess-regret bound relative to `min R_const R_best`
under a margin-corrected constant-abstention gate with margin `τ ≥ 0`, loss width `w > 0`,
and tail budget `δ ∈ [0, 1]`. Covers both regimes with a concentration buffer `2 * τ`
(so Hoeffding concentration guarantees `p_err ≤ δ` whenever `R_const - R_best > 2 * τ`):
(i) when `R_const - R_best ≤ 2 * τ`, abstaining incurs at most `2 * τ` while false deployment
incurs at most `w` with probability `≤ δ`, giving total excess regret `≤ 2 * τ + δ * w`;
(ii) when `2 * τ < R_const - R_best`, deploying the best judge incurs `0` excess while
false rejection (probability `p_err ≤ δ`) incurs at most `δ * w`. -/
theorem abstention_oracle_excess_regret_le
    (R_const R_best τ w δ p_err : ℝ)
    (hτ : 0 ≤ τ) (hw : 0 ≤ w) (hδ : 0 ≤ δ) (hp0 : 0 ≤ p_err) (hpδ : p_err ≤ δ)
    (hgap_bound : |R_const - R_best| ≤ w) :
    (R_const - R_best ≤ 2 * τ →
      (1 - p_err) * (R_const - min R_const R_best) + p_err * w ≤ 2 * τ + δ * w) ∧
    (2 * τ < R_const - R_best →
      (1 - p_err) * (R_best - min R_const R_best) + p_err * (R_const - min R_const R_best) ≤ δ * w) := by
  constructor
  · intro hle
    have hmin_diff : R_const - min R_const R_best ≤ 2 * τ := by
      by_cases hcb : R_const ≤ R_best
      · rw [min_eq_left hcb]; linarith
      · rw [min_eq_right (le_of_not_ge hcb)]; exact hle
    have hmin_nn : 0 ≤ R_const - min R_const R_best := sub_nonneg.mpr (min_le_left _ _)
    have h1 : (1 - p_err) * (R_const - min R_const R_best) ≤ R_const - min R_const R_best := by
      nlinarith
    have h2 : p_err * w ≤ δ * w := mul_le_mul_of_nonneg_right hpδ hw
    linarith
  · intro hgt
    have hcb : R_best ≤ R_const := by linarith
    rw [min_eq_right hcb, sub_self, mul_zero, zero_add]
    have hdiff_le : R_const - R_best ≤ w := (abs_le.mp hgap_bound).2
    calc
      p_err * (R_const - R_best) ≤ δ * (R_const - R_best) :=
        mul_le_mul_of_nonneg_right hpδ (by linarith)
      _ ≤ δ * w := mul_le_mul_of_nonneg_left hdiff_le hδ

/-- Theorem 5: Exact algebraic comparison between full-`n` union-bounded margin
`τ_n(J, δ) = w * sqrt(log(J / δ) / (2 * n))` and split-sample holdout acceptance
`τ_{α n}(1, δ) = w * sqrt(log(1 / δ) / (2 * α * n))`: the full-`n` margin is
strictly tighter iff `α < log(1 / δ) / log(J / δ)`. -/
theorem sample_split_vs_margin_width_ratio
    (J : ℕ) (hJ : 1 ≤ J) (n w δ α : ℝ)
    (hn : 0 < n) (hw : 0 < w) (hδ0 : 0 < δ) (hδ1 : δ < 1) (hα0 : 0 < α) :
    w * Real.sqrt (Real.log ((J : ℝ) / δ) / (2 * n)) <
      w * Real.sqrt (Real.log (1 / δ) / (2 * α * n)) ↔
    α < Real.log (1 / δ) / Real.log ((J : ℝ) / δ) := by
  have hJge1 : (1 : ℝ) ≤ (J : ℝ) := by exact_mod_cast hJ
  have h1d_gt1 : 1 < 1 / δ := (one_lt_div hδ0).mpr hδ1
  have hlog1_pos : 0 < Real.log (1 / δ) := Real.log_pos h1d_gt1
  have hJd_gt1 : 1 < (J : ℝ) / δ := (one_lt_div hδ0).mpr (lt_of_lt_of_le hδ1 hJge1)
  have hlogJ_pos : 0 < Real.log ((J : ℝ) / δ) := Real.log_pos hJd_gt1
  have harg1_nn : 0 ≤ Real.log ((J : ℝ) / δ) / (2 * n) := div_nonneg (le_of_lt hlogJ_pos) (by linarith)
  have harg2_nn : 0 ≤ Real.log (1 / δ) / (2 * α * n) := div_nonneg (le_of_lt hlog1_pos) (by positivity)
  rw [mul_lt_mul_iff_right₀ hw, Real.sqrt_lt_sqrt_iff harg1_nn]
  rw [div_lt_div_iff₀ (by linarith : (0 : ℝ) < 2 * n) (by positivity : (0 : ℝ) < 2 * α * n)]
  rw [lt_div_iff₀ hlogJ_pos]
  constructor
  · intro h
    have : 2 * n * (α * Real.log ((J : ℝ) / δ)) < 2 * n * Real.log (1 / δ) := by linarith
    exact lt_of_mul_lt_mul_left this (by linarith)
  · intro h
    have : 2 * n * (α * Real.log ((J : ℝ) / δ)) < 2 * n * Real.log (1 / δ) :=
      mul_lt_mul_of_pos_left h (by linarith)
    linarith

/-- Theorem 6: Effective cluster-count Hoeffding threshold: for `G` independent
cluster averages with mean gap `Δ > 0` and cluster-average range width `w_G > 0`,
`G ≥ w_G^2 * log(1 / δ) / (2 * Δ^2)` guarantees `exp(-2 * G * Δ^2 / w_G^2) ≤ δ`. -/
theorem cluster_average_hoeffding_effective_g
    (G Δ wG δ : ℝ) (hΔ : 0 < Δ) (hw : 0 < wG) (hδ0 : 0 < δ)
    (hG : wG ^ 2 * Real.log (1 / δ) / (2 * Δ ^ 2) ≤ G) :
    Real.exp (-2 * G * Δ ^ 2 / wG ^ 2) ≤ δ := by
  have hmul : wG ^ 2 * Real.log (1 / δ) ≤ 2 * G * Δ ^ 2 := by
    have h2 : 0 < 2 * Δ ^ 2 := by positivity
    have := mul_le_mul_of_nonneg_right hG (le_of_lt h2)
    have hsimp : wG ^ 2 * Real.log (1 / δ) / (2 * Δ ^ 2) * (2 * Δ ^ 2) = wG ^ 2 * Real.log (1 / δ) := by
      field_simp
    linarith
  have hdiv : Real.log (1 / δ) ≤ 2 * G * Δ ^ 2 / wG ^ 2 := by
    rw [le_div_iff₀ (sq_pos_of_pos hw)]
    linarith
  have hneg_eq : -2 * G * Δ ^ 2 / wG ^ 2 = -(2 * G * Δ ^ 2 / wG ^ 2) := by ring
  have hneg : -2 * G * Δ ^ 2 / wG ^ 2 ≤ -Real.log (1 / δ) := by linarith
  calc
    Real.exp (-2 * G * Δ ^ 2 / wG ^ 2) ≤ Real.exp (-Real.log (1 / δ)) :=
      Real.exp_le_exp.mpr hneg
    _ = (1 / δ)⁻¹ := by rw [Real.exp_neg, Real.exp_log (div_pos one_pos hδ0)]
    _ = δ := by field_simp

/-- Theorem 7: Exact counterexample to equating `N = n` across correlated items.
When `n = 100` distinct items share one binary label `Z ~ Bern(3/5)` and two constant
binary judges predict `q₀ = 3/5` vs `q₁ = 2/5`, the expected loss gap is `Δ = 1/25`,
the range width is `w = 2/5`, and the wrong-pick probability `P(Z = 0) = 2/5 = 0.4`
strictly violates the naive `N = 100` Hoeffding bound `exp(-2)`, while the cluster-level
`G = 1` bound `exp(-1/50)` holds strictly. -/
theorem shared_label_n100_counterexample :
    let Δ : ℝ := 1 / 25
    let w : ℝ := 2 / 5
    let p_wrong : ℝ := 2 / 5
    Real.exp (-2 * (100 : ℝ) * Δ ^ 2 / w ^ 2) < p_wrong ∧
    p_wrong < Real.exp (-2 * (1 : ℝ) * Δ ^ 2 / w ^ 2) := by
  dsimp only
  have h1 : (-2 * (100 : ℝ) * (1 / 25 : ℝ) ^ 2 / (2 / 5 : ℝ) ^ 2) = -2 := by norm_num
  have h2 : (-2 * (1 : ℝ) * (1 / 25 : ℝ) ^ 2 / (2 / 5 : ℝ) ^ 2) = -1 / 50 := by norm_num
  rw [h1, h2]
  constructor
  · -- exp(-2) < 2/5 <=> 5/2 < exp(2); since 1 + x ≤ exp(x), 1 + 2 = 3 ≤ exp(2) and 5/2 < 3
    have hexp2 : (3 : ℝ) ≤ Real.exp 2 := by
      have := Real.add_one_le_exp (2 : ℝ)
      linarith
    rw [Real.exp_neg]
    have hexp_pos : 0 < Real.exp 2 := Real.exp_pos 2
    rw [inv_lt_comm₀ hexp_pos (by norm_num : (0 : ℝ) < 2 / 5)]
    linarith
  · -- 2/5 < exp(-1/50); since 1 + (-1/50) ≤ exp(-1/50), 49/50 ≤ exp(-1/50) and 2/5 < 49/50
    have hexp_lb := Real.add_one_le_exp (-1 / 50 : ℝ)
    linarith

end AbstentionGate145
