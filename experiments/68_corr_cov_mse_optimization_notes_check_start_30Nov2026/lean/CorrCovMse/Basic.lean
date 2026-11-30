import Mathlib

/-!
# Experiment 68: what optimizing correlation, covariance and squared error identifies

Finite probability spaces only. Weights are real functions on a `Fintype`;
"probability" hypotheses are stated explicitly (nonnegativity, sum to one).
-/

open Finset BigOperators

namespace CorrCovMse

variable {ι χ : Type*} [Fintype ι] [Fintype χ]

/-- Weighted mean `∑ w i * v i`. -/
noncomputable def wmean (w v : ι → ℝ) : ℝ := ∑ i, w i * v i

/-- Weighted variance about the weighted mean. -/
noncomputable def wvar (w v : ι → ℝ) : ℝ := ∑ i, w i * (v i - wmean w v) ^ 2

/-! ## C1: squared-loss (bias-variance) decomposition and unique argmin -/

/-- For a probability vector `w` and any constant forecast `c`:
`E (c - V)^2 = (c - E V)^2 + Var V`. -/
theorem sq_decomp (w v : ι → ℝ) (hw : ∑ i, w i = 1) (c : ℝ) :
    ∑ i, w i * (c - v i) ^ 2 = (c - wmean w v) ^ 2 + wvar w v := by
  unfold wvar
  set m := wmean w v with hm
  have h : ∀ i, w i * (c - v i) ^ 2
      = w i * (v i - m) ^ 2 + ((c - m) ^ 2 * w i + 2 * (c - m) * (m * w i - w i * v i)) := by
    intro i; ring
  rw [Finset.sum_congr rfl (fun i _ => h i), Finset.sum_add_distrib, Finset.sum_add_distrib,
    ← Finset.mul_sum, ← Finset.mul_sum, Finset.sum_sub_distrib, ← Finset.mul_sum, hw]
  have : ∑ i, w i * v i = m := rfl
  rw [this]; ring

/-- Conditional squared-error risk of a point forecast `f : χ → ℝ` when `x ~ px` and
`Y | x ~ q x` on rating values `yv`. -/
noncomputable def risk (px : χ → ℝ) (q : χ → ι → ℝ) (yv : ι → ℝ) (f : χ → ℝ) : ℝ :=
  ∑ x, px x * ∑ i, q x i * (f x - yv i) ^ 2

/-- Conditional mean `E[Y | x]`. -/
noncomputable def cmean (q : χ → ι → ℝ) (yv : ι → ℝ) (x : χ) : ℝ := wmean (q x) yv

/-- C1 decomposition: `E (f(x) - Y)^2 = E (f(x) - E[Y|x])^2 + E Var(Y|x)`. -/
theorem risk_decomp (px : χ → ℝ) (q : χ → ι → ℝ) (yv : ι → ℝ)
    (hq : ∀ x, ∑ i, q x i = 1) (f : χ → ℝ) :
    risk px q yv f = ∑ x, px x * (f x - cmean q yv x) ^ 2 + ∑ x, px x * wvar (q x) yv := by
  unfold risk cmean
  rw [← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl (fun x _ => ?_)
  rw [sq_decomp (q x) yv (hq x) (f x)]; ring

/-- The risk of the conditional mean is the expected conditional variance. -/
theorem risk_cmean (px : χ → ℝ) (q : χ → ι → ℝ) (yv : ι → ℝ) (hq : ∀ x, ∑ i, q x i = 1) :
    risk px q yv (cmean q yv) = ∑ x, px x * wvar (q x) yv := by
  rw [risk_decomp px q yv hq]; simp

/-- C1 unique argmin (a.s.): any `f` whose risk is at most that of `E[Y|x]` agrees with
`E[Y|x]` at every `x` of positive mass. -/
theorem risk_argmin_unique (px : χ → ℝ) (q : χ → ι → ℝ) (yv : ι → ℝ)
    (hq : ∀ x, ∑ i, q x i = 1) (hpx : ∀ x, 0 ≤ px x) (f : χ → ℝ)
    (hle : risk px q yv f ≤ risk px q yv (cmean q yv)) :
    ∀ x, 0 < px x → f x = cmean q yv x := by
  rw [risk_decomp px q yv hq, risk_cmean px q yv hq] at hle
  have hnn : ∀ x ∈ (univ : Finset χ), 0 ≤ px x * (f x - cmean q yv x) ^ 2 :=
    fun x _ => mul_nonneg (hpx x) (sq_nonneg _)
  have hz : ∑ x, px x * (f x - cmean q yv x) ^ 2 = 0 :=
    le_antisymm (by linarith) (Finset.sum_nonneg hnn)
  intro x hx
  have := (Finset.sum_eq_zero_iff_of_nonneg hnn).1 hz x (mem_univ x)
  rcases mul_eq_zero.1 this with h | h
  · exact absurd h (ne_of_gt hx)
  · have := pow_eq_zero_iff (n := 2) (by norm_num) |>.1 h; linarith

/-- The conditional mean is a minimizer of the risk. -/
theorem risk_cmean_le (px : χ → ℝ) (q : χ → ι → ℝ) (yv : ι → ℝ)
    (hq : ∀ x, ∑ i, q x i = 1) (hpx : ∀ x, 0 ≤ px x) (f : χ → ℝ) :
    risk px q yv (cmean q yv) ≤ risk px q yv f := by
  rw [risk_cmean px q yv hq, risk_decomp px q yv hq f]
  have := Finset.sum_nonneg (fun x (_ : x ∈ (univ : Finset χ)) =>
    mul_nonneg (hpx x) (sq_nonneg (f x - cmean q yv x)))
  linarith

theorem wvar_nonneg (w v : ι → ℝ) (hw : ∀ i, 0 ≤ w i) : 0 ≤ wvar w v :=
  Finset.sum_nonneg (fun i _ => mul_nonneg (hw i) (sq_nonneg _))

/-- C1: the minimum risk is strictly positive as soon as some `x` of positive mass has
positive conditional variance (squared error never reaches zero under rater noise). -/
theorem risk_pos (px : χ → ℝ) (q : χ → ι → ℝ) (yv : ι → ℝ)
    (hq : ∀ x, ∑ i, q x i = 1) (hpx : ∀ x, 0 ≤ px x) (hqn : ∀ x i, 0 ≤ q x i)
    (x0 : χ) (hx0 : 0 < px x0) (hv : 0 < wvar (q x0) yv) (f : χ → ℝ) :
    0 < risk px q yv f := by
  have h1 := risk_cmean_le px q yv hq hpx f
  rw [risk_cmean px q yv hq] at h1
  have h2 : px x0 * wvar (q x0) yv ≤ ∑ x, px x * wvar (q x) yv :=
    Finset.single_le_sum (f := fun x => px x * wvar (q x) yv)
      (fun x _ => mul_nonneg (hpx x) (wvar_nonneg _ _ (hqn x))) (mem_univ x0)
  have := mul_pos hx0 hv
  linarith

/-! ## C2: zero mean squared difference means pointwise equality -/

/-- With strictly positive weights, `∑ w (a - b)^2 = 0` forces `a = b` everywhere. -/
theorem eq_of_wsum_sq_eq_zero (w a b : ι → ℝ) (hw : ∀ i, 0 < w i)
    (h : ∑ i, w i * (a i - b i) ^ 2 = 0) : a = b := by
  have hnn : ∀ i ∈ (univ : Finset ι), 0 ≤ w i * (a i - b i) ^ 2 :=
    fun i _ => mul_nonneg (hw i).le (sq_nonneg _)
  funext i
  have := (Finset.sum_eq_zero_iff_of_nonneg hnn).1 h i (mem_univ i)
  rcases mul_eq_zero.1 this with h0 | h0
  · exact absurd h0 (ne_of_gt (hw i))
  · have := pow_eq_zero_iff (n := 2) (by norm_num) |>.1 h0; linarith

/-- Equal first and second moments (implied by equal marginals) give
`E (X - Y)^2 = 2 Var X - 2 Cov(X, Y)`. Here `w` is a joint law on `ι`, and `X`, `Y` are
real functions on `ι`. -/
theorem sq_diff_eq_two_var_sub_two_cov (w X Y : ι → ℝ) (hw : ∑ i, w i = 1)
    (h1 : wmean w X = wmean w Y) (h2 : wmean w (fun i => X i ^ 2) = wmean w (fun i => Y i ^ 2)) :
    ∑ i, w i * (X i - Y i) ^ 2
      = 2 * wvar w X - 2 * ∑ i, w i * (X i - wmean w X) * (Y i - wmean w Y) := by
  have hs : ∀ (Z : ι → ℝ) (m : ℝ), ∑ i, w i * (Z i - m) ^ 2
      = ∑ i, w i * Z i ^ 2 - 2 * m * ∑ i, w i * Z i + m ^ 2 * ∑ i, w i := by
    intro Z m
    rw [Finset.mul_sum, Finset.mul_sum, ← Finset.sum_sub_distrib, ← Finset.sum_add_distrib]
    exact Finset.sum_congr rfl (fun i _ => by ring)
  have e1 : ∑ i, w i * (X i - Y i) ^ 2
      = ∑ i, w i * X i ^ 2 + ∑ i, w i * Y i ^ 2 - 2 * ∑ i, w i * X i * Y i := by
    rw [Finset.mul_sum, ← Finset.sum_add_distrib, ← Finset.sum_sub_distrib]
    exact Finset.sum_congr rfl (fun i _ => by ring)
  have e3 : ∀ a b : ℝ, ∑ i, w i * (X i - a) * (Y i - b)
      = ∑ i, w i * X i * Y i - b * ∑ i, w i * X i - a * ∑ i, w i * Y i
        + a * b * ∑ i, w i := by
    intro a b
    rw [Finset.mul_sum, Finset.mul_sum, Finset.mul_sum, ← Finset.sum_sub_distrib,
      ← Finset.sum_sub_distrib, ← Finset.sum_add_distrib]
    exact Finset.sum_congr rfl (fun i _ => by ring)
  unfold wvar
  rw [e1, hs, e3, hw]
  unfold wmean at h1 h2 ⊢
  rw [h2, h1]; ring

/-- Explicit counterexample (C2): `X`, `Y` independent fair coins on `{0,1}`.
The joint law puts mass `1/4` on each pair, the marginals are equal, `Cov = 0`,
`Var X = 1/4`, and `E (X - Y)^2 = 1/2 = 2 Var X > 0`. -/
noncomputable def coinW : Fin 2 × Fin 2 → ℝ := fun _ => 1 / 4
def coinX : Fin 2 × Fin 2 → ℝ := fun p => (p.1 : ℕ)
def coinY : Fin 2 × Fin 2 → ℝ := fun p => (p.2 : ℕ)

theorem coin_marginals_equal (a : Fin 2) :
    (∑ b : Fin 2, coinW (a, b)) = ∑ b : Fin 2, coinW (b, a) := by
  simp [coinW]

theorem coin_counterexample :
    wmean coinW coinX = 1 / 2 ∧ wmean coinW coinY = 1 / 2 ∧
    wvar coinW coinX = 1 / 4 ∧
    (∑ i, coinW i * (coinX i - wmean coinW coinX) * (coinY i - wmean coinW coinY)) = 0 ∧
    (∑ i, coinW i * (coinX i - coinY i) ^ 2) = 1 / 2 ∧
    (∑ i, coinW i * (coinX i - coinY i) ^ 2) = 2 * wvar coinW coinX ∧
    (∑ i, coinW i * (coinX i - wmean coinW coinX) * (coinY i - wmean coinW coinY))
      ≠ wvar coinW coinX := by
  have hX : wmean coinW coinX = 1 / 2 := by
    simp [wmean, coinW, coinX, Fintype.sum_prod_type, Fin.sum_univ_two]; norm_num
  have hY : wmean coinW coinY = 1 / 2 := by
    simp [wmean, coinW, coinY, Fintype.sum_prod_type, Fin.sum_univ_two]; norm_num
  have hV : wvar coinW coinX = 1 / 4 := by
    simp only [wvar, hX]; simp [coinW, coinX, Fintype.sum_prod_type, Fin.sum_univ_two]; norm_num
  refine ⟨hX, hY, hV, ?_, ?_, ?_, ?_⟩
  · rw [hX, hY]; simp [coinW, coinX, coinY, Fintype.sum_prod_type, Fin.sum_univ_two]; norm_num
  · simp [coinW, coinX, coinY, Fintype.sum_prod_type, Fin.sum_univ_two]; norm_num
  · rw [hV]; simp [coinW, coinX, coinY, Fintype.sum_prod_type, Fin.sum_univ_two]; norm_num
  · rw [hV, hX, hY]; simp [coinW, coinX, coinY, Fintype.sum_prod_type, Fin.sum_univ_two]; norm_num

end CorrCovMse
