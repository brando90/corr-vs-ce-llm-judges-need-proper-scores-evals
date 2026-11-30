import CorrCovMse

/-!
# Experiment 69, part 3: the two Lean items left pending by Experiment 68

(a) The correlation argmax set is exactly the positive affine copies of `m = E[Y | x]`.
(b) On a bounded scale `[0, B]` the covariance maximizer is the threshold step
    `B · 1{m(x) > E m}` (unique on positive-mass items with `m(x) ≠ E m`).
(c) Laws with the same conditional means have the same joint covariance with every
    forecast, so their correlations are proportional (ratio `σ_Y₂ / σ_Y₁`) across forecasts.
Finite laws, real numbers.
-/

open Finset BigOperators

namespace CorrArgmax

open CorrCovMse

variable {χ ι : Type*} [Fintype χ] [Fintype ι]

/-- Variance of `f - c·m` in terms of the variances and covariance (no normalization needed). -/
theorem wvar_sub_smul (px f m : χ → ℝ) (c : ℝ) :
    ∑ x, px x * ((f x - wmean px f) - c * (m x - wmean px m)) ^ 2
      = wvar px f - 2 * c * wcov px f m + c ^ 2 * wvar px m := by
  unfold wvar wcov
  rw [Finset.mul_sum, Finset.mul_sum, ← Finset.sum_sub_distrib, ← Finset.sum_add_distrib]
  exact Finset.sum_congr rfl (fun x _ => by ring)

/-- Equality case of weighted Cauchy–Schwarz: `Cov(f,m)^2 = Var f · Var m` with `Var m > 0`
and strictly positive weights forces `f = c·m + b` with `c = Cov(f,m)/Var m`. -/
theorem affine_of_cs_eq (px f m : χ → ℝ) (hpx : ∀ x, 0 < px x) (hm : 0 < wvar px m)
    (heq : wcov px f m ^ 2 = wvar px f * wvar px m) :
    ∀ x, f x = (wcov px f m / wvar px m) * m x
      + (wmean px f - (wcov px f m / wvar px m) * wmean px m) := by
  set c := wcov px f m / wvar px m with hc
  have h0 : ∑ x, px x * ((f x - wmean px f) - c * (m x - wmean px m)) ^ 2 = 0 := by
    rw [wvar_sub_smul]
    have hm0 : wvar px m ≠ 0 := ne_of_gt hm
    rw [hc]; field_simp
    nlinarith [heq]
  have := eq_of_wsum_sq_eq_zero px (fun x => (f x - wmean px f) - c * (m x - wmean px m))
    (fun _ => 0) hpx (by simpa using h0)
  intro x
  have hx := congrFun this x
  linarith

/-- (a) Correlation argmax set, exact. If `f` attains the maximal correlation
`Corr(m(X), Y) = sd(m)/σ_Y` (written, via `cov_tower`, as `Cov_px(f, m) / (sd f · σ_Y)`),
then `f = a·m + b` with `a > 0`. Together with `pcorr_affine` / `corr_le_corr_cmean`
(Experiment 68) the argmax set is exactly `{a·m + b : a > 0}`. -/
theorem corr_argmax_is_pos_affine (px f m : χ → ℝ) (hpx : ∀ x, 0 < px x)
    (σY : ℝ) (hσ : 0 < σY) (hf : 0 < wvar px f) (hm : 0 < wvar px m)
    (hmax : wcov px f m / (Real.sqrt (wvar px f) * σY)
      = wcov px m m / (Real.sqrt (wvar px m) * σY)) :
    ∃ a b : ℝ, 0 < a ∧ ∀ x, f x = a * m x + b := by
  have hmm : wcov px m m = wvar px m := by
    unfold wcov wvar; exact Finset.sum_congr rfl (fun i _ => by ring)
  have hsf := Real.sqrt_pos.2 hf
  have hsm := Real.sqrt_pos.2 hm
  have hsq_m : Real.sqrt (wvar px m) * Real.sqrt (wvar px m) = wvar px m :=
    Real.mul_self_sqrt hm.le
  have hsq_f : Real.sqrt (wvar px f) * Real.sqrt (wvar px f) = wvar px f :=
    Real.mul_self_sqrt hf.le
  rw [hmm] at hmax
  have hcov : wcov px f m = Real.sqrt (wvar px f) * Real.sqrt (wvar px m) := by
    rw [div_eq_div_iff (by positivity) (by positivity)] at hmax
    have h1 : (wcov px f m * Real.sqrt (wvar px m)) * σY
        = (Real.sqrt (wvar px f) * Real.sqrt (wvar px m) * Real.sqrt (wvar px m)) * σY := by
      calc (wcov px f m * Real.sqrt (wvar px m)) * σY
          = wcov px f m * (Real.sqrt (wvar px m) * σY) := by ring
        _ = wvar px m * (Real.sqrt (wvar px f) * σY) := hmax
        _ = (Real.sqrt (wvar px m) * Real.sqrt (wvar px m)) * (Real.sqrt (wvar px f) * σY) := by
            rw [hsq_m]
        _ = _ := by ring
    have h2 := mul_right_cancel₀ (ne_of_gt hσ) h1
    have h3 : wcov px f m * Real.sqrt (wvar px m)
        = (Real.sqrt (wvar px f) * Real.sqrt (wvar px m)) * Real.sqrt (wvar px m) := by
      rw [h2]
    exact mul_right_cancel₀ (ne_of_gt hsm) h3
  have heq : wcov px f m ^ 2 = wvar px f * wvar px m := by
    rw [hcov]; nlinarith [hsq_f, hsq_m]
  have hpos : 0 < wcov px f m := by rw [hcov]; positivity
  refine ⟨wcov px f m / wvar px m, wmean px f - (wcov px f m / wvar px m) * wmean px m,
    div_pos hpos hm, affine_of_cs_eq px f m hpx hm heq⟩

/-- (a), converse: every positive affine copy `a·m + b` attains the maximal correlation. -/
theorem pos_affine_attains_corr_max (px m : χ → ℝ) (hpx : ∑ x, px x = 1) (σY : ℝ)
    (a b : ℝ) (ha : 0 < a) :
    wcov px (fun x => a * m x + b) m / (Real.sqrt (wvar px (fun x => a * m x + b)) * σY)
      = wcov px m m / (Real.sqrt (wvar px m) * σY) := by
  have hE : wmean px (fun x => a * m x + b) = a * wmean px m + b := by
    unfold wmean
    rw [Finset.sum_congr rfl (fun x _ => by ring : ∀ x ∈ (univ : Finset χ),
      px x * (a * m x + b) = a * (px x * m x) + b * px x), Finset.sum_add_distrib,
      ← Finset.mul_sum, ← Finset.mul_sum, hpx, mul_one]
  have hV : wvar px (fun x => a * m x + b) = a ^ 2 * wvar px m := by
    unfold wvar; rw [hE, Finset.mul_sum]
    exact Finset.sum_congr rfl (fun x _ => by ring)
  have hC : wcov px (fun x => a * m x + b) m = a * wcov px m m := by
    unfold wcov; rw [hE, Finset.mul_sum]
    exact Finset.sum_congr rfl (fun x _ => by ring)
  rw [hV, hC, Real.sqrt_mul (sq_nonneg a), Real.sqrt_sq ha.le]
  by_cases h : Real.sqrt (wvar px m) * σY = 0
  · have : a * Real.sqrt (wvar px m) * σY = 0 := by rw [mul_assoc, h, mul_zero]
    rw [this, h]; simp
  · rw [mul_assoc, mul_div_mul_left _ _ (ne_of_gt ha)]

/-! ## (b) Bounded-scale covariance maximizer is a threshold step -/

/-- Centered-moment form of covariance (uses `∑ px = 1`). -/
theorem wcov_eq_sum_f_centered (px f m : χ → ℝ) (hpx : ∑ x, px x = 1) :
    wcov px f m = ∑ x, px x * f x * (m x - wmean px m) := by
  unfold wcov
  have h0 : ∑ x, px x * (m x - wmean px m) = 0 := by
    rw [Finset.sum_congr rfl (fun x _ => mul_sub (px x) (m x) (wmean px m)),
      Finset.sum_sub_distrib, ← Finset.sum_mul, hpx]
    unfold wmean; ring
  have : ∑ x, px x * (f x - wmean px f) * (m x - wmean px m)
      = ∑ x, px x * f x * (m x - wmean px m) - wmean px f * ∑ x, px x * (m x - wmean px m) := by
    rw [Finset.mul_sum, ← Finset.sum_sub_distrib]
    exact Finset.sum_congr rfl (fun x _ => by ring)
  rw [this, h0]; ring

/-- The threshold step `B · 1{m(x) > E m}`. -/
noncomputable def step (px m : χ → ℝ) (B : ℝ) : χ → ℝ :=
  fun x => if wmean px m < m x then B else 0

/-- (b) On forecasts with values in `[0, B]`, the step maximizes `Cov(f, m)`
(and hence `Cov(f(X), Y)` by `cov_tower`). -/
theorem step_maximizes_cov (px f m : χ → ℝ) (hpx0 : ∀ x, 0 ≤ px x) (hpx : ∑ x, px x = 1)
    (B : ℝ) (hf0 : ∀ x, 0 ≤ f x) (hfB : ∀ x, f x ≤ B) :
    wcov px f m ≤ wcov px (step px m B) m := by
  rw [wcov_eq_sum_f_centered px f m hpx, wcov_eq_sum_f_centered px _ m hpx]
  apply Finset.sum_le_sum
  intro x _
  unfold step
  split_ifs with h
  · have : 0 < m x - wmean px m := by linarith
    have := mul_le_mul_of_nonneg_left (hfB x) (hpx0 x)
    nlinarith
  · have : m x - wmean px m ≤ 0 := by linarith
    have := mul_nonneg (hpx0 x) (hf0 x)
    nlinarith

/-- (b) Uniqueness: a `[0,B]`-valued maximizer equals the step at every positive-mass item
with `m(x) ≠ E m`. -/
theorem cov_maximizer_is_step (px f m : χ → ℝ) (hpx0 : ∀ x, 0 ≤ px x) (hpx : ∑ x, px x = 1)
    (B : ℝ) (hf0 : ∀ x, 0 ≤ f x) (hfB : ∀ x, f x ≤ B)
    (hopt : wcov px (step px m B) m ≤ wcov px f m) :
    ∀ x, 0 < px x → m x ≠ wmean px m → f x = step px m B x := by
  rw [wcov_eq_sum_f_centered px f m hpx, wcov_eq_sum_f_centered px _ m hpx] at hopt
  have hle : ∀ x ∈ (univ : Finset χ),
      px x * f x * (m x - wmean px m) ≤ px x * step px m B x * (m x - wmean px m) := by
    intro x _
    unfold step
    split_ifs with h
    · have : 0 < m x - wmean px m := by linarith
      have := mul_le_mul_of_nonneg_left (hfB x) (hpx0 x)
      nlinarith
    · have : m x - wmean px m ≤ 0 := by linarith
      have := mul_nonneg (hpx0 x) (hf0 x)
      nlinarith
  have heq := (Finset.sum_eq_sum_iff_of_le hle).1 (le_antisymm (Finset.sum_le_sum hle) hopt)
  intro x hx hne
  have e := heq x (mem_univ x)
  have hd : m x - wmean px m ≠ 0 := sub_ne_zero.2 hne
  have : px x * (m x - wmean px m) ≠ 0 := mul_ne_zero (ne_of_gt hx) hd
  have e2 : (px x * (m x - wmean px m)) * f x = (px x * (m x - wmean px m)) * step px m B x := by
    linarith [e]
  exact mul_left_cancel₀ this e2

/-- Instance from Experiment 68: four equally likely items with `m = (1,2,3,4)` on `[0,5]`:
the step `(0,0,5,5)` has covariance `5/2`, while `m` itself has `Var m = 5/4`. -/
noncomputable def px4 : Fin 4 → ℝ := fun _ => 1 / 4
def m4 : Fin 4 → ℝ := ![1, 2, 3, 4]

theorem instance_step_beats_mean :
    wcov px4 (step px4 m4 5) m4 = 5 / 2 ∧ wcov px4 m4 m4 = 5 / 4 := by
  have hE : wmean px4 m4 = 5 / 2 := by
    norm_num [wmean, px4, m4, Fin.sum_univ_four]
  constructor
  · simp only [wcov, hE]
    norm_num [step, hE, wmean, px4, m4, Fin.sum_univ_four]
  · simp only [wcov, hE]
    norm_num [px4, m4, Fin.sum_univ_four]

/-! ## (c) Same conditional means ⇒ same joint covariance ⇒ proportional correlations -/

/-- Two conditional laws `q₁, q₂` with the same conditional means have the same joint
covariance `Cov(f(X), Y)` for every forecast `f`. -/
theorem joint_cov_same_cmean (px : χ → ℝ) (hpx : ∑ x, px x = 1) (q₁ q₂ : χ → ι → ℝ)
    (yv : ι → ℝ) (h₁ : ∀ x, ∑ i, q₁ x i = 1) (h₂ : ∀ x, ∑ i, q₂ x i = 1)
    (hm : cmean q₁ yv = cmean q₂ yv) (f : χ → ℝ) :
    ∑ x, ∑ i, px x * q₁ x i * (f x - wmean px f) * (yv i - ∑ x', px x' * cmean q₁ yv x')
      = ∑ x, ∑ i, px x * q₂ x i * (f x - wmean px f) * (yv i - ∑ x', px x' * cmean q₂ yv x') := by
  rw [cov_tower px q₁ yv h₁ hpx f, cov_tower px q₂ yv h₂ hpx f, hm]

/-- (c) Proportional correlations: with joint correlations written as
`Corr_k(f) = Cov_k(f(X), Y) / (sd f · σ_k)`, equal conditional means give
`σ₁ · Corr₁(f) = σ₂ · Corr₂(f)` for every `f`, i.e. `Corr₁ / Corr₂ = σ₂ / σ₁`
does not depend on `f`; in particular both laws have the same correlation argmax set. -/
theorem corr_proportional_same_cmean (px : χ → ℝ) (hpx : ∑ x, px x = 1) (q₁ q₂ : χ → ι → ℝ)
    (yv : ι → ℝ) (h₁ : ∀ x, ∑ i, q₁ x i = 1) (h₂ : ∀ x, ∑ i, q₂ x i = 1)
    (hm : cmean q₁ yv = cmean q₂ yv) (σ₁ σ₂ : ℝ) (hσ₁ : 0 < σ₁) (hσ₂ : 0 < σ₂) (f : χ → ℝ) :
    σ₁ * ((∑ x, ∑ i, px x * q₁ x i * (f x - wmean px f) * (yv i - ∑ x', px x' * cmean q₁ yv x'))
        / (Real.sqrt (wvar px f) * σ₁))
      = σ₂ * ((∑ x, ∑ i, px x * q₂ x i * (f x - wmean px f) * (yv i - ∑ x', px x' * cmean q₂ yv x'))
        / (Real.sqrt (wvar px f) * σ₂)) := by
  rw [joint_cov_same_cmean px hpx q₁ q₂ yv h₁ h₂ hm f]
  by_cases hs : Real.sqrt (wvar px f) = 0
  · simp [hs]
  · field_simp

end CorrArgmax
