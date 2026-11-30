import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Algebra.BigOperators.Group.Finset.Basic
import Mathlib.Tactic

/-!
# Experiment 72 Lean 4 Formal Audit: IRT Properness, Misspecification, and Validation

Toolchain: `leanprover/lean4:v4.36.0` (Mathlib `v4.36.0`).
All public theorems are machine-checked with zero `sorry` and only the standard
three axioms (`propext`, `Classical.choice`, `Quot.sound`).

Six theorem groups:
1. MLE / cross-entropy strict properness on observables when well-specified.
2. Latent scale and sign non-identifiability (1PL shift, 2PL affine + sign flip, GRM).
3. Unidimensional graphical-model impossibility: both stochastic ordering (a > 0) AND
   rank-1 logit-difference determinant = 0 (unrestricted a ∈ ℝ), yielding a strictly positive KL floor.
4. Conditional / local independence: 2x2 product-law KL Pythagorean identity and CMI floor.
5. IRT discrimination a_j is shift-invariant and not strictly proper (rank reversal witness).
6. Correlation-based IRT validation preserves order/r=1 under affine bias while allowing
   unbounded MSE and subgroup ranking reversals.
-/

open scoped BigOperators

namespace IrtAudit

/-! ## Foundation: Logistic sigmoid and logit over ℝ -/

noncomputable def sigmoid (x : ℝ) : ℝ := 1 / (1 + Real.exp (-x))

noncomputable def logit (p : ℝ) : ℝ := Real.log (p / (1 - p))

theorem sigmoid_pos (x : ℝ) : 0 < sigmoid x := by
  unfold sigmoid
  positivity

theorem sigmoid_lt_one (x : ℝ) : sigmoid x < 1 := by
  unfold sigmoid
  have hexp : 0 < Real.exp (-x) := Real.exp_pos (-x)
  rw [div_lt_one (by linarith)]
  linarith

theorem sigmoid_strictMono : StrictMono sigmoid := by
  intro x y hxy
  unfold sigmoid
  have hx : 0 < 1 + Real.exp (-x) := by positivity
  have hy : 0 < 1 + Real.exp (-y) := by positivity
  rw [div_lt_div_iff₀ hx hy]
  simp only [one_mul]
  have hlt : Real.exp (-y) < Real.exp (-x) := Real.exp_lt_exp.mpr (by linarith)
  linarith

theorem sigmoid_injective : Function.Injective sigmoid :=
  sigmoid_strictMono.injective

theorem sigmoid_neg (x : ℝ) : sigmoid (-x) = 1 - sigmoid x := by
  unfold sigmoid
  have hexp : 0 < Real.exp (-x) := Real.exp_pos (-x)
  have hexp2 : Real.exp x = (Real.exp (-x))⁻¹ := by
    rw [← Real.exp_neg, neg_neg]
  simp only [neg_neg]
  rw [hexp2]
  field_simp [hexp.ne']
  ring

theorem logit_sigmoid (x : ℝ) : logit (sigmoid x) = x := by
  unfold logit sigmoid
  have hexp : 0 < Real.exp (-x) := Real.exp_pos (-x)
  have hpos : 1 + Real.exp (-x) ≠ 0 := by linarith
  have h1 : 1 - 1 / (1 + Real.exp (-x)) = Real.exp (-x) / (1 + Real.exp (-x)) := by
    field_simp [hpos]
    ring
  rw [h1]
  have hexp_mul : Real.exp (-x) * Real.exp x = 1 := by
    rw [← Real.exp_add]
    simp
  have h2 : (1 / (1 + Real.exp (-x))) / (Real.exp (-x) / (1 + Real.exp (-x))) = Real.exp x := by
    field_simp [hpos, hexp.ne']
    linarith [hexp_mul]
  rw [h2, Real.log_exp]

theorem sigmoid_logit {p : ℝ} (hp0 : 0 < p) (hp1 : p < 1) : sigmoid (logit p) = p := by
  unfold logit sigmoid
  have h1mp : 0 < 1 - p := by linarith
  have hratio : 0 < p / (1 - p) := div_pos hp0 h1mp
  rw [Real.exp_neg, Real.exp_log hratio]
  field_simp [hp0.ne', h1mp.ne']
  ring

/-! ## Group 1: MLE / Cross-Entropy Strict Properness on Observables -/

noncomputable def bernoulliKL (p q : ℝ) : ℝ :=
  p * Real.log (p / q) + (1 - p) * Real.log ((1 - p) / (1 - q))

noncomputable def bernoulliNLL (p q : ℝ) : ℝ :=
  -(p * Real.log q + (1 - p) * Real.log (1 - q))

noncomputable def catKL {ι : Type*} [Fintype ι] (p q : ι → ℝ) : ℝ :=
  ∑ k : ι, p k * Real.log (p k / q k)

noncomputable def catNLL {ι : Type*} [Fintype ι] (p q : ι → ℝ) : ℝ :=
  -∑ k : ι, p k * Real.log (q k)

theorem catKL_nonneg {ι : Type*} [Fintype ι] {p q : ι → ℝ}
    (hp : ∀ k, 0 < p k) (hq : ∀ k, 0 < q k)
    (hsum_p : ∑ k, p k = 1) (hsum_q : ∑ k, q k = 1) :
    0 ≤ catKL p q := by
  unfold catKL
  have hterm : ∀ k, p k - q k ≤ p k * Real.log (p k / q k) := by
    intro k
    have hpos : 0 < q k / p k := div_pos (hq k) (hp k)
    have hlog := Real.log_le_sub_one_of_pos hpos
    have hmul := mul_le_mul_of_nonneg_left hlog (hp k).le
    have hdiv : Real.log (q k / p k) = -Real.log (p k / q k) := by
      rw [← Real.log_inv (p k / q k), inv_div]
    have hrhs : p k * (q k / p k - 1) = q k - p k := by
      field_simp [(hp k).ne']
    rw [hdiv] at hmul
    linarith
  have hsum : ∑ k, (p k - q k) ≤ ∑ k, p k * Real.log (p k / q k) :=
    Finset.sum_le_sum (fun k _ => hterm k)
  rw [Finset.sum_sub_distrib, hsum_p, hsum_q, sub_self] at hsum
  exact hsum

theorem catKL_eq_zero_iff {ι : Type*} [Fintype ι] {p q : ι → ℝ}
    (hp : ∀ k, 0 < p k) (hq : ∀ k, 0 < q k)
    (hsum_p : ∑ k, p k = 1) (hsum_q : ∑ k, q k = 1) :
    catKL p q = 0 ↔ q = p := by
  constructor
  · intro hzero
    ext k₀
    by_contra hne
    have hratio_ne : q k₀ / p k₀ ≠ 1 := by
      intro heq
      apply hne
      field_simp [(hp k₀).ne'] at heq
      linarith
    have hpos : 0 < q k₀ / p k₀ := div_pos (hq k₀) (hp k₀)
    have hlt_log := Real.log_lt_sub_one_of_pos hpos hratio_ne
    have hlt_k0 : p k₀ - q k₀ < p k₀ * Real.log (p k₀ / q k₀) := by
      have hmul := mul_lt_mul_of_pos_left hlt_log (hp k₀)
      have hdiv : Real.log (q k₀ / p k₀) = -Real.log (p k₀ / q k₀) := by
        rw [← Real.log_inv (p k₀ / q k₀), inv_div]
      have hrhs : p k₀ * (q k₀ / p k₀ - 1) = q k₀ - p k₀ := by
        field_simp [(hp k₀).ne']
      rw [hdiv] at hmul
      linarith
    have hle_all : ∀ k ∈ (Finset.univ : Finset ι), p k - q k ≤ p k * Real.log (p k / q k) := by
      intro k _
      have hposk : 0 < q k / p k := div_pos (hq k) (hp k)
      have hlog := Real.log_le_sub_one_of_pos hposk
      have hmul := mul_le_mul_of_nonneg_left hlog (hp k).le
      have hdiv : Real.log (q k / p k) = -Real.log (p k / q k) := by
        rw [← Real.log_inv (p k / q k), inv_div]
      have hrhs : p k * (q k / p k - 1) = q k - p k := by
        field_simp [(hp k).ne']
      rw [hdiv] at hmul
      linarith
    have hstrict := Finset.sum_lt_sum hle_all ⟨k₀, Finset.mem_univ k₀, hlt_k0⟩
    rw [Finset.sum_sub_distrib, hsum_p, hsum_q, sub_self] at hstrict
    unfold catKL at hzero
    linarith
  · intro heq
    subst heq
    unfold catKL
    exact Finset.sum_eq_zero (fun k _ => by rw [div_self (hp k).ne', Real.log_one, mul_zero])

theorem catNLL_sub_eq_catKL {ι : Type*} [Fintype ι] {p q : ι → ℝ}
    (hp : ∀ k, 0 < p k) (hq : ∀ k, 0 < q k) :
    catNLL p q - catNLL p p = catKL p q := by
  unfold catNLL catKL
  have hterm : ∀ k : ι, p k * Real.log (p k) - p k * Real.log (q k) =
      p k * Real.log (p k / q k) := by
    intro k
    rw [Real.log_div (hp k).ne' (hq k).ne']
    ring
  calc
    (-∑ k, p k * Real.log (q k)) - (-∑ k, p k * Real.log (p k))
      = (∑ k, p k * Real.log (p k)) - (∑ k, p k * Real.log (q k)) := by ring
    _ = ∑ k, (p k * Real.log (p k) - p k * Real.log (q k)) := (Finset.sum_sub_distrib _ _).symm
    _ = ∑ k, p k * Real.log (p k / q k) := Finset.sum_congr rfl (fun k _ => hterm k)

theorem bernoulliKL_nonneg {p q : ℝ} (hp0 : 0 < p) (hp1 : p < 1) (hq0 : 0 < q) (hq1 : q < 1) :
    0 ≤ bernoulliKL p q := by
  let fp : Fin 2 → ℝ := ![p, 1 - p]
  let fq : Fin 2 → ℝ := ![q, 1 - q]
  have hfp : ∀ k, 0 < fp k := by
    intro k; fin_cases k <;> simp [fp] <;> linarith
  have hfq : ∀ k, 0 < fq k := by
    intro k; fin_cases k <;> simp [fq] <;> linarith
  have hsp : ∑ k, fp k = 1 := by simp [fp, Fin.sum_univ_two]
  have hsq : ∑ k, fq k = 1 := by simp [fq, Fin.sum_univ_two]
  have h := catKL_nonneg hfp hfq hsp hsq
  simpa [catKL, bernoulliKL, fp, fq, Fin.sum_univ_two] using h

theorem bernoulliKL_eq_zero_iff {p q : ℝ} (hp0 : 0 < p) (hp1 : p < 1) (hq0 : 0 < q) (hq1 : q < 1) :
    bernoulliKL p q = 0 ↔ q = p := by
  let fp : Fin 2 → ℝ := ![p, 1 - p]
  let fq : Fin 2 → ℝ := ![q, 1 - q]
  have hfp : ∀ k, 0 < fp k := by
    intro k; fin_cases k <;> simp [fp] <;> linarith
  have hfq : ∀ k, 0 < fq k := by
    intro k; fin_cases k <;> simp [fq] <;> linarith
  have hsp : ∑ k, fp k = 1 := by simp [fp, Fin.sum_univ_two]
  have hsq : ∑ k, fq k = 1 := by simp [fq, Fin.sum_univ_two]
  have h := catKL_eq_zero_iff hfp hfq hsp hsq
  have hkl : catKL fp fq = bernoulliKL p q := by
    simp [catKL, bernoulliKL, fp, fq, Fin.sum_univ_two]
  rw [hkl] at h
  rw [h]
  constructor
  · intro heq
    have h0 := congrFun heq 0
    simpa [fp, fq] using h0
  · intro heq
    subst heq
    rfl

theorem bernoulliNLL_sub_eq_KL {p q : ℝ} (hp0 : 0 < p) (hp1 : p < 1) (hq0 : 0 < q) (hq1 : q < 1) :
    bernoulliNLL p q - bernoulliNLL p p = bernoulliKL p q := by
  unfold bernoulliNLL bernoulliKL
  rw [Real.log_div hp0.ne' hq0.ne', Real.log_div (by linarith) (by linarith)]
  ring

noncomputable def twoPLProb (θ a b : ℝ) : ℝ := sigmoid (a * (θ - b))

noncomputable def tableNLL {J I : Type*} [Fintype J] [Fintype I]
    (w : J → I → ℝ) (pTrue qPred : J → I → ℝ) : ℝ :=
  ∑ j : J, ∑ i : I, w j i * bernoulliNLL (pTrue j i) (qPred j i)

/-- Under a well-specified binary 2PL model, population expected NLL (MLE) with nonnegative
weights is globally minimized at the true observable probability matrix, and any global minimizer
recovers the true probabilities on every entry when all weights are strictly positive (`0 < w j i`). -/
theorem irt_mle_well_specified_global_min {J I : Type*} [Fintype J] [Fintype I]
    (w : J → I → ℝ) (hw : ∀ j i, 0 ≤ w j i)
    (θ₀ : J → ℝ) (a₀ b₀ : I → ℝ)
    (θ : J → ℝ) (a b : I → ℝ) :
    tableNLL w (fun j i => twoPLProb (θ₀ j) (a₀ i) (b₀ i))
               (fun j i => twoPLProb (θ₀ j) (a₀ i) (b₀ i)) ≤
    tableNLL w (fun j i => twoPLProb (θ₀ j) (a₀ i) (b₀ i))
               (fun j i => twoPLProb (θ j) (a i) (b i)) := by
  unfold tableNLL
  apply Finset.sum_le_sum
  intro j _
  apply Finset.sum_le_sum
  intro i _
  have hp0 : 0 < twoPLProb (θ₀ j) (a₀ i) (b₀ i) := sigmoid_pos _
  have hp1 : twoPLProb (θ₀ j) (a₀ i) (b₀ i) < 1 := sigmoid_lt_one _
  have hq0 : 0 < twoPLProb (θ j) (a i) (b i) := sigmoid_pos _
  have hq1 : twoPLProb (θ j) (a i) (b i) < 1 := sigmoid_lt_one _
  have hkl : 0 ≤ bernoulliKL (twoPLProb (θ₀ j) (a₀ i) (b₀ i)) (twoPLProb (θ j) (a i) (b i)) :=
    bernoulliKL_nonneg hp0 hp1 hq0 hq1
  rw [← bernoulliNLL_sub_eq_KL hp0 hp1 hq0 hq1] at hkl
  nlinarith [hw j i]

theorem irt_mle_well_specified_unique_probs {J I : Type*} [Fintype J] [Fintype I]
    (w : J → I → ℝ) (hw : ∀ j i, 0 < w j i)
    (θ₀ : J → ℝ) (a₀ b₀ : I → ℝ)
    (θ : J → ℝ) (a b : I → ℝ)
    (hmin : tableNLL w (fun j i => twoPLProb (θ₀ j) (a₀ i) (b₀ i))
                       (fun j i => twoPLProb (θ j) (a i) (b i)) =
            tableNLL w (fun j i => twoPLProb (θ₀ j) (a₀ i) (b₀ i))
                       (fun j i => twoPLProb (θ₀ j) (a₀ i) (b₀ i))) :
    ∀ j i, twoPLProb (θ j) (a i) (b i) = twoPLProb (θ₀ j) (a₀ i) (b₀ i) := by
  intro j₀ i₀
  by_contra hne
  have hp0 : 0 < twoPLProb (θ₀ j₀) (a₀ i₀) (b₀ i₀) := sigmoid_pos _
  have hp1 : twoPLProb (θ₀ j₀) (a₀ i₀) (b₀ i₀) < 1 := sigmoid_lt_one _
  have hq0 : 0 < twoPLProb (θ j₀) (a i₀) (b i₀) := sigmoid_pos _
  have hq1 : twoPLProb (θ j₀) (a i₀) (b i₀) < 1 := sigmoid_lt_one _
  have hkl_pos : 0 < bernoulliKL (twoPLProb (θ₀ j₀) (a₀ i₀) (b₀ i₀))
                                 (twoPLProb (θ j₀) (a i₀) (b i₀)) := by
    have hge := bernoulliKL_nonneg hp0 hp1 hq0 hq1
    have hnotzero : bernoulliKL (twoPLProb (θ₀ j₀) (a₀ i₀) (b₀ i₀))
                                (twoPLProb (θ j₀) (a i₀) (b i₀)) ≠ 0 := by
      intro hz
      exact hne ((bernoulliKL_eq_zero_iff hp0 hp1 hq0 hq1).mp hz)
    exact lt_of_le_of_ne hge hnotzero.symm
  have hterm_lt :
      w j₀ i₀ * bernoulliNLL (twoPLProb (θ₀ j₀) (a₀ i₀) (b₀ i₀))
                             (twoPLProb (θ₀ j₀) (a₀ i₀) (b₀ i₀)) <
      w j₀ i₀ * bernoulliNLL (twoPLProb (θ₀ j₀) (a₀ i₀) (b₀ i₀))
                             (twoPLProb (θ j₀) (a i₀) (b i₀)) := by
    have hsub := bernoulliNLL_sub_eq_KL hp0 hp1 hq0 hq1
    rw [← hsub] at hkl_pos
    nlinarith [hw j₀ i₀]
  have hterm_le : ∀ j i,
      w j i * bernoulliNLL (twoPLProb (θ₀ j) (a₀ i) (b₀ i))
                           (twoPLProb (θ₀ j) (a₀ i) (b₀ i)) ≤
      w j i * bernoulliNLL (twoPLProb (θ₀ j) (a₀ i) (b₀ i))
                           (twoPLProb (θ j) (a i) (b i)) := by
    intro j i
    have hp0' : 0 < twoPLProb (θ₀ j) (a₀ i) (b₀ i) := sigmoid_pos _
    have hp1' : twoPLProb (θ₀ j) (a₀ i) (b₀ i) < 1 := sigmoid_lt_one _
    have hq0' : 0 < twoPLProb (θ j) (a i) (b i) := sigmoid_pos _
    have hq1' : twoPLProb (θ j) (a i) (b i) < 1 := sigmoid_lt_one _
    have hkl := bernoulliKL_nonneg hp0' hp1' hq0' hq1'
    rw [← bernoulliNLL_sub_eq_KL hp0' hp1' hq0' hq1'] at hkl
    nlinarith [(hw j i).le]
  have hle_j : ∀ j ∈ (Finset.univ : Finset J),
      ∑ i : I, w j i * bernoulliNLL (twoPLProb (θ₀ j) (a₀ i) (b₀ i))
                                    (twoPLProb (θ₀ j) (a₀ i) (b₀ i)) ≤
      ∑ i : I, w j i * bernoulliNLL (twoPLProb (θ₀ j) (a₀ i) (b₀ i))
                                    (twoPLProb (θ j) (a i) (b i)) :=
    fun j _ => Finset.sum_le_sum (fun i _ => hterm_le j i)
  have hlt_j0 :
      ∑ i : I, w j₀ i * bernoulliNLL (twoPLProb (θ₀ j₀) (a₀ i) (b₀ i))
                                     (twoPLProb (θ₀ j₀) (a₀ i) (b₀ i)) <
      ∑ i : I, w j₀ i * bernoulliNLL (twoPLProb (θ₀ j₀) (a₀ i) (b₀ i))
                                     (twoPLProb (θ j₀) (a i) (b i)) :=
    Finset.sum_lt_sum (fun i _ => hterm_le j₀ i) ⟨i₀, Finset.mem_univ i₀, hterm_lt⟩
  have hlt_tot :
      tableNLL w (fun j i => twoPLProb (θ₀ j) (a₀ i) (b₀ i))
                 (fun j i => twoPLProb (θ₀ j) (a₀ i) (b₀ i)) <
      tableNLL w (fun j i => twoPLProb (θ₀ j) (a₀ i) (b₀ i))
                 (fun j i => twoPLProb (θ j) (a i) (b i)) :=
    Finset.sum_lt_sum hle_j ⟨j₀, Finset.mem_univ j₀, hlt_j0⟩
  linarith

/-! ## Group 2: Latent Scale & Sign Non-Identifiability (1PL, 2PL, GRM) -/

theorem rasch_shift_invariant (θ b d : ℝ) :
    sigmoid ((θ + d) - (b + d)) = sigmoid (θ - b) := by
  ring_nf

theorem two_pl_affine_invariant {θ a b c d : ℝ} (hc : c ≠ 0) :
    twoPLProb (c * θ + d) (a / c) (c * b + d) = twoPLProb θ a b := by
  unfold twoPLProb
  have hlin : (a / c) * ((c * θ + d) - (c * b + d)) = a * (θ - b) := by
    field_simp [hc]
    ring
  rw [hlin]

theorem two_pl_sign_flip_reverses_ranking (θ₁ θ₂ a b : ℝ) :
    twoPLProb (-θ₁) (-a) (-b) = twoPLProb θ₁ a b ∧
    (θ₁ < θ₂ ↔ -θ₂ < -θ₁) := by
  refine ⟨?_, ?_⟩
  · unfold twoPLProb
    ring_nf
  · constructor <;> intro h <;> linarith

noncomputable def grmCumProb (θ a b_k : ℝ) : ℝ := sigmoid (a * (θ - b_k))

theorem grm_affine_invariant {θ a b₁ b₂ c d : ℝ} (hc : 0 < c) :
    grmCumProb (c * θ + d) (a / c) (c * b₁ + d) = grmCumProb θ a b₁ ∧
    (b₁ < b₂ ↔ c * b₁ + d < c * b₂ + d) := by
  refine ⟨?_, ?_⟩
  · unfold grmCumProb
    have hlin : (a / c) * ((c * θ + d) - (c * b₁ + d)) = a * (θ - b₁) := by
      field_simp [hc.ne']
      ring
    rw [hlin]
  · constructor
    · intro h; nlinarith
    · intro h; nlinarith

noncomputable def grmInterceptCumProb (θ a τ_k : ℝ) : ℝ := sigmoid (a * θ - τ_k)

theorem grm_intercept_affine_invariant {θ a τ₁ τ₂ c d : ℝ} (hc : 0 < c) (ha : 0 < a) :
    grmInterceptCumProb (c * θ + d) (a / c) (τ₁ + (a / c) * d) = grmInterceptCumProb θ a τ₁ ∧
    (τ₁ < τ₂ ↔ τ₁ + (a / c) * d < τ₂ + (a / c) * d) ∧
    grmInterceptCumProb θ a τ₁ = grmCumProb θ a (τ₁ / a) := by
  refine ⟨?_, ?_, ?_⟩
  · unfold grmInterceptCumProb
    have hlin : (a / c) * (c * θ + d) - (τ₁ + (a / c) * d) = a * θ - τ₁ := by
      field_simp [hc.ne']
      ring
    rw [hlin]
  · constructor <;> intro h <;> linarith
  · unfold grmInterceptCumProb grmCumProb
    have hlin : a * θ - τ₁ = a * (θ - τ₁ / a) := by
      field_simp [ha.ne']
    rw [hlin]

theorem irt_scale_nonidentifiable_witness :
    ∃ (θ₁ θ₂ : Fin 2 → ℝ) (a₁ a₂ b₁ b₂ : Fin 2 → ℝ),
      θ₁ ≠ θ₂ ∧
      (∀ j i, twoPLProb (θ₁ j) (a₁ i) (b₁ i) = twoPLProb (θ₂ j) (a₂ i) (b₂ i)) := by
  let θ₁ : Fin 2 → ℝ := ![0, 1]
  let θ₂ : Fin 2 → ℝ := ![5, 7]
  let a₁ : Fin 2 → ℝ := ![1, 2]
  let a₂ : Fin 2 → ℝ := ![1 / 2, 1]
  let b₁ : Fin 2 → ℝ := ![0, 1]
  let b₂ : Fin 2 → ℝ := ![5, 7]
  refine ⟨θ₁, θ₂, a₁, a₂, b₁, b₂, ?_, ?_⟩
  · intro h
    have h0 := congrFun h 0
    norm_num [θ₁, θ₂] at h0
  · intro j i
    fin_cases j <;> fin_cases i <;> simp [twoPLProb, θ₁, θ₂, a₁, a₂, b₁, b₂] <;> norm_num

/-! ## Group 3: Unidimensional Graphical-Model Impossibility -/

theorem two_pl_pos_stochastic_dominance {θ₁ θ₂ a b : ℝ} (ha : 0 < a) (hθ : θ₁ < θ₂) :
    twoPLProb θ₁ a b < twoPLProb θ₂ a b := by
  unfold twoPLProb
  apply sigmoid_strictMono
  nlinarith

theorem grm_pos_stochastic_dominance {θ₁ θ₂ a b_k : ℝ} (ha : 0 < a) (hθ : θ₁ ≤ θ₂) :
    grmCumProb θ₁ a b_k ≤ grmCumProb θ₂ a b_k := by
  unfold grmCumProb
  exact sigmoid_strictMono.monotone (by nlinarith)

theorem two_pl_pos_crossover_impossible {P : Fin 2 → Fin 2 → ℝ}
    (h0 : P 0 0 > P 1 0) (h1 : P 0 1 < P 1 1) :
    ¬ ∃ (θ : Fin 2 → ℝ) (a b : Fin 2 → ℝ),
      (∀ i, 0 < a i) ∧ (∀ j i, twoPLProb (θ j) (a i) (b i) = P j i) := by
  rintro ⟨θ, a, b, ha, hrep⟩
  rcases lt_trichotomy (θ 0) (θ 1) with hlt | heq | hgt
  · have hlt0 := two_pl_pos_stochastic_dominance (ha 0) hlt (b := b 0)
    rw [hrep 0 0, hrep 1 0] at hlt0
    linarith
  · have heq0 : twoPLProb (θ 0) (a 0) (b 0) = twoPLProb (θ 1) (a 0) (b 0) := by rw [heq]
    rw [hrep 0 0, hrep 1 0] at heq0
    linarith
  · have hlt1 := two_pl_pos_stochastic_dominance (ha 1) hgt (b := b 1)
    rw [hrep 0 1, hrep 1 1] at hlt1
    linarith

/-- Even WITHOUT requiring `a i > 0` (arbitrary signed discriminations `a i ∈ ℝ`),
every 1D 2PL model forces the 2x2 logit-difference determinant to vanish identically. -/
theorem two_pl_logit_diff_det_zero {J I : Type*} (θ : J → ℝ) (a b : I → ℝ)
    (j₀ j₁ j₂ : J) (i₀ i₁ : I) :
    let L : J → I → ℝ := fun j i => a i * (θ j - b i)
    (L j₁ i₀ - L j₀ i₀) * (L j₂ i₁ - L j₀ i₁) -
    (L j₂ i₀ - L j₀ i₀) * (L j₁ i₁ - L j₀ i₁) = 0 := by
  intro L
  dsimp only [L]
  ring

theorem two_pl_unrestricted_impossible_of_det_ne_zero {J I : Type*}
    (P : J → I → ℝ) (_hP0 : ∀ j i, 0 < P j i) (_hP1 : ∀ j i, P j i < 1)
    (j₀ j₁ j₂ : J) (i₀ i₁ : I)
    (hdet :
      (logit (P j₁ i₀) - logit (P j₀ i₀)) * (logit (P j₂ i₁) - logit (P j₀ i₁)) -
      (logit (P j₂ i₀) - logit (P j₀ i₀)) * (logit (P j₁ i₁) - logit (P j₀ i₁)) ≠ 0) :
    ¬ ∃ (θ : J → ℝ) (a b : I → ℝ), ∀ j i, twoPLProb (θ j) (a i) (b i) = P j i := by
  rintro ⟨θ, a, b, hrep⟩
  have hlog : ∀ j i, logit (P j i) = a i * (θ j - b i) := by
    intro j i
    rw [← hrep j i]
    exact logit_sigmoid _
  apply hdet
  simp only [hlog]
  exact two_pl_logit_diff_det_zero θ a b j₀ j₁ j₂ i₀ i₁

theorem two_pl_unrestricted_strict_kl_floor {J I : Type*} [Fintype J] [Fintype I]
    (w : J → I → ℝ) (hw : ∀ j i, 0 < w j i)
    (P : J → I → ℝ) (hP0 : ∀ j i, 0 < P j i) (hP1 : ∀ j i, P j i < 1)
    (j₀ j₁ j₂ : J) (i₀ i₁ : I)
    (hdet :
      (logit (P j₁ i₀) - logit (P j₀ i₀)) * (logit (P j₂ i₁) - logit (P j₀ i₁)) -
      (logit (P j₂ i₀) - logit (P j₀ i₀)) * (logit (P j₁ i₁) - logit (P j₀ i₁)) ≠ 0) :
    ∀ (θ : J → ℝ) (a b : I → ℝ),
      0 < ∑ j : J, ∑ i : I, w j i * bernoulliKL (P j i) (twoPLProb (θ j) (a i) (b i)) := by
  intro θ a b
  have hnot : ¬ ∀ j i, twoPLProb (θ j) (a i) (b i) = P j i := by
    intro hall
    exact two_pl_unrestricted_impossible_of_det_ne_zero P hP0 hP1 j₀ j₁ j₂ i₀ i₁ hdet ⟨θ, a, b, hall⟩
  push Not at hnot
  rcases hnot with ⟨j_star, i_star, hne⟩
  have hle : ∀ j ∈ (Finset.univ : Finset J),
      0 ≤ ∑ i : I, w j i * bernoulliKL (P j i) (twoPLProb (θ j) (a i) (b i)) := by
    intro j _
    apply Finset.sum_nonneg
    intro i _
    exact mul_nonneg (hw j i).le
      (bernoulliKL_nonneg (hP0 j i) (hP1 j i) (sigmoid_pos _) (sigmoid_lt_one _))
  have hlt_j : 0 < ∑ i : I, w j_star i * bernoulliKL (P j_star i) (twoPLProb (θ j_star) (a i) (b i)) := by
    have hnonneg : ∀ i ∈ (Finset.univ : Finset I),
        0 ≤ w j_star i * bernoulliKL (P j_star i) (twoPLProb (θ j_star) (a i) (b i)) := by
      intro i _
      exact mul_nonneg (hw j_star i).le
        (bernoulliKL_nonneg (hP0 j_star i) (hP1 j_star i) (sigmoid_pos _) (sigmoid_lt_one _))
    have hq0 : 0 < twoPLProb (θ j_star) (a i_star) (b i_star) := sigmoid_pos _
    have hq1 : twoPLProb (θ j_star) (a i_star) (b i_star) < 1 := sigmoid_lt_one _
    have hkl_pos : 0 < bernoulliKL (P j_star i_star) (twoPLProb (θ j_star) (a i_star) (b i_star)) := by
      have hge := bernoulliKL_nonneg (hP0 j_star i_star) (hP1 j_star i_star) hq0 hq1
      have hnz : bernoulliKL (P j_star i_star) (twoPLProb (θ j_star) (a i_star) (b i_star)) ≠ 0 := by
        intro hz
        exact hne ((bernoulliKL_eq_zero_iff (hP0 j_star i_star) (hP1 j_star i_star) hq0 hq1).mp hz)
      exact lt_of_le_of_ne hge hnz.symm
    have hterm_pos : 0 < w j_star i_star * bernoulliKL (P j_star i_star) (twoPLProb (θ j_star) (a i_star) (b i_star)) :=
      mul_pos (hw j_star i_star) hkl_pos
    have hsum_pos := Finset.sum_lt_sum hnonneg ⟨i_star, Finset.mem_univ i_star, hterm_pos⟩
    simpa using hsum_pos
  have hsum_tot := Finset.sum_lt_sum hle ⟨j_star, Finset.mem_univ j_star, hlt_j⟩
  simpa using hsum_tot

/-- Concrete 3x2 specialization matrix witness: L = [[0,0],[1,0],[0,1]] in logit space
has determinant 1 != 0, so EVERY unrestricted 1D 2PL model incurs strictly positive KL divergence. -/
theorem two_pl_rank2_crossover_witness :
    let L : Fin 3 → Fin 2 → ℝ := ![![0, 0], ![1, 0], ![0, 1]]
    let P : Fin 3 → Fin 2 → ℝ := fun j i => sigmoid (L j i)
    ∀ (θ : Fin 3 → ℝ) (a b : Fin 2 → ℝ),
      0 < ∑ j : Fin 3, ∑ i : Fin 2, bernoulliKL (P j i) (twoPLProb (θ j) (a i) (b i)) := by
  intro L P θ a b
  have hP0 : ∀ j i, 0 < P j i := fun j i => sigmoid_pos _
  have hP1 : ∀ j i, P j i < 1 := fun j i => sigmoid_lt_one _
  have hdet :
      (logit (P 1 0) - logit (P 0 0)) * (logit (P 2 1) - logit (P 0 1)) -
      (logit (P 2 0) - logit (P 0 0)) * (logit (P 1 1) - logit (P 0 1)) ≠ 0 := by
    have hlog : ∀ j i, logit (P j i) = L j i := fun j i => logit_sigmoid _
    simp only [hlog]
    norm_num [L]
  have h := two_pl_unrestricted_strict_kl_floor (fun _ _ => (1 : ℝ)) (fun _ _ => zero_lt_one)
    P hP0 hP1 0 1 2 0 1 hdet θ a b
  simpa using h

theorem bernoulliKL_antitone_left {p q₁ q₂ : ℝ}
    (hq₁ : 0 < q₁) (hq₁₂ : q₁ ≤ q₂) (hq₂p : q₂ ≤ p) (hp1 : p < 1) :
    bernoulliKL p q₂ ≤ bernoulliKL p q₁ := by
  have hp0 : 0 < p := lt_of_lt_of_le (lt_of_lt_of_le hq₁ hq₁₂) hq₂p
  have hq₂ : 0 < q₂ := lt_of_lt_of_le hq₁ hq₁₂
  have h1mp : 0 < 1 - p := by linarith
  have h1mq₁ : 0 < 1 - q₁ := by linarith
  have h1mq₂ : 0 < 1 - q₂ := by linarith
  have hlog1 : Real.log (q₁ / q₂) ≤ q₁ / q₂ - 1 :=
    Real.log_le_sub_one_of_pos (div_pos hq₁ hq₂)
  have hlog1' : 1 - q₁ / q₂ ≤ Real.log (q₂ / q₁) := by
    have hinv : Real.log (q₁ / q₂) = -Real.log (q₂ / q₁) := by
      rw [← Real.log_inv (q₂ / q₁), inv_div]
    linarith
  have hlog2 : Real.log ((1 - q₁) / (1 - q₂)) ≤ (1 - q₁) / (1 - q₂) - 1 :=
    Real.log_le_sub_one_of_pos (div_pos h1mq₁ h1mq₂)
  have hlog2' : 1 - (1 - q₁) / (1 - q₂) ≤ Real.log ((1 - q₂) / (1 - q₁)) := by
    have hinv : Real.log ((1 - q₁) / (1 - q₂)) = -Real.log ((1 - q₂) / (1 - q₁)) := by
      rw [← Real.log_inv ((1 - q₂) / (1 - q₁)), inv_div]
    linarith
  have hm1 : p * (1 - q₁ / q₂) ≤ p * Real.log (q₂ / q₁) :=
    mul_le_mul_of_nonneg_left hlog1' hp0.le
  have hm2 : (1 - p) * (1 - (1 - q₁) / (1 - q₂)) ≤ (1 - p) * Real.log ((1 - q₂) / (1 - q₁)) :=
    mul_le_mul_of_nonneg_left hlog2' h1mp.le
  have hcomb : 0 ≤ p * (1 - q₁ / q₂) + (1 - p) * (1 - (1 - q₁) / (1 - q₂)) := by
    have hid :
        p * (1 - q₁ / q₂) + (1 - p) * (1 - (1 - q₁) / (1 - q₂)) =
        (q₂ - q₁) * (p - q₂) / (q₂ * (1 - q₂)) := by
      field_simp [hq₂.ne', h1mq₂.ne']
      ring
    rw [hid]
    exact div_nonneg (mul_nonneg (by linarith) (by linarith)) (mul_pos hq₂ h1mq₂).le
  have hdiff : bernoulliKL p q₁ - bernoulliKL p q₂ =
      p * Real.log (q₂ / q₁) + (1 - p) * Real.log ((1 - q₂) / (1 - q₁)) := by
    unfold bernoulliKL
    rw [Real.log_div hp0.ne' hq₁.ne', Real.log_div h1mp.ne' h1mq₁.ne',
        Real.log_div hp0.ne' hq₂.ne', Real.log_div h1mp.ne' h1mq₂.ne',
        Real.log_div hq₂.ne' hq₁.ne', Real.log_div h1mq₂.ne' h1mq₁.ne']
    ring
  linarith

theorem bernoulliKL_monotone_right {p q₁ q₂ : ℝ}
    (hp0 : 0 < p) (hpq₁ : p ≤ q₁) (hq₁₂ : q₁ ≤ q₂) (hq₂1 : q₂ < 1) :
    bernoulliKL p q₁ ≤ bernoulliKL p q₂ := by
  have hq₁ : 0 < q₁ := lt_of_lt_of_le hp0 hpq₁
  have hq₂ : 0 < q₂ := lt_of_lt_of_le hq₁ hq₁₂
  have h1mp : 0 < 1 - p := by linarith
  have h1mq₁ : 0 < 1 - q₁ := by linarith
  have h1mq₂ : 0 < 1 - q₂ := by linarith
  have hlog1 : Real.log (q₂ / q₁) ≤ q₂ / q₁ - 1 :=
    Real.log_le_sub_one_of_pos (div_pos hq₂ hq₁)
  have hlog1' : 1 - q₂ / q₁ ≤ Real.log (q₁ / q₂) := by
    have hinv : Real.log (q₂ / q₁) = -Real.log (q₁ / q₂) := by
      rw [← Real.log_inv (q₁ / q₂), inv_div]
    linarith
  have hlog2 : Real.log ((1 - q₂) / (1 - q₁)) ≤ (1 - q₂) / (1 - q₁) - 1 :=
    Real.log_le_sub_one_of_pos (div_pos h1mq₂ h1mq₁)
  have hlog2' : 1 - (1 - q₂) / (1 - q₁) ≤ Real.log ((1 - q₁) / (1 - q₂)) := by
    have hinv : Real.log ((1 - q₂) / (1 - q₁)) = -Real.log ((1 - q₁) / (1 - q₂)) := by
      rw [← Real.log_inv ((1 - q₁) / (1 - q₂)), inv_div]
    linarith
  have hm1 : p * (1 - q₂ / q₁) ≤ p * Real.log (q₁ / q₂) :=
    mul_le_mul_of_nonneg_left hlog1' hp0.le
  have hm2 : (1 - p) * (1 - (1 - q₂) / (1 - q₁)) ≤ (1 - p) * Real.log ((1 - q₁) / (1 - q₂)) :=
    mul_le_mul_of_nonneg_left hlog2' h1mp.le
  have hcomb : 0 ≤ p * (1 - q₂ / q₁) + (1 - p) * (1 - (1 - q₂) / (1 - q₁)) := by
    have hid :
        p * (1 - q₂ / q₁) + (1 - p) * (1 - (1 - q₂) / (1 - q₁)) =
        (q₂ - q₁) * (q₁ - p) / (q₁ * (1 - q₁)) := by
      field_simp [hq₁.ne', h1mq₁.ne']
      ring
    rw [hid]
    exact div_nonneg (mul_nonneg (by linarith) (by linarith)) (mul_pos hq₁ h1mq₁).le
  have hdiff : bernoulliKL p q₂ - bernoulliKL p q₁ =
      p * Real.log (q₁ / q₂) + (1 - p) * Real.log ((1 - q₁) / (1 - q₂)) := by
    unfold bernoulliKL
    rw [Real.log_div hp0.ne' hq₂.ne', Real.log_div h1mp.ne' h1mq₂.ne',
        Real.log_div hp0.ne' hq₁.ne', Real.log_div h1mp.ne' h1mq₁.ne',
        Real.log_div hq₁.ne' hq₂.ne', Real.log_div h1mq₁.ne' h1mq₂.ne']
    ring
  linarith

noncomputable def bernoulliLogitBallLower (p δ : ℝ) : ℝ :=
  min (bernoulliKL p (sigmoid (logit p - δ))) (bernoulliKL p (sigmoid (logit p + δ)))

theorem bernoulliLogitBallLower_pos {p δ : ℝ} (hp0 : 0 < p) (hp1 : p < 1) (hδ : 0 < δ) :
    0 < bernoulliLogitBallLower p δ := by
  unfold bernoulliLogitBallLower
  apply lt_min
  · have hq0 : 0 < sigmoid (logit p - δ) := sigmoid_pos _
    have hq1 : sigmoid (logit p - δ) < 1 := sigmoid_lt_one _
    have hge := bernoulliKL_nonneg hp0 hp1 hq0 hq1
    have hne : sigmoid (logit p - δ) ≠ p := by
      have hlt : sigmoid (logit p - δ) < sigmoid (logit p) := sigmoid_strictMono (by linarith)
      rw [sigmoid_logit hp0 hp1] at hlt
      exact hlt.ne
    have hnz : bernoulliKL p (sigmoid (logit p - δ)) ≠ 0 := by
      intro hz
      exact hne ((bernoulliKL_eq_zero_iff hp0 hp1 hq0 hq1).mp hz)
    exact lt_of_le_of_ne hge hnz.symm
  · have hq0 : 0 < sigmoid (logit p + δ) := sigmoid_pos _
    have hq1 : sigmoid (logit p + δ) < 1 := sigmoid_lt_one _
    have hge := bernoulliKL_nonneg hp0 hp1 hq0 hq1
    have hne : sigmoid (logit p + δ) ≠ p := by
      have hlt : sigmoid (logit p) < sigmoid (logit p + δ) := sigmoid_strictMono (by linarith)
      rw [sigmoid_logit hp0 hp1] at hlt
      exact hlt.ne'
    have hnz : bernoulliKL p (sigmoid (logit p + δ)) ≠ 0 := by
      intro hz
      exact hne ((bernoulliKL_eq_zero_iff hp0 hp1 hq0 hq1).mp hz)
    exact lt_of_le_of_ne hge hnz.symm

theorem bernoulliKL_ge_ballLower {p u δ : ℝ} (hp0 : 0 < p) (hp1 : p < 1)
    (hδ : 0 < δ) (habs : δ ≤ |u - logit p|) :
    bernoulliLogitBallLower p δ ≤ bernoulliKL p (sigmoid u) := by
  rcases le_or_gt (logit p) u with hge | hlt
  · have hu : logit p + δ ≤ u := by
      rw [abs_of_nonneg (by linarith)] at habs
      linarith
    have hmono : sigmoid (logit p + δ) ≤ sigmoid u := sigmoid_strictMono.monotone hu
    have hpmono : p ≤ sigmoid (logit p + δ) := by
      calc p = sigmoid (logit p) := (sigmoid_logit hp0 hp1).symm
        _ ≤ sigmoid (logit p + δ) := sigmoid_strictMono.monotone (by linarith)
    calc bernoulliLogitBallLower p δ ≤ bernoulliKL p (sigmoid (logit p + δ)) := min_le_right _ _
      _ ≤ bernoulliKL p (sigmoid u) :=
        bernoulliKL_monotone_right hp0 hpmono hmono (sigmoid_lt_one u)
  · have hu : u ≤ logit p - δ := by
      rw [abs_of_neg (by linarith)] at habs
      linarith
    have hmono : sigmoid u ≤ sigmoid (logit p - δ) := sigmoid_strictMono.monotone hu
    have hpmono : sigmoid (logit p - δ) ≤ p := by
      calc sigmoid (logit p - δ) ≤ sigmoid (logit p) := sigmoid_strictMono.monotone (by linarith)
        _ = p := sigmoid_logit hp0 hp1
    calc bernoulliLogitBallLower p δ ≤ bernoulliKL p (sigmoid (logit p - δ)) := min_le_left _ _
      _ ≤ bernoulliKL p (sigmoid u) :=
        bernoulliKL_antitone_left (sigmoid_pos u) hmono hpmono hp1

/-- **Uniform positive KL floor (true global infimum > 0)** under any rank-2 logit-difference
determinant obstruction for unrestricted 1D 2PL (`a_i ∈ ℝ`, no compactness/domain restriction on θ, a, b). -/
theorem two_pl_unrestricted_uniform_kl_floor {J I : Type*} [Fintype J] [Fintype I]
    (w : J → I → ℝ) (hw : ∀ j i, 0 < w j i)
    (P : J → I → ℝ) (hP0 : ∀ j i, 0 < P j i) (hP1 : ∀ j i, P j i < 1)
    (j₀ j₁ j₂ : J) (i₀ i₁ : I)
    (hdet :
      (logit (P j₁ i₀) - logit (P j₀ i₀)) * (logit (P j₂ i₁) - logit (P j₀ i₁)) -
      (logit (P j₂ i₀) - logit (P j₀ i₀)) * (logit (P j₁ i₁) - logit (P j₀ i₁)) ≠ 0) :
    ∃ ε : ℝ, 0 < ε ∧ ∀ (θ : J → ℝ) (a b : I → ℝ),
      ε ≤ ∑ j : J, ∑ i : I, w j i * bernoulliKL (P j i) (twoPLProb (θ j) (a i) (b i)) := by
  let L : J → I → ℝ := fun j i => logit (P j i)
  let Δ10 : ℝ := L j₁ i₀ - L j₀ i₀
  let Δ21 : ℝ := L j₂ i₁ - L j₀ i₁
  let Δ20 : ℝ := L j₂ i₀ - L j₀ i₀
  let Δ11 : ℝ := L j₁ i₁ - L j₀ i₁
  let D : ℝ := Δ10 * Δ21 - Δ20 * Δ11
  have hD : D ≠ 0 := hdet
  let M : ℝ := 4 + |Δ10| + |Δ21| + |Δ20| + |Δ11|
  have hMpos : 0 < M := by positivity
  let δ : ℝ := min 1 (|D| / (4 * M))
  have hδpos : 0 < δ := lt_min zero_lt_one (div_pos (abs_pos.mpr hD) (by positivity))
  have hδle1 : δ ≤ 1 := min_le_left _ _
  let cfloor := fun j i => w j i * bernoulliLogitBallLower (P j i) δ
  have hcf_pos : ∀ j i, 0 < cfloor j i := fun j i =>
    mul_pos (hw j i) (bernoulliLogitBallLower_pos (hP0 j i) (hP1 j i) hδpos)
  let ε : ℝ :=
    min (min (cfloor j₀ i₀) (cfloor j₀ i₁))
      (min (min (cfloor j₁ i₀) (cfloor j₁ i₁)) (min (cfloor j₂ i₀) (cfloor j₂ i₁)))
  have hεpos : 0 < ε := by
    refine lt_min (lt_min (hcf_pos j₀ i₀) (hcf_pos j₀ i₁))
      (lt_min (lt_min (hcf_pos j₁ i₀) (hcf_pos j₁ i₁)) (lt_min (hcf_pos j₂ i₀) (hcf_pos j₂ i₁)))
  refine ⟨ε, hεpos, ?_⟩
  intro θ a b
  have hex :
      (δ ≤ |a i₀ * (θ j₀ - b i₀) - L j₀ i₀|) ∨ (δ ≤ |a i₁ * (θ j₀ - b i₁) - L j₀ i₁|) ∨
      (δ ≤ |a i₀ * (θ j₁ - b i₀) - L j₁ i₀|) ∨ (δ ≤ |a i₁ * (θ j₁ - b i₁) - L j₁ i₁|) ∨
      (δ ≤ |a i₀ * (θ j₂ - b i₀) - L j₂ i₀|) ∨ (δ ≤ |a i₁ * (θ j₂ - b i₁) - L j₂ i₁|) := by
    by_contra hnone
    push Not at hnone
    rcases hnone with ⟨h00, h01, h10, h11, h20, h21⟩
    let u := fun j i => a i * (θ j - b i)
    let d10 : ℝ := (u j₁ i₀ - u j₀ i₀) - Δ10
    let d21 : ℝ := (u j₂ i₁ - u j₀ i₁) - Δ21
    let d20 : ℝ := (u j₂ i₀ - u j₀ i₀) - Δ20
    let d11 : ℝ := (u j₁ i₁ - u j₀ i₁) - Δ11
    have hd10 : |d10| < 2 * δ := by
      have hid : d10 = (u j₁ i₀ - L j₁ i₀) - (u j₀ i₀ - L j₀ i₀) := by dsimp [d10, Δ10]; ring
      rw [hid]
      exact (abs_sub _ _).trans_lt (by linarith [h10, h00])
    have hd21 : |d21| < 2 * δ := by
      have hid : d21 = (u j₂ i₁ - L j₂ i₁) - (u j₀ i₁ - L j₀ i₁) := by dsimp [d21, Δ21]; ring
      rw [hid]
      exact (abs_sub _ _).trans_lt (by linarith [h21, h01])
    have hd20 : |d20| < 2 * δ := by
      have hid : d20 = (u j₂ i₀ - L j₂ i₀) - (u j₀ i₀ - L j₀ i₀) := by dsimp [d20, Δ20]; ring
      rw [hid]
      exact (abs_sub _ _).trans_lt (by linarith [h20, h00])
    have hd11 : |d11| < 2 * δ := by
      have hid : d11 = (u j₁ i₁ - L j₁ i₁) - (u j₀ i₁ - L j₀ i₁) := by dsimp [d11, Δ11]; ring
      rw [hid]
      exact (abs_sub _ _).trans_lt (by linarith [h11, h01])
    have hdetu : (u j₁ i₀ - u j₀ i₀) * (u j₂ i₁ - u j₀ i₁) -
        (u j₂ i₀ - u j₀ i₀) * (u j₁ i₁ - u j₀ i₁) = 0 := by
      dsimp [u]; ring
    have hD_eq : D = -(d10 * d21 + d10 * Δ21 + Δ10 * d21 - (d20 * d11 + d20 * Δ11 + Δ20 * d11)) := by
      have h1 : (d10 + Δ10) * (d21 + Δ21) - (d20 + Δ20) * (d11 + Δ11) = 0 := by
        dsimp [d10, d21, d20, d11]
        convert hdetu using 1 <;> ring
      dsimp [D]; linarith
    have habsD : |D| ≤ |d10| * |d21| + |d10| * |Δ21| + |Δ10| * |d21| +
        (|d20| * |d11| + |d20| * |Δ11| + |Δ20| * |d11|) := by
      rw [hD_eq, abs_neg]
      have hsub : |d10 * d21 + d10 * Δ21 + Δ10 * d21 - (d20 * d11 + d20 * Δ11 + Δ20 * d11)| ≤
          |d10 * d21 + d10 * Δ21 + Δ10 * d21| + |d20 * d11 + d20 * Δ11 + Δ20 * d11| := abs_sub _ _
      have ht1 : |d10 * d21 + d10 * Δ21 + Δ10 * d21| ≤ |d10| * |d21| + |d10| * |Δ21| + |Δ10| * |d21| := by
        have h_a : |d10 * d21 + d10 * Δ21 + Δ10 * d21| ≤ |d10 * d21 + d10 * Δ21| + |Δ10 * d21| := abs_add_le _ _
        have h_b : |d10 * d21 + d10 * Δ21| ≤ |d10 * d21| + |d10 * Δ21| := abs_add_le _ _
        simp only [abs_mul] at h_a h_b
        linarith
      have ht2 : |d20 * d11 + d20 * Δ11 + Δ20 * d11| ≤ |d20| * |d11| + |d20| * |Δ11| + |Δ20| * |d11| := by
        have h_a : |d20 * d11 + d20 * Δ11 + Δ20 * d11| ≤ |d20 * d11 + d20 * Δ11| + |Δ20 * d11| := abs_add_le _ _
        have h_b : |d20 * d11 + d20 * Δ11| ≤ |d20 * d11| + |d20 * Δ11| := abs_add_le _ _
        simp only [abs_mul] at h_a h_b
        linarith
      linarith
    have h12 : |d10| * |d21| ≤ 4 * δ := by
      have hsq : |d10| * |d21| ≤ (2 * δ) * 2 := by
        have : |d21| ≤ 2 := by linarith
        nlinarith [abs_nonneg d10, abs_nonneg d21]
      linarith
    have h34 : |d20| * |d11| ≤ 4 * δ := by
      have : |d11| ≤ 2 := by linarith
      have : |d20| * |d11| ≤ (2 * δ) * 2 := by nlinarith [abs_nonneg d20, abs_nonneg d11]
      linarith
    have hcross :
        |d10| * |Δ21| ≤ (2 * δ) * |Δ21| ∧
        |Δ10| * |d21| ≤ |Δ10| * (2 * δ) ∧
        |d20| * |Δ11| ≤ (2 * δ) * |Δ11| ∧
        |Δ20| * |d11| ≤ |Δ20| * (2 * δ) := by
      refine ⟨mul_le_mul_of_nonneg_right hd10.le (abs_nonneg _),
              mul_le_mul_of_nonneg_left hd21.le (abs_nonneg _),
              mul_le_mul_of_nonneg_right hd20.le (abs_nonneg _),
              mul_le_mul_of_nonneg_left hd11.le (abs_nonneg _)⟩
    have hbound : |D| ≤ 2 * δ * M := by
      dsimp [M]; linarith [habsD, h12, h34, hcross.1, hcross.2.1, hcross.2.2.1, hcross.2.2.2]
    have hhalf : 2 * δ * M ≤ |D| / 2 := by
      have : δ ≤ |D| / (4 * M) := min_le_right _ _
      calc 2 * δ * M ≤ 2 * (|D| / (4 * M)) * M := by nlinarith [hMpos]
        _ = |D| / 2 := by field_simp [hMpos.ne']; ring
    linarith [abs_pos.mpr hD]
  have hnonneg : ∀ j' i',
      0 ≤ w j' i' * bernoulliKL (P j' i') (twoPLProb (θ j') (a i') (b i')) := fun j' i' =>
    mul_nonneg (hw j' i').le (bernoulliKL_nonneg (hP0 j' i') (hP1 j' i') (sigmoid_pos _) (sigmoid_lt_one _))
  have cell_le : ∀ j i, δ ≤ |a i * (θ j - b i) - L j i| →
      cfloor j i ≤ ∑ j' : J, ∑ i' : I, w j' i' * bernoulliKL (P j' i') (twoPLProb (θ j') (a i') (b i')) := by
    intro j i habs
    have hball : cfloor j i ≤ w j i * bernoulliKL (P j i) (twoPLProb (θ j) (a i) (b i)) := by
      dsimp [cfloor, twoPLProb]
      exact mul_le_mul_of_nonneg_left (bernoulliKL_ge_ballLower (hP0 j i) (hP1 j i) hδpos habs) (hw j i).le
    have hinner : w j i * bernoulliKL (P j i) (twoPLProb (θ j) (a i) (b i)) ≤
        ∑ i' : I, w j i' * bernoulliKL (P j i') (twoPLProb (θ j) (a i') (b i')) :=
      Finset.single_le_sum (fun i' _ => hnonneg j i') (Finset.mem_univ i)
    have houter : (∑ i' : I, w j i' * bernoulliKL (P j i') (twoPLProb (θ j) (a i') (b i'))) ≤
        ∑ j' : J, ∑ i' : I, w j' i' * bernoulliKL (P j' i') (twoPLProb (θ j') (a i') (b i')) :=
      Finset.single_le_sum (fun j' _ => Finset.sum_nonneg (fun i' _ => hnonneg j' i')) (Finset.mem_univ j)
    exact le_trans hball (le_trans hinner houter)
  rcases hex with h | h | h | h | h | h
  · exact le_trans (le_trans (min_le_left _ _) (min_le_left _ _)) (cell_le j₀ i₀ h)
  · exact le_trans (le_trans (min_le_left _ _) (min_le_right _ _)) (cell_le j₀ i₁ h)
  · exact le_trans (le_trans (min_le_right _ _) (le_trans (min_le_left _ _) (min_le_left _ _))) (cell_le j₁ i₀ h)
  · exact le_trans (le_trans (min_le_right _ _) (le_trans (min_le_left _ _) (min_le_right _ _))) (cell_le j₁ i₁ h)
  · exact le_trans (le_trans (min_le_right _ _) (le_trans (min_le_right _ _) (min_le_left _ _))) (cell_le j₂ i₀ h)
  · exact le_trans (le_trans (min_le_right _ _) (le_trans (min_le_right _ _) (min_le_right _ _))) (cell_le j₂ i₁ h)

theorem two_pl_rank2_crossover_uniform_floor :
    let L : Fin 3 → Fin 2 → ℝ := ![![0, 0], ![1, 0], ![0, 1]]
    let P : Fin 3 → Fin 2 → ℝ := fun j i => sigmoid (L j i)
    ∃ ε : ℝ, 0 < ε ∧ ∀ (θ : Fin 3 → ℝ) (a b : Fin 2 → ℝ),
      ε ≤ ∑ j : Fin 3, ∑ i : Fin 2, bernoulliKL (P j i) (twoPLProb (θ j) (a i) (b i)) := by
  intro L P
  have hP0 : ∀ j i, 0 < P j i := fun j i => sigmoid_pos _
  have hP1 : ∀ j i, P j i < 1 := fun j i => sigmoid_lt_one _
  have hdet :
      (logit (P 1 0) - logit (P 0 0)) * (logit (P 2 1) - logit (P 0 1)) -
      (logit (P 2 0) - logit (P 0 0)) * (logit (P 1 1) - logit (P 0 1)) ≠ 0 := by
    have hlog : ∀ j i, logit (P j i) = L j i := fun j i => logit_sigmoid _
    simp only [hlog]
    norm_num [L]
  simpa using two_pl_unrestricted_uniform_kl_floor (fun _ _ => (1 : ℝ)) (fun _ _ => zero_lt_one)
    P hP0 hP1 0 1 2 0 1 hdet

/-! ## Group 4: Conditional / Local Independence Failure -/

noncomputable def prod2x2 (q₁ q₂ : ℝ) : Fin 2 × Fin 2 → ℝ
  | (0, 0) => q₁ * q₂
  | (0, 1) => q₁ * (1 - q₂)
  | (1, 0) => (1 - q₁) * q₂
  | (1, 1) => (1 - q₁) * (1 - q₂)

/-- Exact KL Pythagorean identity on 2x2 joint distributions:
D_KL(P || q₁ ⊗ q₂) = D_KL(P || m₁ ⊗ m₂) + D_KL(m₁ || q₁) + D_KL(m₂ || q₂). -/
theorem joint2x2_product_kl_pythagorean
    {p00 p01 p10 p11 q1 q2 : ℝ}
    (hp00 : 0 < p00) (hp01 : 0 < p01) (hp10 : 0 < p10) (hp11 : 0 < p11)
    (hsum : p00 + p01 + p10 + p11 = 1)
    (hq1_0 : 0 < q1) (hq1_1 : q1 < 1) (hq2_0 : 0 < q2) (hq2_1 : q2 < 1) :
    let m1 : ℝ := p00 + p01
    let m2 : ℝ := p00 + p10
    let P : Fin 2 × Fin 2 → ℝ := fun x => match x with
      | (0, 0) => p00 | (0, 1) => p01 | (1, 0) => p10 | (1, 1) => p11
    catKL P (prod2x2 q1 q2) =
      catKL P (prod2x2 m1 m2) + bernoulliKL m1 q1 + bernoulliKL m2 q2 := by
  intro m1 m2 P
  have hm1_0 : 0 < m1 := by dsimp [m1]; linarith
  have hm1_1 : 0 < 1 - m1 := by dsimp [m1]; linarith
  have hm2_0 : 0 < m2 := by dsimp [m2]; linarith
  have hm2_1 : 0 < 1 - m2 := by dsimp [m2]; linarith
  have h1q1 : 0 < 1 - q1 := by linarith
  have h1q2 : 0 < 1 - q2 := by linarith
  have h1m1 : 1 - m1 = p10 + p11 := by dsimp [m1]; linarith
  have h1m2 : 1 - m2 = p01 + p11 := by dsimp [m2]; linarith
  unfold catKL bernoulliKL prod2x2
  simp only [Fintype.sum_prod_type, Fin.sum_univ_two, P, m1, m2]
  rw [Real.log_div hp00.ne' (mul_pos hq1_0 hq2_0).ne',
      Real.log_div hp01.ne' (mul_pos hq1_0 h1q2).ne',
      Real.log_div hp10.ne' (mul_pos h1q1 hq2_0).ne',
      Real.log_div hp11.ne' (mul_pos h1q1 h1q2).ne',
      Real.log_div hp00.ne' (mul_pos hm1_0 hm2_0).ne',
      Real.log_div hp01.ne' (mul_pos hm1_0 hm2_1).ne',
      Real.log_div hp10.ne' (mul_pos hm1_1 hm2_0).ne',
      Real.log_div hp11.ne' (mul_pos hm1_1 hm2_1).ne',
      Real.log_div hm1_0.ne' hq1_0.ne',
      Real.log_div hm1_1.ne' h1q1.ne',
      Real.log_div hm2_0.ne' hq2_0.ne',
      Real.log_div hm2_1.ne' h1q2.ne',
      Real.log_mul hq1_0.ne' hq2_0.ne',
      Real.log_mul hq1_0.ne' h1q2.ne',
      Real.log_mul h1q1.ne' hq2_0.ne',
      Real.log_mul h1q1.ne' h1q2.ne',
      Real.log_mul hm1_0.ne' hm2_0.ne',
      Real.log_mul hm1_0.ne' hm2_1.ne',
      Real.log_mul hm1_1.ne' hm2_0.ne',
      Real.log_mul hm1_1.ne' hm2_1.ne']
  rw [h1m1, h1m2]
  ring

theorem joint2x2_local_indep_kl_ge_cmi
    {p00 p01 p10 p11 q1 q2 : ℝ}
    (hp00 : 0 < p00) (hp01 : 0 < p01) (hp10 : 0 < p10) (hp11 : 0 < p11)
    (hsum : p00 + p01 + p10 + p11 = 1)
    (hq1_0 : 0 < q1) (hq1_1 : q1 < 1) (hq2_0 : 0 < q2) (hq2_1 : q2 < 1) :
    let m1 : ℝ := p00 + p01
    let m2 : ℝ := p00 + p10
    let P : Fin 2 × Fin 2 → ℝ := fun x => match x with
      | (0, 0) => p00 | (0, 1) => p01 | (1, 0) => p10 | (1, 1) => p11
    catKL P (prod2x2 m1 m2) ≤ catKL P (prod2x2 q1 q2) := by
  intro m1 m2 P
  have hpyth := joint2x2_product_kl_pythagorean hp00 hp01 hp10 hp11 hsum hq1_0 hq1_1 hq2_0 hq2_1
  have hm1_0 : 0 < m1 := by dsimp [m1]; linarith
  have hm1_1 : m1 < 1 := by dsimp [m1]; linarith
  have hm2_0 : 0 < m2 := by dsimp [m2]; linarith
  have hm2_1 : m2 < 1 := by dsimp [m2]; linarith
  have hk1 := bernoulliKL_nonneg hm1_0 hm1_1 hq1_0 hq1_1
  have hk2 := bernoulliKL_nonneg hm2_0 hm2_1 hq2_0 hq2_1
  dsimp only [m1, m2, P] at hpyth ⊢
  linarith

theorem joint2x2_cmi_eq_zero_iff_indep
    {p00 p01 p10 p11 : ℝ}
    (hp00 : 0 < p00) (hp01 : 0 < p01) (hp10 : 0 < p10) (hp11 : 0 < p11)
    (hsum : p00 + p01 + p10 + p11 = 1) :
    let m1 : ℝ := p00 + p01
    let m2 : ℝ := p00 + p10
    let P : Fin 2 × Fin 2 → ℝ := fun x => match x with
      | (0, 0) => p00 | (0, 1) => p01 | (1, 0) => p10 | (1, 1) => p11
    catKL P (prod2x2 m1 m2) = 0 ↔ p00 * p11 = p01 * p10 := by
  intro m1 m2 P
  have hm1_0 : 0 < m1 := by dsimp [m1]; linarith
  have hm1_1 : 0 < 1 - m1 := by dsimp [m1]; linarith
  have hm2_0 : 0 < m2 := by dsimp [m2]; linarith
  have hm2_1 : 0 < 1 - m2 := by dsimp [m2]; linarith
  have hP : ∀ x, 0 < P x := by
    intro ⟨a, b⟩; fin_cases a <;> fin_cases b <;> assumption
  have hM : ∀ x, 0 < prod2x2 m1 m2 x := by
    intro ⟨a, b⟩; fin_cases a <;> fin_cases b <;> simp [prod2x2] <;> positivity
  have hsP : ∑ x, P x = 1 := by
    rw [Fintype.sum_prod_type]
    simp only [Fin.sum_univ_two, P]
    linarith
  have hsM : ∑ x, prod2x2 m1 m2 x = 1 := by
    rw [Fintype.sum_prod_type]
    simp only [Fin.sum_univ_two, prod2x2]
    ring
  rw [catKL_eq_zero_iff hP hM hsP hsM]
  constructor
  · intro heq
    have h00 := congrFun heq (0, 0)
    simp only [prod2x2, P] at h00
    dsimp [m1, m2] at h00
    nlinarith
  · intro hind
    ext ⟨a, b⟩
    fin_cases a <;> fin_cases b <;> simp only [prod2x2, P] <;> dsimp [m1, m2] <;> nlinarith

theorem local_dep_strict_kl_floor_witness :
    let P : Fin 2 × Fin 2 → ℝ := fun x => match x with
      | (0, 0) => 2 / 5 | (0, 1) => 1 / 10 | (1, 0) => 1 / 10 | (1, 1) => 2 / 5
    ∀ q1 q2 : ℝ, 0 < q1 → q1 < 1 → 0 < q2 → q2 < 1 →
      0 < catKL P (prod2x2 q1 q2) := by
  intro P q1 q2 hq1_0 hq1_1 hq2_0 hq2_1
  have hp00 : (0 : ℝ) < 2 / 5 := by norm_num
  have hp01 : (0 : ℝ) < 1 / 10 := by norm_num
  have hp10 : (0 : ℝ) < 1 / 10 := by norm_num
  have hp11 : (0 : ℝ) < 2 / 5 := by norm_num
  have hsum : (2 / 5 : ℝ) + 1 / 10 + 1 / 10 + 2 / 5 = 1 := by norm_num
  have hge := joint2x2_local_indep_kl_ge_cmi hp00 hp01 hp10 hp11 hsum hq1_0 hq1_1 hq2_0 hq2_1
  have hcmi_ne : catKL P (prod2x2 (2 / 5 + 1 / 10) (2 / 5 + 1 / 10)) ≠ 0 := by
    intro hz
    have heq : (2 / 5 : ℝ) * (2 / 5) = 1 / 10 * (1 / 10) :=
      (joint2x2_cmi_eq_zero_iff_indep hp00 hp01 hp10 hp11 hsum).mp hz
    norm_num at heq
  have hcmi_nonneg : 0 ≤ catKL P (prod2x2 (2 / 5 + 1 / 10) (2 / 5 + 1 / 10)) := by
    apply catKL_nonneg
    · intro ⟨a, b⟩; fin_cases a <;> fin_cases b <;> norm_num [P]
    · intro ⟨a, b⟩; fin_cases a <;> fin_cases b <;> norm_num [prod2x2]
    · rw [Fintype.sum_prod_type]; simp [Fin.sum_univ_two, P]; norm_num
    · rw [Fintype.sum_prod_type]; simp [Fin.sum_univ_two, prod2x2]; norm_num
  have hcmi_pos : 0 < catKL P (prod2x2 (2 / 5 + 1 / 10) (2 / 5 + 1 / 10)) :=
    lt_of_le_of_ne hcmi_nonneg hcmi_ne.symm
  dsimp only [P] at hge hcmi_pos ⊢
  linarith

/-! ## Group 5: IRT Discrimination Ruler Is Not Strictly Proper -/

noncomputable def bernoulliBrierExcess (p q : ℝ) : ℝ := (p - q) ^ 2

/-- Shifting a judge's threshold by Δ ≠ 0 leaves its IRT discrimination a invariant
while strictly corrupting its forecast probabilities and incurring strictly positive KL and Brier excess. -/
theorem irt_judge_disc_shift_invariant_kl_pos {θ a b Δ : ℝ} (ha : a ≠ 0) (hΔ : Δ ≠ 0) :
    let p := twoPLProb θ a b
    let q := twoPLProb θ a (b + Δ)
    q ≠ p ∧ 0 < bernoulliKL p q ∧ 0 < bernoulliBrierExcess p q := by
  intro p q
  have hne_arg : a * (θ - (b + Δ)) ≠ a * (θ - b) := by
    intro heq
    apply hΔ
    have hdiff : a * Δ = 0 := by linarith
    exact (mul_eq_zero.mp hdiff).resolve_left ha
  have hne : q ≠ p := fun heq => hne_arg (sigmoid_injective heq)
  have hp0 := sigmoid_pos (a * (θ - b))
  have hp1 := sigmoid_lt_one (a * (θ - b))
  have hq0 := sigmoid_pos (a * (θ - (b + Δ)))
  have hq1 := sigmoid_lt_one (a * (θ - (b + Δ)))
  refine ⟨hne, ?_, ?_⟩
  · have hge := bernoulliKL_nonneg hp0 hp1 hq0 hq1
    have hnz : bernoulliKL p q ≠ 0 := by
      intro hz
      exact hne ((bernoulliKL_eq_zero_iff hp0 hp1 hq0 hq1).mp hz)
    exact lt_of_le_of_ne hge hnz.symm
  · unfold bernoulliBrierExcess
    have hsub : p - q ≠ 0 := sub_ne_zero.mpr hne.symm
    exact sq_pos_of_ne_zero hsub

/-- Concrete two-judge discrimination rank reversal witness:
Judge A has strictly higher IRT discrimination (a_A = 2 > a_B = 1) with threshold shift Δ = 3,
yet calibrated Judge B (a_B = 1, b_B = 0) achieves strictly lower Brier excess and NLL (0 KL excess). -/
theorem irt_disc_rank_reversal_witness :
    let p : Fin 3 → ℝ := fun j => twoPLProb (![-1, 0, 1] j) 1 0
    let qA : Fin 3 → ℝ := fun j => twoPLProb (![-1, 0, 1] j) 2 3
    let qB : Fin 3 → ℝ := fun j => twoPLProb (![-1, 0, 1] j) 1 0
    (2 : ℝ) > 1 ∧
    (∑ j : Fin 3, bernoulliBrierExcess (p j) (qB j)) <
      (∑ j : Fin 3, bernoulliBrierExcess (p j) (qA j)) ∧
    (∑ j : Fin 3, bernoulliKL (p j) (qB j)) <
      (∑ j : Fin 3, bernoulliKL (p j) (qA j)) := by
  intro p qA qB
  refine ⟨by norm_num, ?_, ?_⟩
  · have hb_zero : ∀ j : Fin 3, bernoulliBrierExcess (p j) (qB j) = 0 := by
      intro j; simp [bernoulliBrierExcess, p, qB]
    have ha_nonneg : ∀ j ∈ (Finset.univ : Finset (Fin 3)),
        0 ≤ bernoulliBrierExcess (p j) (qA j) := by
      intro j _; unfold bernoulliBrierExcess; positivity
    have h1_pos : 0 < bernoulliBrierExcess (p 1) (qA 1) := by
      unfold bernoulliBrierExcess p qA twoPLProb
      have hne : sigmoid (2 * ((![(-1 : ℝ), 0, 1] 1) - 3)) ≠ sigmoid (1 * ((![(-1 : ℝ), 0, 1] 1) - 0)) := by
        intro heq
        have hinj := sigmoid_injective heq
        norm_num at hinj
      exact sq_pos_of_ne_zero (sub_ne_zero.mpr hne.symm)
    have hsum_A : 0 < ∑ j : Fin 3, bernoulliBrierExcess (p j) (qA j) := by
      have hs := Finset.sum_lt_sum ha_nonneg ⟨1, Finset.mem_univ 1, h1_pos⟩
      simpa using hs
    simp [hb_zero]
    exact hsum_A
  · have hk_zero : ∀ j : Fin 3, bernoulliKL (p j) (qB j) = 0 := by
      intro j
      exact (bernoulliKL_eq_zero_iff (sigmoid_pos _) (sigmoid_lt_one _) (sigmoid_pos _) (sigmoid_lt_one _)).mpr rfl
    have ha_nonneg : ∀ j ∈ (Finset.univ : Finset (Fin 3)),
        0 ≤ bernoulliKL (p j) (qA j) := by
      intro j _
      exact bernoulliKL_nonneg (sigmoid_pos _) (sigmoid_lt_one _) (sigmoid_pos _) (sigmoid_lt_one _)
    have h1_pos : 0 < bernoulliKL (p 1) (qA 1) := by
      have hp0 := sigmoid_pos (1 * ((![(-1 : ℝ), 0, 1] 1) - 0))
      have hp1 := sigmoid_lt_one (1 * ((![(-1 : ℝ), 0, 1] 1) - 0))
      have hq0 := sigmoid_pos (2 * ((![(-1 : ℝ), 0, 1] 1) - 3))
      have hq1 := sigmoid_lt_one (2 * ((![(-1 : ℝ), 0, 1] 1) - 3))
      have hge := bernoulliKL_nonneg hp0 hp1 hq0 hq1
      have hne : qA 1 ≠ p 1 := by
        intro heq
        have hinj := sigmoid_injective heq
        norm_num at hinj
      have hnz : bernoulliKL (p 1) (qA 1) ≠ 0 := by
        intro hz; exact hne ((bernoulliKL_eq_zero_iff hp0 hp1 hq0 hq1).mp hz)
      exact lt_of_le_of_ne hge hnz.symm
    have hsum_A : 0 < ∑ j : Fin 3, bernoulliKL (p j) (qA j) := by
      have hs := Finset.sum_lt_sum ha_nonneg ⟨1, Finset.mem_univ 1, h1_pos⟩
      simpa using hs
    simp [hk_zero]
    exact hsum_A

/-! ## Group 6: Correlation-Based IRT Validation Hides Bias & Subgroup Reversals -/

noncomputable def vecMean {M : ℕ} [NeZero M] (v : Fin M → ℝ) : ℝ :=
  (∑ m : Fin M, v m) / (M : ℝ)

noncomputable def vecCov {M : ℕ} [NeZero M] (u v : Fin M → ℝ) : ℝ :=
  (∑ m : Fin M, (u m - vecMean u) * (v m - vecMean v)) / (M : ℝ)

noncomputable def vecVar {M : ℕ} [NeZero M] (u : Fin M → ℝ) : ℝ :=
  vecCov u u

noncomputable def vecMSE {M : ℕ} [NeZero M] (u v : Fin M → ℝ) : ℝ :=
  (∑ m : Fin M, (u m - v m) ^ 2) / (M : ℝ)

theorem affine_score_preserves_order_and_corr_one {M : ℕ} [NeZero M]
    (s : Fin M → ℝ) {c d : ℝ} (hc : 0 < c) :
    let s' : Fin M → ℝ := fun m => c * s m + d
    (∀ m₁ m₂, s m₁ < s m₂ ↔ s' m₁ < s' m₂) ∧
    vecCov s' s = c * vecVar s ∧
    vecVar s' = c ^ 2 * vecVar s ∧
    (vecCov s' s) ^ 2 = vecVar s' * vecVar s := by
  intro s'
  have hM : (M : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr (NeZero.ne M)
  have hmean : vecMean s' = c * vecMean s + d := by
    unfold vecMean
    have hsum : ∑ m : Fin M, s' m = c * (∑ m : Fin M, s m) + (M : ℝ) * d := by
      simp only [s', Finset.sum_add_distrib, ← Finset.mul_sum, Finset.sum_const,
        Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
    rw [hsum]
    field_simp [hM]
  have hdev : ∀ m, s' m - vecMean s' = c * (s m - vecMean s) := by
    intro m; rw [hmean]; dsimp [s']; ring
  have hcov : vecCov s' s = c * vecVar s := by
    simp only [vecVar, vecCov, hdev]
    have hsum : ∑ m : Fin M, (c * (s m - vecMean s)) * (s m - vecMean s) =
        c * ∑ m : Fin M, (s m - vecMean s) * (s m - vecMean s) := by
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl (fun m _ => by ring)
    rw [hsum]
    ring
  have hvar : vecVar s' = c ^ 2 * vecVar s := by
    simp only [vecVar, vecCov, hdev]
    have hsum : ∑ m : Fin M, (c * (s m - vecMean s)) * (c * (s m - vecMean s)) =
        c ^ 2 * ∑ m : Fin M, (s m - vecMean s) * (s m - vecMean s) := by
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl (fun m _ => by ring)
    rw [hsum]
    ring
  refine ⟨?_, hcov, hvar, ?_⟩
  · intro m₁ m₂
    dsimp [s']
    constructor <;> intro h <;> nlinarith
  · rw [hcov, hvar]
    ring

theorem affine_pearson_eq_one_of_var_pos {M : ℕ} [NeZero M]
    (s : Fin M → ℝ) {c d : ℝ} (hc : 0 < c) (hvar_pos : 0 < vecVar s) :
    let s' : Fin M → ℝ := fun m => c * s m + d
    vecCov s' s / Real.sqrt (vecVar s' * vecVar s) = 1 := by
  intro s'
  have haff := affine_score_preserves_order_and_corr_one s hc (d := d)
  have hcov : vecCov s' s = c * vecVar s := haff.2.1
  have hvar : vecVar s' = c ^ 2 * vecVar s := haff.2.2.1
  rw [hcov, hvar]
  have hsq : Real.sqrt (c ^ 2 * vecVar s * vecVar s) = c * vecVar s := by
    have heq : c ^ 2 * vecVar s * vecVar s = (c * vecVar s) ^ 2 := by ring
    rw [heq, Real.sqrt_sq (mul_pos hc hvar_pos).le]
  rw [hsq]
  exact div_self (mul_pos hc hvar_pos).ne'

/-- Unbounded MSE under r = +1: for any threshold T and any nonconstant score vector s,
there exist positive affine parameters c > 0, d preserving order and exact Pearson r = +1
such that MSE(c*s + d, s) > T. -/
theorem affine_corr_one_unbounded_mse {M : ℕ} [NeZero M]
    (s : Fin M → ℝ) (hvar_pos : 0 < vecVar s) (T : ℝ) :
    ∃ (c d : ℝ), 0 < c ∧
      (let s' : Fin M → ℝ := fun m => c * s m + d
       (∀ m₁ m₂, s m₁ < s m₂ ↔ s' m₁ < s' m₂) ∧
       vecCov s' s / Real.sqrt (vecVar s' * vecVar s) = 1 ∧
       T < vecMSE s' s) := by
  have hMpos : (0 : ℝ) < (M : ℝ) := Nat.cast_pos.mpr (Nat.pos_of_ne_zero (NeZero.ne M))
  refine ⟨1, |T| + 2, zero_lt_one, ?_⟩
  intro s'
  have haff := affine_score_preserves_order_and_corr_one s zero_lt_one (d := |T| + 2)
  have hpears := affine_pearson_eq_one_of_var_pos s zero_lt_one hvar_pos (d := |T| + 2)
  have hmse : vecMSE s' s = (|T| + 2) ^ 2 := by
    unfold vecMSE
    have hsum : ∑ m : Fin M, (s' m - s m) ^ 2 = (M : ℝ) * (|T| + 2) ^ 2 := by
      have hterm : ∀ m : Fin M, (s' m - s m) ^ 2 = (|T| + 2) ^ 2 := by
        intro m; dsimp [s']; ring
      simp only [hterm, Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
    rw [hsum]
    field_simp [hMpos.ne']
  have hgt : T < (|T| + 2) ^ 2 := by
    have h1 : T ≤ |T| := le_abs_self T
    have h2 : |T| + 2 ≤ (|T| + 2) ^ 2 := by
      nlinarith [abs_nonneg T]
    linarith
  exact ⟨haff.1, hpears, by rw [hmse]; exact hgt⟩

theorem affine_corr_one_large_mse_witness :
    let s : Fin 3 → ℝ := ![0, 1, 2]
    let s' : Fin 3 → ℝ := fun m => 2 * s m + 10
    (vecCov s' s) ^ 2 = vecVar s' * vecVar s ∧
    0 < vecCov s' s ∧
    vecMSE s' s > 100 := by
  intro s s'
  have haff := affine_score_preserves_order_and_corr_one s (c := 2) (d := 10) (by norm_num)
  have hvar_pos : 0 < vecVar s := by
    unfold vecVar vecCov vecMean
    norm_num [Fin.sum_univ_three, s]
  refine ⟨haff.2.2.2, ?_, ?_⟩
  · rw [haff.2.1]; positivity
  · unfold vecMSE
    norm_num [Fin.sum_univ_three, s, s']

/-- Concrete 3-model, 2-domain subgroup rank-reversal witness:
Predicted 1D scores s_hat preserve the EXACT overall mean ranking (r_overall = +1),
while strictly reversing the true ranking on Domain 2. -/
theorem overall_rank_preserved_subgroup_reversed_witness :
    let d1 : Fin 3 → ℝ := ![0, 3, 6]
    let d2 : Fin 3 → ℝ := ![4, 2, 0]
    let overall : Fin 3 → ℝ := fun m => (d1 m + d2 m) / 2
    let s_hat : Fin 3 → ℝ := ![1, 2, 3]
    (∀ m₁ m₂ : Fin 3, overall m₁ < overall m₂ ↔ s_hat m₁ < s_hat m₂) ∧
    (vecCov s_hat overall) ^ 2 = vecVar s_hat * vecVar overall ∧
    0 < vecCov s_hat overall ∧
    (d2 0 > d2 2 ∧ s_hat 0 < s_hat 2) := by
  intro d1 d2 overall s_hat
  refine ⟨?_, ?_, ?_, ?_⟩
  · intro m₁ m₂
    fin_cases m₁ <;> fin_cases m₂ <;> norm_num [overall, d1, d2, s_hat]
  · simp only [vecVar, vecCov, vecMean, Fin.sum_univ_three, overall, d1, d2, s_hat]
    norm_num
  · simp only [vecCov, vecMean, Fin.sum_univ_three, overall, d1, d2, s_hat]
    norm_num
  · norm_num [d2, s_hat]

end IrtAudit
