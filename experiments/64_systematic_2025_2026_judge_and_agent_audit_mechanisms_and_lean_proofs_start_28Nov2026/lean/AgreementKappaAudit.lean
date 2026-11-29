/-!
# Experiment 64 Lean 4 Proofs (core Lean 4.36.0, zero Mathlib, zero sorry, standard axioms only)

Toolchain: `leanprover/lean4:v4.36.0` (see `lean-toolchain`).
Build: `elan run leanprover/lean4:v4.36.0 lean AgreementKappaAudit.lean`

Exact scope (9 public theorems, all audited by `#print axioms`):
1. T1 (`binary_det_cov_identity`, `kappa_eq_phi_when_marginals_equal`, `kappa_ne_phi_witness`):
   General over arbitrary `Int` contingency counts `a b c d : Int` for the 2x2 centered covariance-determinant identity and equal-marginal `kappa = phi` numerator/denominator reduction, plus closed witness showing `kappa^2 = 1/25 != 1/21 = phi^2` when row and column marginals mismatch (Spearman mid-rank `rho` and Kendall `tau_b` equality are checked in `scripts/check_math_numerics.py` over 500 tables).
2. T2 (`threshold_verdict_invariance`, `binary_blindness_brier_separation_witness`):
   General over arbitrary integer thresholds/predictions that binary verdicts `1[D < 2*q]` match whenever threshold side matches, plus explicit `itemBrierNum` witness comparing `p=6/10, q1=6/10, q2=9/10` (`240/1000 = 6/25 < 33/100 = 330/1000`).
3. T3 (`hm_agreement_ge_hh_per_item`, `hm_agreement_gt_hh_strict`, `superhuman_kappa_negative_brier_skill_witness`):
   General over arbitrary `0 <= p <= D`, proving Bayes-mode human-machine agreement `max(p, D-p)/D >= (p^2 + (D-p)^2)/D^2` (normalization requires `D > 0`; strict when `0 < p < D` and `2*p != D`), plus explicit `itemBrierNum` 2-stratum witness `(p1=6/10, p2=4/10)` derived from stratum probabilities where `kappa_HM = 5 * kappa_HH` (`1/5 > 1/25`) while hard-verdict Brier is strictly worse than base rate (`skill = -3/5 < 0`) and truthful Brier is strictly better (`skill = +1/25 > 0`).
4. T4 (`perfect_system_corr_negative_item_skill_witness`):
   Explicit 3-system x 4-item list (`12` items, `D=20`) computing system human/judge sums, `cov`, `vh`, `vj`, marginal `p_bar = 108/240 = 9/20`, base-rate Brier `99/400`, and `itemBrierNum` mean judge Brier `7/20` directly from the 12 item pairs (`r_sys^2 = 1`, `skill = -41/99 < 0`).
-/

namespace AgreementKappaAudit

/-- Expected binary Brier score scaled by `D^3` for ground-truth rate `p / D` and prediction `q / D`:
    `D^3 * ((p/D)*(1 - q/D)^2 + (1 - p/D)*(q/D)^2) = p*(D - q)^2 + (D - p)*q^2`. -/
def itemBrierNum (D p q : Int) : Int :=
  p * (D - q) * (D - q) + (D - p) * q * q

private theorem expand_quad_high (D p : Int) :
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

private theorem expand_quad_low (D p : Int) :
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

/-- General T3a proves the cross-multiplied agreement inequality for any integers `0 <= p <= D`. Dividing by `D^2` requires `D > 0`. -/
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

/-- T1 algebraic identity: For a 2x2 table `(a,b,c,d)` with `N = a+b+c+d`,
    centered covariance numerator `N * a - (a+b)*(a+c)` equals `a*d - b*c`. -/
theorem binary_det_cov_identity (a b c d : Int) :
    (a + b + c + d) * a - (a + b) * (a + c) = a * d - b * c := by
  have h1 : (a + b) * (a + c) = a * a + a * c + (b * a + b * c) := by
    rw [Int.add_mul, Int.mul_add, Int.mul_add]
  have h2 : (a + b + c + d) * a = a * a + b * a + c * a + d * a := by
    rw [Int.add_mul, Int.add_mul, Int.add_mul]
  have hca : c * a = a * c := Int.mul_comm c a
  have hda : d * a = a * d := Int.mul_comm d a
  omega

/-- T1 equal-marginal (`b = c`) Cohen's kappa numerator and denominator identities:
    with `N = a + 2*b + d`, row/col sums `s1 = a+b`, `s0 = b+d`,
    `N^2 * (p_o - p_e) = 2*(a*d - b^2)` and `N^2 * (1 - p_e) = 2*(a + b)*(b + d)`.
    Their quotient directly gives `kappa = (a*d - b^2) / ((a + b)*(b + d)) = phi` whenever `(a + b)*(b + d) != 0`. -/
theorem kappa_eq_phi_when_marginals_equal (a b d : Int) :
    ((a + b + b + d) * (a + d) - ((a + b) * (a + b) + (b + d) * (b + d)))
      = 2 * (a * d - b * b) ∧
    ((a + b + b + d) * (a + b + b + d) - ((a + b) * (a + b) + (b + d) * (b + d)))
      = 2 * (a + b) * (b + d) := by
  have h1 : (a + b + b + d) * (a + d) =
      (a + b + b + d) * a + (a + b + b + d) * d := Int.mul_add _ a d
  have h1a : (a + b + b + d) * a = a * a + b * a + b * a + d * a := by
    rw [Int.add_mul, Int.add_mul, Int.add_mul]
  have h1d : (a + b + b + d) * d = a * d + b * d + b * d + d * d := by
    rw [Int.add_mul, Int.add_mul, Int.add_mul]
  have hN : (a + b + b + d) = (a + b) + (b + d) := by omega
  have hsqN : ((a + b) + (b + d)) * ((a + b) + (b + d)) =
      (a + b) * (a + b) + (a + b) * (b + d) + ((b + d) * (a + b) + (b + d) * (b + d)) := by
    have hsq1 : (a + b) * ((a + b) + (b + d)) = (a + b) * (a + b) + (a + b) * (b + d) := Int.mul_add _ _ _
    have hsq2 : (b + d) * ((a + b) + (b + d)) = (b + d) * (a + b) + (b + d) * (b + d) := Int.mul_add _ _ _
    rw [Int.add_mul, hsq1, hsq2]
  have h2 : (a + b) * (a + b) = a * a + a * b + (b * a + b * b) := by
    rw [Int.add_mul, Int.mul_add, Int.mul_add]
  have h3 : (b + d) * (b + d) = b * b + b * d + (d * b + d * d) := by
    rw [Int.add_mul, Int.mul_add, Int.mul_add]
  have hcomm_s : (b + d) * (a + b) = (a + b) * (b + d) := Int.mul_comm (b + d) (a + b)
  have hmul2 : 2 * (a + b) * (b + d) = 2 * ((a + b) * (b + d)) := Int.mul_assoc 2 (a + b) (b + d)
  have hab : a * b = b * a := Int.mul_comm a b
  have hdb : d * b = b * d := Int.mul_comm d b
  have hda : d * a = a * d := Int.mul_comm d a
  constructor
  · omega
  · rw [hN, hsqN, hcomm_s, hmul2]
    omega

/-- Closed exact T1 witness: when row & column marginals mismatch `(40,10,30,20)`,
    cross-multiplied squared kappa and phi give `kappa^2 = 1/25 != 1/21 = phi^2`. -/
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

/-- General T2: binary hard verdicts depend on forecast `q` only through `D < 2 * q`. -/
theorem threshold_verdict_invariance (D q1 q2 : Int)
    (hsame : (D < 2 * q1) ↔ (D < 2 * q2)) :
    (if D < 2 * q1 then (1 : Int) else 0) = (if D < 2 * q2 then 1 else 0) := by
  by_cases h1 : D < 2 * q1
  · have h2 : D < 2 * q2 := hsame.mp h1
    simp only [h1, h2, ↓reduceIte]
  · have h2 : ¬ (D < 2 * q2) := fun x => h1 (hsame.mpr x)
    simp only [h1, h2, ↓reduceIte]

/-- Closed T2 witness via `itemBrierNum`: at `D=10`, `p=6/10`, forecasts `q1=6/10` and `q2=9/10`
    induce identical hard verdicts (`1`) while `itemBrierNum 10 6 6 = 240 < 330 = itemBrierNum 10 6 9`
    (`6/25 < 33/100`). -/
theorem binary_blindness_brier_separation_witness :
    let D := 10
    let p := 6
    let q1 := 6
    let q2 := 9
    (if D < 2 * q1 then (1 : Int) else 0) = (if D < 2 * q2 then 1 else 0) ∧
    itemBrierNum D p q1 = 240 ∧
    itemBrierNum D p q2 = 330 ∧
    itemBrierNum D p q1 < itemBrierNum D p q2 := by
  decide

/-- Exact T3b witness computed directly from stratum probabilities `p1 = 6/10 = 3/5`, `p2 = 4/10 = 2/5` (`D = 10`):
    Balanced population has `p_bar = (p1 + p2)/2 = 5/10 = 1/2`, `pe = 1/2`.
    Bayes-mode hard judge (`q_hard1 = 10`, `q_hard2 = 0`) achieves `A_HM = 3/5 > 13/25 = A_HH` and
    `kappa_HM = 1/5 = 5 * kappa_HH` (`kappa_HH = 1/25`), yet `itemBrierNum` proves
    `Brier_hard = 2/5 > 1/4 = Brier_base` (`skill_hard = -3/5 < 0`) while truthful
    `Brier_truth = 6/25 < 1/4 = Brier_base` (`skill_truth = +1/25 > 0`). -/
theorem superhuman_kappa_negative_brier_skill_witness :
    let D := 10
    let p1 := 6
    let p2 := 4
    let p_bar := (p1 + p2) / 2
    -- Pair agreements scaled by `2 * D^2 = 200`:
    let a_hh_200 := (p1 * p1 + (D - p1) * (D - p1)) + (p2 * p2 + (D - p2) * (D - p2))
    let pe_hh_200 := 2 * (p_bar * p_bar + (D - p_bar) * (D - p_bar))
    let qh1 := if D < 2 * p1 then D else 0
    let qh2 := if D < 2 * p2 then D else 0
    let a_hm_200 := D * (p1 + (D - p2))
    let pe_hm_200 := D * D
    -- Expected Brier across both strata scaled by `2 * D^3 = 2000`:
    let brier_base_2000 := 2 * itemBrierNum D p_bar p_bar
    let brier_hard_2000 := itemBrierNum D p1 qh1 + itemBrierNum D p2 qh2
    let brier_truth_2000 := itemBrierNum D p1 p1 + itemBrierNum D p2 p2
    qh1 = 10 ∧ qh2 = 0 ∧
    pe_hh_200 = 100 ∧ pe_hm_200 = 100 ∧
    a_hh_200 = 104 ∧ a_hm_200 = 120 ∧
    (a_hm_200 - pe_hm_200) = 5 * (a_hh_200 - pe_hh_200) ∧
    brier_truth_2000 = 480 ∧
    brier_base_2000 = 500 ∧
    brier_hard_2000 = 800 ∧
    brier_truth_2000 < brier_base_2000 ∧
    brier_base_2000 < brier_hard_2000 := by
  decide

/-- Exact T4 witness computed directly from 12 item `(p_num, q_num)` pairs at denominator `D = 20`:
    3 systems x 4 items yield system human rates `(3/10, 9/20, 3/5)` and judge rates `(1/4, 1/2, 3/4)`
    with exact `r_sys^2 = 1` and strict monotone agreement `h0 < h1 < h2` & `j0 < j1 < j2`,
    while pooled `itemBrierNum` mean `33600 / (12 * 20^3) = 7/20` strictly exceeds
    marginal base-rate Brier `(108/240)*(132/240) = 99/400` (`skill = -41/99 < 0`). -/
theorem perfect_system_corr_negative_item_skill_witness :
    let D := 20
    let sys0 : List (Int × Int) := [(12, 20), (12, 0), (0, 0), (0, 0)]
    let sys1 : List (Int × Int) := [(12, 20), (12, 20), (12, 0), (0, 0)]
    let sys2 : List (Int × Int) := [(12, 20), (12, 20), (12, 20), (12, 0)]
    let h0 := sys0.foldl (fun acc pq => acc + pq.1) 0
    let h1 := sys1.foldl (fun acc pq => acc + pq.1) 0
    let h2 := sys2.foldl (fun acc pq => acc + pq.1) 0
    let j0 := sys0.foldl (fun acc pq => acc + pq.2) 0
    let j1 := sys1.foldl (fun acc pq => acc + pq.2) 0
    let j2 := sys2.foldl (fun acc pq => acc + pq.2) 0
    let hm3 := h0 + h1 + h2
    let jm3 := j0 + j1 + j2
    let cov := (3 * h0 - hm3) * (3 * j0 - jm3) + (3 * h1 - hm3) * (3 * j1 - jm3) + (3 * h2 - hm3) * (3 * j2 - jm3)
    let vh := (3 * h0 - hm3) * (3 * h0 - hm3) + (3 * h1 - hm3) * (3 * h1 - hm3) + (3 * h2 - hm3) * (3 * h2 - hm3)
    let vj := (3 * j0 - jm3) * (3 * j0 - jm3) + (3 * j1 - jm3) * (3 * j1 - jm3) + (3 * j2 - jm3) * (3 * j2 - jm3)
    let allItems := sys0 ++ sys1 ++ sys2
    let nItems : Int := 12
    let pSum := allItems.foldl (fun acc pq => acc + pq.1) 0
    let judgeBrierScaled := allItems.foldl (fun acc pq => acc + itemBrierNum D pq.1 pq.2) 0
    -- Cross-multiplied Brier comparison (`mean_judge = judgeBrierScaled / (12*D^3)` vs
    -- `base = pSum*(12*D - pSum) / (12*D)^2`): multiply both sides by `12*D^2 * (12*D)` ->
    -- `12 * judgeBrierScaled` vs `D * pSum * (12 * D - pSum)`:
    let lhsJudge := nItems * judgeBrierScaled
    let rhsBase := D * pSum * (nItems * D - pSum)
    h0 < h1 ∧ h1 < h2 ∧
    j0 < j1 ∧ j1 < j2 ∧
    0 < cov ∧ cov * cov = vh * vj ∧
    lhsJudge = 403200 ∧
    rhsBase = 285120 ∧
    rhsBase < lhsJudge := by
  decide

end AgreementKappaAudit

#print axioms AgreementKappaAudit.hm_agreement_ge_hh_per_item
#print axioms AgreementKappaAudit.hm_agreement_gt_hh_strict
#print axioms AgreementKappaAudit.binary_det_cov_identity
#print axioms AgreementKappaAudit.kappa_eq_phi_when_marginals_equal
#print axioms AgreementKappaAudit.kappa_ne_phi_witness
#print axioms AgreementKappaAudit.threshold_verdict_invariance
#print axioms AgreementKappaAudit.binary_blindness_brier_separation_witness
#print axioms AgreementKappaAudit.superhuman_kappa_negative_brier_skill_witness
#print axioms AgreementKappaAudit.perfect_system_corr_negative_item_skill_witness
