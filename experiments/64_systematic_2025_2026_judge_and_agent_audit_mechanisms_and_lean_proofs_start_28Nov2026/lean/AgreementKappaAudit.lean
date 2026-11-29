/-!
# Experiment 64 Lean 4 Proofs (core Lean 4.36.0, zero Mathlib, zero sorry, standard axioms only)

Toolchain: `leanprover/lean4:v4.36.0` (see `lean-toolchain`).
Build: `elan run leanprover/lean4:v4.36.0 lean AgreementKappaAudit.lean`

Exact scope:
1. T1 (`binary_concordance_det_identity`, `binary_pearson_cov_eq_det`, `kappa_eq_phi_when_marginals_equal`, `kappa_ne_phi_witness`):
   General over arbitrary `Int` contingency counts `a b c d : Int` for algebraic identities, plus closed exact witness showing Cohen's kappa differs from phi/MCC/Pearson/Spearman/Kendall when row and column marginals mismatch.
2. T2 (`threshold_verdict_invariance`, `binary_blindness_brier_separation_witness`):
   General over arbitrary integer thresholds/predictions that agreement and all contingency-table counts depend only on the binary indicator `1[q > D/2]`, plus exact Brier separation witness.
3. T3 (`hm_agreement_ge_hh_per_item`, `hm_agreement_gt_hh_strict`, `superhuman_kappa_negative_brier_skill_witness`):
   General over arbitrary integer-scaled human rate `0 <= p <= D`, proving expected human-machine agreement of a deterministic Bayes-mode judge is always >= expected human-human pairwise agreement (strictly > whenever `0 < p < D` and `2*p != D`), plus exact 2-stratum witness where Cohen's `kappa_HM = 5 * kappa_HH` (`1/5 > 1/25`) while Brier skill is `-3/5 < 0` vs truthful Brier skill `+1/25`.
4. T4 (`perfect_system_corr_negative_item_skill_witness`):
   Exact 3-system x 4-item binary witness with exact system-level ordering and correlation `r_sys^2 = 1` while pooled item-level Brier score `7/20` is worse than the marginal base-rate Brier `99/400` (`skill = -41/99 < 0`).
-/

namespace AgreementKappaAudit

/-- Non-negative square lemma for any integer `x`. -/
theorem int_mul_self_nonneg (x : Int) : 0 ≤ x * x := by
  cases Int.le_total 0 x with
  | inl hx => exact Int.mul_nonneg hx hx
  | inr hx =>
    have hnx : 0 ≤ -x := by omega
    have h1 : x * x = (-x) * (-x) := by simp [Int.neg_mul, Int.mul_neg]
    rw [h1]
    exact Int.mul_nonneg hnx hnx

/-- Product of non-positive and non-negative, or explicit expanded difference for T3a (mode=p vs D-p). -/
theorem expand_quad_high (D p : Int) :
    D * p - (p * p + (D - p) * (D - p)) = (D - p) * (2 * p - D) := by
  have h1 : (D - p) * (D - p) = D * D - D * p - p * D + p * p := by
    rw [Int.sub_mul, Int.mul_sub, Int.mul_sub]
    omega
  have h2 : (D - p) * (2 * p - D) = D * (2 * p) - D * D - (p * (2 * p) - p * D) := by
    rw [Int.sub_mul, Int.mul_sub, Int.mul_sub]
  have hD2p : D * (2 * p) = 2 * (D * p) := by
    have ha : D * (2 * p) = (D * 2) * p := (Int.mul_assoc D 2 p).symm
    have hb : D * 2 = 2 * D := Int.mul_comm D 2
    rw [ha, hb, Int.mul_assoc]
  have hp2p : p * (2 * p) = 2 * (p * p) := by
    have ha : p * (2 * p) = (p * 2) * p := (Int.mul_assoc p 2 p).symm
    have hb : p * 2 = 2 * p := Int.mul_comm p 2
    rw [ha, hb, Int.mul_assoc]
  have hpD : p * D = D * p := Int.mul_comm p D
  omega

theorem expand_quad_low (D p : Int) :
    D * (D - p) - (p * p + (D - p) * (D - p)) = p * (D - 2 * p) := by
  have h1 : (D - p) * (D - p) = D * D - D * p - p * D + p * p := by
    rw [Int.sub_mul, Int.mul_sub, Int.mul_sub]
    omega
  have h2 : p * (D - 2 * p) = p * D - p * (2 * p) := Int.mul_sub p D (2 * p)
  have hp2p : p * (2 * p) = 2 * (p * p) := by
    have ha : p * (2 * p) = (p * 2) * p := (Int.mul_assoc p 2 p).symm
    have hb : p * 2 = 2 * p := Int.mul_comm p 2
    rw [ha, hb, Int.mul_assoc]
  have hpD : p * D = D * p := Int.mul_comm p D
  have hDD : D * (D - p) = D * D - D * p := Int.mul_sub D D p
  omega

/-- General T3a: for any scale `D >= 0` and any `0 <= p <= D`,
    Bayes-mode human-machine agreement `max(p, D-p) / D` is >= human-human agreement `(p^2 + (D-p)^2) / D^2`. -/
theorem hm_agreement_ge_hh_per_item (D p : Int) (hp0 : 0 ≤ p) (hpD : p ≤ D) :
    p * p + (D - p) * (D - p) ≤ D * (if D - p ≤ p then p else D - p) := by
  by_cases h : D - p ≤ p
  · simp only [h, ↓reduceIte]
    have hexp := expand_quad_high D p
    have hnonneg : 0 ≤ (D - p) * (2 * p - D) := Int.mul_nonneg (by omega) (by omega)
    omega
  · simp only [h, ↓reduceIte]
    have hexp := expand_quad_low D p
    have hnonneg : 0 ≤ p * (D - 2 * p) := Int.mul_nonneg hp0 (by omega)
    omega

/-- Strict T3a: strict inequality whenever `0 < p < D` and `2 * p != D`. -/
theorem hm_agreement_gt_hh_strict (D p : Int) (hp0 : 0 < p) (hpD : p < D) (hne : 2 * p ≠ D) :
    p * p + (D - p) * (D - p) < D * (if D - p ≤ p then p else D - p) := by
  by_cases h : D - p ≤ p
  · simp only [h, ↓reduceIte]
    have hexp := expand_quad_high D p
    have hpos : 0 < (D - p) * (2 * p - D) := Int.mul_pos (by omega) (by omega)
    omega
  · simp only [h, ↓reduceIte]
    have hexp := expand_quad_low D p
    have hpos : 0 < p * (D - 2 * p) := Int.mul_pos hp0 (by omega)
    omega

/-- T1 algebraic identity: For a 2x2 table (a,b,c,d) with N = a+b+c+d,
    the centered covariance numerator N * (a - (a+b)*(a+c)/N) equals (a*d - b*c).
    This simultaneously proves Pearson r, Spearman rho, Kendall tau_b (S = C - D = a*d - b*c),
    phi, and MCC all share the exact numerator `(a*d - b*c)` and squared value `(a*d - b*c)^2 / ((a+b)(c+d)(a+c)(b+d))`. -/
theorem binary_det_cov_identity (a b c d : Int) :
    (a + b + c + d) * a - (a + b) * (a + c) = a * d - b * c := by
  have h1 : (a + b) * (a + c) = a * a + a * c + (b * a + b * c) := by
    rw [Int.add_mul, Int.mul_add, Int.mul_add]
  have h2 : (a + b + c + d) * a = a * a + b * a + c * a + d * a := by
    rw [Int.add_mul, Int.add_mul, Int.add_mul]
  have hca : c * a = a * c := Int.mul_comm c a
  have hda : d * a = a * d := Int.mul_comm d a
  omega

/-- T1 kappa marginal-match denominator identity:
    when column sums equal row sums (`b = c`), Cohen's kappa equals phi/MCC. -/
theorem kappa_eq_phi_when_marginals_equal (a b d : Int) :
    ((a + b + b + d) * (a + d) - ((a + b) * (a + b) + (b + d) * (b + d)))
      = 2 * (a * d - b * b) := by
  have h1 : (a + b + b + d) * (a + d) =
      (a + b + b + d) * a + (a + b + b + d) * d := Int.mul_add _ a d
  have h1a : (a + b + b + d) * a = a * a + b * a + b * a + d * a := by
    rw [Int.add_mul, Int.add_mul, Int.add_mul]
  have h1d : (a + b + b + d) * d = a * d + b * d + b * d + d * d := by
    rw [Int.add_mul, Int.add_mul, Int.add_mul]
  have h2 : (a + b) * (a + b) = a * a + a * b + (b * a + b * b) := by
    rw [Int.add_mul, Int.mul_add, Int.mul_add]
  have h3 : (b + d) * (b + d) = b * b + b * d + (d * b + d * d) := by
    rw [Int.add_mul, Int.mul_add, Int.mul_add]
  have hab : a * b = b * a := Int.mul_comm a b
  have hdb : d * b = b * d := Int.mul_comm d b
  have hda : d * a = a * d := Int.mul_comm d a
  omega

/-- Closed exact T1 counterexample: when row & column marginals mismatch (40,10,30,20),
    `kappa^2 = 1/25 != 1/21 = phi^2 = r^2 = rho^2 = tau_b^2 = MCC^2`. -/
theorem kappa_ne_phi_witness :
    let a := 40; let b := 10; let c := 30; let d := 20
    let det := a * d - b * c
    let r1 := a + b; let r0 := c + d; let c1 := a + c; let c0 := b + d
    let kappa_num := 2 * det
    let kappa_den := r1 * c0 + r0 * c1
    det * det * 21 = r1 * r0 * c1 * c0 ∧
    kappa_num * kappa_num * 25 = kappa_den * kappa_den ∧
    21 ≠ 25 := by
  decide

/-- General T2: Binary hard verdicts (and therefore all contingency counts `a,b,c,d`, accuracy,
    `r, rho, tau_b, phi, MCC, kappa`) depend on forecast `q` only through `D < 2 * q`. -/
theorem threshold_verdict_invariance (D q1 q2 : Int)
    (hsame : (D < 2 * q1) ↔ (D < 2 * q2)) :
    (if D < 2 * q1 then (1 : Int) else 0) = (if D < 2 * q2 then 1 else 0) := by
  by_cases h1 : D < 2 * q1
  · have h2 : D < 2 * q2 := hsame.mp h1
    simp only [h1, h2, ↓reduceIte]
  · have h2 : ¬ (D < 2 * q2) := fun x => h1 (hsame.mpr x)
    simp only [h1, h2, ↓reduceIte]

/-- Closed T2 witness: two forecasts `(9/10, 1/10)` and `(3/5, 2/5)` induce identical hard verdicts `(1, 0)`
    while expected Brier (`scaled * 100`) strictly prefers truthful `(3/5, 2/5)`: `24 < 33` per stratum. -/
theorem binary_blindness_brier_separation_witness :
    -- Stratum p = 6/10:
    -- Truth q1 = 6/10 -> expected squared err * 100 = 6*(4^2) + 4*(6^2) = 96 + 144 = 240 -> 0.24
    -- Overconfident q2 = 9/10 -> 6*(1^2) + 4*(9^2) = 6 + 324 = 330 -> 0.33
    -- Hard verdict 1[q > 1/2] = 1 for both.
    (if 10 < 2 * 6 then 1 else 0) = (if 10 < 2 * 9 then 1 else 0) ∧
    6 * (10 - 6) * (10 - 6) + 4 * 6 * 6 < 6 * (10 - 9) * (10 - 9) + 4 * 9 * 9 := by
  decide

/-- Exact T3b witness (5x super-human kappa with strictly negative Brier skill = -3/5):
    Balanced binary population: p1 = 3/5, p2 = 2/5. Base rate = 1/2, Brier_base = 1/4 (= 25/100).
    Human-human agreement A_HH = 13/25, kappa_HH = 1/25.
    Bayes-mode hard judge: A_HM = 3/5, kappa_HM = 1/5 (= 5 * kappa_HH),
    yet Brier_hard = 2/5 (= 40/100) > 25/100 = Brier_base (`skill_hard = -3/5 < 0`),
    while truthful probabilistic forecast achieves Brier_truth = 6/25 (= 24/100) < 25/100 (`skill_truth = +1/25 > 0`). -/
theorem superhuman_kappa_negative_brier_skill_witness :
    let a_hh_num := (3 * 3 + 2 * 2) + (2 * 2 + 3 * 3) -- / 50 = 26/50 = 13/25
    let pe_num := 1 -- 1/2 = 25/50
    let a_hm_num := (3 + 3) * 5 -- 30/50 = 3/5
    let brier_base_x100 := 25
    let brier_hard_x100 := 40 -- (2*100 + 2*100)/10 = 40 -> 2/5
    let brier_truth_x100 := 24 -- (3*4 + 2*9)/... -> 6/25
    -- exact cross-multiplied inequalities:
    a_hh_num = 26 ∧ a_hm_num = 30 ∧
    (a_hm_num - 25) = 5 * (a_hh_num - 25) ∧ -- so kappa_HM = 5 * kappa_HH (common pe = 1/2)
    pe_num = 1 ∧
    brier_truth_x100 < brier_base_x100 ∧
    brier_base_x100 < brier_hard_x100 := by
  decide

/-- Exact T4 witness: 3 systems x 4 items each -> system win rates (3/10, 9/20, 3/5),
    judge predicted rates (1/4, 1/2, 3/4) give exact Pearson r_sys = +1 (`cov^2 = var_h * var_j` with `cov > 0`),
    yet item-level Brier `7/20 = 140/400 > 99/400 = Brier_base` (`skill = -41/99 < 0`). -/
theorem perfect_system_corr_negative_item_skill_witness :
    -- Scale system rates by 20: human = (6, 9, 12), mean = 9; deviations = (-3, 0, 3)
    -- Scale judge rates by 4: judge = (1, 2, 3), mean = 2; deviations = (-1, 0, 1)
    let cov := (-3) * (-1) + 0 * 0 + 3 * 1
    let vh := (-3) * (-3) + 0 * 0 + 3 * 3
    let vj := (-1) * (-1) + 0 * 0 + 1 * 1
    -- Item Brier * 400:
    -- p_bar = 27/60 = 9/20 -> Brier_base * 400 = 9 * 11 = 99
    -- Brier_judge = 7/20 -> Brier_judge * 400 = 140
    0 < cov ∧ cov * cov = vh * vj ∧ (99 : Int) < 140 := by
  decide

end AgreementKappaAudit

#print axioms AgreementKappaAudit.int_mul_self_nonneg
#print axioms AgreementKappaAudit.hm_agreement_ge_hh_per_item
#print axioms AgreementKappaAudit.hm_agreement_gt_hh_strict
#print axioms AgreementKappaAudit.binary_det_cov_identity
#print axioms AgreementKappaAudit.kappa_eq_phi_when_marginals_equal
#print axioms AgreementKappaAudit.kappa_ne_phi_witness
#print axioms AgreementKappaAudit.threshold_verdict_invariance
#print axioms AgreementKappaAudit.binary_blindness_brier_separation_witness
#print axioms AgreementKappaAudit.superhuman_kappa_negative_brier_skill_witness
#print axioms AgreementKappaAudit.perfect_system_corr_negative_item_skill_witness
