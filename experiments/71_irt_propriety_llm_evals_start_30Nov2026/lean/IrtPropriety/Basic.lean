import Mathlib

/-!
# Experiment 71: IRT propriety, finite case

1. Log loss is strictly proper on a finite outcome set (full-support truth).
2. Affine non-identifiability of the 2PL logit `a_j (θ_i - b_j)`.
3. MLE over a finite family: expected log loss and KL to the truth order the family identically,
   and every member's KL is positive when the truth is not in the family.
4. Rasch ruler lemma: for fixed difficulties `θ ↦ Σ_j σ(θ - b_j) + λ θ` (λ ≥ 0; λ = 1 is the
   standard normal prior used by the fits) is strictly increasing, so solutions of the 1PL score
   equation are ordered exactly as the raw scores.
-/

open Finset BigOperators

namespace IrtPropriety

section LogLoss

variable {Ω : Type*} [Fintype Ω]

/-- Expected log loss of forecast `q` when outcomes follow `p`. -/
noncomputable def expLogLoss (p q : Ω → ℝ) : ℝ := ∑ ω, p ω * (-Real.log (q ω))

/-- Kullback–Leibler divergence `KL(p ‖ q)`. -/
noncomputable def kl (p q : Ω → ℝ) : ℝ := ∑ ω, p ω * Real.log (p ω / q ω)

/-- Expected log loss minus the entropy is the KL divergence. -/
theorem expLogLoss_sub_self (p q : Ω → ℝ) (hp : ∀ ω, 0 < p ω) (hq : ∀ ω, 0 < q ω) :
    expLogLoss p q - expLogLoss p p = kl p q := by
  unfold expLogLoss kl
  rw [← Finset.sum_sub_distrib]
  refine Finset.sum_congr rfl (fun ω _ => ?_)
  rw [Real.log_div (ne_of_gt (hp ω)) (ne_of_gt (hq ω))]
  ring

/-- Per-term Gibbs bound: `p - q ≤ p log (p / q)`. -/
theorem term_ge (x y : ℝ) (hx : 0 < x) (hy : 0 < y) : x - y ≤ x * Real.log (x / y) := by
  have h1 : Real.log (y / x) ≤ y / x - 1 := Real.log_le_sub_one_of_pos (div_pos hy hx)
  have h2 : Real.log (x / y) = - Real.log (y / x) := by
    rw [Real.log_div (ne_of_gt hx) (ne_of_gt hy), Real.log_div (ne_of_gt hy) (ne_of_gt hx)]; ring
  have h3 : x * (y / x - 1) = y - x := by field_simp
  rw [h2]
  nlinarith [mul_le_mul_of_nonneg_left h1 (le_of_lt hx)]

/-- Strict per-term bound when `x ≠ y`. -/
theorem term_gt (x y : ℝ) (hx : 0 < x) (hy : 0 < y) (hne : x ≠ y) :
    x - y < x * Real.log (x / y) := by
  have hne' : y / x ≠ 1 := by
    intro h; apply hne; field_simp at h; linarith
  have h1 : Real.log (y / x) < y / x - 1 := Real.log_lt_sub_one_of_pos (div_pos hy hx) hne'
  have h2 : Real.log (x / y) = - Real.log (y / x) := by
    rw [Real.log_div (ne_of_gt hx) (ne_of_gt hy), Real.log_div (ne_of_gt hy) (ne_of_gt hx)]; ring
  have h3 : x * (y / x - 1) = y - x := by field_simp
  rw [h2]
  nlinarith [mul_lt_mul_of_pos_left h1 hx]

/-- Gibbs' inequality on a finite outcome set. -/
theorem kl_nonneg (p q : Ω → ℝ) (hp : ∀ ω, 0 < p ω) (hq : ∀ ω, 0 < q ω)
    (hsp : ∑ ω, p ω = 1) (hsq : ∑ ω, q ω = 1) : 0 ≤ kl p q := by
  have h : ∑ ω, (p ω - q ω) ≤ kl p q :=
    Finset.sum_le_sum (fun ω _ => term_ge (p ω) (q ω) (hp ω) (hq ω))
  rw [Finset.sum_sub_distrib, hsp, hsq] at h
  linarith

/-- KL is positive when `q ≠ p`. -/
theorem kl_pos (p q : Ω → ℝ) (hp : ∀ ω, 0 < p ω) (hq : ∀ ω, 0 < q ω)
    (hsp : ∑ ω, p ω = 1) (hsq : ∑ ω, q ω = 1) (hne : q ≠ p) : 0 < kl p q := by
  obtain ⟨ω0, hω0'⟩ := Function.ne_iff.1 hne
  have hω0 : p ω0 ≠ q ω0 := Ne.symm hω0'
  have h : ∑ ω, (p ω - q ω) < kl p q :=
    Finset.sum_lt_sum (fun ω _ => term_ge (p ω) (q ω) (hp ω) (hq ω))
      ⟨ω0, Finset.mem_univ _, term_gt (p ω0) (q ω0) (hp ω0) (hq ω0) hω0⟩
  rw [Finset.sum_sub_distrib, hsp, hsq] at h
  linarith

/-- **Log loss is strictly proper** on a finite outcome set: the truthful forecast has strictly
lower expected log loss than every other full-support forecast. -/
theorem logLoss_strictly_proper (p q : Ω → ℝ) (hp : ∀ ω, 0 < p ω) (hq : ∀ ω, 0 < q ω)
    (hsp : ∑ ω, p ω = 1) (hsq : ∑ ω, q ω = 1) (hne : q ≠ p) :
    expLogLoss p p < expLogLoss p q := by
  have := kl_pos p q hp hq hsp hsq hne
  have h2 := expLogLoss_sub_self p q hp hq
  linarith

/-- Binary case (one IRT cell): the Bernoulli log loss is strictly proper. -/
theorem bernoulli_logLoss_strictly_proper (p q : ℝ) (hp0 : 0 < p) (hp1 : p < 1)
    (hq0 : 0 < q) (hq1 : q < 1) (hne : q ≠ p) :
    p * (-Real.log p) + (1 - p) * (-Real.log (1 - p))
      < p * (-Real.log q) + (1 - p) * (-Real.log (1 - q)) := by
  let P : Bool → ℝ := fun b => if b then p else 1 - p
  let Q : Bool → ℝ := fun b => if b then q else 1 - q
  have hP : ∀ b, 0 < P b := by intro b; cases b <;> simp [P] <;> linarith
  have hQ : ∀ b, 0 < Q b := by intro b; cases b <;> simp [Q] <;> linarith
  have hsP : ∑ b, P b = 1 := by simp [P]
  have hsQ : ∑ b, Q b = 1 := by simp [Q]
  have hne' : Q ≠ P := by
    intro h; apply hne; have := congrFun h true; simpa [P, Q] using this
  have := logLoss_strictly_proper P Q hP hQ hsP hsQ hne'
  simp only [expLogLoss, Fintype.sum_bool, P, Q, ite_true, Bool.false_eq_true, ite_false] at this
  linarith

end LogLoss

section Affine

variable {ι κ : Type*}

/-- 2PL logit in the `a_j (θ_i - b_j)` parameterization. -/
def logit2PL (θ : ι → ℝ) (a b : κ → ℝ) (i : ι) (j : κ) : ℝ := a j * (θ i - b j)

/-- **Affine non-identifiability.** `θ ↦ cθ + d`, `a ↦ a / c`, `b ↦ c b + d` leaves every logit
unchanged. -/
theorem logit2PL_affine_invariant (θ : ι → ℝ) (a b : κ → ℝ) (c d : ℝ) (hc : c ≠ 0) :
    logit2PL (fun i => c * θ i + d) (fun j => a j / c) (fun j => c * b j + d) = logit2PL θ a b := by
  funext i j
  unfold logit2PL
  field_simp
  ring

/-- Hence any likelihood (any function of the logit table) is unchanged. -/
theorem likelihood_affine_invariant (L : (ι → κ → ℝ) → ℝ) (θ : ι → ℝ) (a b : κ → ℝ) (c d : ℝ)
    (hc : c ≠ 0) :
    L (logit2PL (fun i => c * θ i + d) (fun j => a j / c) (fun j => c * b j + d))
      = L (logit2PL θ a b) := by
  rw [logit2PL_affine_invariant θ a b c d hc]

/-- The parameter-to-prediction map is not injective: whenever the transform moves some ability,
two different ability vectors give identical predictions. -/
theorem twoPL_not_identified (θ : ι → ℝ) (a b : κ → ℝ) (c d : ℝ) (hc : c ≠ 0) (i0 : ι)
    (hmove : c * θ i0 + d ≠ θ i0) :
    ∃ θ' : ι → ℝ, ∃ a' b' : κ → ℝ, θ' ≠ θ ∧ logit2PL θ' a' b' = logit2PL θ a b :=
  ⟨fun i => c * θ i + d, fun j => a j / c, fun j => c * b j + d,
    fun h => hmove (congrFun h i0), logit2PL_affine_invariant θ a b c d hc⟩

/-- Scale statements are conventions: the transform `c = -1, d = 0` flips the sign of every ability
while leaving the predictions unchanged (so "model i has positive ability" is not identified). -/
theorem sign_not_identified (θ : ι → ℝ) (a b : κ → ℝ) :
    logit2PL (fun i => -θ i) (fun j => -a j) (fun j => -b j) = logit2PL θ a b := by
  funext i j; unfold logit2PL; ring

end Affine

section Family

variable {Ω : Type*} [Fintype Ω] {K : Type*} [Fintype K] [Nonempty K]

omit [Fintype K] [Nonempty K] in
/-- **MLE over a finite family is the KL projection.** Expected log loss and KL order the family
identically (they differ by the entropy of `p`). -/
theorem logLoss_le_iff_kl_le (p : Ω → ℝ) (Q : K → Ω → ℝ) (hp : ∀ ω, 0 < p ω)
    (hQ : ∀ k ω, 0 < Q k ω) (k k' : K) :
    expLogLoss p (Q k) ≤ expLogLoss p (Q k') ↔ kl p (Q k) ≤ kl p (Q k') := by
  have h1 := expLogLoss_sub_self p (Q k) hp (hQ k)
  have h2 := expLogLoss_sub_self p (Q k') hp (hQ k')
  constructor <;> intro h <;> linarith

/-- A population log-loss minimizer exists over a finite family, it minimizes KL, and when the truth
is not in the family its KL to the truth is strictly positive. -/
theorem misspecified_projection_gap (p : Ω → ℝ) (Q : K → Ω → ℝ) (hp : ∀ ω, 0 < p ω)
    (hQ : ∀ k ω, 0 < Q k ω) (hsp : ∑ ω, p ω = 1) (hsQ : ∀ k, ∑ ω, Q k ω = 1)
    (hout : ∀ k, Q k ≠ p) :
    ∃ kstar : K, (∀ k, expLogLoss p (Q kstar) ≤ expLogLoss p (Q k)) ∧
      (∀ k, kl p (Q kstar) ≤ kl p (Q k)) ∧ 0 < kl p (Q kstar) := by
  obtain ⟨kstar, -, hmin⟩ :=
    Finset.exists_min_image Finset.univ (fun k => expLogLoss p (Q k)) Finset.univ_nonempty
  refine ⟨kstar, fun k => hmin k (Finset.mem_univ _), fun k => ?_, ?_⟩
  · exact (logLoss_le_iff_kl_le p Q hp hQ kstar k).1 (hmin k (Finset.mem_univ _))
  · exact kl_pos p (Q kstar) hp (hQ kstar) hsp (hsQ kstar) (hout kstar)

end Family

section Rasch

/-- Logistic function. -/
noncomputable def sigm (x : ℝ) : ℝ := 1 / (1 + Real.exp (-x))

theorem sigm_strictMono : StrictMono sigm := by
  intro x y hxy
  unfold sigm
  apply one_div_lt_one_div_of_lt
  · positivity
  · have : Real.exp (-y) < Real.exp (-x) := Real.exp_lt_exp.2 (by linarith)
    linarith

variable {κ : Type*} [Fintype κ] [Nonempty κ]

/-- Penalized expected score of ability `θ` under fixed difficulties `b` (λ = 0: plain MLE;
λ = 1: standard normal prior on θ). -/
noncomputable def penScore (b : κ → ℝ) (lam θ : ℝ) : ℝ := (∑ j, sigm (θ - b j)) + lam * θ

theorem penScore_strictMono (b : κ → ℝ) (lam : ℝ) (hlam : 0 ≤ lam) :
    StrictMono (penScore b lam) := by
  intro x y hxy
  unfold penScore
  have hs : ∑ j, sigm (x - b j) < ∑ j, sigm (y - b j) :=
    Finset.sum_lt_sum_of_nonempty Finset.univ_nonempty
      (fun j _ => sigm_strictMono (by linarith))
  nlinarith [mul_le_mul_of_nonneg_left (le_of_lt hxy) hlam]

/-- **Rasch ruler lemma.** If abilities `θ` solve the (penalized) 1PL score equations
`penScore b λ (θ i) = s i` for raw scores `s`, then abilities are ordered exactly as raw scores.
So on a complete response matrix the 1PL ability ranking equals the raw-score (accuracy) ranking,
whatever the true response law: Spearman and Kendall against accuracy are 1 by construction. -/
theorem rasch_rank_eq_score_rank {ι : Type*} (b : κ → ℝ) (lam : ℝ) (hlam : 0 ≤ lam)
    (θ s : ι → ℝ) (hθ : ∀ i, penScore b lam (θ i) = s i) (i i' : ι) :
    θ i < θ i' ↔ s i < s i' := by
  rw [← hθ i, ← hθ i']
  exact (penScore_strictMono b lam hlam).lt_iff_lt.symm

theorem rasch_tie_iff {ι : Type*} (b : κ → ℝ) (lam : ℝ) (hlam : 0 ≤ lam)
    (θ s : ι → ℝ) (hθ : ∀ i, penScore b lam (θ i) = s i) (i i' : ι) :
    θ i = θ i' ↔ s i = s i' := by
  rw [← hθ i, ← hθ i']
  exact (penScore_strictMono b lam hlam).injective.eq_iff.symm

end Rasch

end IrtPropriety
