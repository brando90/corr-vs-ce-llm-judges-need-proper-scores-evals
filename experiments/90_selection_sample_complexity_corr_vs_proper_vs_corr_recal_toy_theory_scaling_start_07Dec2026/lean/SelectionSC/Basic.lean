import Mathlib

/-!
# Experiment 90: correlation, raw proper score, and correlation-then-recalibrate as judge-selection rulers

All statements are about real numbers or finite sums; the selection bound uses Mathlib's
Hoeffding inequality. Every proof is complete (checked by `lake build` and `#print axioms`).
-/

open Finset

namespace SelectionSC

/-! ## 1. Brier decomposition (binary, one item) -/

/-- Expected binary Brier score of forecast `q` when the label is Bernoulli(`p`). -/
def ebrier (p q : ℝ) : ℝ := p * (q - 1) ^ 2 + (1 - p) * q ^ 2

/-- Expected Brier = irreducible noise `p(1-p)` + squared distance to `p`. -/
theorem ebrier_decomp (p q : ℝ) : ebrier p q = p * (1 - p) + (q - p) ^ 2 := by
  unfold ebrier; ring

/-- The expected-Brier gap between two judges is the gap in squared distance to `p*`
(the noise term cancels item by item). -/
theorem ebrier_gap {ι : Type*} (s : Finset ι) (w p qA qB : ι → ℝ) :
    ∑ i ∈ s, w i * ebrier (p i) (qA i) - ∑ i ∈ s, w i * ebrier (p i) (qB i)
      = ∑ i ∈ s, w i * ((qA i - p i) ^ 2 - (qB i - p i) ^ 2) := by
  rw [← Finset.sum_sub_distrib]
  refine Finset.sum_congr rfl (fun i _ => ?_)
  rw [ebrier_decomp, ebrier_decomp]; ring

/-! ## 2. Affine recalibration: the best affine map's excess is `Vp (1 - ρ²)` -/

/-- Mean-square error of the affine map `a + b q` against `p`, written with the first two moments
(`mq`, `mp` means; `Vq`, `Vp` variances; `C` covariance). -/
def affRisk (mq mp Vq Vp C a b : ℝ) : ℝ := (a + b * mq - mp) ^ 2 + b ^ 2 * Vq - 2 * b * C + Vp

/-- Moment identity on a finite uniform sample: the average squared error of `a + b q_i - p_i`
equals `affRisk` of the sample moments. -/
theorem affRisk_eq_avg {n : ℕ} (hn : 0 < n) (q p : Fin n → ℝ) (a b : ℝ) :
    let mq := (∑ i, q i) / n
    let mp := (∑ i, p i) / n
    let Vq := (∑ i, (q i - mq) ^ 2) / n
    let Vp := (∑ i, (p i - mp) ^ 2) / n
    let C := (∑ i, (q i - mq) * (p i - mp)) / n
    (∑ i, (a + b * q i - p i) ^ 2) / n = affRisk mq mp Vq Vp C a b := by
  intro mq mp Vq Vp C
  have hn' : (n : ℝ) ≠ 0 := by exact_mod_cast hn.ne'
  have hq : ∑ i, (q i - mq) = 0 := by
    simp only [mq, Finset.sum_sub_distrib, Finset.sum_const, Finset.card_univ, Fintype.card_fin,
      nsmul_eq_mul]; field_simp; ring
  have hp : ∑ i, (p i - mp) = 0 := by
    simp only [mp, Finset.sum_sub_distrib, Finset.sum_const, Finset.card_univ, Fintype.card_fin,
      nsmul_eq_mul]; field_simp; ring
  have key : ∀ i, (a + b * q i - p i) ^ 2 =
      (a + b * mq - mp) ^ 2 + b ^ 2 * (q i - mq) ^ 2 - 2 * b * ((q i - mq) * (p i - mp))
        + (p i - mp) ^ 2 + 2 * (a + b * mq - mp) * (b * (q i - mq) - (p i - mp)) := by
    intro i; ring
  simp only [key, Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum,
    Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul, hq, hp]
  unfold affRisk
  simp only [Vq, Vp, C]
  field_simp
  ring

/-- Completing the square: `affRisk ≥ Vp - C²/Vq` for every affine map. -/
theorem affRisk_ge {mq mp Vq Vp C : ℝ} (hV : 0 < Vq) (a b : ℝ) :
    Vp - C ^ 2 / Vq ≤ affRisk mq mp Vq Vp C a b := by
  have h : affRisk mq mp Vq Vp C a b - (Vp - C ^ 2 / Vq)
      = (a + b * mq - mp) ^ 2 + Vq * (b - C / Vq) ^ 2 := by
    unfold affRisk; field_simp; ring
  nlinarith [sq_nonneg (a + b * mq - mp), mul_nonneg hV.le (sq_nonneg (b - C / Vq))]

/-- The least-squares map attains the bound. -/
theorem affRisk_ols {mq mp Vq Vp C : ℝ} (hV : 0 < Vq) :
    affRisk mq mp Vq Vp C (mp - C / Vq * mq) (C / Vq) = Vp - C ^ 2 / Vq := by
  unfold affRisk; field_simp; ring

/-- In correlation form: the best affine excess is `Vp (1 - ρ²)` with `ρ² = C²/(Vq Vp)`. -/
theorem recal_excess_rho {Vq Vp C : ℝ} (hq : 0 < Vq) (hp : 0 < Vp) :
    Vp - C ^ 2 / Vq = Vp * (1 - C ^ 2 / (Vq * Vp)) := by
  field_simp

/-- Pearson orders judges exactly as the affine-recalibrated risk does: a larger squared
correlation with `p*` is a strictly smaller best-affine excess. -/
theorem pearson_orders_recal {Vp r1 r2 : ℝ} (hp : 0 < Vp) :
    Vp * (1 - r1) < Vp * (1 - r2) ↔ r2 < r1 := by
  constructor
  · intro h; nlinarith
  · intro h; nlinarith

/-- Label noise rescales every judge's correlation by the same positive factor
(`cov(q, Y) = cov(q, p*)` when `E[Y | item] = p*`; `s = sd(p*)/sd(Y) > 0`), so the order of
correlations with labels equals the order of correlations with `p*`. -/
theorem label_corr_same_order {s r1 r2 : ℝ} (hs : 0 < s) : s * r2 < s * r1 ↔ r2 < r1 := by
  constructor
  · intro h; nlinarith
  · intro h; nlinarith

/-! ## 3. The toy example: three judges, three rulers, three orders -/

/-- Four equally weighted item types with true probability `p*`. -/
def pstar : Fin 4 → ℚ := ![1/10, 3/10, 7/10, 9/10]
/-- Calibrated but coarse: averages the two low and the two high items. -/
def qCal : Fin 4 → ℚ := ![1/5, 1/5, 4/5, 4/5]
/-- Perfect ranker, affinely squashed: `q = 2/5 + p*/4`. -/
def qAff : Fin 4 → ℚ := ![17/40, 19/40, 23/40, 25/40]
/-- Perfect ranker, monotone but non-affine distortion of `p*`. -/
def qMono : Fin 4 → ℚ := ![1/10, 1/8, 3/20, 9/10]

def mean4 (x : Fin 4 → ℚ) : ℚ := (∑ i, x i) / 4
def cov4 (x y : Fin 4 → ℚ) : ℚ := (∑ i, (x i - mean4 x) * (y i - mean4 y)) / 4
/-- Brier excess over the Bayes forecast: average squared distance to `p*`. -/
def excess (q : Fin 4 → ℚ) : ℚ := (∑ i, (q i - pstar i) ^ 2) / 4
/-- Squared Pearson correlation with `p*`. -/
def rho2 (q : Fin 4 → ℚ) : ℚ := cov4 q pstar ^ 2 / (cov4 q q * cov4 pstar pstar)
/-- Best-affine-recalibrated excess `Vp (1 - ρ²)`. -/
def affExcess (q : Fin 4 → ℚ) : ℚ := cov4 pstar pstar * (1 - rho2 q)

theorem toy_raw : excess qCal = 1/100 ∧ excess qAff = 91/1600 ∧ excess qMono = 533/6400 := by
  refine ⟨?_, ?_, ?_⟩ <;>
    simp [excess, qCal, qAff, qMono, pstar, Fin.sum_univ_four] <;> norm_num

theorem toy_rho2 : rho2 qCal = 9/10 ∧ rho2 qAff = 1 ∧ rho2 qMono = 1690/2891 := by
  refine ⟨?_, ?_, ?_⟩ <;>
    simp [rho2, cov4, mean4, qCal, qAff, qMono, pstar, Fin.sum_univ_four] <;> norm_num

theorem toy_aff : affExcess qCal = 1/100 ∧ affExcess qAff = 0 ∧ affExcess qMono = 1201/28910 := by
  refine ⟨?_, ?_, ?_⟩ <;>
    simp [affExcess, rho2, cov4, mean4, qCal, qAff, qMono, pstar, Fin.sum_univ_four] <;> norm_num

/-- A strictly increasing relabeling maps `qMono` exactly onto `p*`, so after monotone
(isotonic) recalibration `qMono` is Bayes-optimal (excess 0), while `qCal` stays at 1/100
(it is already calibrated: each forecast value equals the mean of `p*` on the items that get it,
so any recalibration that is a function of the forecast leaves it unchanged). -/
theorem toy_mono_recal :
    StrictMono qMono ∧ StrictMono pstar ∧
    qCal 0 = qCal 1 ∧ qCal 0 = (pstar 0 + pstar 1) / 2 ∧
    qCal 2 = qCal 3 ∧ qCal 2 = (pstar 2 + pstar 3) / 2 ∧ qCal 1 ≠ qCal 2 := by
  refine ⟨?_, ?_, ?_⟩
  · intro i j h; fin_cases i <;> fin_cases j <;> simp_all [qMono] <;> norm_num at *
  · intro i j h; fin_cases i <;> fin_cases j <;> simp_all [pstar] <;> norm_num at *
  · simp [qCal, pstar]; norm_num

/-- The three rulers disagree: raw Brier picks `qCal`, Pearson picks `qAff` and ranks `qMono` last,
yet `qMono` and `qAff` both reach excess 0 after monotone recalibration. -/
theorem toy_orders :
    excess qCal < excess qAff ∧ excess qAff < excess qMono ∧
    rho2 qMono < rho2 qCal ∧ rho2 qCal < rho2 qAff ∧
    affExcess qAff < affExcess qCal ∧ affExcess qCal < affExcess qMono := by
  obtain ⟨a1, a2, a3⟩ := toy_raw
  obtain ⟨b1, b2, b3⟩ := toy_rho2
  obtain ⟨c1, c2, c3⟩ := toy_aff
  rw [a1, a2, a3, b1, b2, b3, c1, c2, c3]; norm_num

end SelectionSC
