import Mathlib.Tactic

/-!
# Experiment 127A: Lean 4.36.0 Single-Rating Empirical Risk Unbiasedness,
General-K Pair-L1 RPS Self-Uncertainty Identity, and 1-Rating Impossibility

Proves 7 core declarations (complete proofs, core axioms only):
1. `single_rating_emp_risk_unbiased`: For M items and independent single-rating draws
   `Y_i ~ p_i`, the expected empirical risk equals the true M-item deployed risk.
2. `abs_sub_eq_sum_indCdf_xor`: For any `y1, y2 : Fin (K + 1)`,
   `|y1 - y2| = sum_c (indCdf y1 c * (1 - indCdf y2 c) + indCdf y2 c * (1 - indCdf y1 c))`.
3. `pair_l1_gap_unbiased_for_self_uncertainty`: For all `K >= 1`,
   `E[|Y1 - Y2| / (2 * K)] = U_RPS(p)` under i.i.d. draws `Y1, Y2 ~ p`.
4. `pair_l1_eq_two_rater_bessel`: Pointwise equivalence
   `|y1 - y2| / (2 * K) = 2 * U_RPS(empHist2 y1 y2)` on `(Fin (K + 1))^2`.
5. `single_rating_expectation_affine`: Any 1-rating estimator has affine expectation on mixtures.
6. `no_single_rating_unbiased_rps_uncertainty`: For every `K >= 1`, no 1-rating estimator
   can be unbiased for `U_RPS(p)` over the probability simplex.
7. `pair_rps_witness_k4`: Exact rational witness for `K_paper = 4` (`Fin 4`, uniform `p`).
-/

open Finset

namespace SingleRatingPairRPS127

noncomputable section

def cdf {K : ℕ} (p : Fin (K + 1) → ℝ) (c : Fin K) : ℝ :=
  ∑ k : Fin (K + 1), if k.val ≤ c.val then p k else 0

def indCdf {K : ℕ} (y : Fin (K + 1)) (c : Fin K) : ℝ :=
  if y.val ≤ c.val then 1 else 0

def rpsSingle {K : ℕ} (q : Fin (K + 1) → ℝ) (y : Fin (K + 1)) : ℝ :=
  (∑ c : Fin K, (cdf q c - indCdf y c) ^ 2) / (K : ℝ)

def expectedRPS {K : ℕ} (q p : Fin (K + 1) → ℝ) : ℝ :=
  ∑ y : Fin (K + 1), p y * rpsSingle q y

def empHist2 {K : ℕ} (y1 y2 : Fin (K + 1)) : Fin (K + 1) → ℝ :=
  fun k => (if k = y1 then (1 / 2 : ℝ) else 0) + (if k = y2 then (1 / 2 : ℝ) else 0)

lemma sum_mul_indCdf {K : ℕ} (p : Fin (K + 1) → ℝ) (c : Fin K) :
    ∑ y : Fin (K + 1), p y * indCdf y c = cdf p c := by
  unfold cdf indCdf
  refine Finset.sum_congr rfl (fun y _ => ?_)
  split_ifs <;> ring

lemma indCdf_sq {K : ℕ} (y : Fin (K + 1)) (c : Fin K) :
    (indCdf y c) ^ 2 = indCdf y c := by
  unfold indCdf
  split_ifs <;> norm_num

lemma expectedRPS_self_eq {K : ℕ} (p : Fin (K + 1) → ℝ)
    (hp : ∑ y : Fin (K + 1), p y = 1) :
    expectedRPS p p = (∑ c : Fin K, cdf p c * (1 - cdf p c)) / (K : ℝ) := by
  unfold expectedRPS rpsSingle
  have hrew :
      ∑ y : Fin (K + 1), p y * ((∑ c : Fin K, (cdf p c - indCdf y c) ^ 2) / (K : ℝ)) =
      (∑ c : Fin K, ∑ y : Fin (K + 1), p y * (cdf p c - indCdf y c) ^ 2) / (K : ℝ) := by
    have h1 : ∀ y : Fin (K + 1),
        p y * ((∑ c : Fin K, (cdf p c - indCdf y c) ^ 2) / (K : ℝ)) =
        (∑ c : Fin K, p y * (cdf p c - indCdf y c) ^ 2) / (K : ℝ) := by
      intro y
      rw [mul_div_assoc', Finset.mul_sum]
    simp_rw [h1, ← Finset.sum_div]
    rw [Finset.sum_comm]
  rw [hrew]
  congr 1
  refine Finset.sum_congr rfl (fun c _ => ?_)
  have hterm : ∀ y : Fin (K + 1),
      p y * (cdf p c - indCdf y c) ^ 2 =
      p y * (cdf p c) ^ 2 + (1 - 2 * cdf p c) * (p y * indCdf y c) := by
    intro y
    have hsq := indCdf_sq y c
    calc p y * (cdf p c - indCdf y c) ^ 2
        = p y * ((cdf p c) ^ 2 - 2 * cdf p c * indCdf y c + (indCdf y c) ^ 2) := by ring
      _ = p y * ((cdf p c) ^ 2 - 2 * cdf p c * indCdf y c + indCdf y c) := by rw [hsq]
      _ = p y * (cdf p c) ^ 2 + (1 - 2 * cdf p c) * (p y * indCdf y c) := by ring
  simp_rw [hterm, Finset.sum_add_distrib, ← Finset.sum_mul, ← Finset.mul_sum, hp, sum_mul_indCdf]
  ring

/-- Declaration 1: Unbiasedness of single-rating empirical risk over M independent items. -/
theorem single_rating_emp_risk_unbiased {M K : ℕ}
    (p q : Fin M → Fin K → ℝ) (S : (Fin K → ℝ) → Fin K → ℝ)
    (hp : ∀ i : Fin M, ∑ y : Fin K, p i y = 1) :
    ∑ Y : (Fin M → Fin K), (∏ i : Fin M, p i (Y i)) *
        ((∑ i : Fin M, S (q i) (Y i)) / (M : ℝ)) =
    (∑ i : Fin M, ∑ y : Fin K, p i y * S (q i) y) / (M : ℝ) := by
  have hrew :
      ∑ Y : (Fin M → Fin K), (∏ i : Fin M, p i (Y i)) * ((∑ i : Fin M, S (q i) (Y i)) / (M : ℝ)) =
      (∑ i0 : Fin M, ∑ Y : (Fin M → Fin K), (∏ i : Fin M, p i (Y i)) * S (q i0) (Y i0)) / (M : ℝ) := by
    have h1 : ∀ Y : (Fin M → Fin K),
        (∏ i : Fin M, p i (Y i)) * ((∑ i : Fin M, S (q i) (Y i)) / (M : ℝ)) =
        (∑ i0 : Fin M, (∏ i : Fin M, p i (Y i)) * S (q i0) (Y i0)) / (M : ℝ) := by
      intro Y
      rw [mul_div_assoc', Finset.mul_sum]
    simp_rw [h1, ← Finset.sum_div]
    rw [Finset.sum_comm]
  rw [hrew]
  congr 1
  refine Finset.sum_congr rfl (fun i0 _ => ?_)
  let f : Fin M → Fin K → ℝ := fun i y => if i = i0 then p i y * S (q i) y else p i y
  have hprod : ∏ i : Fin M, ∑ y : Fin K, f i y = ∑ Y : (Fin M → Fin K), ∏ i : Fin M, f i (Y i) :=
    Fintype.prod_sum f
  have hlhs : ∏ i : Fin M, ∑ y : Fin K, f i y = ∑ y : Fin K, p i0 y * S (q i0) y := by
    rw [Finset.prod_eq_single i0]
    · simp [f]
    · intro i _ hne
      simp [f, hne, hp i]
    · intro habs
      exact False.elim (habs (Finset.mem_univ i0))
  have hrhs : ∀ Y : (Fin M → Fin K),
      ∏ i : Fin M, f i (Y i) = (∏ i : Fin M, p i (Y i)) * S (q i0) (Y i0) := by
    intro Y
    rw [← Finset.mul_prod_erase Finset.univ (fun i => f i (Y i)) (Finset.mem_univ i0)]
    rw [← Finset.mul_prod_erase Finset.univ (fun i => p i (Y i)) (Finset.mem_univ i0)]
    have hrest :
        ∏ i ∈ Finset.univ.erase i0, f i (Y i) = ∏ i ∈ Finset.univ.erase i0, p i (Y i) := by
      refine Finset.prod_congr rfl (fun i hi => ?_)
      have hne : i ≠ i0 := (Finset.mem_erase.mp hi).1
      simp [f, hne]
    rw [hrest]
    simp only [f, ↓reduceIte]
    ring
  simp_rw [← hrhs]
  rw [← hprod, hlhs]

lemma sub_eq_sum_indCdf_xor_of_le {K : ℕ} (a b : Fin (K + 1)) (hab : a.val ≤ b.val) :
    (b.val : ℝ) - (a.val : ℝ) =
    ∑ c : Fin K, (indCdf a c * (1 - indCdf b c) + indCdf b c * (1 - indCdf a c)) := by
  have hterm : ∀ c : Fin K,
      indCdf a c * (1 - indCdf b c) + indCdf b c * (1 - indCdf a c) =
      if a.val ≤ c.val ∧ c.val < b.val then (1 : ℝ) else 0 := by
    intro c
    unfold indCdf
    by_cases h1 : a.val ≤ c.val
    · by_cases h2 : b.val ≤ c.val
      · simp [h1, h2]
      · have hlt : c.val < b.val := by omega
        simp [h1, h2, hlt]
    · have h2 : ¬ b.val ≤ c.val := by omega
      simp [h1, h2]
  simp_rw [hterm, Finset.sum_boole]
  have hcard :
      (Finset.filter (fun c : Fin K => a.val ≤ c.val ∧ c.val < b.val) Finset.univ).card =
      (Finset.Ico a.val b.val).card := by
    refine Finset.card_bij (fun c _ => c.val) ?_ ?_ ?_
    · intro c hc
      have hmem := (Finset.mem_filter.mp hc).2
      exact Finset.mem_Ico.mpr hmem
    · intro c1 _ c2 _ heq
      exact Fin.ext heq
    · intro n hn
      have hmem := Finset.mem_Ico.mp hn
      have hnK : n < K := by omega
      refine ⟨⟨n, hnK⟩, ?_, rfl⟩
      exact Finset.mem_filter.mpr ⟨Finset.mem_univ _, hmem⟩
  rw [hcard, Nat.card_Ico, Nat.cast_sub hab]

/-- Declaration 2: Exact decomposition of |y1 - y2| into indicator-CDF XOR terms. -/
theorem abs_sub_eq_sum_indCdf_xor {K : ℕ} (y1 y2 : Fin (K + 1)) :
    |(y1.val : ℝ) - (y2.val : ℝ)| =
    ∑ c : Fin K, (indCdf y1 c * (1 - indCdf y2 c) + indCdf y2 c * (1 - indCdf y1 c)) := by
  rcases le_total y1.val y2.val with hle | hle
  · have hcast : (y1.val : ℝ) ≤ (y2.val : ℝ) := by exact_mod_cast hle
    rw [abs_of_nonpos (sub_nonpos.mpr hcast), neg_sub]
    exact sub_eq_sum_indCdf_xor_of_le y1 y2 hle
  · have hcast : (y2.val : ℝ) ≤ (y1.val : ℝ) := by exact_mod_cast hle
    rw [abs_of_nonneg (sub_nonneg.mpr hcast)]
    rw [sub_eq_sum_indCdf_xor_of_le y2 y1 hle]
    refine Finset.sum_congr rfl (fun c _ => by ring)

/-- Declaration 3: General-K unbiasedness of |Y1 - Y2| / (2*K) for RPS self-uncertainty. -/
theorem pair_l1_gap_unbiased_for_self_uncertainty {K : ℕ}
    (p : Fin (K + 1) → ℝ) (hp : ∑ y : Fin (K + 1), p y = 1) :
    ∑ y1 : Fin (K + 1), ∑ y2 : Fin (K + 1),
      p y1 * p y2 * (|(y1.val : ℝ) - (y2.val : ℝ)| / (2 * (K : ℝ))) =
    expectedRPS p p := by
  rw [expectedRPS_self_eq p hp]
  simp_rw [abs_sub_eq_sum_indCdf_xor]
  have hpull :
      ∑ y1 : Fin (K + 1), ∑ y2 : Fin (K + 1),
        p y1 * p y2 * ((∑ c : Fin K, (indCdf y1 c * (1 - indCdf y2 c) +
          indCdf y2 c * (1 - indCdf y1 c))) / (2 * (K : ℝ))) =
      (∑ c : Fin K, ∑ y1 : Fin (K + 1), ∑ y2 : Fin (K + 1),
        p y1 * p y2 * (indCdf y1 c * (1 - indCdf y2 c) +
          indCdf y2 c * (1 - indCdf y1 c))) / (2 * (K : ℝ)) := by
    have h1 : ∀ y1 y2 : Fin (K + 1),
        p y1 * p y2 * ((∑ c : Fin K, (indCdf y1 c * (1 - indCdf y2 c) +
          indCdf y2 c * (1 - indCdf y1 c))) / (2 * (K : ℝ))) =
        (∑ c : Fin K, p y1 * p y2 * (indCdf y1 c * (1 - indCdf y2 c) +
          indCdf y2 c * (1 - indCdf y1 c))) / (2 * (K : ℝ)) := by
      intro y1 y2
      rw [mul_div_assoc', Finset.mul_sum]
    simp_rw [h1, ← Finset.sum_div]
    congr 1
    trans (∑ y1 : Fin (K + 1), ∑ c : Fin K, ∑ y2 : Fin (K + 1),
      p y1 * p y2 * (indCdf y1 c * (1 - indCdf y2 c) + indCdf y2 c * (1 - indCdf y1 c)))
    · refine Finset.sum_congr rfl (fun y1 _ => Finset.sum_comm)
    · exact Finset.sum_comm
  rw [hpull]
  have hinner : ∀ c : Fin K,
      ∑ y1 : Fin (K + 1), ∑ y2 : Fin (K + 1),
        p y1 * p y2 * (indCdf y1 c * (1 - indCdf y2 c) +
          indCdf y2 c * (1 - indCdf y1 c)) =
      2 * (cdf p c * (1 - cdf p c)) := by
    intro c
    have h1 : ∑ y : Fin (K + 1), p y * (1 - indCdf y c) = 1 - cdf p c := by
      have hsp : ∀ y : Fin (K + 1), p y * (1 - indCdf y c) = p y - p y * indCdf y c := by
        intro y; ring
      simp_rw [hsp, Finset.sum_sub_distrib, hp, sum_mul_indCdf]
    have hsplit : ∀ y1 y2 : Fin (K + 1),
        p y1 * p y2 * (indCdf y1 c * (1 - indCdf y2 c) + indCdf y2 c * (1 - indCdf y1 c)) =
        (p y1 * indCdf y1 c) * (p y2 * (1 - indCdf y2 c)) +
        (p y1 * (1 - indCdf y1 c)) * (p y2 * indCdf y2 c) := by
      intro y1 y2; ring
    simp_rw [hsplit, Finset.sum_add_distrib, ← Finset.mul_sum, ← Finset.sum_mul,
      sum_mul_indCdf, h1]
    ring
  simp_rw [hinner, ← Finset.mul_sum]
  by_cases hK : (K : ℝ) = 0
  · simp [hK]
  · field_simp [hK]

lemma empHist2_sum {K : ℕ} (y1 y2 : Fin (K + 1)) :
    ∑ k : Fin (K + 1), empHist2 y1 y2 k = 1 := by
  unfold empHist2
  rw [Finset.sum_add_distrib]
  simp
  norm_num

lemma cdf_empHist2 {K : ℕ} (y1 y2 : Fin (K + 1)) (c : Fin K) :
    cdf (empHist2 y1 y2) c = (indCdf y1 c + indCdf y2 c) / 2 := by
  unfold cdf empHist2 indCdf
  have hsplit : ∀ k : Fin (K + 1),
      (if k.val ≤ c.val then (if k = y1 then (1 / 2 : ℝ) else 0) +
        (if k = y2 then (1 / 2 : ℝ) else 0) else 0) =
      (if k = y1 then (if y1.val ≤ c.val then (1 / 2 : ℝ) else 0) else 0) +
      (if k = y2 then (if y2.val ≤ c.val then (1 / 2 : ℝ) else 0) else 0) := by
    intro k
    by_cases h1 : k = y1 <;> by_cases h2 : k = y2 <;> subst_vars <;> split_ifs <;> ring
  simp_rw [hsplit, Finset.sum_add_distrib, Finset.sum_ite_eq', Finset.mem_univ]
  simp only [↓reduceIte]
  split_ifs <;> ring

/-- Declaration 4: Pointwise equivalence of pair-L1 gap and 2-rater Bessel RPS self-uncertainty. -/
theorem pair_l1_eq_two_rater_bessel {K : ℕ} (y1 y2 : Fin (K + 1)) :
    |(y1.val : ℝ) - (y2.val : ℝ)| / (2 * (K : ℝ)) =
    2 * expectedRPS (empHist2 y1 y2) (empHist2 y1 y2) := by
  rw [expectedRPS_self_eq (empHist2 y1 y2) (empHist2_sum y1 y2)]
  rw [abs_sub_eq_sum_indCdf_xor y1 y2]
  have hterm : ∀ c : Fin K,
      2 * (cdf (empHist2 y1 y2) c * (1 - cdf (empHist2 y1 y2) c)) =
      (indCdf y1 c * (1 - indCdf y2 c) + indCdf y2 c * (1 - indCdf y1 c)) / 2 := by
    intro c
    rw [cdf_empHist2 y1 y2 c]
    have h1 := indCdf_sq y1 c
    have h2 := indCdf_sq y2 c
    nlinarith
  rw [mul_div_assoc', Finset.mul_sum]
  simp_rw [hterm, ← Finset.sum_div]
  ring

/-- Declaration 5: Any single-rating estimator has affine expectation over mixtures. -/
theorem single_rating_expectation_affine {K : ℕ}
    (p0 p1 g : Fin (K + 1) → ℝ) (t : ℝ) :
    ∑ y : Fin (K + 1), ((1 - t) * p0 y + t * p1 y) * g y =
    (1 - t) * (∑ y : Fin (K + 1), p0 y * g y) + t * (∑ y : Fin (K + 1), p1 y * g y) := by
  have h : ∀ y : Fin (K + 1),
      ((1 - t) * p0 y + t * p1 y) * g y = (1 - t) * (p0 y * g y) + t * (p1 y * g y) := by
    intro y; ring
  simp_rw [h, Finset.sum_add_distrib, ← Finset.mul_sum]

/-- Declaration 6: For every K >= 1, no 1-rating estimator is unbiased for U_RPS(p). -/
theorem no_single_rating_unbiased_rps_uncertainty {K : ℕ} (hK : 0 < K) :
    ¬ ∃ g : Fin (K + 1) → ℝ,
      ∀ p : Fin (K + 1) → ℝ, (∀ y, 0 ≤ p y) → (∑ y, p y = 1) →
        ∑ y : Fin (K + 1), p y * g y = expectedRPS p p := by
  rintro ⟨g, hg⟩
  let e0 : Fin (K + 1) → ℝ := fun y => if y = 0 then 1 else 0
  let eK : Fin (K + 1) → ℝ := fun y => if y = Fin.last K then 1 else 0
  let pmix : Fin (K + 1) → ℝ := fun y => (1 / 2 : ℝ) * e0 y + (1 / 2 : ℝ) * eK y
  have he0_nn : ∀ y, 0 ≤ e0 y := by intro y; dsimp [e0]; split_ifs <;> norm_num
  have heK_nn : ∀ y, 0 ≤ eK y := by intro y; dsimp [eK]; split_ifs <;> norm_num
  have hpm_nn : ∀ y, 0 ≤ pmix y := by
    intro y; dsimp [pmix]
    have h1 := he0_nn y
    have h2 := heK_nn y
    linarith
  have he0_sum : ∑ y : Fin (K + 1), e0 y = 1 := by simp [e0]
  have heK_sum : ∑ y : Fin (K + 1), eK y = 1 := by simp [eK]
  have hpm_sum : ∑ y : Fin (K + 1), pmix y = 1 := by
    dsimp [pmix]
    rw [Finset.sum_add_distrib, ← Finset.mul_sum, ← Finset.mul_sum, he0_sum, heK_sum]
    norm_num
  have hcdf_e0 : ∀ c : Fin K, cdf e0 c = 1 := by
    intro c
    unfold cdf
    have h : ∀ k : Fin (K + 1), (if k.val ≤ c.val then e0 k else 0) = if k = 0 then 1 else 0 := by
      intro k
      dsimp [e0]
      by_cases hk : k = 0
      · subst hk; simp
      · simp [hk]
    simp_rw [h, Finset.sum_ite_eq', Finset.mem_univ]
    simp only [↓reduceIte]
  have hcdf_eK : ∀ c : Fin K, cdf eK c = 0 := by
    intro c
    unfold cdf
    have h : ∀ k : Fin (K + 1), (if k.val ≤ c.val then eK k else 0) = 0 := by
      intro k
      dsimp [eK]
      by_cases hk : k = Fin.last K
      · subst hk
        simp
      · simp [hk]
    simp_rw [h, Finset.sum_const_zero]
  have hcdf_pm : ∀ c : Fin K, cdf pmix c = 1 / 2 := by
    intro c
    unfold cdf
    have h : ∀ k : Fin (K + 1),
        (if k.val ≤ c.val then pmix k else 0) =
        (1 / 2 : ℝ) * (if k.val ≤ c.val then e0 k else 0) +
        (1 / 2 : ℝ) * (if k.val ≤ c.val then eK k else 0) := by
      intro k; dsimp [pmix]; split_ifs <;> ring
    simp_rw [h, Finset.sum_add_distrib, ← Finset.mul_sum]
    change (1 / 2 : ℝ) * cdf e0 c + (1 / 2 : ℝ) * cdf eK c = 1 / 2
    rw [hcdf_e0 c, hcdf_eK c]
    norm_num
  have hg0 : g 0 = 0 := by
    have h := hg e0 he0_nn he0_sum
    rw [expectedRPS_self_eq e0 he0_sum] at h
    have hrhs : (∑ c : Fin K, cdf e0 c * (1 - cdf e0 c)) / (K : ℝ) = 0 := by
      simp_rw [hcdf_e0]
      norm_num
    have hlhs : ∑ y : Fin (K + 1), e0 y * g y = g 0 := by
      have : ∀ y : Fin (K + 1), e0 y * g y = if y = 0 then g 0 else 0 := by
        intro y; dsimp [e0]; split_ifs with hy
        · subst hy; ring
        · ring
      simp_rw [this, Finset.sum_ite_eq', Finset.mem_univ]
      simp only [↓reduceIte]
    linarith
  have hgK : g (Fin.last K) = 0 := by
    have h := hg eK heK_nn heK_sum
    rw [expectedRPS_self_eq eK heK_sum] at h
    have hrhs : (∑ c : Fin K, cdf eK c * (1 - cdf eK c)) / (K : ℝ) = 0 := by
      simp_rw [hcdf_eK]
      norm_num
    have hlhs : ∑ y : Fin (K + 1), eK y * g y = g (Fin.last K) := by
      have : ∀ y : Fin (K + 1), eK y * g y = if y = Fin.last K then g (Fin.last K) else 0 := by
        intro y; dsimp [eK]; split_ifs with hy
        · subst hy; ring
        · ring
      simp_rw [this, Finset.sum_ite_eq', Finset.mem_univ]
      simp only [↓reduceIte]
    linarith
  have hpm_eq := hg pmix hpm_nn hpm_sum
  rw [expectedRPS_self_eq pmix hpm_sum] at hpm_eq
  have hpm_lhs : ∑ y : Fin (K + 1), pmix y * g y = 0 := by
    have haff := single_rating_expectation_affine e0 eK g (1 / 2 : ℝ)
    have hpm_def : (fun y => ((1 - (1 / 2 : ℝ)) * e0 y + (1 / 2 : ℝ) * eK y) * g y) =
        (fun y => pmix y * g y) := by
      funext y; dsimp [pmix]; ring
    rw [hpm_def] at haff
    have he0_g : ∑ y : Fin (K + 1), e0 y * g y = 0 := by
      have : ∀ y : Fin (K + 1), e0 y * g y = if y = 0 then g 0 else 0 := by
        intro y; dsimp [e0]; split_ifs with hy
        · subst hy; ring
        · ring
      simp_rw [this, Finset.sum_ite_eq', Finset.mem_univ]
      simp only [↓reduceIte, hg0]
    have heK_g : ∑ y : Fin (K + 1), eK y * g y = 0 := by
      have : ∀ y : Fin (K + 1), eK y * g y = if y = Fin.last K then g (Fin.last K) else 0 := by
        intro y; dsimp [eK]; split_ifs with hy
        · subst hy; ring
        · ring
      simp_rw [this, Finset.sum_ite_eq', Finset.mem_univ]
      simp only [↓reduceIte, hgK]
    rw [he0_g, heK_g] at haff
    linarith
  have hpm_rhs : (∑ c : Fin K, cdf pmix c * (1 - cdf pmix c)) / (K : ℝ) = 1 / 4 := by
    simp_rw [hcdf_pm]
    rw [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
    have hKpos : (K : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr (Nat.ne_of_gt hK)
    field_simp [hKpos]
    norm_num
  linarith

/-- Declaration 7: Exact K_paper = 4 (Fin 4) rational witness for pair-L1 RPS identity. -/
theorem pair_rps_witness_k4 :
    let p : Fin 4 → ℝ := fun _ => 1 / 4
    expectedRPS p p = 5 / 24 ∧
    (∑ y1 : Fin 4, ∑ y2 : Fin 4, p y1 * p y2 * (|(y1.val : ℝ) - (y2.val : ℝ)| / (2 * (3 : ℝ)))) =
      5 / 24 := by
  intro p
  have hp : ∑ y : Fin 4, p y = 1 := by
    simp [p]
  have hself : expectedRPS p p = 5 / 24 := by
    rw [expectedRPS_self_eq p hp]
    simp [cdf, p, Fin.sum_univ_three, Fin.sum_univ_four]
    norm_num
  refine ⟨hself, ?_⟩
  have hid := pair_l1_gap_unbiased_for_self_uncertainty p hp
  norm_num at hid ⊢
  linarith

end

end SingleRatingPairRPS127
