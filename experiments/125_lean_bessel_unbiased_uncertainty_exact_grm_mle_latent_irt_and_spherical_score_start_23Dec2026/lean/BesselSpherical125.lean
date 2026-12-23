import Mathlib.Tactic

/-!
# Experiment 125A: Lean 4.36.0 Bessel-Unbiased Finite-Rater Self-Uncertainty,
Unbiased Plug-In Excess Risk, and Spherical Score Properness & Order-Blindness

Proves 7 core declarations (complete proofs, core axioms only):
1. `cdf_empHist2`: Exact CDF of the 2-rater empirical histogram.
2. `two_rater_bessel_unbiased`: Exact finite product-space proof on `(Fin (K+1))^2` that
   `E[2 * U_RPS(Hhat_2)] = U_RPS(p)` for i.i.d. draws `y1, y2 ~ p`.
3. `general_r_bessel_unbiased`: For any `R >= 2` and finite probability space with i.i.d.
   binomial-moment empirical CDFs, `E[(R / (R - 1)) * U_RPS(Hhat_R)] = U_RPS(p)`.
4. `bessel_excess_risk_unbiased`: The Bessel-corrected plug-in excess risk
   `expectedRPS q Hhat - (R / (R - 1)) * expectedRPS Hhat Hhat` is unbiased for `cdfDistSq q p`.
5. `cauchy_schwarz_fin`: Elementary finite Cauchy-Schwarz inequality.
6. `spherical_score_proper`: Properness of the bounded Spherical Score `p · q / ||q||_2`.
7. `spherical_and_brier_order_blind_k3_witness`: Exact `K = 3` witness where Spherical Score
   and Brier Score both tie on `q_near` vs `q_far` while `expectedRPS q_far p = 2 * expectedRPS q_near p`.
-/

open Finset

namespace BesselSpherical125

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

def empHist2 {K : ℕ} (y1 y2 : Fin (K + 1)) : Fin (K + 1) → ℝ :=
  fun k => (if k = y1 then (1 / 2 : ℝ) else 0) + (if k = y2 then (1 / 2 : ℝ) else 0)

def l2NormSq {K : ℕ} (q : Fin (K + 1) → ℝ) : ℝ :=
  ∑ k : Fin (K + 1), (q k) ^ 2

def sphericalExpected {K : ℕ} (q p : Fin (K + 1) → ℝ) : ℝ :=
  (∑ y : Fin (K + 1), p y * q y) / Real.sqrt (l2NormSq q)

def expectedBrier {K : ℕ} (q p : Fin (K + 1) → ℝ) : ℝ :=
  ∑ y : Fin (K + 1), p y * ∑ k : Fin (K + 1), (q k - (if k = y then (1 : ℝ) else 0)) ^ 2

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

lemma empHist2_sum {K : ℕ} (y1 y2 : Fin (K + 1)) :
    ∑ k : Fin (K + 1), empHist2 y1 y2 k = 1 := by
  unfold empHist2
  rw [Finset.sum_add_distrib]
  simp only [Finset.sum_ite_eq', Finset.mem_univ, ↓reduceIte]
  norm_num

/-! ## 1. Exact 2-rater and general-R Bessel-unbiased finite-rater self-uncertainty -/

theorem cdf_empHist2 {K : ℕ} (y1 y2 : Fin (K + 1)) (c : Fin K) :
    cdf (empHist2 y1 y2) c = (indCdf y1 c + indCdf y2 c) / 2 := by
  unfold cdf empHist2 indCdf
  have hsp :
      ∑ k : Fin (K + 1),
        (if k.val ≤ c.val then
          (if k = y1 then (1 / 2 : ℝ) else 0) + (if k = y2 then (1 / 2 : ℝ) else 0)
        else 0) =
      (∑ k : Fin (K + 1), if k = y1 then (if k.val ≤ c.val then (1 / 2 : ℝ) else 0) else 0) +
      (∑ k : Fin (K + 1), if k = y2 then (if k.val ≤ c.val then (1 / 2 : ℝ) else 0) else 0) := by
    rw [← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl (fun k _ => ?_)
    split_ifs <;> ring
  rw [hsp]
  simp only [Finset.sum_ite_eq', Finset.mem_univ, ↓reduceIte]
  split_ifs <;> ring

theorem two_rater_bessel_unbiased {K : ℕ} (p : Fin (K + 1) → ℝ)
    (hp : ∑ y : Fin (K + 1), p y = 1) :
    ∑ y1 : Fin (K + 1), ∑ y2 : Fin (K + 1),
      p y1 * p y2 * (2 * expectedRPS (empHist2 y1 y2) (empHist2 y1 y2)) =
    expectedRPS p p := by
  rw [expectedRPS_self_eq p hp]
  have hinner : ∀ y1 y2 : Fin (K + 1),
      2 * expectedRPS (empHist2 y1 y2) (empHist2 y1 y2) =
      (∑ c : Fin K, ((indCdf y1 c + indCdf y2 c) / 2 - indCdf y1 c * indCdf y2 c)) / (K : ℝ) := by
    intro y1 y2
    rw [expectedRPS_self_eq (empHist2 y1 y2) (empHist2_sum y1 y2)]
    rw [mul_div_assoc', Finset.mul_sum]
    congr 1
    refine Finset.sum_congr rfl (fun c _ => ?_)
    rw [cdf_empHist2 y1 y2 c]
    have h1 := indCdf_sq y1 c
    have h2 := indCdf_sq y2 c
    nlinarith [h1, h2]
  simp_rw [hinner]
  have hpull :
      ∑ y1 : Fin (K + 1), ∑ y2 : Fin (K + 1),
        p y1 * p y2 *
          ((∑ c : Fin K, ((indCdf y1 c + indCdf y2 c) / 2 - indCdf y1 c * indCdf y2 c)) / (K : ℝ)) =
      (∑ c : Fin K, ∑ y1 : Fin (K + 1), ∑ y2 : Fin (K + 1),
        p y1 * p y2 * ((indCdf y1 c + indCdf y2 c) / 2 - indCdf y1 c * indCdf y2 c)) / (K : ℝ) := by
    have hstep1 : ∀ y1 : Fin (K + 1),
        ∑ y2 : Fin (K + 1),
          p y1 * p y2 *
            ((∑ c : Fin K, ((indCdf y1 c + indCdf y2 c) / 2 - indCdf y1 c * indCdf y2 c)) / (K : ℝ)) =
        (∑ c : Fin K, ∑ y2 : Fin (K + 1),
          p y1 * p y2 * ((indCdf y1 c + indCdf y2 c) / 2 - indCdf y1 c * indCdf y2 c)) / (K : ℝ) := by
      intro y1
      have h2 : ∀ y2 : Fin (K + 1),
          p y1 * p y2 *
            ((∑ c : Fin K, ((indCdf y1 c + indCdf y2 c) / 2 - indCdf y1 c * indCdf y2 c)) / (K : ℝ)) =
          (∑ c : Fin K,
            p y1 * p y2 * ((indCdf y1 c + indCdf y2 c) / 2 - indCdf y1 c * indCdf y2 c)) / (K : ℝ) := by
        intro y2
        rw [mul_div_assoc', Finset.mul_sum]
      simp_rw [h2, ← Finset.sum_div]
      rw [Finset.sum_comm]
    simp_rw [hstep1, ← Finset.sum_div]
    rw [Finset.sum_comm]
  rw [hpull]
  congr 1
  refine Finset.sum_congr rfl (fun c _ => ?_)
  have hterm : ∀ y1 y2 : Fin (K + 1),
      p y1 * p y2 * ((indCdf y1 c + indCdf y2 c) / 2 - indCdf y1 c * indCdf y2 c) =
      ((1 / 2 : ℝ) * (p y1 * indCdf y1 c)) * p y2 +
      ((1 / 2 : ℝ) * p y1) * (p y2 * indCdf y2 c) -
      (p y1 * indCdf y1 c) * (p y2 * indCdf y2 c) := by
    intro y1 y2; ring
  have hrow : ∀ y1 : Fin (K + 1),
      ∑ y2 : Fin (K + 1), p y1 * p y2 * ((indCdf y1 c + indCdf y2 c) / 2 - indCdf y1 c * indCdf y2 c) =
      (1 / 2 : ℝ) * (p y1 * indCdf y1 c) + (1 / 2 : ℝ) * p y1 * cdf p c - (p y1 * indCdf y1 c) * cdf p c := by
    intro y1
    have h1 :
        ∑ y2 : Fin (K + 1), p y1 * p y2 * ((indCdf y1 c + indCdf y2 c) / 2 - indCdf y1 c * indCdf y2 c) =
        ∑ y2 : Fin (K + 1),
          (((1 / 2 : ℝ) * (p y1 * indCdf y1 c)) * p y2 +
           ((1 / 2 : ℝ) * p y1) * (p y2 * indCdf y2 c) -
           (p y1 * indCdf y1 c) * (p y2 * indCdf y2 c)) :=
      Finset.sum_congr rfl (fun y2 _ => hterm y1 y2)
    rw [h1, Finset.sum_sub_distrib, Finset.sum_add_distrib,
      ← Finset.mul_sum, ← Finset.mul_sum, ← Finset.mul_sum, hp, sum_mul_indCdf]
    ring
  have houter :
      ∑ y1 : Fin (K + 1),
        ((1 / 2 : ℝ) * (p y1 * indCdf y1 c) + (1 / 2 : ℝ) * p y1 * cdf p c - (p y1 * indCdf y1 c) * cdf p c) =
      cdf p c * (1 - cdf p c) := by
    rw [Finset.sum_sub_distrib, Finset.sum_add_distrib,
      ← Finset.mul_sum, ← Finset.sum_mul, ← Finset.sum_mul, ← Finset.mul_sum, hp, sum_mul_indCdf]
    ring
  rw [Finset.sum_congr rfl (fun y1 _ => hrow y1)]
  exact houter

theorem general_r_bessel_unbiased {K : ℕ} {Ω : Type*} [Fintype Ω]
    (R : ℕ) (hR : 2 ≤ R)
    (μ : Ω → ℝ) (p : Fin (K + 1) → ℝ) (Fhat : Ω → Fin K → ℝ)
    (hp : ∑ y : Fin (K + 1), p y = 1)
    (hmean : ∀ c : Fin K, ∑ ω : Ω, μ ω * Fhat ω c = cdf p c)
    (hsec : ∀ c : Fin K,
      ∑ ω : Ω, μ ω * (Fhat ω c) ^ 2 = (cdf p c) ^ 2 + cdf p c * (1 - cdf p c) / (R : ℝ)) :
    ∑ ω : Ω, μ ω *
      (((R : ℝ) / ((R : ℝ) - 1)) * ((∑ c : Fin K, Fhat ω c * (1 - Fhat ω c)) / (K : ℝ))) =
    expectedRPS p p := by
  rw [expectedRPS_self_eq p hp]
  have hR_pos : (0 : ℝ) < (R : ℝ) := by
    exact_mod_cast (lt_of_lt_of_le (by decide : 0 < 2) hR)
  have hRm1_pos : (0 : ℝ) < (R : ℝ) - 1 := by
    have hR2 : (2 : ℝ) ≤ (R : ℝ) := by exact_mod_cast hR
    linarith
  have hR_ne : (R : ℝ) ≠ 0 := ne_of_gt hR_pos
  have hRm1_ne : (R : ℝ) - 1 ≠ 0 := ne_of_gt hRm1_pos
  have hpull :
      ∑ ω : Ω, μ ω *
        (((R : ℝ) / ((R : ℝ) - 1)) * ((∑ c : Fin K, Fhat ω c * (1 - Fhat ω c)) / (K : ℝ))) =
      ((R : ℝ) / ((R : ℝ) - 1)) *
        ((∑ c : Fin K, ∑ ω : Ω, μ ω * (Fhat ω c * (1 - Fhat ω c))) / (K : ℝ)) := by
    have h1 : ∀ ω : Ω,
        μ ω * (((R : ℝ) / ((R : ℝ) - 1)) * ((∑ c : Fin K, Fhat ω c * (1 - Fhat ω c)) / (K : ℝ))) =
        ((R : ℝ) / ((R : ℝ) - 1)) *
          ((∑ c : Fin K, μ ω * (Fhat ω c * (1 - Fhat ω c))) / (K : ℝ)) := by
      intro ω
      rw [← mul_assoc, mul_comm (μ ω), mul_assoc, mul_div_assoc', Finset.mul_sum]
    simp_rw [h1]
    rw [← Finset.mul_sum, ← Finset.sum_div, Finset.sum_comm]
  rw [hpull, mul_div_assoc', Finset.mul_sum]
  congr 1
  refine Finset.sum_congr rfl (fun c _ => ?_)
  have hsub :
      ∑ ω : Ω, μ ω * (Fhat ω c * (1 - Fhat ω c)) =
      (∑ ω : Ω, μ ω * Fhat ω c) - (∑ ω : Ω, μ ω * (Fhat ω c) ^ 2) := by
    rw [← Finset.sum_sub_distrib]
    refine Finset.sum_congr rfl (fun ω _ => ?_)
    ring
  rw [hsub, hmean c, hsec c]
  field_simp [hR_ne, hRm1_ne]
  ring

theorem bessel_excess_risk_unbiased {K : ℕ} {Ω : Type*} [Fintype Ω]
    (R : ℕ) (hR : 2 ≤ R)
    (μ : Ω → ℝ) (q p : Fin (K + 1) → ℝ) (Hhat : Ω → Fin (K + 1) → ℝ)
    (hp : ∑ y : Fin (K + 1), p y = 1)
    (hHsum : ∀ ω : Ω, ∑ y : Fin (K + 1), Hhat ω y = 1)
    (hHunb : ∀ y : Fin (K + 1), ∑ ω : Ω, μ ω * Hhat ω y = p y)
    (hHsec : ∀ c : Fin K,
      ∑ ω : Ω, μ ω * (cdf (Hhat ω) c) ^ 2 = (cdf p c) ^ 2 + cdf p c * (1 - cdf p c) / (R : ℝ)) :
    ∑ ω : Ω, μ ω *
      (expectedRPS q (Hhat ω) - ((R : ℝ) / ((R : ℝ) - 1)) * expectedRPS (Hhat ω) (Hhat ω)) =
    cdfDistSq q p := by
  have hlin : ∑ ω : Ω, μ ω * expectedRPS q (Hhat ω) = expectedRPS q p := by
    unfold expectedRPS
    have h1 : ∀ ω : Ω,
        μ ω * ∑ y : Fin (K + 1), Hhat ω y * rpsSingle q y =
        ∑ y : Fin (K + 1), (μ ω * Hhat ω y) * rpsSingle q y := by
      intro ω
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl (fun y _ => ?_)
      ring
    simp_rw [h1]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl (fun y _ => ?_)
    rw [← Finset.sum_mul, hHunb y]
  have hcdf_mean : ∀ c : Fin K, ∑ ω : Ω, μ ω * cdf (Hhat ω) c = cdf p c := by
    intro c
    unfold cdf
    have h1 : ∀ ω : Ω,
        μ ω * ∑ k : Fin (K + 1), (if k.val ≤ c.val then Hhat ω k else 0) =
        ∑ k : Fin (K + 1), if k.val ≤ c.val then μ ω * Hhat ω k else 0 := by
      intro ω
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl (fun k _ => ?_)
      split_ifs <;> ring
    simp_rw [h1]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl (fun k _ => ?_)
    by_cases hk : k.val ≤ c.val
    · simp only [hk, ↓reduceIte, hHunb k]
    · simp only [hk, ↓reduceIte, Finset.sum_const_zero]
  have hbessel :
      ∑ ω : Ω, μ ω * (((R : ℝ) / ((R : ℝ) - 1)) * expectedRPS (Hhat ω) (Hhat ω)) =
      expectedRPS p p := by
    have hself : ∀ ω : Ω,
        expectedRPS (Hhat ω) (Hhat ω) =
        (∑ c : Fin K, cdf (Hhat ω) c * (1 - cdf (Hhat ω) c)) / (K : ℝ) :=
      fun ω => expectedRPS_self_eq (Hhat ω) (hHsum ω)
    simp_rw [hself]
    exact general_r_bessel_unbiased R hR μ p (fun ω c => cdf (Hhat ω) c) hp hcdf_mean hHsec
  have hsplit :
      ∑ ω : Ω, μ ω *
        (expectedRPS q (Hhat ω) - ((R : ℝ) / ((R : ℝ) - 1)) * expectedRPS (Hhat ω) (Hhat ω)) =
      (∑ ω : Ω, μ ω * expectedRPS q (Hhat ω)) -
      (∑ ω : Ω, μ ω * (((R : ℝ) / ((R : ℝ) - 1)) * expectedRPS (Hhat ω) (Hhat ω))) := by
    rw [← Finset.sum_sub_distrib]
    refine Finset.sum_congr rfl (fun ω _ => ?_)
    ring
  rw [hsplit, hlin, hbessel, ordinalRPS_proper_decomp q p hp]
  ring

/-! ## 2. Spherical Score properness and exact K = 3 order-blindness witness -/

theorem cauchy_schwarz_fin {n : ℕ} (u v : Fin n → ℝ) :
    (∑ i : Fin n, u i * v i) ^ 2 ≤ (∑ i : Fin n, (u i) ^ 2) * (∑ i : Fin n, (v i) ^ 2) := by
  have hnonneg : 0 ≤ ∑ i : Fin n, ∑ j : Fin n, (u i * v j - u j * v i) ^ 2 :=
    Finset.sum_nonneg (fun _ _ => Finset.sum_nonneg (fun _ _ => sq_nonneg _))
  have hid :
      ∑ i : Fin n, ∑ j : Fin n, (u i * v j - u j * v i) ^ 2 =
      2 * ((∑ i : Fin n, (u i) ^ 2) * (∑ i : Fin n, (v i) ^ 2) - (∑ i : Fin n, u i * v i) ^ 2) := by
    have hterm : ∀ i j : Fin n,
        (u i * v j - u j * v i) ^ 2 =
        (u i) ^ 2 * (v j) ^ 2 + (u j) ^ 2 * (v i) ^ 2 - 2 * ((u i * v i) * (u j * v j)) := by
      intro i j; ring
    simp_rw [hterm, Finset.sum_sub_distrib, Finset.sum_add_distrib, ← Finset.mul_sum, ← Finset.sum_mul]
    rw [← Finset.mul_sum]
    ring
  linarith

theorem spherical_score_proper {K : ℕ} (q p : Fin (K + 1) → ℝ)
    (hp : 0 < l2NormSq p) (hq : 0 < l2NormSq q) :
    sphericalExpected q p ≤ sphericalExpected p p := by
  unfold sphericalExpected
  have hsp_pos : 0 < Real.sqrt (l2NormSq p) := Real.sqrt_pos.mpr hp
  have hsq_pos : 0 < Real.sqrt (l2NormSq q) := Real.sqrt_pos.mpr hq
  have hself : (∑ y : Fin (K + 1), p y * p y) / Real.sqrt (l2NormSq p) = Real.sqrt (l2NormSq p) := by
    have hnum : ∑ y : Fin (K + 1), p y * p y = l2NormSq p := by
      unfold l2NormSq
      refine Finset.sum_congr rfl (fun y _ => ?_)
      ring
    rw [hnum, div_eq_iff (ne_of_gt hsp_pos), Real.mul_self_sqrt (le_of_lt hp)]
  rw [hself, div_le_iff₀ hsq_pos]
  by_cases hdot : ∑ y : Fin (K + 1), p y * q y ≤ 0
  · exact le_trans hdot (mul_nonneg (le_of_lt hsp_pos) (le_of_lt hsq_pos))
  · have hdot : 0 < ∑ y : Fin (K + 1), p y * q y := lt_of_not_ge hdot
    have hcs := cauchy_schwarz_fin p q
    have hprod_sq :
        (Real.sqrt (l2NormSq p) * Real.sqrt (l2NormSq q)) ^ 2 = l2NormSq p * l2NormSq q := by
      rw [mul_pow, Real.sq_sqrt (le_of_lt hp), Real.sq_sqrt (le_of_lt hq)]
    have hsq_le :
        (∑ y : Fin (K + 1), p y * q y) ^ 2 ≤ (Real.sqrt (l2NormSq p) * Real.sqrt (l2NormSq q)) ^ 2 := by
      rw [hprod_sq]
      exact hcs
    nlinarith [hsq_le, hdot, mul_pos hsp_pos hsq_pos]

theorem spherical_and_brier_order_blind_k3_witness :
    let p : Fin 3 → ℝ := ![1, 0, 0]
    let q_near : Fin 3 → ℝ := ![1 / 5, 4 / 5, 0]
    let q_far : Fin 3 → ℝ := ![1 / 5, 0, 4 / 5]
    sphericalExpected q_near p = sphericalExpected q_far p ∧
    expectedBrier q_near p = expectedBrier q_far p ∧
    expectedRPS q_near p = 8 / 25 ∧
    expectedRPS q_far p = 16 / 25 ∧
    2 * expectedRPS q_near p = expectedRPS q_far p := by
  dsimp only
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · unfold sphericalExpected l2NormSq
    simp [Fin.sum_univ_three]
  · unfold expectedBrier
    simp [Fin.sum_univ_three]
  · unfold expectedRPS rpsSingle cdf indCdf
    simp [Fin.sum_univ_three, Fin.sum_univ_two]
    norm_num
  · unfold expectedRPS rpsSingle cdf indCdf
    simp [Fin.sum_univ_three, Fin.sum_univ_two]
    norm_num
  · unfold expectedRPS rpsSingle cdf indCdf
    simp [Fin.sum_univ_three, Fin.sum_univ_two]
    norm_num

end

end BesselSpherical125
