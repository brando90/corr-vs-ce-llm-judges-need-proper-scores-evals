import Mathlib.Analysis.SpecialFunctions.Gaussian.GaussianIntegral
import Mathlib.MeasureTheory.Integral.Gamma
import Mathlib.Tactic

/-!
# Experiment 110: Complete Lean 4.36.0 Theory Closure for ICML 2027 Section 2

Closes the remaining paper-proof statements in `sections/02_theory.tex`:
1. Prop. 1: Conditional population label-noise correlation scaling (`label_noise_cov_eq`,
   `label_noise_var_decomp`, `label_noise_corr_scale`, `label_noise_corr_orders_iff`).
2. Remark 1: Positive-affine Pearson invariance (`pearson_pos_affine_inv`), strict-order
   invariance (`strictMono_order_iff`), unbounded deployed squared risk at fixed correlation
   (`deployed_sq_risk_unbounded`), and a bounded simplex `[0, 1]` negative-skill witness at
   Pearson correlation `1` (`simplex_rho_one_neg_skill_witness`).
3. Prop. 2: Explicit strictly increasing recalibrators achieving zero excess risk on `qAff`
   and `qMono`, plus the universal lower bound `1/100` for every recalibrator of `qCal`.
4. Prop. 4: `[0, ∞)` (`Ici 0`) domain bridge for `averaged_regret_le` (`averaged_regret_Ici_le`)
   plus a concrete satisfiability witness (`averaged_regret_Ici_witness`).
-/

open Real MeasureTheory Set Finset

namespace TheoryClosure110

noncomputable section

/-! ## 1. Finite-universe moments and conditional label-noise correlation scaling (Prop. 1) -/

def meanM {M : ℕ} (x : Fin M → ℝ) : ℝ :=
  (∑ i : Fin M, x i) / (M : ℝ)

def covM {M : ℕ} (x y : Fin M → ℝ) : ℝ :=
  (∑ i : Fin M, (x i - meanM x) * (y i - meanM y)) / (M : ℝ)

def varM {M : ℕ} (x : Fin M → ℝ) : ℝ :=
  covM x x

def totalLabelVar {M : ℕ} (p vY : Fin M → ℝ) : ℝ :=
  varM p + meanM vY

def trueCorr {M : ℕ} (q p : Fin M → ℝ) : ℝ :=
  covM q p / Real.sqrt (varM q * varM p)

def noisyCorr {M : ℕ} (q p vY : Fin M → ℝ) : ℝ :=
  covM q p / Real.sqrt (varM q * totalLabelVar p vY)

def jointMeanY {M K : ℕ} (P : Fin M → Fin K → ℝ) (y : Fin K → ℝ) : ℝ :=
  (∑ i : Fin M, ∑ k : Fin K, P i k * y k) / (M : ℝ)

def jointCov {M K : ℕ} (q : Fin M → ℝ) (P : Fin M → Fin K → ℝ) (y : Fin K → ℝ) : ℝ :=
  (∑ i : Fin M, ∑ k : Fin K, P i k * ((q i - meanM q) * (y k - jointMeanY P y))) / (M : ℝ)

def jointVarY {M K : ℕ} (P : Fin M → Fin K → ℝ) (y : Fin K → ℝ) : ℝ :=
  (∑ i : Fin M, ∑ k : Fin K, P i k * (y k - jointMeanY P y) ^ 2) / (M : ℝ)

def condVarY {M K : ℕ} (P : Fin M → Fin K → ℝ) (y : Fin K → ℝ) (p : Fin M → ℝ) (i : Fin M) : ℝ :=
  ∑ k : Fin K, P i k * (y k - p i) ^ 2

theorem jointMeanY_eq_meanM {M K : ℕ} (P : Fin M → Fin K → ℝ) (y : Fin K → ℝ) (p : Fin M → ℝ)
    (hmean : ∀ i : Fin M, ∑ k : Fin K, P i k * y k = p i) :
    jointMeanY P y = meanM p := by
  simp only [jointMeanY, meanM, hmean]

theorem label_noise_cov_eq {M K : ℕ} (q : Fin M → ℝ) (P : Fin M → Fin K → ℝ)
    (y : Fin K → ℝ) (p : Fin M → ℝ)
    (hprob : ∀ i : Fin M, ∑ k : Fin K, P i k = 1)
    (hmean : ∀ i : Fin M, ∑ k : Fin K, P i k * y k = p i) :
    jointCov q P y = covM q p := by
  unfold jointCov covM
  rw [jointMeanY_eq_meanM P y p hmean]
  congr 1
  refine Finset.sum_congr rfl (fun i _ => ?_)
  have h1 :
      ∑ k : Fin K, P i k * ((q i - meanM q) * (y k - meanM p)) =
      (q i - meanM q) * ((∑ k : Fin K, P i k * y k) - (∑ k : Fin K, P i k) * meanM p) := by
    rw [Finset.sum_mul, mul_sub, Finset.mul_sum, Finset.mul_sum, ← Finset.sum_sub_distrib]
    refine Finset.sum_congr rfl (fun k _ => ?_)
    ring
  rw [h1, hmean i, hprob i, one_mul]

theorem label_noise_var_decomp {M K : ℕ} (P : Fin M → Fin K → ℝ)
    (y : Fin K → ℝ) (p : Fin M → ℝ)
    (hprob : ∀ i : Fin M, ∑ k : Fin K, P i k = 1)
    (hmean : ∀ i : Fin M, ∑ k : Fin K, P i k * y k = p i) :
    jointVarY P y = totalLabelVar p (condVarY P y p) := by
  unfold jointVarY totalLabelVar varM covM condVarY
  rw [jointMeanY_eq_meanM P y p hmean]
  unfold meanM
  rw [← add_div, ← Finset.sum_add_distrib]
  congr 1
  refine Finset.sum_congr rfl (fun i _ => ?_)
  have hcross : ∑ k : Fin K, P i k * (y k - p i) = 0 := by
    have hsplit :
        ∑ k : Fin K, P i k * (y k - p i) =
        (∑ k : Fin K, P i k * y k) - (∑ k : Fin K, P i k) * p i := by
      rw [Finset.sum_mul, ← Finset.sum_sub_distrib]
      refine Finset.sum_congr rfl (fun k _ => ?_)
      ring
    rw [hsplit, hmean i, hprob i, one_mul, sub_self]
  have hexp :
      ∑ k : Fin K, P i k * (y k - (∑ j : Fin M, p j) / (M : ℝ)) ^ 2 =
      (∑ k : Fin K, P i k) * ((p i - (∑ j : Fin M, p j) / (M : ℝ)) * (p i - (∑ j : Fin M, p j) / (M : ℝ))) +
      2 * (p i - (∑ j : Fin M, p j) / (M : ℝ)) * (∑ k : Fin K, P i k * (y k - p i)) +
      ∑ k : Fin K, P i k * (y k - p i) ^ 2 := by
    rw [Finset.sum_mul, Finset.mul_sum, ← Finset.sum_add_distrib, ← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl (fun k _ => ?_)
    ring
  rw [hexp, hprob i, one_mul, hcross, mul_zero, add_zero]

theorem meanM_nonneg {M : ℕ} (x : Fin M → ℝ) (hx : ∀ i, 0 ≤ x i) : 0 ≤ meanM x := by
  unfold meanM
  exact div_nonneg (Finset.sum_nonneg (fun i _ => hx i)) (Nat.cast_nonneg M)

theorem label_noise_corr_scale {M : ℕ} (q p vY : Fin M → ℝ)
    (hq : 0 < varM q) (hp : 0 < varM p) (hv : ∀ i, 0 ≤ vY i) :
    0 < totalLabelVar p vY ∧
    0 < Real.sqrt (varM p / totalLabelVar p vY) ∧
    noisyCorr q p vY = Real.sqrt (varM p / totalLabelVar p vY) * trueCorr q p := by
  have hmv : 0 ≤ meanM vY := meanM_nonneg vY hv
  have hVY : 0 < totalLabelVar p vY := by
    unfold totalLabelVar
    linarith
  have hs_pos : 0 < Real.sqrt (varM p / totalLabelVar p vY) :=
    Real.sqrt_pos.mpr (div_pos hp hVY)
  refine ⟨hVY, hs_pos, ?_⟩
  unfold noisyCorr trueCorr
  rw [Real.sqrt_div hp.le, Real.sqrt_mul hq.le, Real.sqrt_mul hq.le]
  have hsqq : Real.sqrt (varM q) ≠ 0 := (Real.sqrt_pos.mpr hq).ne'
  have hsqp : Real.sqrt (varM p) ≠ 0 := (Real.sqrt_pos.mpr hp).ne'
  have hsqY : Real.sqrt (totalLabelVar p vY) ≠ 0 := (Real.sqrt_pos.mpr hVY).ne'
  field_simp [hsqq, hsqp, hsqY]

theorem label_noise_corr_orders_iff {M : ℕ} (q1 q2 p vY : Fin M → ℝ)
    (hq1 : 0 < varM q1) (hq2 : 0 < varM q2) (hp : 0 < varM p) (hv : ∀ i, 0 ≤ vY i) :
    noisyCorr q1 p vY < noisyCorr q2 p vY ↔ trueCorr q1 p < trueCorr q2 p := by
  obtain ⟨_, hs_pos, h1⟩ := label_noise_corr_scale q1 p vY hq1 hp hv
  obtain ⟨_, _, h2⟩ := label_noise_corr_scale q2 p vY hq2 hp hv
  rw [h1, h2]
  constructor
  · intro h; exact lt_of_mul_lt_mul_left h hs_pos.le
  · intro h; exact mul_lt_mul_of_pos_left h hs_pos

/-- Concrete satisfiability witness for the Prop. 1 hypotheses on a 2-item binary law. -/
theorem label_noise_witness :
    let p : Fin 2 → ℝ := ![1/4, 3/4]
    let q1 : Fin 2 → ℝ := ![2/5, 1/5]
    let q2 : Fin 2 → ℝ := ![1/5, 4/5]
    let P : Fin 2 → Fin 2 → ℝ := ![ ![3/4, 1/4], ![1/4, 3/4] ]
    let y : Fin 2 → ℝ := ![0, 1]
    (∀ i, ∑ k, P i k = 1) ∧
    (∀ i, ∑ k, P i k * y k = p i) ∧
    0 < varM q1 ∧ 0 < varM q2 ∧ 0 < varM p ∧
    (∀ i, 0 ≤ condVarY P y p i) ∧
    noisyCorr q1 p (condVarY P y p) < noisyCorr q2 p (condVarY P y p) := by
  intro p q1 q2 P y
  have hprob : ∀ i : Fin 2, ∑ k : Fin 2, P i k = 1 := by
    intro i; fin_cases i <;> simp [P, Fin.sum_univ_two] <;> norm_num
  have hmean : ∀ i : Fin 2, ∑ k : Fin 2, P i k * y k = p i := by
    intro i; fin_cases i <;> simp [P, y, p, Fin.sum_univ_two]
  have hq1 : 0 < varM q1 := by
    simp [varM, covM, meanM, q1, Fin.sum_univ_two]; norm_num
  have hq2 : 0 < varM q2 := by
    simp [varM, covM, meanM, q2, Fin.sum_univ_two]; norm_num
  have hp : 0 < varM p := by
    simp [varM, covM, meanM, p, Fin.sum_univ_two]; norm_num
  have hv : ∀ i : Fin 2, 0 ≤ condVarY P y p i := by
    intro i; fin_cases i <;> simp [condVarY, P, y, p, Fin.sum_univ_two] <;> norm_num
  have hlt : trueCorr q1 p < trueCorr q2 p := by
    have hc1 : covM q1 p < 0 := by
      simp [covM, meanM, q1, p, Fin.sum_univ_two]; norm_num
    have hc2 : 0 < covM q2 p := by
      simp [covM, meanM, q2, p, Fin.sum_univ_two]; norm_num
    have hd1 : 0 < Real.sqrt (varM q1 * varM p) := Real.sqrt_pos.mpr (mul_pos hq1 hp)
    have hd2 : 0 < Real.sqrt (varM q2 * varM p) := Real.sqrt_pos.mpr (mul_pos hq2 hp)
    have ht1 : trueCorr q1 p < 0 := div_neg_of_neg_of_pos hc1 hd1
    have ht2 : 0 < trueCorr q2 p := div_pos hc2 hd2
    linarith
  exact ⟨hprob, hmean, hq1, hq2, hp, hv,
    (label_noise_corr_orders_iff q1 q2 p (condVarY P y p) hq1 hq2 hp hv).mpr hlt⟩

/-! ## 2. Invariance, unbounded scalar risk, and simplex negative-skill witness (Remark 1) -/

theorem meanM_affine {M : ℕ} (hM : 0 < M) (q : Fin M → ℝ) (a β : ℝ) :
    meanM (fun i => a + β * q i) = a + β * meanM q := by
  have hM_ne : (M : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr hM.ne'
  unfold meanM
  rw [Finset.sum_add_distrib, Finset.sum_const, Finset.card_univ, Fintype.card_fin,
    nsmul_eq_mul, ← Finset.mul_sum]
  field_simp [hM_ne]

theorem covM_pos_affine_left {M : ℕ} (hM : 0 < M) (q p : Fin M → ℝ) (a β : ℝ) :
    covM (fun i => a + β * q i) p = β * covM q p := by
  unfold covM
  rw [meanM_affine hM q a β, ← mul_div_assoc, Finset.mul_sum]
  congr 1
  refine Finset.sum_congr rfl (fun i _ => ?_)
  ring

theorem varM_pos_affine {M : ℕ} (hM : 0 < M) (q : Fin M → ℝ) (a β : ℝ) :
    varM (fun i => a + β * q i) = β ^ 2 * varM q := by
  unfold varM covM
  rw [meanM_affine hM q a β, ← mul_div_assoc, Finset.mul_sum]
  congr 1
  refine Finset.sum_congr rfl (fun i _ => ?_)
  ring

theorem pearson_pos_affine_inv {M : ℕ} (hM : 0 < M) (q p : Fin M → ℝ) (a β : ℝ)
    (hβ : 0 < β) (hq : 0 < varM q) (hp : 0 < varM p) :
    trueCorr (fun i => a + β * q i) p = trueCorr q p := by
  unfold trueCorr
  rw [covM_pos_affine_left hM q p a β, varM_pos_affine hM q a β]
  have hmul : β ^ 2 * varM q * varM p = β ^ 2 * (varM q * varM p) := by ring
  rw [hmul, Real.sqrt_mul (sq_nonneg β), Real.sqrt_sq hβ.le]
  have hβ_ne : β ≠ 0 := hβ.ne'
  have hsq_ne : Real.sqrt (varM q * varM p) ≠ 0 := (Real.sqrt_pos.mpr (mul_pos hq hp)).ne'
  field_simp [hβ_ne, hsq_ne]

theorem strictMono_order_iff {g : ℝ → ℝ} (hg : StrictMono g) (x y : ℝ) :
    g x < g y ↔ x < y :=
  hg.lt_iff_lt

theorem deployed_sq_risk_unbounded {M : ℕ} (hM : 0 < M) (q p : Fin M → ℝ) (B : ℝ) :
    ∃ a : ℝ, B < meanM (fun i => (a + q i - p i) ^ 2) := by
  set d : Fin M → ℝ := fun i => q i - p i
  set μ : ℝ := meanM d
  set t : ℝ := max B 0 + 1
  refine ⟨t - μ, ?_⟩
  have hM_pos : (0 : ℝ) < (M : ℝ) := Nat.cast_pos.mpr hM
  have hM_ne : (M : ℝ) ≠ 0 := hM_pos.ne'
  have hsum_zero : ∑ i : Fin M, (d i - μ) = 0 := by
    rw [Finset.sum_sub_distrib, Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
    unfold μ meanM
    field_simp [hM_ne]
    ring
  have hdecomp :
      meanM (fun i => (t - μ + q i - p i) ^ 2) =
      meanM (fun i => (d i - μ) ^ 2) + t ^ 2 := by
    unfold meanM
    have hsum :
        ∑ i : Fin M, (t - μ + q i - p i) ^ 2 =
        (∑ i : Fin M, (d i - μ) ^ 2) + 2 * t * (∑ i : Fin M, (d i - μ)) +
        (M : ℝ) * t ^ 2 := by
      have hconst : (M : ℝ) * t ^ 2 = ∑ _i : Fin M, t ^ 2 := by
        rw [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
      rw [hconst, Finset.mul_sum, ← Finset.sum_add_distrib, ← Finset.sum_add_distrib]
      refine Finset.sum_congr rfl (fun i _ => ?_)
      dsimp [d]
      ring
    rw [hsum, hsum_zero, mul_zero, add_zero, add_div, mul_div_cancel_left₀ _ hM_ne]
  have hvar_nn : 0 ≤ meanM (fun i => (d i - μ) ^ 2) :=
    meanM_nonneg _ (fun i => sq_nonneg _)
  have ht_ge1 : 1 ≤ t := by
    dsimp [t]
    linarith [le_max_right B 0]
  have ht_gtB : B < t := by
    dsimp [t]
    linarith [le_max_left B 0]
  have ht_sq : t ≤ t ^ 2 := by nlinarith
  rw [hdecomp]
  linarith

def expectedBrier {M : ℕ} (q p : Fin M → ℝ) : ℝ :=
  meanM (fun i => p i * (1 - p i) + (q i - p i) ^ 2)

/-- Bounded simplex `[0, 1]` witness with Pearson correlation `1` yet Brier skill `-3/5 < 0`. -/
theorem simplex_rho_one_neg_skill_witness :
    let p : Fin 2 → ℝ := ![2/5, 3/5]
    let q : Fin 2 → ℝ := ![4/5, 1]
    let b : Fin 2 → ℝ := ![1/2, 1/2]
    (∀ i, 0 ≤ p i ∧ p i ≤ 1 ∧ 0 ≤ q i ∧ q i ≤ 1) ∧
    trueCorr q p = 1 ∧
    expectedBrier q p = 2/5 ∧
    expectedBrier b p = 1/4 ∧
    1 - expectedBrier q p / expectedBrier b p = -3/5 := by
  intro p q b
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · intro i; fin_cases i <;> simp [p, q] <;> norm_num
  · have hcov : covM q p = 1/100 := by
      simp [covM, meanM, q, p, Fin.sum_univ_two]; norm_num
    have hvq : varM q = 1/100 := by
      simp [varM, covM, meanM, q, Fin.sum_univ_two]; norm_num
    have hvp : varM p = 1/100 := by
      simp [varM, covM, meanM, p, Fin.sum_univ_two]; norm_num
    unfold trueCorr
    rw [hcov, hvq, hvp]
    have hsq : Real.sqrt ((1/100 : ℝ) * (1/100 : ℝ)) = 1/100 := by
      rw [← sq, Real.sqrt_sq (by norm_num)]
    rw [hsq]
    norm_num
  · simp [expectedBrier, meanM, q, p, Fin.sum_univ_two]; norm_num
  · simp [expectedBrier, meanM, b, p, Fin.sum_univ_two]; norm_num
  · have hq : expectedBrier q p = 2/5 := by
      simp [expectedBrier, meanM, q, p, Fin.sum_univ_two]; norm_num
    have hb : expectedBrier b p = 1/4 := by
      simp [expectedBrier, meanM, b, p, Fin.sum_univ_two]; norm_num
    rw [hq, hb]; norm_num

/-! ## 3. Exact monotone recalibration closure on the 3-judge rational witness (Prop. 2) -/

def pstar : Fin 4 → ℚ := ![1/10, 3/10, 7/10, 9/10]
def qCal  : Fin 4 → ℚ := ![1/5, 1/5, 4/5, 4/5]
def qAff  : Fin 4 → ℚ := ![17/40, 19/40, 23/40, 25/40]
def qMono : Fin 4 → ℚ := ![1/10, 1/8, 3/20, 9/10]

def excess (q : Fin 4 → ℚ) : ℚ :=
  (∑ i : Fin 4, (q i - pstar i) ^ 2) / 4

def gAff (x : ℚ) : ℚ := 4 * x - 8/5

def gMono (x : ℚ) : ℚ :=
  if x ≤ 1/10 then x
  else if x ≤ 1/8 then 1/10 + 8 * (x - 1/10)
  else if x ≤ 3/20 then 3/10 + 16 * (x - 1/8)
  else 7/10 + (4/15) * (x - 3/20)

theorem gAff_strictMono : StrictMono gAff := by
  intro x y hxy
  unfold gAff
  linarith

theorem gMono_strictMono : StrictMono gMono := by
  intro x y hxy
  unfold gMono
  split_ifs <;> linarith

theorem toy_mono_recal_aff_zero : excess (gAff ∘ qAff) = 0 := by
  simp [excess, gAff, qAff, pstar, Fin.sum_univ_four]
  norm_num

theorem toy_mono_recal_mono_zero : excess (gMono ∘ qMono) = 0 := by
  simp [excess, gMono, qMono, pstar, Fin.sum_univ_four]
  norm_num

theorem toy_any_recal_cal_ge (g : ℚ → ℚ) : (1/100 : ℚ) ≤ excess (g ∘ qCal) := by
  simp only [excess, Function.comp_apply, qCal, pstar, Fin.sum_univ_four,
    Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val]
  nlinarith [sq_nonneg (g (1/5) - 1/5), sq_nonneg (g (4/5) - 4/5)]

theorem toy_id_recal_cal_eq : excess (id ∘ qCal) = 1/100 := by
  simp [excess, qCal, pstar, Fin.sum_univ_four]
  norm_num

theorem toy_best_mono_orders :
    ∃ gA gM : ℚ → ℚ,
      StrictMono gA ∧ StrictMono gM ∧
      excess (gA ∘ qAff) = 0 ∧ excess (gM ∘ qMono) = 0 ∧
      (∀ g : ℚ → ℚ, excess (gA ∘ qAff) < excess (g ∘ qCal) ∧
                    excess (gM ∘ qMono) < excess (g ∘ qCal)) := by
  refine ⟨gAff, gMono, gAff_strictMono, gMono_strictMono,
    toy_mono_recal_aff_zero, toy_mono_recal_mono_zero, ?_⟩
  intro g
  have hcal := toy_any_recal_cal_ge g
  rw [toy_mono_recal_aff_zero, toy_mono_recal_mono_zero]
  constructor <;> linarith

/-! ## 4. `[0, ∞)` (`Ici 0`) domain bridge for the averaged finite-N regret bound (Prop. 4) -/

theorem integral_mul_exp_neg_sq_110 (b : ℝ) (hb : 0 < b) :
    ∫ x in Ioi (0 : ℝ), x * exp (-b * x ^ 2) = 1 / (2 * b) := by
  have h := integral_rpow_mul_exp_neg_mul_rpow (p := 2) (q := 1) (b := b) (by norm_num) (by norm_num) hb
  have hcongr : ∫ x in Ioi (0 : ℝ), x * exp (-b * x ^ 2) =
      ∫ x in Ioi (0 : ℝ), x ^ (1 : ℝ) * exp (-b * x ^ (2 : ℝ)) := by
    refine setIntegral_congr_fun measurableSet_Ioi (fun x _ => ?_)
    rw [Real.rpow_one, Real.rpow_two]
  rw [hcongr, h]
  have e1 : (-(1 + 1) / 2 : ℝ) = -1 := by norm_num
  have e2 : ((1 + 1) / 2 : ℝ) = 1 := by norm_num
  rw [e1, e2, Real.Gamma_one, Real.rpow_neg_one]
  field_simp

theorem integrableOn_mul_exp_neg_sq_110 (b : ℝ) (hb : 0 < b) :
    IntegrableOn (fun x : ℝ => x * exp (-b * x ^ 2)) (Ioi 0) := by
  have h := integrableOn_rpow_mul_exp_neg_mul_rpow (p := 2) (s := 1) (b := b) (by norm_num) (by norm_num) hb
  refine h.congr_fun (fun x _ => ?_) measurableSet_Ioi
  dsimp only
  rw [Real.rpow_one, Real.rpow_two]

theorem averaged_regret_Ici_le (N w f_max : ℝ) (f pw : ℝ → ℝ)
    (hN : 0 < N) (hw : 0 < w) (_hfmax : 0 ≤ f_max)
    (hf_nn : ∀ x ∈ Ici (0 : ℝ), 0 ≤ f x)
    (hf_le : ∀ x ∈ Ici (0 : ℝ), f x ≤ f_max)
    (hpw_le : ∀ x ∈ Ici (0 : ℝ), pw x ≤ exp (-(2 * N * x ^ 2 / w ^ 2)))
    (hint : IntegrableOn (fun x => f x * (x * pw x)) (Ici 0)) :
    ∫ x in Ici (0 : ℝ), f x * (x * pw x) ≤ f_max * w ^ 2 / (4 * N) := by
  rw [MeasureTheory.integral_Ici_eq_integral_Ioi]
  set b : ℝ := 2 * N / w ^ 2
  have hb : 0 < b := by positivity
  have hint_ioi : IntegrableOn (fun x => f x * (x * pw x)) (Ioi 0) :=
    hint.mono_set Ioi_subset_Ici_self
  have hint_rhs : IntegrableOn (fun x : ℝ => f_max * (x * exp (-b * x ^ 2))) (Ioi 0) :=
    (integrableOn_mul_exp_neg_sq_110 b hb).const_mul f_max
  have hmono : ∫ x in Ioi (0 : ℝ), f x * (x * pw x) ≤
      ∫ x in Ioi (0 : ℝ), f_max * (x * exp (-b * x ^ 2)) := by
    refine setIntegral_mono_on hint_ioi hint_rhs measurableSet_Ioi (fun x hx => ?_)
    have hx_pos : 0 < x := hx
    have hx_ici : x ∈ Ici (0 : ℝ) := hx_pos.le
    have hfx_nn : 0 ≤ f x := hf_nn x hx_ici
    have hfx_le : f x ≤ f_max := hf_le x hx_ici
    have hpw_x : pw x ≤ exp (-b * x ^ 2) := by
      have h1 := hpw_le x hx_ici
      have heq : -(2 * N * x ^ 2 / w ^ 2) = -b * x ^ 2 := by
        dsimp [b]; ring
      rwa [heq] at h1
    have hstep1 : f x * (x * pw x) ≤ f x * (x * exp (-b * x ^ 2)) :=
      mul_le_mul_of_nonneg_left (mul_le_mul_of_nonneg_left hpw_x hx_pos.le) hfx_nn
    have hstep2 : f x * (x * exp (-b * x ^ 2)) ≤ f_max * (x * exp (-b * x ^ 2)) :=
      mul_le_mul_of_nonneg_right hfx_le (by positivity)
    exact le_trans hstep1 hstep2
  have hcalc : ∫ x in Ioi (0 : ℝ), f_max * (x * exp (-b * x ^ 2)) = f_max * w ^ 2 / (4 * N) := by
    rw [integral_const_mul, integral_mul_exp_neg_sq_110 b hb]
    dsimp [b]
    field_simp
    ring
  linarith

/-- Concrete satisfiability witness for `averaged_regret_Ici_le` at `N = 16, w = 2, f_max = 2`. -/
theorem averaged_regret_Ici_witness :
    let f : ℝ → ℝ := fun _ => 2
    let pw : ℝ → ℝ := fun x => exp (-(2 * 16 * x ^ 2 / 2 ^ 2))
    ∫ x in Ici (0 : ℝ), f x * (x * pw x) ≤ 2 * 2 ^ 2 / (4 * 16) := by
  intro f pw
  have hint_ioi : IntegrableOn (fun x => f x * (x * pw x)) (Ioi 0) := by
    have h : IntegrableOn (fun x : ℝ => 2 * (x * exp (-8 * x ^ 2))) (Ioi 0) :=
      (integrableOn_mul_exp_neg_sq_110 8 (by norm_num)).const_mul 2
    refine IntegrableOn.congr_fun h (fun x _ => ?_) measurableSet_Ioi
    dsimp [f, pw]
    have heq : -(2 * 16 * x ^ 2 / (2 : ℝ) ^ 2) = -8 * x ^ 2 := by ring
    rw [heq]
  have hint_ici : IntegrableOn (fun x => f x * (x * pw x)) (Ici 0) :=
    (integrableOn_Ici_iff_integrableOn_Ioi).mpr hint_ioi
  exact averaged_regret_Ici_le 16 2 2 f pw (by norm_num) (by norm_num) (by norm_num)
    (fun _ _ => by norm_num) (fun _ _ => le_rfl) (fun _ _ => le_rfl) hint_ici

end

end TheoryClosure110
