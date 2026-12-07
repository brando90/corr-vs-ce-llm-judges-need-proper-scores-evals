import Mathlib

/-!
# Experiment 90: finite-sample selection error of a raw proper score (Hoeffding)

`D i` is the per-item loss gap `loss_B - loss_A` on the `i`-th independently sampled labeled item
(one rating each), bounded in `[a, b]`, with population mean `Δ ≥ 0` (judge `A` truly better).
The raw-proper-score ruler picks the wrong judge (or ties) when the sample sum is `≤ 0`.
-/

open MeasureTheory ProbabilityTheory Real Finset
open scoped NNReal

namespace SelectionSC

theorem wrong_pick_hoeffding {Ω : Type*} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
    {D : ℕ → Ω → ℝ} (h_indep : iIndepFun D μ) (hm : ∀ i, Measurable (D i)) {a b Δ : ℝ}
    (hb : ∀ i ω, D i ω ∈ Set.Icc a b) (hmean : ∀ i, μ[D i] = Δ) (hΔ : 0 ≤ Δ) (n : ℕ) :
    μ.real {ω | ∑ i ∈ range n, D i ω ≤ 0}
      ≤ exp (-(n * Δ) ^ 2 / (2 * n * ((‖b - a‖₊ / 2) ^ 2 : ℝ≥0))) := by
  set Y : ℕ → Ω → ℝ := fun i ω => Δ - D i ω with hY
  have hYind : iIndepFun Y μ := by
    have := h_indep.comp (fun _ x => Δ - x) (fun _ => by fun_prop)
    simpa [hY, Function.comp_def] using this
  have hsub : ∀ i < n, HasSubgaussianMGF (Y i) ((‖b - a‖₊ / 2) ^ 2) μ := by
    intro i _
    have h := (hasSubgaussianMGF_of_mem_Icc (μ := μ) (X := D i) (hm i).aemeasurable
      (ae_of_all _ (hb i))).neg
    have heq : (-(fun ω => D i ω - μ[D i])) = Y i := by
      funext ω; simp [hY, hmean i]
    rwa [heq] at h
  have hε : 0 ≤ (n : ℝ) * Δ := mul_nonneg (Nat.cast_nonneg n) hΔ
  have key := HasSubgaussianMGF.measure_sum_range_ge_le_of_iIndepFun hYind hsub hε
  have hset : {ω | ∑ i ∈ range n, D i ω ≤ 0} = {ω | (n : ℝ) * Δ ≤ ∑ i ∈ range n, Y i ω} := by
    ext ω
    simp only [Set.mem_ofPred_eq, hY, Finset.sum_sub_distrib, Finset.sum_const, Finset.card_range,
      nsmul_eq_mul]
    constructor <;> intro h <;> linarith
  rw [hset]
  exact key

/-- The bound in closed form: with `w = b - a > 0` the wrong-pick probability is at most
`exp(-2 n Δ² / w²)`. -/
theorem hoeffding_closed_form {n : ℕ} (hn : 0 < n) {Δ w : ℝ} (hw : 0 < w) :
    -((n : ℝ) * Δ) ^ 2 / (2 * n * ((w / 2) ^ 2)) = -(2 * n * Δ ^ 2 / w ^ 2) := by
  have : (n : ℝ) ≠ 0 := by exact_mod_cast hn.ne'
  field_simp

/-- Sample complexity: `n ≥ w² log(1/δ) / (2 Δ²)` labeled items make `exp(-2 n Δ²/w²) ≤ δ`. -/
theorem n_for_delta {n : ℕ} {Δ w δ : ℝ} (hΔ : 0 < Δ) (hw : 0 < w) (hδ : 0 < δ)
    (hN : w ^ 2 * log (1 / δ) / (2 * Δ ^ 2) ≤ n) :
    exp (-(2 * n * Δ ^ 2 / w ^ 2)) ≤ δ := by
  have hpos : 0 < 2 * Δ ^ 2 / w ^ 2 := by positivity
  have h1 : log (1 / δ) ≤ 2 * n * Δ ^ 2 / w ^ 2 := by
    have h2 : w ^ 2 * log (1 / δ) / (2 * Δ ^ 2) * (2 * Δ ^ 2 / w ^ 2) = log (1 / δ) := by
      field_simp
    have h3 : (n : ℝ) * (2 * Δ ^ 2 / w ^ 2) = 2 * n * Δ ^ 2 / w ^ 2 := by ring
    calc log (1 / δ) = w ^ 2 * log (1 / δ) / (2 * Δ ^ 2) * (2 * Δ ^ 2 / w ^ 2) := h2.symm
      _ ≤ (n : ℝ) * (2 * Δ ^ 2 / w ^ 2) := mul_le_mul_of_nonneg_right hN hpos.le
      _ = _ := h3
  have : exp (-(2 * n * Δ ^ 2 / w ^ 2)) ≤ exp (-log (1 / δ)) := exp_le_exp.mpr (by linarith)
  rwa [log_div (by norm_num) hδ.ne', log_one, zero_sub, neg_neg, exp_log hδ] at this

end SelectionSC
