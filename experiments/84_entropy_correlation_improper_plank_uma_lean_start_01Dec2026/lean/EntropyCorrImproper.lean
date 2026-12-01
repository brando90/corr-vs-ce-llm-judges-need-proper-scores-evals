set_option linter.unusedSimpArgs false
/-!
  EntropyCorrImproper.lean — Pure Lean 4 (`v4.36.0`, no Mathlib), over `Rat`, zero `sorry`,
  standard axioms (`propext`, `Classical.choice`, `Quot.sound`) only.

  Formalizes why Uma et al. (2020) / Plank (2022) instance-level entropy Pearson correlation is
  an improper scoring criterion:
  1. `binary_flip_preserves_symm_uncertainty`: flipping `p ↦ 1 - p` preserves every symmetric
     uncertainty score (including Shannon entropy, Gini impurity, collision entropy).
  2. `cleared_corr_one_of_eq`: identical vectors with positive variance attain cleared Pearson `r = +1`.
  3. `cleared_corr_one_of_pos_affine`: positive affine transforms `y_i = a * x_i + b` (`a > 0`)
     also attain cleared Pearson `r = +1`, hiding systematic overconfidence or underconfidence.
  4. `binary_flip_exact_brier_excess`: binary probability flipping incurs exact per-item expected
     multiclass Brier excess `2 * (2 * p_i - 1)^2` (`> 0` whenever `p_i ≠ 1/2`), while uncertainty
     correlation stays `+1`.
  5. `cyclic_shift3_preserves_gini_and_brier_excess`: 3-class cyclic permutations `(a, b, c) ↦ (b, c, a)`
     preserve Gini impurity `1 - (a^2 + b^2 + c^2)` identically (and any cyclic-symmetric functional)
     while incurring exact multiclass Brier excess `(b - a)^2 + (c - b)^2 + (a - c)^2`.
  6. `witness_binary_flip_zero_acc` & `witness_three_class_cyclic_shift`: concrete rational witnesses
     with cleared uncertainty correlation `+1`, `0%` majority accuracy (binary flip), and strictly
     positive multiclass Brier excess.
-/

namespace EntropyCorrImproper

/-! ## Finite sums over `Fin n` -/

def sumF : (n : Nat) → (Fin n → Rat) → Rat
  | 0, _ => 0
  | n + 1, f => f 0 + sumF n (fun i => f i.succ)

theorem sumF_add (n : Nat) (f g : Fin n → Rat) :
    sumF n (fun i => f i + g i) = sumF n f + sumF n g := by
  induction n with
  | zero => simp only [sumF]; grind
  | succ n ih => simp only [sumF]; rw [ih (fun i => f i.succ) (fun i => g i.succ)]; grind

theorem sumF_sub (n : Nat) (f g : Fin n → Rat) :
    sumF n (fun i => f i - g i) = sumF n f - sumF n g := by
  induction n with
  | zero => simp only [sumF]; grind
  | succ n ih => simp only [sumF]; rw [ih (fun i => f i.succ) (fun i => g i.succ)]; grind

theorem sumF_mul_left (n : Nat) (c : Rat) (f : Fin n → Rat) :
    sumF n (fun i => c * f i) = c * sumF n f := by
  induction n with
  | zero => simp only [sumF]; grind
  | succ n ih => simp only [sumF]; rw [ih (fun i => f i.succ)]; grind

theorem sumF_const (n : Nat) (c : Rat) : sumF n (fun _ => c) = (n : Rat) * c := by
  induction n with
  | zero => simp only [sumF]; grind
  | succ n ih => simp only [sumF]; rw [ih]; grind

theorem sumF_congr (n : Nat) (f g : Fin n → Rat) (h : ∀ i, f i = g i) :
    sumF n f = sumF n g := by
  have : f = g := funext h
  rw [this]

/-! ## Cleared sample covariance and variance numerators -/

/-- Cleared covariance numerator `M * ∑_i x_i y_i - (∑_i x_i)(∑_i y_i) = M^2 * Cov(x, y)`. -/
def covNum (M : Nat) (x y : Fin M → Rat) : Rat :=
  (M : Rat) * sumF M (fun i => x i * y i) - sumF M x * sumF M y

/-- Cleared variance numerator `M * ∑_i x_i^2 - (∑_i x_i)^2 = M^2 * Var(x)`. -/
def varNum (M : Nat) (x : Fin M → Rat) : Rat :=
  covNum M x x

theorem covNum_pos_affine_right (M : Nat) (x y : Fin M → Rat) (a b : Rat)
    (hy : ∀ i, y i = a * x i + b) :
    covNum M x y = a * varNum M x := by
  have hxy : sumF M (fun i => x i * y i) =
      a * sumF M (fun i => x i * x i) + b * sumF M x := by
    have h1 : sumF M (fun i => x i * y i) =
        sumF M (fun i => a * (x i * x i) + b * x i) := by
      apply sumF_congr; intro i
      rw [hy i]; grind
    rw [h1, sumF_add, sumF_mul_left, sumF_mul_left]
  have hsy : sumF M y = a * sumF M x + (M : Rat) * b := by
    have h2 : sumF M y = sumF M (fun i => a * x i + b) := sumF_congr M y _ hy
    rw [h2, sumF_add, sumF_mul_left, sumF_const]
  unfold varNum
  unfold covNum
  rw [hxy, hsy]
  grind

theorem varNum_pos_affine (M : Nat) (x y : Fin M → Rat) (a b : Rat)
    (hy : ∀ i, y i = a * x i + b) :
    varNum M y = a * a * varNum M x := by
  have hyy : sumF M (fun i => y i * y i) =
      a * a * sumF M (fun i => x i * x i) + 2 * a * b * sumF M x + (M : Rat) * (b * b) := by
    have h1 : sumF M (fun i => y i * y i) =
        sumF M (fun i => a * a * (x i * x i) + (2 * a * b * x i + b * b)) := by
      apply sumF_congr; intro i
      rw [hy i]; grind
    rw [h1, sumF_add, sumF_add, sumF_mul_left, sumF_mul_left, sumF_const]
    grind
  have hsy : sumF M y = a * sumF M x + (M : Rat) * b := by
    have h2 : sumF M y = sumF M (fun i => a * x i + b) := sumF_congr M y _ hy
    rw [h2, sumF_add, sumF_mul_left, sumF_const]
  unfold varNum
  unfold covNum
  rw [hyy, hsy]
  grind

/-- **Theorem 1 (Symmetry under Binary Probability Flipping).**
    Any uncertainty functional satisfying `∀ x, u (1 - x) = u x` assigns identical scores
    under probability flipping `p ↦ 1 - p`. -/
theorem binary_flip_preserves_symm_uncertainty {M : Nat} (u : Rat → Rat)
    (hu : ∀ x, u (1 - x) = u x) (p : Fin M → Rat) :
    ∀ i : Fin M, u (1 - p i) = u (p i) := by
  intro i
  exact hu (p i)

/-- **Theorem 2 (Identical Vectors Yield Pearson `r = +1`).** -/
theorem cleared_corr_one_of_eq {M : Nat} (x y : Fin M → Rat)
    (hvar : 0 < varNum M x) (heq : ∀ i, y i = x i) :
    0 < covNum M x y ∧ covNum M x y * covNum M x y = varNum M x * varNum M y := by
  have hc : covNum M x y = varNum M x := by
    unfold varNum
    unfold covNum
    have h1 : sumF M (fun i => x i * y i) = sumF M (fun i => x i * x i) := by
      apply sumF_congr; intro i; rw [heq i]
    have h2 : sumF M y = sumF M x := sumF_congr M y x heq
    rw [h1, h2]
  have hv : varNum M y = varNum M x := by
    unfold varNum
    unfold covNum
    have h1 : sumF M (fun i => y i * y i) = sumF M (fun i => x i * x i) := by
      apply sumF_congr; intro i; rw [heq i]
    have h2 : sumF M y = sumF M x := sumF_congr M y x heq
    rw [h1, h2]
  rw [hc, hv]
  exact ⟨hvar, rfl⟩

/-- **Theorem 3 (Positive Affine Transform Invariance of Pearson `r = +1`).**
    If uncertainty scores undergo `y_i = a * x_i + b` with `a > 0`, cleared Pearson correlation
    stays exact `+1`. -/
theorem cleared_corr_one_of_pos_affine {M : Nat} (x y : Fin M → Rat) (a b : Rat)
    (ha : 0 < a) (hvar : 0 < varNum M x) (hy : ∀ i, y i = a * x i + b) :
    0 < covNum M x y ∧ covNum M x y * covNum M x y = varNum M x * varNum M y := by
  have hc := covNum_pos_affine_right M x y a b hy
  have hv := varNum_pos_affine M x y a b hy
  rw [hc, hv]
  constructor
  · exact Rat.mul_pos ha hvar
  · grind

/-! ## Binary and Three-Class Multiclass Brier Excess Under Label Permutations -/

/-- Binary expected multiclass Brier score `∑_{k∈{0,1}} (q_k - 1_{Y=k})^2` for `p ∈ [0, 1]`. -/
def binMultiBrier (p q : Rat) : Rat :=
  p * (2 * ((1 - q) * (1 - q))) + (1 - p) * (2 * (q * q))

theorem binMultiBrier_excess (p q : Rat) :
    binMultiBrier p q - binMultiBrier p p = 2 * ((q - p) * (q - p)) := by
  unfold binMultiBrier
  grind

/-- **Theorem 4 (Exact Binary Flip Multiclass Brier Excess).**
    Flipping `q_i = 1 - p_i` leaves symmetric uncertainty correlation equal to `+1`
    yet incurs exact per-item expected multiclass Brier excess `2 * (2 * p_i - 1)^2`. -/
theorem binary_flip_exact_brier_excess {M : Nat} (u : Rat → Rat)
    (hu : ∀ x, u (1 - x) = u x) (p : Fin M → Rat)
    (hvar : 0 < varNum M (fun i => u (p i))) :
    let uP := fun i => u (p i)
    let uQ := fun i => u (1 - p i)
    (0 < covNum M uP uQ ∧ covNum M uP uQ * covNum M uP uQ = varNum M uP * varNum M uQ) ∧
    (∀ i : Fin M, binMultiBrier (p i) (1 - p i) - binMultiBrier (p i) (p i) =
      2 * ((2 * p i - 1) * (2 * p i - 1))) ∧
    sumF M (fun i => binMultiBrier (p i) (1 - p i) - binMultiBrier (p i) (p i)) =
      sumF M (fun i => 2 * ((2 * p i - 1) * (2 * p i - 1))) := by
  intro uP uQ
  refine ⟨?_, ?_, ?_⟩
  · exact cleared_corr_one_of_eq uP uQ hvar (fun i => hu (p i))
  · intro i
    rw [binMultiBrier_excess (p i) (1 - p i)]
    grind
  · apply sumF_congr; intro i
    rw [binMultiBrier_excess (p i) (1 - p i)]
    grind

/-- Three-class Gini / quadratic impurity `1 - (a^2 + b^2 + c^2)`. -/
def gini3 (p : Fin 3 → Rat) : Rat :=
  1 - (p 0 * p 0 + p 1 * p 1 + p 2 * p 2)

/-- Three-class cyclic label permutation `(p 0, p 1, p 2) ↦ (p 1, p 2, p 0)`. -/
def cyc3 (p : Fin 3 → Rat) (k : Fin 3) : Rat :=
  if k.val = 0 then p 1 else if k.val = 1 then p 2 else p 0

/-- Expected three-class multiclass Brier score `E_{Y~p}[∑_{k=0}^2 (q_k - 1_{Y=k})^2]`. -/
def expBrier3 (p q : Fin 3 → Rat) : Rat :=
  p 0 * ((q 0 - 1) * (q 0 - 1) + q 1 * q 1 + q 2 * q 2) +
  p 1 * (q 0 * q 0 + (q 1 - 1) * (q 1 - 1) + q 2 * q 2) +
  p 2 * (q 0 * q 0 + q 1 * q 1 + (q 2 - 1) * (q 2 - 1))

/-- **Theorem 5 (Three-Class Cyclic Shift Preserves Gini/Cyclic Uncertainty While Raising Brier).** -/
theorem cyclic_shift3_preserves_gini_and_brier_excess (p : Fin 3 → Rat)
    (_hp : p 0 + p 1 + p 2 = 1) :
    gini3 (cyc3 p) = gini3 p ∧
    expBrier3 p (cyc3 p) - expBrier3 p p =
      (p 1 - p 0) * (p 1 - p 0) + (p 2 - p 1) * (p 2 - p 1) + (p 0 - p 2) * (p 0 - p 2) := by
  have hc0 : cyc3 p 0 = p 1 := by unfold cyc3; simp
  have hc1 : cyc3 p 1 = p 2 := by unfold cyc3; simp
  have hc2 : cyc3 p 2 = p 0 := by unfold cyc3; simp
  constructor
  · unfold gini3
    rw [hc0, hc1, hc2]
    grind
  · unfold expBrier3
    rw [hc0, hc1, hc2]
    grind

/-! ## Concrete Rational Witnesses -/

def gini2 (x : Rat) : Rat := 2 * x * (1 - x)

def pBin2 (i : Fin 2) : Rat := if i.val = 0 then 9 / 10 else 3 / 5
def qBin2 (i : Fin 2) : Rat := 1 - pBin2 i

/-- Witness 1 (Binary probability flip, `2` items):
    Exact Gini correlation `+1`, positive variance, majority accuracy `1 ↦ 0` (`100% ↦ 0%`),
    and mean multiclass Brier rises from `33/100` to `101/100` (excess `17/25`). -/
theorem witness_binary_flip_zero_acc :
    let uP := fun i => gini2 (pBin2 i)
    let uQ := fun i => gini2 (qBin2 i)
    0 < varNum 2 uP ∧
    0 < covNum 2 uP uQ ∧
    covNum 2 uP uQ * covNum 2 uP uQ = varNum 2 uP * varNum 2 uQ ∧
    (∀ i : Fin 2, 1 / 2 < pBin2 i ∧ qBin2 i < 1 / 2) ∧
    (1 / 2 : Rat) * sumF 2 (fun i => binMultiBrier (pBin2 i) (pBin2 i)) = 33 / 100 ∧
    (1 / 2 : Rat) * sumF 2 (fun i => binMultiBrier (pBin2 i) (qBin2 i)) = 101 / 100 ∧
    (1 / 2 : Rat) * sumF 2 (fun i => binMultiBrier (pBin2 i) (qBin2 i) - binMultiBrier (pBin2 i) (pBin2 i)) = 17 / 25 := by
  have h12 : (1 : Fin 2).val = 1 := rfl
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · simp [varNum, covNum, gini2, pBin2, sumF.eq_2, sumF.eq_1, h12]; grind
  · simp [varNum, covNum, gini2, qBin2, pBin2, sumF.eq_2, sumF.eq_1, h12]; grind
  · simp [varNum, covNum, gini2, qBin2, pBin2, sumF.eq_2, sumF.eq_1, h12]; grind
  · intro i
    cases i using Fin.cases with
    | zero => simp [pBin2, qBin2]; grind
    | succ j => cases j using Fin.cases with
      | zero => simp [pBin2, qBin2]; grind
      | succ k => exact k.elim0
  · simp [binMultiBrier, pBin2, sumF.eq_2, sumF.eq_1, h12]; grind
  · simp [binMultiBrier, qBin2, pBin2, sumF.eq_2, sumF.eq_1, h12]; grind
  · simp [binMultiBrier, qBin2, pBin2, sumF.eq_2, sumF.eq_1, h12]; grind

def p3Items (i : Fin 2) (k : Fin 3) : Rat :=
  if i.val = 0 then
    (if k.val = 0 then 4 / 5 else if k.val = 1 then 1 / 10 else 1 / 10)
  else
    (if k.val = 0 then 1 / 2 else if k.val = 1 then 1 / 3 else 1 / 6)

def q3Items (i : Fin 2) : Fin 3 → Rat := cyc3 (p3Items i)

/-- Witness 2 (Three-class cyclic permutation on `2` items):
    Exact Gini entropy correlation `+1` (`cov > 0`, `cov^2 = var_p * var_q`), while
    mean multiclass Brier excess equals `43/75 > 0`. -/
theorem witness_three_class_cyclic_shift :
    let uP := fun i => gini3 (p3Items i)
    let uQ := fun i => gini3 (q3Items i)
    0 < varNum 2 uP ∧
    0 < covNum 2 uP uQ ∧
    covNum 2 uP uQ * covNum 2 uP uQ = varNum 2 uP * varNum 2 uQ ∧
    (1 / 2 : Rat) * sumF 2 (fun i => expBrier3 (p3Items i) (q3Items i) - expBrier3 (p3Items i) (p3Items i)) = 43 / 75 := by
  have h12 : (1 : Fin 2).val = 1 := rfl
  have h13 : (1 : Fin 3).val = 1 := rfl
  have h23 : (2 : Fin 3).val = 2 := rfl
  refine ⟨?_, ?_, ?_, ?_⟩
  · simp [varNum, covNum, gini3, p3Items, sumF.eq_2, sumF.eq_1, h12, h13, h23]; grind
  · simp [varNum, covNum, gini3, q3Items, cyc3, p3Items, sumF.eq_2, sumF.eq_1, h12, h13, h23]; grind
  · simp [varNum, covNum, gini3, q3Items, cyc3, p3Items, sumF.eq_2, sumF.eq_1, h12, h13, h23]; grind
  · simp [expBrier3, q3Items, cyc3, p3Items, sumF.eq_2, sumF.eq_1, h12, h13, h23]; grind

end EntropyCorrImproper
