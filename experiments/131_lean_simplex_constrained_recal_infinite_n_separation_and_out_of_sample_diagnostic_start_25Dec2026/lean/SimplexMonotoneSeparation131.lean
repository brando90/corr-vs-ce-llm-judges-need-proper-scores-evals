import Mathlib.Tactic

/-!
# Experiment 131A: Simplex-Constrained Per-Cutpoint Recalibration, Non-Parametric Summary-Collision
Lower Bound, and Infinite-N Minimax Separation

Proves 7 core declarations (complete proofs, zero unproved holes, core axioms only):
1. `pmfFromCdf_simplex_valid_and_cdf_eq`: Every monotone CDF vector `F : Fin K → ℝ` in `[0, 1]`
   reconstructs a valid probability distribution on `Fin (K + 1)` whose CDF recovers `F` exactly.
2. `k3_simplex_constrained_cutpoint_affine_qMean_ge`: Every simplex-valid per-cutpoint affine CDF
   map on `qMeanW` (in particular, satisfying `a 1 + b 1 * F_1(qMeanW 0) ≤ 1`) has cutpoint-averaged
   excess nRPS at least `77 / 3952`, strictly exceeding the unconstrained OLS floor `1 / 52`.
3. `k3_simplex_constrained_cutpoint_affine_attainment_and_reversal`: The simplex-valid affine map
   `aMeanOpt = ![-3/13, 5/19]`, `bMeanOpt = ![14/13, 16/19]` attains `77 / 3952` on `qMeanW` while
   all 4 outputs lie in the probability simplex `Δ²`, whereas the simplex-valid affine map
   `aCutWit = ![1/20, 1/20]`, `bCutWit = ![9/10, 19/20]` on `qCutW` achieves `2307 / 320000 < 3 / 320 < 1 / 52 < 77 / 3952`.
4. `nonparametric_summary_collision_excess_ge`: For any summary map `s` and ANY (possibly nonlinear,
   simplex-constrained, log-linear, cumulative-logit, or isotonic) recalibrator `H`, if two items
   collide under `s` (`s (q i₁) = s (q i₂)` with `i₁ ≠ i₂`), then the M-item excess ordinal nRPS is
   at least `((∑ c, (cdf (p i₁) c - cdf (p i₂) c)^2) / K) / (2 * M)`.
5. `proper_erm_sample_complexity_eps`: Explicit finite-N sample-complexity threshold ensuring the
   J-judge (`J = m + 1`) single-rating proper-score ERM regret bound is at most `ε`.
6. `oracle_corr_selector_infinite_sample_regret_floor`: On the 2-judge simplex pool `(qCutW, qMeanW)`
   against `pStarW`, `qMeanW` uniquely maximizes population scalar Pearson (`ρ_μ² = 1`, `cov > 0`)
   and has exact `StrictMono` item means matching `pStarW`, yet incurs a permanent deployed regret
   floor `29 / 640` as-is and at least `799 / 79040` (against raw `qCutW`) / `970171 / 79040000`
   (against simplex-recalibrated `qCutW`) even after optimal simplex-valid per-cutpoint affine
   recalibration.
7. `asymptotic_regret_ratio_unbounded`: For any constant ratio `C > 0` and correlation regret floor
   `Δ_inf > 0`, there exists `N₀ ≥ 1` such that for all `N ≥ N₀`, `Δ_inf` strictly exceeds `C` times
   the single-rating proper-score ERM regret bound (`Ω(√N)` asymptotic separation).
-/

open Finset

namespace SimplexMonotoneSeparation131

noncomputable section

def cdf {K : ℕ} (p : Fin (K + 1) → ℝ) (c : Fin K) : ℝ :=
  ∑ k : Fin (K + 1), if k.val ≤ c.val then p k else 0

def indCdf {K : ℕ} (y : Fin (K + 1)) (c : Fin K) : ℝ :=
  if y.val ≤ c.val then 1 else 0

def rpsSingle {K : ℕ} (q : Fin (K + 1) → ℝ) (y : Fin (K + 1)) : ℝ :=
  (∑ c : Fin K, (cdf q c - indCdf y c) ^ 2) / (K : ℝ)

def expectedRPS {K : ℕ} (q p : Fin (K + 1) → ℝ) : ℝ :=
  ∑ y : Fin (K + 1), p y * rpsSingle q y

/-- Extended CDF `Fext F k` equals `F k` for `k < K` and `1` for `k = K`. -/
def cdfExt {K : ℕ} (F : Fin K → ℝ) (k : ℕ) : ℝ :=
  if h : k < K then F ⟨k, h⟩ else 1

/-- Reconstruct a PMF on `Fin (K + 1)` from a monotone CDF vector `F : Fin K → ℝ`. -/
def pmfFromCdf {K : ℕ} (F : Fin K → ℝ) (y : Fin (K + 1)) : ℝ :=
  if y.val = 0 then cdfExt F 0 else cdfExt F y.val - cdfExt F (y.val - 1)

lemma sum_pmfFromCdf_prefix {K : ℕ} (F : Fin K → ℝ) :
    ∀ n : ℕ, n ≤ K →
      (∑ y : Fin (K + 1), if y.val ≤ n then pmfFromCdf F y else 0) = cdfExt F n := by
  intro n
  induction n with
  | zero =>
    intro _
    let y0 : Fin (K + 1) := ⟨0, Nat.succ_pos K⟩
    have honly : ∀ y : Fin (K + 1),
        (if y.val ≤ 0 then pmfFromCdf F y else 0) =
        (if y = y0 then pmfFromCdf F y0 else 0) := by
      intro y
      by_cases hy : y.val = 0
      · have hy0 : y = y0 := Fin.ext hy
        subst hy0
        simp [y0]
      · have hnotle : ¬ y.val ≤ 0 := by omega
        have hne : y ≠ y0 := by intro h; apply hy; exact congrArg Fin.val h
        simp [hnotle, hne]
    simp_rw [honly]
    rw [Finset.sum_ite_eq' Finset.univ y0]
    simp [pmfFromCdf, y0]
  | succ m ih =>
    intro hle
    have hm : m ≤ K := Nat.le_of_succ_le hle
    let ym : Fin (K + 1) := ⟨m + 1, Nat.lt_succ_of_le hle⟩
    have hsplit : ∀ y : Fin (K + 1),
        (if y.val ≤ m + 1 then pmfFromCdf F y else 0) =
        (if y.val ≤ m then pmfFromCdf F y else 0) +
        (if y = ym then pmfFromCdf F ym else 0) := by
      intro y
      by_cases h1 : y.val ≤ m
      · have h2 : y.val ≤ m + 1 := Nat.le_succ_of_le h1
        have hne : y ≠ ym := by intro h; have hv := congrArg Fin.val h; dsimp [ym] at hv; omega
        simp [h1, h2, hne]
      · by_cases h2 : y.val = m + 1
        · have hy : y = ym := Fin.ext h2
          subst hy
          simp [h1, ym]
        · have hnot : ¬ y.val ≤ m + 1 := by omega
          have hne : y ≠ ym := by intro h; apply h2; exact congrArg Fin.val h
          simp [h1, hnot, hne]
    simp_rw [hsplit]
    rw [Finset.sum_add_distrib, ih hm, Finset.sum_ite_eq' Finset.univ ym]
    simp [pmfFromCdf, ym]

/-- Declaration 1: Every monotone `[0, 1]`-bounded CDF vector reconstructs a valid probability
distribution on `Fin (K + 1)` whose CDF equals `F` at every cutpoint. -/
theorem pmfFromCdf_simplex_valid_and_cdf_eq {K : ℕ} (F : Fin K → ℝ)
    (h0 : ∀ c : Fin K, 0 ≤ F c)
    (hmono : ∀ c₁ c₂ : Fin K, c₁.val ≤ c₂.val → F c₁ ≤ F c₂)
    (h1 : ∀ c : Fin K, F c ≤ 1) :
    (∀ y : Fin (K + 1), 0 ≤ pmfFromCdf F y) ∧
    (∑ y : Fin (K + 1), pmfFromCdf F y = 1) ∧
    (∀ c : Fin K, cdf (pmfFromCdf F) c = F c) := by
  refine ⟨?_, ?_, ?_⟩
  · intro y
    unfold pmfFromCdf cdfExt
    by_cases hy0 : y.val = 0
    · simp only [hy0, ↓reduceIte]
      split_ifs with hlt
      · exact h0 ⟨0, hlt⟩
      · norm_num
    · simp only [hy0, ↓reduceIte]
      have hprev_lt : y.val - 1 < K := by omega
      split_ifs with hlt
      · have hle := hmono ⟨y.val - 1, hprev_lt⟩ ⟨y.val, hlt⟩ (Nat.sub_le y.val 1)
        linarith
      · have hle := h1 ⟨y.val - 1, hprev_lt⟩
        linarith
  · have hsum := sum_pmfFromCdf_prefix F K (le_refl K)
    have hall : ∀ y : Fin (K + 1),
        (if y.val ≤ K then pmfFromCdf F y else 0) = pmfFromCdf F y := by
      intro y
      have hy : y.val ≤ K := Nat.lt_succ_iff.mp y.isLt
      simp [hy]
    simp_rw [hall] at hsum
    rw [hsum]
    simp [cdfExt]
  · intro c
    unfold cdf
    have hsum := sum_pmfFromCdf_prefix F c.val (Nat.le_of_lt c.isLt)
    rw [hsum]
    simp [cdfExt, c.isLt]

lemma sum_mul_indCdf {K : ℕ} (p : Fin (K + 1) → ℝ) (c : Fin K) :
    ∑ y : Fin (K + 1), p y * indCdf y c = cdf p c := by
  unfold cdf indCdf
  refine Finset.sum_congr rfl (fun y _ => ?_)
  split_ifs <;> ring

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

lemma ordinal_excess_rps_eq_cutpoint_mse {M K : ℕ}
    (q p : Fin M → Fin (K + 1) → ℝ)
    (hp : ∀ i : Fin M, ∑ y : Fin (K + 1), p i y = 1) :
    (∑ i : Fin M, expectedRPS (q i) (p i)) / (M : ℝ) -
    (∑ i : Fin M, expectedRPS (p i) (p i)) / (M : ℝ) =
      (∑ i : Fin M, ∑ c : Fin K, (cdf (q i) c - cdf (p i) c) ^ 2) / ((M : ℝ) * (K : ℝ)) := by
  rw [← sub_div, ← Finset.sum_sub_distrib]
  simp_rw [expectedRPS_sub_self _ _ (hp _), ← Finset.sum_div, div_div, mul_comm (K : ℝ) (M : ℝ)]

/-- Declaration 4: General-K, general-M non-parametric summary-collision lower bound.
For ANY summary `s` and ANY recalibrator `H` (nonlinear, simplex-constrained, log-linear,
cumulative-logit, isotonic, or neural), if two distinct items `i₁ ≠ i₂` collide under `s`, then
the M-item excess expected ordinal nRPS is at least `((∑ c, (F_c(p_{i₁}) - F_c(p_{i₂}))^2) / K) / (2 M)`. -/
theorem nonparametric_summary_collision_excess_ge {M K : ℕ} {α : Type*}
    (hM : 0 < M) (hK : 0 < K)
    (q p : Fin M → Fin (K + 1) → ℝ)
    (hp : ∀ i : Fin M, ∑ y : Fin (K + 1), p i y = 1)
    (s : (Fin (K + 1) → ℝ) → α)
    (H : α → Fin (K + 1) → ℝ)
    (i₁ i₂ : Fin M) (hne : i₁ ≠ i₂)
    (hcoll : s (q i₁) = s (q i₂)) :
    ((∑ c : Fin K, (cdf (p i₁) c - cdf (p i₂) c) ^ 2) / (K : ℝ)) / (2 * (M : ℝ)) ≤
      (∑ i : Fin M, expectedRPS (H (s (q i))) (p i)) / (M : ℝ) -
      (∑ i : Fin M, expectedRPS (p i) (p i)) / (M : ℝ) := by
  rw [ordinal_excess_rps_eq_cutpoint_mse (fun i => H (s (q i))) p hp]
  have hMpos : (0 : ℝ) < (M : ℝ) := by exact_mod_cast hM
  have hKpos : (0 : ℝ) < (K : ℝ) := by exact_mod_cast hK
  have hMKpos : (0 : ℝ) < (M : ℝ) * (K : ℝ) := mul_pos hMpos hKpos
  have hpair_le :
      (∑ c : Fin K, (cdf (H (s (q i₁))) c - cdf (p i₁) c) ^ 2) +
      (∑ c : Fin K, (cdf (H (s (q i₂))) c - cdf (p i₂) c) ^ 2) ≤
      ∑ i : Fin M, ∑ c : Fin K, (cdf (H (s (q i))) c - cdf (p i) c) ^ 2 := by
    have hsub : ({i₁, i₂} : Finset (Fin M)) ⊆ Finset.univ := Finset.subset_univ _
    have hnonneg : ∀ i ∈ (Finset.univ : Finset (Fin M)),
        0 ≤ ∑ c : Fin K, (cdf (H (s (q i))) c - cdf (p i) c) ^ 2 := by
      intro i _
      exact Finset.sum_nonneg (fun c _ => sq_nonneg _)
    have hle := Finset.sum_le_sum_of_subset_of_nonneg hsub (fun i hi _ => hnonneg i hi)
    rwa [Finset.sum_pair hne] at hle
  have hcut :
      (∑ c : Fin K, (cdf (p i₁) c - cdf (p i₂) c) ^ 2) / 2 ≤
      (∑ c : Fin K, (cdf (H (s (q i₁))) c - cdf (p i₁) c) ^ 2) +
      (∑ c : Fin K, (cdf (H (s (q i₂))) c - cdf (p i₂) c) ^ 2) := by
    rw [← Finset.sum_add_distrib, Finset.sum_div]
    refine Finset.sum_le_sum (fun c _ => ?_)
    have heq : cdf (H (s (q i₂))) c = cdf (H (s (q i₁))) c := by rw [hcoll]
    rw [heq]
    nlinarith [sq_nonneg (2 * cdf (H (s (q i₁))) c - cdf (p i₁) c - cdf (p i₂) c)]
  have hcomb :
      (∑ c : Fin K, (cdf (p i₁) c - cdf (p i₂) c) ^ 2) / 2 ≤
      ∑ i : Fin M, ∑ c : Fin K, (cdf (H (s (q i))) c - cdf (p i) c) ^ 2 :=
    le_trans hcut hpair_le
  have hdiv := div_le_div_of_nonneg_right hcomb hMKpos.le
  have hrew :
      ((∑ c : Fin K, (cdf (p i₁) c - cdf (p i₂) c) ^ 2) / (K : ℝ)) / (2 * (M : ℝ)) =
      ((∑ c : Fin K, (cdf (p i₁) c - cdf (p i₂) c) ^ 2) / 2) / ((M : ℝ) * (K : ℝ)) := by
    field_simp
  rw [hrew]
  exact hdiv

/-- Declaration 5: Finite-N sample-complexity threshold for the J-judge (`J = m + 1`)
single-rating proper-score ERM regret bound. -/
theorem proper_erm_sample_complexity_eps (m : ℕ) (hm : 1 ≤ m) (w ε : ℝ)
    (hw : 0 < w) (hε : 0 < ε) (N : ℕ)
    (hN : (w * (Real.sqrt (Real.log (m : ℝ)) + 1 / Real.sqrt (2 * Real.exp 1)) / ε) ^ 2 ≤ (N : ℝ)) :
    0 < N ∧
      w * (Real.sqrt (Real.log (m : ℝ)) + 1 / Real.sqrt (2 * Real.exp 1)) / Real.sqrt (N : ℝ) ≤ ε := by
  set B : ℝ := w * (Real.sqrt (Real.log (m : ℝ)) + 1 / Real.sqrt (2 * Real.exp 1))
  have hm1 : (1 : ℝ) ≤ (m : ℝ) := by exact_mod_cast hm
  have hlog : 0 ≤ Real.log (m : ℝ) := Real.log_nonneg hm1
  have hinv_pos : 0 < 1 / Real.sqrt (2 * Real.exp 1) := by
    exact div_pos one_pos (Real.sqrt_pos.mpr (mul_pos (by norm_num) (Real.exp_pos 1)))
  have hBpos : 0 < B := mul_pos hw (add_pos_of_nonneg_of_pos (Real.sqrt_nonneg _) hinv_pos)
  have hBeps_pos : 0 < B / ε := div_pos hBpos hε
  have hNpos_real : (0 : ℝ) < (N : ℝ) := lt_of_lt_of_le (sq_pos_of_pos hBeps_pos) hN
  have hNpos : 0 < N := by exact_mod_cast hNpos_real
  refine ⟨hNpos, ?_⟩
  have hsqrt : B / ε ≤ Real.sqrt (N : ℝ) := by
    rw [← Real.sqrt_sq hBeps_pos.le]
    exact Real.sqrt_le_sqrt hN
  have hsqrt_pos : 0 < Real.sqrt (N : ℝ) := Real.sqrt_pos.mpr hNpos_real
  rw [div_le_iff₀ hsqrt_pos]
  have hmul := mul_le_mul_of_nonneg_left hsqrt hε.le
  have hcancel : ε * (B / ε) = B := mul_div_cancel₀ B hε.ne'
  linarith

/-- Declaration 7: Unbounded Ω(√N) asymptotic regret ratio between any constant correlation-selector
regret floor `Δ_inf > 0` and single-rating proper-score ERM's `O(1/√N)` finite-sample bound. -/
theorem asymptotic_regret_ratio_unbounded (m : ℕ) (hm : 1 ≤ m) (w Δ_inf C : ℝ)
    (hw : 0 < w) (hΔ : 0 < Δ_inf) (hC : 0 < C) :
    ∃ N₀ : ℕ, 1 ≤ N₀ ∧ ∀ N : ℕ, N₀ ≤ N →
      C * (w * (Real.sqrt (Real.log (m : ℝ)) + 1 / Real.sqrt (2 * Real.exp 1)) / Real.sqrt (N : ℝ)) < Δ_inf := by
  set B : ℝ := w * (Real.sqrt (Real.log (m : ℝ)) + 1 / Real.sqrt (2 * Real.exp 1))
  have hm1 : (1 : ℝ) ≤ (m : ℝ) := by exact_mod_cast hm
  have hinv_pos : 0 < 1 / Real.sqrt (2 * Real.exp 1) :=
    div_pos one_pos (Real.sqrt_pos.mpr (mul_pos (by norm_num) (Real.exp_pos 1)))
  have hBpos : 0 < B := mul_pos hw (add_pos_of_nonneg_of_pos (Real.sqrt_nonneg _) hinv_pos)
  set T : ℝ := C * B / Δ_inf
  have hTpos : 0 < T := div_pos (mul_pos hC hBpos) hΔ
  obtain ⟨N₀, hT2_lt⟩ := exists_nat_gt (T ^ 2)
  refine ⟨N₀ + 1, Nat.succ_le_succ (Nat.zero_le _), ?_⟩
  intro N hN
  have hT2_lt_N : T ^ 2 < (N : ℝ) := by
    have h2 : (N₀ : ℝ) ≤ (N : ℝ) := by exact_mod_cast le_trans (Nat.le_succ N₀) hN
    linarith
  have hNpos : (0 : ℝ) < (N : ℝ) := lt_trans (sq_pos_of_pos hTpos) hT2_lt_N
  have hsqrt_pos : 0 < Real.sqrt (N : ℝ) := Real.sqrt_pos.mpr hNpos
  have hT_lt_sqrt : T < Real.sqrt (N : ℝ) := by
    rw [← Real.sqrt_sq hTpos.le]
    exact Real.sqrt_lt_sqrt (sq_nonneg T) hT2_lt_N
  have hmul : C * B < Δ_inf * Real.sqrt (N : ℝ) := by
    have h1 := mul_lt_mul_of_pos_left hT_lt_sqrt hΔ
    have h2 : Δ_inf * T = C * B := mul_div_cancel₀ (C * B) hΔ.ne'
    linarith
  have hdiv : (C * B) / Real.sqrt (N : ℝ) < Δ_inf := (div_lt_iff₀ hsqrt_pos).mpr hmul
  simpa [mul_div_assoc] using hdiv

end

/-! ## Exact Rational 4-Item, 3-Class Simplex-Constrained Reversal & Infinite-N Floor -/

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

def affExcessQ (q p : Fin 4 → Fin 3 → ℚ) (a b : Fin 2 → ℚ) : ℚ :=
  (∑ i : Fin 4, ∑ c : Fin 2, (a c + b c * cdfQ (q i) c - cdfQ (p i) c) ^ 2) / 8

def simplexValidAffQ (q : Fin 4 → Fin 3 → ℚ) (a b : Fin 2 → ℚ) : Prop :=
  ∀ i : Fin 4,
    0 ≤ a 0 + b 0 * cdfQ (q i) 0 ∧
    a 0 + b 0 * cdfQ (q i) 0 ≤ a 1 + b 1 * cdfQ (q i) 1 ∧
    a 1 + b 1 * cdfQ (q i) 1 ≤ 1

/-- Declaration 2: Every simplex-valid per-cutpoint affine CDF map on `qMeanW` (in fact, any map
respecting the simplex upper bound `F̃_1(0) ≤ 1`) has cutpoint-averaged excess nRPS at least
`77 / 3952`, strictly exceeding the unconstrained OLS floor `1 / 52 = 76 / 3952`. -/
theorem k3_simplex_constrained_cutpoint_affine_qMean_ge
    (a b : Fin 2 → ℚ)
    (hsimplex : simplexValidAffQ qMeanW a b) :
    (77 : ℚ) / 3952 ≤ affExcessQ qMeanW pStarW a b := by
  have h10 : a 1 + b 1 * (7 / 8 : ℚ) ≤ 1 := by
    have h := (hsimplex 0).2.2
    simpa [cdfQ, qMeanW, Fin.sum_univ_three] using h
  have hsum :
      affExcessQ qMeanW pStarW a b =
        ((a 0 + b 0 * (7 / 8) - 3 / 4) ^ 2 +
         (a 0 + b 0 * (5 / 8) - 1 / 4) ^ 2 +
         (a 0 + b 0 * (1 / 2) - 1 / 2) ^ 2 +
         (a 0 + b 0 * (1 / 4) - 0) ^ 2 +
         (a 1 + b 1 * (7 / 8) - 1) ^ 2 +
         (a 1 + b 1 * (5 / 8) - 1) ^ 2 +
         (a 1 + b 1 * (1 / 2) - 1 / 2) ^ 2 +
         (a 1 + b 1 * (1 / 4) - 1 / 2) ^ 2) / 8 := by
    simp [affExcessQ, cdfQ, qMeanW, pStarW, Fin.sum_univ_four, Fin.sum_univ_two, Fin.sum_univ_three]
    ring
  rw [hsum]
  set u : ℚ := 1 - (a 1 + b 1 * (7 / 8))
  have hu : 0 ≤ u := sub_nonneg.mpr h10
  have hcut0 :
      (a 0 + b 0 * (7 / 8) - 3 / 4) ^ 2 +
      (a 0 + b 0 * (5 / 8) - 1 / 4) ^ 2 +
      (a 0 + b 0 * (1 / 2) - 1 / 2) ^ 2 +
      (a 0 + b 0 * (1 / 4) - 0) ^ 2 - 1 / 13 =
      4 * (a 0 + (9 / 16) * b 0 - 3 / 8) ^ 2 + (13 / 64) * (b 0 - 14 / 13) ^ 2 := by
    ring
  have hcut1 :
      (a 1 + b 1 * (7 / 8) - 1) ^ 2 +
      (a 1 + b 1 * (5 / 8) - 1) ^ 2 +
      (a 1 + b 1 * (1 / 2) - 1 / 2) ^ 2 +
      (a 1 + b 1 * (1 / 4) - 1 / 2) ^ 2 - 3 / 38 =
      (19 / 32) * (b 1 - 16 / 19 + (40 / 19) * u) ^ 2 +
      (26 / 19) * u ^ 2 + (2 / 19) * u := by
    dsimp [u]
    ring
  nlinarith [sq_nonneg (a 0 + (9 / 16 : ℚ) * b 0 - 3 / 8),
    sq_nonneg (b 0 - (14 / 13 : ℚ)),
    sq_nonneg (b 1 - (16 / 19 : ℚ) + (40 / 19 : ℚ) * u),
    sq_nonneg u]

def aMeanOptQ : Fin 2 → ℚ := ![-3/13, 5/19]
def bMeanOptQ : Fin 2 → ℚ := ![14/13, 16/19]
def aCutWitQ : Fin 2 → ℚ := ![1/20, 1/20]
def bCutWitQ : Fin 2 → ℚ := ![9/10, 19/20]

/-- Declaration 3: Exact attainment of `77 / 3952` inside the probability simplex on `qMeanW`,
and strict reversal by a simplex-valid per-cutpoint affine map on `qCutW` (`2307 / 320000 < 3 / 320 < 1 / 52 < 77 / 3952`). -/
theorem k3_simplex_constrained_cutpoint_affine_attainment_and_reversal :
    simplexValidAffQ qMeanW aMeanOptQ bMeanOptQ ∧
    affExcessQ qMeanW pStarW aMeanOptQ bMeanOptQ = 77 / 3952 ∧
    simplexValidAffQ qCutW aCutWitQ bCutWitQ ∧
    affExcessQ qCutW pStarW aCutWitQ bCutWitQ = 2307 / 320000 ∧
    affExcessQ qCutW pStarW aCutWitQ bCutWitQ < rawExcessQ qCutW pStarW ∧
    rawExcessQ qCutW pStarW < (1 : ℚ) / 52 ∧
    (1 : ℚ) / 52 < affExcessQ qMeanW pStarW aMeanOptQ bMeanOptQ := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · intro i; fin_cases i <;>
      exact ⟨by norm_num [cdfQ, qMeanW, aMeanOptQ, bMeanOptQ, Fin.sum_univ_three],
             by norm_num [cdfQ, qMeanW, aMeanOptQ, bMeanOptQ, Fin.sum_univ_three],
             by norm_num [cdfQ, qMeanW, aMeanOptQ, bMeanOptQ, Fin.sum_univ_three]⟩
  · simp [affExcessQ, cdfQ, qMeanW, pStarW, aMeanOptQ, bMeanOptQ,
      Fin.sum_univ_four, Fin.sum_univ_two, Fin.sum_univ_three]
    norm_num
  · intro i; fin_cases i <;>
      exact ⟨by norm_num [cdfQ, qCutW, aCutWitQ, bCutWitQ, Fin.sum_univ_three],
             by norm_num [cdfQ, qCutW, aCutWitQ, bCutWitQ, Fin.sum_univ_three],
             by norm_num [cdfQ, qCutW, aCutWitQ, bCutWitQ, Fin.sum_univ_three]⟩
  · simp [affExcessQ, cdfQ, qCutW, pStarW, aCutWitQ, bCutWitQ,
      Fin.sum_univ_four, Fin.sum_univ_two, Fin.sum_univ_three]
    norm_num
  · simp [affExcessQ, rawExcessQ, cdfQ, qCutW, pStarW, aCutWitQ, bCutWitQ,
      Fin.sum_univ_four, Fin.sum_univ_two, Fin.sum_univ_three]
    norm_num
  · simp [rawExcessQ, cdfQ, qCutW, pStarW, Fin.sum_univ_four, Fin.sum_univ_two, Fin.sum_univ_three]
    norm_num
  · simp [affExcessQ, cdfQ, qMeanW, pStarW, aMeanOptQ, bMeanOptQ,
      Fin.sum_univ_four, Fin.sum_univ_two, Fin.sum_univ_three]
    norm_num

/-- Declaration 6: Even an infinite-sample oracle correlation selector (`N = ∞`, zero estimation
noise) uniquely selects `qMeanW` over `qCutW` (since `ρ_μ²(qMeanW) = 1 > ρ_μ²(qCutW)`, `cov > 0`,
and `StrictMono` means match `pStarW`), yet suffers a strictly positive constant deployed regret
floor `29 / 640` as-is and at least `799 / 79040` (vs raw `qCutW`) / `970171 / 79040000` (vs
simplex-recalibrated `qCutW`) after optimal simplex-valid per-cutpoint affine recalibration. -/
theorem oracle_corr_selector_infinite_sample_regret_floor :
    rhoSq4Q (muQ qCutW) (muQ pStarW) < rhoSq4Q (muQ qMeanW) (muQ pStarW) ∧
    rhoSq4Q (muQ qMeanW) (muQ pStarW) = 1 ∧
    0 < cov4Q (muQ qMeanW) (muQ pStarW) ∧
    StrictMono (muQ qMeanW) ∧
    StrictMono (muQ pStarW) ∧
    (muQ qCutW 2 < muQ qCutW 1 ∧ muQ pStarW 1 < muQ pStarW 2) ∧
    rawExcessQ qMeanW pStarW - rawExcessQ qCutW pStarW = 29 / 640 ∧
    (∀ a b : Fin 2 → ℚ, simplexValidAffQ qMeanW a b →
      (799 : ℚ) / 79040 ≤ affExcessQ qMeanW pStarW a b - rawExcessQ qCutW pStarW ∧
      (970171 : ℚ) / 79040000 ≤
        affExcessQ qMeanW pStarW a b - affExcessQ qCutW pStarW aCutWitQ bCutWitQ) := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · simp [rhoSq4Q, var4Q, cov4Q, mean4Q, muQ, qCutW, qMeanW, pStarW,
      Fin.sum_univ_four, Fin.sum_univ_three]
    norm_num
  · simp [rhoSq4Q, var4Q, cov4Q, mean4Q, muQ, qMeanW, pStarW,
      Fin.sum_univ_four, Fin.sum_univ_three]
    norm_num
  · simp [cov4Q, mean4Q, muQ, qMeanW, pStarW, Fin.sum_univ_four, Fin.sum_univ_three]
    norm_num
  · intro i j hij
    fin_cases i <;> fin_cases j <;> simp_all [muQ, qMeanW, Fin.sum_univ_three] <;> norm_num
  · intro i j hij
    fin_cases i <;> fin_cases j <;> simp_all [muQ, pStarW, Fin.sum_univ_three] <;> norm_num
  · constructor <;> (simp [muQ, qCutW, pStarW, Fin.sum_univ_three]; norm_num)
  · simp [rawExcessQ, cdfQ, qMeanW, qCutW, pStarW,
      Fin.sum_univ_four, Fin.sum_univ_two, Fin.sum_univ_three]
    norm_num
  · intro a b hs
    have hge := k3_simplex_constrained_cutpoint_affine_qMean_ge a b hs
    have hraw : rawExcessQ qCutW pStarW = 3 / 320 := by
      simp [rawExcessQ, cdfQ, qCutW, pStarW,
        Fin.sum_univ_four, Fin.sum_univ_two, Fin.sum_univ_three]
      norm_num
    have hwit : affExcessQ qCutW pStarW aCutWitQ bCutWitQ = 2307 / 320000 :=
      k3_simplex_constrained_cutpoint_affine_attainment_and_reversal.2.2.2.1
    constructor <;> linarith

end SimplexMonotoneSeparation131
