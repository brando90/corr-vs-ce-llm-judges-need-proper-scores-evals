import CorrCovMse.Basic

/-!
# C1 (Brier, RPS strict propriety) and C5 (raw sample MSE, forecast MSE, indicators)
-/

open Finset BigOperators

namespace CorrCovMse

variable {ι : Type*} [Fintype ι]

/-! ## Brier score as squared error on one-hot indicators -/

section Brier
variable [DecidableEq ι]

/-- Brier score of forecast `q` when the observed category is `y`. -/
noncomputable def brier (q : ι → ℝ) (y : ι) : ℝ := ∑ k, (q k - if k = y then 1 else 0) ^ 2

/-- Expected Brier score of `q` under the true law `p`. -/
noncomputable def expBrier (q p : ι → ℝ) : ℝ := ∑ y, p y * brier q y

/-- C5(c): the expected Brier score is a sum over categories `k` of the squared-error risk of
the constant forecast `q k` for the indicator `1[Y = k]`; each indicator has mean `p k`. -/
theorem expBrier_as_indicator_sq (q p : ι → ℝ) :
    expBrier q p = ∑ k, ∑ y, p y * (q k - if k = y then 1 else 0) ^ 2 := by
  unfold expBrier brier
  simp only [Finset.mul_sum]
  exact Finset.sum_comm

theorem indicator_mean (p : ι → ℝ) (k : ι) :
    wmean p (fun y => if k = y then (1 : ℝ) else 0) = p k := by
  unfold wmean; simp

/-- Brier decomposition: `E S(q) = ∑ (q k - p k)^2 + ∑ Var(1[Y=k])`. -/
theorem expBrier_decomp (q p : ι → ℝ) (hp : ∑ y, p y = 1) :
    expBrier q p = ∑ k, (q k - p k) ^ 2
      + ∑ k, wvar p (fun y => if k = y then (1 : ℝ) else 0) := by
  rw [expBrier_as_indicator_sq, ← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl (fun k _ => ?_)
  rw [sq_decomp p (fun y => if k = y then (1 : ℝ) else 0) hp (q k), indicator_mean]

/-- Brier propriety gap: `E S(q) - E S(p) = ∑ (q k - p k)^2`. -/
theorem expBrier_gap (q p : ι → ℝ) (hp : ∑ y, p y = 1) :
    expBrier q p - expBrier p p = ∑ k, (q k - p k) ^ 2 := by
  rw [expBrier_decomp q p hp, expBrier_decomp p p hp]; simp

/-- C1/C5(c): the Brier score is strictly proper: `E S(q) ≥ E S(p)` with equality iff `q = p`. -/
theorem brier_strictly_proper (q p : ι → ℝ) (hp : ∑ y, p y = 1) :
    expBrier p p ≤ expBrier q p ∧ (expBrier q p = expBrier p p ↔ q = p) := by
  have g := expBrier_gap q p hp
  have hnn : 0 ≤ ∑ k, (q k - p k) ^ 2 := Finset.sum_nonneg (fun k _ => sq_nonneg _)
  refine ⟨by linarith, ⟨fun h => ?_, fun h => by rw [h]⟩⟩
  have h0 : ∑ k, (1 : ℝ) * (q k - p k) ^ 2 = 0 := by simp only [one_mul]; linarith
  exact eq_of_wsum_sq_eq_zero (fun _ => 1) q p (fun _ => one_pos) h0

end Brier

/-! ## Ranked probability score on `{0, …, K-1}` (CDF indicators) -/

/-- Cumulative mass `P(Y ≤ k) = ∑_{y < K} p y · 1[y ≤ k]`. -/
noncomputable def cdf (K : ℕ) (p : ℕ → ℝ) (k : ℕ) : ℝ :=
  ∑ y ∈ range K, p y * (if y ≤ k then 1 else 0)

/-- Unnormalized RPS with all `K` thresholds (the last term vanishes for normalized `q`). -/
noncomputable def rps (K : ℕ) (q : ℕ → ℝ) (y : ℕ) : ℝ :=
  ∑ k ∈ range K, (cdf K q k - if y ≤ k then 1 else 0) ^ 2

noncomputable def expRps (K : ℕ) (q p : ℕ → ℝ) : ℝ := ∑ y ∈ range K, p y * rps K q y

/-- Per-threshold decomposition (indicator `1[Y ≤ k]` has mean `P_k`). -/
theorem threshold_decomp (K : ℕ) (p : ℕ → ℝ) (hp : ∑ y ∈ range K, p y = 1) (c : ℝ) (k : ℕ) :
    ∑ y ∈ range K, p y * (c - if y ≤ k then 1 else 0) ^ 2
      = (c - cdf K p k) ^ 2 + (cdf K p k - cdf K p k ^ 2) := by
  have e : ∀ y, p y * (c - if y ≤ k then (1 : ℝ) else 0) ^ 2
      = c ^ 2 * p y - 2 * c * (p y * (if y ≤ k then 1 else 0)) + p y * (if y ≤ k then 1 else 0) := by
    intro y; split_ifs <;> ring
  rw [Finset.sum_congr rfl (fun y _ => e y), Finset.sum_add_distrib, Finset.sum_sub_distrib,
    ← Finset.mul_sum, ← Finset.mul_sum, hp]
  unfold cdf; ring

/-- RPS propriety gap: `E RPS(q) - E RPS(p) = ∑_k (Q_k - P_k)^2`. -/
theorem expRps_gap (K : ℕ) (q p : ℕ → ℝ) (hp : ∑ y ∈ range K, p y = 1) :
    expRps K q p - expRps K p p = ∑ k ∈ range K, (cdf K q k - cdf K p k) ^ 2 := by
  have h : ∀ r : ℕ → ℝ, expRps K r p
      = ∑ k ∈ range K, ((cdf K r k - cdf K p k) ^ 2 + (cdf K p k - cdf K p k ^ 2)) := by
    intro r
    unfold expRps rps
    simp only [Finset.mul_sum]
    rw [Finset.sum_comm]
    exact Finset.sum_congr rfl (fun k _ => threshold_decomp K p hp (cdf K r k) k)
  rw [h q, h p, ← Finset.sum_sub_distrib]
  exact Finset.sum_congr rfl (fun k _ => by ring)

theorem cdf_eq_range (K : ℕ) (p : ℕ → ℝ) (k : ℕ) (hk : k < K) :
    cdf K p k = ∑ y ∈ range (k + 1), p y := by
  unfold cdf
  simp only [mul_ite, mul_one, mul_zero]
  rw [← Finset.sum_filter]
  congr 1
  ext y; simp only [Finset.mem_filter, Finset.mem_range]; omega

/-- CDF values on `0..K-1` determine the pmf on `0..K-1`. -/
theorem pmf_eq_of_cdf_eq (K : ℕ) (q p : ℕ → ℝ) (h : ∀ k < K, cdf K q k = cdf K p k) :
    ∀ k < K, q k = p k := by
  have hs : ∀ k < K, ∑ y ∈ range (k + 1), q y = ∑ y ∈ range (k + 1), p y := by
    intro k hk; rw [← cdf_eq_range K q k hk, ← cdf_eq_range K p k hk]; exact h k hk
  intro k hk
  induction k with
  | zero => simpa using hs 0 hk
  | succ n _ =>
    have h1 := hs (n + 1) hk
    have h0 := hs n (by omega)
    rw [Finset.sum_range_succ (fun y => q y) (n + 1),
      Finset.sum_range_succ (fun y => p y) (n + 1)] at h1
    linarith

/-- C1/C5(c): RPS is strictly proper on `{0,…,K-1}`: `E RPS(q) ≥ E RPS(p)`, with equality
iff `q = p` on `{0,…,K-1}`. -/
theorem rps_strictly_proper (K : ℕ) (q p : ℕ → ℝ) (hp : ∑ y ∈ range K, p y = 1) :
    expRps K p p ≤ expRps K q p ∧
      (expRps K q p = expRps K p p ↔ ∀ k < K, q k = p k) := by
  have g := expRps_gap K q p hp
  have hnn : ∀ k ∈ range K, 0 ≤ (cdf K q k - cdf K p k) ^ 2 := fun k _ => sq_nonneg _
  refine ⟨by linarith [Finset.sum_nonneg hnn], ⟨fun h => ?_, fun h => ?_⟩⟩
  · have hz : ∑ k ∈ range K, (cdf K q k - cdf K p k) ^ 2 = 0 := by linarith
    apply pmf_eq_of_cdf_eq
    intro k hk
    have := (Finset.sum_eq_zero_iff_of_nonneg hnn).1 hz k (Finset.mem_range.2 hk)
    have := pow_eq_zero_iff (n := 2) (by norm_num) |>.1 this
    linarith
  · have hc : ∀ k, cdf K q k = cdf K p k := by
      intro k; unfold cdf
      exact Finset.sum_congr rfl (fun y hy => by rw [h y (Finset.mem_range.1 hy)])
    have : expRps K q p - expRps K p p = 0 := by rw [g]; simp [hc]
    linarith

/-! ## C5(a): raw squared difference between an independent judge sample and a human rating -/

/-- For independent `X ~ q`, `Y ~ p` on rating values `v`:
`E (X - Y)^2 = (E X - E Y)^2 + Var X + Var Y`. -/
theorem indep_sq_diff (q p v : ι → ℝ) (hq : ∑ i, q i = 1) (hp : ∑ j, p j = 1) :
    ∑ i, ∑ j, q i * p j * (v i - v j) ^ 2
      = (wmean q v - wmean p v) ^ 2 + wvar q v + wvar p v := by
  have inner : ∀ i, ∑ j, q i * p j * (v i - v j) ^ 2
      = q i * ((v i - wmean p v) ^ 2 + wvar p v) := by
    intro i
    rw [← sq_decomp p v hp (v i), Finset.mul_sum]
    exact Finset.sum_congr rfl (fun j _ => by ring)
  rw [Finset.sum_congr rfl (fun i _ => inner i)]
  have := sq_decomp q v hq (wmean p v)
  have e : ∀ i, q i * ((v i - wmean p v) ^ 2 + wvar p v)
      = q i * (wmean p v - v i) ^ 2 + wvar p v * q i := by intro i; ring
  rw [Finset.sum_congr rfl (fun i _ => e i), Finset.sum_add_distrib, ← Finset.mul_sum, hq, this]
  ring

/-- C5(a), perfect judge: if the judge samples from the human law (`q = p`), the raw squared
difference is `2 Var(Y)`, strictly positive under rater noise. -/
theorem perfect_judge_sq_diff (p v : ι → ℝ) (hp : ∑ j, p j = 1) :
    ∑ i, ∑ j, p i * p j * (v i - v j) ^ 2 = 2 * wvar p v := by
  rw [indep_sq_diff p p v hp hp]; ring

/-- C5(a): every judge has raw squared difference at least `Var(Y)`; a judge that puts all
mass on values equal to `E Y` attains exactly `Var(Y)` (half the perfect judge's value). -/
theorem judge_sq_diff_ge_var (q p v : ι → ℝ) (hq : ∑ i, q i = 1) (hp : ∑ j, p j = 1)
    (hq0 : ∀ i, 0 ≤ q i) :
    wvar p v ≤ ∑ i, ∑ j, q i * p j * (v i - v j) ^ 2 := by
  rw [indep_sq_diff q p v hq hp]
  have := wvar_nonneg q v hq0
  nlinarith [sq_nonneg (wmean q v - wmean p v)]

/-- Concrete instance of C5(a)/C5(b) on ratings `{0,1,2}`: the human law `p = (1/2, 0, 1/2)`
(mean 1, variance 1). The perfect judge (`q = p`) has raw squared difference `2`; the
degenerate judge `δ_1` has `1`. So minimizing raw sample MSE prefers the wrong,
zero-variance judge (raw sample MSE is not a proper criterion for the distribution). -/
noncomputable def pHuman : Fin 3 → ℝ := ![1 / 2, 0, 1 / 2]
noncomputable def pPoint : Fin 3 → ℝ := ![0, 1, 0]
def vals3 : Fin 3 → ℝ := ![0, 1, 2]

theorem instance_perfect_vs_point :
    (∑ i, ∑ j, pHuman i * pHuman j * (vals3 i - vals3 j) ^ 2) = 2 ∧
    (∑ i, ∑ j, pPoint i * pHuman j * (vals3 i - vals3 j) ^ 2) = 1 ∧
    wvar pHuman vals3 = 1 ∧ wmean pHuman vals3 = wmean pPoint vals3 ∧ pHuman ≠ pPoint := by
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · norm_num [pHuman, vals3, Fin.sum_univ_three]
  · norm_num [pPoint, pHuman, vals3, Fin.sum_univ_three]
  · norm_num [wvar, wmean, pHuman, vals3, Fin.sum_univ_three]
  · norm_num [wmean, pHuman, pPoint, vals3, Fin.sum_univ_three]
  · intro h; have := congrFun h 0; simp [pHuman, pPoint] at this

/-- C5(b): the squared-error minimizer depends on the law only through its mean. The two
different laws above have the same squared-error risk at every constant forecast up to
their (different) variances, and the same unique minimizer `c = 1`. -/
theorem forecast_mse_same_minimizer (c : ℝ) :
    (∑ i, pHuman i * (c - vals3 i) ^ 2) = (c - 1) ^ 2 + 1 ∧
    (∑ i, pPoint i * (c - vals3 i) ^ 2) = (c - 1) ^ 2 := by
  constructor
  · simp [pHuman, vals3, Fin.sum_univ_three]; ring
  · simp [pPoint, vals3, Fin.sum_univ_three]

end CorrCovMse
