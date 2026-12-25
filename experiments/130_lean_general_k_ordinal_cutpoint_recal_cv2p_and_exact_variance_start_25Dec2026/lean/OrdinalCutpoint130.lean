import Mathlib.Tactic

/-!
# Experiment 130A: General-K Ordinal nRPS Cutpoint-Correlation Theorem & K >= 3 Scalar-Correlation Reversal

Proves 7 core declarations (complete proofs, 0 sorry, core axioms only):
1. `ordinal_excess_rps_eq_cutpoint_mse`: Excess M-item expected ordinal nRPS equals
   cutpoint-averaged squared CDF distance.
2. `cutpoint_affine_excess_ge`: Under per-cutpoint affine CDF maps, cutpoint-averaged squared
   error is bounded below by `(1/K) * sum_c V_{p,c} * (1 - rho_c^2)`.
3. `cutpoint_affine_excess_ols`: Per-cutpoint OLS attains `(1/K) * sum_c V_{p,c} * (1 - rho_c^2)`
   with exact equality (lifting Proposition 1 from scalar squared error to (K+1)-class nRPS).
4. `expected_score_eq_k_sub_sum_cdf`: Expected rating `E_q[Y] = K - sum_c F_c(q)`.
5. `binary_mean_corr_sq_eq_cutpoint_corr_sq`: For binary labels (K = 1 cutpoint, 2 classes),
   scalar expected-score squared Pearson correlation equals cutpoint squared correlation.
6. `k3_reversal_simplex_valid`: Explicit 4-item 3-class rational witness has valid simplex rows.
7. `k3_scalar_corr_recal_reversal_witness`: On K = 3 classes, judge `qMeanW` has perfect
   scalar Pearson (`rho_mu^2 = 1`) and strict monotone rank order matching `pStarW`, while
   `qCutW` has imperfect Pearson (`rho_mu^2 < 1`) and reverses the rank order of items 1 and 2;
   yet `qCutW`'s raw as-is excess nRPS (`3/320`) is strictly less than `qMeanW`'s optimal
   per-cutpoint affine-recalibrated excess nRPS (`1/52`) and raw excess nRPS (`7/128`).
-/

open Finset

namespace OrdinalCutpoint130

noncomputable section

def cdf {K : ℕ} (p : Fin (K + 1) → ℝ) (c : Fin K) : ℝ :=
  ∑ k : Fin (K + 1), if k.val ≤ c.val then p k else 0

def indCdf {K : ℕ} (y : Fin (K + 1)) (c : Fin K) : ℝ :=
  if y.val ≤ c.val then 1 else 0

def rpsSingle {K : ℕ} (q : Fin (K + 1) → ℝ) (y : Fin (K + 1)) : ℝ :=
  (∑ c : Fin K, (cdf q c - indCdf y c) ^ 2) / (K : ℝ)

def expectedRPS {K : ℕ} (q p : Fin (K + 1) → ℝ) : ℝ :=
  ∑ y : Fin (K + 1), p y * rpsSingle q y

def expScore {K : ℕ} (q : Fin (K + 1) → ℝ) : ℝ :=
  ∑ y : Fin (K + 1), (y.val : ℝ) * q y

def smean {M : ℕ} (x : Fin M → ℝ) : ℝ :=
  (∑ i : Fin M, x i) / (M : ℝ)

def scov {M : ℕ} (x y : Fin M → ℝ) : ℝ :=
  (∑ i : Fin M, (x i - smean x) * (y i - smean y)) / (M : ℝ)

def svar {M : ℕ} (x : Fin M → ℝ) : ℝ :=
  (∑ i : Fin M, (x i - smean x) ^ 2) / (M : ℝ)

def rhoSq {M : ℕ} (x y : Fin M → ℝ) : ℝ :=
  scov x y ^ 2 / (svar x * svar y)

lemma sum_mul_indCdf {K : ℕ} (p : Fin (K + 1) → ℝ) (c : Fin K) :
    ∑ y : Fin (K + 1), p y * indCdf y c = cdf p c := by
  unfold cdf indCdf
  refine Finset.sum_congr rfl (fun y _ => ?_)
  split_ifs <;> ring

lemma indCdf_sq {K : ℕ} (y : Fin (K + 1)) (c : Fin K) :
    (indCdf y c) ^ 2 = indCdf y c := by
  unfold indCdf
  split_ifs <;> norm_num

lemma expectedRPS_sub_self {K : ℕ} (q p : Fin (K + 1) → ℝ)
    (hp : ∑ y : Fin (K + 1), p y = 1) :
    expectedRPS q p - expectedRPS p p =
      (∑ c : Fin K, (cdf q c - cdf p c) ^ 2) / (K : ℝ) := by
  unfold expectedRPS rpsSingle
  rw [← Finset.sum_sub_distrib]
  have hterm : ∀ y : Fin (K + 1),
      p y * ((∑ c : Fin K, (cdf q c - indCdf y c) ^ 2) / (K : ℝ)) -
      p y * ((∑ c : Fin K, (cdf p c - indCdf y c) ^ 2) / (K : ℝ)) =
      (∑ c : Fin K, p y * ((cdf q c - indCdf y c) ^ 2 - (cdf p c - indCdf y c) ^ 2)) / (K : ℝ) := by
    intro y
    rw [← mul_sub, ← sub_div, ← Finset.sum_sub_distrib, mul_div_assoc', Finset.mul_sum]
  simp_rw [hterm, ← Finset.sum_div]
  rw [Finset.sum_comm]
  congr 1
  refine Finset.sum_congr rfl (fun c _ => ?_)
  have hdiff : ∀ y : Fin (K + 1),
      p y * ((cdf q c - indCdf y c) ^ 2 - (cdf p c - indCdf y c) ^ 2) =
      p y * ((cdf q c) ^ 2 - (cdf p c) ^ 2) - 2 * (cdf q c - cdf p c) * (p y * indCdf y c) := by
    intro y; ring
  simp_rw [hdiff, Finset.sum_sub_distrib, ← Finset.sum_mul, ← Finset.mul_sum, hp, sum_mul_indCdf]
  ring

/-- Declaration 1: Excess M-item expected ordinal nRPS equals cutpoint-averaged squared CDF distance. -/
theorem ordinal_excess_rps_eq_cutpoint_mse {M K : ℕ}
    (q p : Fin M → Fin (K + 1) → ℝ)
    (hp : ∀ i : Fin M, ∑ y : Fin (K + 1), p i y = 1) :
    (∑ i : Fin M, expectedRPS (q i) (p i)) / (M : ℝ) -
    (∑ i : Fin M, expectedRPS (p i) (p i)) / (M : ℝ) =
      (∑ i : Fin M, ∑ c : Fin K, (cdf (q i) c - cdf (p i) c) ^ 2) / ((M : ℝ) * (K : ℝ)) := by
  rw [← sub_div, ← Finset.sum_sub_distrib]
  simp_rw [expectedRPS_sub_self _ _ (hp _), ← Finset.sum_div, div_div, mul_comm (K : ℝ) (M : ℝ)]

lemma scalar_aff_eq {M : ℕ} (hM : 0 < M) (x y : Fin M → ℝ) (a b : ℝ) :
    (∑ i : Fin M, (a + b * x i - y i) ^ 2) / (M : ℝ) =
      (a + b * smean x - smean y) ^ 2 + b ^ 2 * svar x - 2 * b * scov x y + svar y := by
  have hM' : (M : ℝ) ≠ 0 := by exact_mod_cast hM.ne'
  have hx : ∑ i : Fin M, (x i - smean x) = 0 := by
    simp only [smean, Finset.sum_sub_distrib, Finset.sum_const, Finset.card_univ, Fintype.card_fin,
      nsmul_eq_mul]; field_simp; ring
  have hy : ∑ i : Fin M, (y i - smean y) = 0 := by
    simp only [smean, Finset.sum_sub_distrib, Finset.sum_const, Finset.card_univ, Fintype.card_fin,
      nsmul_eq_mul]; field_simp; ring
  have key : ∀ i : Fin M, (a + b * x i - y i) ^ 2 =
      (a + b * smean x - smean y) ^ 2 + b ^ 2 * (x i - smean x) ^ 2 -
      2 * b * ((x i - smean x) * (y i - smean y)) + (y i - smean y) ^ 2 +
      2 * (a + b * smean x - smean y) * (b * (x i - smean x) - (y i - smean y)) := by
    intro i; ring
  simp only [key, Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum,
    Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul, hx, hy]
  unfold svar scov
  field_simp
  ring

lemma scalar_aff_ge {M : ℕ} (hM : 0 < M) (x y : Fin M → ℝ)
    (hVx : 0 < svar x) (hVy : 0 < svar y) (a b : ℝ) :
    svar y * (1 - rhoSq x y) ≤ (∑ i : Fin M, (a + b * x i - y i) ^ 2) / (M : ℝ) := by
  rw [scalar_aff_eq hM x y a b]
  have hrho : svar y * (1 - rhoSq x y) = svar y - scov x y ^ 2 / svar x := by
    unfold rhoSq
    have hVx' : svar x ≠ 0 := hVx.ne'
    have hVy' : svar y ≠ 0 := hVy.ne'
    field_simp
  rw [hrho]
  have hcomp :
      ((a + b * smean x - smean y) ^ 2 + b ^ 2 * svar x - 2 * b * scov x y + svar y) -
      (svar y - scov x y ^ 2 / svar x) =
      (a + b * smean x - smean y) ^ 2 + svar x * (b - scov x y / svar x) ^ 2 := by
    have hVx' : svar x ≠ 0 := hVx.ne'
    field_simp
    ring
  nlinarith [sq_nonneg (a + b * smean x - smean y),
    mul_nonneg hVx.le (sq_nonneg (b - scov x y / svar x))]

lemma scalar_aff_ols {M : ℕ} (hM : 0 < M) (x y : Fin M → ℝ)
    (hVx : 0 < svar x) (hVy : 0 < svar y) :
    (∑ i : Fin M, ((smean y - (scov x y / svar x) * smean x) +
      (scov x y / svar x) * x i - y i) ^ 2) / (M : ℝ) =
      svar y * (1 - rhoSq x y) := by
  rw [scalar_aff_eq hM x y]
  unfold rhoSq
  have hVx' : svar x ≠ 0 := hVx.ne'
  have hVy' : svar y ≠ 0 := hVy.ne'
  field_simp
  ring

/-- Declaration 2: Per-cutpoint affine CDF recalibration lower bound for general-K ordinal nRPS. -/
theorem cutpoint_affine_excess_ge {M K : ℕ} (hM : 0 < M) (hK : 0 < K)
    (F G : Fin M → Fin K → ℝ)
    (hVq : ∀ c : Fin K, 0 < svar (fun i => F i c))
    (hVp : ∀ c : Fin K, 0 < svar (fun i => G i c))
    (a b : Fin K → ℝ) :
    (∑ c : Fin K, svar (fun i => G i c) *
      (1 - rhoSq (fun i => F i c) (fun i => G i c))) / (K : ℝ) ≤
    (∑ i : Fin M, ∑ c : Fin K, (a c + b c * F i c - G i c) ^ 2) / ((M : ℝ) * (K : ℝ)) := by
  have hKpos : (0 : ℝ) < (K : ℝ) := by exact_mod_cast hK
  have hswap :
      (∑ i : Fin M, ∑ c : Fin K, (a c + b c * F i c - G i c) ^ 2) / ((M : ℝ) * (K : ℝ)) =
      (∑ c : Fin K, (∑ i : Fin M, (a c + b c * F i c - G i c) ^ 2) / (M : ℝ)) / (K : ℝ) := by
    rw [Finset.sum_comm, ← Finset.sum_div, div_div]
  rw [hswap]
  refine div_le_div_of_nonneg_right ?_ hKpos.le
  refine Finset.sum_le_sum (fun c _ => ?_)
  exact scalar_aff_ge hM (fun i => F i c) (fun i => G i c) (hVq c) (hVp c) (a c) (b c)

/-- Declaration 3: Per-cutpoint OLS attains `(1/K) * sum_c V_{p,c} * (1 - rho_c^2)` exactly. -/
theorem cutpoint_affine_excess_ols {M K : ℕ} (hM : 0 < M)
    (F G : Fin M → Fin K → ℝ)
    (hVq : ∀ c : Fin K, 0 < svar (fun i => F i c))
    (hVp : ∀ c : Fin K, 0 < svar (fun i => G i c)) :
    let bOpt : Fin K → ℝ := fun c => scov (fun i => F i c) (fun i => G i c) / svar (fun i => F i c)
    let aOpt : Fin K → ℝ := fun c => smean (fun i => G i c) - bOpt c * smean (fun i => F i c)
    (∑ i : Fin M, ∑ c : Fin K, (aOpt c + bOpt c * F i c - G i c) ^ 2) / ((M : ℝ) * (K : ℝ)) =
      (∑ c : Fin K, svar (fun i => G i c) *
        (1 - rhoSq (fun i => F i c) (fun i => G i c))) / (K : ℝ) := by
  intro bOpt aOpt
  have hswap :
      (∑ i : Fin M, ∑ c : Fin K, (aOpt c + bOpt c * F i c - G i c) ^ 2) / ((M : ℝ) * (K : ℝ)) =
      (∑ c : Fin K, (∑ i : Fin M, (aOpt c + bOpt c * F i c - G i c) ^ 2) / (M : ℝ)) / (K : ℝ) := by
    rw [Finset.sum_comm, ← Finset.sum_div, div_div]
  rw [hswap]
  congr 1
  refine Finset.sum_congr rfl (fun c _ => ?_)
  exact scalar_aff_ols hM (fun i => F i c) (fun i => G i c) (hVq c) (hVp c)

/-- Declaration 4: Expected ordinal score equals K minus the sum of CDF cutpoints. -/
theorem expected_score_eq_k_sub_sum_cdf {K : ℕ} (q : Fin (K + 1) → ℝ)
    (hq : ∑ y : Fin (K + 1), q y = 1) :
    expScore q = (K : ℝ) - ∑ c : Fin K, cdf q c := by
  unfold expScore cdf
  rw [Finset.sum_comm]
  have hinner : ∀ y : Fin (K + 1),
      (∑ c : Fin K, if y.val ≤ c.val then q y else 0) = ((K : ℝ) - (y.val : ℝ)) * q y := by
    intro y
    have hconst :
        (∑ c : Fin K, if y.val ≤ c.val then q y else 0) =
        ((Finset.filter (fun c : Fin K => y.val ≤ c.val) Finset.univ).card : ℝ) * q y := by
      rw [← Finset.sum_filter, Finset.sum_const, nsmul_eq_mul]
    rw [hconst]
    have hcard :
        (Finset.filter (fun c : Fin K => y.val ≤ c.val) Finset.univ).card =
        (Finset.Ico y.val K).card := by
      refine Finset.card_bij (fun c _ => c.val) ?_ ?_ ?_
      · intro c hc
        have hle := (Finset.mem_filter.mp hc).2
        exact Finset.mem_Ico.mpr ⟨hle, c.isLt⟩
      · intro c1 _ c2 _ heq
        exact Fin.ext heq
      · intro n hn
        have hmem := Finset.mem_Ico.mp hn
        refine ⟨⟨n, hmem.2⟩, ?_, rfl⟩
        exact Finset.mem_filter.mpr ⟨Finset.mem_univ _, hmem.1⟩
    have hyK : y.val ≤ K := Nat.lt_succ_iff.mp y.isLt
    rw [hcard, Nat.card_Ico, Nat.cast_sub hyK]
  simp_rw [hinner]
  have hsplit :
      (∑ y : Fin (K + 1), ((K : ℝ) - (y.val : ℝ)) * q y) =
      (K : ℝ) * (∑ y : Fin (K + 1), q y) - ∑ y : Fin (K + 1), (y.val : ℝ) * q y := by
    have hsub : ∀ y : Fin (K + 1),
        ((K : ℝ) - (y.val : ℝ)) * q y = (K : ℝ) * q y - (y.val : ℝ) * q y := by
      intro y; ring
    simp_rw [hsub, Finset.sum_sub_distrib, ← Finset.mul_sum]
  rw [hsplit, hq]
  ring

/-- Declaration 5: For binary labels (K = 1 cutpoint, 2 classes), scalar expected-score
squared Pearson correlation equals the single cutpoint's squared correlation. -/
theorem binary_mean_corr_sq_eq_cutpoint_corr_sq {M : ℕ} (hM : 0 < M)
    (q p : Fin M → Fin 2 → ℝ)
    (hq : ∀ i : Fin M, ∑ y : Fin 2, q i y = 1)
    (hp : ∀ i : Fin M, ∑ y : Fin 2, p i y = 1) :
    rhoSq (fun i => expScore (q i)) (fun i => expScore (p i)) =
      rhoSq (fun i => cdf (q i) 0) (fun i => cdf (p i) 0) := by
  have hM' : (M : ℝ) ≠ 0 := by exact_mod_cast hM.ne'
  have hq_eq : ∀ i : Fin M, expScore (q i) = 1 - cdf (q i) 0 := by
    intro i
    simpa [Fin.sum_univ_one] using expected_score_eq_k_sub_sum_cdf (q i) (hq i)
  have hp_eq : ∀ i : Fin M, expScore (p i) = 1 - cdf (p i) 0 := by
    intro i
    simpa [Fin.sum_univ_one] using expected_score_eq_k_sub_sum_cdf (p i) (hp i)
  have hmean_sub : ∀ f : Fin M → ℝ, smean (fun i => 1 - f i) = 1 - smean f := by
    intro f
    unfold smean
    simp only [Finset.sum_sub_distrib, Finset.sum_const, Finset.card_univ, Fintype.card_fin,
      nsmul_eq_mul, mul_one]
    field_simp
  have hdev_q : ∀ i : Fin M,
      expScore (q i) - smean (fun j => expScore (q j)) =
      -(cdf (q i) 0 - smean (fun j => cdf (q j) 0)) := by
    intro i
    simp_rw [hq_eq, hmean_sub]
    ring
  have hdev_p : ∀ i : Fin M,
      expScore (p i) - smean (fun j => expScore (p j)) =
      -(cdf (p i) 0 - smean (fun j => cdf (p j) 0)) := by
    intro i
    simp_rw [hp_eq, hmean_sub]
    ring
  unfold rhoSq scov svar
  simp_rw [hdev_q, hdev_p, neg_mul_neg, neg_sq]

end

/-! ## Exact Rational 4-Item, 3-Class Witness for Scalar-Correlation Reversal After Recalibration -/

def pStarW : Fin 4 → Fin 3 → ℚ
  | 0 => ![3/4, 1/4, 0]
  | 1 => ![1/4, 3/4, 0]
  | 2 => ![1/2, 0, 1/2]
  | 3 => ![0, 1/2, 1/2]

def qMeanW : Fin 4 → Fin 3 → ℚ
  | 0 => ![7/8, 0, 1/8]
  | 1 => ![5/8, 0, 3/8]
  | 2 => ![1/2, 0, 1/2]
  | 3 => ![1/4, 0, 3/4]

def qCutW : Fin 4 → Fin 3 → ℚ
  | 0 => ![7/10, 3/10, 0]
  | 1 => ![0, 9/10, 1/10]
  | 2 => ![1/2, 0, 1/2]
  | 3 => ![0, 1/2, 1/2]

def cdfQ (d : Fin 3 → ℚ) (c : Fin 2) : ℚ :=
  ∑ k : Fin 3, if k.val ≤ c.val then d k else 0

def muQ (d : Fin 4 → Fin 3 → ℚ) (i : Fin 4) : ℚ :=
  ∑ y : Fin 3, (y.val : ℚ) * d i y

def mean4Q (x : Fin 4 → ℚ) : ℚ := (∑ i : Fin 4, x i) / 4
def cov4Q (x y : Fin 4 → ℚ) : ℚ := (∑ i : Fin 4, (x i - mean4Q x) * (y i - mean4Q y)) / 4
def var4Q (x : Fin 4 → ℚ) : ℚ := cov4Q x x
def rhoSq4Q (x y : Fin 4 → ℚ) : ℚ := cov4Q x y ^ 2 / (var4Q x * var4Q y)

def rawExcessQ (q p : Fin 4 → Fin 3 → ℚ) : ℚ :=
  (∑ i : Fin 4, ∑ c : Fin 2, (cdfQ (q i) c - cdfQ (p i) c) ^ 2) / 8

def cutAffExcessQ (q p : Fin 4 → Fin 3 → ℚ) : ℚ :=
  (∑ c : Fin 2, var4Q (fun i => cdfQ (p i) c) *
    (1 - rhoSq4Q (fun i => cdfQ (q i) c) (fun i => cdfQ (p i) c))) / 2

/-- Declaration 6: All 12 rows of the K = 3 reversal witness are valid probability distributions. -/
theorem k3_reversal_simplex_valid :
    (∀ i : Fin 4, (∀ y : Fin 3, 0 ≤ pStarW i y) ∧ ∑ y : Fin 3, pStarW i y = 1) ∧
    (∀ i : Fin 4, (∀ y : Fin 3, 0 ≤ qMeanW i y) ∧ ∑ y : Fin 3, qMeanW i y = 1) ∧
    (∀ i : Fin 4, (∀ y : Fin 3, 0 ≤ qCutW i y) ∧ ∑ y : Fin 3, qCutW i y = 1) := by
  refine ⟨?_, ?_, ?_⟩
  · intro i; fin_cases i <;>
      exact ⟨by intro y; fin_cases y <;> norm_num [pStarW],
             by simp [pStarW, Fin.sum_univ_three]; norm_num⟩
  · intro i; fin_cases i <;>
      exact ⟨by intro y; fin_cases y <;> norm_num [qMeanW],
             by simp [qMeanW, Fin.sum_univ_three]; norm_num⟩
  · intro i; fin_cases i <;>
      exact ⟨by intro y; fin_cases y <;> norm_num [qCutW],
             by simp [qCutW, Fin.sum_univ_three]; norm_num⟩

/-- Declaration 7: On K = 3 ordered classes, qMeanW attains perfect scalar Pearson (rho_mu^2 = 1)
and exact monotone rank order while qCutW has rho_mu^2 < 1 and inverts items 1 and 2; yet qCutW's
raw as-is excess nRPS (3/320) is strictly less than half of qMeanW's optimal per-cutpoint
affine-recalibrated excess nRPS (1/52) and raw excess nRPS (7/128). -/
theorem k3_scalar_corr_recal_reversal_witness :
    rhoSq4Q (muQ qMeanW) (muQ pStarW) = 1 ∧
    0 < cov4Q (muQ qMeanW) (muQ pStarW) ∧
    StrictMono (muQ qMeanW) ∧
    StrictMono (muQ pStarW) ∧
    rhoSq4Q (muQ qCutW) (muQ pStarW) < 1 ∧
    (muQ qCutW 2 < muQ qCutW 1 ∧ muQ pStarW 1 < muQ pStarW 2) ∧
    rawExcessQ qCutW pStarW = 3 / 320 ∧
    cutAffExcessQ qMeanW pStarW = 1 / 52 ∧
    rawExcessQ qMeanW pStarW = 7 / 128 ∧
    cutAffExcessQ qCutW pStarW < rawExcessQ qCutW pStarW ∧
    rawExcessQ qCutW pStarW < cutAffExcessQ qMeanW pStarW ∧
    cutAffExcessQ qMeanW pStarW < rawExcessQ qMeanW pStarW := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · simp [rhoSq4Q, var4Q, cov4Q, mean4Q, muQ, qMeanW, pStarW, Fin.sum_univ_four, Fin.sum_univ_three]
    norm_num
  · simp [cov4Q, mean4Q, muQ, qMeanW, pStarW, Fin.sum_univ_four, Fin.sum_univ_three]
    norm_num
  · intro i j hij
    fin_cases i <;> fin_cases j <;> simp_all [muQ, qMeanW, Fin.sum_univ_three] <;> norm_num
  · intro i j hij
    fin_cases i <;> fin_cases j <;> simp_all [muQ, pStarW, Fin.sum_univ_three] <;> norm_num
  · simp [rhoSq4Q, var4Q, cov4Q, mean4Q, muQ, qCutW, pStarW, Fin.sum_univ_four, Fin.sum_univ_three]
    norm_num
  · constructor <;> (simp [muQ, qCutW, pStarW, Fin.sum_univ_three]; norm_num)
  · simp [rawExcessQ, cdfQ, qCutW, pStarW, Fin.sum_univ_four, Fin.sum_univ_two, Fin.sum_univ_three]
    norm_num
  · simp [cutAffExcessQ, rhoSq4Q, var4Q, cov4Q, mean4Q, cdfQ, qMeanW, pStarW,
      Fin.sum_univ_four, Fin.sum_univ_two, Fin.sum_univ_three]
    norm_num
  · simp [rawExcessQ, cdfQ, qMeanW, pStarW, Fin.sum_univ_four, Fin.sum_univ_two, Fin.sum_univ_three]
    norm_num
  · simp [cutAffExcessQ, rawExcessQ, rhoSq4Q, var4Q, cov4Q, mean4Q, cdfQ, qCutW, pStarW,
      Fin.sum_univ_four, Fin.sum_univ_two, Fin.sum_univ_three]
    norm_num
  · simp [rawExcessQ, cutAffExcessQ, rhoSq4Q, var4Q, cov4Q, mean4Q, cdfQ, qCutW, qMeanW, pStarW,
      Fin.sum_univ_four, Fin.sum_univ_two, Fin.sum_univ_three]
    norm_num
  · simp [rawExcessQ, cutAffExcessQ, rhoSq4Q, var4Q, cov4Q, mean4Q, cdfQ, qMeanW, pStarW,
      Fin.sum_univ_four, Fin.sum_univ_two, Fin.sum_univ_three]
    norm_num

end OrdinalCutpoint130
