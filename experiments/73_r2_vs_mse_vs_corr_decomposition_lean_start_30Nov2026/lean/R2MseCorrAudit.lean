import Init.Grind

/-!
# Experiment 73 Lean 4 Proofs (core Lean 4.36.0, zero Mathlib, standard axioms only)

Toolchain: `leanprover/lean4:v4.36.0`
Build: `elan run leanprover/lean4:v4.36.0 lean experiments/73_r2_vs_mse_vs_corr_decomposition_lean_start_30Nov2026/lean/R2MseCorrAudit.lean`

Finite integer-weight tables (each row is an `Int × Int × Int` triple `(w, x, y)`) proving the
cleared-denominator algebraic relationship between:
- predictive coefficient of determination $R^2(x, y) = 1 - \mathrm{MSE}(x, y) / \mathrm{Var}(y)$,
- unnormalized mean squared error $\mathrm{MSE}(x, y) = \mathbb{E}[(x - y)^2]$, and
- squared Pearson correlation $r(x, y)^2 = \mathrm{Cov}(x, y)^2 / (\mathrm{Var}(x)\,\mathrm{Var}(y))$.

For nonnegative integer weights of positive total mass $W$, divide the main polynomial
identity by $(W^2\,\mathrm{Var}(x))(W^2\,\mathrm{Var}(y))>0$ when both variances are positive.
The field identity below relates the variance/covariance form to signed Pearson correlation
and standard deviations. The ordering lemmas compare probability-averaged losses in a linearly ordered field.
-/

namespace R2MseCorrAudit

def wTotal : List (Int × Int × Int) → Int
  | [] => 0
  | (w, _, _) :: t => w + wTotal t

def wSumX : List (Int × Int × Int) → Int
  | [] => 0
  | (w, x, _) :: t => w * x + wSumX t

def wSumY : List (Int × Int × Int) → Int
  | [] => 0
  | (w, _, y) :: t => w * y + wSumY t

def wSumXX : List (Int × Int × Int) → Int
  | [] => 0
  | (w, x, _) :: t => w * x * x + wSumXX t

def wSumYY : List (Int × Int × Int) → Int
  | [] => 0
  | (w, _, y) :: t => w * y * y + wSumYY t

def wSumXY : List (Int × Int × Int) → Int
  | [] => 0
  | (w, x, y) :: t => w * x * y + wSumXY t

def wSumSqDiff : List (Int × Int × Int) → Int
  | [] => 0
  | (w, x, y) :: t => w * (x - y) * (x - y) + wSumSqDiff t

/-- `W * Σ w_i (x_i - y_i)^2 = W^2 * MSE(X, Y)`. -/
def mseNum (L : List (Int × Int × Int)) : Int :=
  wTotal L * wSumSqDiff L

/-- `Σ w_i x_i - Σ w_i y_i` equals `W * (E[X] - E[Y])`, so `biasNum^2 = W^2 * (E[X]-E[Y])^2`. -/
def biasNum (L : List (Int × Int × Int)) : Int :=
  wSumX L - wSumY L

/-- `W^2 * Var(X)`. -/
def varXNum (L : List (Int × Int × Int)) : Int :=
  wTotal L * wSumXX L - wSumX L * wSumX L

/-- `W^2 * Var(Y)`. -/
def varYNum (L : List (Int × Int × Int)) : Int :=
  wTotal L * wSumYY L - wSumY L * wSumY L

/-- `W^2 * Cov(X, Y)`. -/
def covNum (L : List (Int × Int × Int)) : Int :=
  wTotal L * wSumXY L - wSumX L * wSumY L

private theorem sq_nonneg (a : Int) : 0 ≤ a * a := by
  rcases Int.le_total 0 a with ha | ha
  · exact Int.mul_nonneg ha ha
  · have hna : 0 ≤ -a := Int.neg_nonneg.mpr ha
    have hm : 0 ≤ (-a) * (-a) := Int.mul_nonneg hna hna
    simpa [Int.neg_mul_neg] using hm

private theorem sq_sub_ring (a b : Int) :
    (a - b) * (a - b) = a * a - 2 * a * b + b * b := by
  rw [Int.sub_mul, Int.mul_sub, Int.mul_sub, Int.mul_comm b a]
  have h2 : 2 * a * b = a * b + a * b := by rw [Int.two_mul, Int.add_mul]
  omega

private theorem wSumSqDiff_expand (L : List (Int × Int × Int)) :
    wSumSqDiff L = wSumXX L - 2 * wSumXY L + wSumYY L := by
  induction L with
  | nil => rfl
  | cons p t ih =>
    rcases p with ⟨w, x, y⟩
    have hxy : w * (x - y) * (x - y) = w * (x * x - 2 * x * y + y * y) := by
      rw [Int.mul_assoc, sq_sub_ring]
    have hdist :
        w * (x * x - 2 * x * y + y * y) =
          w * x * x - 2 * (w * x * y) + w * y * y := by
      rw [Int.mul_add, Int.mul_sub, Int.mul_assoc w x x, Int.mul_assoc w y y]
      have hmid : w * (2 * x * y) = 2 * (w * x * y) := by
        calc
          w * (2 * x * y) = w * (2 * (x * y)) := by rw [Int.mul_assoc 2 x y]
          _ = (w * 2) * (x * y) := by rw [← Int.mul_assoc w 2 (x * y)]
          _ = (2 * w) * (x * y) := by rw [Int.mul_comm w 2]
          _ = 2 * (w * (x * y)) := by rw [Int.mul_assoc 2 w (x * y)]
          _ = 2 * (w * x * y) := by rw [← Int.mul_assoc w x y]
      rw [hmid]
    simp only [wSumSqDiff, wSumXX, wSumXY, wSumYY]
    rw [ih, hxy, hdist]
    have h2 : 2 * (w * x * y + wSumXY t) = 2 * (w * x * y) + 2 * wSumXY t := by
      rw [Int.mul_add]
    omega

/-- Exact squared-error expansion: `MSE = (E[X] - E[Y])^2 + Var(X) + Var(Y) - 2*Cov(X, Y)`
    cleared by `W^2`. -/
theorem mse_decomp_exact (L : List (Int × Int × Int)) :
    mseNum L = biasNum L * biasNum L + varXNum L + varYNum L - 2 * covNum L := by
  simp only [mseNum, biasNum, varXNum, varYNum, covNum]
  rw [wSumSqDiff_expand L]
  have h1 :
      wTotal L * (wSumXX L - 2 * wSumXY L + wSumYY L) =
        wTotal L * wSumXX L - 2 * (wTotal L * wSumXY L) + wTotal L * wSumYY L := by
    rw [Int.mul_add, Int.mul_sub]
    have hm : wTotal L * (2 * wSumXY L) = 2 * (wTotal L * wSumXY L) := by
      rw [← Int.mul_assoc, Int.mul_comm (wTotal L) 2, Int.mul_assoc]
    rw [hm]
  have h2 : (wSumX L - wSumY L) * (wSumX L - wSumY L) =
      wSumX L * wSumX L - 2 * wSumX L * wSumY L + wSumY L * wSumY L :=
    sq_sub_ring (wSumX L) (wSumY L)
  have h2b : 2 * wSumX L * wSumY L = 2 * (wSumX L * wSumY L) := by
    rw [Int.mul_assoc]
  rw [h1, h2, h2b]
  omega

/-- Exact identity connecting predictive `R^2 = 1 - MSE / Var(Y)` to `r^2`:
    `VarX * (VarY - MSE) = Cov^2 - VarX * (E[X] - E[Y])^2 - (VarX - Cov)^2` (cleared by `W^4`).
    Dividing by `VarX * VarY > 0` yields:
    `R^2 = r^2 - (E[X] - E[Y])^2 / Var(Y) - (Var(X) - Cov(X, Y))^2 / (Var(X) * Var(Y))`. -/
theorem r2_vs_corr_sq_identity_general (L : List (Int × Int × Int)) :
    varXNum L * (varYNum L - mseNum L) =
      covNum L * covNum L - varXNum L * (biasNum L * biasNum L) -
        (varXNum L - covNum L) * (varXNum L - covNum L) := by
  rw [mse_decomp_exact L]
  have hvm :
      varYNum L - (biasNum L * biasNum L + varXNum L + varYNum L - 2 * covNum L) =
        2 * covNum L - varXNum L - biasNum L * biasNum L := by
    omega
  rw [hvm, Int.mul_sub, Int.mul_sub]
  have hsq :
      (varXNum L - covNum L) * (varXNum L - covNum L) =
        varXNum L * varXNum L - 2 * varXNum L * covNum L + covNum L * covNum L :=
    sq_sub_ring (varXNum L) (covNum L)
  have hm2 : varXNum L * (2 * covNum L) = 2 * varXNum L * covNum L := by
    rw [← Int.mul_assoc, Int.mul_comm (varXNum L) 2]
  rw [hsq, hm2]
  omega

open Lean.Grind in
/-- Put `s = sd(X)`, `t = sd(Y)`, and `r*s*t = Cov(X,Y)`. Then the covariance
    form of both squared terms is exactly the signed-correlation / standard-deviation form.
    This algebraic identity holds in any field when the two divisors are nonzero. -/
theorem sd_penalty_identity {α : Type} [Field α] (s t r : α) (hs : s ≠ 0) (ht : t ≠ 0) :
    r^2 = (r * s * t)^2 / (s^2 * t^2) ∧
    (s / t - r)^2 = (s^2 - r * s * t)^2 / (s^2 * t^2) := by
  have hs_inv := Field.mul_inv_cancel hs
  have ht_inv := Field.mul_inv_cancel ht
  simp only [Field.div_eq_mul_inv, Field.inv_mul, Field.inv_pow]
  constructor <;> grind

/-- Cleared upper bound for positive predictor variance. Reading this as
    `R^2 <= r^2` also requires positive target variance. -/
theorem r2_le_corr_sq_general (L : List (Int × Int × Int))
    (hvx : 0 < varXNum L) :
    varXNum L * (varYNum L - mseNum L) ≤ covNum L * covNum L := by
  rw [r2_vs_corr_sq_identity_general L]
  have h1 : 0 ≤ varXNum L * (biasNum L * biasNum L) :=
    Int.mul_nonneg (Int.le_of_lt hvx) (sq_nonneg (biasNum L))
  have h2 : 0 ≤ (varXNum L - covNum L) * (varXNum L - covNum L) :=
    sq_nonneg (varXNum L - covNum L)
  omega

/-- Exact characterization `R^2 = r^2` iff ordinary least squares (OLS) calibrated
    (`E[X] = E[Y]` and `Cov(X, Y) = Var(X)` i.e. slope = 1). Interpreting the cleared equality as scores requires both variances positive. -/
theorem r2_eq_corr_sq_iff_calibrated_general (L : List (Int × Int × Int))
    (hvx : 0 < varXNum L) :
    varXNum L * (varYNum L - mseNum L) = covNum L * covNum L ↔
      biasNum L = 0 ∧ varXNum L = covNum L := by
  rw [r2_vs_corr_sq_identity_general L]
  have hbias_nonneg : 0 ≤ varXNum L * (biasNum L * biasNum L) :=
    Int.mul_nonneg (Int.le_of_lt hvx) (sq_nonneg (biasNum L))
  have hscale_nonneg : 0 ≤ (varXNum L - covNum L) * (varXNum L - covNum L) :=
    sq_nonneg (varXNum L - covNum L)
  constructor
  · intro heq
    have hzero1 : varXNum L * (biasNum L * biasNum L) = 0 := by omega
    have hzero2 : (varXNum L - covNum L) * (varXNum L - covNum L) = 0 := by omega
    have hbb : biasNum L * biasNum L = 0 := by
      rcases Int.mul_eq_zero.mp hzero1 with h | h
      · omega
      · exact h
    have hb : biasNum L = 0 := Int.mul_eq_zero.mp hbb |>.elim id id
    have hs : varXNum L - covNum L = 0 := Int.mul_eq_zero.mp hzero2 |>.elim id id
    exact ⟨hb, by omega⟩
  · rintro ⟨hb, hs⟩
    rw [hb, hs]
    simp

section OrderedLoss
open Std Lean.Grind
variable {α : Type} [Field α] [LE α] [LT α] [LawfulOrderLT α] [IsLinearOrder α] [OrderedRing α]

/-- For two population MSEs and a common positive target variance, the regression-score
    ordering in any linearly ordered field is exactly the reverse loss ordering. -/
theorem r2_monotone_equivalent_to_mse_lt (m₁ m₂ v : α) (hv : 0 < v) :
    1 - m₂ / v < 1 - m₁ / v ↔ m₁ < m₂ := by
  have h : m₁ / v < m₂ / v ↔ m₁ < m₂ := by
    simp only [Field.div_eq_mul_inv, Field.IsOrdered.lt_mul_inv_iff_mul_lt _ _ hv,
      Semiring.mul_assoc, Field.inv_mul_cancel (Preorder.ne_of_gt hv), Semiring.mul_one]
  exact Iff.trans (by grind) h

/-- The same ordering including ties. Weighted tables may have different total masses
    because the input MSEs and target variance are already probability averages. -/
theorem r2_monotone_equivalent_to_mse_le (m₁ m₂ v : α) (hv : 0 < v) :
    1 - m₂ / v ≤ 1 - m₁ / v ↔ m₁ ≤ m₂ := by
  have h : m₁ / v ≤ m₂ / v ↔ m₁ ≤ m₂ := by
    simp only [Field.div_eq_mul_inv, Field.IsOrdered.le_mul_inv_iff_mul_le _ _ hv,
      Semiring.mul_assoc, Field.inv_mul_cancel (Preorder.ne_of_gt hv), Semiring.mul_one]
  exact Iff.trans (by grind) h

end OrderedLoss

/-! ## Concrete exact witnesses (non-vacuity) -/

/-- Witness A: `Y ∈ {0, 2}` uniform, affine rescaled+shifted forecast `f = 2Y + 5`.
    Here `r^2 = 1` (`covNum^2 = varXNum * varYNum = 64`) yet `MSE = 37` (`mseNum = 148`)
    and `R^2 = -36` (`varYNum - mseNum = -144`, `varYNum = 4`). -/
theorem r2_negative_at_corr_one_affine_witness :
    let L : List (Int × Int × Int) := [(1, 5, 0), (1, 9, 2)]
    0 < varXNum L ∧ 0 < varYNum L ∧ 0 < covNum L ∧
      covNum L * covNum L = varXNum L * varYNum L ∧
      biasNum L * biasNum L = 144 ∧
      mseNum L = 148 ∧ varYNum L = 4 ∧ varYNum L - mseNum L = -144 := by
  decide

/-- Witness B: `Y ∈ {-1, 1}` uniform, pure scale distortion `f = 3Y` (`biasNum = 0`).
    Here `r^2 = 1` (`covNum^2 = varXNum * varYNum = 144`) yet `MSE = 4` (`mseNum = 16`)
    and `R^2 = -3` (`varYNum - mseNum = -12`, `varYNum = 4`). -/
theorem r2_negative_at_corr_one_scale_only_witness :
    let L : List (Int × Int × Int) := [(1, -3, -1), (1, 3, 1)]
    0 < varXNum L ∧ 0 < varYNum L ∧ 0 < covNum L ∧
      covNum L * covNum L = varXNum L * varYNum L ∧
      biasNum L = 0 ∧
      mseNum L = 16 ∧ varYNum L = 4 ∧ varYNum L - mseNum L = -12 := by
  decide

/-- Witness C: `Y ∈ {-1, 1}` uniform, pure shift distortion `f = Y + 2` (`varXNum = covNum`).
    Here `r^2 = 1` (`covNum^2 = varXNum * varYNum = 16`) yet `MSE = 4` (`mseNum = 16`)
    and `R^2 = -3` (`varYNum - mseNum = -12`, `varYNum = 4`). -/
theorem r2_negative_at_corr_one_shift_only_witness :
    let L : List (Int × Int × Int) := [(1, 1, -1), (1, 3, 1)]
    0 < varXNum L ∧ 0 < varYNum L ∧ 0 < covNum L ∧
      covNum L * covNum L = varXNum L * varYNum L ∧
      varXNum L = covNum L ∧
      mseNum L = 16 ∧ varYNum L = 4 ∧ varYNum L - mseNum L = -12 := by
  decide

/-- Witness D: Noisy OLS-calibrated equality `0 < R^2 = r^2 = 1/2 < 1` (`Y = X + eps`).
    `biasNum = 0` and `varXNum = covNum = 16` while `varYNum = 32` and `mseNum = 16`. -/
theorem r2_eq_corr_sq_noisy_calibrated_witness :
    let L : List (Int × Int × Int) := [(1, -1, -2), (1, -1, 0), (1, 1, 0), (1, 1, 2)]
    0 < varXNum L ∧ 0 < varYNum L ∧
      biasNum L = 0 ∧ varXNum L = covNum L ∧
      varYNum L = 32 ∧ mseNum L = 16 ∧
      varXNum L * (varYNum L - mseNum L) = covNum L * covNum L ∧
      covNum L * covNum L < varXNum L * varYNum L := by
  decide

end R2MseCorrAudit

#print axioms R2MseCorrAudit.mse_decomp_exact
#print axioms R2MseCorrAudit.r2_vs_corr_sq_identity_general
#print axioms R2MseCorrAudit.sd_penalty_identity
#print axioms R2MseCorrAudit.r2_le_corr_sq_general
#print axioms R2MseCorrAudit.r2_eq_corr_sq_iff_calibrated_general
#print axioms R2MseCorrAudit.r2_monotone_equivalent_to_mse_le
#print axioms R2MseCorrAudit.r2_monotone_equivalent_to_mse_lt
#print axioms R2MseCorrAudit.r2_negative_at_corr_one_affine_witness
#print axioms R2MseCorrAudit.r2_negative_at_corr_one_scale_only_witness
#print axioms R2MseCorrAudit.r2_negative_at_corr_one_shift_only_witness
#print axioms R2MseCorrAudit.r2_eq_corr_sq_noisy_calibrated_witness
