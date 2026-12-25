import Mathlib.Tactic

/-!
# Experiment 115A: Lean 4.36.0 Formalization of K >= 3 Ordinal RPS Strict Propriety,
Mean-Equivalence Blindness, Negative-Skill Mean-Exact Witness, and Universal Mean-Recalibrator Lower Bound

Extends `Exp 110` (`TheoryClosure110.lean`, scalar / binary squared error) to general
`K + 1`-category ordinal probability forecasts evaluated by normalized Ranked Probability Score (nRPS):
1. `ordinalRPS_proper_decomp`: exact decomposition `expectedRPS q p = expectedRPS p p + cdfDistSq q p`.
2. `ordinalRPS_strictly_proper` & `cdf_eq_imp_pmf_eq`: strict propriety on the probability simplex.
3. `mean_equiv_corr_and_scalar_recal_blind`: any two `K + 1`-category forecasts with equal item-level
   conditional expectations tie identically on Pearson correlation (of expected grades),
   scalar MSE, and every mean-only simplex recalibrator `F (expGrade (Q i))`.
4. `ordinal_k3_mean_matched_neg_skill_witness`: explicit `M = 2, K = 3` simplex witness where a
   mean-exact collapsed forecast achieves `trueCorr = 1` and `0` scalar MSE yet strictly NEGATIVE
   nRPS skill relative to the constant marginal base rate.
5. `ordinal_k3_any_mean_recal_lower_bound`: universal `1/16` excess-RPS lower bound for EVERY
   mean-only simplex recalibrator `F : ℝ → (Fin 3 → ℝ)` on an equal-mean consensus-vs-polarized pair.
6. `ordinal_k3_witness_skill_value` (added 12-23-2026): for the witness of item 4, `Bbase` is the
   pooled base rate of `Pwit`, the exact mean risks are `99/400` (base rate) and `9/20` (mean-exact
   collapsed forecast), and the nRPS skill `1 - risk / base-rate risk` equals `-9/11` (about -81.82%).
-/

open Finset

namespace OrdinalShape115

noncomputable section

/-! ## 1. General (K + 1)-category ordinal nRPS and strict propriety -/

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

lemma sum_mul_indCdf {K : ℕ} (p : Fin (K + 1) → ℝ) (c : Fin K) :
    ∑ y : Fin (K + 1), p y * indCdf y c = cdf p c := by
  unfold cdf indCdf
  refine Finset.sum_congr rfl (fun y _ => ?_)
  split_ifs <;> ring

theorem ordinalRPS_proper_decomp {K : ℕ} (q p : Fin (K + 1) → ℝ)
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

theorem ordinalRPS_strictly_proper {K : ℕ} (hK : 0 < K) (q p : Fin (K + 1) → ℝ)
    (hp : ∑ y : Fin (K + 1), p y = 1) :
    expectedRPS p p ≤ expectedRPS q p ∧
    (expectedRPS q p = expectedRPS p p ↔ ∀ c : Fin K, cdf q c = cdf p c) := by
  have hKpos : (0 : ℝ) < (K : ℝ) := Nat.cast_pos.mpr hK
  have hdec := ordinalRPS_proper_decomp q p hp
  have hnn : 0 ≤ cdfDistSq q p := by
    unfold cdfDistSq
    exact div_nonneg (Finset.sum_nonneg (fun c _ => sq_nonneg _)) hKpos.le
  refine ⟨by linarith, ?_⟩
  rw [hdec]
  constructor
  · intro heq
    have hz : cdfDistSq q p = 0 := by linarith
    unfold cdfDistSq at hz
    have hsum0 : ∑ c : Fin K, (cdf q c - cdf p c) ^ 2 = 0 := by
      exact (div_eq_zero_iff.mp hz).resolve_right hKpos.ne'
    intro c
    have hc0 : (cdf q c - cdf p c) ^ 2 = 0 :=
      (Finset.sum_eq_zero_iff_of_nonneg (fun j _ => sq_nonneg _)).mp hsum0 c (Finset.mem_univ c)
    exact sub_eq_zero.mp (sq_eq_zero_iff.mp hc0)
  · intro hall
    have hz : cdfDistSq q p = 0 := by
      unfold cdfDistSq
      simp [hall]
    linarith

lemma cdf_eq_imp_pmf_eq {K : ℕ} (q p : Fin (K + 1) → ℝ)
    (hq : ∑ y : Fin (K + 1), q y = 1) (hp : ∑ y : Fin (K + 1), p y = 1)
    (hcdf : ∀ c : Fin K, cdf q c = cdf p c) :
    ∀ y : Fin (K + 1), q y = p y := by
  have hprefix : ∀ m : ℕ, m ≤ K →
      (∑ k : Fin (K + 1), if k.val ≤ m then q k else 0) =
      (∑ k : Fin (K + 1), if k.val ≤ m then p k else 0) := by
    intro m hm
    by_cases hlt : m < K
    · exact hcdf ⟨m, hlt⟩
    · have hmK : m = K := Nat.le_antisymm hm (Nat.not_lt.mp hlt)
      rw [hmK]
      have hqall : (∑ k : Fin (K + 1), if k.val ≤ K then q k else 0) = ∑ k : Fin (K + 1), q k := by
        refine Finset.sum_congr rfl (fun k _ => ?_)
        have hk : k.val ≤ K := Nat.lt_succ_iff.mp k.isLt
        simp [hk]
      have hpall : (∑ k : Fin (K + 1), if k.val ≤ K then p k else 0) = ∑ k : Fin (K + 1), p k := by
        refine Finset.sum_congr rfl (fun k _ => ?_)
        have hk : k.val ≤ K := Nat.lt_succ_iff.mp k.isLt
        simp [hk]
      rw [hqall, hpall, hq, hp]
  intro y
  cases hy : y.val with
  | zero =>
    have h0 := hprefix 0 (Nat.zero_le K)
    have hsingle : ∀ (r : Fin (K + 1) → ℝ),
        (∑ k : Fin (K + 1), if k.val ≤ 0 then r k else 0) = r y := by
      intro r
      rw [Finset.sum_eq_single y]
      · simp [hy]
      · intro k _ hne
        have hk0 : ¬ k.val ≤ 0 := by
          intro hle
          apply hne
          exact Fin.ext (by omega)
        simp [hk0]
      · intro hy_mem; exact absurd (Finset.mem_univ y) hy_mem
    rw [hsingle q, hsingle p] at h0
    exact h0
  | succ m =>
    have hyLt : y.val < K + 1 := y.isLt
    have hm1 : m + 1 ≤ K := by omega
    have hm0 : m ≤ K := by omega
    have h1 := hprefix (m + 1) hm1
    have h0 := hprefix m hm0
    have hdiff : ∀ (r : Fin (K + 1) → ℝ),
        (∑ k : Fin (K + 1), if k.val ≤ m + 1 then r k else 0) -
        (∑ k : Fin (K + 1), if k.val ≤ m then r k else 0) = r y := by
      intro r
      rw [← Finset.sum_sub_distrib, Finset.sum_eq_single y]
      · have hle1 : y.val ≤ m + 1 := by omega
        have hnle0 : ¬ y.val ≤ m := by omega
        simp [hle1, hnle0]
      · intro k _ hne
        have hk_ne : k.val ≠ m + 1 := by
          intro heq
          apply hne
          exact Fin.ext (by omega)
        by_cases hkm : k.val ≤ m
        · have hk1 : k.val ≤ m + 1 := by omega
          simp [hkm, hk1]
        · have hk1 : ¬ k.val ≤ m + 1 := by omega
          simp [hkm, hk1]
      · intro hy_mem; exact absurd (Finset.mem_univ y) hy_mem
    have hsub := congrArg₂ (· - ·) h1 h0
    rw [hdiff q, hdiff p] at hsub
    exact hsub

/-! ## 2. Mean-equivalence blindness of correlation, scalar MSE, and mean-only recalibrators -/

def expGrade {K : ℕ} (q : Fin (K + 1) → ℝ) : ℝ :=
  ∑ k : Fin (K + 1), q k * (k.val : ℝ)

def meanM {M : ℕ} (x : Fin M → ℝ) : ℝ :=
  (∑ i : Fin M, x i) / (M : ℝ)

def covM {M : ℕ} (x y : Fin M → ℝ) : ℝ :=
  (∑ i : Fin M, (x i - meanM x) * (y i - meanM y)) / (M : ℝ)

def varM {M : ℕ} (x : Fin M → ℝ) : ℝ :=
  covM x x

def trueCorr {M : ℕ} (q p : Fin M → ℝ) : ℝ :=
  covM q p / Real.sqrt (varM q * varM p)

def meanExpectedRPS {M K : ℕ} (Q P : Fin M → Fin (K + 1) → ℝ) : ℝ :=
  (∑ i : Fin M, expectedRPS (Q i) (P i)) / (M : ℝ)

theorem mean_equiv_corr_and_scalar_recal_blind {M K : ℕ}
    (Q1 Q2 P : Fin M → Fin (K + 1) → ℝ)
    (heq : ∀ i : Fin M, expGrade (Q1 i) = expGrade (Q2 i)) :
    trueCorr (fun i => expGrade (Q1 i)) (fun i => expGrade (P i)) =
      trueCorr (fun i => expGrade (Q2 i)) (fun i => expGrade (P i)) ∧
    meanM (fun i => (expGrade (Q1 i) - expGrade (P i)) ^ 2) =
      meanM (fun i => (expGrade (Q2 i) - expGrade (P i)) ^ 2) ∧
    (∀ F : ℝ → (Fin (K + 1) → ℝ),
      meanExpectedRPS (fun i => F (expGrade (Q1 i))) P =
      meanExpectedRPS (fun i => F (expGrade (Q2 i))) P) := by
  have hfun : (fun i => expGrade (Q1 i)) = (fun i => expGrade (Q2 i)) := funext heq
  refine ⟨?_, ?_, ?_⟩
  · rw [hfun]
  · simp only [heq]
  · intro F; simp only [heq]

/-! ## 3. Explicit K = 3 simplex witness: trueCorr = 1 & 0 scalar MSE yet NEGATIVE nRPS skill -/

def Pwit : Fin 2 → Fin 3 → ℝ := ![ ![1/2, 0, 1/2], ![2/5, 0, 3/5] ]
def Qpt  : Fin 2 → Fin 3 → ℝ := ![ ![0, 1, 0],     ![0, 4/5, 1/5] ]
def Bbase : Fin 2 → Fin 3 → ℝ := ![ ![9/20, 0, 11/20], ![9/20, 0, 11/20] ]

theorem ordinal_k3_mean_matched_neg_skill_witness :
    (∀ i, ∑ k : Fin 3, Pwit i k = 1) ∧
    (∀ i, ∑ k : Fin 3, Qpt i k = 1) ∧
    (∀ i, expGrade (Qpt i) = expGrade (Pwit i)) ∧
    trueCorr (fun i => expGrade (Qpt i)) (fun i => expGrade (Pwit i)) = 1 ∧
    meanExpectedRPS Pwit Pwit < meanExpectedRPS Bbase Pwit ∧
    meanExpectedRPS Bbase Pwit < meanExpectedRPS Qpt Pwit := by
  have hPsum0 : ∑ k : Fin 3, Pwit 0 k = 1 := by simp [Pwit, Fin.sum_univ_three]; norm_num
  have hPsum1 : ∑ k : Fin 3, Pwit 1 k = 1 := by simp [Pwit, Fin.sum_univ_three]; norm_num
  have hPsum : ∀ i : Fin 2, ∑ k : Fin 3, Pwit i k = 1 := Fin.forall_fin_two.mpr ⟨hPsum0, hPsum1⟩
  have hQsum0 : ∑ k : Fin 3, Qpt 0 k = 1 := by simp [Qpt, Fin.sum_univ_three]
  have hQsum1 : ∑ k : Fin 3, Qpt 1 k = 1 := by simp [Qpt, Fin.sum_univ_three]; norm_num
  have hQsum : ∀ i : Fin 2, ∑ k : Fin 3, Qpt i k = 1 := Fin.forall_fin_two.mpr ⟨hQsum0, hQsum1⟩
  have hmuP0 : expGrade (Pwit 0) = 1 := by
    simp [expGrade, Pwit, Fin.sum_univ_three]
  have hmuP1 : expGrade (Pwit 1) = 6/5 := by
    simp [expGrade, Pwit, Fin.sum_univ_three]; norm_num
  have hmuQ0 : expGrade (Qpt 0) = 1 := by
    simp [expGrade, Qpt, Fin.sum_univ_three]
  have hmuQ1 : expGrade (Qpt 1) = 6/5 := by
    simp [expGrade, Qpt, Fin.sum_univ_three]; norm_num
  have hmeq : ∀ i : Fin 2, expGrade (Qpt i) = expGrade (Pwit i) :=
    Fin.forall_fin_two.mpr ⟨hmuQ0.trans hmuP0.symm, hmuQ1.trans hmuP1.symm⟩
  have hcorr : trueCorr (fun i => expGrade (Qpt i)) (fun i => expGrade (Pwit i)) = 1 := by
    have hfun : (fun i => expGrade (Qpt i)) = (fun i => expGrade (Pwit i)) := funext hmeq
    rw [hfun]
    have hvar : varM (fun i => expGrade (Pwit i)) = 1/100 := by
      unfold varM covM meanM
      simp [Fin.sum_univ_two, hmuP0, hmuP1]
      norm_num
    unfold trueCorr
    have hcov : covM (fun i => expGrade (Pwit i)) (fun i => expGrade (Pwit i)) = 1/100 := hvar
    rw [hcov, hvar]
    have hsq : Real.sqrt ((1/100 : ℝ) * (1/100 : ℝ)) = 1/100 := by
      rw [← sq, Real.sqrt_sq (by norm_num)]
    rw [hsq]
    norm_num
  have hRPS_P : meanExpectedRPS Pwit Pwit = 49/200 := by
    simp [meanExpectedRPS, expectedRPS, rpsSingle, cdf, indCdf, Pwit, Fin.sum_univ_two, Fin.sum_univ_three]
    norm_num
  have hRPS_B : meanExpectedRPS Bbase Pwit = 99/400 := by
    simp [meanExpectedRPS, expectedRPS, rpsSingle, cdf, indCdf, Pwit, Bbase, Fin.sum_univ_two, Fin.sum_univ_three]
    norm_num
  have hRPS_Q : meanExpectedRPS Qpt Pwit = 9/20 := by
    simp [meanExpectedRPS, expectedRPS, rpsSingle, cdf, indCdf, Pwit, Qpt, Fin.sum_univ_two, Fin.sum_univ_three]
    norm_num
  refine ⟨hPsum, hQsum, hmeq, hcorr, ?_, ?_⟩
  · rw [hRPS_P, hRPS_B]; norm_num
  · rw [hRPS_B, hRPS_Q]; norm_num

/-! ## 4. Universal lower bound (1/16) for EVERY mean-only simplex recalibrator on K = 3 -/

def Pcons : Fin 3 → ℝ := ![0, 1, 0]
def Ppol  : Fin 3 → ℝ := ![1/2, 0, 1/2]

theorem ordinal_k3_any_mean_recal_lower_bound (F : ℝ → (Fin 3 → ℝ)) :
    expGrade Pcons = 1 ∧
    expGrade Ppol = 1 ∧
    (1/16 : ℝ) ≤ (cdfDistSq (F (expGrade Pcons)) Pcons + cdfDistSq (F (expGrade Ppol)) Ppol) / 2 := by
  have h1 : expGrade Pcons = 1 := by simp [expGrade, Pcons, Fin.sum_univ_three]
  have h2 : expGrade Ppol = 1 := by simp [expGrade, Ppol, Fin.sum_univ_three]
  refine ⟨h1, h2, ?_⟩
  rw [h1, h2]
  set q : Fin 3 → ℝ := F 1
  have hc0_cons : cdf Pcons 0 = 0 := by simp [cdf, Pcons]
  have hc1_cons : cdf Pcons 1 = 1 := by simp [cdf, Pcons, Fin.sum_univ_three]
  have hc0_pol : cdf Ppol 0 = 1/2 := by simp [cdf, Ppol]
  have hc1_pol : cdf Ppol 1 = 1/2 := by simp [cdf, Ppol, Fin.sum_univ_three]
  have hd_cons : cdfDistSq q Pcons = ((cdf q 0 - 0) ^ 2 + (cdf q 1 - 1) ^ 2) / 2 := by
    simp [cdfDistSq, Fin.sum_univ_two, hc0_cons, hc1_cons]
  have hd_pol : cdfDistSq q Ppol = ((cdf q 0 - 1/2) ^ 2 + (cdf q 1 - 1/2) ^ 2) / 2 := by
    simp [cdfDistSq, Fin.sum_univ_two, hc0_pol, hc1_pol]
  rw [hd_cons, hd_pol]
  nlinarith [sq_nonneg (cdf q 0 - 1/4), sq_nonneg (cdf q 1 - 3/4)]

/-! ## 5. Exact risks and skill value of the K = 3 witness (the value quoted in the paper) -/

theorem ordinal_k3_witness_skill_value :
    (∀ k : Fin 3, Bbase 0 k = (Pwit 0 k + Pwit 1 k) / 2) ∧
    (∀ k : Fin 3, Bbase 1 k = (Pwit 0 k + Pwit 1 k) / 2) ∧
    meanExpectedRPS Bbase Pwit = 99/400 ∧
    meanExpectedRPS Qpt Pwit = 9/20 ∧
    1 - meanExpectedRPS Qpt Pwit / meanExpectedRPS Bbase Pwit = -9/11 := by
  have hB0 : ∀ k : Fin 3, Bbase 0 k = (Pwit 0 k + Pwit 1 k) / 2 := by
    intro k; fin_cases k <;> simp [Bbase, Pwit] <;> norm_num
  have hB1 : ∀ k : Fin 3, Bbase 1 k = (Pwit 0 k + Pwit 1 k) / 2 := by
    intro k; fin_cases k <;> simp [Bbase, Pwit] <;> norm_num
  have hRPS_B : meanExpectedRPS Bbase Pwit = 99/400 := by
    simp [meanExpectedRPS, expectedRPS, rpsSingle, cdf, indCdf, Pwit, Bbase, Fin.sum_univ_two, Fin.sum_univ_three]
    norm_num
  have hRPS_Q : meanExpectedRPS Qpt Pwit = 9/20 := by
    simp [meanExpectedRPS, expectedRPS, rpsSingle, cdf, indCdf, Pwit, Qpt, Fin.sum_univ_two, Fin.sum_univ_three]
    norm_num
  refine ⟨hB0, hB1, hRPS_B, hRPS_Q, ?_⟩
  rw [hRPS_B, hRPS_Q]; norm_num

end
end OrdinalShape115
