import Mathlib.Tactic

/-!
# Experiment 122A: Lean 4.36.0 General J-Judge Simplex Ambiguity, Bayes Self-Uncertainty,
and Finite Probability-Space Empirical-Risk `argmin` Regret Bridge

Extends Experiment 119A (`StackingRegret119.lean`) with:
1. `cdf_simplex_comb`: CDF linearity for general J-judge mixtures.
2. `ordinalRPS_j_simplex_ambiguity`: Exact Krogh-Vedelsby ambiguity identity for J-judge
   simplex combinations on (K+1)-class ordinal nRPS.
3. `ordinalRPS_j_simplex_jensen`: Convexity (Jensen inequality) of ordinal nRPS on Delta^{J-1}.
4. `ordinalRPS_self_uncertainty_eq`: Exact identity for Bayes self-expected ordinal uncertainty
   expectedRPS q q = (sum_{c < K} F_c(q) (1 - F_c(q))) / K (selective-escalation uncertainty score).
5. `argmin_suboptimal_probs_valid`: Finite probability-space empirical-risk `argmin` bridge
   proving selProb j >= 0, sum_j selProb j <= 1, and selProb j <= pairTail j directly from ERM.
6. `end_to_end_argmin_regret_bound`: End-to-end finite-N expected deployed regret bound
   sum_omega mu(omega) Delta(jhat(omega)) <= w (sqrt(log m) + 1/sqrt(2e)) / sqrt(N).
7. `simplex_argmin_witness`: Concrete non-zero witness instantiating both J=3 simplex ambiguity
   and J=3 (m=2) end-to-end empirical-risk `argmin` regret on a 2-state probability space.
-/

open Finset

namespace SimplexArgmin122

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

def simplexMix {J K : ℕ} (w : Fin J → ℝ) (q : Fin J → Fin (K + 1) → ℝ) : Fin (K + 1) → ℝ :=
  fun k => ∑ j : Fin J, w j * q j k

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

lemma cdfDistSq_nonneg {K : ℕ} (q1 q2 : Fin (K + 1) → ℝ) :
    0 ≤ cdfDistSq q1 q2 := by
  unfold cdfDistSq
  exact div_nonneg (Finset.sum_nonneg (fun _ _ => sq_nonneg _)) (Nat.cast_nonneg K)

theorem cdf_simplex_comb {J K : ℕ} (w : Fin J → ℝ) (q : Fin J → Fin (K + 1) → ℝ) (c : Fin K) :
    cdf (simplexMix w q) c = ∑ j : Fin J, w j * cdf (q j) c := by
  unfold cdf simplexMix
  have h1 : ∀ k : Fin (K + 1),
      (if k.val ≤ c.val then ∑ j : Fin J, w j * q j k else 0) =
      ∑ j : Fin J, w j * (if k.val ≤ c.val then q j k else 0) := by
    intro k
    split_ifs
    · rfl
    · simp
  simp_rw [h1]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl (fun j _ => ?_)
  rw [Finset.mul_sum]

theorem ordinalRPS_j_simplex_ambiguity {J K : ℕ} (w : Fin J → ℝ)
    (q : Fin J → Fin (K + 1) → ℝ) (p : Fin (K + 1) → ℝ)
    (hp : ∑ y : Fin (K + 1), p y = 1) (hw : ∑ j : Fin J, w j = 1) :
    expectedRPS (simplexMix w q) p =
      (∑ j : Fin J, w j * expectedRPS (q j) p) -
      (∑ j : Fin J, w j * cdfDistSq (q j) (simplexMix w q)) := by
  rw [ordinalRPS_proper_decomp (simplexMix w q) p hp]
  have hsum_rps :
      ∑ j : Fin J, w j * expectedRPS (q j) p =
      expectedRPS p p + ∑ j : Fin J, w j * cdfDistSq (q j) p := by
    have hrew : ∀ j : Fin J, w j * expectedRPS (q j) p =
        w j * expectedRPS p p + w j * cdfDistSq (q j) p := by
      intro j
      rw [ordinalRPS_proper_decomp (q j) p hp]
      ring
    simp_rw [hrew, Finset.sum_add_distrib, ← Finset.sum_mul, hw, one_mul]
  rw [hsum_rps]
  have hcdf :
      cdfDistSq (simplexMix w q) p =
      (∑ j : Fin J, w j * cdfDistSq (q j) p) -
      (∑ j : Fin J, w j * cdfDistSq (q j) (simplexMix w q)) := by
    unfold cdfDistSq
    have hdiv : ∀ (f : Fin J → Fin K → ℝ),
        (∑ j : Fin J, w j * ((∑ c : Fin K, f j c) / (K : ℝ))) =
        (∑ c : Fin K, ∑ j : Fin J, w j * f j c) / (K : ℝ) := by
      intro f
      have hterm : ∀ j : Fin J,
          w j * ((∑ c : Fin K, f j c) / (K : ℝ)) =
          (∑ c : Fin K, w j * f j c) / (K : ℝ) := by
        intro j
        rw [mul_div_assoc', Finset.mul_sum]
      simp_rw [hterm, ← Finset.sum_div]
      rw [Finset.sum_comm]
    rw [hdiv (fun j c => (cdf (q j) c - cdf p c) ^ 2),
        hdiv (fun j c => (cdf (q j) c - cdf (simplexMix w q) c) ^ 2),
        ← sub_div, ← Finset.sum_sub_distrib]
    congr 1
    refine Finset.sum_congr rfl (fun c _ => ?_)
    set Fbar : ℝ := cdf (simplexMix w q) c
    set P : ℝ := cdf p c
    have hFbar : ∑ j : Fin J, w j * cdf (q j) c = Fbar := (cdf_simplex_comb w q c).symm
    have hstep :
        (∑ j : Fin J, w j * (cdf (q j) c - P) ^ 2) -
        (∑ j : Fin J, w j * (cdf (q j) c - Fbar) ^ 2) =
        2 * (Fbar - P) * (∑ j : Fin J, w j * cdf (q j) c) +
        (P ^ 2 - Fbar ^ 2) * (∑ j : Fin J, w j) := by
      rw [← Finset.sum_sub_distrib, Finset.mul_sum, Finset.mul_sum, ← Finset.sum_add_distrib]
      refine Finset.sum_congr rfl (fun j _ => ?_)
      ring
    rw [hstep, hFbar, hw]
    ring
  rw [hcdf]
  ring

theorem ordinalRPS_j_simplex_jensen {J K : ℕ} (w : Fin J → ℝ)
    (q : Fin J → Fin (K + 1) → ℝ) (p : Fin (K + 1) → ℝ)
    (hp : ∑ y : Fin (K + 1), p y = 1) (hw : ∑ j : Fin J, w j = 1)
    (hw_nn : ∀ j, 0 ≤ w j) :
    expectedRPS (simplexMix w q) p ≤ ∑ j : Fin J, w j * expectedRPS (q j) p := by
  rw [ordinalRPS_j_simplex_ambiguity w q p hp hw]
  have hamb : 0 ≤ ∑ j : Fin J, w j * cdfDistSq (q j) (simplexMix w q) :=
    Finset.sum_nonneg (fun j _ => mul_nonneg (hw_nn j) (cdfDistSq_nonneg _ _))
  linarith

theorem ordinalRPS_self_uncertainty_eq {K : ℕ} (q : Fin (K + 1) → ℝ)
    (hq : ∑ y : Fin (K + 1), q y = 1) :
    expectedRPS q q = (∑ c : Fin K, cdf q c * (1 - cdf q c)) / (K : ℝ) := by
  unfold expectedRPS rpsSingle
  have hrew :
      ∑ y : Fin (K + 1), q y * ((∑ c : Fin K, (cdf q c - indCdf y c) ^ 2) / (K : ℝ)) =
      (∑ c : Fin K, ∑ y : Fin (K + 1), q y * (cdf q c - indCdf y c) ^ 2) / (K : ℝ) := by
    have h1 : ∀ y : Fin (K + 1),
        q y * ((∑ c : Fin K, (cdf q c - indCdf y c) ^ 2) / (K : ℝ)) =
        (∑ c : Fin K, q y * (cdf q c - indCdf y c) ^ 2) / (K : ℝ) := by
      intro y
      rw [mul_div_assoc', Finset.mul_sum]
    simp_rw [h1, ← Finset.sum_div]
    rw [Finset.sum_comm]
  rw [hrew]
  congr 1
  refine Finset.sum_congr rfl (fun c _ => ?_)
  have hind_sq : ∀ y : Fin (K + 1), (indCdf y c) ^ 2 = indCdf y c := by
    intro y
    unfold indCdf
    split_ifs <;> norm_num
  have hexp :
      ∑ y : Fin (K + 1), q y * (cdf q c - indCdf y c) ^ 2 =
      (∑ y : Fin (K + 1), q y) * (cdf q c) ^ 2 -
      2 * cdf q c * (∑ y : Fin (K + 1), q y * indCdf y c) +
      (∑ y : Fin (K + 1), q y * indCdf y c) := by
    rw [Finset.sum_mul, Finset.mul_sum, ← Finset.sum_sub_distrib, ← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl (fun y _ => ?_)
    have hsq := hind_sq y
    calc
      q y * (cdf q c - indCdf y c) ^ 2
          = q y * (cdf q c) ^ 2 - 2 * cdf q c * (q y * indCdf y c) + q y * (indCdf y c) ^ 2 := by ring
      _ = q y * (cdf q c) ^ 2 - 2 * cdf q c * (q y * indCdf y c) + q y * indCdf y c := by rw [hsq]
  rw [hexp, hq, sum_mul_indCdf]
  ring

/-! ## 2. Finite probability-space empirical-risk `argmin` bridge & end-to-end regret bound -/

def selProb {Ω : Type*} [Fintype Ω] {m : ℕ} (μ : Ω → ℝ) (jhat : Ω → Fin (m + 1)) (j : Fin m) : ℝ :=
  ∑ ω : Ω, if jhat ω = j.succ then μ ω else 0

def pairTail {Ω : Type*} [Fintype Ω] {m : ℕ} (μ : Ω → ℝ)
    (Rhat : Fin (m + 1) → Ω → ℝ) (j : Fin m) : ℝ :=
  ∑ ω : Ω, if Rhat j.succ ω ≤ Rhat 0 ω then μ ω else 0

theorem argmin_suboptimal_probs_valid {Ω : Type*} [Fintype Ω] {m : ℕ}
    (μ : Ω → ℝ) (hμ_nn : ∀ ω, 0 ≤ μ ω) (hμ_sum : ∑ ω : Ω, μ ω = 1)
    (Rhat : Fin (m + 1) → Ω → ℝ) (jhat : Ω → Fin (m + 1))
    (herm : ∀ ω k, Rhat (jhat ω) ω ≤ Rhat k ω) :
    (∀ j, 0 ≤ selProb μ jhat j) ∧
    (∑ j : Fin m, selProb μ jhat j ≤ 1) ∧
    (∀ j, selProb μ jhat j ≤ pairTail μ Rhat j) := by
  refine ⟨?_, ?_, ?_⟩
  · intro j
    unfold selProb
    refine Finset.sum_nonneg (fun ω _ => ?_)
    split_ifs
    · exact hμ_nn ω
    · exact le_rfl
  · unfold selProb
    rw [Finset.sum_comm]
    calc
      ∑ ω : Ω, ∑ j : Fin m, (if jhat ω = j.succ then μ ω else 0)
          ≤ ∑ ω : Ω, μ ω := by
        refine Finset.sum_le_sum (fun ω _ => ?_)
        cases h : jhat ω using Fin.cases with
        | zero =>
          have hzero : ∀ j : Fin m, ¬ ((0 : Fin (m + 1)) = j.succ) :=
            fun j => (Fin.succ_ne_zero j).symm
          simp [hzero, hμ_nn ω]
        | succ j0 =>
          have hite : ∀ j : Fin m,
              (if j0.succ = j.succ then μ ω else 0) = (if j = j0 then μ ω else 0) := by
            intro j
            by_cases hj : j = j0
            · subst hj; simp
            · have hne : j0.succ ≠ j.succ := fun hEq => hj (Fin.succ_injective _ hEq).symm
              simp [hj, hne]
          simp_rw [hite]
          simp
      _ = 1 := hμ_sum
  · intro j
    unfold selProb pairTail
    refine Finset.sum_le_sum (fun ω _ => ?_)
    split_ifs with h1 h2
    · exact le_rfl
    · exfalso
      have hle : Rhat j.succ ω ≤ Rhat 0 ω := by
        have h0 := herm ω 0
        rw [h1] at h0
        exact h0
      exact h2 hle
    · exact hμ_nn ω
    · exact le_rfl

lemma mul_exp_neg_sq_le {a x : ℝ} (ha : 0 < a) (hx : 0 ≤ x) :
    x * Real.exp (-(a * x ^ 2)) ≤ 1 / Real.sqrt (2 * Real.exp 1 * a) := by
  have hlin : 2 * a * x ^ 2 ≤ Real.exp (2 * a * x ^ 2 - 1) := by
    have h1 := Real.add_one_le_exp (2 * a * x ^ 2 - 1)
    linarith
  have hmul : 2 * Real.exp 1 * a * (x * Real.exp (-(a * x ^ 2))) ^ 2 ≤ 1 := by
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

lemma multi_judge_regret_core {m : ℕ} (hm : 1 ≤ m) {N w : ℝ} (hN : 0 < N) (hw : 0 < w)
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

theorem end_to_end_argmin_regret_bound {Ω : Type*} [Fintype Ω] {m : ℕ}
    (hm : 1 ≤ m) {N w : ℝ} (hN : 0 < N) (hw : 0 < w)
    (μ : Ω → ℝ) (hμ_nn : ∀ ω, 0 ≤ μ ω) (hμ_sum : ∑ ω : Ω, μ ω = 1)
    (Rhat : Fin (m + 1) → Ω → ℝ) (jhat : Ω → Fin (m + 1))
    (herm : ∀ ω k, Rhat (jhat ω) ω ≤ Rhat k ω)
    (Δ : Fin m → ℝ) (hΔ : ∀ j, 0 ≤ Δ j)
    (hpair : ∀ j, pairTail μ Rhat j ≤ Real.exp (-(2 * N * (Δ j) ^ 2 / w ^ 2))) :
    ∑ ω : Ω, μ ω * (Fin.cases (0 : ℝ) Δ (jhat ω)) ≤
      w * (Real.sqrt (Real.log (m : ℝ)) + 1 / Real.sqrt (2 * Real.exp 1)) / Real.sqrt N := by
  have hvalid := argmin_suboptimal_probs_valid μ hμ_nn hμ_sum Rhat jhat herm
  have hexp_eq :
      ∑ ω : Ω, μ ω * (Fin.cases (0 : ℝ) Δ (jhat ω)) =
      ∑ j : Fin m, Δ j * selProb μ jhat j := by
    unfold selProb
    simp_rw [Finset.mul_sum]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl (fun ω _ => ?_)
    cases h : jhat ω using Fin.cases with
    | zero =>
      have hzero : ∀ j : Fin m, ¬ ((0 : Fin (m + 1)) = j.succ) :=
        fun j => (Fin.succ_ne_zero j).symm
      simp [hzero]
    | succ j0 =>
      have hite : ∀ j : Fin m,
          Δ j * (if j0.succ = j.succ then μ ω else 0) = (if j = j0 then Δ j * μ ω else 0) := by
        intro j
        by_cases hj : j = j0
        · subst hj; simp
        · have hne : j0.succ ≠ j.succ := fun hEq => hj (Fin.succ_injective _ hEq).symm
          simp [hj, hne]
      simp_rw [hite]
      simp [mul_comm]
  rw [hexp_eq]
  exact multi_judge_regret_core hm hN hw Δ (selProb μ jhat) hΔ hvalid.1 hvalid.2.1
    (fun j => le_trans (hvalid.2.2 j) (hpair j))

theorem simplex_argmin_witness :
    let w : Fin 3 → ℝ := ![1 / 3, 1 / 3, 1 / 3]
    let q : Fin 3 → Fin 3 → ℝ := ![ ![1, 0, 0], ![0, 1, 0], ![0, 0, 1] ]
    let p : Fin 3 → ℝ := ![1 / 3, 1 / 3, 1 / 3]
    let μ : Fin 2 → ℝ := ![9 / 10, 1 / 10]
    let _Rhat : Fin 3 → Fin 2 → ℝ := ![ ![0, 1], ![1, 0], ![2, 2] ]
    let jhat : Fin 2 → Fin 3 := ![0, 1]
    let Δ : Fin 2 → ℝ := ![1 / 2, 1 / 2]
    expectedRPS (simplexMix w q) p ≤ ∑ j : Fin 3, w j * expectedRPS (q j) p ∧
    (∑ ω : Fin 2, μ ω * (Fin.cases (0 : ℝ) Δ (jhat ω)) ≤
      1 * (Real.sqrt (Real.log (2 : ℝ)) + 1 / Real.sqrt (2 * Real.exp 1)) / Real.sqrt 1) := by
  constructor
  · apply ordinalRPS_j_simplex_jensen
    · simp [Fin.sum_univ_three]; norm_num
    · simp [Fin.sum_univ_three]; norm_num
    · intro j; fin_cases j <;> norm_num
  · apply end_to_end_argmin_regret_bound (hm := by norm_num) (hN := by norm_num) (hw := by norm_num)
      (Rhat := (![ ![0, 1], ![1, 0], ![2, 2] ] : Fin 3 → Fin 2 → ℝ))
    · intro ω; fin_cases ω <;> norm_num
    · simp [Fin.sum_univ_two]; norm_num
    · intro ω k; fin_cases ω <;> fin_cases k <;> norm_num
    · intro j; fin_cases j <;> norm_num
    · intro j
      fin_cases j
      · have hexp := Real.add_one_le_exp (-(1 / 2 : ℝ))
        have harg : -(2 * (1 : ℝ) * (1 / 2 : ℝ) ^ 2 / (1 : ℝ) ^ 2) = -(1 / 2 : ℝ) := by norm_num
        have htail : pairTail (![9 / 10, 1 / 10] : Fin 2 → ℝ) (![ ![0, 1], ![1, 0], ![2, 2] ] : Fin 3 → Fin 2 → ℝ) 0 = 1 / 10 := by
          simp [pairTail, Fin.sum_univ_two]; norm_num
        change pairTail (![9 / 10, 1 / 10] : Fin 2 → ℝ) (![ ![0, 1], ![1, 0], ![2, 2] ] : Fin 3 → Fin 2 → ℝ) 0 ≤
          Real.exp (-(2 * (1 : ℝ) * (1 / 2 : ℝ) ^ 2 / (1 : ℝ) ^ 2))
        rw [htail, harg]
        linarith
      · have htail : pairTail (![9 / 10, 1 / 10] : Fin 2 → ℝ) (![ ![0, 1], ![1, 0], ![2, 2] ] : Fin 3 → Fin 2 → ℝ) 1 = 0 := by
          simp [pairTail, Fin.sum_univ_two]; norm_num
        change pairTail (![9 / 10, 1 / 10] : Fin 2 → ℝ) (![ ![0, 1], ![1, 0], ![2, 2] ] : Fin 3 → Fin 2 → ℝ) 1 ≤
          Real.exp (-(2 * (1 : ℝ) * (1 / 2 : ℝ) ^ 2 / (1 : ℝ) ^ 2))
        rw [htail]
        positivity

end

end SimplexArgmin122
