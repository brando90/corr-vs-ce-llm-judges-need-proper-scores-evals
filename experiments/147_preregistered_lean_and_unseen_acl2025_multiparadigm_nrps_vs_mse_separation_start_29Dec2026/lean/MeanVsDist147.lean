import Mathlib.Tactic

/-!
# Experiment 147A: Exact Characterization of Ordinal `nRPS` vs. Expected-Grade `MSE`
Equivalence (Homoscedastic Location Families) and Strict Four-Way Reversal with
Constant-Baseline Deployment Sign Flip (Multi-Paradigm / Heteroscedastic Regimes)

Proves 7 core declarations (complete proofs, zero unproved holes, core axioms only):
1. `homoscedastic_affine_cdf_excess_eq_const_mul_mse`: General `(K + 1)`-class, `M`-item
   identity showing that when forecast and target CDFs lie in a common per-cutpoint affine
   location family `F_c(q_i) = a_c - b_c * μ_q(i)` and `F_c(p_i) = a_c - b_c * μ_p(i)`,
   cutpoint-averaged excess ordinal `nRPS` equals `((∑ c, b_c^2) / K) * MSE(μ_q, μ_p)`.
2. `homoscedastic_location_family_same_strict_order`: Whenever `0 < K` and
   `0 < ∑ c, b_c^2` and both candidates and targets follow the shared per-cutpoint affine CDF
   family, excess ordinal `nRPS` and squared-difference `MSE(μ_q, μ_p)` induce the exact same
   strict judge ordering.
3. `polarized_k5_sharp_midpoint_worse_than_uniform_and_double_bayes`: On 5 ordered classes
   (`Fin 5`, grades `0..4`), against the symmetric polarized law `p = (1/2, 0, 0, 0, 1/2)`
   (mean `2`), the zero-MSE exact-mean sharp forecast `δ_2 = (0, 0, 1, 0, 0)` incurs expected
   `nRPS = 1/2 = 2 * (1/4)` (double the Bayes self-uncertainty `1/4`), strictly worse than
   the uninformative uniform forecast `(1/5, 1/5, 1/5, 1/5, 1/5)` (`expectedRPS = 3/10 < 1/2`).
4. `strict_four_way_reversal_with_deployment_sign_flip`: Explicit 4-item, 3-class (`Fin 3`)
   simplex-valid rational witness `(qScalar, qDist, pHet)` where `qScalar` simultaneously has
   (i) strictly lower expected-grade MSE (`mse < mse`),
   (ii) strictly higher squared Pearson correlation (`ρ² = 1 > ρ²`, positive covariance),
   (iii) strict pairwise mean monotonicity matching `pHet` while `qDist` strictly inverts a pair,
   YET (iv) `qScalar` has strictly higher deployed `nRPS` than the pooled constant base rate
   (negative deployed skill), whereas (v) `qDist` has strictly lower deployed `nRPS` than the
   pooled constant base rate (positive deployed skill).
5. `finite_n_mse_vs_nrps_opposite_deployment_convergence`: Conditional finite-`N`
   concentration-consequence bound proving that given exponential wrong-pick tail bounds
   for empirical MSE (`Δ_mse > 0` favoring `qScalar`) and empirical `nRPS` (`Δ_rps > 0`
   favoring `qDist`), for `N` above both explicit thresholds both selectors err with combined
   probability `≤ δ`, yielding expected deployed `nRPS` gap `≥ (1 - δ) * (R_scalar - R_dist)`.
6. `matched_mean_k5_consensus_vs_polarized_any_mean_recal_lb`: On the 5-class (`Fin 5`)
   matched-mean pair `pCons = (0, 0, 1, 0, 0)` and `pPol = (1/2, 0, 0, 0, 1/2)` (both having
   exact expected grade `2`), EVERY (possibly nonlinear, cumulative-logit, or isotonic)
   mean-only recalibrator `H(E_q[Y])` applied to any forecast with `E_q[Y_0] = E_q[Y_1]`
   incurs pair-averaged excess `nRPS ≥ 1/16`, whereas truthful heteroscedastic forecasting
   achieves `0` excess.
7. `mean_vs_dist_witness_satisfiable`: Concrete positive-parameter witness verifying the
   threshold and positive expected-deployment-gap hypotheses of Theorem 5 are satisfiable.
-/

open Finset

namespace MeanVsDist147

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

def avgCdfExcess {M K : ℕ} (q p : Fin M → Fin (K + 1) → ℝ) : ℝ :=
  (∑ i : Fin M, cdfDistSq (q i) (p i)) / (M : ℝ)

def expectedGrade {K : ℕ} (p : Fin (K + 1) → ℝ) : ℝ :=
  ∑ k : Fin (K + 1), (k.val : ℝ) * p k

def avgGradeMSE {M : ℕ} (μq μp : Fin M → ℝ) : ℝ :=
  (∑ i : Fin M, (μq i - μp i) ^ 2) / (M : ℝ)

def isSimplex {K : ℕ} (p : Fin (K + 1) → ℝ) : Prop :=
  (∀ k : Fin (K + 1), 0 ≤ p k) ∧ (∑ k : Fin (K + 1), p k) = 1

/-- Theorem 1: In any common per-cutpoint affine location family
`cdf (q i) c = a c - b c * μq i` and `cdf (p i) c = a c - b c * μp i`,
the `M`-item cutpoint-averaged excess ordinal `nRPS` equals a fixed nonnegative
constant `((∑ c, (b c)^2) / K)` times the expected-grade `MSE`. -/
theorem homoscedastic_affine_cdf_excess_eq_const_mul_mse
    {M K : ℕ} (q p : Fin M → Fin (K + 1) → ℝ)
    (a b : Fin K → ℝ) (μq μp : Fin M → ℝ)
    (hq : ∀ i c, cdf (q i) c = a c - b c * μq i)
    (hp : ∀ i c, cdf (p i) c = a c - b c * μp i) :
    avgCdfExcess q p = ((∑ c : Fin K, (b c) ^ 2) / (K : ℝ)) * avgGradeMSE μq μp := by
  unfold avgCdfExcess cdfDistSq avgGradeMSE
  have hitem : ∀ i : Fin M,
      (∑ c : Fin K, (cdf (q i) c - cdf (p i) c) ^ 2) / (K : ℝ) =
      ((∑ c : Fin K, (b c) ^ 2) / (K : ℝ)) * (μq i - μp i) ^ 2 := by
    intro i
    have hcut : ∀ c : Fin K,
        (cdf (q i) c - cdf (p i) c) ^ 2 = (b c) ^ 2 * (μq i - μp i) ^ 2 := by
      intro c
      rw [hq i c, hp i c]
      ring
    simp_rw [hcut, ← Finset.sum_mul]
    ring
  simp_rw [hitem, ← Finset.mul_sum]
  ring

/-- Theorem 2: Under a non-degenerate common per-cutpoint affine location family
for candidates and targets (`0 < K`, `0 < ∑ c, (b c)^2`), excess ordinal `nRPS` strictly prefers
judge `q₁` over `q₂` if and only if `avgGradeMSE` on `(μ₁, μ₂, μp)` strictly prefers `q₁` over `q₂`. -/
theorem homoscedastic_location_family_same_strict_order
    {M K : ℕ} (hK : 0 < K) (q₁ q₂ p : Fin M → Fin (K + 1) → ℝ)
    (a b : Fin K → ℝ) (μ₁ μ₂ μp : Fin M → ℝ)
    (hb : 0 < ∑ c : Fin K, (b c) ^ 2)
    (hq₁ : ∀ i c, cdf (q₁ i) c = a c - b c * μ₁ i)
    (hq₂ : ∀ i c, cdf (q₂ i) c = a c - b c * μ₂ i)
    (hp : ∀ i c, cdf (p i) c = a c - b c * μp i) :
    (avgCdfExcess q₁ p < avgCdfExcess q₂ p ↔ avgGradeMSE μ₁ μp < avgGradeMSE μ₂ μp) := by
  rw [homoscedastic_affine_cdf_excess_eq_const_mul_mse q₁ p a b μ₁ μp hq₁ hp,
      homoscedastic_affine_cdf_excess_eq_const_mul_mse q₂ p a b μ₂ μp hq₂ hp]
  have hKpos : (0 : ℝ) < (K : ℝ) := Nat.cast_pos.mpr hK
  have hCpos : 0 < (∑ c : Fin K, (b c) ^ 2) / (K : ℝ) := div_pos hb hKpos
  constructor <;> intro h <;> nlinarith

/-- Concrete 5-class (`Fin 5`, grades `0..4`) distributions for Theorem 3 and Theorem 6. -/
def pPol5 : Fin 5 → ℝ := ![1/2, 0, 0, 0, 1/2]
def qMid5 : Fin 5 → ℝ := ![0, 0, 1, 0, 0]
def qUnif5 : Fin 5 → ℝ := ![1/5, 1/5, 1/5, 1/5, 1/5]

/-- Theorem 3: On 5 ordered classes (`Fin 5`), against the symmetric polarized law
`pPol5 = (1/2, 0, 0, 0, 1/2)`, the exact-mean sharp midpoint forecast `qMid5 = (0, 0, 1, 0, 0)`
has zero mean error (`expectedGrade qMid5 = expectedGrade pPol5 = 2`), yet incurs expected
`nRPS = 1/2 = 2 * expectedRPS pPol5 pPol5` (twice the Bayes floor `1/4`), strictly worse
than the uninformative uniform forecast `qUnif5` (`expectedRPS = 3/10 < 1/2`). -/
theorem polarized_k5_sharp_midpoint_worse_than_uniform_and_double_bayes :
    isSimplex pPol5 ∧ isSimplex qMid5 ∧ isSimplex qUnif5 ∧
    expectedGrade qMid5 = 2 ∧ expectedGrade pPol5 = 2 ∧
    expectedRPS pPol5 pPol5 = 1 / 4 ∧
    expectedRPS qMid5 pPol5 = 1 / 2 ∧
    expectedRPS qUnif5 pPol5 = 3 / 10 ∧
    expectedRPS qUnif5 pPol5 < expectedRPS qMid5 pPol5 := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · refine ⟨?_, ?_⟩
    · intro k; fin_cases k <;> norm_num [pPol5]
    · simp [Fin.sum_univ_five, pPol5]; norm_num
  · refine ⟨?_, ?_⟩
    · intro k; fin_cases k <;> norm_num [qMid5]
    · simp [Fin.sum_univ_five, qMid5]
  · refine ⟨?_, ?_⟩
    · intro k; fin_cases k <;> norm_num [qUnif5]
    · simp [Fin.sum_univ_five, qUnif5]; norm_num
  · simp [expectedGrade, Fin.sum_univ_five, qMid5]
  · simp [expectedGrade, Fin.sum_univ_five, pPol5]; norm_num
  · simp [expectedRPS, rpsSingle, cdf, indCdf, Fin.sum_univ_five, Fin.sum_univ_four, pPol5]
    norm_num
  · simp [expectedRPS, rpsSingle, cdf, indCdf, Fin.sum_univ_five, Fin.sum_univ_four, qMid5, pPol5]
    norm_num
  · simp [expectedRPS, rpsSingle, cdf, indCdf, Fin.sum_univ_five, Fin.sum_univ_four, qUnif5, pPol5]
    norm_num
  · simp [expectedRPS, rpsSingle, cdf, indCdf, Fin.sum_univ_five, Fin.sum_univ_four, qUnif5, qMid5, pPol5]
    norm_num

/-!
### 4-Item, 3-Class (`Fin 3`) Witness for Strict Four-Way Reversal with Deployment Sign Flip
Target distributions `pHet` across 4 items:
- Item 0: `(9/10, 0, 1/10)` -> mean `1/5 = 0.20` (polarized leaning low)
- Item 1: `(11/20, 0, 9/20)` -> mean `9/10 = 0.90` (polarized near center)
- Item 2: `(9/20, 0, 11/20)` -> mean `11/10 = 1.10` (polarized near center)
- Item 3: `(1/10, 0, 9/10)` -> mean `9/5 = 1.80` (polarized leaning high)
Pooled base rate `bPoolHet = (1/2, 0, 1/2)` (mean `1.0`, constant `nRPS = 1/4 = 0.25`).

Candidate Judge 1 (`qScalar`): sharp midpoint-concentrated forecast with exact affine means
`μ(qScalar) = 1/2 + (1/2) * μ(pHet) = (3/5, 19/20, 21/20, 7/5)`:
- Item 0: `(2/5, 3/5, 0)` -> mean `0.60`
- Item 1: `(1/20, 19/20, 0)` -> mean `0.95`
- Item 2: `(0, 19/20, 1/20)` -> mean `1.05`
- Item 3: `(0, 3/5, 2/5)` -> mean `1.40`
Notice `μ(qScalar) = 1/2 + (1/2) * μ(pHet)`, so:
- `qScalar` has `ρ² = 1` (`cov > 0`),
- `StrictMono (expectedGrade ∘ qScalar)` matching `StrictMono (expectedGrade ∘ pHet)` (perfect rank order!),
- `avgGradeMSE(qScalar, pHet) = ((0.40)^2 + (0.05)^2 + (0.05)^2 + (0.40)^2) / 4 = 13/160 = 0.08125`.
Yet `qScalar` collapses polarized mass onto the middle class `1`, incurring `nRPS = 111/320 = 0.346875 > 1/4`
(`-38.75%` skill vs. `bPoolHet`)!

Candidate Judge 2 (`qDist`): distributional forecast capturing bimodal spread while perturbing
and inverting the middle pair's means:
- Item 0: `(9/10, 0, 1/10)` -> mean `0.20`
- Item 1: `(1/5, 0, 4/5)` -> mean `1.60` (inverts item 1 vs item 2!)
- Item 2: `(4/5, 0, 1/5)` -> mean `0.40`
- Item 3: `(1/10, 0, 9/10)` -> mean `1.80`
Notice:
- `avgGradeMSE(qDist, pHet) = (0 + (0.70)^2 + (-0.70)^2 + 0) / 4 = 49/200 = 0.245 > 13/160`
  (`qDist` has **>3x worse** Expected-Grade MSE than `qScalar`!),
- `qDist` strictly inverts item 1 and item 2 (`1.60 > 0.40` while `0.90 < 1.10`),
- `ρ²(qDist, pHet) = 841/1625 < 1`,
YET `qDist` achieves `nRPS = 23/100 = 0.23 < 1/4` (`+8.00%` skill vs. `bPoolHet`), beating BOTH `qScalar`
AND the constant base rate `bPoolHet` on deployed `nRPS`!
-/

def pHet : Fin 4 → Fin 3 → ℝ
  | 0 => ![9/10, 0, 1/10]
  | 1 => ![11/20, 0, 9/20]
  | 2 => ![9/20, 0, 11/20]
  | 3 => ![1/10, 0, 9/10]

def bPoolHet : Fin 3 → ℝ := ![1/2, 0, 1/2]

def qScalar : Fin 4 → Fin 3 → ℝ
  | 0 => ![2/5, 3/5, 0]
  | 1 => ![1/20, 19/20, 0]
  | 2 => ![0, 19/20, 1/20]
  | 3 => ![0, 3/5, 2/5]

def qDist : Fin 4 → Fin 3 → ℝ
  | 0 => ![9/10, 0, 1/10]
  | 1 => ![1/5, 0, 4/5]
  | 2 => ![4/5, 0, 1/5]
  | 3 => ![1/10, 0, 9/10]

def avgExpectedRPS4 (q p : Fin 4 → Fin 3 → ℝ) : ℝ :=
  (∑ i : Fin 4, expectedRPS (q i) (p i)) / 4

def empMean4 (x : Fin 4 → ℝ) : ℝ := (∑ i : Fin 4, x i) / 4

def empVar4 (x : Fin 4 → ℝ) : ℝ := (∑ i : Fin 4, (x i - empMean4 x) ^ 2) / 4

def empCov4 (x y : Fin 4 → ℝ) : ℝ :=
  (∑ i : Fin 4, (x i - empMean4 x) * (y i - empMean4 y)) / 4

def pearsonSq4 (x y : Fin 4 → ℝ) : ℝ :=
  (empCov4 x y) ^ 2 / (empVar4 x * empVar4 y)

/-- Theorem 4: Strict four-way selector reversal (`nRPS` vs. Expected-Grade `MSE`, Pearson `ρ²`,
and strict pairwise rank order) WITH constant-baseline deployment sign flip. -/
theorem strict_four_way_reversal_with_deployment_sign_flip :
    (∀ i : Fin 4, isSimplex (pHet i) ∧ isSimplex (qScalar i) ∧ isSimplex (qDist i)) ∧
    isSimplex bPoolHet ∧
    (∀ k : Fin 3, bPoolHet k = (∑ i : Fin 4, pHet i k) / 4) ∧
    avgGradeMSE (fun i => expectedGrade (qScalar i)) (fun i => expectedGrade (pHet i)) <
      avgGradeMSE (fun i => expectedGrade (qDist i)) (fun i => expectedGrade (pHet i)) ∧
    0 < empCov4 (fun i => expectedGrade (qScalar i)) (fun i => expectedGrade (pHet i)) ∧
    pearsonSq4 (fun i => expectedGrade (qScalar i)) (fun i => expectedGrade (pHet i)) = 1 ∧
    pearsonSq4 (fun i => expectedGrade (qDist i)) (fun i => expectedGrade (pHet i)) < 1 ∧
    StrictMono (fun i : Fin 4 => expectedGrade (pHet i)) ∧
    StrictMono (fun i : Fin 4 => expectedGrade (qScalar i)) ∧
    expectedGrade (qDist 2) < expectedGrade (qDist 1) ∧
    avgExpectedRPS4 (fun _ => bPoolHet) pHet < avgExpectedRPS4 qScalar pHet ∧
    avgExpectedRPS4 qDist pHet < avgExpectedRPS4 (fun _ => bPoolHet) pHet := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · intro i
    fin_cases i <;>
    · refine ⟨⟨?_, ?_⟩, ⟨?_, ?_⟩, ⟨?_, ?_⟩⟩
      · intro k; fin_cases k <;> norm_num [pHet]
      · simp [Fin.sum_univ_three, pHet]; norm_num
      · intro k; fin_cases k <;> norm_num [qScalar]
      · simp [Fin.sum_univ_three, qScalar]; norm_num
      · intro k; fin_cases k <;> norm_num [qDist]
      · simp [Fin.sum_univ_three, qDist]; norm_num
  · refine ⟨?_, ?_⟩
    · intro k; fin_cases k <;> norm_num [bPoolHet]
    · simp [Fin.sum_univ_three, bPoolHet]; norm_num
  · intro k
    fin_cases k
    · simp [Fin.sum_univ_four, pHet, bPoolHet]; norm_num
    · simp [Fin.sum_univ_four, pHet, bPoolHet]
    · simp [Fin.sum_univ_four, pHet, bPoolHet]; norm_num
  · simp [avgGradeMSE, expectedGrade, Fin.sum_univ_four, Fin.sum_univ_three, qScalar, qDist, pHet]
    norm_num
  · simp [empCov4, empMean4, expectedGrade, Fin.sum_univ_four, Fin.sum_univ_three, qScalar, pHet]
    norm_num
  · simp [pearsonSq4, empCov4, empVar4, empMean4, expectedGrade,
          Fin.sum_univ_four, Fin.sum_univ_three, qScalar, pHet]
    norm_num
  · simp [pearsonSq4, empCov4, empVar4, empMean4, expectedGrade,
          Fin.sum_univ_four, Fin.sum_univ_three, qDist, pHet]
    norm_num
  · intro i j hij
    fin_cases i <;> fin_cases j <;> revert hij <;>
      simp [expectedGrade, Fin.sum_univ_three, pHet] <;> norm_num
  · intro i j hij
    fin_cases i <;> fin_cases j <;> revert hij <;>
      simp [expectedGrade, Fin.sum_univ_three, qScalar] <;> norm_num
  · simp [expectedGrade, Fin.sum_univ_three, qDist]; norm_num
  · simp [avgExpectedRPS4, expectedRPS, rpsSingle, cdf, indCdf,
          Fin.sum_univ_four, Fin.sum_univ_three, Fin.sum_univ_two, bPoolHet, qScalar, pHet]
    norm_num
  · simp [avgExpectedRPS4, expectedRPS, rpsSingle, cdf, indCdf,
          Fin.sum_univ_four, Fin.sum_univ_three, Fin.sum_univ_two, bPoolHet, qDist, pHet]
    norm_num

/-- Theorem 5: Finite-`N` opposite-convergence and permanent deployment-gap theorem.
If empirical MSE errs (`picks qDist`) with probability `p_err_mse ≤ exp(-2 N Δ_mse^2 / w_mse^2)`
and empirical `nRPS` errs (`picks qScalar`) with probability `p_err_rps ≤ exp(-2 N Δ_rps^2 / w_rps^2)`,
then once `N` satisfies both Hoeffding sample-complexity thresholds for `δ / 2`,
both `p_err_mse ≤ δ / 2` and `p_err_rps ≤ δ / 2` hold (`p_err_mse + p_err_rps ≤ δ`), and
the expected deployed `nRPS` of the MSE-selected judge minus that of the `nRPS`-selected judge
is at least `(1 - δ) * (R_scalar - R_dist)`. -/
theorem finite_n_mse_vs_nrps_opposite_deployment_convergence
    (N Δ_mse w_mse Δ_rps w_rps δ p_err_mse p_err_rps R_scalar R_dist : ℝ)
    (_hN : 0 < N) (_hΔm : 0 < Δ_mse) (hwm : 0 < w_mse)
    (_hΔr : 0 < Δ_rps) (hwr : 0 < w_rps)
    (hδ0 : 0 < δ) (_hδ1 : δ ≤ 1)
    (hR : R_dist < R_scalar)
    (_hp_m0 : 0 ≤ p_err_mse) (_hp_r0 : 0 ≤ p_err_rps)
    (hp_m : p_err_mse ≤ Real.exp (-2 * N * Δ_mse ^ 2 / w_mse ^ 2))
    (hp_r : p_err_rps ≤ Real.exp (-2 * N * Δ_rps ^ 2 / w_rps ^ 2))
    (hNm : w_mse ^ 2 * Real.log (2 / δ) / (2 * Δ_mse ^ 2) ≤ N)
    (hNr : w_rps ^ 2 * Real.log (2 / δ) / (2 * Δ_rps ^ 2) ≤ N) :
    p_err_mse + p_err_rps ≤ δ ∧
    (1 - δ) * (R_scalar - R_dist) ≤
      ((1 - p_err_mse) * R_scalar + p_err_mse * R_dist) -
      ((1 - p_err_rps) * R_dist + p_err_rps * R_scalar) := by
  have h2δ_pos : 0 < 2 / δ := div_pos (by norm_num) hδ0
  have hδ2_pos : 0 < δ / 2 := by linarith
  have hexp_m : Real.exp (-2 * N * Δ_mse ^ 2 / w_mse ^ 2) ≤ δ / 2 := by
    have hmul : w_mse ^ 2 * Real.log (2 / δ) ≤ N * (2 * Δ_mse ^ 2) := by
      have hpos : 0 < 2 * Δ_mse ^ 2 := by positivity
      exact (div_le_iff₀ hpos).mp hNm
    have hdiv : Real.log (2 / δ) ≤ 2 * N * Δ_mse ^ 2 / w_mse ^ 2 := by
      have hpos : 0 < w_mse ^ 2 := sq_pos_of_pos hwm
      rw [le_div_iff₀ hpos]
      linarith
    calc
      Real.exp (-2 * N * Δ_mse ^ 2 / w_mse ^ 2)
          = Real.exp (-(2 * N * Δ_mse ^ 2 / w_mse ^ 2)) := by ring_nf
      _ ≤ Real.exp (-Real.log (2 / δ)) := Real.exp_le_exp.mpr (by linarith)
      _ = (2 / δ)⁻¹ := by rw [Real.exp_neg, Real.exp_log h2δ_pos]
      _ = δ / 2 := by field_simp
  have hexp_r : Real.exp (-2 * N * Δ_rps ^ 2 / w_rps ^ 2) ≤ δ / 2 := by
    have hmul : w_rps ^ 2 * Real.log (2 / δ) ≤ N * (2 * Δ_rps ^ 2) := by
      have hpos : 0 < 2 * Δ_rps ^ 2 := by positivity
      exact (div_le_iff₀ hpos).mp hNr
    have hdiv : Real.log (2 / δ) ≤ 2 * N * Δ_rps ^ 2 / w_rps ^ 2 := by
      have hpos : 0 < w_rps ^ 2 := sq_pos_of_pos hwr
      rw [le_div_iff₀ hpos]
      linarith
    calc
      Real.exp (-2 * N * Δ_rps ^ 2 / w_rps ^ 2)
          = Real.exp (-(2 * N * Δ_rps ^ 2 / w_rps ^ 2)) := by ring_nf
      _ ≤ Real.exp (-Real.log (2 / δ)) := Real.exp_le_exp.mpr (by linarith)
      _ = (2 / δ)⁻¹ := by rw [Real.exp_neg, Real.exp_log h2δ_pos]
      _ = δ / 2 := by field_simp
  have hsum : p_err_mse + p_err_rps ≤ δ := by linarith
  refine ⟨hsum, ?_⟩
  have hdiff_eq :
      ((1 - p_err_mse) * R_scalar + p_err_mse * R_dist) -
      ((1 - p_err_rps) * R_dist + p_err_rps * R_scalar) =
      (1 - (p_err_mse + p_err_rps)) * (R_scalar - R_dist) := by ring
  rw [hdiff_eq]
  have hRpos : 0 ≤ R_scalar - R_dist := by linarith
  nlinarith

/-- 2-item 5-class (`Fin 5`) matched-mean consensus-vs-polarized pair (`E[Y] = 2` on both items). -/
def pMatch5 : Fin 2 → Fin 5 → ℝ
  | 0 => qMid5
  | 1 => pPol5

/-- Theorem 6: On the 5-class (`Fin 5`) matched-mean pair `pMatch5` (`(0,0,1,0,0)` vs.
`(1/2,0,0,0,1/2)`, both having exact expected grade `2`), EVERY (possibly nonlinear,
cumulative-logit, or isotonic) mean-only recalibrator `H : ℝ → (Fin 5 → ℝ)` applied to
any forecast `q` whose item means agree (`expectedGrade (q 0) = expectedGrade (q 1)`)
incurs pair-averaged excess `nRPS ≥ 1/16`, whereas truthful heteroscedastic forecasting
achieves `0` excess. -/
theorem matched_mean_k5_consensus_vs_polarized_any_mean_recal_lb
    (H : ℝ → (Fin 5 → ℝ)) (q : Fin 2 → Fin 5 → ℝ)
    (hmean_eq : expectedGrade (q 0) = expectedGrade (q 1)) :
    expectedGrade (pMatch5 0) = 2 ∧
    expectedGrade (pMatch5 1) = 2 ∧
    avgCdfExcess pMatch5 pMatch5 = 0 ∧
    (1 : ℝ) / 16 ≤ avgCdfExcess (fun i => H (expectedGrade (q i))) pMatch5 := by
  refine ⟨?_, ?_, ?_, ?_⟩
  · simp [pMatch5, expectedGrade, Fin.sum_univ_five, qMid5]
  · simp [pMatch5, expectedGrade, Fin.sum_univ_five, pPol5]; norm_num
  · simp [avgCdfExcess, cdfDistSq]
  · unfold avgCdfExcess cdfDistSq
    rw [Fin.sum_univ_two]
    dsimp only
    rw [hmean_eq]
    set F := cdf (H (expectedGrade (q 1)))
    have h0 : cdf (pMatch5 0) 0 = 0 := by simp [pMatch5, qMid5, cdf]
    have h1 : cdf (pMatch5 0) 1 = 0 := by simp [pMatch5, qMid5, cdf, Fin.sum_univ_five]
    have h2 : cdf (pMatch5 0) 2 = 1 := by simp [pMatch5, qMid5, cdf, Fin.sum_univ_five]
    have h3 : cdf (pMatch5 0) 3 = 1 := by simp [pMatch5, qMid5, cdf, Fin.sum_univ_five]
    have g0 : cdf (pMatch5 1) 0 = 1/2 := by simp [pMatch5, pPol5, cdf]
    have g1 : cdf (pMatch5 1) 1 = 1/2 := by simp [pMatch5, pPol5, cdf, Fin.sum_univ_five]
    have g2 : cdf (pMatch5 1) 2 = 1/2 := by simp [pMatch5, pPol5, cdf, Fin.sum_univ_five]
    have g3 : cdf (pMatch5 1) 3 = 1/2 := by simp [pMatch5, pPol5, cdf, Fin.sum_univ_five]
    rw [Fin.sum_univ_four, Fin.sum_univ_four, h0, h1, h2, h3, g0, g1, g2, g3]
    have sq0 : (1 : ℝ) / 8 ≤ (F 0 - 0) ^ 2 + (F 0 - 1 / 2) ^ 2 := by
      have : 0 ≤ (F 0 - 1 / 4) ^ 2 := sq_nonneg _
      nlinarith
    have sq1 : (1 : ℝ) / 8 ≤ (F 1 - 0) ^ 2 + (F 1 - 1 / 2) ^ 2 := by
      have : 0 ≤ (F 1 - 1 / 4) ^ 2 := sq_nonneg _
      nlinarith
    have sq2 : (1 : ℝ) / 8 ≤ (F 2 - 1) ^ 2 + (F 2 - 1 / 2) ^ 2 := by
      have : 0 ≤ (F 2 - 3 / 4) ^ 2 := sq_nonneg _
      nlinarith
    have sq3 : (1 : ℝ) / 8 ≤ (F 3 - 1) ^ 2 + (F 3 - 1 / 2) ^ 2 := by
      have : 0 ≤ (F 3 - 3 / 4) ^ 2 := sq_nonneg _
      nlinarith
    linarith

/-- Theorem 7: Concrete satisfiability witness instantiating the finite-`N` threshold and
positive deployment-gap conditions of `finite_n_mse_vs_nrps_opposite_deployment_convergence`
with explicit positive parameters. -/
theorem mean_vs_dist_witness_satisfiable :
    ∃ (N Δ_mse w_mse Δ_rps w_rps δ R_scalar R_dist : ℝ),
      0 < N ∧ 0 < Δ_mse ∧ 0 < w_mse ∧ 0 < Δ_rps ∧ 0 < w_rps ∧
      0 < δ ∧ δ ≤ 1 ∧ R_dist < R_scalar ∧
      w_mse ^ 2 * Real.log (2 / δ) / (2 * Δ_mse ^ 2) ≤ N ∧
      w_rps ^ 2 * Real.log (2 / δ) / (2 * Δ_rps ^ 2) ≤ N ∧
      (1 - δ) * (R_scalar - R_dist) > 0 := by
  refine ⟨1000, 1/2, 1, 1/2, 1, 1/10, 2/5, 1/5,
    by norm_num, by norm_num, by norm_num, by norm_num, by norm_num,
    by norm_num, by norm_num, by norm_num, ?_, ?_, by norm_num⟩
  · have hlog : Real.log (2 / (1 / 10 : ℝ)) ≤ 20 := by
      have hpos : (0 : ℝ) < 2 / (1 / 10 : ℝ) := by norm_num
      have hle := Real.log_le_sub_one_of_pos hpos
      linarith
    have hsimp : (1 : ℝ) ^ 2 * Real.log (2 / (1 / 10 : ℝ)) / (2 * (1 / 2 : ℝ) ^ 2) =
        2 * Real.log (2 / (1 / 10 : ℝ)) := by ring
    rw [hsimp]
    linarith
  · have hlog : Real.log (2 / (1 / 10 : ℝ)) ≤ 20 := by
      have hpos : (0 : ℝ) < 2 / (1 / 10 : ℝ) := by norm_num
      have hle := Real.log_le_sub_one_of_pos hpos
      linarith
    have hsimp : (1 : ℝ) ^ 2 * Real.log (2 / (1 / 10 : ℝ)) / (2 * (1 / 2 : ℝ) ^ 2) =
        2 * Real.log (2 / (1 / 10 : ℝ)) := by ring
    rw [hsimp]
    linarith

end

end MeanVsDist147
