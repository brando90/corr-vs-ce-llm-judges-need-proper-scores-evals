import Mathlib

/-!
# Experiment 108: Complete Lean 4 formalization of the averaged finite-N regret bound (closing Exp 95)

Exp 95 proved `mul_exp_neg_sq_le`, `pairwise_regret_le`, and `integral_mul_exp_neg_sq`, leaving the final
density-averaging step `E_f[Δ * P(wrong)] <= f_max * w^2 / (4 * N)` as a paper proof.
Here we formalize the complete averaged finite-N theorem in Lean 4 (Mathlib v4.36.0) with zero `sorry`.
-/

open Real MeasureTheory Set

theorem integral_mul_exp_neg_sq_108 (b : ℝ) (hb : 0 < b) :
    ∫ x in Ioi (0 : ℝ), x * exp (-b * x ^ 2) = 1 / (2 * b) := by
  have h := integral_rpow_mul_exp_neg_mul_rpow (p := 2) (q := 1) (b := b) (by norm_num) (by norm_num) hb
  have hcongr : ∫ x in Ioi (0 : ℝ), x * exp (-b * x ^ 2) =
      ∫ x in Ioi (0 : ℝ), x ^ (1 : ℝ) * exp (-b * x ^ (2 : ℝ)) := by
    refine setIntegral_congr_fun measurableSet_Ioi (fun x _ => ?_)
    rw [Real.rpow_one, Real.rpow_two]
  rw [hcongr, h]
  have e1 : (-(1 + 1) / 2 : ℝ) = -1 := by norm_num
  have e2 : ((1 + 1) / 2 : ℝ) = 1 := by norm_num
  rw [e1, e2, Real.Gamma_one, Real.rpow_neg_one]
  field_simp

theorem integrableOn_mul_exp_neg_sq_108 (b : ℝ) (hb : 0 < b) :
    IntegrableOn (fun x : ℝ => x * exp (-b * x ^ 2)) (Ioi 0) := by
  have h := integrableOn_rpow_mul_exp_neg_mul_rpow (p := 2) (s := 1) (b := b) (by norm_num) (by norm_num) hb
  refine h.congr_fun (fun x _ => ?_) measurableSet_Ioi
  dsimp only
  rw [Real.rpow_one, Real.rpow_two]

/-- Complete finite-N averaged regret bound for raw proper-score selection:
    If the gap density satisfies `0 <= f(x) <= f_max` and wrong-pick probability satisfies the
    Exp 90 Hoeffding bound `pw(x) <= exp(-(2 N x^2 / w^2))` on `(0, ∞)`, then the averaged
    pairwise selection regret is at most `f_max * w^2 / (4 * N)`. -/
theorem averaged_regret_le (N w f_max : ℝ) (f pw : ℝ → ℝ)
    (hN : 0 < N) (hw : 0 < w) (_hfmax : 0 ≤ f_max)
    (hf_nn : ∀ x ∈ Ioi (0 : ℝ), 0 ≤ f x)
    (hf_le : ∀ x ∈ Ioi (0 : ℝ), f x ≤ f_max)
    (hpw_le : ∀ x ∈ Ioi (0 : ℝ), pw x ≤ exp (-(2 * N * x ^ 2 / w ^ 2)))
    (hint : IntegrableOn (fun x => f x * (x * pw x)) (Ioi 0)) :
    ∫ x in Ioi (0 : ℝ), f x * (x * pw x) ≤ f_max * w ^ 2 / (4 * N) := by
  set b : ℝ := 2 * N / w ^ 2
  have hb : 0 < b := by positivity
  have hint_rhs : IntegrableOn (fun x : ℝ => f_max * (x * exp (-b * x ^ 2))) (Ioi 0) :=
    (integrableOn_mul_exp_neg_sq_108 b hb).const_mul f_max
  have hmono : ∫ x in Ioi (0 : ℝ), f x * (x * pw x) ≤
      ∫ x in Ioi (0 : ℝ), f_max * (x * exp (-b * x ^ 2)) := by
    refine setIntegral_mono_on hint hint_rhs measurableSet_Ioi (fun x hx => ?_)
    have hx_pos : 0 < x := hx
    have hfx_nn : 0 ≤ f x := hf_nn x hx
    have hfx_le : f x ≤ f_max := hf_le x hx
    have hpw_x : pw x ≤ exp (-b * x ^ 2) := by
      have h1 := hpw_le x hx
      have heq : -(2 * N * x ^ 2 / w ^ 2) = -b * x ^ 2 := by
        dsimp [b]; ring
      rwa [heq] at h1
    have hstep1 : f x * (x * pw x) ≤ f x * (x * exp (-b * x ^ 2)) :=
      mul_le_mul_of_nonneg_left (mul_le_mul_of_nonneg_left hpw_x hx_pos.le) hfx_nn
    have hstep2 : f x * (x * exp (-b * x ^ 2)) ≤ f_max * (x * exp (-b * x ^ 2)) :=
      mul_le_mul_of_nonneg_right hfx_le (by positivity)
    exact le_trans hstep1 hstep2
  have hcalc : ∫ x in Ioi (0 : ℝ), f_max * (x * exp (-b * x ^ 2)) = f_max * w ^ 2 / (4 * N) := by
    rw [integral_const_mul, integral_mul_exp_neg_sq_108 b hb]
    dsimp [b]
    field_simp
    ring
  linarith

#print axioms integral_mul_exp_neg_sq_108
#print axioms integrableOn_mul_exp_neg_sq_108
#print axioms averaged_regret_le
