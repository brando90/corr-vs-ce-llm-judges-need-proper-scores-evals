/-!
# Experiment 74 Lean 4 Proofs (core Lean 4.36.0, zero Mathlib, standard axioms only)

Toolchain: `leanprover/lean4:v4.36.0` (see `lean-toolchain`).
Build: `elan run leanprover/lean4:v4.36.0 lean -DwarningAsError=true experiments/74_coupled_mse_zero_all_moments_vs_antiproper_judge_mse_lean_start_30Nov2026/lean/MseMomentsAndJudgeAudit.lean`

Integer identities and their probability interpretations:
1. The coupled-table results use strictly positive integer weights and integer coordinates.
   For a nonempty table divide each sum by its positive total weight. Zero paired error
   gives equality on support, all integer-valued test expectations and all natural moments.
   The integer witness separates third moments at scale one; the rational family in
   `scaled_positive_mse_diff_third` keeps the human marginal fixed at every positive rational scale.
2. Independent draws use product counts. The per-item identities allow unequal positive
   masses after normalization. The multi-item bound uses a common positive count mass
   and positive item weights. Truth scores twice the variance bound. A point forecast
   attains it when the conditional mean is admissible; binary-label forecasts can tie.
3. Raw Brier risk is the sum of expected one-hot coordinate losses, with denominator
   D³ for nonnegative, equal-length count vectors of common positive mass D.
   Its excess is the squared distance between probabilities. Zero excess identifies the
   vector and all integer-valued test expectations on its category indices.
-/

namespace MseMomentsAndJudgeAudit

/-! ## Section 1: Coupled MSE = 0 forces all test functions and all moments to agree -/

def wTotal : List (Int × Int × Int) → Int
  | [] => 0
  | (w, _, _) :: t => w + wTotal t

def wSumX : List (Int × Int × Int) → Int
  | [] => 0
  | (w, x, _) :: t => w * x + wSumX t

def wSumY : List (Int × Int × Int) → Int
  | [] => 0
  | (w, _, y) :: t => w * y + wSumY t

def wSumXX : List (Int × Int × Int) → Int
  | [] => 0
  | (w, x, _) :: t => w * x * x + wSumXX t

def wSumYY : List (Int × Int × Int) → Int
  | [] => 0
  | (w, _, y) :: t => w * y * y + wSumYY t

def wSumXY : List (Int × Int × Int) → Int
  | [] => 0
  | (w, x, y) :: t => w * x * y + wSumXY t

def wSumSqDiff : List (Int × Int × Int) → Int
  | [] => 0
  | (w, x, y) :: t => w * (x - y) * (x - y) + wSumSqDiff t

def wExpectX (φ : Int → Int) : List (Int × Int × Int) → Int
  | [] => 0
  | (w, x, _) :: t => w * φ x + wExpectX φ t

def wExpectY (φ : Int → Int) : List (Int × Int × Int) → Int
  | [] => 0
  | (w, _, y) :: t => w * φ y + wExpectY φ t

def wMomentX (k : Nat) (L : List (Int × Int × Int)) : Int :=
  wExpectX (fun z => z ^ k) L

def wMomentY (k : Nat) (L : List (Int × Int × Int)) : Int :=
  wExpectY (fun z => z ^ k) L

def wEventX (A : Int → Bool) : List (Int × Int × Int) → Int
  | [] => 0
  | (w, x, _) :: t => (if A x then w else 0) + wEventX A t

def varNumX (L : List (Int × Int × Int)) : Int :=
  wTotal L * wSumXX L - wSumX L * wSumX L

def varNumY (L : List (Int × Int × Int)) : Int :=
  wTotal L * wSumYY L - wSumY L * wSumY L

def covNum (L : List (Int × Int × Int)) : Int :=
  wTotal L * wSumXY L - wSumX L * wSumY L

private theorem sq_nonneg (a : Int) : 0 ≤ a * a := by
  rcases Int.le_total 0 a with ha | ha
  · exact Int.mul_nonneg ha ha
  · have hna : 0 ≤ -a := Int.neg_nonneg.mpr ha
    have hm : 0 ≤ (-a) * (-a) := Int.mul_nonneg hna hna
    simpa [Int.neg_mul_neg] using hm

private theorem sq_sub_ring (a b : Int) :
    (a - b) * (a - b) = a * a - 2 * a * b + b * b := by
  rw [Int.sub_mul, Int.mul_sub, Int.mul_sub, Int.mul_comm b a]
  have h2 : 2 * a * b = a * b + a * b := by rw [Int.two_mul, Int.add_mul]
  omega

private theorem mul_pos_sq_eq_zero {w d : Int} (hw : 0 < w) (hm : w * d * d = 0) : d = 0 := by
  have hm' : w * (d * d) = 0 := by simpa [Int.mul_assoc] using hm
  rcases Int.mul_eq_zero.mp hm' with hw0 | hd2
  · omega
  · exact Int.mul_eq_zero.mp hd2 |>.elim id id

private theorem wSumSqDiff_nonneg (L : List (Int × Int × Int))
    (hw : ∀ p ∈ L, 0 < p.1) : 0 ≤ wSumSqDiff L := by
  induction L with
  | nil => simp [wSumSqDiff]
  | cons p t ih =>
    have hp : 0 < p.1 := hw p (by simp)
    have hrest : 0 ≤ wSumSqDiff t := ih (fun q hq => hw q (by simp [hq]))
    have hterm : 0 ≤ p.1 * (p.2.1 - p.2.2) * (p.2.1 - p.2.2) := by
      simpa [Int.mul_assoc] using Int.mul_nonneg (Int.le_of_lt hp) (sq_nonneg (p.2.1 - p.2.2))
    simpa [wSumSqDiff] using Int.add_nonneg hterm hrest

theorem mse_zero_iff_eq_on_support (L : List (Int × Int × Int))
    (hw : ∀ p ∈ L, 0 < p.1) :
    wSumSqDiff L = 0 ↔ ∀ p ∈ L, p.2.1 = p.2.2 := by
  induction L with
  | nil => simp [wSumSqDiff]
  | cons p t ih =>
    have hp : 0 < p.1 := hw p (by simp)
    have ht_nonneg : 0 ≤ wSumSqDiff t := wSumSqDiff_nonneg t (fun q hq => hw q (by simp [hq]))
    have hterm : 0 ≤ p.1 * (p.2.1 - p.2.2) * (p.2.1 - p.2.2) := by
      simpa [Int.mul_assoc] using Int.mul_nonneg (Int.le_of_lt hp) (sq_nonneg (p.2.1 - p.2.2))
    have ih' := ih (fun q hq => hw q (by simp [hq]))
    constructor
    · intro hsum q hq
      have hsplit : p.1 * (p.2.1 - p.2.2) * (p.2.1 - p.2.2) + wSumSqDiff t = 0 := by
        simpa [wSumSqDiff] using hsum
      have hhead0 : p.1 * (p.2.1 - p.2.2) * (p.2.1 - p.2.2) = 0 := by omega
      have htail0 : wSumSqDiff t = 0 := by omega
      rcases List.mem_cons.mp hq with rfl | hqt
      · have hd0 := mul_pos_sq_eq_zero hp hhead0
        omega
      · exact (ih'.mp htail0) q hqt
    · intro heq
      have hpeq : p.2.1 = p.2.2 := heq p (by simp)
      have htail : wSumSqDiff t = 0 := ih'.mpr (fun q hq => heq q (by simp [hq]))
      simp [wSumSqDiff, hpeq, htail]

/-- General finite-law theorem: coupled MSE = 0 locks down `E[phi(X)] = E[phi(Y)]`
    for EVERY test function `phi : Int -> Int`. -/
theorem mse_zero_implies_all_expectations_equal (L : List (Int × Int × Int))
    (hw : ∀ p ∈ L, 0 < p.1) (hmse : wSumSqDiff L = 0) (φ : Int → Int) :
    wExpectX φ L = wExpectY φ L := by
  have heq : ∀ p ∈ L, p.2.1 = p.2.2 := (mse_zero_iff_eq_on_support L hw).mp hmse
  clear hmse
  induction L with
  | nil => rfl
  | cons p t ih =>
    have hp : p.2.1 = p.2.2 := heq p (by simp)
    have hrest : wExpectX φ t = wExpectY φ t :=
      ih (fun q hq => hw q (by simp [hq])) (fun q hq => heq q (by simp [hq]))
    simp only [wExpectX, wExpectY, hp, hrest]

/-- General finite-law corollary: coupled MSE = 0 forces ALL moments `k : Nat` to agree. -/
theorem mse_zero_implies_all_moments_equal (L : List (Int × Int × Int))
    (hw : ∀ p ∈ L, 0 < p.1) (hmse : wSumSqDiff L = 0) (k : Nat) :
    wMomentX k L = wMomentY k L :=
  mse_zero_implies_all_expectations_equal L hw hmse (fun z => z ^ k)

/-- A nonconstant diagonal law of total mass 3 realizes the zero-MSE hypotheses. -/
example :
    let rows : List (Int × Int × Int) := [(2, -1, -1), (1, 2, 2)]
    wTotal rows = 3 ∧ (∀ r ∈ rows, 0 < r.1) ∧ wSumSqDiff rows = 0 := by
  decide

/-! ## Section 2: Matching positive MSE and joint second moments can leave third moments unidentified -/

private def mMass : List (Int × Int) → Int
  | [] => 0
  | (w, _) :: t => w + mMass t

private def mSum : List (Int × Int) → Int
  | [] => 0
  | (w, x) :: t => w * x + mSum t

private def mSum2 : List (Int × Int) → Int
  | [] => 0
  | (w, x) :: t => w * x * x + mSum2 t

private def mSum3 : List (Int × Int) → Int
  | [] => 0
  | (w, x) :: t => w * x * x * x + mSum3 t

/-- Witness: two distributions `P = {(3,-2),(6,0),(3,2)}` and `Q = {(8,-1),(4,2)}`
    share mass 12, mean 0 and variance 2; their third-moment numerators are 0 and 24. -/
theorem same_marginal_first_two_moments_diff_third_witness :
    let P : List (Int × Int) := [(3, -2), (6, 0), (3, 2)]
    let Q : List (Int × Int) := [(8, -1), (4, 2)]
    mMass P = 12 ∧ mMass Q = 12 ∧ mSum P = 0 ∧ mSum Q = 0 ∧
      mSum2 P = 24 ∧ mSum2 Q = 24 ∧ mSum3 P = 0 ∧ mSum3 Q = 24 := by
  decide

/-- Witness: two joint distributions `(X1, Y)` and `(X2, Y)` (`W = 24`) with identical `p_Y`,
    identical `E[X] = 0`, `Var(X) = 3`, `Cov(X, Y) = 1`, and identical POSITIVE `MSE = 2 > 0`,
    yet different 3rd moments (`0 != 48`, i.e., `E[X1^3]=0 != 2=E[X2^3]`) and different marginals. -/
theorem positive_mse_same_joint_second_moments_diff_third_witness (φ : Int → Int) :
    let L1 : List (Int × Int × Int) :=
      [(3, -3, -1), (6, -1, -1), (3, 1, -1), (3, -1, 1), (6, 1, 1), (3, 3, 1)]
    let L2 : List (Int × Int × Int) :=
      [(8, -2, -1), (4, 1, -1), (8, 0, 1), (4, 3, 1)]
    wExpectY φ L1 = wExpectY φ L2 ∧
      wTotal L1 = 24 ∧ wTotal L2 = 24 ∧
      wSumX L1 = 0 ∧ wSumX L2 = 0 ∧ wSumY L1 = 0 ∧ wSumY L2 = 0 ∧
      varNumX L1 = 3 * 24 ^ 2 ∧ varNumX L2 = 3 * 24 ^ 2 ∧
      varNumY L1 = 24 ^ 2 ∧ varNumY L2 = 24 ^ 2 ∧
      covNum L1 = 24 ^ 2 ∧ covNum L2 = 24 ^ 2 ∧
      wSumSqDiff L1 = 48 ∧ wSumSqDiff L2 = 48 ∧
      wMomentX 3 L1 = 0 ∧ wMomentX 3 L2 = 48 ∧
      wEventX (fun x => x == 1) L1 ≠ wEventX (fun x => x == 1) L2 := by
  constructor
  · simp only [wExpectY]
    omega
  · decide

/-- Joint expectation for the two fixed noise laws in Section 2. The outer
    average keeps Y uniform on {-1,1}; only the noise is multiplied by δ. -/
def scaledWitnessExpectation (asymmetric : Bool) (δ : Rat) (f : Rat → Rat → Rat) : Rat :=
  let row := fun (y : Rat) =>
    if asymmetric then 8 * f (y - δ) y + 4 * f (y + 2 * δ) y
    else 3 * f (y - 2 * δ) y + 6 * f y y + 3 * f (y + 2 * δ) y
  (row (-1) + row 1) / 24

/-- At every positive rational noise scale, the two finite laws have the
    same first and second joint moments and positive MSE but different third
    raw X moments. The common marginal of Y is fixed by the construction. -/
theorem scaled_positive_mse_diff_third
    (δ : Rat) (hδ : 0 < δ) :
    (∀ j : Bool,
      let E := scaledWitnessExpectation j δ
      E (fun x _ => x) = 0 ∧ E (fun _ y => y) = 0 ∧
      E (fun x _ => x ^ 2) = 1 + 2 * δ ^ 2 ∧ E (fun _ y => y ^ 2) = 1 ∧
      E (fun x y => x * y) = 1 ∧ E (fun x y => (x - y) ^ 2) = 2 * δ ^ 2) ∧
    0 < 2 * δ ^ 2 ∧
    scaledWitnessExpectation false δ (fun x _ => x ^ 3) = 0 ∧
    scaledWitnessExpectation true δ (fun x _ => x ^ 3) = 2 * δ ^ 3 ∧ 0 < 2 * δ ^ 3 := by
  have pos2 : 0 < δ * δ := Rat.mul_pos hδ hδ
  have pos3 : 0 < δ * δ * δ := Rat.mul_pos pos2 hδ
  constructor
  · intro j
    cases j <;> simp only [scaledWitnessExpectation, Bool.false_eq_true, ite_false, ite_true] <;> grind
  · simp only [scaledWitnessExpectation, Bool.false_eq_true, ite_false, ite_true]
    grind

/-! ## Section 3: Independent-draw judge MSE, its variance bound, a strict improvement and a tie -/

def dMass : List (Int × Int) → Int
  | [] => 0
  | (c, _) :: t => c + dMass t

def dSum1 : List (Int × Int) → Int
  | [] => 0
  | (c, v) :: t => c * v + dSum1 t

def dSum2 : List (Int × Int) → Int
  | [] => 0
  | (c, v) :: t => c * v * v + dSum2 t

def dVarNum (d : List (Int × Int)) : Int :=
  dMass d * dSum2 d - dSum1 d * dSum1 d

/-- Cleared independent-pair squared sum: `sum_{(qx,x)} sum_{(py,y)} qx * py * (x - y)^2`. -/
def indepSqSum (q p : List (Int × Int)) : Int :=
  match q with
  | [] => 0
  | (qx, x) :: qt =>
    let rowSum := p.foldr (fun (py, y) acc => qx * py * (x - y) * (x - y) + acc) 0
    rowSum + indepSqSum qt p

private theorem rowFold_expand (qx x : Int) (p : List (Int × Int)) :
    p.foldr (fun (py, y) acc => qx * py * (x - y) * (x - y) + acc) 0 =
      qx * (x * x * dMass p - 2 * x * dSum1 p + dSum2 p) := by
  induction p with
  | nil => simp [dMass, dSum1, dSum2]
  | cons hd tl ih =>
    rcases hd with ⟨py, y⟩
    simp only [List.foldr, dMass, dSum1, dSum2]
    rw [ih]
    have hxy : qx * py * (x - y) * (x - y) =
        qx * (x * x * py - 2 * x * (py * y) + py * y * y) := by
      have h1 : (x - y) * (x - y) = x * x - 2 * x * y + y * y := sq_sub_ring x y
      rw [Int.mul_assoc (qx * py), h1]
      rw [Int.mul_add, Int.mul_sub, Int.mul_add, Int.mul_sub]
      have a1 : qx * py * (x * x) = qx * (x * x * py) := by
        rw [Int.mul_assoc, Int.mul_comm py (x * x)]
      have a2 : qx * py * (2 * x * y) = qx * (2 * x * (py * y)) := by
        calc
          qx * py * (2 * x * y) = qx * (py * (2 * x * y)) := Int.mul_assoc qx py _
          _ = qx * ((py * (2 * x)) * y) := by rw [← Int.mul_assoc py (2 * x) y]
          _ = qx * (((2 * x) * py) * y) := by rw [Int.mul_comm py (2 * x)]
          _ = qx * (2 * x * (py * y)) := by rw [Int.mul_assoc (2 * x) py y]
      have a3 : qx * py * (y * y) = qx * (py * y * y) := by
        rw [Int.mul_assoc qx py (y * y), Int.mul_assoc py y y]
      rw [a1, a2, a3]
    rw [hxy]
    rw [← Int.mul_add qx]
    congr 1
    rw [Int.mul_add (x * x), Int.mul_add (2 * x)]
    omega

private theorem indepSqSum_expand (q p : List (Int × Int)) :
    indepSqSum q p = dSum2 q * dMass p - 2 * dSum1 q * dSum1 p + dMass q * dSum2 p := by
  induction q with
  | nil => simp [indepSqSum, dMass, dSum1, dSum2]
  | cons hd tl ih =>
    rcases hd with ⟨qx, x⟩
    simp only [indepSqSum, dMass, dSum1, dSum2]
    rw [rowFold_expand qx x p, ih]
    have hq1 : (qx * x + dSum1 tl) * dSum1 p = qx * x * dSum1 p + dSum1 tl * dSum1 p :=
      Int.add_mul (qx * x) (dSum1 tl) (dSum1 p)
    have hq2 : (qx * x * x + dSum2 tl) * dMass p = qx * x * x * dMass p + dSum2 tl * dMass p :=
      Int.add_mul (qx * x * x) (dSum2 tl) (dMass p)
    have hq3 : (qx + dMass tl) * dSum2 p = qx * dSum2 p + dMass tl * dSum2 p :=
      Int.add_mul qx (dMass tl) (dSum2 p)
    have h2 : 2 * (qx * x * dSum1 p + dSum1 tl * dSum1 p) =
        2 * (qx * x * dSum1 p) + 2 * (dSum1 tl * dSum1 p) := Int.mul_add 2 _ _
    have hc1 : qx * (x * x * dMass p - 2 * x * dSum1 p + dSum2 p) =
        qx * x * x * dMass p - 2 * (qx * x * dSum1 p) + qx * dSum2 p := by
      rw [Int.mul_add, Int.mul_sub]
      have ha : qx * (x * x * dMass p) = qx * x * x * dMass p := by
        rw [← Int.mul_assoc qx (x * x) (dMass p), ← Int.mul_assoc qx x x]
      have hb : qx * (2 * x * dSum1 p) = 2 * (qx * x * dSum1 p) := by
        calc
          qx * (2 * x * dSum1 p) = qx * ((2 * x) * dSum1 p) := rfl
          _ = (qx * (2 * x)) * dSum1 p := by rw [← Int.mul_assoc]
          _ = ((2 * x) * qx) * dSum1 p := by rw [Int.mul_comm qx (2 * x)]
          _ = ((2 * (x * qx)) * dSum1 p) := by rw [Int.mul_assoc 2 x qx]
          _ = 2 * (x * qx * dSum1 p) := by rw [Int.mul_assoc 2 (x * qx)]
          _ = 2 * (qx * x * dSum1 p) := by rw [Int.mul_comm x qx]
      rw [ha, hb]
    have hm2 : 2 * dSum1 tl * dSum1 p = 2 * (dSum1 tl * dSum1 p) := Int.mul_assoc 2 (dSum1 tl) (dSum1 p)
    have hm3 : 2 * (qx * x + dSum1 tl) * dSum1 p = 2 * ((qx * x + dSum1 tl) * dSum1 p) :=
      Int.mul_assoc 2 _ _
    rw [hc1, hq2, hq3, hm3, hq1, h2, hm2]
    omega

open Lean.Grind in
/-- Per-item exact independent-draw MSE decomposition (`E[(X-Y)^2] = (mu_q - mu_p)^2 + Var(q) + Var(p)`
    cleared by `M_q^2 * M_p^2`). -/
theorem item_indep_mse_decomp_general (q p : List (Int × Int)) :
    dMass q * dMass p * indepSqSum q p =
      (dMass p * dSum1 q - dMass q * dSum1 p) * (dMass p * dSum1 q - dMass q * dSum1 p) +
        dMass p * dMass p * dVarNum q +
        dMass q * dMass q * dVarNum p := by
  rw [indepSqSum_expand q p]
  simp only [dVarNum]
  grind

open Lean.Grind in
private theorem dVarNum_nonneg (d : List (Int × Int)) (hc : ∀ row ∈ d, 0 ≤ row.1) :
    0 ≤ dVarNum d := by
  induction d with
  | nil => simp [dVarNum, dMass, dSum1, dSum2]
  | cons hd tl ih =>
    rcases hd with ⟨c, v⟩
    have hc0 : 0 ≤ c := hc (c, v) (by simp)
    have htl_var : 0 ≤ dVarNum tl := ih (fun r hr => hc r (by simp [hr]))
    have hid :
        dVarNum ((c, v) :: tl) =
          dVarNum tl + c * (v * v * dMass tl - 2 * v * dSum1 tl + dSum2 tl) := by
      simp only [dVarNum, dMass, dSum1, dSum2]
      grind
    have hpoly : 0 ≤ v * v * dMass tl - 2 * v * dSum1 tl + dSum2 tl := by
      have hquad : ∀ l : List (Int × Int), (∀ r ∈ l, 0 ≤ r.1) →
          0 ≤ v * v * dMass l - 2 * v * dSum1 l + dSum2 l := by
        intro l hl
        induction l with
        | nil => simp [dMass, dSum1, dSum2]
        | cons x xs ihx =>
          rcases x with ⟨cx, vx⟩
          have hcx : 0 ≤ cx := hl (cx, vx) (by simp)
          have hxs := ihx (fun r hr => hl r (by simp [hr]))
          have hterm : 0 ≤ cx * (v - vx) * (v - vx) := by
            simpa [Int.mul_assoc] using Int.mul_nonneg hcx (sq_nonneg (v - vx))
          have hexp :
              (v * v * dMass ((cx, vx) :: xs) - 2 * v * dSum1 ((cx, vx) :: xs) +
                dSum2 ((cx, vx) :: xs)) =
              (v * v * dMass xs - 2 * v * dSum1 xs + dSum2 xs) + cx * (v - vx) * (v - vx) := by
            simp only [dMass, dSum1, dSum2]
            grind
          rw [hexp]
          exact Int.add_nonneg hxs hterm
      exact hquad tl (fun r hr => hc r (by simp [hr]))
    rw [hid]
    exact Int.add_nonneg htl_var (Int.mul_nonneg hc0 hpoly)

/-- Per-item judge MSE lower bound: every nonnegative judge distribution `q` incurs
    at least the human rating variance `Var(p)` (cleared by `M_q^2 * M_p^2`). -/
theorem item_indep_mse_ge_cond_var_general (q p : List (Int × Int))
    (hq : ∀ r ∈ q, 0 ≤ r.1) (_hp : ∀ r ∈ p, 0 ≤ r.1) :
    dMass q * dMass q * dVarNum p ≤ dMass q * dMass p * indepSqSum q p := by
  rw [item_indep_mse_decomp_general q p]
  have h1 : 0 ≤ (dMass p * dSum1 q - dMass q * dSum1 p) * (dMass p * dSum1 q - dMass q * dSum1 p) :=
    sq_nonneg _
  have h2 : 0 ≤ dMass p * dMass p * dVarNum q :=
    Int.mul_nonneg (sq_nonneg (dMass p)) (dVarNum_nonneg q hq)
  omega

/-- Divide by the square of the positive count mass to obtain the truthful risk. -/
theorem item_indep_mse_truthful_eq_twice_var_general (p : List (Int × Int)) :
    indepSqSum p p = 2 * dVarNum p := by
  rw [indepSqSum_expand p p]
  simp only [dVarNum]
  have hc : dSum2 p * dMass p = dMass p * dSum2 p := Int.mul_comm _ _
  have hm : 2 * dSum1 p * dSum1 p = 2 * (dSum1 p * dSum1 p) := Int.mul_assoc 2 _ _
  omega

/-- The squared error of a scalar forecast a/b, summed with human counts
    after multiplication by b² (take b > 0 for its probability interpretation). -/
def pointSqSumNum (p : List (Int × Int)) (a b : Int) : Int :=
  p.foldr (fun (c, y) acc => c * (a - b * y) ^ 2 + acc) 0

open Lean.Grind in
/-- For human mass M > 0 and b > 0, divide by M² b². The risk of a point
    forecast a/b is Var(p) + (a/b - mean(p))². Taking a = dSum1 p and b = M
    attains the floor if rational-valued forecasts are admissible. -/
theorem item_indep_mse_point_mass_general (p : List (Int × Int)) (a b : Int) :
    dMass p * pointSqSumNum p a b =
      b ^ 2 * dVarNum p + (a * dMass p - b * dSum1 p) ^ 2 := by
  have hexp : pointSqSumNum p a b =
      a ^ 2 * dMass p - 2 * a * b * dSum1 p + b ^ 2 * dSum2 p := by
    induction p with
    | nil => simp [pointSqSumNum, dMass, dSum1, dSum2]
    | cons h t ih =>
      rcases h with ⟨c, y⟩
      change c * (a - b * y) ^ 2 + pointSqSumNum t a b = _
      rw [ih]
      simp only [dMass, dSum1, dSum2]
      grind
  rw [hexp]
  simp only [dVarNum]
  grind

open Lean.Grind in
private theorem indepRow_point (c x : Int) (p : List (Int × Int)) :
    p.foldr (fun (n, y) acc => c * n * (x - y) * (x - y) + acc) 0 =
      c * pointSqSumNum p x 1 := by
  induction p with
  | nil => simp [pointSqSumNum]
  | cons h t ih =>
    rcases h with ⟨n, y⟩
    simp only [List.foldr, ih]
    change _ = c * (n * (x - 1 * y) ^ 2 + pointSqSumNum t x 1)
    grind

/-- On a fixed alphabet choose a feasible integer label z nearest the human mean.
    For nonnegative q counts, its point risk bounds q's independent-draw risk below.
    Equality holds exactly when each positive-count forecast label is as close as z.
    Positive judge mass and a human count law of positive mass M give risks
    after division by dMass q * M. The distances here are squared after scaling by M. -/
theorem grid_nearest_risk_and_equality (q p : List (Int × Int)) (z : Int)
    (hM : 0 < dMass p) (hq : ∀ r ∈ q, 0 ≤ r.1)
    (hnear : ∀ r ∈ q, 0 < r.1 →
      (z * dMass p - dSum1 p) ^ 2 ≤ (r.2 * dMass p - dSum1 p) ^ 2) :
    dMass q * pointSqSumNum p z 1 ≤ indepSqSum q p ∧
    (dMass q * pointSqSumNum p z 1 = indepSqSum q p ↔
      ∀ r ∈ q, 0 < r.1 → (r.2 * dMass p - dSum1 p) ^ 2 = (z * dMass p - dSum1 p) ^ 2) := by
  let cost := fun x => pointSqSumNum p x 1
  let dist := fun x => (x * dMass p - dSum1 p) ^ 2
  have hpoint (x : Int) : dMass p * cost x = dVarNum p + dist x := by
    simpa [cost, dist] using item_indep_mse_point_mass_general p x 1
  change dMass q * cost z ≤ indepSqSum q p ∧
    (dMass q * cost z = indepSqSum q p ↔ ∀ r ∈ q, 0 < r.1 → dist r.2 = dist z)
  induction q with
  | nil => simp [indepSqSum, dMass]
  | cons r t ih =>
    rcases r with ⟨c, x⟩
    have hc : 0 ≤ c := hq (c, x) (by simp)
    obtain ⟨hrest, hrestEq⟩ := ih
      (fun r hr => hq r (by simp [hr])) (fun r hr => hnear r (by simp [hr]))
    have hcost : 0 < c → cost z ≤ cost x := by
      intro hcpos
      have hd : dist z ≤ dist x := hnear (c, x) (by simp) hcpos
      apply Int.le_of_mul_le_mul_left _ hM
      rw [hpoint, hpoint]
      omega
    have hhead : c * cost z ≤ c * cost x := by
      by_cases hzero : c = 0
      · simp [hzero]
      · exact Int.mul_le_mul_of_nonneg_left (hcost (by omega)) hc
    simp only [dMass, indepSqSum, indepRow_point, Int.add_mul]
    change c * cost z + dMass t * cost z ≤ c * cost x + indepSqSum t p ∧
      (c * cost z + dMass t * cost z = c * cost x + indepSqSum t p ↔
        ∀ r ∈ (c, x) :: t, 0 < r.1 → dist r.2 = dist z)
    constructor
    · omega
    · constructor
      · intro heq r hr hrpos
        rcases List.mem_cons.mp hr with h | h
        · subst r
          change dist x = dist z
          have hprod : c * cost z = c * cost x := by omega
          have hcx : cost z = cost x := Int.eq_of_mul_eq_mul_left (by omega : c ≠ 0) hprod
          have hz := hpoint z
          rw [hcx, hpoint] at hz
          omega
        · exact (hrestEq.mp (by omega)) r h hrpos
      · intro heq
        have htail := hrestEq.mpr (fun r h => heq r (by simp [h]))
        have hprod : c * cost z = c * cost x := by
          by_cases hzero : c = 0
          · simp [hzero]
          · have hd : dist x = dist z := heq (c, x) (by simp) (by omega)
            have hcm : dMass p * cost z = dMass p * cost x := by rw [hpoint, hpoint, hd]
            rw [Int.eq_of_mul_eq_mul_left (by omega : dMass p ≠ 0) hcm]
        omega

/-- For the fair binary human law, any nonnegative binary counts a,b of positive total mass
    has independent-draw MSE 1/2, including the truthful forecast. -/
theorem binary_label_tie_witness (a b : Int) :
    indepSqSum [(a, 0), (b, 1)] [(1, 0), (1, 1)] = a + b := by
  simp [indepSqSum]

def totalItemCondVar (items : List (Int × List (Int × Int) × List (Int × Int))) : Int :=
  match items with
  | [] => 0
  | (u, _, p) :: t => u * dVarNum p + totalItemCondVar t

def totalItemIndepMseNum (items : List (Int × List (Int × Int) × List (Int × Int))) : Int :=
  match items with
  | [] => 0
  | (u, q, p) :: t => u * indepSqSum q p + totalItemIndepMseNum t

def totalItemTruthMseNum (items : List (Int × List (Int × Int) × List (Int × Int))) : Int :=
  match items with
  | [] => 0
  | (u, _, p) :: t => u * indepSqSum p p + totalItemTruthMseNum t

private theorem item_list_bound_aux
    (D : Int) (hD : 0 < D)
    (items : List (Int × List (Int × Int) × List (Int × Int)))
    (hu : ∀ it ∈ items, 0 < it.1)
    (hmq : ∀ it ∈ items, dMass it.2.1 = D)
    (hmp : ∀ it ∈ items, dMass it.2.2 = D)
    (hq : ∀ it ∈ items, ∀ r ∈ it.2.1, 0 ≤ r.1)
    (hp : ∀ it ∈ items, ∀ r ∈ it.2.2, 0 ≤ r.1) :
    totalItemCondVar items ≤ totalItemIndepMseNum items := by
  induction items with
  | nil => simp [totalItemCondVar, totalItemIndepMseNum]
  | cons it t ih =>
    rcases it with ⟨u, q, p⟩
    have hu0 : 0 < u := hu (u, q, p) (by simp)
    have hqM : dMass q = D := hmq (u, q, p) (by simp)
    have hpM : dMass p = D := hmp (u, q, p) (by simp)
    have hle_scaled := item_indep_mse_ge_cond_var_general q p
      (hq (u, q, p) (by simp)) (hp (u, q, p) (by simp))
    rw [hqM, hpM] at hle_scaled
    have hD2 : 0 < D * D := Int.mul_pos hD hD
    have hle_item : dVarNum p ≤ indepSqSum q p :=
      Int.le_of_mul_le_mul_left hle_scaled hD2
    have hle_u : u * dVarNum p ≤ u * indepSqSum q p :=
      Int.mul_le_mul_of_nonneg_left hle_item (Int.le_of_lt hu0)
    have hrest := ih
      (fun x hx => hu x (by simp [hx]))
      (fun x hx => hmq x (by simp [hx]))
      (fun x hx => hmp x (by simp [hx]))
      (fun x hx => hq x (by simp [hx]))
      (fun x hx => hp x (by simp [hx]))
    simp only [totalItemCondVar, totalItemIndepMseNum]
    exact Int.add_le_add hle_u hrest

private theorem item_list_truth_aux
    (items : List (Int × List (Int × Int) × List (Int × Int))) :
    totalItemTruthMseNum items = 2 * totalItemCondVar items := by
  induction items with
  | nil => simp [totalItemTruthMseNum, totalItemCondVar]
  | cons it t ih =>
    rcases it with ⟨u, _q, p⟩
    simp only [totalItemTruthMseNum, totalItemCondVar]
    rw [item_indep_mse_truthful_eq_twice_var_general p, ih]
    have ha : u * (2 * dVarNum p) = 2 * (u * dVarNum p) := by
      rw [← Int.mul_assoc, Int.mul_comm u 2, Int.mul_assoc]
    rw [ha, ← Int.mul_add]

/-- Multi-item bound and truthful risk: over any finite collection of items with positive
    item weights `u > 0`, nonnegative distributions of common denominator `D > 0`, and strictly
    positive average human rating variance `0 < totalItemCondVar`:
    1. EVERY judge `q` incurs strictly positive expected MSE (`0 < totalMse(q)`).
    2. `totalMse(q)` never falls below the conditional-variance floor (`totalCondVar <= totalMse(q)`).
    3. The truthful sampler scores twice this bound. Divide each total by (sum of u) * D².
    Attainment needs a permitted action at each mean. This statement does not assume attainment. -/
theorem sampled_judge_mse_strictly_antiproper_general
    (D : Int) (hD : 0 < D)
    (items : List (Int × List (Int × Int) × List (Int × Int)))
    (hu : ∀ it ∈ items, 0 < it.1)
    (hmq : ∀ it ∈ items, dMass it.2.1 = D)
    (hmp : ∀ it ∈ items, dMass it.2.2 = D)
    (hq : ∀ it ∈ items, ∀ r ∈ it.2.1, 0 ≤ r.1)
    (hp : ∀ it ∈ items, ∀ r ∈ it.2.2, 0 ≤ r.1)
    (hnoise : 0 < totalItemCondVar items) :
    0 < totalItemIndepMseNum items ∧
      totalItemCondVar items ≤ totalItemIndepMseNum items ∧
      totalItemTruthMseNum items = 2 * totalItemCondVar items ∧
      totalItemCondVar items < totalItemTruthMseNum items := by
  have hbound := item_list_bound_aux D hD items hu hmq hmp hq hp
  have htruth := item_list_truth_aux items
  omega

/-- Concrete two-item witness on `{0, 1, 2}` (`D = 2`): collapsed point mass at mean `1`
    beats truthful sampler (`4 < 8`, i.e., dividing by `2 * D^2 = 8` gives `1/2 < 1`). -/
theorem sampled_judge_mse_antiproper_concrete_witness :
    let p0 : List (Int × Int) := [(1, 0), (0, 1), (1, 2)]
    let p1 : List (Int × Int) := [(0, 0), (2, 1), (0, 2)]
    let qm : List (Int × Int) := [(0, 0), (2, 1), (0, 2)]
    let itemsPoint := [(1, qm, p0), (1, qm, p1)]
    let itemsTruth := [(1, p0, p0), (1, p1, p1)]
    totalItemIndepMseNum itemsPoint = 4 ∧
      totalItemIndepMseNum itemsTruth = 8 ∧
      totalItemCondVar itemsTruth = 4 ∧
      totalItemIndepMseNum itemsPoint < totalItemIndepMseNum itemsTruth := by
  decide

/-! ## Section 4: Brier excess = 0 locks down all conditional moments even when raw Brier > 0 -/

def sumIntList : List Int → Int
  | [] => 0
  | h :: t => h + sumIntList t

def sumSqDiffIntList : List Int → List Int → Int
  | [], [] => 0
  | a :: as, b :: bs => (a - b) * (a - b) + sumSqDiffIntList as bs
  | _, _ => 0

def expectNat (φ : Nat → Int) (k : Nat) : List Int → Int
  | [] => 0
  | h :: t => h * φ k + expectNat φ (k + 1) t

/-- Sum of the positive- and negative-label contributions for each one-hot
    coordinate. For a count vector p of mass D, divide by D³ to get expected Brier. -/
private def brierCountSum (D : Int) : List Int → List Int → Int
  | a :: as, b :: bs => b * (D - a) ^ 2 + (D - b) * a ^ 2 + brierCountSum D as bs
  | _, _ => 0

def expBrierNum (q p : List Int) : Int := brierCountSum (sumIntList p) q p

open Lean.Grind in
private theorem brierCountSum_decomp (D : Int) (q p : List Int) (hlen : q.length = p.length) :
    brierCountSum D q p =
      D * (sumSqDiffIntList q p + (p.map (fun b => b * (D - b))).sum) := by
  induction q generalizing p with
  | nil => cases p <;> simp_all [brierCountSum, sumSqDiffIntList]
  | cons a as ih =>
    cases p with
    | nil => simp at hlen
    | cons b bs =>
      have ht : as.length = bs.length := by simpa using hlen
      simp only [brierCountSum, sumSqDiffIntList, List.map_cons, List.sum_cons]
      rw [ih bs ht]
      grind

/-- For equal-length vectors with common positive mass D, division by D³ gives
    the probability-scale decomposition into squared probability error and the
    sum of indicator variances. The integer identity needs no sign assumptions. -/
theorem brier_raw_risk_decomp_general (q p : List Int) (hlen : q.length = p.length) :
    expBrierNum q p = sumIntList p *
      (sumSqDiffIntList q p + (p.map (fun b => b * (sumIntList p - b))).sum) :=
  brierCountSum_decomp (sumIntList p) q p hlen

private theorem sumSqDiffIntList_nonneg (q p : List Int) : 0 ≤ sumSqDiffIntList q p := by
  induction q generalizing p with
  | nil => cases p <;> simp [sumSqDiffIntList]
  | cons a as ih =>
    cases p with
    | nil => simp [sumSqDiffIntList]
    | cons b bs =>
      simpa [sumSqDiffIntList] using Int.add_nonneg (sq_nonneg (a - b)) (ih bs)

theorem brier_zero_excess_implies_all_cond_moments_equal
    (q p : List Int) (hlen : q.length = p.length) (hexcess : sumSqDiffIntList q p = 0)
    (φ : Nat → Int) :
    q = p ∧ expectNat φ 0 q = expectNat φ 0 p := by
  have heq : q = p := by
    induction q generalizing p with
    | nil =>
      cases p with
      | nil => rfl
      | cons _ _ => simp at hlen
    | cons a as ih =>
      cases p with
      | nil => simp at hlen
      | cons b bs =>
        have hlen' : as.length = bs.length := by simpa using hlen
        have hnn : 0 ≤ sumSqDiffIntList as bs := sumSqDiffIntList_nonneg as bs
        have hsq : 0 ≤ (a - b) * (a - b) := sq_nonneg (a - b)
        have hexp : (a - b) * (a - b) + sumSqDiffIntList as bs = 0 := by
          simpa [sumSqDiffIntList] using hexcess
        have hab0 : (a - b) * (a - b) = 0 := by omega
        have hrest0 : sumSqDiffIntList as bs = 0 := by omega
        have hab : a = b := by
          have := Int.mul_eq_zero.mp hab0 |>.elim id id
          omega
        rw [hab, ih bs hlen' hrest0]
  exact ⟨heq, by rw [heq]⟩

/-- Witness: under rater disagreement `p = [1, 0, 1]` (`D = 2`, raw Brier = `4 / 8 = 1/2 > 0`),
    gives a lower raw risk than the collapsed forecast `[0, 2, 0]` (4/8 versus 16/8). -/
theorem brier_positive_floor_yet_unique_witness :
    let p : List Int := [1, 0, 1]
    let qMean : List Int := [0, 2, 0]
    expBrierNum p p = 4 ∧ expBrierNum qMean p = 16 ∧ sumSqDiffIntList p p = 0 := by
  decide

end MseMomentsAndJudgeAudit

#print axioms MseMomentsAndJudgeAudit.mse_zero_iff_eq_on_support
#print axioms MseMomentsAndJudgeAudit.mse_zero_implies_all_expectations_equal
#print axioms MseMomentsAndJudgeAudit.mse_zero_implies_all_moments_equal
#print axioms MseMomentsAndJudgeAudit.same_marginal_first_two_moments_diff_third_witness
#print axioms MseMomentsAndJudgeAudit.positive_mse_same_joint_second_moments_diff_third_witness
#print axioms MseMomentsAndJudgeAudit.scaled_positive_mse_diff_third
#print axioms MseMomentsAndJudgeAudit.item_indep_mse_decomp_general
#print axioms MseMomentsAndJudgeAudit.item_indep_mse_ge_cond_var_general
#print axioms MseMomentsAndJudgeAudit.item_indep_mse_truthful_eq_twice_var_general
#print axioms MseMomentsAndJudgeAudit.item_indep_mse_point_mass_general
#print axioms MseMomentsAndJudgeAudit.grid_nearest_risk_and_equality
#print axioms MseMomentsAndJudgeAudit.binary_label_tie_witness
#print axioms MseMomentsAndJudgeAudit.sampled_judge_mse_strictly_antiproper_general
#print axioms MseMomentsAndJudgeAudit.sampled_judge_mse_antiproper_concrete_witness
#print axioms MseMomentsAndJudgeAudit.brier_raw_risk_decomp_general
#print axioms MseMomentsAndJudgeAudit.brier_zero_excess_implies_all_cond_moments_equal
#print axioms MseMomentsAndJudgeAudit.brier_positive_floor_yet_unique_witness
