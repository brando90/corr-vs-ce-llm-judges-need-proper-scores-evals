import Mathlib.Tactic

/-!
# Experiment 119A: Lean 4.36.0 Formalization of Multi-Class Ordinal RPS Ambiguity Decomposition,
Dominance Non-Dilution, and General J-Judge Finite-N Selection Regret

Extends Section 2.2 (pairwise J = 2 regret) and Experiment 115A (ordinal nRPS) with:
1. `cdf_affine_comb`: CDF linearity under affine forecast combinations.
2. `ordinalRPS_ambiguity_decomp`: Exact Krogh-Vedelsby ambiguity identity for (K+1)-class ordinal nRPS.
3. `ordinalRPS_jensen_two`: Convexity (Jensen inequality) of ordinal nRPS in forecast simplex.
4. `ordinalRPS_dominant_no_dilution`: Dominance threshold theorem explaining why equal-weight Top-2
   dilutes a dominant judge while optimal convex weighting collapses to w = 1 (Top-1 Proper).
5. `ordinalRPS_equal_risk_half_gain`: Exact diversity gain (1/4) cdfDistSq for equal-risk diverse judges.
6. `multi_judge_regret_bound`: General J = m + 1 (m >= 1) finite-N selection regret bound
   O(w * (sqrt(log m) + 1/sqrt(2e)) / sqrt(N)).
7. `stacking_regret_witness`: Concrete non-vacuity witness instantiating the hypotheses.
-/

open Finset

namespace StackingRegret119

noncomputable section

def cdf {K : ℕ} (p : Fin (K + 1) → ℝ) (c : Fin K) : ℝ :=
  ∑ k : Fin (K + 1), if k.val ≤ c.val then p k else 0

def indCdf {K : ℕ} (y : Fin (K + 1)) (c : Fin K) : ℝ :=
  if y.val ≤ c.val then 1 else 0

def rpsSingle {K : ℕ} (q : Fin (K + 1) → ℝ) (y : Fin (K + 1)) : ℝ :=
  (∑ c : Fin K, (cdf q c - indCdf y c) ^ 2) / (K : ℝ)

def expectedRPS {K : ℕ} (q p : Fin (K + 1) → ℝ) : ℝ :=
  ∑ y : Fin (K + 1), p y * rpsSingle q y

def cdfDistSq {K : ℕ} (q p : Fin (K + 1) → ℝ) : ℝ :=
  (∑ c : Fin K, (cdf q c - cdf p c) ^ 2) / (K : ℝ)

def affineMix {K : ℕ} (w : ℝ) (q1 q2 : Fin (K + 1) → ℝ) : Fin (K + 1) → ℝ :=
  fun k => w * q1 k + (1 - w) * q2 k

lemma sum_mul_indCdf {K : ℕ} (p : Fin (K + 1) → ℝ) (c : Fin K) :
    ∑ y : Fin (K + 1), p y * indCdf y c = cdf p c := by
  unfold cdf indCdf
  refine Finset.sum_congr rfl (fun y _ => ?_)
  split_ifs <;> ring

lemma ordinalRPS_proper_decomp {K : ℕ} (q p : Fin (K + 1) → ℝ)
    (hp : ∑ y : Fin (K + 1), p y = 1) :
    expectedRPS q p = expectedRPS p p + cdfDistSq q p := by
  unfold expectedRPS rpsSingle cdfDistSq
  have hrew : ∀ (r : Fin (K + 1) → ℝ),
      ∑ y : Fin (K + 1), p y * ((∑ c : Fin K, (cdf r c - indCdf y c) ^ 2) / (K : ℝ)) =
      (∑ c : Fin K, ∑ y : Fin (K + 1), p y * (cdf r c - indCdf y c) ^ 2) / (K : ℝ) := by
    intro r
    have h1 : ∀ y : Fin (K + 1),
        p y * ((∑ c : Fin K, (cdf r c - indCdf y c) ^ 2) / (K : ℝ)) =
        (∑ c : Fin K, p y * (cdf r c - indCdf y c) ^ 2) / (K : ℝ) := by
      intro y
      rw [mul_div_assoc', Finset.mul_sum]
    simp_rw [h1, ← Finset.sum_div]
    rw [Finset.sum_comm]
  rw [hrew q, hrew p, ← add_div, ← Finset.sum_add_distrib]
  congr 1
  refine Finset.sum_congr rfl (fun c _ => ?_)
  have hcross : ∑ y : Fin (K + 1), p y * (cdf p c - indCdf y c) = 0 := by
    have hsp : ∑ y : Fin (K + 1), p y * (cdf p c - indCdf y c) =
        (∑ y : Fin (K + 1), p y) * cdf p c - ∑ y : Fin (K + 1), p y * indCdf y c := by
      rw [Finset.sum_mul, ← Finset.sum_sub_distrib]
      refine Finset.sum_congr rfl (fun y _ => ?_)
      ring
    rw [hsp, hp, one_mul, sum_mul_indCdf, sub_self]
  have hexp :
      ∑ y : Fin (K + 1), p y * (cdf q c - indCdf y c) ^ 2 =
      (∑ y : Fin (K + 1), p y * (cdf p c - indCdf y c) ^ 2) +
      2 * (cdf q c - cdf p c) * (∑ y : Fin (K + 1), p y * (cdf p c - indCdf y c)) +
      (∑ y : Fin (K + 1), p y) * (cdf q c - cdf p c) ^ 2 := by
    rw [Finset.mul_sum, Finset.sum_mul, ← Finset.sum_add_distrib, ← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl (fun y _ => ?_)
    ring
  rw [hexp, hcross, mul_zero, add_zero, hp, one_mul]

theorem cdf_affine_comb {K : ℕ} (q1 q2 : Fin (K + 1) → ℝ) (w : ℝ) (c : Fin K) :
    cdf (affineMix w q1 q2) c = w * cdf q1 c + (1 - w) * cdf q2 c := by
  unfold cdf affineMix
  rw [Finset.mul_sum, Finset.mul_sum, ← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl (fun k _ => ?_)
  split_ifs <;> ring

theorem ordinalRPS_ambiguity_decomp {K : ℕ} (q1 q2 p : Fin (K + 1) → ℝ) (w : ℝ)
    (hp : ∑ y : Fin (K + 1), p y = 1) :
    expectedRPS (affineMix w q1 q2) p =
      w * expectedRPS q1 p + (1 - w) * expectedRPS q2 p - w * (1 - w) * cdfDistSq q1 q2 := by
  rw [ordinalRPS_proper_decomp (affineMix w q1 q2) p hp,
      ordinalRPS_proper_decomp q1 p hp,
      ordinalRPS_proper_decomp q2 p hp]
  have hcdf :
      cdfDistSq (affineMix w q1 q2) p =
        w * cdfDistSq q1 p + (1 - w) * cdfDistSq q2 p - w * (1 - w) * cdfDistSq q1 q2 := by
    unfold cdfDistSq
    have hnum :
        ∑ c : Fin K, (cdf (affineMix w q1 q2) c - cdf p c) ^ 2 =
        w * (∑ c : Fin K, (cdf q1 c - cdf p c) ^ 2) +
        (1 - w) * (∑ c : Fin K, (cdf q2 c - cdf p c) ^ 2) -
        w * (1 - w) * (∑ c : Fin K, (cdf q1 c - cdf q2 c) ^ 2) := by
      rw [Finset.mul_sum, Finset.mul_sum, Finset.mul_sum,
          ← Finset.sum_add_distrib, ← Finset.sum_sub_distrib]
      refine Finset.sum_congr rfl (fun c _ => ?_)
      rw [cdf_affine_comb]
      ring
    rw [hnum]
    ring
  rw [hcdf]
  ring

lemma cdfDistSq_nonneg {K : ℕ} (q1 q2 : Fin (K + 1) → ℝ) :
    0 ≤ cdfDistSq q1 q2 := by
  unfold cdfDistSq
  exact div_nonneg (Finset.sum_nonneg (fun _ _ => sq_nonneg _)) (Nat.cast_nonneg K)

theorem ordinalRPS_jensen_two {K : ℕ} (q1 q2 p : Fin (K + 1) → ℝ) (w : ℝ)
    (hp : ∑ y : Fin (K + 1), p y = 1) (hw0 : 0 ≤ w) (hw1 : w ≤ 1) :
    expectedRPS (affineMix w q1 q2) p ≤
      w * expectedRPS q1 p + (1 - w) * expectedRPS q2 p := by
  rw [ordinalRPS_ambiguity_decomp q1 q2 p w hp]
  have hnonneg : 0 ≤ w * (1 - w) * cdfDistSq q1 q2 :=
    mul_nonneg (mul_nonneg hw0 (by linarith)) (cdfDistSq_nonneg q1 q2)
  linarith

theorem ordinalRPS_dominant_no_dilution {K : ℕ} (q1 q2 p : Fin (K + 1) → ℝ) (w : ℝ)
    (hp : ∑ y : Fin (K + 1), p y = 1) (_hw0 : 0 ≤ w) (hw1 : w ≤ 1)
    (hdom : cdfDistSq q1 q2 ≤ expectedRPS q2 p - expectedRPS q1 p) :
    expectedRPS q1 p ≤ expectedRPS (affineMix w q1 q2) p := by
  rw [ordinalRPS_ambiguity_decomp q1 q2 p w hp]
  have h1w : 0 ≤ 1 - w := by linarith
  have hdiff :
      w * expectedRPS q1 p + (1 - w) * expectedRPS q2 p - w * (1 - w) * cdfDistSq q1 q2 -
        expectedRPS q1 p =
      (1 - w) * ((expectedRPS q2 p - expectedRPS q1 p) - w * cdfDistSq q1 q2) := by ring
  have hinner : w * cdfDistSq q1 q2 ≤ expectedRPS q2 p - expectedRPS q1 p := by
    have hstep : w * cdfDistSq q1 q2 ≤ 1 * cdfDistSq q1 q2 :=
      mul_le_mul_of_nonneg_right hw1 (cdfDistSq_nonneg q1 q2)
    linarith
  have hprod : 0 ≤ (1 - w) * ((expectedRPS q2 p - expectedRPS q1 p) - w * cdfDistSq q1 q2) :=
    mul_nonneg h1w (by linarith)
  linarith

theorem ordinalRPS_equal_risk_half_gain {K : ℕ} (q1 q2 p : Fin (K + 1) → ℝ)
    (hp : ∑ y : Fin (K + 1), p y = 1) (heq : expectedRPS q1 p = expectedRPS q2 p) :
    expectedRPS (affineMix (1 / 2) q1 q2) p =
      expectedRPS q1 p - (1 / 4) * cdfDistSq q1 q2 := by
  rw [ordinalRPS_ambiguity_decomp q1 q2 p (1 / 2) hp, ← heq]
  ring

/-! ## 2. General J = m + 1 finite-N selection regret bound -/

lemma mul_exp_neg_sq_le {a x : ℝ} (ha : 0 < a) (hx : 0 ≤ x) :
    x * Real.exp (-(a * x ^ 2)) ≤ 1 / Real.sqrt (2 * Real.exp 1 * a) := by
  have hlin : 2 * a * x ^ 2 ≤ Real.exp (2 * a * x ^ 2 - 1) := by
    have h1 := Real.add_one_le_exp (2 * a * x ^ 2 - 1)
    linarith
  have hmul : 2 * Real.exp 1 * a * (x * Real.exp (-(a * x ^ 2))) ^ 2 ≤ 1 := by
    have hexp_pos : 0 < Real.exp (-(2 * a * x ^ 2)) := Real.exp_pos _
    have hstep :
        2 * Real.exp 1 * a * (x * Real.exp (-(a * x ^ 2))) ^ 2 =
        Real.exp 1 * (2 * a * x ^ 2) * Real.exp (-(2 * a * x ^ 2)) := by
      have hsq : (Real.exp (-(a * x ^ 2))) ^ 2 = Real.exp (-(2 * a * x ^ 2)) := by
        rw [sq, ← Real.exp_add]
        congr 1
        ring
      rw [mul_pow, hsq]
      ring
    rw [hstep]
    have hprod :
        Real.exp 1 * (2 * a * x ^ 2) * Real.exp (-(2 * a * x ^ 2)) ≤
        Real.exp 1 * Real.exp (2 * a * x ^ 2 - 1) * Real.exp (-(2 * a * x ^ 2)) := by
      gcongr
    have hcancel :
        Real.exp 1 * Real.exp (2 * a * x ^ 2 - 1) * Real.exp (-(2 * a * x ^ 2)) = 1 := by
      rw [← Real.exp_add, ← Real.exp_add]
      have hz : (1 : ℝ) + (2 * a * x ^ 2 - 1) + -(2 * a * x ^ 2) = 0 := by ring
      rw [hz, Real.exp_zero]
    linarith
  have hden_pos : 0 < 2 * Real.exp 1 * a := by positivity
  have hsq_le : (x * Real.exp (-(a * x ^ 2))) ^ 2 ≤ (1 / Real.sqrt (2 * Real.exp 1 * a)) ^ 2 := by
    rw [div_pow, one_pow, Real.sq_sqrt hden_pos.le]
    exact (le_div_iff₀ hden_pos).mpr (by linarith)
  have hnonneg_lhs : 0 ≤ x * Real.exp (-(a * x ^ 2)) := mul_nonneg hx (Real.exp_pos _).le
  have hnonneg_rhs : 0 ≤ 1 / Real.sqrt (2 * Real.exp 1 * a) := by positivity
  nlinarith

theorem multi_judge_regret_bound {m : ℕ} (hm : 1 ≤ m) {N w : ℝ} (hN : 0 < N) (hw : 0 < w)
    (Δ pw : Fin m → ℝ)
    (hΔ : ∀ j, 0 ≤ Δ j)
    (hpw_nn : ∀ j, 0 ≤ pw j)
    (hpw_sum : ∑ j : Fin m, pw j ≤ 1)
    (hhoeff : ∀ j, pw j ≤ Real.exp (-(2 * N * (Δ j) ^ 2 / w ^ 2))) :
    ∑ j : Fin m, Δ j * pw j ≤
      w * (Real.sqrt (Real.log (m : ℝ)) + 1 / Real.sqrt (2 * Real.exp 1)) / Real.sqrt N := by
  have hm_pos : (0 : ℝ) < (m : ℝ) := Nat.cast_pos.mpr (lt_of_lt_of_le Nat.zero_lt_one hm)
  have hm_ge1 : (1 : ℝ) ≤ (m : ℝ) := by exact_mod_cast hm
  have hlog_nn : 0 ≤ Real.log (m : ℝ) := Real.log_nonneg hm_ge1
  set τ : ℝ := w * Real.sqrt (Real.log (m : ℝ) / N) with hτ_def
  have hτ_nn : 0 ≤ τ := by positivity
  have hterm : ∀ j : Fin m,
      Δ j * pw j ≤ τ * pw j + w / (Real.sqrt (2 * Real.exp 1 * N) * (m : ℝ)) := by
    intro j
    by_cases hle : Δ j ≤ τ
    · have h1 : Δ j * pw j ≤ τ * pw j := mul_le_mul_of_nonneg_right hle (hpw_nn j)
      have h2 : 0 ≤ w / (Real.sqrt (2 * Real.exp 1 * N) * (m : ℝ)) := by positivity
      linarith
    · have hle' : τ < Δ j := lt_of_not_ge hle
      have h1 : 0 ≤ τ * pw j := mul_nonneg hτ_nn (hpw_nn j)
      have ha : 0 < N / w ^ 2 := by positivity
      have hsplit :
          Real.exp (-(2 * N * (Δ j) ^ 2 / w ^ 2)) =
          Real.exp (-(N / w ^ 2 * (Δ j) ^ 2)) * Real.exp (-(N / w ^ 2 * (Δ j) ^ 2)) := by
        rw [← Real.exp_add]
        congr 1
        ring
      have hmul1 : Δ j * Real.exp (-(N / w ^ 2 * (Δ j) ^ 2)) ≤
          1 / Real.sqrt (2 * Real.exp 1 * (N / w ^ 2)) :=
        mul_exp_neg_sq_le ha (hΔ j)
      have hsq_ge : τ ^ 2 ≤ (Δ j) ^ 2 := by nlinarith [hτ_nn, hle']
      have hτ_sq : N / w ^ 2 * τ ^ 2 = Real.log (m : ℝ) := by
        rw [hτ_def, mul_pow, Real.sq_sqrt (div_nonneg hlog_nn hN.le)]
        field_simp [hw.ne', hN.ne']
      have hexp_tail : Real.exp (-(N / w ^ 2 * (Δ j) ^ 2)) ≤ 1 / (m : ℝ) := by
        have harg : -(N / w ^ 2 * (Δ j) ^ 2) ≤ -Real.log (m : ℝ) := by
          rw [← hτ_sq]
          have hmul_le : N / w ^ 2 * τ ^ 2 ≤ N / w ^ 2 * (Δ j) ^ 2 :=
            mul_le_mul_of_nonneg_left hsq_ge ha.le
          linarith
        calc
          Real.exp (-(N / w ^ 2 * (Δ j) ^ 2)) ≤ Real.exp (-Real.log (m : ℝ)) :=
            Real.exp_le_exp.mpr harg
          _ = (Real.exp (Real.log (m : ℝ)))⁻¹ := Real.exp_neg _
          _ = 1 / (m : ℝ) := by rw [Real.exp_log hm_pos, one_div]
      have hbound : Δ j * pw j ≤
          (1 / Real.sqrt (2 * Real.exp 1 * (N / w ^ 2))) * (1 / (m : ℝ)) := by
        calc
          Δ j * pw j ≤ Δ j * Real.exp (-(2 * N * (Δ j) ^ 2 / w ^ 2)) :=
            mul_le_mul_of_nonneg_left (hhoeff j) (hΔ j)
          _ = (Δ j * Real.exp (-(N / w ^ 2 * (Δ j) ^ 2))) * Real.exp (-(N / w ^ 2 * (Δ j) ^ 2)) := by
            rw [hsplit]; ring
          _ ≤ (1 / Real.sqrt (2 * Real.exp 1 * (N / w ^ 2))) * (1 / (m : ℝ)) :=
            mul_le_mul hmul1 hexp_tail (Real.exp_pos _).le (by positivity)
      have hsimp :
          (1 / Real.sqrt (2 * Real.exp 1 * (N / w ^ 2))) * (1 / (m : ℝ)) =
          w / (Real.sqrt (2 * Real.exp 1 * N) * (m : ℝ)) := by
        have hsqrt_eq : Real.sqrt (2 * Real.exp 1 * (N / w ^ 2)) =
            Real.sqrt (2 * Real.exp 1 * N) / w := by
          have hrew : 2 * Real.exp 1 * (N / w ^ 2) = (2 * Real.exp 1 * N) / w ^ 2 := by ring
          rw [hrew, Real.sqrt_div (by positivity), Real.sqrt_sq hw.le]
        rw [hsqrt_eq]
        field_simp [hw.ne', hm_pos.ne']
      linarith
  have hsum_le :
      ∑ j : Fin m, Δ j * pw j ≤
      ∑ j : Fin m, (τ * pw j + w / (Real.sqrt (2 * Real.exp 1 * N) * (m : ℝ))) :=
    Finset.sum_le_sum (fun j _ => hterm j)
  rw [Finset.sum_add_distrib, ← Finset.mul_sum, Finset.sum_const, Finset.card_univ,
      Fintype.card_fin, nsmul_eq_mul] at hsum_le
  have hfirst : τ * (∑ j : Fin m, pw j) ≤ τ := by
    nlinarith [hτ_nn, hpw_sum]
  have hsecond :
      (m : ℝ) * (w / (Real.sqrt (2 * Real.exp 1 * N) * (m : ℝ))) =
      w / Real.sqrt (2 * Real.exp 1 * N) := by
    field_simp [hm_pos.ne']
  have hrhs :
      τ + w / Real.sqrt (2 * Real.exp 1 * N) =
      w * (Real.sqrt (Real.log (m : ℝ)) + 1 / Real.sqrt (2 * Real.exp 1)) / Real.sqrt N := by
    rw [hτ_def, Real.sqrt_div hlog_nn, Real.sqrt_mul (by positivity)]
    have hNsq : Real.sqrt N ≠ 0 := (Real.sqrt_pos.mpr hN).ne'
    have hEsq : Real.sqrt (2 * Real.exp 1) ≠ 0 := (Real.sqrt_pos.mpr (by positivity)).ne'
    field_simp [hNsq, hEsq]
  linarith

theorem stacking_regret_witness :
    let q1 : Fin 3 → ℝ := ![1, 0, 0]
    let q2 : Fin 3 → ℝ := ![0, 0, 1]
    let p : Fin 3 → ℝ := ![1, 0, 0]
    let Δw : Fin 2 → ℝ := ![1 / 2, 1 / 2]
    let pww : Fin 2 → ℝ := ![1 / 10, 0]
    expectedRPS q1 p ≤ expectedRPS (affineMix (1 / 2) q1 q2) p ∧
    (∑ j : Fin 2, Δw j * pww j ≤
      1 * (Real.sqrt (Real.log (2 : ℝ)) + 1 / Real.sqrt (2 * Real.exp 1)) / Real.sqrt 1) := by
  constructor
  · apply ordinalRPS_dominant_no_dilution
    · simp [Fin.sum_univ_three]
    · norm_num
    · norm_num
    · simp [expectedRPS, rpsSingle, cdfDistSq, cdf, indCdf, Fin.sum_univ_three, Fin.sum_univ_two]
  · apply multi_judge_regret_bound (hm := by norm_num) (hN := by norm_num) (hw := by norm_num)
    · intro j; fin_cases j <;> norm_num
    · intro j; fin_cases j <;> norm_num
    · simp [Fin.sum_univ_two]; norm_num
    · intro j
      fin_cases j
      · have hexp := Real.add_one_le_exp (-(1 / 2 : ℝ))
        have harg : -(2 * (1 : ℝ) * (1 / 2 : ℝ) ^ 2 / (1 : ℝ) ^ 2) = -(1 / 2 : ℝ) := by norm_num
        change (1 / 10 : ℝ) ≤ Real.exp (-(2 * (1 : ℝ) * (1 / 2 : ℝ) ^ 2 / (1 : ℝ) ^ 2))
        rw [harg]
        linarith
      · change (0 : ℝ) ≤ Real.exp (-(2 * (1 : ℝ) * (1 / 2 : ℝ) ^ 2 / (1 : ℝ) ^ 2))
        positivity

end

end StackingRegret119
