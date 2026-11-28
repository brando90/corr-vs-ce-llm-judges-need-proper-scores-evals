/-
Mega QA 28 Nov 2026 (second pass; Codex gpt-6.2-astra ultra and Fable 5.2 max): closed instances and one general identity
behind four statements that were corrected in the paper.

  1. `pair_disagreement`, `pair_estimator_brier` (general K, reals): two independent ratings Y1, Y2 of one item with law p give an unbiased
     estimate of the normalized-Brier uncertainty term (1 - sum p^2)/2, namely (1/2) * 1[Y1 != Y2]. General statement.
  2. `rps_agreement_counterexample` (K = 3, rationals): the laws (1/2, 1/2, 0) and (1/2, 0, 1/2) have the same exact-label agreement
     probability 1/2 but normalized-RPS uncertainty terms 1/8 and 1/4, so label agreement alone does not determine the RPS term.
     Closed instance, not a general statement.
  3. `panel_majority_counterexample` (rationals): two independent binary votes with P(1) = 3/5 and ties assigned to 0: the panel verdict is 1
     with probability 9/25 and 0 with probability 16/25, so the verdict that maximizes agreement with the panel majority is not the
     population mode. Closed instance, not a general statement.
  4. `affine_refit_sign_example` (rationals): Y = S and Y = -S on the three points 0, 1, 2 have the same zero refit error and covariances
     of opposite sign with S. Closed instance; the general sign flip is `Point2.FinLaw.pearson_affine_neg` (docs/notes/point2_support_27Nov2026/lean).

  5. `decomposition_any_score` (general, finite types, reals): E S(q,Y) = E S(pbar,Y) - E d(pbar,p_q) + E d(q,p_q) for an ARBITRARY score
     function S (no propriety), with d(q,p) = sum_y p y (S q y - S p y). General statement for finite laws (numerics: check N7).
  6. `no_unbiased_estimator_one_rating` (reals): no function of one binary rating has expectation p (1 - p) for every p in [0, 1].
     Closed instance (one item, two categories, Brier-type term); not the statement for every K.
  7. `pair_estimator_rps_three` (K = 3, reals): the pair estimate |Y1 - Y2| / 4 has expectation equal to the normalized-RPS uncertainty term for
     every probability vector on three ordered labels. Special case K = 3.

Not proved here (numerically checked only, Lean pending): the general-K statement that |Y1 - Y2| / (2 (K - 1)) is unbiased for the normalized-RPS
uncertainty term (experiments/63_*/scripts/claims_numerics.py, check N2, 600 laws, K = 2..6).
No unfinished proofs and no new axioms; #print axioms at the end.
-/
import Mathlib

open Finset BigOperators

namespace MegaQA

/-- 1a. Probability that two independent draws from `p` differ, for a probability vector `p`. -/
theorem pair_disagreement {K : ℕ} (p : Fin K → ℝ) (hsum : ∑ i, p i = 1) :
    (∑ i, ∑ j, p i * p j * (if i = j then (0:ℝ) else 1)) = 1 - ∑ i, p i ^ 2 := by
  have h1 : ∀ i j : Fin K, p i * p j * (if i = j then (0:ℝ) else 1)
      = p i * p j - p i * p j * (if i = j then (1:ℝ) else 0) := by
    intro i j; split_ifs <;> ring
  simp only [h1, Finset.sum_sub_distrib]
  have h2 : (∑ i, ∑ j, p i * p j) = 1 := by
    rw [← Finset.sum_mul_sum, hsum]; ring
  have h3 : (∑ i, ∑ j, p i * p j * (if i = j then (1:ℝ) else 0)) = ∑ i, p i ^ 2 := by
    apply Finset.sum_congr rfl
    intro i _
    rw [Finset.sum_eq_single i]
    · simp [sq]
    · intro j _ hji; simp [Ne.symm hji]
    · intro h; exact absurd (Finset.mem_univ i) h
  rw [h2, h3]

/-- 1b. The normalized-Brier uncertainty term of the truthful forecast `p` is the expected value of half the disagreement indicator of two
independent draws from `p`. -/
theorem pair_estimator_brier {K : ℕ} (p : Fin K → ℝ) (hsum : ∑ i, p i = 1) :
    (∑ y, p y * ((1/2:ℝ) * ∑ j, (p j - (if j = y then (1:ℝ) else 0)) ^ 2))
      = ∑ i, ∑ j, p i * p j * ((1/2:ℝ) * (if i = j then (0:ℝ) else 1)) := by
  have hL : (∑ y, p y * ((1/2:ℝ) * ∑ j, (p j - (if j = y then (1:ℝ) else 0)) ^ 2)) = (1/2:ℝ) * (1 - ∑ j, p j ^ 2) := by
    have expand : ∀ y : Fin K, (∑ j, (p j - (if j = y then (1:ℝ) else 0)) ^ 2)
        = (∑ j, p j ^ 2) - 2 * p y + 1 := by
      intro y
      have h1 : ∀ j : Fin K, (p j - (if j = y then (1:ℝ) else 0)) ^ 2
          = p j ^ 2 - 2 * p j * (if j = y then (1:ℝ) else 0) + (if j = y then (1:ℝ) else 0) := by
        intro j; split_ifs <;> ring
      simp only [h1, Finset.sum_add_distrib, Finset.sum_sub_distrib]
      simp [Finset.sum_ite_eq']
    simp only [expand]
    set S := ∑ j, p j ^ 2 with hS
    have hy : ∀ y : Fin K, p y * ((1/2:ℝ) * (S - 2 * p y + 1)) = ((1/2:ℝ) * S + 1/2) * p y - p y ^ 2 := by
      intro y; ring
    rw [Finset.sum_congr rfl (fun y _ => hy y), Finset.sum_sub_distrib, ← Finset.mul_sum, hsum]
    ring
  have hR : (∑ i, ∑ j, p i * p j * ((1/2:ℝ) * (if i = j then (0:ℝ) else 1)))
      = (1/2:ℝ) * (∑ i, ∑ j, p i * p j * (if i = j then (0:ℝ) else 1)) := by
    rw [Finset.mul_sum]
    apply Finset.sum_congr rfl; intro i _
    rw [Finset.mul_sum]
    apply Finset.sum_congr rfl; intro j _
    ring
  rw [hL, hR, pair_disagreement p hsum]

/-- 2. Normalized RPS uncertainty term on three ordered labels, from the per-threshold expected squared errors `P_t (1 - P_t)`
divided by `K - 1 = 2`; the exact-label agreement probability is the sum of squares. -/
theorem rps_agreement_counterexample :
    let agree : (Fin 3 → ℚ) → ℚ := fun p => ∑ i, p i ^ 2
    let unc : (Fin 3 → ℚ) → ℚ := fun p => ((p 0) * (1 - p 0) + (p 0 + p 1) * (1 - (p 0 + p 1))) / 2
    let a : Fin 3 → ℚ := ![1/2, 1/2, 0]
    let b : Fin 3 → ℚ := ![1/2, 0, 1/2]
    agree a = 1/2 ∧ agree b = 1/2 ∧ unc a = 1/8 ∧ unc b = 1/4 ∧ unc a ≠ unc b := by
  intro agree unc a b
  refine ⟨?_, ?_, ?_, ?_, ?_⟩ <;> simp [agree, unc, a, b, Fin.sum_univ_three] <;> norm_num

/-- 3. Two independent binary votes with P(vote = 1) = 3/5, ties assigned to label 0: the probability that the panel majority is 1
(both votes 1) is 9/25, and that it is 0 is 16/25. -/
theorem panel_majority_counterexample :
    let p1 : ℚ := 3/5
    p1 * p1 = 9/25 ∧ 1 - p1 * p1 = 16/25 ∧ (1/2 : ℚ) < p1 ∧ p1 * p1 < 1/2 := by
  intro p1
  refine ⟨?_, ?_, ?_, ?_⟩ <;> norm_num [p1]

/-- 4. Y = S and Y = -S on the points 0, 1, 2 (uniform): the covariance with S is 2/3 and -2/3, and the best affine refit of Y on S has
zero error in both cases (slope 1 with intercept 0, and slope -1 with intercept 0). -/
theorem affine_refit_sign_example :
    let s : Fin 3 → ℚ := ![0, 1, 2]
    let cov : (Fin 3 → ℚ) → ℚ := fun y => (∑ i, (s i - 1) * (y i - (∑ j, y j) / 3)) / 3
    let err : ℚ → ℚ → (Fin 3 → ℚ) → ℚ := fun a b y => (∑ i, (y i - (a + b * s i)) ^ 2) / 3
    cov (fun i => s i) = 2/3 ∧ cov (fun i => - s i) = -2/3 ∧
    err 0 1 (fun i => s i) = 0 ∧ err 0 (-1) (fun i => - s i) = 0 := by
  intro s cov err
  refine ⟨?_, ?_, ?_, ?_⟩ <;> simp [s, cov, err, Fin.sum_univ_three] <;> norm_num

/-- 5. The decomposition identity needs no propriety. `A` indexes the issued forecast values, `Y` the outcomes; `w a` is the probability of issuing
value `a`, `p a` the conditional law of the outcome given `a`, `q a` the forecast issued at `a`, `pbar` the marginal law, and `S` any score. -/
theorem decomposition_any_score {A Y : Type*} [Fintype A] [Fintype Y]
    (w : A → ℝ) (p q : A → Y → ℝ) (pbar : Y → ℝ) (hpbar : ∀ y, pbar y = ∑ a, w a * p a y)
    (S : (Y → ℝ) → Y → ℝ) :
    (∑ a, w a * ∑ y, p a y * S (q a) y)
      = (∑ y, pbar y * S pbar y)
        - (∑ a, w a * ∑ y, p a y * (S pbar y - S (p a) y))
        + (∑ a, w a * ∑ y, p a y * (S (q a) y - S (p a) y)) := by
  have h1 : (∑ y, pbar y * S pbar y) = ∑ a, w a * ∑ y, p a y * S pbar y := by
    have e : ∀ y, pbar y * S pbar y = ∑ a, w a * (p a y * S pbar y) := by
      intro y
      rw [hpbar y, Finset.sum_mul]
      apply Finset.sum_congr rfl
      intro a _
      ring
    simp only [e]
    rw [Finset.sum_comm]
    apply Finset.sum_congr rfl
    intro a _
    rw [Finset.mul_sum]
  simp only [mul_sub, Finset.sum_sub_distrib]
  rw [h1]
  ring

/-- 6. One binary rating cannot give an unbiased estimate of `p (1 - p)` for every `p`: the expectation `p f(true) + (1 - p) f(false)` of any
estimator is affine in `p`. -/
theorem no_unbiased_estimator_one_rating :
    ¬ ∃ f : Bool → ℝ, ∀ p : ℝ, 0 ≤ p → p ≤ 1 → p * f true + (1 - p) * f false = p * (1 - p) := by
  rintro ⟨f, hf⟩
  have h0 := hf 0 le_rfl zero_le_one
  have h1 := hf 1 zero_le_one le_rfl
  have h2 := hf (1/2) (by norm_num) (by norm_num)
  simp at h0 h1
  rw [h0, h1] at h2
  norm_num at h2

/-- 7. Special case K = 3: the pair estimate `|Y1 - Y2| / (2 (K - 1)) = |Y1 - Y2| / 4` has expectation equal to the normalized-RPS
uncertainty term `(P_0 (1 - P_0) + P_1 (1 - P_1)) / 2` for every probability vector `p` on three ordered labels, `P_t` the cumulative sums. -/
theorem pair_estimator_rps_three (p : Fin 3 → ℝ) (hsum : ∑ i, p i = 1) :
    (∑ i, ∑ j, p i * p j * (|((i : ℕ) : ℝ) - ((j : ℕ) : ℝ)| / 4))
      = (p 0 * (1 - p 0) + (p 0 + p 1) * (1 - (p 0 + p 1))) / 2 := by
  have h2 : p 2 = 1 - p 0 - p 1 := by
    simp [Fin.sum_univ_three] at hsum
    linarith
  simp [Fin.sum_univ_three, h2]
  norm_num [abs_of_nonneg, abs_of_nonpos]
  ring

end MegaQA

#print axioms MegaQA.pair_disagreement
#print axioms MegaQA.pair_estimator_brier
#print axioms MegaQA.rps_agreement_counterexample
#print axioms MegaQA.panel_majority_counterexample
#print axioms MegaQA.affine_refit_sign_example
#print axioms MegaQA.decomposition_any_score
#print axioms MegaQA.no_unbiased_estimator_one_rating
#print axioms MegaQA.pair_estimator_rps_three
