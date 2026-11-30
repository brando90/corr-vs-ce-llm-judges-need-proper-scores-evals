import CorrCovMse.Basic

/-!
# C3 and C4: standardized squared difference, correlation and covariance

Finite samples / finite laws over a `Fintype ι`. `corr` is the (weighted or empirical)
Pearson correlation of centered vectors.
-/

open Finset BigOperators

namespace CorrCovMse

variable {ι : Type*} [Fintype ι]

/-- Euclidean norm `sqrt (∑ u i ^ 2)`. -/
noncomputable def nrm (u : ι → ℝ) : ℝ := Real.sqrt (∑ i, u i ^ 2)

/-- Cosine of two vectors; equals Pearson correlation when both are centered. -/
noncomputable def cosv (u v : ι → ℝ) : ℝ := (∑ i, u i * v i) / (nrm u * nrm v)

theorem nrm_sq (u : ι → ℝ) : nrm u ^ 2 = ∑ i, u i ^ 2 :=
  Real.sq_sqrt (Finset.sum_nonneg (fun i _ => sq_nonneg (u i)))

/-- C3 (unit-vector form): `∑ (u/‖u‖ - v/‖v‖)^2 = 2 (1 - cos(u,v))`. For centered `u, v`
this is the standardized identity; dividing both z-score vectors by `sqrt n` (population
standard deviation) turns the left side into `(1/n) ∑ (z_x - z_y)^2`. -/
theorem std_sq_diff (u v : ι → ℝ) (hu : 0 < nrm u) (hv : 0 < nrm v) :
    ∑ i, (u i / nrm u - v i / nrm v) ^ 2 = 2 * (1 - cosv u v) := by
  have e : ∀ i, (u i / nrm u - v i / nrm v) ^ 2
      = u i ^ 2 / nrm u ^ 2 + v i ^ 2 / nrm v ^ 2 - 2 * (u i * v i) / (nrm u * nrm v) := by
    intro i; field_simp; ring
  rw [Finset.sum_congr rfl (fun i _ => e i), Finset.sum_sub_distrib, Finset.sum_add_distrib,
    ← Finset.sum_div, ← Finset.sum_div, ← Finset.sum_div, ← Finset.mul_sum, ← nrm_sq,
    ← nrm_sq, cosv]
  field_simp; ring

/-- Population z-score form of C3: with `σ_u = ‖u‖ / sqrt n`, `z = u / σ_u`, the mean squared
difference of z-scores is `2 (1 - r)`. -/
theorem zscore_msd (u v : ι → ℝ) (hu : 0 < nrm u) (hv : 0 < nrm v) (hn : 0 < (Fintype.card ι : ℝ)) :
    (1 / (Fintype.card ι : ℝ)) *
      ∑ i, (u i / (nrm u / Real.sqrt (Fintype.card ι)) - v i / (nrm v / Real.sqrt (Fintype.card ι))) ^ 2
      = 2 * (1 - cosv u v) := by
  have hs : 0 < Real.sqrt (Fintype.card ι : ℝ) := Real.sqrt_pos.2 hn
  have e : ∀ i, (u i / (nrm u / Real.sqrt (Fintype.card ι)) - v i / (nrm v / Real.sqrt (Fintype.card ι))) ^ 2
      = (Fintype.card ι : ℝ) * (u i / nrm u - v i / nrm v) ^ 2 := by
    intro i
    have h1 : u i / (nrm u / Real.sqrt (Fintype.card ι)) - v i / (nrm v / Real.sqrt (Fintype.card ι))
        = Real.sqrt (Fintype.card ι) * (u i / nrm u - v i / nrm v) := by
      field_simp
    rw [h1, mul_pow, Real.sq_sqrt hn.le]
  rw [Finset.sum_congr rfl (fun i _ => e i), ← Finset.mul_sum, std_sq_diff u v hu hv]
  field_simp

/-- C3: zero standardized squared difference iff the vectors are positively proportional:
`cos = 1 → v = a u` with `a = ‖v‖/‖u‖ > 0`. -/
theorem cos_eq_one_imp_pos_multiple (u v : ι → ℝ) (hu : 0 < nrm u) (hv : 0 < nrm v)
    (h : cosv u v = 1) : ∃ a : ℝ, 0 < a ∧ v = fun i => a * u i := by
  have h0 : ∑ i, (1 : ℝ) * (u i / nrm u - v i / nrm v) ^ 2 = 0 := by
    simp only [one_mul]; rw [std_sq_diff u v hu hv, h]; ring
  have := eq_of_wsum_sq_eq_zero (fun _ => (1 : ℝ)) (fun i => u i / nrm u) (fun i => v i / nrm v)
    (fun _ => one_pos) h0
  refine ⟨nrm v / nrm u, div_pos hv hu, funext fun i => ?_⟩
  have hi := congrFun this i
  field_simp at hi ⊢; linarith

theorem nrm_smul (a : ℝ) (ha : 0 < a) (u : ι → ℝ) : nrm (fun i => a * u i) = a * nrm u := by
  unfold nrm
  have : ∑ i, (a * u i) ^ 2 = a ^ 2 * ∑ i, u i ^ 2 := by
    rw [Finset.mul_sum]; exact Finset.sum_congr rfl (fun i _ => by ring)
  rw [this, Real.sqrt_mul (sq_nonneg a), Real.sqrt_sq ha.le]

/-- Converse direction of C3: `v = a u`, `a > 0`, gives `cos = 1`. -/
theorem cos_pos_multiple (u : ι → ℝ) (hu : 0 < nrm u) (a : ℝ) (ha : 0 < a) :
    cosv u (fun i => a * u i) = 1 := by
  unfold cosv
  rw [nrm_smul a ha u]
  have : ∑ i, u i * (a * u i) = a * nrm u ^ 2 := by
    rw [nrm_sq, Finset.mul_sum]; exact Finset.sum_congr rfl (fun i _ => by ring)
  rw [this]; field_simp

/-! ### Empirical (uniform-weight) Pearson correlation with centering -/

/-- Centered vector `x - mean x` (uniform weights). -/
noncomputable def cent (x : ι → ℝ) : ι → ℝ := fun i => x i - (∑ j, x j) / Fintype.card ι

/-- Empirical Pearson correlation. -/
noncomputable def pcorr (x y : ι → ℝ) : ℝ := cosv (cent x) (cent y)

/-- Empirical covariance (population normalization). -/
noncomputable def pcov (x y : ι → ℝ) : ℝ := (∑ i, cent x i * cent y i) / Fintype.card ι

theorem cent_affine [Nonempty ι] (a b : ℝ) (x : ι → ℝ) :
    cent (fun i => a * x i + b) = fun i => a * cent x i := by
  funext i
  unfold cent
  have hn : (Fintype.card ι : ℝ) ≠ 0 := by exact_mod_cast Fintype.card_ne_zero
  rw [Finset.sum_add_distrib, ← Finset.mul_sum, Finset.sum_const, Finset.card_univ, nsmul_eq_mul]
  field_simp; ring

/-- C4: Pearson correlation is invariant under positive affine maps of the forecast,
so its argmax (if any) is closed under `f ↦ a f + b`, `a > 0`: never a single point. -/
theorem pcorr_affine [Nonempty ι] (a b : ℝ) (ha : 0 < a) (x y : ι → ℝ) :
    pcorr (fun i => a * x i + b) y = pcorr x y := by
  unfold pcorr cosv
  rw [cent_affine a b x, nrm_smul a ha]
  have : ∑ i, a * cent x i * cent y i = a * ∑ i, cent x i * cent y i := by
    rw [Finset.mul_sum]; exact Finset.sum_congr rfl (fun i _ => by ring)
  rw [this]
  by_cases h : nrm (cent x) * nrm (cent y) = 0
  · have : a * nrm (cent x) * nrm (cent y) = 0 := by rw [mul_assoc, h, mul_zero]
    rw [this, h]; simp
  · field_simp

/-- C4: `a < 0` flips the sign of correlation (positivity of `a` is needed). -/
theorem pcorr_neg [Nonempty ι] (x y : ι → ℝ) :
    pcorr (fun i => -x i) y = - pcorr x y := by
  unfold pcorr cosv
  have hc : cent (fun i => -x i) = fun i => -cent x i := by
    have := cent_affine (-1) 0 x; simp only [neg_one_mul, add_zero] at this; exact this
  have hn : nrm (fun i => -cent x i) = nrm (cent x) := by unfold nrm; simp
  rw [hc, hn]
  have : ∑ i, -cent x i * cent y i = -∑ i, cent x i * cent y i := by
    rw [← Finset.sum_neg_distrib]; exact Finset.sum_congr rfl (fun i _ => by ring)
  rw [this, neg_div]

/-- C4: covariance scales linearly, `Cov(a x, y) = a Cov(x, y)`. -/
theorem pcov_smul [Nonempty ι] (a : ℝ) (x y : ι → ℝ) :
    pcov (fun i => a * x i) y = a * pcov x y := by
  unfold pcov
  have := cent_affine a 0 x; simp only [add_zero] at this
  rw [this]
  show (∑ i, a * cent x i * cent y i) / _ = _
  rw [mul_div_assoc', Finset.mul_sum]
  congr 1; exact Finset.sum_congr rfl (fun i _ => by ring)

/-- C4: covariance is unbounded above over scalings whenever it is nonzero, so it has no
maximizer over an unbounded (scalable) forecast class. -/
theorem pcov_unbounded [Nonempty ι] (x y : ι → ℝ) (h : pcov x y ≠ 0) (M : ℝ) :
    ∃ a : ℝ, M < pcov (fun i => a * x i) y := by
  refine ⟨(|M| + 1) / pcov x y, ?_⟩
  rw [pcov_smul, div_mul_cancel₀ _ h]
  have := le_abs_self M; linarith

/-! ### C4: the conditional mean maximizes correlation (finite joint law) -/

variable {χ : Type*} [Fintype χ]

/-- Weighted covariance. -/
noncomputable def wcov (w u v : ι → ℝ) : ℝ := ∑ i, w i * (u i - wmean w u) * (v i - wmean w v)

/-- Weighted Cauchy–Schwarz for covariance: `Cov(u,v)^2 ≤ Var u · Var v`. -/
theorem wcov_sq_le (w u v : ι → ℝ) (hw : ∀ i, 0 ≤ w i) :
    wcov w u v ^ 2 ≤ wvar w u * wvar w v := by
  unfold wcov wvar
  have := Finset.sum_mul_sq_le_sq_mul_sq univ
    (fun i => Real.sqrt (w i) * (u i - wmean w u)) (fun i => Real.sqrt (w i) * (v i - wmean w v))
  have hs : ∀ i, Real.sqrt (w i) ^ 2 = w i := fun i => Real.sq_sqrt (hw i)
  have e1 : ∀ i, Real.sqrt (w i) * (u i - wmean w u) * (Real.sqrt (w i) * (v i - wmean w v))
      = w i * (u i - wmean w u) * (v i - wmean w v) := by
    intro i
    calc Real.sqrt (w i) * (u i - wmean w u) * (Real.sqrt (w i) * (v i - wmean w v))
        = Real.sqrt (w i) ^ 2 * (u i - wmean w u) * (v i - wmean w v) := by ring
      _ = w i * (u i - wmean w u) * (v i - wmean w v) := by rw [hs i]
  have e2 : ∀ (z : ι → ℝ) (c : ℝ) i, (Real.sqrt (w i) * (z i - c)) ^ 2 = w i * (z i - c) ^ 2 := by
    intro z c i; rw [mul_pow, hs i]
  simp only [e1, e2] at this
  exact this

/-- Tower property for covariance on a finite joint law: `x ~ px`, `Y | x ~ q x`.
`Cov(f(X), Y) = Cov_px(f, E[Y|X])`. -/
theorem cov_tower (px : χ → ℝ) (q : χ → ι → ℝ) (yv : ι → ℝ) (hq : ∀ x, ∑ i, q x i = 1)
    (hpx : ∑ x, px x = 1) (f : χ → ℝ) :
    ∑ x, ∑ i, px x * q x i * (f x - wmean px f) * (yv i - ∑ x', px x' * cmean q yv x')
      = wcov px f (cmean q yv) := by
  unfold wcov
  have hEm : wmean px (cmean q yv) = ∑ x', px x' * cmean q yv x' := rfl
  rw [hEm]
  refine Finset.sum_congr rfl (fun x _ => ?_)
  set E := ∑ x', px x' * cmean q yv x'
  have : ∑ i, px x * q x i * (f x - wmean px f) * (yv i - E)
      = px x * (f x - wmean px f) * ∑ i, q x i * yv i
        - px x * (f x - wmean px f) * E * ∑ i, q x i := by
    rw [Finset.mul_sum, Finset.mul_sum, ← Finset.sum_sub_distrib]
    exact Finset.sum_congr rfl (fun i _ => by ring)
  rw [this, hq x]
  unfold cmean wmean; ring

/-- C4 (correlation is maximized by the conditional mean). On a finite joint law, writing
`σ_Y > 0` for the standard deviation of `Y` and `Var_px f > 0`,
`Corr(f(X), Y) = Cov_px(f, m) / (sd f · σ_Y) ≤ sd m / σ_Y = Corr(m(X), Y)`.
Stated in terms of the covariance identity above. -/
theorem corr_le_corr_cmean (px : χ → ℝ) (hpx0 : ∀ x, 0 ≤ px x) (f m : χ → ℝ) (σY : ℝ) (hσ : 0 < σY)
    (hf : 0 < wvar px f) (hm : 0 < wvar px m) :
    wcov px f m / (Real.sqrt (wvar px f) * σY)
      ≤ wcov px m m / (Real.sqrt (wvar px m) * σY) := by
  have hmm : wcov px m m = wvar px m := by
    unfold wcov wvar; exact Finset.sum_congr rfl (fun i _ => by ring)
  have hsf := Real.sqrt_pos.2 hf
  have hsm := Real.sqrt_pos.2 hm
  rw [hmm]
  have cs := wcov_sq_le px f m hpx0
  have hle : wcov px f m ≤ Real.sqrt (wvar px f) * Real.sqrt (wvar px m) := by
    rw [← Real.sqrt_mul hf.le]
    exact Real.le_sqrt_of_sq_le cs
  have hr : wvar px m / (Real.sqrt (wvar px m) * σY) = Real.sqrt (wvar px m) / σY := by
    have : wvar px m = Real.sqrt (wvar px m) * Real.sqrt (wvar px m) :=
      (Real.mul_self_sqrt hm.le).symm
    rw [this, Real.sqrt_mul_self (Real.sqrt_nonneg _)]
    field_simp
  rw [hr, div_le_div_iff₀ (mul_pos hsf hσ) hσ]
  nlinarith

/-- Joint mean of `f(X)` when `x ~ px`, `Y | x ~ q x`, equals `E_px f`. -/
theorem joint_mean_fx (px : χ → ℝ) (q : χ → ι → ℝ) (hq : ∀ x, ∑ i, q x i = 1) (f : χ → ℝ) :
    ∑ x, ∑ i, px x * q x i * f x = wmean px f := by
  unfold wmean
  refine Finset.sum_congr rfl (fun x _ => ?_)
  have : ∑ i, px x * q x i * f x = px x * f x * ∑ i, q x i := by
    rw [Finset.mul_sum]; exact Finset.sum_congr rfl (fun i _ => by ring)
  rw [this, hq x, mul_one]

/-- Joint variance of `f(X)` equals `Var_px f`. -/
theorem joint_var_fx (px : χ → ℝ) (q : χ → ι → ℝ) (hq : ∀ x, ∑ i, q x i = 1) (f : χ → ℝ) :
    ∑ x, ∑ i, px x * q x i * (f x - wmean px f) ^ 2 = wvar px f := by
  unfold wvar
  refine Finset.sum_congr rfl (fun x _ => ?_)
  have : ∑ i, px x * q x i * (f x - wmean px f) ^ 2
      = px x * (f x - wmean px f) ^ 2 * ∑ i, q x i := by
    rw [Finset.mul_sum]; exact Finset.sum_congr rfl (fun i _ => by ring)
  rw [this, hq x, mul_one]

/-- C4, assembled: the joint Pearson correlation `Corr(f(X), Y)` (with `σY > 0` the joint
standard deviation of `Y`, any value) is at most `Corr(m(X), Y)` for `m = E[Y | X]`,
whenever `Var f > 0` and `Var m > 0`. Each side is written as
(joint covariance) / (joint sd of the forecast · σY). -/
theorem joint_corr_le_cmean (px : χ → ℝ) (hpx0 : ∀ x, 0 ≤ px x) (hpx : ∑ x, px x = 1)
    (q : χ → ι → ℝ) (yv : ι → ℝ) (hq : ∀ x, ∑ i, q x i = 1) (f : χ → ℝ) (σY : ℝ) (hσ : 0 < σY)
    (hf : 0 < wvar px f) (hm : 0 < wvar px (cmean q yv)) :
    (∑ x, ∑ i, px x * q x i * (f x - wmean px f) * (yv i - ∑ x', px x' * cmean q yv x'))
        / (Real.sqrt (∑ x, ∑ i, px x * q x i * (f x - wmean px f) ^ 2) * σY)
      ≤ (∑ x, ∑ i, px x * q x i * (cmean q yv x - wmean px (cmean q yv))
            * (yv i - ∑ x', px x' * cmean q yv x'))
        / (Real.sqrt (∑ x, ∑ i, px x * q x i * (cmean q yv x - wmean px (cmean q yv)) ^ 2) * σY) := by
  rw [cov_tower px q yv hq hpx f, cov_tower px q yv hq hpx (cmean q yv),
    joint_var_fx px q hq f, joint_var_fx px q hq (cmean q yv)]
  exact corr_le_corr_cmean px hpx0 f (cmean q yv) σY hσ hf hm

end CorrCovMse
