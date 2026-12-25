import Mathlib

/-!
# Experiment 95: rigorous finite-N regret bound for raw-proper-score selection (follow-up to Experiment 90)

Experiment 90 left "pairwise regret is about f(0) sigma^2 / (4N)" as numerically checked, Lean pending.
That statement is an asymptotic approximation. Here we prove a rigorous finite-N counterpart that builds on
Experiment 90's Hoeffding wrong-pick bound P(wrong) <= exp(-2 N Delta^2 / w^2):

* mul_exp_neg_sq_le: for a > 0 and x >= 0, x * exp(-a x^2) <= 1 / sqrt(2 e a).
* pairwise_regret_le: if P(wrong) <= exp(-2 N Delta^2 / w^2), the expected regret Delta * P(wrong) is at most
  w / (2 sqrt(e N)), uniformly in the gap Delta.
* integral_mul_exp_neg_sq: the integral over (0, inf) of x exp(-b x^2) is 1 / (2b), the constant behind the
  averaged bound E_f[Delta P(wrong)] <= f_max w^2 / (4N) (that last integration step is a paper proof).
-/

open Real

theorem mul_exp_neg_sq_le (a x : ℝ) (ha : 0 < a) (hx : 0 ≤ x) :
    x * exp (-(a * x ^ 2)) ≤ 1 / sqrt (2 * exp 1 * a) := by
  have hc : 0 < 2 * exp 1 * a := by positivity
  have key : 2 * a * x ^ 2 ≤ exp (2 * a * x ^ 2 - 1) := by
    have := Real.add_one_le_exp (2 * a * x ^ 2 - 1); linarith
  have hsplit : exp (2 * a * x ^ 2 - 1) = exp (2 * a * x ^ 2) / exp 1 := by
    rw [Real.exp_sub]
  have h2 : 2 * exp 1 * a * x ^ 2 ≤ exp (2 * a * x ^ 2) := by
    rw [hsplit, le_div_iff₀ (exp_pos 1)] at key; nlinarith [exp_pos 1]
  have he : (exp (-(a * x ^ 2))) ^ 2 = 1 / exp (2 * a * x ^ 2) := by
    rw [← Real.exp_nat_mul, one_div, ← Real.exp_neg]; congr 1; push_cast; ring
  have hsq : (x * exp (-(a * x ^ 2))) ^ 2 ≤ 1 / (2 * exp 1 * a) := by
    rw [mul_pow, he, mul_one_div, div_le_div_iff₀ (exp_pos _) hc]; nlinarith
  have hlhs : 0 ≤ x * exp (-(a * x ^ 2)) := by positivity
  calc x * exp (-(a * x ^ 2)) = sqrt ((x * exp (-(a * x ^ 2))) ^ 2) := (Real.sqrt_sq hlhs).symm
    _ ≤ sqrt (1 / (2 * exp 1 * a)) := Real.sqrt_le_sqrt hsq
    _ = 1 / sqrt (2 * exp 1 * a) := by rw [Real.sqrt_div' 1 hc.le, Real.sqrt_one]

theorem pairwise_regret_le (N w Δ pw : ℝ) (hN : 0 < N) (hw : 0 < w) (hΔ : 0 ≤ Δ)
    (hp : pw ≤ exp (-(2 * N * Δ ^ 2 / w ^ 2))) :
    Δ * pw ≤ w / (2 * sqrt (exp 1 * N)) := by
  have ha : 0 < 2 * N / w ^ 2 := by positivity
  have h1 := mul_exp_neg_sq_le (2 * N / w ^ 2) Δ ha hΔ
  have hrw : -(2 * N / w ^ 2 * Δ ^ 2) = -(2 * N * Δ ^ 2 / w ^ 2) := by ring
  rw [hrw] at h1
  have hc : 1 / sqrt (2 * exp 1 * (2 * N / w ^ 2)) = w / (2 * sqrt (exp 1 * N)) := by
    have h4 : 2 * exp 1 * (2 * N / w ^ 2) = (2 / w) ^ 2 * (exp 1 * N) := by field_simp
    have hs : 0 < sqrt (exp 1 * N) := Real.sqrt_pos.mpr (by positivity)
    rw [h4, Real.sqrt_mul (by positivity), Real.sqrt_sq (by positivity)]
    field_simp
  calc Δ * pw ≤ Δ * exp (-(2 * N * Δ ^ 2 / w ^ 2)) := mul_le_mul_of_nonneg_left hp hΔ
    _ ≤ 1 / sqrt (2 * exp 1 * (2 * N / w ^ 2)) := h1
    _ = w / (2 * sqrt (exp 1 * N)) := hc


open MeasureTheory Set in
/-- The constant behind the averaged bound: the integral over (0, inf) of x exp(-b x^2) is 1 / (2b). -/
theorem integral_mul_exp_neg_sq (b : ℝ) (hb : 0 < b) :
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

#print axioms mul_exp_neg_sq_le
#print axioms pairwise_regret_le
#print axioms integral_mul_exp_neg_sq
