import Mathlib

/-!
# Experiment 76: single-label L1 is improper; Brier is strictly proper (finite simplex)

For a truth `p` and forecast `q` on a finite label set, with one-hot outcome `e_Y`:
1. `E_{Y~p} Σ_k |q_k - 1[Y=k]| = 1 + Σ_k q_k (1 - 2 p_k)` (= `2 (1 - ⟨p, q⟩)`).
2. Over the simplex this is minimized at the vertex `e_m` for `m ∈ argmax p`, strictly when the
   maximum is unique; so the truthful forecast loses to its argmax whenever `p` is not a vertex.
3. `E_{Y~p} Σ_k (q_k - 1[Y=k])² = Σ_k (q_k - p_k)² + Σ_k p_k (1 - p_k)`, so Brier is strictly proper.
-/

open Finset BigOperators

namespace SingleLabelL1

variable {ι : Type*} [Fintype ι] [DecidableEq ι]

/-- One-hot vector of label `y`. -/
def oneHot (y : ι) : ι → ℝ := fun k => if k = y then 1 else 0

/-- Expected single-label L1 loss of forecast `q` when labels follow `p`. -/
noncomputable def eL1 (p q : ι → ℝ) : ℝ := ∑ y, p y * ∑ k, |q k - oneHot y k|

/-- Expected single-label Brier score. -/
noncomputable def eBrier (p q : ι → ℝ) : ℝ := ∑ y, p y * ∑ k, (q k - oneHot y k) ^ 2

/-- Per-label L1: `Σ_k |q_k - 1[y=k]| = 2 (1 - q_y)` on the simplex. -/
theorem l1_oneHot (q : ι → ℝ) (hq0 : ∀ k, 0 ≤ q k) (hq1 : ∀ k, q k ≤ 1) (hsq : ∑ k, q k = 1)
    (y : ι) : ∑ k, |q k - oneHot y k| = 2 * (1 - q y) := by
  have hterm : ∀ k, |q k - oneHot y k| = q k + (if k = y then 1 - 2 * q k else 0) := by
    intro k
    unfold oneHot
    split_ifs with h
    · rw [abs_of_nonpos (by linarith [hq1 k])]; ring
    · simp [abs_of_nonneg (hq0 k)]
  rw [Finset.sum_congr rfl (fun k _ => hterm k), Finset.sum_add_distrib, hsq,
    Finset.sum_ite_eq' Finset.univ y (fun k => 1 - 2 * q k)]
  simp; ring

/-- **Identity 1.** `E_{Y~p} Σ_k |q_k - 1[Y=k]| = 1 + Σ_k q_k (1 - 2 p_k)`. -/
theorem eL1_identity (p q : ι → ℝ) (hsp : ∑ y, p y = 1) (hq0 : ∀ k, 0 ≤ q k)
    (hq1 : ∀ k, q k ≤ 1) (hsq : ∑ k, q k = 1) :
    eL1 p q = 1 + ∑ k, q k * (1 - 2 * p k) := by
  unfold eL1
  simp_rw [l1_oneHot q hq0 hq1 hsq]
  have h1 : ∑ y, p y * (2 * (1 - q y)) = 2 * ∑ y, p y - 2 * ∑ y, p y * q y := by
    rw [Finset.mul_sum, Finset.mul_sum, ← Finset.sum_sub_distrib]
    exact Finset.sum_congr rfl (fun y _ => by ring)
  have h2 : ∑ k, q k * (1 - 2 * p k) = ∑ k, q k - 2 * ∑ k, p k * q k := by
    rw [Finset.mul_sum, ← Finset.sum_sub_distrib]
    exact Finset.sum_congr rfl (fun k _ => by ring)
  rw [h1, h2, hsp, hsq]; ring

/-- Equivalent form `2 (1 - ⟨p, q⟩)`. -/
theorem eL1_eq (p q : ι → ℝ) (hsp : ∑ y, p y = 1) (hq0 : ∀ k, 0 ≤ q k)
    (hq1 : ∀ k, q k ≤ 1) (hsq : ∑ k, q k = 1) :
    eL1 p q = 2 * (1 - ∑ k, p k * q k) := by
  unfold eL1
  simp_rw [l1_oneHot q hq0 hq1 hsq]
  rw [show ∑ y, p y * (2 * (1 - q y)) = 2 * ∑ y, p y - 2 * ∑ y, p y * q y by
    rw [Finset.mul_sum, Finset.mul_sum, ← Finset.sum_sub_distrib]
    exact Finset.sum_congr rfl (fun y _ => by ring), hsp]
  ring

omit [DecidableEq ι] in
theorem inner_le_max (p q : ι → ℝ) (m : ι) (hmax : ∀ k, p k ≤ p m) (hq0 : ∀ k, 0 ≤ q k)
    (hsq : ∑ k, q k = 1) : ∑ k, p k * q k ≤ p m := by
  calc ∑ k, p k * q k ≤ ∑ k, p m * q k :=
        Finset.sum_le_sum (fun k _ => mul_le_mul_of_nonneg_right (hmax k) (hq0 k))
    _ = p m := by rw [← Finset.mul_sum, hsq, mul_one]

theorem oneHot_simplex (m : ι) :
    (∀ k, 0 ≤ oneHot m k) ∧ (∀ k, oneHot m k ≤ 1) ∧ ∑ k, oneHot m k = 1 := by
  refine ⟨fun k => ?_, fun k => ?_, ?_⟩
  · unfold oneHot; split_ifs <;> norm_num
  · unfold oneHot; split_ifs <;> norm_num
  · unfold oneHot; simp

/-- **Minimizer.** The argmax vertex minimizes expected single-label L1 over the simplex. -/
theorem eL1_vertex_le (p q : ι → ℝ) (hsp : ∑ y, p y = 1) (m : ι) (hmax : ∀ k, p k ≤ p m)
    (hq0 : ∀ k, 0 ≤ q k) (hq1 : ∀ k, q k ≤ 1) (hsq : ∑ k, q k = 1) :
    eL1 p (oneHot m) ≤ eL1 p q := by
  obtain ⟨h0, h1, hs⟩ := oneHot_simplex m
  rw [eL1_eq p q hsp hq0 hq1 hsq, eL1_eq p _ hsp h0 h1 hs]
  have hv : ∑ k, p k * oneHot m k = p m := by unfold oneHot; simp
  rw [hv]
  nlinarith [inner_le_max p q m hmax hq0 hsq]

/-- **Strict minimizer.** With a unique maximum at `m`, every other simplex forecast is strictly
worse than the vertex `e_m`. -/
theorem eL1_vertex_lt (p q : ι → ℝ) (hsp : ∑ y, p y = 1) (m : ι)
    (hmax : ∀ k, k ≠ m → p k < p m) (hq0 : ∀ k, 0 ≤ q k) (hq1 : ∀ k, q k ≤ 1)
    (hsq : ∑ k, q k = 1) (hne : q ≠ oneHot m) :
    eL1 p (oneHot m) < eL1 p q := by
  obtain ⟨h0, h1, hs⟩ := oneHot_simplex m
  rw [eL1_eq p q hsp hq0 hq1 hsq, eL1_eq p _ hsp h0 h1 hs]
  have hv : ∑ k, p k * oneHot m k = p m := by unfold oneHot; simp
  rw [hv]
  -- some label other than m carries positive mass
  obtain ⟨k0, hk0m, hk0⟩ : ∃ k, k ≠ m ∧ 0 < q k := by
    by_contra hcon
    simp only [not_exists, not_and, not_lt] at hcon
    have hz : ∀ k, k ≠ m → q k = 0 := fun k hk => le_antisymm (hcon k hk) (hq0 k)
    have hqm : q m = 1 := by
      rw [← hsq, Finset.sum_eq_single m (fun k _ hk => hz k hk) (by simp)]
    apply hne
    funext k
    unfold oneHot
    split_ifs with h
    · rw [h, hqm]
    · exact hz k h
  have hle : ∀ k ∈ (Finset.univ : Finset ι), p k * q k ≤ p m * q k := by
    intro k _
    by_cases hk : k = m
    · rw [hk]
    · exact mul_le_mul_of_nonneg_right (le_of_lt (hmax k hk)) (hq0 k)
  have hlt : ∑ k, p k * q k < ∑ k, p m * q k :=
    Finset.sum_lt_sum hle ⟨k0, Finset.mem_univ _, mul_lt_mul_of_pos_right (hmax k0 hk0m) hk0⟩
  rw [← Finset.mul_sum, hsq, mul_one] at hlt
  linarith

/-- **Single-label L1 is improper.** If `p` lies in the simplex, has a unique maximum at `m` and is
not the vertex `e_m`, the truthful forecast `p` is strictly beaten by its argmax one-hot. -/
theorem eL1_improper (p : ι → ℝ) (hp0 : ∀ k, 0 ≤ p k) (hp1 : ∀ k, p k ≤ 1)
    (hsp : ∑ y, p y = 1) (m : ι) (hmax : ∀ k, k ≠ m → p k < p m) (hne : p ≠ oneHot m) :
    eL1 p (oneHot m) < eL1 p p :=
  eL1_vertex_lt p p hsp m hmax hp0 hp1 hsp hne

/-- Per-label Brier: `Σ_k (q_k - 1[y=k])² = Σ_k q_k² + 1 - 2 q_y`. -/
theorem brier_oneHot (q : ι → ℝ) (y : ι) :
    ∑ k, (q k - oneHot y k) ^ 2 = ∑ k, q k ^ 2 + 1 - 2 * q y := by
  have hterm : ∀ k, (q k - oneHot y k) ^ 2 = q k ^ 2 + (if k = y then 1 - 2 * q k else 0) := by
    intro k; unfold oneHot; split_ifs <;> ring
  rw [Finset.sum_congr rfl (fun k _ => hterm k), Finset.sum_add_distrib,
    Finset.sum_ite_eq' Finset.univ y (fun k => 1 - 2 * q k)]
  simp; ring

/-- **Identity 3 (Brier decomposition).** -/
theorem eBrier_identity (p q : ι → ℝ) (hsp : ∑ y, p y = 1) :
    eBrier p q = ∑ k, (q k - p k) ^ 2 + ∑ k, p k * (1 - p k) := by
  unfold eBrier
  simp_rw [brier_oneHot q]
  have lhs : ∑ y, p y * (∑ k, q k ^ 2 + 1 - 2 * q y)
      = (∑ k, q k ^ 2 + 1) * ∑ y, p y - 2 * ∑ y, p y * q y := by
    rw [Finset.mul_sum, Finset.mul_sum, ← Finset.sum_sub_distrib]
    exact Finset.sum_congr rfl (fun y _ => by ring)
  have rhs : ∑ k, (q k - p k) ^ 2 + ∑ k, p k * (1 - p k)
      = ∑ k, q k ^ 2 - 2 * ∑ k, p k * q k + ∑ k, p k := by
    rw [Finset.mul_sum, ← Finset.sum_add_distrib, ← Finset.sum_sub_distrib, ← Finset.sum_add_distrib]
    exact Finset.sum_congr rfl (fun k _ => by ring)
  rw [lhs, rhs, hsp]; ring

/-- **Brier is strictly proper** on any finite label set. -/
theorem eBrier_strictly_proper (p q : ι → ℝ) (hsp : ∑ y, p y = 1) (hne : q ≠ p) :
    eBrier p p < eBrier p q := by
  rw [eBrier_identity p q hsp, eBrier_identity p p hsp]
  obtain ⟨k0, hk0⟩ := Function.ne_iff.1 hne
  have hpos : 0 < ∑ k, (q k - p k) ^ 2 :=
    Finset.sum_pos' (fun k _ => sq_nonneg _)
      ⟨k0, Finset.mem_univ _, by have : q k0 - p k0 ≠ 0 := sub_ne_zero.2 hk0; positivity⟩
  simp only [sub_self, ne_eq, OfNat.ofNat_ne_zero, not_false_eq_true, zero_pow, Finset.sum_const_zero,
    zero_add]
  linarith

/-- Concrete instance used in the README: `p = (1/2, 3/10, 1/5)`: truthful E L1 = 31/25 > 1 = E L1 of
the argmax vertex, while truthful Brier is strictly better than the vertex. -/
theorem instance_l1_vs_brier :
    let p : Fin 3 → ℝ := ![1/2, 3/10, 1/5]
    eL1 p (oneHot 0) < eL1 p p ∧ eBrier p p < eBrier p (oneHot 0) := by
  intro p
  constructor
  · apply eL1_improper
    · intro k; fin_cases k <;> simp [p] <;> norm_num
    · intro k; fin_cases k <;> simp [p] <;> norm_num
    · simp [p, Fin.sum_univ_three]; norm_num
    · intro k hk; fin_cases k <;> simp_all [p] <;> norm_num
    · intro h; have := congrFun h 0; simp [p, oneHot] at this
  · apply eBrier_strictly_proper
    · simp [p, Fin.sum_univ_three]; norm_num
    · intro h; have := congrFun h 0; simp [p, oneHot] at this

end SingleLabelL1
