set_option linter.unusedSimpArgs false
/-!
  CrpsProper.lean — Pure Lean 4 (`v4.36.0`, no Mathlib), over `Rat`, zero `sorry`, standard axioms only.

  General finite-grid theorems for the Continuous Ranked Probability Score (CRPS):
  1. `grid_crps_eq_kernel`: exact equivalence between the squared-CDF integral form
     `∑_{k=0}^{n-1} (z_{k+1} - z_k) (F_q(k) - 1_{r ≤ k})^2` and the energy-score / kernel form
     `∑_j q_j |z_j - z_r| - (1/2) ∑_{i,j} q_i q_j |z_i - z_j|`, for any monotone grid and `∑ q = 1`.
  2. `grid_crps_expected_excess`: exact Bregman excess formula
     `E_p[CRPS(q)] - E_p[CRPS(p)] = ∑_{k=0}^{n-1} (z_{k+1} - z_k) (F_q(k) - F_p(k))^2`.
  3. `grid_crps_strictly_proper`: expected CRPS excess is `≥ 0`, and `= 0 ↔ q = p` when grid steps are strictly positive.
  4. `same_mean_crps_strictly_separates`: forecasts with equal conditional mean tie on mean-only summaries
     while CRPS strictly prefers `p` over any `q ≠ p`.
  5. `crps_single_rating_unbiased`: over any finite joint scenario law with item marginals `p m`,
     the expected single-rating sample average CRPS equals the mean expected CRPS `(1/M) ∑_m expectedCrps z (p m) (q m)`.
  6. Exact-rational witnesses on `[-50, +50]` (`witness_bimodal_vs_point_mass`, `witness_same_mean_and_var_shape`).
-/

namespace CrpsProper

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

theorem sumF_mul_right (n : Nat) (c : Rat) (f : Fin n → Rat) :
    sumF n (fun i => f i * c) = sumF n f * c := by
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

theorem sumF_swap (n m : Nat) (f : Fin n → Fin m → Rat) :
    sumF n (fun i => sumF m (fun j => f i j)) =
      sumF m (fun j => sumF n (fun i => f i j)) := by
  induction n with
  | zero => simp only [sumF]; rw [sumF_const]; grind
  | succ n ih =>
    simp only [sumF]
    rw [ih (fun i j => f i.succ j), sumF_add]

theorem sumF_nonneg (n : Nat) (f : Fin n → Rat) (h : ∀ i, 0 ≤ f i) : 0 ≤ sumF n f := by
  induction n with
  | zero => simp only [sumF]; grind
  | succ n ih =>
    simp only [sumF]
    have := ih (fun i => f i.succ) (fun i => h i.succ)
    have := h 0
    grind

theorem sumF_eq_zero_iff (n : Nat) (f : Fin n → Rat) (h : ∀ i, 0 ≤ f i) :
    sumF n f = 0 ↔ ∀ i, f i = 0 := by
  induction n with
  | zero =>
    constructor
    · intro _ i; exact i.elim0
    · intro _; simp only [sumF]
  | succ n ih =>
    constructor
    · intro hsum i
      simp only [sumF] at hsum
      have h0 : 0 ≤ f 0 := h 0
      have hrest : 0 ≤ sumF n (fun j => f j.succ) := sumF_nonneg n (fun j => f j.succ) (fun j => h j.succ)
      have hf0 : f 0 = 0 := by grind
      have hfs : sumF n (fun j => f j.succ) = 0 := by grind
      have hsucc := (ih (fun j => f j.succ) (fun j => h j.succ)).mp hfs
      cases i using Fin.cases with
      | zero => exact hf0
      | succ j => exact hsucc j
    · intro hz
      simp only [sumF]
      have h1 : f 0 = 0 := hz 0
      have h2 : sumF n (fun j => f j.succ) = 0 :=
        (ih (fun j => f j.succ) (fun j => h j.succ)).mpr (fun j => hz j.succ)
      grind

theorem sq_nonneg' (a : Rat) : 0 ≤ a * a := by
  cases Rat.le_total (a := 0) (b := a) with
  | inl h => exact Rat.mul_nonneg h h
  | inr h =>
    have h' : 0 ≤ -a := by grind
    have := Rat.mul_nonneg h' h'
    grind

theorem sq_eq_zero' (a : Rat) (h : a * a = 0) : a = 0 := by
  cases Rat.mul_eq_zero.mp h with
  | inl h => exact h
  | inr h => exact h

/-! ## Grid CRPS definitions and telescoping identity -/

def absRat (x : Rat) : Rat := if 0 ≤ x then x else -x

def gridStep {n : Nat} (z : Fin (n + 1) → Rat) (k : Fin n) : Rat :=
  z k.succ - z (Fin.castSucc k)

def indLe {n : Nat} (r : Fin (n + 1)) (k : Fin n) : Rat :=
  if r.val ≤ k.val then 1 else 0

def gridCdf {n : Nat} (p : Fin (n + 1) → Rat) (k : Fin n) : Rat :=
  sumF (n + 1) (fun j => p j * indLe j k)

def crpsInt {n : Nat} (z q : Fin (n + 1) → Rat) (r : Fin (n + 1)) : Rat :=
  sumF n (fun k => gridStep z k * ((gridCdf q k - indLe r k) * (gridCdf q k - indLe r k)))

def crpsKernel {n : Nat} (z q : Fin (n + 1) → Rat) (r : Fin (n + 1)) : Rat :=
  sumF (n + 1) (fun j => q j * absRat (z j - z r)) -
    (1 / 2 : Rat) * sumF (n + 1) (fun i => sumF (n + 1) (fun j => q i * q j * absRat (z i - z j)))

def expectedCrps {n : Nat} (z p q : Fin (n + 1) → Rat) : Rat :=
  sumF (n + 1) (fun r => p r * crpsInt z q r)

def gridMean {n : Nat} (z p : Fin (n + 1) → Rat) : Rat :=
  sumF (n + 1) (fun j => p j * z j)

theorem indLe_sq {n : Nat} (r : Fin (n + 1)) (k : Fin n) :
    indLe r k * indLe r k = indLe r k := by
  unfold indLe
  split <;> grind

/-- Telescoping identity on an arbitrary nondecreasing grid: for `i ≤ r`,
    `z r - z i = ∑_k step_k * (1_{i ≤ k} - 1_{r ≤ k})^2`. -/
private theorem grid_diff_eq_sum_le : ∀ {n : Nat} (z : Fin (n + 1) → Rat)
    (i r : Fin (n + 1)), i.val ≤ r.val →
    z r - z i =
      sumF n (fun k => gridStep z k * ((indLe i k - indLe r k) * (indLe i k - indLe r k)))
  | 0, z, i, r, _ => by
    have hi0 : i.val = 0 := Nat.lt_one_iff.mp i.isLt
    have hr0 : r.val = 0 := Nat.lt_one_iff.mp r.isLt
    have heq : i = r := Fin.ext (by omega)
    subst heq
    simp [sumF]; grind
  | n + 1, z, i, r, hir => by
    cases i using Fin.cases with
    | zero =>
      cases r using Fin.cases with
      | zero =>
        rw [sumF_congr (n + 1) _ (fun _ => (0 : Rat)) (fun k => by grind), sumF_const]; grind
      | succ r' =>
        rw [sumF]
        have hstep0 : gridStep z 0 * ((indLe (0 : Fin (n + 2)) 0 - indLe r'.succ 0) * (indLe (0 : Fin (n + 2)) 0 - indLe r'.succ 0)) =
            z (0 : Fin (n + 1)).succ - z 0 := by
          have h0 : indLe (0 : Fin (n + 2)) 0 = 1 := by
            unfold indLe; simp [Fin.val_zero]
          have hr1 : indLe r'.succ (0 : Fin (n + 1)) = 0 := by
            unfold indLe; simp [Fin.val_succ]
          rw [h0, hr1]
          unfold gridStep
          have hc : Fin.castSucc (0 : Fin (n + 1)) = (0 : Fin (n + 2)) := rfl
          rw [hc]; grind
        let z' : Fin (n + 1) → Rat := fun j => z j.succ
        have ih' := grid_diff_eq_sum_le z' (0 : Fin (n + 1)) r' (Nat.zero_le _)
        have htail : sumF n (fun k => gridStep z k.succ * ((indLe (0 : Fin (n + 2)) k.succ - indLe r'.succ k.succ) * (indLe (0 : Fin (n + 2)) k.succ - indLe r'.succ k.succ))) =
            z r'.succ - z (0 : Fin (n + 1)).succ := by
          have hcongr : sumF n (fun k => gridStep z k.succ * ((indLe (0 : Fin (n + 2)) k.succ - indLe r'.succ k.succ) * (indLe (0 : Fin (n + 2)) k.succ - indLe r'.succ k.succ))) =
              sumF n (fun k => gridStep z' k * ((indLe (0 : Fin (n + 1)) k - indLe r' k) * (indLe (0 : Fin (n + 1)) k - indLe r' k))) := by
            apply sumF_congr; intro k
            unfold gridStep indLe z'
            simp [Fin.castSucc_succ, Fin.val_succ, Fin.val_zero]
          rw [hcongr, ← ih']
        rw [hstep0, htail]; grind
    | succ i' =>
      cases r using Fin.cases with
      | zero =>
        exfalso; simp [Fin.val_succ] at hir
      | succ r' =>
        rw [sumF]
        have hhead : gridStep z 0 * ((indLe i'.succ 0 - indLe r'.succ 0) * (indLe i'.succ 0 - indLe r'.succ 0)) = 0 := by
          have hi1 : indLe i'.succ (0 : Fin (n + 1)) = 0 := by unfold indLe; simp [Fin.val_succ]
          have hr1 : indLe r'.succ (0 : Fin (n + 1)) = 0 := by unfold indLe; simp [Fin.val_succ]
          rw [hi1, hr1]; grind
        let z' : Fin (n + 1) → Rat := fun j => z j.succ
        have hir' : i'.val ≤ r'.val := by simpa [Fin.val_succ] using hir
        have ih' := grid_diff_eq_sum_le z' i' r' hir'
        have htail : sumF n (fun k => gridStep z k.succ * ((indLe i'.succ k.succ - indLe r'.succ k.succ) * (indLe i'.succ k.succ - indLe r'.succ k.succ))) =
            z r'.succ - z i'.succ := by
          have hcongr : sumF n (fun k => gridStep z k.succ * ((indLe i'.succ k.succ - indLe r'.succ k.succ) * (indLe i'.succ k.succ - indLe r'.succ k.succ))) =
              sumF n (fun k => gridStep z' k * ((indLe i' k - indLe r' k) * (indLe i' k - indLe r' k))) := by
            apply sumF_congr; intro k
            unfold gridStep indLe z'
            simp [Fin.castSucc_succ, Fin.val_succ]
          rw [hcongr, ← ih']
        rw [hhead, htail]; grind

theorem grid_mono {n : Nat} (z : Fin (n + 1) → Rat) (hz : ∀ k : Fin n, 0 ≤ gridStep z k)
    (i r : Fin (n + 1)) (hir : i.val ≤ r.val) : z i ≤ z r := by
  have hid := grid_diff_eq_sum_le z i r hir
  have hnonneg : 0 ≤ sumF n (fun k => gridStep z k * ((indLe i k - indLe r k) * (indLe i k - indLe r k))) := by
    apply sumF_nonneg; intro k
    exact Rat.mul_nonneg (hz k) (sq_nonneg' _)
  grind

theorem absRat_grid_eq_sum {n : Nat} (z : Fin (n + 1) → Rat) (hz : ∀ k : Fin n, 0 ≤ gridStep z k)
    (i r : Fin (n + 1)) :
    absRat (z i - z r) =
      sumF n (fun k => gridStep z k * ((indLe i k - indLe r k) * (indLe i k - indLe r k))) := by
  cases Nat.le_total i.val r.val with
  | inl hir =>
    have hle : z i ≤ z r := grid_mono z hz i r hir
    have habs : absRat (z i - z r) = z r - z i := by
      unfold absRat
      split
      · grind
      · grind
    rw [habs, grid_diff_eq_sum_le z i r hir]
  | inr hri =>
    have hle : z r ≤ z i := grid_mono z hz r i hri
    have habs : absRat (z i - z r) = z i - z r := by
      unfold absRat
      split
      · grind
      · grind
    rw [habs, grid_diff_eq_sum_le z r i hri]
    apply sumF_congr; intro k; grind

/-- **Theorem 1 (Kernel / Energy-Score Equivalence).** On any monotone grid and any weight
    vector `q` summing to `1`, the squared-CDF integral CRPS equals the kernel / energy form. -/
theorem grid_crps_eq_kernel {n : Nat} (z q : Fin (n + 1) → Rat)
    (hz : ∀ k : Fin n, 0 ≤ gridStep z k)
    (hq : sumF (n + 1) q = 1) (r : Fin (n + 1)) :
    crpsInt z q r = crpsKernel z q r := by
  unfold crpsInt crpsKernel
  have h1 : sumF (n + 1) (fun j => q j * absRat (z j - z r)) =
      sumF n (fun k => gridStep z k * (gridCdf q k + indLe r k - 2 * gridCdf q k * indLe r k)) := by
    have hrewrite : sumF (n + 1) (fun j => q j * absRat (z j - z r)) =
        sumF (n + 1) (fun j => sumF n (fun k => gridStep z k * (q j * ((indLe j k - indLe r k) * (indLe j k - indLe r k))))) := by
      apply sumF_congr; intro j
      rw [absRat_grid_eq_sum z hz j r, ← sumF_mul_left]
      apply sumF_congr; intro k; grind
    rw [hrewrite, sumF_swap]
    apply sumF_congr; intro k
    have h2 : sumF (n + 1) (fun j => gridStep z k * (q j * ((indLe j k - indLe r k) * (indLe j k - indLe r k)))) =
        gridStep z k * sumF (n + 1) (fun j => q j * indLe j k + q j * indLe r k - 2 * (q j * indLe j k) * indLe r k) := by
      rw [← sumF_mul_left]
      apply sumF_congr; intro j
      have hj2 := indLe_sq j k
      have hr2 := indLe_sq r k
      grind
    rw [h2]
    congr 1
    rw [sumF_sub, sumF_add, sumF_mul_right, hq]
    have hmul : sumF (n + 1) (fun j => 2 * (q j * indLe j k) * indLe r k) =
        2 * gridCdf q k * indLe r k := by
      have hc : sumF (n + 1) (fun j => 2 * (q j * indLe j k) * indLe r k) =
          sumF (n + 1) (fun j => (2 * indLe r k) * (q j * indLe j k)) := by
        apply sumF_congr; intro j; grind
      rw [hc, sumF_mul_left]
      unfold gridCdf; grind
    rw [hmul]
    unfold gridCdf; grind
  have h2 : sumF (n + 1) (fun i => sumF (n + 1) (fun j => q i * q j * absRat (z i - z j))) =
      sumF n (fun k => gridStep z k * (2 * gridCdf q k - 2 * (gridCdf q k * gridCdf q k))) := by
    have hrewrite : sumF (n + 1) (fun i => sumF (n + 1) (fun j => q i * q j * absRat (z i - z j))) =
        sumF (n + 1) (fun i => sumF (n + 1) (fun j => sumF n (fun k => gridStep z k * (q i * q j * ((indLe i k - indLe j k) * (indLe i k - indLe j k)))))) := by
      apply sumF_congr; intro i
      apply sumF_congr; intro j
      rw [absRat_grid_eq_sum z hz i j, ← sumF_mul_left]
      apply sumF_congr; intro k; grind
    rw [hrewrite]
    have hswap1 : sumF (n + 1) (fun i => sumF (n + 1) (fun j => sumF n (fun k => gridStep z k * (q i * q j * ((indLe i k - indLe j k) * (indLe i k - indLe j k)))))) =
        sumF n (fun k => sumF (n + 1) (fun i => sumF (n + 1) (fun j => gridStep z k * (q i * q j * ((indLe i k - indLe j k) * (indLe i k - indLe j k)))))) := by
      have hinner : ∀ i, sumF (n + 1) (fun j => sumF n (fun k => gridStep z k * (q i * q j * ((indLe i k - indLe j k) * (indLe i k - indLe j k))))) =
          sumF n (fun k => sumF (n + 1) (fun j => gridStep z k * (q i * q j * ((indLe i k - indLe j k) * (indLe i k - indLe j k))))) := by
        intro i; rw [sumF_swap]
      rw [sumF_congr (n + 1) _ _ hinner, sumF_swap]
    rw [hswap1]
    apply sumF_congr; intro k
    have hpull : sumF (n + 1) (fun i => sumF (n + 1) (fun j => gridStep z k * (q i * q j * ((indLe i k - indLe j k) * (indLe i k - indLe j k))))) =
        gridStep z k * sumF (n + 1) (fun i => sumF (n + 1) (fun j =>
          (q i * indLe i k) * q j + q i * (q j * indLe j k) - 2 * (q i * indLe i k) * (q j * indLe j k))) := by
      rw [← sumF_mul_left]
      apply sumF_congr; intro i
      rw [← sumF_mul_left]
      apply sumF_congr; intro j
      have hi2 := indLe_sq i k
      have hj2 := indLe_sq j k
      grind
    rw [hpull]
    congr 1
    have hrow : ∀ i, sumF (n + 1) (fun j =>
        (q i * indLe i k) * q j + q i * (q j * indLe j k) - 2 * (q i * indLe i k) * (q j * indLe j k)) =
        (q i * indLe i k) + q i * gridCdf q k - 2 * (q i * indLe i k) * gridCdf q k := by
      intro i
      rw [sumF_sub, sumF_add, sumF_mul_left, hq, sumF_mul_left, sumF_mul_left]
      unfold gridCdf; grind
    rw [sumF_congr (n + 1) _ _ hrow, sumF_sub, sumF_add, sumF_mul_right, hq]
    have hm : sumF (n + 1) (fun i => 2 * (q i * indLe i k) * gridCdf q k) =
        2 * (gridCdf q k * gridCdf q k) := by
      have hc : sumF (n + 1) (fun i => 2 * (q i * indLe i k) * gridCdf q k) =
          sumF (n + 1) (fun i => (2 * gridCdf q k) * (q i * indLe i k)) := by
        apply sumF_congr; intro i; grind
      rw [hc, sumF_mul_left]
      unfold gridCdf; grind
    rw [hm]
    unfold gridCdf; grind
  rw [h1, h2]
  have hhalf : (1 / 2 : Rat) * sumF n (fun k => gridStep z k * (2 * gridCdf q k - 2 * (gridCdf q k * gridCdf q k))) =
      sumF n (fun k => (1 / 2 : Rat) * (gridStep z k * (2 * gridCdf q k - 2 * (gridCdf q k * gridCdf q k)))) :=
    (sumF_mul_left n (1 / 2 : Rat) _).symm
  rw [hhalf, ← sumF_sub]
  apply sumF_congr; intro k
  have hr2 := indLe_sq r k
  grind

/-! ## Expected excess and strict propriety -/

/-- Expected squared-CDF term under `p` splits into excess `(F_q - F_p)^2` plus Bayes term. -/
private theorem expected_crps_decomp {n : Nat} (z p q : Fin (n + 1) → Rat)
    (hp : sumF (n + 1) p = 1) :
    expectedCrps z p q =
      sumF n (fun k => gridStep z k * ((gridCdf q k - gridCdf p k) * (gridCdf q k - gridCdf p k))) +
        sumF n (fun k => gridStep z k * (gridCdf p k * (1 - gridCdf p k))) := by
  unfold expectedCrps crpsInt
  have hpull_outer : sumF (n + 1) (fun r => p r * sumF n (fun k => gridStep z k * ((gridCdf q k - indLe r k) * (gridCdf q k - indLe r k)))) =
      sumF (n + 1) (fun r => sumF n (fun k => p r * (gridStep z k * ((gridCdf q k - indLe r k) * (gridCdf q k - indLe r k))))) := by
    apply sumF_congr; intro r; rw [sumF_mul_left]
  rw [hpull_outer, sumF_swap]
  have hterm : ∀ k : Fin n,
      sumF (n + 1) (fun r => p r * (gridStep z k * ((gridCdf q k - indLe r k) * (gridCdf q k - indLe r k)))) =
        gridStep z k * ((gridCdf q k - gridCdf p k) * (gridCdf q k - gridCdf p k)) +
          gridStep z k * (gridCdf p k * (1 - gridCdf p k)) := by
    intro k
    have hpull : sumF (n + 1) (fun r => p r * (gridStep z k * ((gridCdf q k - indLe r k) * (gridCdf q k - indLe r k)))) =
        gridStep z k * sumF (n + 1) (fun r =>
          p r * (gridCdf q k * gridCdf q k) - 2 * gridCdf q k * (p r * indLe r k) + p r * indLe r k) := by
      rw [← sumF_mul_left]
      apply sumF_congr; intro r
      have hr2 := indLe_sq r k
      grind
    rw [hpull, sumF_add, sumF_sub, sumF_mul_right, hp, sumF_mul_left]
    unfold gridCdf; grind
  rw [sumF_congr n _ _ hterm, sumF_add]

/-- **Theorem 2 (Exact CRPS Expected Excess).** -/
theorem grid_crps_expected_excess {n : Nat} (z p q : Fin (n + 1) → Rat)
    (hp : sumF (n + 1) p = 1) :
    expectedCrps z p q - expectedCrps z p p =
      sumF n (fun k => gridStep z k * ((gridCdf q k - gridCdf p k) * (gridCdf q k - gridCdf p k))) := by
  rw [expected_crps_decomp z p q hp, expected_crps_decomp z p p hp]
  have hpp : sumF n (fun k => gridStep z k * ((gridCdf p k - gridCdf p k) * (gridCdf p k - gridCdf p k))) = 0 := by
    rw [sumF_congr n _ (fun _ => (0 : Rat)) (fun k => by grind), sumF_const]; grind
  rw [hpp]
  grind

private theorem sumF_eq_val : ∀ {m : Nat} (f : Fin m → Rat) (j0 : Fin m),
    sumF m (fun i => if i.val = j0.val then f i else 0) = f j0
  | 0, _, j0 => j0.elim0
  | m + 1, f, j0 => by
    rw [sumF]
    cases j0 using Fin.cases with
    | zero =>
      have htail : sumF m (fun i => if i.succ.val = (0 : Fin (m + 1)).val then f i.succ else 0) = 0 := by
        rw [sumF_congr m _ (fun _ => (0 : Rat)) (fun i => by simp [Fin.val_succ]), sumF_const]; grind
      rw [htail]
      simp [Fin.val_zero]; grind
    | succ j' =>
      have hhead : (if (0 : Fin (m + 1)).val = j'.succ.val then f 0 else 0) = 0 := by
        simp [Fin.val_succ]
      have htail : sumF m (fun i => if i.succ.val = j'.succ.val then f i.succ else 0) =
          sumF m (fun i => if i.val = j'.val then f i.succ else 0) := by
        apply sumF_congr; intro i; simp [Fin.val_succ]
      rw [hhead, htail, sumF_eq_val (fun i => f i.succ) j']; grind

/-- Equal CDFs at all interior knots plus equal total mass imply identical point masses. -/
theorem cdf_eq_imp_eq {n : Nat} (p q : Fin (n + 1) → Rat)
    (hp : sumF (n + 1) p = 1) (hq : sumF (n + 1) q = 1)
    (hcdf : ∀ k : Fin n, gridCdf q k = gridCdf p k) :
    ∀ j : Fin (n + 1), q j = p j := by
  have hprefix : ∀ (m : Nat) (hm : m ≤ n),
      sumF (n + 1) (fun j => if j.val < m then q j else 0) =
        sumF (n + 1) (fun j => if j.val < m then p j else 0) := by
    intro m hm
    cases m with
    | zero =>
      have h0 : ∀ f : Fin (n + 1) → Rat, sumF (n + 1) (fun j => if j.val < 0 then f j else 0) = 0 := by
        intro f
        rw [sumF_congr (n + 1) _ (fun _ => (0 : Rat)) (fun j => by simp), sumF_const]; grind
      rw [h0 q, h0 p]
    | succ m' =>
      have hk : m' < n := hm
      have heq := hcdf ⟨m', hk⟩
      unfold gridCdf indLe at heq
      have hcongr : ∀ f : Fin (n + 1) → Rat,
          sumF (n + 1) (fun j => if j.val < m' + 1 then f j else 0) =
            sumF (n + 1) (fun j => f j * if j.val ≤ m' then (1 : Rat) else 0) := by
        intro f
        apply sumF_congr; intro j
        by_cases hlt : j.val < m' + 1
        · have hle : j.val ≤ m' := by omega
          simp [hlt, hle]
        · have hle : ¬ (j.val ≤ m') := by omega
          simp [hlt, hle]
      rw [hcongr q, hcongr p, heq]
  intro j
  have hdiff_split : ∀ (f : Fin (n + 1) → Rat) (m : Nat),
      sumF (n + 1) (fun i => if i.val < m + 1 then f i else 0) -
        sumF (n + 1) (fun i => if i.val < m then f i else 0) =
          sumF (n + 1) (fun i => if i.val = m then f i else 0) := by
    intro f m
    rw [← sumF_sub]
    apply sumF_congr; intro i
    by_cases he : i.val = m
    · have h1 : i.val < m + 1 := by omega
      have h2 : ¬ (i.val < m) := by omega
      simp [he, h1, h2]; grind
    · by_cases hlt : i.val < m
      · have h1 : i.val < m + 1 := by omega
        simp [he, hlt, h1]; grind
      · have h1 : ¬ (i.val < m + 1) := by omega
        simp [he, hlt, h1]; grind
  by_cases hj : j.val < n
  · have h1 := hprefix (j.val + 1) hj
    have h0 := hprefix j.val (by omega)
    have hdq := hdiff_split q j.val
    have hdp := hdiff_split p j.val
    have hq_eq : sumF (n + 1) (fun i => if i.val = j.val then q i else 0) = q j := sumF_eq_val q j
    have hp_eq : sumF (n + 1) (fun i => if i.val = j.val then p i else 0) = p j := sumF_eq_val p j
    grind
  · have hj_last : j.val = n := by omega
    have hn := hprefix n (Nat.le_refl n)
    have hlast_split : ∀ f : Fin (n + 1) → Rat,
        sumF (n + 1) f - sumF (n + 1) (fun i => if i.val < n then f i else 0) =
          sumF (n + 1) (fun i => if i.val = n then f i else 0) := by
      intro f
      rw [← sumF_sub]
      apply sumF_congr; intro i
      have hi : i.val < n + 1 := i.isLt
      by_cases he : i.val = n
      · have h2 : ¬ (i.val < n) := by omega
        simp [he, h2]; grind
      · have h2 : i.val < n := by omega
        simp [he, h2]; grind
    have hq_eq : sumF (n + 1) (fun i => if i.val = j.val then q i else 0) = q j := sumF_eq_val q j
    have hp_eq : sumF (n + 1) (fun i => if i.val = j.val then p i else 0) = p j := sumF_eq_val p j
    rw [hj_last] at hq_eq hp_eq
    have hqs := hlast_split q
    have hps := hlast_split p
    grind

/-- **Theorem 3 (Strict Propriety of Finite-Grid CRPS).** -/
theorem grid_crps_strictly_proper {n : Nat} (z p q : Fin (n + 1) → Rat)
    (hz : ∀ k : Fin n, 0 < gridStep z k)
    (hp : sumF (n + 1) p = 1) (hq : sumF (n + 1) q = 1) :
    expectedCrps z p p ≤ expectedCrps z p q ∧
      (expectedCrps z p q = expectedCrps z p p ↔ ∀ j : Fin (n + 1), q j = p j) := by
  have hex := grid_crps_expected_excess z p q hp
  have hnonneg : 0 ≤ sumF n (fun k => gridStep z k * ((gridCdf q k - gridCdf p k) * (gridCdf q k - gridCdf p k))) := by
    apply sumF_nonneg; intro k
    have hk : 0 ≤ gridStep z k := by have := hz k; grind
    exact Rat.mul_nonneg hk (sq_nonneg' _)
  constructor
  · grind
  · constructor
    · intro heq
      have hzero : sumF n (fun k => gridStep z k * ((gridCdf q k - gridCdf p k) * (gridCdf q k - gridCdf p k))) = 0 := by grind
      have hterms := (sumF_eq_zero_iff n _ (fun k => Rat.mul_nonneg (by have := hz k; grind) (sq_nonneg' _))).mp hzero
      have hcdf : ∀ k : Fin n, gridCdf q k = gridCdf p k := by
        intro k
        have htk := hterms k
        have hkpos := hz k
        have hsq : (gridCdf q k - gridCdf p k) * (gridCdf q k - gridCdf p k) = 0 := by
          cases Rat.mul_eq_zero.mp htk with
          | inl h0 => exfalso; grind
          | inr hsq => exact hsq
        have hdiff := sq_eq_zero' _ hsq
        grind
      exact cdf_eq_imp_eq p q hp hq hcdf
    · intro hqp
      have hfq : q = p := funext hqp
      subst hfq
      rfl

/-- **Theorem 4 (Same-Mean Separation).** If `q ≠ p` shares the exact same conditional mean
    `gridMean z q = gridMean z p`, mean-only summaries tie while CRPS strictly prefers `p`. -/
theorem same_mean_crps_strictly_separates {n : Nat} (z p q : Fin (n + 1) → Rat)
    (hz : ∀ k : Fin n, 0 < gridStep z k)
    (hp : sumF (n + 1) p = 1) (hq : sumF (n + 1) q = 1)
    (hmean : gridMean z q = gridMean z p)
    (hne : ∃ j : Fin (n + 1), q j ≠ p j) :
    gridMean z q = gridMean z p ∧ expectedCrps z p p < expectedCrps z p q := by
  have hsp := grid_crps_strictly_proper z p q hz hp hq
  refine ⟨hmean, ?_⟩
  have hne_eq : expectedCrps z p q ≠ expectedCrps z p p := by
    intro heq
    have hsame := hsp.2.mp heq
    rcases hne with ⟨j, hj⟩
    exact hj (hsame j)
  have hle := hsp.1
  grind

/-- **Theorem 5 (Single-Rating Unbiased Risk Estimation Over Any Finite Joint Law).**
    For any finite joint scenario weights `w : Fin S → Rat` and single-rating draws
    `R : Fin S → Fin M → Fin (n + 1)` whose item marginals equal `p m`,
    the expected empirical single-rating average CRPS across the `M` items equals
    the mean expected CRPS `(1 / M) ∑_m expectedCrps z (p m) (q m)`. -/
theorem crps_single_rating_unbiased {S M n : Nat} (_hM : 0 < M) (z : Fin (n + 1) → Rat)
    (w : Fin S → Rat) (R : Fin S → Fin M → Fin (n + 1))
    (p q : Fin M → Fin (n + 1) → Rat)
    (hmarg : ∀ (m : Fin M) (r : Fin (n + 1)),
      sumF S (fun s => if R s m = r then w s else 0) = p m r) :
    sumF S (fun s => w s * ((1 / (M : Rat)) * sumF M (fun m => crpsInt z (q m) (R s m)))) =
      (1 / (M : Rat)) * sumF M (fun m => expectedCrps z (p m) (q m)) := by
  have hlhs1 :
      sumF S (fun s => w s * ((1 / (M : Rat)) * sumF M (fun m => crpsInt z (q m) (R s m)))) =
        sumF S (fun s => (1 / (M : Rat)) * sumF M (fun m => w s * crpsInt z (q m) (R s m))) := by
    apply sumF_congr; intro s
    have hmul := sumF_mul_left M (w s) (fun m => crpsInt z (q m) (R s m))
    grind
  rw [hlhs1, sumF_mul_left S (1 / (M : Rat)), sumF_swap]
  congr 1
  apply sumF_congr; intro m
  unfold expectedCrps
  have hitem :
      sumF (n + 1) (fun r => p m r * crpsInt z (q m) r) =
        sumF (n + 1) (fun r => sumF S (fun s => if R s m = r then w s * crpsInt z (q m) r else 0)) := by
    apply sumF_congr; intro r
    rw [← hmarg m r, ← sumF_mul_right]
    apply sumF_congr; intro s
    by_cases h : R s m = r <;> simp [h]
  rw [hitem, sumF_swap]
  apply sumF_congr; intro s
  have hpick :
      sumF (n + 1) (fun r => if R s m = r then w s * crpsInt z (q m) r else 0) =
        sumF (n + 1) (fun r => if r.val = (R s m).val then w s * crpsInt z (q m) r else 0) := by
    apply sumF_congr; intro r
    by_cases h : R s m = r
    · have hv : r.val = (R s m).val := congrArg Fin.val h.symm
      simp [h, hv]
    · have hv : r.val ≠ (R s m).val := fun hval => h (Fin.ext hval.symm)
      simp [h, hv]
  rw [hpick, sumF_eq_val (fun r => w s * crpsInt z (q m) r) (R s m)]

/-! ## Concrete exact-rational witnesses on `[-50, +50]` -/

def z3 (i : Fin 3) : Rat :=
  if i.val = 0 then -50 else if i.val = 1 then 0 else 50

def pBimodal3 (i : Fin 3) : Rat :=
  if i.val = 0 then 1 / 2 else if i.val = 1 then 0 else 1 / 2

def qPointMean3 (i : Fin 3) : Rat :=
  if i.val = 0 then 0 else if i.val = 1 then 1 else 0

/-- Witness 1 (Pavlick-scale bimodal vs point mass at mean `0`):
    identical means (`0`), CRPS is `25` for `pBimodal3` vs `50` for `qPointMean3`. -/
theorem witness_bimodal_vs_point_mass :
    gridMean z3 pBimodal3 = 0 ∧
    gridMean z3 qPointMean3 = 0 ∧
    expectedCrps z3 pBimodal3 pBimodal3 = 25 ∧
    expectedCrps z3 pBimodal3 qPointMean3 = 50 ∧
    expectedCrps z3 pBimodal3 pBimodal3 < expectedCrps z3 pBimodal3 qPointMean3 := by
  simp only [gridMean, expectedCrps, crpsInt, gridStep, gridCdf, indLe,
    sumF.eq_2, sumF.eq_1, Fin.val_succ, Fin.val_zero, Fin.val_castSucc,
    z3, pBimodal3, qPointMean3]
  grind

def z5 (i : Fin 5) : Rat :=
  if i.val = 0 then -50
  else if i.val = 1 then -25
  else if i.val = 2 then 0
  else if i.val = 3 then 25
  else 50

def pSharp5 (i : Fin 5) : Rat :=
  if i.val = 0 then 1 / 8
  else if i.val = 1 then 0
  else if i.val = 2 then 3 / 4
  else if i.val = 3 then 0
  else 1 / 8

def qSpread5 (i : Fin 5) : Rat :=
  if i.val = 0 then 0
  else if i.val = 1 then 1 / 2
  else if i.val = 2 then 0
  else if i.val = 3 then 1 / 2
  else 0

def gridVar {n : Nat} (z p : Fin (n + 1) → Rat) : Rat :=
  let mu := gridMean z p
  sumF (n + 1) (fun j => p j * ((z j - mu) * (z j - mu)))

/-- Witness 2 (Same mean `0` AND same variance `625`, different shape on `[-50, +50]`):
    any mean-and-variance-only summary (like a Gaussian) ties `pSharp5` and `qSpread5`,
    whereas CRPS strictly separates them (`125/16 = 7.8125` excess). -/
theorem witness_same_mean_and_var_shape :
    gridMean z5 pSharp5 = 0 ∧
    gridMean z5 qSpread5 = 0 ∧
    gridVar z5 pSharp5 = 625 ∧
    gridVar z5 qSpread5 = 625 ∧
    expectedCrps z5 pSharp5 qSpread5 - expectedCrps z5 pSharp5 pSharp5 = 125 / 16 ∧
    expectedCrps z5 pSharp5 pSharp5 < expectedCrps z5 pSharp5 qSpread5 := by
  simp only [gridVar, gridMean, expectedCrps, crpsInt, gridStep, gridCdf, indLe,
    sumF.eq_2, sumF.eq_1, Fin.val_succ, Fin.val_zero, Fin.val_castSucc,
    z5, pSharp5, qSpread5]
  grind

end CrpsProper
