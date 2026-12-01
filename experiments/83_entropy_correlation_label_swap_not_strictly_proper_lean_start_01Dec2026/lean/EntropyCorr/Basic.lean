import Mathlib

/-!
# Experiment 83: entropy correlation does not identify the human label distribution

Entropy correlation (Uma et al. 2020, listed by Plank 2022 among soft evaluation metrics) is the
Pearson correlation, across items, between the Shannon entropy of the human label distribution
`p i` and that of the forecast `q i`.

Proved here (over `ℝ`, finitely many items `Fin n`):
1. `entropy_comp_perm`: on any finite label set, permuting a forecast's labels keeps its Shannon
   entropy; so `entCorrK_perm`: per-item label permutations leave entropy correlation unchanged.
2. Binary case with `Real.binEntropy`: `entCorr_swap` (`q ↦ 1 - q` keeps entropy correlation) and
   `entCorr_truth_eq_swap_eq_one`: if the human entropies are not all equal, the truthful forecast
   `p` and the swapped forecast `1 - p` both have entropy correlation exactly `1`.
3. `entCorr_const_zero`: if the human entropies are constant the population variance is `0`; the
   correlation is then `0/0` (undefined; Lean's division convention returns `0`), so the
   non-constant hypothesis cannot be dropped from (2).
4. `brier_swap_gap`, `brier_swap_strict`: the expected (one-coordinate) Brier score of `1 - p`
   exceeds that of `p` by `∑ (1 - 2 p_i)²`, strictly whenever some `p_i ≠ 1/2`.
5. `logloss_swap_gap_pos`, `logloss_swap_strict`: for `0 < p_i < 1`, the expected log loss of
   `1 - p_i` exceeds that of `p_i` by `(2 p_i - 1) (log p_i - log (1 - p_i)) > 0` when `p_i ≠ 1/2`.
6. `instance_half_ninetenths`: a concrete instance `p = (1/2, 9/10)` where all hypotheses hold.
-/

open Finset BigOperators Real

namespace EntropyCorr

/-! ## Pearson correlation on `Fin n` (population form) -/

variable {n : ℕ}

noncomputable def mean (x : Fin n → ℝ) : ℝ := (∑ i, x i) / n
noncomputable def cov (x y : Fin n → ℝ) : ℝ := ∑ i, (x i - mean x) * (y i - mean y)
noncomputable def pearson (x y : Fin n → ℝ) : ℝ := cov x y / Real.sqrt (cov x x * cov y y)

theorem cov_self_nonneg (x : Fin n → ℝ) : 0 ≤ cov x x :=
  Finset.sum_nonneg (fun _i _ => mul_self_nonneg _)

/-- A non-constant vector has positive (unnormalized) variance. -/
theorem cov_self_pos {x : Fin n → ℝ} (h : ∃ i j, x i ≠ x j) : 0 < cov x x := by
  rcases lt_or_eq_of_le (cov_self_nonneg x) with hlt | heq
  · exact hlt
  · exfalso
    obtain ⟨i, j, hij⟩ := h
    have hz := (Finset.sum_eq_zero_iff_of_nonneg (fun k _ => mul_self_nonneg (x k - mean x))).1
      heq.symm
    have hi : x i - mean x = 0 := mul_self_eq_zero.1 (hz i (Finset.mem_univ _))
    have hj : x j - mean x = 0 := mul_self_eq_zero.1 (hz j (Finset.mem_univ _))
    exact hij (by linarith)

/-- `pearson x x = 1` for non-constant `x`. -/
theorem pearson_self {x : Fin n → ℝ} (h : ∃ i j, x i ≠ x j) : pearson x x = 1 := by
  have hp := cov_self_pos h
  unfold pearson
  rw [Real.sqrt_mul_self hp.le, div_self hp.ne']

/-- Constant `x`: zero variance, so the correlation is `0/0` (Lean returns `0`). -/
theorem cov_self_const {x : Fin n → ℝ} (h : ∀ i j, x i = x j) : cov x x = 0 := by
  by_contra hne
  have hpos : 0 < cov x x := lt_of_le_of_ne (cov_self_nonneg x) (Ne.symm hne)
  unfold cov at hpos
  rcases Nat.eq_zero_or_pos n with hn | hn
  · subst hn; simp at hpos
  · have hm : mean x = x ⟨0, hn⟩ := by
      unfold mean
      have : ∑ i, x i = ∑ _i : Fin n, x ⟨0, hn⟩ := Finset.sum_congr rfl (fun i _ => h i _)
      rw [this, Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
      field_simp
    have : ∑ i, (x i - mean x) * (x i - mean x) = 0 :=
      Finset.sum_eq_zero (fun i _ => by rw [hm, h i ⟨0, hn⟩]; ring)
    linarith

/-! ## K-class: entropy is invariant under label permutations -/

/-- Shannon entropy (nats) of a vector on a finite label set. -/
noncomputable def entropy {κ : Type*} [Fintype κ] (q : κ → ℝ) : ℝ := ∑ k, Real.negMulLog (q k)

theorem entropy_comp_perm {κ : Type*} [Fintype κ] (q : κ → ℝ) (σ : Equiv.Perm κ) :
    entropy (q ∘ σ) = entropy q := by
  unfold entropy
  exact Equiv.sum_comp σ (fun k => Real.negMulLog (q k))

/-- K-class entropy correlation between human distributions `p i` and forecasts `q i`. -/
noncomputable def entCorrK {κ : Type*} [Fintype κ] (p q : Fin n → κ → ℝ) : ℝ :=
  pearson (fun i => entropy (p i)) (fun i => entropy (q i))

/-- Per-item label permutations leave entropy correlation unchanged. -/
theorem entCorrK_perm {κ : Type*} [Fintype κ] (p q : Fin n → κ → ℝ)
    (σ : Fin n → Equiv.Perm κ) :
    entCorrK p (fun i => q i ∘ σ i) = entCorrK p q := by
  unfold entCorrK
  congr 1
  funext i
  exact entropy_comp_perm (q i) (σ i)

/-! ## Binary case -/

/-- Binary entropy correlation; `p i`, `q i` are the probabilities of label 1. -/
noncomputable def entCorr (p q : Fin n → ℝ) : ℝ :=
  pearson (fun i => binEntropy (p i)) (fun i => binEntropy (q i))

theorem entCorr_swap (p q : Fin n → ℝ) : entCorr p (fun i => 1 - q i) = entCorr p q := by
  unfold entCorr
  simp only [binEntropy_one_sub]

/-- **Main theorem.** Non-constant human entropies: truthful and swapped forecasts both score 1. -/
theorem entCorr_truth_eq_swap_eq_one (p : Fin n → ℝ)
    (hvar : ∃ i j, binEntropy (p i) ≠ binEntropy (p j)) :
    entCorr p p = 1 ∧ entCorr p (fun i => 1 - p i) = 1 := by
  have h1 : entCorr p p = 1 := pearson_self hvar
  exact ⟨h1, by rw [entCorr_swap]; exact h1⟩

/-- Necessity of the hypothesis: constant human entropies give zero variance (undefined EC). -/
theorem entCorr_const_zero (p : Fin n → ℝ) (hc : ∀ i j, binEntropy (p i) = binEntropy (p j)) :
    cov (fun i => binEntropy (p i)) (fun i => binEntropy (p i)) = 0 :=
  cov_self_const hc

/-- Expected one-coordinate Brier score `E_{Y~Bern(p)} (q - Y)²`. -/
def brier (p q : ℝ) : ℝ := p * (q - 1) ^ 2 + (1 - p) * q ^ 2

theorem brier_eq (p q : ℝ) : brier p q = (q - p) ^ 2 + p * (1 - p) := by unfold brier; ring

theorem brier_swap_gap (p : ℝ) : brier p (1 - p) - brier p p = (1 - 2 * p) ^ 2 := by
  unfold brier; ring

theorem brier_swap_gap_pos {p : ℝ} (h : p ≠ 1 / 2) : 0 < brier p (1 - p) - brier p p := by
  rw [brier_swap_gap]
  have : 1 - 2 * p ≠ 0 := by intro h'; apply h; linarith
  positivity

/-- Summed over items: strictly worse whenever some `p i ≠ 1/2`. -/
theorem brier_swap_strict (p : Fin n → ℝ) (h : ∃ i, p i ≠ 1 / 2) :
    ∑ i, brier (p i) (p i) < ∑ i, brier (p i) (1 - p i) := by
  obtain ⟨i, hi⟩ := h
  rw [← sub_pos, ← Finset.sum_sub_distrib]
  exact Finset.sum_pos' (fun j _ => by rw [brier_swap_gap]; positivity)
    ⟨i, Finset.mem_univ _, brier_swap_gap_pos hi⟩

/-- Expected log loss `E_{Y~Bern(p)} [-log q_Y]`. -/
noncomputable def logloss (p q : ℝ) : ℝ := -(p * Real.log q + (1 - p) * Real.log (1 - q))

theorem logloss_swap_gap (p : ℝ) :
    logloss p (1 - p) - logloss p p = (2 * p - 1) * (Real.log p - Real.log (1 - p)) := by
  unfold logloss
  simp only [sub_sub_cancel]
  ring

theorem logloss_swap_gap_pos {p : ℝ} (h0 : 0 < p) (h1 : p < 1) (h : p ≠ 1 / 2) :
    0 < logloss p (1 - p) - logloss p p := by
  rw [logloss_swap_gap]
  rcases lt_or_gt_of_ne h with hl | hg
  · have hlog : Real.log p < Real.log (1 - p) := Real.log_lt_log h0 (by linarith)
    have ha : 2 * p - 1 < 0 := by linarith
    have hb : Real.log p - Real.log (1 - p) < 0 := by linarith
    exact mul_pos_of_neg_of_neg ha hb
  · have hlog : Real.log (1 - p) < Real.log p := Real.log_lt_log (by linarith) (by linarith)
    have ha : 0 < 2 * p - 1 := by linarith
    have hb : 0 < Real.log p - Real.log (1 - p) := by linarith
    exact mul_pos ha hb

theorem logloss_swap_gap_nonneg {p : ℝ} (h0 : 0 < p) (h1 : p < 1) :
    0 ≤ logloss p (1 - p) - logloss p p := by
  by_cases h : p = 1 / 2
  · rw [logloss_swap_gap, h]; norm_num
  · exact (logloss_swap_gap_pos h0 h1 h).le

theorem logloss_swap_strict (p : Fin n → ℝ) (h0 : ∀ i, 0 < p i) (h1 : ∀ i, p i < 1)
    (h : ∃ i, p i ≠ 1 / 2) :
    ∑ i, logloss (p i) (p i) < ∑ i, logloss (p i) (1 - p i) := by
  obtain ⟨i, hi⟩ := h
  rw [← sub_pos, ← Finset.sum_sub_distrib]
  exact Finset.sum_pos' (fun j _ => logloss_swap_gap_nonneg (h0 j) (h1 j))
    ⟨i, Finset.mem_univ _, logloss_swap_gap_pos (h0 i) (h1 i) hi⟩

/-- On items with `p ≠ 1/2`, the swapped forecast's mode is the human minority label. -/
theorem swap_mode_is_minority {p : ℝ} (h : p ≠ 1 / 2) : (1 / 2 < 1 - p) ↔ ¬ (1 / 2 < p) := by
  constructor
  · intro h1 h2; linarith
  · intro h2
    have h2 : p ≤ 1 / 2 := not_lt.1 h2
    rcases lt_or_eq_of_le h2 with hl | he
    · linarith
    · exact absurd he h

/-! ## Concrete instance: `p = (1/2, 9/10)` -/

noncomputable def pInst : Fin 2 → ℝ := ![1 / 2, 9 / 10]

theorem instance_half_ninetenths :
    entCorr pInst pInst = 1 ∧ entCorr pInst (fun i => 1 - pInst i) = 1 ∧
    ∑ i, brier (pInst i) (pInst i) < ∑ i, brier (pInst i) (1 - pInst i) ∧
    ∑ i, logloss (pInst i) (pInst i) < ∑ i, logloss (pInst i) (1 - pInst i) := by
  have hvar : ∃ i j, binEntropy (pInst i) ≠ binEntropy (pInst j) := by
    refine ⟨0, 1, ?_⟩
    simp only [pInst, Matrix.cons_val_zero, Matrix.cons_val_one]
    have h0 : binEntropy (1 / 2 : ℝ) = Real.log 2 := by
      rw [one_div]; exact binEntropy_two_inv
    have h1 : binEntropy (9 / 10 : ℝ) < Real.log 2 :=
      binEntropy_lt_log_two.2 (by norm_num)
    rw [h0]; exact h1.ne'
  have hne : ∃ i, pInst i ≠ 1 / 2 := ⟨1, by simp [pInst]; norm_num⟩
  obtain ⟨a, b⟩ := entCorr_truth_eq_swap_eq_one pInst hvar
  refine ⟨a, b, brier_swap_strict pInst hne, logloss_swap_strict pInst ?_ ?_ hne⟩
  · intro i; fin_cases i <;> norm_num [pInst]
  · intro i; fin_cases i <;> norm_num [pInst]

end EntropyCorr
