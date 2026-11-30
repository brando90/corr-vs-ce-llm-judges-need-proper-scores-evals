/-!
# Experiment 70 Lean 4 Proofs (core Lean 4.36.0, standard axioms only)

Toolchain: `leanprover/lean4:v4.36.0` (see `lean-toolchain`).
Build: `elan run leanprover/lean4:v4.36.0 lean experiments/70_corr_cov_mse_zero_distribution_audit_lean_start_30Nov2026/lean/CorrCovMseAudit.lean`

Finite integer-weight models for the population identities and counterexamples in the
three handwritten pages (11-30-2026). Probability interpretations require nonnegative
weights with positive total mass. Integer coordinates allow common-denominator scaling
for rational ratings. A scaled polynomial identity alone does not define a correlation
when either variance is zero. No general statistical convergence rate is formalized.
1. General finite-law MSE=0 identification (`mse_zero_iff_eq_on_support`, `mse_zero_implies_equal_marginals`)
   and exact MSE decomposition (`mse_decomp_general`, `centered_mse_zero_allows_shift_witness`).
2. Standardized MSE identity (`std_mse_eq_two_one_minus_corr_scaled`), refutation of `Corr = 0 => MSE_Z = 0`
   (`corr_zero_gives_std_mse_two_witness`), and `Corr = 1` shift/scale non-identification
   (`corr_one_allows_different_dist_witness`).
3. Resolution of Page 2's `p_X = p_Y => Cov = Var & MSE = 0` paradox (`iid_same_dist_zero_cov_nonzero_mse_witness`,
   `cov_zero_allows_different_dist_witness`).
4. General noisy-judge MSE decomposition & irreducible noise floor at N=infinity (`noisy_item_mse_decomp_general`,
   `noisy_item_mse_ge_cond_var_general`, `noisy_mse_strictly_positive_and_collapses_dist_witness`).
5. Exact finite-K Brier excess = scaled L2^2 (`expBrierDirectNum`, `brier_excess_eq_l2_sq_general`,
   `brier_strictly_proper_general`, `brier_requires_normalized_p_witness`)
   showing optimal proper risk need NOT equal zero (`brier_min_strictly_positive_yet_unique_witness`).
6. Covariance optimization flaws (`cov_shift_invariant_general`, `cov_scale_linear_general`,
   `cov_bounded_bang_bang_beats_truth_witness`, `cov_same_mean_blind_higher_moments_witness`) and the
   positive-affine third- and fourth-moment boundary (`corr_one_implies_affine_centered_general`,
   `corr_one_preserves_skewness_general`, `corr_one_preserves_kurtosis_general`,
   `corr_one_preserves_skew_kurt_witness`).
-/

namespace CorrCovMseAudit

/-! ## Section 1: General weighted-law moments and MSE = 0 identification -/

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

def wEventX (A : Int → Bool) : List (Int × Int × Int) → Int
  | [] => 0
  | (w, x, _) :: t => (if A x then w else 0) + wEventX A t

def wEventY (A : Int → Bool) : List (Int × Int × Int) → Int
  | [] => 0
  | (w, _, y) :: t => (if A y then w else 0) + wEventY A t

def varNumX (L : List (Int × Int × Int)) : Int :=
  wTotal L * wSumXX L - wSumX L * wSumX L

def varNumY (L : List (Int × Int × Int)) : Int :=
  wTotal L * wSumYY L - wSumY L * wSumY L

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

private theorem mul_pos_sq_eq_zero {w d : Int} (hw : 0 < w) (hm : w * d * d = 0) : d = 0 := by
  have hm' : w * (d * d) = 0 := by simpa [Int.mul_assoc] using hm
  rcases Int.mul_eq_zero.mp hm' with hw0 | hd2
  · omega
  · exact Int.mul_eq_zero.mp hd2 |>.elim id id

private theorem wSumSqDiff_nonneg (L : List (Int × Int × Int))
    (hw : ∀ p ∈ L, 0 < p.1) : 0 ≤ wSumSqDiff L := by
  induction L with
  | nil => simp [wSumSqDiff]
  | cons p t ih =>
    have hp : 0 < p.1 := hw p (by simp)
    have hrest : 0 ≤ wSumSqDiff t := ih (fun q hq => hw q (by simp [hq]))
    have hterm : 0 ≤ p.1 * (p.2.1 - p.2.2) * (p.2.1 - p.2.2) := by
      simpa [Int.mul_assoc] using Int.mul_nonneg (Int.le_of_lt hp) (sq_nonneg (p.2.1 - p.2.2))
    simpa [wSumSqDiff] using Int.add_nonneg hterm hrest

theorem mse_zero_iff_eq_on_support (L : List (Int × Int × Int))
    (hw : ∀ p ∈ L, 0 < p.1) :
    wSumSqDiff L = 0 ↔ ∀ p ∈ L, p.2.1 = p.2.2 := by
  induction L with
  | nil => simp [wSumSqDiff]
  | cons p t ih =>
    have hp : 0 < p.1 := hw p (by simp)
    have ht_nonneg : 0 ≤ wSumSqDiff t := wSumSqDiff_nonneg t (fun q hq => hw q (by simp [hq]))
    have hterm : 0 ≤ p.1 * (p.2.1 - p.2.2) * (p.2.1 - p.2.2) := by
      simpa [Int.mul_assoc] using Int.mul_nonneg (Int.le_of_lt hp) (sq_nonneg (p.2.1 - p.2.2))
    have ih' := ih (fun q hq => hw q (by simp [hq]))
    constructor
    · intro hsum q hq
      have hsum' : p.1 * (p.2.1 - p.2.2) * (p.2.1 - p.2.2) + wSumSqDiff t = 0 := hsum
      have hhead0 : p.1 * (p.2.1 - p.2.2) * (p.2.1 - p.2.2) = 0 := by omega
      have htail0 : wSumSqDiff t = 0 := by omega
      have hd : p.2.1 - p.2.2 = 0 := mul_pos_sq_eq_zero hp hhead0
      have heq_p : p.2.1 = p.2.2 := by omega
      rcases List.mem_cons.mp hq with rfl | hqt
      · exact heq_p
      · exact ih'.mp htail0 q hqt
    · intro hall
      have hp_eq : p.2.1 = p.2.2 := hall p (by simp)
      have htail0 : wSumSqDiff t = 0 := ih'.mpr (fun q hq => hall q (by simp [hq]))
      simp [wSumSqDiff, hp_eq, htail0]

private theorem wEventX_eq_wEventY_of_eq (L : List (Int × Int × Int))
    (hall : ∀ p ∈ L, p.2.1 = p.2.2) (A : Int → Bool) :
    wEventX A L = wEventY A L := by
  induction L with
  | nil => rfl
  | cons p t ih =>
    have hp : p.2.1 = p.2.2 := hall p (by simp)
    have hrest : wEventX A t = wEventY A t := ih (fun q hq => hall q (by simp [hq]))
    simp [wEventX, wEventY, hp, hrest]

theorem mse_zero_implies_equal_marginals (L : List (Int × Int × Int))
    (hw : ∀ p ∈ L, 0 < p.1) (h0 : wSumSqDiff L = 0) (A : Int → Bool) :
    wEventX A L = wEventY A L :=
  wEventX_eq_wEventY_of_eq L ((mse_zero_iff_eq_on_support L hw).mp h0) A

/-! ## Section 2: Exact MSE decomposition & standardized MSE = 2(1 - Corr) -/

private theorem wSumSqDiff_expand (L : List (Int × Int × Int)) :
    wSumSqDiff L = wSumXX L - 2 * wSumXY L + wSumYY L := by
  induction L with
  | nil => simp [wSumSqDiff, wSumXX, wSumXY, wSumYY]
  | cons p t ih =>
    rcases p with ⟨w, x, y⟩
    have h1 : w * (x - y) * (x - y) = w * ((x - y) * (x - y)) := Int.mul_assoc w (x - y) (x - y)
    rw [wSumSqDiff, wSumXX, wSumXY, wSumYY, h1, sq_sub_ring]
    simp only [Int.mul_add, Int.mul_sub]
    have hxy : w * (2 * x * y) = 2 * (w * x * y) := by
      calc w * (2 * x * y)
          = w * (2 * (x * y)) := by rw [Int.mul_assoc 2 x y]
        _ = 2 * (w * (x * y)) := Int.mul_left_comm w 2 (x * y)
        _ = 2 * (w * x * y) := by rw [← Int.mul_assoc w x y]
    have hxx : w * (x * x) = w * x * x := (Int.mul_assoc w x x).symm
    have hyy : w * (y * y) = w * y * y := (Int.mul_assoc w y y).symm
    rw [hxy, hxx, hyy, ih]
    omega

theorem mse_decomp_general (L : List (Int × Int × Int)) :
    wTotal L * wSumSqDiff L =
      varNumX L + varNumY L - 2 * covNum L + (wSumX L - wSumY L) * (wSumX L - wSumY L) := by
  rw [wSumSqDiff_expand]
  unfold varNumX varNumY covNum
  rw [sq_sub_ring (wSumX L) (wSumY L)]
  simp only [Int.mul_add, Int.mul_sub]
  have hc1 : wTotal L * (2 * wSumXY L) = 2 * (wTotal L * wSumXY L) :=
    Int.mul_left_comm (wTotal L) 2 (wSumXY L)
  have hc3 : 2 * wSumX L * wSumY L = 2 * (wSumX L * wSumY L) := Int.mul_assoc 2 _ _
  rw [hc1, hc3]
  omega

theorem centered_mse_zero_allows_shift_witness :
    let L : List (Int × Int × Int) := [(1, 10, 0), (1, 12, 2)]
    varNumX L + varNumY L - 2 * covNum L = 0 ∧
    wTotal L * wSumSqDiff L ≠ 0 ∧
    wEventX (fun x => x == 10) L ≠ wEventY (fun y => y == 10) L := by
  decide

/-- Centered coordinates with equal positive variance. Dividing the scaled MSE identity
by the common variance numerator gives twice one minus the correlation. No square root of the
variance is needed in the integer representation. -/
theorem std_mse_eq_two_one_minus_corr_scaled (L : List (Int × Int × Int))
    (hx0 : wSumX L = 0) (hy0 : wSumY L = 0)
    (hequal : varNumX L = varNumY L) (hvar : 0 < varNumX L) :
    0 < varNumY L ∧
    wTotal L * wSumSqDiff L = 2 * (varNumX L - covNum L) ∧
    (wTotal L * wSumSqDiff L = 0 ↔ covNum L = varNumX L) := by
  have identity := mse_decomp_general L
  rw [hx0, hy0, ← hequal] at identity
  omega

theorem corr_zero_gives_std_mse_two_witness :
    let L : List (Int × Int × Int) := [(1, -1, -1), (1, -1, 1), (1, 1, -1), (1, 1, 1)]
    wSumX L = 0 ∧
    wSumY L = 0 ∧
    covNum L = 0 ∧
    varNumX L = wTotal L * wTotal L ∧
    varNumY L = wTotal L * wTotal L ∧
    wSumSqDiff L = 2 * wTotal L := by
  decide

theorem corr_one_allows_different_dist_witness :
    let L : List (Int × Int × Int) := [(1, 5, 0), (1, 7, 1)]
    covNum L * covNum L = varNumX L * varNumY L ∧
    covNum L > 0 ∧
    wEventX (fun x => x == 5) L ≠ wEventY (fun y => y == 5) L := by
  decide

/-! ## Section 3: Resolving Page 2's p_X = p_Y => Cov = Var & MSE = 0 paradox -/

private def wEventPair (A B : Int → Bool) : List (Int × Int × Int) → Int
  | [] => 0
  | (w, x, y) :: t => (if A x && B y then w else 0) + wEventPair A B t

theorem iid_same_dist_zero_cov_nonzero_mse_witness :
    let L : List (Int × Int × Int) := [(1, 0, 0), (1, 0, 2), (1, 2, 0), (1, 2, 2)]
    (∀ A : Int → Bool, wEventX A L = wEventY A L) ∧
    (∀ A B : Int → Bool, wTotal L * wEventPair A B L = wEventX A L * wEventY B L) ∧
    wSumX L = wTotal L ∧ wSumY L = wTotal L ∧ 0 < wTotal L ∧
    covNum L = 0 ∧ varNumX L = wTotal L * wTotal L ∧
    wSumSqDiff L = 2 * wTotal L ∧ wTotal L * wSumSqDiff L = 2 * varNumX L := by
  refine ⟨?_, ?_, by decide, by decide, by decide, by decide, by decide, by decide, by decide⟩
  · intro A
    cases h0 : A 0 <;> cases h2 : A 2 <;> simp [wEventX, wEventY, h0, h2]
  · intro A B
    cases a0 : A 0 <;> cases a2 : A 2 <;> cases b0 : B 0 <;> cases b2 : B 2 <;>
      simp [wEventX, wEventY, wEventPair, wTotal, a0, a2, b0, b2]

theorem cov_zero_allows_different_dist_witness :
    let L : List (Int × Int × Int) := [(1, 0, 10), (1, 0, 20), (1, 1, 10), (1, 1, 20)]
    0 < varNumX L ∧ 0 < varNumY L ∧ covNum L = 0 ∧
    wEventX (fun z => z == 0) L ≠ wEventY (fun z => z == 0) L := by
  decide

/-! ## Section 4: Noisy-ratings MSE floor at N=infinity and mean collapse -/

def wSum1 : List (Int × Int) → Int
  | [] => 0
  | (w, _) :: t => w + wSum1 t

def wSumV1 : List (Int × Int) → Int
  | [] => 0
  | (w, v) :: t => w * v + wSumV1 t

def wSumVV1 : List (Int × Int) → Int
  | [] => 0
  | (w, v) :: t => w * v * v + wSumVV1 t

def varNum1 (L : List (Int × Int)) : Int :=
  wSum1 L * wSumVV1 L - wSumV1 L * wSumV1 L

def rowMse1 (w v : Int) : List (Int × Int) → Int
  | [] => 0
  | (wy, y) :: t => w * wy * (v - y) * (v - y) + rowMse1 w v t

def prodMseSum : List (Int × Int) → List (Int × Int) → Int
  | [], _ => 0
  | (wx, x) :: t, Ly => rowMse1 wx x Ly + prodMseSum t Ly

private theorem rowMse1_eq (wx x : Int) (Ly : List (Int × Int)) :
    rowMse1 wx x Ly = wx * x * x * wSum1 Ly - 2 * (wx * x) * wSumV1 Ly + wx * wSumVV1 Ly := by
  induction Ly with
  | nil => simp [rowMse1, wSum1, wSumV1, wSumVV1]
  | cons py ty ih =>
    rcases py with ⟨wy, y⟩
    have h1 : wx * wy * (x - y) * (x - y) = (wx * wy) * ((x - y) * (x - y)) := Int.mul_assoc _ _ _
    rw [rowMse1, h1, sq_sub_ring x y, ih, wSum1, wSumV1, wSumVV1]
    simp only [Int.mul_add, Int.mul_sub]
    have c1 : wx * wy * (x * x) = wx * x * x * wy := by
      calc wx * wy * (x * x)
          = wx * (wy * (x * x)) := Int.mul_assoc _ _ _
        _ = wx * ((x * x) * wy) := by rw [Int.mul_comm wy (x * x)]
        _ = (wx * (x * x)) * wy := (Int.mul_assoc _ _ _).symm
        _ = wx * x * x * wy := by rw [← Int.mul_assoc wx x x]
    have c2 : wx * wy * (2 * x * y) = 2 * (wx * x) * (wy * y) := by
      calc wx * wy * (2 * x * y)
          = wx * (wy * (2 * (x * y))) := by rw [Int.mul_assoc wx wy _, Int.mul_assoc 2 x y]
        _ = wx * (2 * (wy * (x * y))) := by rw [Int.mul_left_comm wy 2 (x * y)]
        _ = 2 * (wx * (wy * (x * y))) := Int.mul_left_comm wx 2 _
        _ = 2 * (wx * (x * (wy * y))) := by rw [Int.mul_left_comm wy x y]
        _ = 2 * ((wx * x) * (wy * y)) := by rw [← Int.mul_assoc wx x (wy * y)]
        _ = 2 * (wx * x) * (wy * y) := (Int.mul_assoc 2 (wx * x) (wy * y)).symm
    have c3 : wx * wy * (y * y) = wx * (wy * y * y) := by
      rw [Int.mul_assoc wx wy (y * y), ← Int.mul_assoc wy y y]
    rw [c1, c2, c3]
    omega

private theorem prodMseSum_eq (Lx Ly : List (Int × Int)) :
    prodMseSum Lx Ly =
      wSum1 Ly * wSumVV1 Lx + wSum1 Lx * wSumVV1 Ly - 2 * wSumV1 Lx * wSumV1 Ly := by
  induction Lx with
  | nil => simp [prodMseSum, wSum1, wSumV1, wSumVV1]
  | cons px tx ih =>
    rcases px with ⟨wx, x⟩
    rw [prodMseSum, rowMse1_eq, ih, wSum1, wSumV1, wSumVV1]
    simp only [Int.add_mul, Int.mul_add]
    have c1 : wx * x * x * wSum1 Ly = wSum1 Ly * (wx * x * x) := Int.mul_comm _ _
    have c2 : 2 * wSumV1 tx * wSumV1 Ly = 2 * (wSumV1 tx * wSumV1 Ly) := Int.mul_assoc _ _ _
    have c3 : 2 * (wx * x) * wSumV1 Ly = 2 * (wx * x * wSumV1 Ly) := Int.mul_assoc _ _ _
    rw [c1, c2, c3]
    omega

private theorem rowMse1_nonneg (wx x : Int) (hwx : 0 ≤ wx) (Ly : List (Int × Int))
    (hy : ∀ p ∈ Ly, 0 ≤ p.1) : 0 ≤ rowMse1 wx x Ly := by
  induction Ly with
  | nil => simp [rowMse1]
  | cons py ty ih =>
    rcases py with ⟨wy, y⟩
    have hwy : 0 ≤ wy := hy (wy, y) (by simp)
    have hm1 : 0 ≤ wx * wy := Int.mul_nonneg hwx hwy
    have hm2 : 0 ≤ wx * wy * (x - y) * (x - y) := by
      simpa [Int.mul_assoc] using Int.mul_nonneg hm1 (sq_nonneg (x - y))
    exact Int.add_nonneg hm2 (ih (fun q hq => hy q (by simp [hq])))

private theorem prodMseSum_nonneg (Lx Ly : List (Int × Int))
    (hx : ∀ p ∈ Lx, 0 ≤ p.1) (hy : ∀ p ∈ Ly, 0 ≤ p.1) :
    0 ≤ prodMseSum Lx Ly := by
  induction Lx with
  | nil => simp [prodMseSum]
  | cons px tx ih =>
    rcases px with ⟨wx, x⟩
    have hwx : 0 ≤ wx := hx (wx, x) (by simp)
    exact Int.add_nonneg (rowMse1_nonneg wx x hwx Ly hy) (ih (fun q hq => hx q (by simp [hq])))

theorem varNum1_nonneg (L : List (Int × Int)) (hpos : ∀ p ∈ L, 0 ≤ p.1) :
    0 ≤ varNum1 L := by
  have hnn : 0 ≤ prodMseSum L L := prodMseSum_nonneg L L hpos hpos
  rw [prodMseSum_eq] at hnn
  have h2v : 2 * varNum1 L = prodMseSum L L := by
    rw [prodMseSum_eq, varNum1, Int.mul_sub, Int.two_mul, Int.two_mul]
    have hm : 2 * (wSumV1 L * wSumV1 L) = 2 * wSumV1 L * wSumV1 L := (Int.mul_assoc _ _ _).symm
    omega
  rw [prodMseSum_eq] at h2v
  omega

theorem noisy_item_mse_decomp_general (Lx Ly : List (Int × Int)) :
    wSum1 Lx * wSum1 Ly * prodMseSum Lx Ly =
      wSum1 Ly * wSum1 Ly * varNum1 Lx +
      wSum1 Lx * wSum1 Lx * varNum1 Ly +
      (wSum1 Ly * wSumV1 Lx - wSum1 Lx * wSumV1 Ly) *
        (wSum1 Ly * wSumV1 Lx - wSum1 Lx * wSumV1 Ly) := by
  rw [prodMseSum_eq]
  unfold varNum1
  rw [sq_sub_ring (wSum1 Ly * wSumV1 Lx) (wSum1 Lx * wSumV1 Ly)]
  have t1 : wSum1 Lx * wSum1 Ly * (wSum1 Ly * wSumVV1 Lx) =
      wSum1 Ly * wSum1 Ly * (wSum1 Lx * wSumVV1 Lx) := by
    calc wSum1 Lx * wSum1 Ly * (wSum1 Ly * wSumVV1 Lx)
        = wSum1 Lx * (wSum1 Ly * (wSum1 Ly * wSumVV1 Lx)) := Int.mul_assoc _ _ _
      _ = wSum1 Lx * (wSum1 Ly * wSum1 Ly * wSumVV1 Lx) := by rw [← Int.mul_assoc (wSum1 Ly) (wSum1 Ly) _]
      _ = (wSum1 Ly * wSum1 Ly) * (wSum1 Lx * wSumVV1 Lx) := Int.mul_left_comm (wSum1 Lx) (wSum1 Ly * wSum1 Ly) _
  have t2 : wSum1 Lx * wSum1 Ly * (wSum1 Lx * wSumVV1 Ly) =
      wSum1 Lx * wSum1 Lx * (wSum1 Ly * wSumVV1 Ly) := by
    calc wSum1 Lx * wSum1 Ly * (wSum1 Lx * wSumVV1 Ly)
        = wSum1 Lx * (wSum1 Ly * (wSum1 Lx * wSumVV1 Ly)) := Int.mul_assoc _ _ _
      _ = wSum1 Lx * (wSum1 Lx * (wSum1 Ly * wSumVV1 Ly)) := by rw [Int.mul_left_comm (wSum1 Ly) (wSum1 Lx) _]
      _ = wSum1 Lx * wSum1 Lx * (wSum1 Ly * wSumVV1 Ly) := (Int.mul_assoc _ _ _).symm
  have t3 : wSum1 Lx * wSum1 Ly * (2 * wSumV1 Lx * wSumV1 Ly) =
      2 * (wSum1 Ly * wSumV1 Lx) * (wSum1 Lx * wSumV1 Ly) := by
    calc wSum1 Lx * wSum1 Ly * (2 * wSumV1 Lx * wSumV1 Ly)
        = wSum1 Lx * wSum1 Ly * (2 * (wSumV1 Lx * wSumV1 Ly)) := by rw [Int.mul_assoc 2 _ _]
      _ = 2 * (wSum1 Lx * wSum1 Ly * (wSumV1 Lx * wSumV1 Ly)) := Int.mul_left_comm _ 2 _
      _ = 2 * (wSum1 Lx * (wSum1 Ly * (wSumV1 Lx * wSumV1 Ly))) := by rw [Int.mul_assoc (wSum1 Lx)]
      _ = 2 * (wSum1 Lx * ((wSum1 Ly * wSumV1 Lx) * wSumV1 Ly)) := by rw [← Int.mul_assoc (wSum1 Ly)]
      _ = 2 * ((wSum1 Ly * wSumV1 Lx) * (wSum1 Lx * wSumV1 Ly)) := by
          rw [Int.mul_left_comm (wSum1 Lx) (wSum1 Ly * wSumV1 Lx) (wSumV1 Ly)]
      _ = 2 * (wSum1 Ly * wSumV1 Lx) * (wSum1 Lx * wSumV1 Ly) := (Int.mul_assoc 2 _ _).symm
  have hsq1 : wSum1 Ly * wSum1 Ly * (wSumV1 Lx * wSumV1 Lx) =
      (wSum1 Ly * wSumV1 Lx) * (wSum1 Ly * wSumV1 Lx) := by
    calc wSum1 Ly * wSum1 Ly * (wSumV1 Lx * wSumV1 Lx)
        = wSum1 Ly * (wSum1 Ly * (wSumV1 Lx * wSumV1 Lx)) := Int.mul_assoc _ _ _
      _ = wSum1 Ly * (wSumV1 Lx * (wSum1 Ly * wSumV1 Lx)) := by rw [Int.mul_left_comm (wSum1 Ly) (wSumV1 Lx) _]
      _ = (wSum1 Ly * wSumV1 Lx) * (wSum1 Ly * wSumV1 Lx) := (Int.mul_assoc _ _ _).symm
  have hsq2 : wSum1 Lx * wSum1 Lx * (wSumV1 Ly * wSumV1 Ly) =
      (wSum1 Lx * wSumV1 Ly) * (wSum1 Lx * wSumV1 Ly) := by
    calc wSum1 Lx * wSum1 Lx * (wSumV1 Ly * wSumV1 Ly)
        = wSum1 Lx * (wSum1 Lx * (wSumV1 Ly * wSumV1 Ly)) := Int.mul_assoc _ _ _
      _ = wSum1 Lx * (wSumV1 Ly * (wSum1 Lx * wSumV1 Ly)) := by rw [Int.mul_left_comm (wSum1 Lx) (wSumV1 Ly) _]
      _ = (wSum1 Lx * wSumV1 Ly) * (wSum1 Lx * wSumV1 Ly) := (Int.mul_assoc _ _ _).symm
  simp only [Int.mul_add, Int.mul_sub]
  rw [t1, t2, t3, hsq1, hsq2]
  omega

theorem noisy_item_mse_ge_cond_var_general (Lx Ly : List (Int × Int))
    (hx : ∀ p ∈ Lx, 0 ≤ p.1) :
    wSum1 Lx * wSum1 Lx * varNum1 Ly ≤ wSum1 Lx * wSum1 Ly * prodMseSum Lx Ly := by
  rw [noisy_item_mse_decomp_general]
  have ht1 : 0 ≤ wSum1 Ly * wSum1 Ly * varNum1 Lx :=
    Int.mul_nonneg (sq_nonneg (wSum1 Ly)) (varNum1_nonneg Lx hx)
  have ht3 : 0 ≤ (wSum1 Ly * wSumV1 Lx - wSum1 Lx * wSumV1 Ly) *
      (wSum1 Ly * wSumV1 Lx - wSum1 Lx * wSumV1 Ly) := sq_nonneg _
  omega

/-- Compare every predictor support value with the target mean without dividing. -/
private def meanComparison (Y Sy : Int) (Lx : List (Int × Int)) :=
  Lx.map fun (w, x) => (w, Y * x, Sy)

private theorem prodMse_excess (Lx Ly : List (Int × Int)) :
    wSum1 Ly * prodMseSum Lx Ly - wSum1 Lx * varNum1 Ly =
    wSumSqDiff (meanComparison (wSum1 Ly) (wSumV1 Ly) Lx) := by
  induction Lx with
  | nil => simp [prodMseSum, wSum1, meanComparison, wSumSqDiff]
  | cons p t ih =>
    rcases p with ⟨w, x⟩
    simp only [meanComparison, List.map_cons, wSumSqDiff, prodMseSum, rowMse1_eq, wSum1] at *
    unfold varNum1 at *
    grind

/-- For a finite product law with positive predictor weights, squared loss attains the
target variance exactly when every predictor value is the target mean. Interpret the
scaled identity as a risk statement for target and predictor laws of positive total mass. -/
theorem noisy_item_floor_iff_predicts_mean (Lx Ly : List (Int × Int))
    (hx : ∀ p ∈ Lx, 0 < p.1) :
    wSum1 Ly * prodMseSum Lx Ly = wSum1 Lx * varNum1 Ly ↔
    ∀ p ∈ Lx, wSum1 Ly * p.2 = wSumV1 Ly := by
  have hw : ∀ p ∈ meanComparison (wSum1 Ly) (wSumV1 Ly) Lx, 0 < p.1 := by
    intro p hp
    obtain ⟨u, hu, rfl⟩ := List.mem_map.mp hp
    exact hx u hu
  have hz := mse_zero_iff_eq_on_support _ hw
  rw [← prodMse_excess] at hz
  rw [Int.sub_eq_zero] at hz
  constructor
  · intro h p hp
    exact hz.mp h _ (List.mem_map.mpr ⟨p, hp, rfl⟩)
  · intro h
    apply hz.mpr
    intro p hp
    obtain ⟨u, hu, rfl⟩ := List.mem_map.mp hp
    exact h u hu

theorem noisy_mse_strictly_positive_and_collapses_dist_witness :
    let L : List (Int × Int × Int) := [(1, 2, 0), (1, 2, 4), (1, 6, 4), (1, 6, 8)]
    let firstY : List (Int × Int) := [(1, 0), (1, 4)]
    let secondY : List (Int × Int) := [(1, 4), (1, 8)]
    wSum1 firstY * prodMseSum [(1, 2)] firstY = varNum1 firstY ∧
    wSum1 secondY * prodMseSum [(1, 6)] secondY = varNum1 secondY ∧
    wSumSqDiff L = 16 ∧ 0 < wSumSqDiff L ∧
    varNumX L < varNumY L ∧
    wEventX (fun x => x == 2) L ≠ wEventY (fun y => y == 2) L := by
  decide

/-! ## Section 5: Properness does NOT require loss = 0 (finite-K Brier excess = scaled L2^2) -/

def sumList : List Int → Int
  | [] => 0
  | h :: t => h + sumList t

def sumSqList : List Int → Int
  | [] => 0
  | h :: t => h * h + sumSqList t

def dotList : List Int → List Int → Int
  | h1 :: t1, h2 :: t2 => h1 * h2 + dotList t1 t2
  | _, _ => 0

def sumDiffSq : List Int → List Int → Int
  | h1 :: t1, h2 :: t2 => (h1 - h2) * (h1 - h2) + sumDiffSq t1 t2
  | _, _ => 0

def expBrierNum (D : Int) (p q : List Int) : Int :=
  D * sumSqList q - 2 * D * dotList p q + D * D * D

def nthInt : Nat → List Int → Int
  | _, [] => 0
  | 0, h :: _ => h
  | c + 1, _ :: t => nthInt c t

def sqDistBasis (D : Int) : Nat → List Int → Int
  | _, [] => 0
  | 0, h :: t => (h - D) * (h - D) + sumSqList t
  | c + 1, h :: t => h * h + sqDistBasis D c t

def expBrierDirectFrom (D : Int) (q : List Int) : Nat → List Int → Int
  | _, [] => 0
  | c, p_c :: tp => p_c * sqDistBasis D c q + expBrierDirectFrom D q (c + 1) tp

def expBrierDirectNum (D : Int) (p q : List Int) : Int :=
  expBrierDirectFrom D q 0 p

private def dropList : Nat → List Int → List Int
  | 0, l => l
  | _ + 1, [] => []
  | c + 1, _ :: t => dropList c t

private theorem dropList_eq_cons {c : Nat} {q : List Int} (hc : c < q.length) :
    dropList c q = nthInt c q :: dropList (c + 1) q := by
  induction c generalizing q with
  | zero =>
    cases q with
    | nil => simp at hc
    | cons h t => rfl
  | succ c ih =>
    cases q with
    | nil => simp at hc
    | cons h t =>
      have hc' : c < t.length := Nat.succ_lt_succ_iff.mp hc
      exact ih hc'

private theorem sqDistBasis_eq (D : Int) (c : Nat) (q : List Int) (hc : c < q.length) :
    sqDistBasis D c q = sumSqList q - 2 * D * nthInt c q + D * D := by
  induction c generalizing q with
  | zero =>
    cases q with
    | nil => simp at hc
    | cons h t =>
      rw [sqDistBasis, sumSqList, nthInt, sq_sub_ring h D]
      have hcomm : 2 * h * D = 2 * D * h := by
        rw [Int.mul_assoc, Int.mul_comm h D, ← Int.mul_assoc]
      rw [hcomm]
      omega
  | succ c ih =>
    cases q with
    | nil => simp at hc
    | cons h t =>
      have hc' : c < t.length := Nat.succ_lt_succ_iff.mp hc
      rw [sqDistBasis, sumSqList, nthInt, ih t hc']
      omega

private theorem expBrierDirectFrom_eq (D : Int) (q : List Int) (c : Nat) (p : List Int)
    (hlen : c + p.length = q.length) :
    expBrierDirectFrom D q c p =
      sumList p * (sumSqList q + D * D) - 2 * D * dotList p (dropList c q) := by
  induction p generalizing c with
  | nil => simp [expBrierDirectFrom, sumList, dotList]
  | cons hp tp ih =>
    have hc : c < q.length := by simp at hlen; omega
    have htail : (c + 1) + tp.length = q.length := by simp at hlen; omega
    rw [expBrierDirectFrom, sqDistBasis_eq D c q hc, ih (c + 1) htail]
    rw [dropList_eq_cons hc, sumList, dotList]
    simp only [Int.add_mul, Int.mul_add, Int.mul_sub]
    have hterm : hp * (2 * D * nthInt c q) = 2 * D * (hp * nthInt c q) := by
      calc hp * (2 * D * nthInt c q)
          = hp * ((2 * D) * nthInt c q) := rfl
        _ = (2 * D) * (hp * nthInt c q) := Int.mul_left_comm hp (2 * D) (nthInt c q)
    rw [hterm]
    omega

theorem expBrierDirectNum_eq_formula (D : Int) (p q : List Int)
    (hlen : q.length = p.length) :
    expBrierDirectNum D p q = sumList p * (sumSqList q + D * D) - 2 * D * dotList p q := by
  unfold expBrierDirectNum
  have h := expBrierDirectFrom_eq D q 0 p (by simp [hlen])
  simpa [dropList] using h

theorem expBrierDirectNum_eq_expBrierNum (D : Int) (p q : List Int)
    (hlen : q.length = p.length) (hsum : sumList p = D) :
    expBrierDirectNum D p q = expBrierNum D p q := by
  rw [expBrierDirectNum_eq_formula D p q hlen, hsum]
  unfold expBrierNum
  rw [Int.mul_add]
  have hd : D * (D * D) = D * D * D := (Int.mul_assoc D D D).symm
  rw [hd]
  omega

private theorem dotList_self (p : List Int) : dotList p p = sumSqList p := by
  induction p with
  | nil => simp [dotList, sumSqList]
  | cons h t ih => simp [dotList, sumSqList, ih]

private theorem sumDiffSq_expand (q p : List Int) (hlen : q.length = p.length) :
    sumDiffSq q p = sumSqList q - 2 * dotList p q + sumSqList p := by
  induction q generalizing p with
  | nil =>
    cases p with
    | nil => simp [sumDiffSq, sumSqList, dotList]
    | cons _ _ => simp at hlen
  | cons hq tq ih =>
    cases p with
    | nil => simp at hlen
    | cons hp tp =>
      have htail : tq.length = tp.length := Nat.succ.inj hlen
      rw [sumDiffSq, sumSqList, dotList, sumSqList, ih tp htail, sq_sub_ring hq hp]
      have hcomm : 2 * (hp * hq + dotList tp tq) = 2 * hq * hp + 2 * dotList tp tq := by
        rw [Int.mul_add, Int.mul_comm hp hq, Int.mul_assoc 2 hq hp]
      omega

theorem brier_excess_eq_l2_sq_general (D : Int) (p q : List Int)
    (hlen : q.length = p.length) (hsum : sumList p = D) :
    expBrierDirectNum D p q - expBrierDirectNum D p p = D * sumDiffSq q p := by
  rw [expBrierDirectNum_eq_expBrierNum D p q hlen hsum,
      expBrierDirectNum_eq_expBrierNum D p p rfl hsum]
  unfold expBrierNum
  rw [dotList_self, sumDiffSq_expand q p hlen]
  simp only [Int.mul_add, Int.mul_sub]
  have h2d : D * (2 * dotList p q) = 2 * D * dotList p q :=
    (Int.mul_left_comm D 2 (dotList p q)).trans (Int.mul_assoc 2 D (dotList p q)).symm
  have h2p : 2 * D * sumSqList p = D * sumSqList p + D * sumSqList p := by
    rw [Int.two_mul, Int.add_mul]
  rw [h2d, h2p]
  omega

private theorem sumDiffSq_nonneg (q p : List Int) : 0 ≤ sumDiffSq q p := by
  induction q generalizing p with
  | nil => simp [sumDiffSq]
  | cons hq tq ih =>
    cases p with
    | nil => simp [sumDiffSq]
    | cons hp tp => exact Int.add_nonneg (sq_nonneg (hq - hp)) (ih tp)

private theorem sumDiffSq_eq_zero_iff (q p : List Int) (hlen : q.length = p.length) :
    sumDiffSq q p = 0 ↔ q = p := by
  induction q generalizing p with
  | nil =>
    cases p with
    | nil => simp [sumDiffSq]
    | cons _ _ => simp at hlen
  | cons hq tq ih =>
    cases p with
    | nil => simp at hlen
    | cons hp tp =>
      have htail : tq.length = tp.length := Nat.succ.inj hlen
      have ht_nn : 0 ≤ sumDiffSq tq tp := sumDiffSq_nonneg tq tp
      have hh_nn : 0 ≤ (hq - hp) * (hq - hp) := sq_nonneg (hq - hp)
      constructor
      · intro hz
        have hz' : (hq - hp) * (hq - hp) + sumDiffSq tq tp = 0 := hz
        have h1 : (hq - hp) * (hq - hp) = 0 := by omega
        have h2 : sumDiffSq tq tp = 0 := by omega
        have hdiff : hq - hp = 0 := Int.mul_eq_zero.mp h1 |>.elim id id
        have heq_head : hq = hp := by omega
        have heq_tail : tq = tp := (ih tp htail).mp h2
        simp [heq_head, heq_tail]
      · intro heq
        rcases List.cons.inj heq with ⟨rfl, rfl⟩
        have ht0 : sumDiffSq tq tq = 0 := (ih tq rfl).mpr rfl
        simp [sumDiffSq, ht0]

theorem brier_strictly_proper_general (D : Int) (hD : 0 < D) (p q : List Int)
    (hlen : q.length = p.length) (hsum : sumList p = D) :
    expBrierDirectNum D p p ≤ expBrierDirectNum D p q ∧
    (expBrierDirectNum D p q = expBrierDirectNum D p p ↔ q = p) := by
  have hex := brier_excess_eq_l2_sq_general D p q hlen hsum
  have hnn : 0 ≤ sumDiffSq q p := sumDiffSq_nonneg q p
  have hm : 0 ≤ D * sumDiffSq q p := Int.mul_nonneg (Int.le_of_lt hD) hnn
  constructor
  · omega
  · constructor
    · intro heq
      have hzero : D * sumDiffSq q p = 0 := by omega
      rcases Int.mul_eq_zero.mp hzero with hD0 | hdiff0
      · omega
      · exact (sumDiffSq_eq_zero_iff q p hlen).mp hdiff0
    · intro hqp
      cases hqp
      rfl

theorem brier_min_strictly_positive_yet_unique_witness :
    let p : List Int := [1, 2, 1]
    let q : List Int := [0, 4, 0]
    sumList p = 4 ∧
    sumList q = 4 ∧
    0 < expBrierDirectNum 4 p p ∧
    expBrierDirectNum 4 p p < expBrierDirectNum 4 p q ∧
    (∀ r : List Int, r.length = p.length →
      (expBrierDirectNum 4 p r = expBrierDirectNum 4 p p ↔ r = p)) := by
  refine ⟨by decide, by decide, by decide, by decide, ?_⟩
  intro r hr
  exact (brier_strictly_proper_general 4 (by decide) [1, 2, 1] r hr (by decide)).2

/-- Binary labels 0 and 1. For target event probability P/D and scalar forecast Q/D,
twice the risk of squared error equals the unhalved two-coordinate Brier risk. Both
sides are scaled by D³. On the probability simplex D > 0 and 0 ≤ P,Q ≤ D. -/
theorem binary_brier_eq_twice_scalar_probability_mse (D P Q : Int) :
    expBrierDirectNum D [D - P, P] [D - Q, Q] =
      2 * ((D - P) * (Q * Q) + P * ((Q - D) * (Q - D))) := by
  simp [expBrierDirectNum, expBrierDirectFrom, sqDistBasis, sumSqList]
  grind

/-- The empirical law of one possible two-draw Bernoulli sample equals the population
law exactly. Its empirical Brier minimum is positive and unique. A separate noiseless
two-pair sample has zero empirical MSE with positive marginal variance. -/
theorem finite_sample_exact_recovery_witness :
    let sample : List Int := [0, 1]
    let p : List Int := [1, 1]
    let counts : List Int := [Int.ofNat (sample.count 0), Int.ofNat (sample.count 1)]
    let det : List (Int × Int × Int) := [(1, 0, 0), (1, 2, 2)]
    sample.length = 2 ∧ counts = p ∧ 0 < expBrierDirectNum 2 counts p ∧
    (∀ q : List Int, q.length = p.length →
      expBrierDirectNum 2 counts p ≤ expBrierDirectNum 2 counts q ∧
      (expBrierDirectNum 2 counts q = expBrierDirectNum 2 counts p ↔ q = p)) ∧
    wTotal det = 2 ∧ 0 < varNumY det ∧ wSumSqDiff det = 0 := by
  refine ⟨rfl, rfl, by decide, ?_, by decide, by decide, by decide⟩
  intro q hq
  exact brier_strictly_proper_general 2 (by decide) [1, 1] q hq (by decide)

theorem brier_requires_normalized_p_witness :
    let p : List Int := [1, 0]
    let q : List Int := [2, 0]
    sumList p ≠ 2 ∧ expBrierDirectNum 2 p q < expBrierDirectNum 2 p p := by
  decide

/-! ## Section 6: Covariance optimization flaws & noiseless n >= 3 moment boundary -/

def shiftX (b : Int) : List (Int × Int × Int) → List (Int × Int × Int)
  | [] => []
  | (w, x, y) :: t => (w, x + b, y) :: shiftX b t

def scaleX (c : Int) : List (Int × Int × Int) → List (Int × Int × Int)
  | [] => []
  | (w, x, y) :: t => (w, c * x, y) :: scaleX c t

private theorem shiftX_wTotal (b : Int) (L : List (Int × Int × Int)) :
    wTotal (shiftX b L) = wTotal L := by
  induction L with
  | nil => rfl
  | cons p t ih => rcases p with ⟨w, x, y⟩; simp [shiftX, wTotal, ih]

private theorem shiftX_wSumX (b : Int) (L : List (Int × Int × Int)) :
    wSumX (shiftX b L) = wSumX L + b * wTotal L := by
  induction L with
  | nil => simp [shiftX, wSumX, wTotal]
  | cons p t ih =>
    rcases p with ⟨w, x, y⟩
    dsimp only [shiftX, wSumX, wTotal]
    rw [ih, Int.mul_add, Int.mul_add b w _, Int.mul_comm w b]
    omega

private theorem shiftX_wSumY (b : Int) (L : List (Int × Int × Int)) :
    wSumY (shiftX b L) = wSumY L := by
  induction L with
  | nil => rfl
  | cons p t ih => rcases p with ⟨w, x, y⟩; simp [shiftX, wSumY, ih]

private theorem shiftX_wSumXY (b : Int) (L : List (Int × Int × Int)) :
    wSumXY (shiftX b L) = wSumXY L + b * wSumY L := by
  induction L with
  | nil => simp [shiftX, wSumXY, wSumY]
  | cons p t ih =>
    rcases p with ⟨w, x, y⟩
    dsimp only [shiftX, wSumXY, wSumY]
    rw [ih, Int.mul_add, Int.add_mul]
    have hxy : w * b * y = b * (w * y) := by rw [Int.mul_comm w b, Int.mul_assoc]
    rw [Int.mul_add b (w * y) (wSumY t), hxy]
    omega

theorem cov_shift_invariant_general (b : Int) (L : List (Int × Int × Int)) :
    covNum (shiftX b L) = covNum L := by
  unfold covNum
  rw [shiftX_wTotal, shiftX_wSumX, shiftX_wSumY, shiftX_wSumXY]
  rw [Int.mul_add, Int.add_mul]
  have hcomm : wTotal L * (b * wSumY L) = b * wTotal L * wSumY L := by
    rw [← Int.mul_assoc, Int.mul_comm (wTotal L) b]
  omega

private theorem scaleX_wTotal (c : Int) (L : List (Int × Int × Int)) :
    wTotal (scaleX c L) = wTotal L := by
  induction L with
  | nil => rfl
  | cons p t ih => rcases p with ⟨w, x, y⟩; simp [scaleX, wTotal, ih]

private theorem scaleX_wSumX (c : Int) (L : List (Int × Int × Int)) :
    wSumX (scaleX c L) = c * wSumX L := by
  induction L with
  | nil => simp [scaleX, wSumX]
  | cons p t ih =>
    rcases p with ⟨w, x, y⟩
    dsimp only [scaleX, wSumX]
    rw [ih, Int.mul_add c _ _, Int.mul_left_comm w c x]

private theorem scaleX_wSumY (c : Int) (L : List (Int × Int × Int)) :
    wSumY (scaleX c L) = wSumY L := by
  induction L with
  | nil => rfl
  | cons p t ih => rcases p with ⟨w, x, y⟩; simp [scaleX, wSumY, ih]

private theorem scaleX_wSumXY (c : Int) (L : List (Int × Int × Int)) :
    wSumXY (scaleX c L) = c * wSumXY L := by
  induction L with
  | nil => simp [scaleX, wSumXY]
  | cons p t ih =>
    rcases p with ⟨w, x, y⟩
    dsimp only [scaleX, wSumXY]
    rw [ih, Int.mul_add c _ _]
    have hc : w * (c * x) * y = c * (w * x * y) := by
      rw [Int.mul_left_comm w c x, Int.mul_assoc c (w * x) y]
    rw [hc]

theorem cov_scale_linear_general (c : Int) (L : List (Int × Int × Int)) :
    covNum (scaleX c L) = c * covNum L := by
  unfold covNum
  rw [scaleX_wTotal, scaleX_wSumX, scaleX_wSumY, scaleX_wSumXY]
  rw [Int.mul_sub]
  have h1 : wTotal L * (c * wSumXY L) = c * (wTotal L * wSumXY L) := Int.mul_left_comm _ _ _
  have h2 : c * wSumX L * wSumY L = c * (wSumX L * wSumY L) := Int.mul_assoc _ _ _
  rw [h1, h2]

theorem cov_bounded_bang_bang_beats_truth_witness :
    let L_truth : List (Int × Int × Int) := [(1, 1, 1), (1, 3, 3)]
    let L_bang  : List (Int × Int × Int) := [(1, 0, 1), (1, 4, 3)]
    covNum L_bang > covNum L_truth ∧ wSumSqDiff L_bang > wSumSqDiff L_truth ∧
    (∀ a b : Int, 0 ≤ a → a ≤ 4 → 0 ≤ b → b ≤ 4 →
      covNum [(1, a, 1), (1, b, 3)] ≤ covNum L_bang) := by
  refine ⟨by decide, by decide, ?_⟩
  intro a b _ _ _ _
  simp [covNum, wTotal, wSumX, wSumY, wSumXY]
  omega

/-- Interpret histogram position as the ordinal label, and the entry as its weight. -/
private def categoryWeights (counts : List Int) : List (Int × Int) :=
  counts.zipIdx.map fun (w, r) => (w, (r : Int))

/-- For equal denominator D, score D times the forecast mean against D times each
label. Only the target weights determine how frequently those labels occur. -/
private def meanReadoutPairs (truth forecast : List Int) : List (Int × Int × Int) :=
  let m := wSumV1 (categoryWeights forecast)
  (categoryWeights truth).map fun (w, r) => (w, m, sumList forecast * r)

private def centeredHistogramMoment (counts : List Int) (k : Nat) : Int :=
  let m := wSumV1 (categoryWeights counts)
  ((categoryWeights counts).map fun (w, r) => w * (sumList counts * r - m) ^ k).sum

/-- Two equally likely contexts. Changing the first forecast preserves its mean and the
entire paired scalar law, including both nonzero variances. Its first-context variance,
standardized skewness, and standardized kurtosis all change. -/
theorem cov_same_mean_blind_higher_moments_witness :
    let p : List Int := [1, 1, 1, 1]
    let q : List Int := [0, 3, 0, 1]
    let other : List Int := [0, 0, 2, 2]
    let truth := meanReadoutPairs p p ++ meanReadoutPairs other other
    let alternative := meanReadoutPairs p q ++ meanReadoutPairs other other
    let vp := centeredHistogramMoment p 2
    let vq := centeredHistogramMoment q 2
    sumList p = 4 ∧ sumList q = 4 ∧ sumList other = 4 ∧
    wSumV1 (categoryWeights p) = wSumV1 (categoryWeights q) ∧
    truth = alternative ∧ 0 < varNumX truth ∧ 0 < varNumY truth ∧ 0 < covNum truth ∧
    covNum truth = covNum alternative ∧ wSumSqDiff truth = wSumSqDiff alternative ∧
    0 < vp ∧ 0 < vq ∧ vp ≠ vq ∧
    centeredHistogramMoment p 3 = 0 ∧ centeredHistogramMoment q 3 ≠ 0 ∧
    centeredHistogramMoment p 4 * vq ^ 2 ≠ centeredHistogramMoment q 4 * vp ^ 2 ∧
    expBrierDirectNum 4 p p < expBrierDirectNum 4 p q := by
  decide

def wSumCentX2 (W sx : Int) : List (Int × Int × Int) → Int
  | [] => 0
  | (w, x, _) :: t => w * (W * x - sx) * (W * x - sx) + wSumCentX2 W sx t

def wSumCentY2 (W sy : Int) : List (Int × Int × Int) → Int
  | [] => 0
  | (w, _, y) :: t => w * (W * y - sy) * (W * y - sy) + wSumCentY2 W sy t

def wSumCentXY (W sx sy : Int) : List (Int × Int × Int) → Int
  | [] => 0
  | (w, x, y) :: t => w * (W * x - sx) * (W * y - sy) + wSumCentXY W sx sy t

def wSumCentX3 (W sx : Int) : List (Int × Int × Int) → Int
  | [] => 0
  | (w, x, _) :: t => w * (W * x - sx) * (W * x - sx) * (W * x - sx) + wSumCentX3 W sx t

def wSumCentY3 (W sy : Int) : List (Int × Int × Int) → Int
  | [] => 0
  | (w, _, y) :: t => w * (W * y - sy) * (W * y - sy) * (W * y - sy) + wSumCentY3 W sy t

def wSumCentX4 (W sx : Int) : List (Int × Int × Int) → Int
  | [] => 0
  | (w, x, _) :: t =>
    let d := W * x - sx
    w * (d * d * d * d) + wSumCentX4 W sx t

def wSumCentY4 (W sy : Int) : List (Int × Int × Int) → Int
  | [] => 0
  | (w, _, y) :: t =>
    let d := W * y - sy
    w * (d * d * d * d) + wSumCentY4 W sy t

def wSumLinearCombSq (A B W sx sy : Int) : List (Int × Int × Int) → Int
  | [] => 0
  | (w, x, y) :: t =>
    let d := A * (W * x - sx) - B * (W * y - sy)
    w * (d * d) + wSumLinearCombSq A B W sx sy t

private theorem wSumCentX2_expand (W sx : Int) (M : List (Int × Int × Int)) :
    wSumCentX2 W sx M = W * W * wSumXX M - 2 * W * sx * wSumX M + sx * sx * wTotal M := by
  induction M with
  | nil => simp [wSumCentX2, wSumXX, wSumX, wTotal]
  | cons p t ih =>
    rcases p with ⟨w, x, y⟩
    rw [wSumCentX2, wSumXX, wSumX, wTotal, ih]
    have h1 : w * (W * x - sx) * (W * x - sx) = w * ((W * x - sx) * (W * x - sx)) :=
      Int.mul_assoc _ _ _
    rw [h1, sq_sub_ring (W * x) sx]
    have c1 : w * (W * x * (W * x)) = W * W * (w * x * x) := by
      calc w * (W * x * (W * x))
          = w * (W * (x * (W * x))) := by rw [Int.mul_assoc W x (W * x)]
        _ = W * (w * (x * (W * x))) := Int.mul_left_comm w W _
        _ = W * (w * (W * (x * x))) := by rw [Int.mul_left_comm x W x]
        _ = W * (W * (w * (x * x))) := by rw [Int.mul_left_comm w W (x * x)]
        _ = W * W * (w * x * x) := by rw [← Int.mul_assoc W W _, ← Int.mul_assoc w x x]
    have c2 : w * (2 * (W * x) * sx) = 2 * W * sx * (w * x) := by
      have inner : 2 * (W * x) * sx = 2 * W * sx * x := by
        calc 2 * (W * x) * sx
            = (2 * W * x) * sx := by rw [Int.mul_assoc 2 W x]
          _ = (2 * W) * (x * sx) := Int.mul_assoc (2 * W) x sx
          _ = (2 * W) * (sx * x) := by rw [Int.mul_comm x sx]
          _ = 2 * W * sx * x := (Int.mul_assoc (2 * W) sx x).symm
      rw [inner, Int.mul_left_comm w (2 * W * sx) x]
    have c3 : w * (sx * sx) = sx * sx * w := Int.mul_comm _ _
    simp only [Int.mul_add, Int.mul_sub]
    rw [c1, c2, c3]
    omega

private theorem wSumCentY2_expand (W sy : Int) (M : List (Int × Int × Int)) :
    wSumCentY2 W sy M = W * W * wSumYY M - 2 * W * sy * wSumY M + sy * sy * wTotal M := by
  induction M with
  | nil => simp [wSumCentY2, wSumYY, wSumY, wTotal]
  | cons p t ih =>
    rcases p with ⟨w, x, y⟩
    rw [wSumCentY2, wSumYY, wSumY, wTotal, ih]
    have h1 : w * (W * y - sy) * (W * y - sy) = w * ((W * y - sy) * (W * y - sy)) :=
      Int.mul_assoc _ _ _
    rw [h1, sq_sub_ring (W * y) sy]
    have c1 : w * (W * y * (W * y)) = W * W * (w * y * y) := by
      calc w * (W * y * (W * y))
          = w * (W * (y * (W * y))) := by rw [Int.mul_assoc W y (W * y)]
        _ = W * (w * (y * (W * y))) := Int.mul_left_comm w W _
        _ = W * (w * (W * (y * y))) := by rw [Int.mul_left_comm y W y]
        _ = W * (W * (w * (y * y))) := by rw [Int.mul_left_comm w W (y * y)]
        _ = W * W * (w * y * y) := by rw [← Int.mul_assoc W W _, ← Int.mul_assoc w y y]
    have c2 : w * (2 * (W * y) * sy) = 2 * W * sy * (w * y) := by
      have inner : 2 * (W * y) * sy = 2 * W * sy * y := by
        calc 2 * (W * y) * sy
            = (2 * W * y) * sy := by rw [Int.mul_assoc 2 W y]
          _ = (2 * W) * (y * sy) := Int.mul_assoc (2 * W) y sy
          _ = (2 * W) * (sy * y) := by rw [Int.mul_comm y sy]
          _ = 2 * W * sy * y := (Int.mul_assoc (2 * W) sy y).symm
      rw [inner, Int.mul_left_comm w (2 * W * sy) y]
    have c3 : w * (sy * sy) = sy * sy * w := Int.mul_comm _ _
    simp only [Int.mul_add, Int.mul_sub]
    rw [c1, c2, c3]
    omega

private theorem wSumCentXY_expand (W sx sy : Int) (M : List (Int × Int × Int)) :
    wSumCentXY W sx sy M =
      W * W * wSumXY M - W * sx * wSumY M - W * sy * wSumX M + sx * sy * wTotal M := by
  induction M with
  | nil => simp [wSumCentXY, wSumXY, wSumY, wSumX, wTotal]
  | cons p t ih =>
    rcases p with ⟨w, x, y⟩
    rw [wSumCentXY, wSumXY, wSumY, wSumX, wTotal, ih]
    have hxy : (W * x - sx) * (W * y - sy) =
        (W * x) * (W * y) - sx * (W * y) - (W * x) * sy + sx * sy := by
      rw [Int.sub_mul, Int.mul_sub, Int.mul_sub]
      omega
    have h1 : w * (W * x - sx) * (W * y - sy) = w * ((W * x - sx) * (W * y - sy)) :=
      Int.mul_assoc _ _ _
    rw [h1, hxy]
    simp only [Int.mul_add, Int.mul_sub]
    have c1 : w * (W * x * (W * y)) = W * W * (w * x * y) := by
      calc w * (W * x * (W * y))
          = w * (W * (x * (W * y))) := by rw [Int.mul_assoc W x (W * y)]
        _ = W * (w * (x * (W * y))) := Int.mul_left_comm w W _
        _ = W * (w * (W * (x * y))) := by rw [Int.mul_left_comm x W y]
        _ = W * (W * (w * (x * y))) := by rw [Int.mul_left_comm w W (x * y)]
        _ = W * W * (w * x * y) := by rw [← Int.mul_assoc W W _, ← Int.mul_assoc w x y]
    have c2 : w * (sx * (W * y)) = W * sx * (w * y) := by
      calc w * (sx * (W * y))
          = w * (W * sx * y) := by rw [Int.mul_left_comm sx W y, ← Int.mul_assoc W sx y]
        _ = W * sx * (w * y) := Int.mul_left_comm w (W * sx) y
    have c3 : w * (W * x * sy) = W * sy * (w * x) := by
      calc w * (W * x * sy)
          = w * (W * sy * x) := by
            congr 1
            rw [Int.mul_assoc W x sy, Int.mul_comm x sy, ← Int.mul_assoc W sy x]
        _ = W * sy * (w * x) := Int.mul_left_comm w (W * sy) x
    have c4 : w * (sx * sy) = sx * sy * w := Int.mul_comm _ _
    rw [c1, c2, c3, c4]
    omega

private theorem wSumCentX2_at_L (L : List (Int × Int × Int)) :
    wSumCentX2 (wTotal L) (wSumX L) L = wTotal L * varNumX L := by
  rw [wSumCentX2_expand]
  unfold varNumX
  rw [Int.mul_sub]
  have h1 : wTotal L * wTotal L * wSumXX L = wTotal L * (wTotal L * wSumXX L) :=
    Int.mul_assoc _ _ _
  have h2 : 2 * wTotal L * wSumX L * wSumX L =
      wTotal L * (wSumX L * wSumX L) + wTotal L * (wSumX L * wSumX L) := by
    calc 2 * wTotal L * wSumX L * wSumX L
        = (wTotal L + wTotal L) * wSumX L * wSumX L := by rw [Int.two_mul]
      _ = (wTotal L * wSumX L + wTotal L * wSumX L) * wSumX L := by rw [Int.add_mul]
      _ = wTotal L * wSumX L * wSumX L + wTotal L * wSumX L * wSumX L := by rw [Int.add_mul]
      _ = wTotal L * (wSumX L * wSumX L) + wTotal L * (wSumX L * wSumX L) := by rw [Int.mul_assoc]
  have h3 : wSumX L * wSumX L * wTotal L = wTotal L * (wSumX L * wSumX L) := Int.mul_comm _ _
  rw [h1, h2, h3]
  omega

private theorem wSumCentY2_at_L (L : List (Int × Int × Int)) :
    wSumCentY2 (wTotal L) (wSumY L) L = wTotal L * varNumY L := by
  rw [wSumCentY2_expand]
  unfold varNumY
  rw [Int.mul_sub]
  have h1 : wTotal L * wTotal L * wSumYY L = wTotal L * (wTotal L * wSumYY L) :=
    Int.mul_assoc _ _ _
  have h2 : 2 * wTotal L * wSumY L * wSumY L =
      wTotal L * (wSumY L * wSumY L) + wTotal L * (wSumY L * wSumY L) := by
    calc 2 * wTotal L * wSumY L * wSumY L
        = (wTotal L + wTotal L) * wSumY L * wSumY L := by rw [Int.two_mul]
      _ = (wTotal L * wSumY L + wTotal L * wSumY L) * wSumY L := by rw [Int.add_mul]
      _ = wTotal L * wSumY L * wSumY L + wTotal L * wSumY L * wSumY L := by rw [Int.add_mul]
      _ = wTotal L * (wSumY L * wSumY L) + wTotal L * (wSumY L * wSumY L) := by rw [Int.mul_assoc]
  have h3 : wSumY L * wSumY L * wTotal L = wTotal L * (wSumY L * wSumY L) := Int.mul_comm _ _
  rw [h1, h2, h3]
  omega

private theorem wSumCentXY_at_L (L : List (Int × Int × Int)) :
    wSumCentXY (wTotal L) (wSumX L) (wSumY L) L = wTotal L * covNum L := by
  rw [wSumCentXY_expand]
  unfold covNum
  rw [Int.mul_sub]
  have h1 : wTotal L * wTotal L * wSumXY L = wTotal L * (wTotal L * wSumXY L) :=
    Int.mul_assoc _ _ _
  have h2 : wTotal L * wSumX L * wSumY L = wTotal L * (wSumX L * wSumY L) :=
    Int.mul_assoc _ _ _
  have h3 : wTotal L * wSumY L * wSumX L = wTotal L * (wSumX L * wSumY L) := by
    rw [Int.mul_assoc, Int.mul_comm (wSumY L) (wSumX L)]
  have h4 : wSumX L * wSumY L * wTotal L = wTotal L * (wSumX L * wSumY L) :=
    Int.mul_comm _ _
  rw [h1, h2, h3, h4]
  omega

private theorem wSumLinearCombSq_expand (A B W sx sy : Int) (M : List (Int × Int × Int)) :
    wSumLinearCombSq A B W sx sy M =
      A * A * wSumCentX2 W sx M - 2 * A * B * wSumCentXY W sx sy M + B * B * wSumCentY2 W sy M := by
  induction M with
  | nil => simp [wSumLinearCombSq, wSumCentX2, wSumCentXY, wSumCentY2]
  | cons p t ih =>
    rcases p with ⟨w, x, y⟩
    dsimp only [wSumLinearCombSq]
    rw [wSumCentX2, wSumCentXY, wSumCentY2, ih, sq_sub_ring (A * (W * x - sx)) (B * (W * y - sy))]
    have c1 : w * (A * (W * x - sx) * (A * (W * x - sx))) =
        A * A * (w * (W * x - sx) * (W * x - sx)) := by
      calc w * (A * (W * x - sx) * (A * (W * x - sx)))
          = w * (A * A * ((W * x - sx) * (W * x - sx))) := by
            congr 1
            calc A * (W * x - sx) * (A * (W * x - sx))
                = A * ((W * x - sx) * (A * (W * x - sx))) := Int.mul_assoc _ _ _
              _ = A * (A * ((W * x - sx) * (W * x - sx))) := by rw [Int.mul_left_comm (W * x - sx) A _]
              _ = A * A * ((W * x - sx) * (W * x - sx)) := (Int.mul_assoc _ _ _).symm
        _ = A * A * (w * ((W * x - sx) * (W * x - sx))) := Int.mul_left_comm w (A * A) _
        _ = A * A * (w * (W * x - sx) * (W * x - sx)) := by rw [← Int.mul_assoc w _ _]
    have c2 : w * (2 * (A * (W * x - sx)) * (B * (W * y - sy))) =
        2 * A * B * (w * (W * x - sx) * (W * y - sy)) := by
      have inner : 2 * (A * (W * x - sx)) * (B * (W * y - sy)) =
          2 * A * B * ((W * x - sx) * (W * y - sy)) := by
        calc 2 * (A * (W * x - sx)) * (B * (W * y - sy))
            = (2 * A * (W * x - sx)) * (B * (W * y - sy)) := by rw [Int.mul_assoc 2 A _]
          _ = (2 * A) * ((W * x - sx) * (B * (W * y - sy))) := Int.mul_assoc (2 * A) _ _
          _ = (2 * A) * (B * ((W * x - sx) * (W * y - sy))) := by rw [Int.mul_left_comm (W * x - sx) B _]
          _ = 2 * A * B * ((W * x - sx) * (W * y - sy)) := (Int.mul_assoc (2 * A) B _).symm
      rw [inner, Int.mul_left_comm w (2 * A * B) _, ← Int.mul_assoc w (W * x - sx) (W * y - sy)]
    have c3 : w * (B * (W * y - sy) * (B * (W * y - sy))) =
        B * B * (w * (W * y - sy) * (W * y - sy)) := by
      calc w * (B * (W * y - sy) * (B * (W * y - sy)))
          = w * (B * B * ((W * y - sy) * (W * y - sy))) := by
            congr 1
            calc B * (W * y - sy) * (B * (W * y - sy))
                = B * ((W * y - sy) * (B * (W * y - sy))) := Int.mul_assoc _ _ _
              _ = B * (B * ((W * y - sy) * (W * y - sy))) := by rw [Int.mul_left_comm (W * y - sy) B _]
              _ = B * B * ((W * y - sy) * (W * y - sy)) := (Int.mul_assoc _ _ _).symm
        _ = B * B * (w * ((W * y - sy) * (W * y - sy))) := Int.mul_left_comm w (B * B) _
        _ = B * B * (w * (W * y - sy) * (W * y - sy)) := by rw [← Int.mul_assoc w _ _]
    let t1 := A * (W * x - sx) * (A * (W * x - sx))
    let t2 := 2 * (A * (W * x - sx)) * (B * (W * y - sy))
    let t3 := B * (W * y - sy) * (B * (W * y - sy))
    have hdl : w * (t1 - t2 + t3) = w * t1 - w * t2 + w * t3 := by
      rw [Int.mul_add, Int.mul_sub]
    have hdr1 : A * A * (w * (W * x - sx) * (W * x - sx) + wSumCentX2 W sx t) =
        A * A * (w * (W * x - sx) * (W * x - sx)) + A * A * wSumCentX2 W sx t :=
      Int.mul_add _ _ _
    have hdr2 : 2 * A * B * (w * (W * x - sx) * (W * y - sy) + wSumCentXY W sx sy t) =
        2 * A * B * (w * (W * x - sx) * (W * y - sy)) + 2 * A * B * wSumCentXY W sx sy t :=
      Int.mul_add _ _ _
    have hdr3 : B * B * (w * (W * y - sy) * (W * y - sy) + wSumCentY2 W sy t) =
        B * B * (w * (W * y - sy) * (W * y - sy)) + B * B * wSumCentY2 W sy t :=
      Int.mul_add _ _ _
    change w * (t1 - t2 + t3) + _ = _
    rw [hdl, c1, c2, c3, hdr1, hdr2, hdr3]
    omega

private theorem wSumLinearCombSq_eq_zero_iff (A B W sx sy : Int)
    (M : List (Int × Int × Int)) (hw : ∀ p ∈ M, 0 < p.1) :
    wSumLinearCombSq A B W sx sy M = 0 ↔
      ∀ p ∈ M, A * (W * p.2.1 - sx) = B * (W * p.2.2 - sy) := by
  induction M with
  | nil => simp [wSumLinearCombSq]
  | cons p t ih =>
    rcases p with ⟨w, x, y⟩
    have hw_p : 0 < w := hw (w, x, y) (by simp)
    have hrest_nn : 0 ≤ wSumLinearCombSq A B W sx sy t := by
      have aux : ∀ K : List (Int × Int × Int), (∀ r ∈ K, 0 < r.1) →
          0 ≤ wSumLinearCombSq A B W sx sy K := by
        intro K hK
        induction K with
        | nil => simp [wSumLinearCombSq]
        | cons q qt iq =>
          rcases q with ⟨wq, xq, yq⟩
          have hwq : 0 ≤ wq := Int.le_of_lt (hK (wq, xq, yq) (by simp))
          have htq : 0 ≤ wSumLinearCombSq A B W sx sy qt :=
            iq (fun r hr => hK r (List.mem_cons_of_mem _ hr))
          exact Int.add_nonneg (Int.mul_nonneg hwq (sq_nonneg _)) htq
      exact aux t (fun r hr => hw r (List.mem_cons_of_mem _ hr))
    have hhead_nn : 0 ≤ w * ((A * (W * x - sx) - B * (W * y - sy)) *
        (A * (W * x - sx) - B * (W * y - sy))) :=
      Int.mul_nonneg (Int.le_of_lt hw_p) (sq_nonneg _)
    have ih' := ih (fun r hr => hw r (by simp [hr]))
    constructor
    · intro hsum r hr
      have hsum' : w * ((A * (W * x - sx) - B * (W * y - sy)) *
          (A * (W * x - sx) - B * (W * y - sy))) + wSumLinearCombSq A B W sx sy t = 0 := hsum
      have hhead0 : w * ((A * (W * x - sx) - B * (W * y - sy)) *
          (A * (W * x - sx) - B * (W * y - sy))) = 0 := by omega
      have htail0 : wSumLinearCombSq A B W sx sy t = 0 := by omega
      have hhead0' : w * (A * (W * x - sx) - B * (W * y - sy)) *
          (A * (W * x - sx) - B * (W * y - sy)) = 0 := by
        simpa [Int.mul_assoc] using hhead0
      have hd : A * (W * x - sx) - B * (W * y - sy) = 0 := mul_pos_sq_eq_zero hw_p hhead0'
      have heq_p : A * (W * x - sx) = B * (W * y - sy) := by omega
      rcases List.mem_cons.mp hr with rfl | hrt
      · exact heq_p
      · exact ih'.mp htail0 r hrt
    · intro hall
      have hp_eq : A * (W * x - sx) = B * (W * y - sy) := hall (w, x, y) (by simp)
      have htail0 : wSumLinearCombSq A B W sx sy t = 0 :=
        ih'.mpr (fun r hr => hall r (by simp [hr]))
      have hd0 : A * (W * x - sx) - B * (W * y - sy) = 0 := by omega
      simp [wSumLinearCombSq, hd0, htail0]

private theorem cauchy_schwarz_equality_on_support (L : List (Int × Int × Int))
    (hw : ∀ p ∈ L, 0 < p.1)
    (hcorr : covNum L * covNum L = varNumX L * varNumY L) :
    ∀ p ∈ L, varNumY L * (wTotal L * p.2.1 - wSumX L) =
      covNum L * (wTotal L * p.2.2 - wSumY L) := by
  have hcs :
      wSumLinearCombSq (varNumY L) (covNum L) (wTotal L) (wSumX L) (wSumY L) L = 0 := by
    rw [wSumLinearCombSq_expand, wSumCentX2_at_L, wSumCentXY_at_L, wSumCentY2_at_L]
    have h1 : varNumY L * varNumY L * (wTotal L * varNumX L) =
        wTotal L * varNumY L * (varNumX L * varNumY L) := by
      calc varNumY L * varNumY L * (wTotal L * varNumX L)
          = varNumY L * (varNumY L * (wTotal L * varNumX L)) := Int.mul_assoc _ _ _
        _ = varNumY L * (wTotal L * (varNumY L * varNumX L)) := by
            rw [Int.mul_left_comm (varNumY L) (wTotal L) (varNumX L)]
        _ = wTotal L * (varNumY L * (varNumX L * varNumY L)) := by
            rw [Int.mul_left_comm (varNumY L) (wTotal L) _, Int.mul_comm (varNumY L) (varNumX L)]
        _ = wTotal L * varNumY L * (varNumX L * varNumY L) := (Int.mul_assoc _ _ _).symm
    have h2 : 2 * varNumY L * covNum L * (wTotal L * covNum L) =
        2 * (wTotal L * varNumY L * (covNum L * covNum L)) := by
      calc 2 * varNumY L * covNum L * (wTotal L * covNum L)
          = 2 * varNumY L * (covNum L * (wTotal L * covNum L)) := Int.mul_assoc _ _ _
        _ = 2 * varNumY L * (wTotal L * (covNum L * covNum L)) := by
            rw [Int.mul_left_comm (covNum L) (wTotal L) (covNum L)]
        _ = 2 * (varNumY L * (wTotal L * (covNum L * covNum L))) := Int.mul_assoc 2 _ _
        _ = 2 * (wTotal L * varNumY L * (covNum L * covNum L)) := by
            rw [Int.mul_left_comm (varNumY L) (wTotal L) _, ← Int.mul_assoc (wTotal L) _ _]
    have h3 : covNum L * covNum L * (wTotal L * varNumY L) =
        wTotal L * varNumY L * (covNum L * covNum L) := Int.mul_comm _ _
    rw [h1, h2, h3, ← hcorr]
    omega
  exact (wSumLinearCombSq_eq_zero_iff (varNumY L) (covNum L) (wTotal L) (wSumX L) (wSumY L) L hw).mp hcs

/-- The positive-correlation equality case. The positive Y-variance and covariance
give a positive slope covNum / varNumY, and force a positive X-variance. -/
theorem corr_one_implies_affine_centered_general (L : List (Int × Int × Int))
    (hw : ∀ p ∈ L, 0 < p.1) (hvy : 0 < varNumY L) (hcov : 0 < covNum L)
    (hcorr : covNum L * covNum L = varNumX L * varNumY L) :
    0 < varNumX L ∧
    ∀ p ∈ L, varNumY L * (wTotal L * p.2.1 - wSumX L) =
      covNum L * (wTotal L * p.2.2 - wSumY L) := by
  have positiveProduct := Int.mul_pos hcov hcov
  rw [hcorr] at positiveProduct
  constructor
  · exact Int.pos_of_mul_pos_left positiveProduct hvy
  · exact cauchy_schwarz_equality_on_support L hw hcorr

private theorem cube_split (A dx : Int) :
    (A * A * A) * (dx * dx * dx) = (A * dx) * (A * dx) * (A * dx) := by
  have h1 : A * (A * dx) = (A * A) * dx := (Int.mul_assoc A A dx).symm
  calc (A * A * A) * (dx * dx * dx)
      = (A * A * A) * (dx * (dx * dx)) := by rw [Int.mul_assoc dx dx dx]
    _ = ((A * A * A) * dx) * (dx * dx) := (Int.mul_assoc _ dx (dx * dx)).symm
    _ = (A * A * (A * dx)) * (dx * dx) := by rw [Int.mul_assoc (A * A) A dx]
    _ = (A * A * (A * dx) * dx) * dx := (Int.mul_assoc _ dx dx).symm
    _ = (A * (A * (A * dx) * dx)) * dx := by
        congr 1
        rw [Int.mul_assoc A A (A * dx), Int.mul_assoc A (A * (A * dx)) dx]
    _ = (A * (A * dx * (A * dx))) * dx := by
        congr 1; congr 1
        rw [Int.mul_comm (A * (A * dx)) dx, ← Int.mul_assoc dx A (A * dx), Int.mul_comm dx A]
    _ = ((A * dx) * (A * dx) * A) * dx := by
        congr 1
        rw [Int.mul_comm A ((A * dx) * (A * dx))]
    _ = (A * dx) * (A * dx) * (A * dx) := Int.mul_assoc _ A dx

private theorem cube_scale_eq {A B dx dy : Int} (h : A * dx = B * dy) :
    (A * A * A) * (dx * dx * dx) = (B * B * B) * (dy * dy * dy) := by
  rw [cube_split A dx, cube_split B dy, h]

private theorem sq_split (A dx : Int) :
    (A * A) * (dx * dx) = (A * dx) * (A * dx) := by
  calc (A * A) * (dx * dx)
      = (A * A * dx) * dx := (Int.mul_assoc (A * A) dx dx).symm
    _ = (A * (A * dx)) * dx := by rw [Int.mul_assoc A A dx]
    _ = ((A * dx) * A) * dx := by rw [Int.mul_comm A (A * dx)]
    _ = (A * dx) * (A * dx) := Int.mul_assoc (A * dx) A dx

private theorem fourth_split (A dx : Int) :
    (A * A * A * A) * (dx * dx * dx * dx) = ((A * A) * (dx * dx)) * ((A * A) * (dx * dx)) := by
  have h1 : A * A * A * A = (A * A) * (A * A) := Int.mul_assoc (A * A) A A
  have h2 : dx * dx * dx * dx = (dx * dx) * (dx * dx) := Int.mul_assoc (dx * dx) dx dx
  rw [h1, h2]
  exact sq_split (A * A) (dx * dx)

private theorem fourth_scale_eq {A B dx dy : Int} (h : A * dx = B * dy) :
    (A * A * A * A) * (dx * dx * dx * dx) = (B * B * B * B) * (dy * dy * dy * dy) := by
  rw [fourth_split A dx, fourth_split B dy, sq_split A dx, sq_split B dy, h]

private theorem wSumCent3_linear (A B W sx sy : Int) (M : List (Int × Int × Int))
    (heq : ∀ p ∈ M, A * (W * p.2.1 - sx) = B * (W * p.2.2 - sy)) :
    (A * A * A) * wSumCentX3 W sx M = (B * B * B) * wSumCentY3 W sy M := by
  induction M with
  | nil => simp [wSumCentX3, wSumCentY3]
  | cons p t ih =>
    rcases p with ⟨w, x, y⟩
    have hp : A * (W * x - sx) = B * (W * y - sy) := heq (w, x, y) (by simp)
    have hrest := ih (fun q hq => heq q (by simp [hq]))
    dsimp only [wSumCentX3, wSumCentY3]
    rw [Int.mul_add, Int.mul_add, hrest]
    have ht1 : (A * A * A) * (w * (W * x - sx) * (W * x - sx) * (W * x - sx)) =
        w * ((A * A * A) * ((W * x - sx) * (W * x - sx) * (W * x - sx))) := by
      have hw1 : w * (W * x - sx) * (W * x - sx) * (W * x - sx) =
          w * ((W * x - sx) * (W * x - sx) * (W * x - sx)) := by
        simp only [Int.mul_assoc]
      rw [hw1, Int.mul_left_comm (A * A * A) w _]
    have ht2 : (B * B * B) * (w * (W * y - sy) * (W * y - sy) * (W * y - sy)) =
        w * ((B * B * B) * ((W * y - sy) * (W * y - sy) * (W * y - sy))) := by
      have hw2 : w * (W * y - sy) * (W * y - sy) * (W * y - sy) =
          w * ((W * y - sy) * (W * y - sy) * (W * y - sy)) := by
        simp only [Int.mul_assoc]
      rw [hw2, Int.mul_left_comm (B * B * B) w _]
    rw [ht1, ht2, cube_scale_eq hp]

private theorem wSumCent4_linear (A B W sx sy : Int) (M : List (Int × Int × Int))
    (heq : ∀ p ∈ M, A * (W * p.2.1 - sx) = B * (W * p.2.2 - sy)) :
    (A * A * A * A) * wSumCentX4 W sx M = (B * B * B * B) * wSumCentY4 W sy M := by
  induction M with
  | nil => simp [wSumCentX4, wSumCentY4]
  | cons p t ih =>
    rcases p with ⟨w, x, y⟩
    have hp : A * (W * x - sx) = B * (W * y - sy) := heq (w, x, y) (by simp)
    have hrest := ih (fun q hq => heq q (by simp [hq]))
    dsimp only [wSumCentX4, wSumCentY4]
    rw [Int.mul_add, Int.mul_add, hrest]
    have ht1 : (A * A * A * A) * (w * ((W * x - sx) * (W * x - sx) * (W * x - sx) * (W * x - sx))) =
        w * ((A * A * A * A) * ((W * x - sx) * (W * x - sx) * (W * x - sx) * (W * x - sx))) :=
      Int.mul_left_comm _ w _
    have ht2 : (B * B * B * B) * (w * ((W * y - sy) * (W * y - sy) * (W * y - sy) * (W * y - sy))) =
        w * ((B * B * B * B) * ((W * y - sy) * (W * y - sy) * (W * y - sy) * (W * y - sy))) :=
      Int.mul_left_comm _ w _
    rw [ht1, ht2, fourth_scale_eq hp]

theorem corr_one_preserves_skewness_general (L : List (Int × Int × Int))
    (hw : ∀ p ∈ L, 0 < p.1)
    (hvy : 0 < varNumY L)
    (hcov : 0 < covNum L)
    (hcorr : covNum L * covNum L = varNumX L * varNumY L) :
    let W := wTotal L
    let sx := wSumX L
    let sy := wSumY L
    let m3x := wSumCentX3 W sx L
    let m3y := wSumCentY3 W sy L
    (varNumY L * varNumY L * varNumY L) * (m3x * m3x) =
      (varNumX L * varNumX L * varNumX L) * (m3y * m3y) ∧
    0 ≤ m3x * m3y := by
  have heq := (corr_one_implies_affine_centered_general L hw hvy hcov hcorr).2
  have h3 := wSumCent3_linear (varNumY L) (covNum L) (wTotal L) (wSumX L) (wSumY L) L heq
  let A := varNumY L
  let B := covNum L
  let vx := varNumX L
  let m3x := wSumCentX3 (wTotal L) (wSumX L) L
  let m3y := wSumCentY3 (wTotal L) (wSumY L) L
  have hA3_pos : 0 < A * A * A := Int.mul_pos (Int.mul_pos hvy hvy) hvy
  have hB3_pos : 0 < B * B * B := Int.mul_pos (Int.mul_pos hcov hcov) hcov
  have hA3_ne : A * A * A ≠ 0 := Int.ne_of_gt hA3_pos
  have hsq : (A * A * A) * ((A * A * A) * (m3x * m3x)) =
      (A * A * A) * ((vx * vx * vx) * (m3y * m3y)) := by
    have lhs_eq : (A * A * A) * ((A * A * A) * (m3x * m3x)) =
        ((A * A * A) * m3x) * ((A * A * A) * m3x) := by
      rw [← Int.mul_assoc (A * A * A) (A * A * A) (m3x * m3x)]
      exact sq_split (A * A * A) m3x
    have rhs_eq : (B * B * B) * (B * B * B) = (A * A * A) * (vx * vx * vx) := by
      have hb2 : B * B = vx * A := hcorr
      have hbc : (B * B * B) * (B * B * B) = (B * B) * (B * B) * (B * B) := by
        have hb3 : B * (B * B * B) = (B * B) * (B * B) := by
          calc B * (B * B * B)
              = (B * (B * B)) * B := (Int.mul_assoc B (B * B) B).symm
            _ = ((B * B) * B) * B := by rw [Int.mul_assoc B B B]
            _ = (B * B) * (B * B) := Int.mul_assoc (B * B) B B
        calc (B * B * B) * (B * B * B)
            = (B * B) * (B * (B * B * B)) := Int.mul_assoc (B * B) B (B * B * B)
          _ = (B * B) * ((B * B) * (B * B)) := by rw [hb3]
          _ = (B * B) * (B * B) * (B * B) := (Int.mul_assoc (B * B) (B * B) (B * B)).symm
      rw [hbc, hb2, ← cube_split vx A, Int.mul_comm (vx * vx * vx) (A * A * A)]
    calc (A * A * A) * ((A * A * A) * (m3x * m3x))
        = ((A * A * A) * m3x) * ((A * A * A) * m3x) := lhs_eq
      _ = ((B * B * B) * m3y) * ((B * B * B) * m3y) := by rw [h3]
      _ = ((B * B * B) * (B * B * B)) * (m3y * m3y) := by
          rw [← sq_split (B * B * B) m3y, Int.mul_assoc (B * B * B) (B * B * B) (m3y * m3y)]
      _ = ((A * A * A) * (vx * vx * vx)) * (m3y * m3y) := by rw [rhs_eq]
      _ = (A * A * A) * ((vx * vx * vx) * (m3y * m3y)) := Int.mul_assoc _ _ _
  have hmag : (A * A * A) * (m3x * m3x) = (vx * vx * vx) * (m3y * m3y) :=
    Int.eq_of_mul_eq_mul_left hA3_ne hsq
  have hsign_eq : (A * A * A) * (m3x * m3y) = (B * B * B) * (m3y * m3y) := by
    calc (A * A * A) * (m3x * m3y)
        = ((A * A * A) * m3x) * m3y := (Int.mul_assoc _ _ _).symm
      _ = ((B * B * B) * m3y) * m3y := by rw [h3]
      _ = (B * B * B) * (m3y * m3y) := Int.mul_assoc _ _ _
  have hsign_nn : 0 ≤ (A * A * A) * (m3x * m3y) := by
    rw [hsign_eq]
    exact Int.mul_nonneg (Int.le_of_lt hB3_pos) (sq_nonneg m3y)
  have hsign : 0 ≤ m3x * m3y := by
    rcases Int.le_total 0 (m3x * m3y) with hle | hlt
    · exact hle
    · have hneg : (A * A * A) * (m3x * m3y) ≤ 0 :=
        Int.mul_nonpos_of_nonneg_of_nonpos (Int.le_of_lt hA3_pos) hlt
      have h0 : (A * A * A) * (m3x * m3y) = 0 := Int.le_antisymm hneg hsign_nn
      rcases Int.mul_eq_zero.mp h0 with hA0 | hprod0
      · exact False.elim (hA3_ne hA0)
      · exact Int.le_of_eq hprod0.symm
  exact ⟨hmag, hsign⟩

theorem corr_one_preserves_kurtosis_general (L : List (Int × Int × Int))
    (hw : ∀ p ∈ L, 0 < p.1)
    (hvy : 0 < varNumY L)
    (hcov : 0 < covNum L)
    (hcorr : covNum L * covNum L = varNumX L * varNumY L) :
    let W := wTotal L
    let sx := wSumX L
    let sy := wSumY L
    let m4x := wSumCentX4 W sx L
    let m4y := wSumCentY4 W sy L
    (varNumY L * varNumY L) * m4x = (varNumX L * varNumX L) * m4y := by
  have heq := (corr_one_implies_affine_centered_general L hw hvy hcov hcorr).2
  have h4 := wSumCent4_linear (varNumY L) (covNum L) (wTotal L) (wSumX L) (wSumY L) L heq
  let A := varNumY L
  let B := covNum L
  let vx := varNumX L
  let m4x := wSumCentX4 (wTotal L) (wSumX L) L
  let m4y := wSumCentY4 (wTotal L) (wSumY L) L
  have hA2_pos : 0 < A * A := Int.mul_pos hvy hvy
  have hA2_ne : A * A ≠ 0 := Int.ne_of_gt hA2_pos
  have hb4 : B * B * B * B = (A * A) * (vx * vx) := by
    have hb2 : B * B = vx * A := hcorr
    rw [Int.mul_assoc (B * B) B B, hb2, ← sq_split vx A, Int.mul_comm (vx * vx) (A * A)]
  have h4' : (A * A) * ((A * A) * m4x) = (A * A) * ((vx * vx) * m4y) := by
    have hlhs : (A * A) * ((A * A) * m4x) = (A * A * A * A) * m4x := by
      rw [← Int.mul_assoc (A * A) (A * A) m4x, ← Int.mul_assoc (A * A) A A]
    have hrhs : (A * A) * ((vx * vx) * m4y) = ((A * A) * (vx * vx)) * m4y :=
      (Int.mul_assoc (A * A) (vx * vx) m4y).symm
    rw [hlhs, hrhs, ← hb4]
    exact h4
  exact Int.eq_of_mul_eq_mul_left hA2_ne h4'

theorem corr_one_preserves_skew_kurt_witness :
    let L : List (Int × Int × Int) := [(1, 5, 0), (1, 5, 0), (1, 11, 3)]
    let W := wTotal L
    let sx := wSumX L
    let sy := wSumY L
    let m3x := wSumCentX3 W sx L
    let m3y := wSumCentY3 W sy L
    let m4x := wSumCentX4 W sx L
    let m4y := wSumCentY4 W sy L
    0 < varNumY L ∧
    0 < covNum L ∧
    covNum L * covNum L = varNumX L * varNumY L ∧
    m3x ≠ 0 ∧ m3y ≠ 0 ∧
    (varNumY L * varNumY L * varNumY L) * (m3x * m3x) =
      (varNumX L * varNumX L * varNumX L) * (m3y * m3y) ∧
    0 ≤ m3x * m3y ∧
    (varNumY L * varNumY L) * m4x = (varNumX L * varNumX L) * m4y := by
  decide

#print axioms mse_zero_iff_eq_on_support
#print axioms mse_zero_implies_equal_marginals
#print axioms mse_decomp_general
#print axioms centered_mse_zero_allows_shift_witness
#print axioms std_mse_eq_two_one_minus_corr_scaled
#print axioms corr_zero_gives_std_mse_two_witness
#print axioms corr_one_allows_different_dist_witness
#print axioms iid_same_dist_zero_cov_nonzero_mse_witness
#print axioms cov_zero_allows_different_dist_witness
#print axioms varNum1_nonneg
#print axioms noisy_item_mse_decomp_general
#print axioms noisy_item_mse_ge_cond_var_general
#print axioms noisy_item_floor_iff_predicts_mean
#print axioms noisy_mse_strictly_positive_and_collapses_dist_witness
#print axioms expBrierDirectNum_eq_formula
#print axioms expBrierDirectNum_eq_expBrierNum
#print axioms brier_excess_eq_l2_sq_general
#print axioms brier_strictly_proper_general
#print axioms brier_min_strictly_positive_yet_unique_witness
#print axioms brier_requires_normalized_p_witness
#print axioms finite_sample_exact_recovery_witness
#print axioms binary_brier_eq_twice_scalar_probability_mse
#print axioms cov_shift_invariant_general
#print axioms cov_scale_linear_general
#print axioms cov_bounded_bang_bang_beats_truth_witness
#print axioms cov_same_mean_blind_higher_moments_witness
#print axioms corr_one_implies_affine_centered_general
#print axioms corr_one_preserves_skewness_general
#print axioms corr_one_preserves_kurtosis_general
#print axioms corr_one_preserves_skew_kurt_witness

end CorrCovMseAudit
