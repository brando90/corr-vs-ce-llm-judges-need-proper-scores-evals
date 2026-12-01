/-!
# Experiment 79 (12-01-2026): general-K unbiasedness of the pair-disagreement Bayes-floor estimators

Core Lean 4.36.0, no Mathlib. Build: `~/.elan/bin/lean +v4.36.0 lean/LovoFloorUnbiased.lean`
(toolchain pinned in `lean/lean-toolchain`). Zero `sorry`; `#print axioms` at the end.

Ratings are natural numbers `0, ..., K-1`. A finite law is given by integer weights `w y` (probabilities
`w y / W` with `W = Σ w`), so every statement below covers every rational law after dividing by `W^2`
(or `W^m`); weights may even be negative, the identities are polynomial.

* `thr_sum_eq_dist`: for `y₁, y₂ < K`, the number of cumulative thresholds `r = 0, ..., K-2` on which
  exactly one of `y₁ ≤ r`, `y₂ ≤ r` holds equals `|y₁ - y₂|`, i.e.
  `½ Σ_r (1[y₁≤r](1-1[y₂≤r]) + (1-1[y₁≤r])1[y₂≤r]) = ½ |y₁ - y₂|` (PROTOCOL.md Section 7, first claim).
* `pair_expectation`: for any weights on `{0..K-1}`,
  `Σ_{y₁,y₂} w y₁ w y₂ |y₁ - y₂| = 2 Σ_{r<K-1} F r (W - F r)`, `F r = Σ_{y ≤ r} w y`.
  Divided by `2 (K-1) W²`: under independent draws `Y₁, Y₂ ~ p`, `E |Y₁-Y₂| / (2(K-1)) =
  (1/(K-1)) Σ_r F_p(r)(1 - F_p(r))`, the Bayes entropy of the normalized ranked probability score
  (nRPS) (PROTOCOL.md Section 7, second claim; any `K`, every rational law).
* `pair_sum_closed_form`: for `m` votes `v 0, ..., v (m-1)`, `Σ_{a,b} |v a - v b| = 2 Σ_r C r (m - C r)`,
  `C r = #{a : v a ≤ r}`; the diagonal terms vanish, so the average over ordered distinct pairs
  `Σ_{a≠b} |v a - v b| / (2(K-1) m(m-1))` equals `m/(m-1) · (1/(K-1)) Σ_r F̂(r)(1-F̂(r))`
  (the two expressions of PROTOCOL.md Section 4.1, item 2).
* `ustat_unbiased`: for `m ≥ 2` i.i.d. votes from the law `w`, the expectation of the sum over ordered
  distinct pairs `Σ_{a≠b} g(Y_a, Y_b)` of ANY pair function `g` is `m(m-1)` times the one-pair expectation.
  In weighted form: `Σ_{v ∈ [K]^m} (Π_a w (v a)) Σ_{a≠b} g (v a) (v b) = m (m-1) W^(m-2) Σ_{y₁,y₂} w y₁ w y₂ g y₁ y₂`.
  With `g = |·-·|` (nRPS) or `g = 1[· ≠ ·]` (Brier) and `pair_expectation` / `brier_pair_expectation`,
  the U-statistic floors of PROTOCOL.md Section 4.1 item 2 are unbiased for every `m ≥ 2`, `K ≥ 1`.
* `brier_pair_expectation`: `Σ_{y₁,y₂} w y₁ w y₂ 1[y₁ ≠ y₂] = W² - Σ_y (w y)²` (multiclass Brier floor).
-/

namespace Exp79

/-- `sumTo n f = f 0 + ... + f (n-1)`. -/
def sumTo : Nat → (Nat → Int) → Int
  | 0, _ => 0
  | n + 1, f => sumTo n f + f n

@[simp] theorem sumTo_zero (f : Nat → Int) : sumTo 0 f = 0 := rfl
@[simp] theorem sumTo_succ (n : Nat) (f : Nat → Int) : sumTo (n + 1) f = sumTo n f + f n := rfl

theorem sumTo_congr (n : Nat) (f g : Nat → Int) (h : ∀ i, i < n → f i = g i) : sumTo n f = sumTo n g := by
  induction n with
  | zero => rfl
  | succ k ih =>
    simp only [sumTo_succ]
    rw [ih (fun i hi => h i (by omega)), h k (by omega)]

theorem sumTo_add (n : Nat) (f g : Nat → Int) : sumTo n (fun i => f i + g i) = sumTo n f + sumTo n g := by
  induction n with
  | zero => rfl
  | succ k ih => simp only [sumTo_succ, ih]; omega

theorem sumTo_sub (n : Nat) (f g : Nat → Int) : sumTo n (fun i => f i - g i) = sumTo n f - sumTo n g := by
  induction n with
  | zero => rfl
  | succ k ih => simp only [sumTo_succ, ih]; omega

theorem sumTo_mul_left (n : Nat) (c : Int) (f : Nat → Int) : sumTo n (fun i => c * f i) = c * sumTo n f := by
  induction n with
  | zero => simp
  | succ k ih => simp only [sumTo_succ, ih]; grind

theorem sumTo_mul_right (n : Nat) (c : Int) (f : Nat → Int) : sumTo n (fun i => f i * c) = sumTo n f * c := by
  induction n with
  | zero => simp
  | succ k ih => simp only [sumTo_succ, ih]; grind

theorem sumTo_zero_fun (n : Nat) : sumTo n (fun _ => 0) = 0 := by
  induction n with
  | zero => rfl
  | succ k ih => simp [ih]

/-- Exchange of a finite double sum. -/
theorem sumTo_swap (n m : Nat) (f : Nat → Nat → Int) :
    sumTo n (fun i => sumTo m (fun j => f i j)) = sumTo m (fun j => sumTo n (fun i => f i j)) := by
  induction n with
  | zero => simp [sumTo_zero_fun]
  | succ k ih => simp only [sumTo_succ, ih, ← sumTo_add]

/-- A double sum of a product of a function of `i` and a function of `j` factorizes. -/
theorem sumTo_mul_sumTo (n m : Nat) (f g : Nat → Int) :
    sumTo n (fun i => sumTo m (fun j => f i * g j)) = sumTo n f * sumTo m g := by
  have : ∀ i, sumTo m (fun j => f i * g j) = f i * sumTo m g := fun i => sumTo_mul_left m (f i) g
  simp only [this]
  exact sumTo_mul_right n (sumTo m g) f

/-! ## Indicators and the per-threshold disagreement -/

/-- `1[y ≤ r]` as an integer. -/
def le_ind (y r : Nat) : Int := if y ≤ r then 1 else 0

/-- Exactly one of `y₁ ≤ r`, `y₂ ≤ r` holds: `1[y₁≤r](1-1[y₂≤r]) + (1-1[y₁≤r])1[y₂≤r]`. -/
def thrDis (y₁ y₂ r : Nat) : Int := le_ind y₁ r * (1 - le_ind y₂ r) + (1 - le_ind y₁ r) * le_ind y₂ r

/-- Counting lemma for any number `n` of thresholds. -/
theorem thr_count (n y₁ y₂ : Nat) :
    sumTo n (thrDis y₁ y₂) = ((min (max y₁ y₂) n : Nat) : Int) - ((min (min y₁ y₂) n : Nat) : Int) := by
  induction n with
  | zero => simp
  | succ k ih =>
    simp only [sumTo_succ, ih, thrDis, le_ind]
    by_cases h1 : y₁ ≤ k <;> by_cases h2 : y₂ ≤ k <;> simp [h1, h2] <;> omega

/-- **Pair identity.** For ratings `y₁, y₂ ∈ {0, ..., K-1}`, the thresholds `r = 0..K-2` on which exactly one of
the two cumulative indicators is 1 number exactly `|y₁ - y₂|`. Halving both sides gives the protocol's
`½ Σ_r (...) = ½ |y₁ - y₂|`. -/
theorem thr_sum_eq_dist (K y₁ y₂ : Nat) (h₁ : y₁ < K) (h₂ : y₂ < K) :
    sumTo (K - 1) (thrDis y₁ y₂) = ((y₁ : Int) - (y₂ : Int)).natAbs := by
  rw [thr_count]; omega

/-- Same statement, halved (the form written in PROTOCOL.md Section 7), over `Rat`. -/
theorem thr_half_eq_half_dist (K y₁ y₂ : Nat) (h₁ : y₁ < K) (h₂ : y₂ < K) :
    ((sumTo (K - 1) (thrDis y₁ y₂) : Int) : Rat) / 2 = ((((y₁ : Int) - (y₂ : Int)).natAbs : Int) : Rat) / 2 := by
  rw [thr_sum_eq_dist K y₁ y₂ h₁ h₂]

/-- Thresholds with the two indicators split into "both terms" form, pointwise. -/
theorem weighted_thr_split (a b : Int) (y₁ y₂ r : Nat) :
    a * b * thrDis y₁ y₂ r = (a * le_ind y₁ r) * (b * (1 - le_ind y₂ r)) + (a * (1 - le_ind y₁ r)) * (b * le_ind y₂ r) := by
  unfold thrDis; grind

/-! ## Weighted pair expectation over any finite index set

Items `i < n` carry weights `w i` and ratings `y i`; with `n = K, y = id` this is a law on `{0..K-1}`, with
`w = 1` and `y = v` it is an empirical panel of `n` votes. -/

/-- `F r = Σ_i w i 1[y i ≤ r]` (the unnormalized cumulative distribution). -/
def cdfW (n : Nat) (w : Nat → Int) (y : Nat → Nat) (r : Nat) : Int := sumTo n (fun i => w i * le_ind (y i) r)

theorem one_minus_cdf (n : Nat) (w : Nat → Int) (y : Nat → Nat) (r : Nat) :
    sumTo n (fun i => w i * (1 - le_ind (y i) r)) = sumTo n w - cdfW n w y r := by
  unfold cdfW
  rw [← sumTo_sub]
  apply sumTo_congr; intro i _; grind

/-- For one threshold: `Σ_i Σ_j w i w j thrDis(y i, y j, r) = 2 F r (W - F r)`. -/
theorem pair_one_threshold (n : Nat) (w : Nat → Int) (y : Nat → Nat) (r : Nat) :
    sumTo n (fun i => sumTo n (fun j => w i * w j * thrDis (y i) (y j) r))
      = 2 * (cdfW n w y r * (sumTo n w - cdfW n w y r)) := by
  have hsplit : ∀ i, sumTo n (fun j => w i * w j * thrDis (y i) (y j) r)
      = sumTo n (fun j => (w i * le_ind (y i) r) * (w j * (1 - le_ind (y j) r)))
        + sumTo n (fun j => (w i * (1 - le_ind (y i) r)) * (w j * le_ind (y j) r)) := by
    intro i
    rw [← sumTo_add]
    apply sumTo_congr; intro j _; exact weighted_thr_split (w i) (w j) (y i) (y j) r
  simp only [hsplit]
  rw [sumTo_add, sumTo_mul_sumTo, sumTo_mul_sumTo, one_minus_cdf]
  have h4 : sumTo n (fun i => w i * le_ind (y i) r) = cdfW n w y r := rfl
  rw [h4]
  grind

/-- **General pair expectation.** For ratings `y i < K` and any integer weights,
`Σ_i Σ_j w i w j |y i - y j| = 2 Σ_{r<K-1} F r (W - F r)`. -/
theorem pair_expectation_general (K n : Nat) (w : Nat → Int) (y : Nat → Nat) (hy : ∀ i, i < n → y i < K) :
    sumTo n (fun i => sumTo n (fun j => w i * w j * (((y i : Int) - (y j : Int)).natAbs : Int)))
      = 2 * sumTo (K - 1) (fun r => cdfW n w y r * (sumTo n w - cdfW n w y r)) := by
  have hin : ∀ i, i < n → sumTo n (fun j => w i * w j * (((y i : Int) - (y j : Int)).natAbs : Int))
      = sumTo n (fun j => sumTo (K - 1) (fun r => w i * w j * thrDis (y i) (y j) r)) := by
    intro i hi
    apply sumTo_congr; intro j hj
    rw [← thr_sum_eq_dist K (y i) (y j) (hy i hi) (hy j hj), sumTo_mul_left]
  rw [sumTo_congr n _ _ hin]
  have hsw : ∀ i, sumTo n (fun j => sumTo (K - 1) (fun r => w i * w j * thrDis (y i) (y j) r))
      = sumTo (K - 1) (fun r => sumTo n (fun j => w i * w j * thrDis (y i) (y j) r)) := fun i => sumTo_swap _ _ _
  simp only [hsw]
  rw [sumTo_swap]
  rw [← sumTo_mul_left]
  apply sumTo_congr; intro r _
  exact pair_one_threshold n w y r

/-- **nRPS Bayes floor, population form (any K, any rational law).** For a law on `{0..K-1}` with weights `w`,
`Σ_{y₁<K} Σ_{y₂<K} w y₁ w y₂ |y₁ - y₂| = 2 Σ_{r<K-1} F r (W - F r)`, `F r = Σ_{y≤r} w y`, `W = Σ w`.
Dividing by `2 (K-1) W²` (W > 0): `E|Y₁ - Y₂| / (2(K-1)) = (1/(K-1)) Σ_r F_p(r) (1 - F_p(r))`. -/
theorem pair_expectation (K : Nat) (w : Nat → Int) :
    sumTo K (fun y₁ => sumTo K (fun y₂ => w y₁ * w y₂ * (((y₁ : Int) - (y₂ : Int)).natAbs : Int)))
      = 2 * sumTo (K - 1) (fun r => cdfW K w id r * (sumTo K w - cdfW K w id r)) :=
  pair_expectation_general K K w id (fun _ h => h)

/-- `cdfW K w id r` is the plain cumulative sum `Σ_{y ≤ r, y < K} w y`. -/
theorem cdfW_id (K : Nat) (w : Nat → Int) (r : Nat) :
    cdfW K w id r = sumTo K (fun y => if y ≤ r then w y else 0) := by
  unfold cdfW; apply sumTo_congr; intro i _; simp [le_ind]; split <;> simp

theorem sumTo_one (m : Nat) : sumTo m (fun _ => (1 : Int)) = (m : Int) := by
  induction m with
  | zero => rfl
  | succ k ih => simp only [sumTo_succ, ih]; omega

/-- **Empirical panel closed form.** For `m` votes `v a < K`, `Σ_{a,b} |v a - v b| = 2 Σ_r C r (m - C r)` with
`C r = #{a : v a ≤ r}`. Diagonal terms are zero, so this is also the sum over ordered distinct pairs. -/
theorem pair_sum_closed_form (K m : Nat) (v : Nat → Nat) (hv : ∀ a, a < m → v a < K) :
    sumTo m (fun a => sumTo m (fun b => (((v a : Int) - (v b : Int)).natAbs : Int)))
      = 2 * sumTo (K - 1) (fun r => cdfW m (fun _ => 1) v r * (m - cdfW m (fun _ => 1) v r)) := by
  have h := pair_expectation_general K m (fun _ => 1) v hv
  rw [sumTo_one] at h
  rw [← h]
  apply sumTo_congr; intro a _; apply sumTo_congr; intro b _; simp

/-- The diagonal of the pair sum vanishes: `|v a - v a| = 0`. -/
theorem diag_zero (v : Nat → Nat) (a : Nat) : (((v a : Int) - (v a : Int)).natAbs : Int) = 0 := by simp

/-! ## Multiclass Brier floor: pair disagreement -/

def neqInd (y₁ y₂ : Nat) : Int := if y₁ = y₂ then 0 else 1

theorem brier_pair_expectation (K : Nat) (w : Nat → Int) :
    sumTo K (fun y₁ => sumTo K (fun y₂ => w y₁ * w y₂ * neqInd y₁ y₂))
      = sumTo K w * sumTo K w - sumTo K (fun y => w y * w y) := by
  -- Σ_{y₁} Σ_{y₂} w₁ w₂ (1 - 1[y₁ = y₂]) = W² - Σ_y w_y²
  have hrow : ∀ y₁, y₁ < K → sumTo K (fun y₂ => w y₁ * w y₂ * neqInd y₁ y₂)
      = w y₁ * sumTo K w - w y₁ * w y₁ := by
    intro y₁ hy
    have key : ∀ n, sumTo n (fun y₂ => w y₁ * w y₂ * neqInd y₁ y₂)
        = w y₁ * sumTo n w - (if y₁ < n then w y₁ * w y₁ else 0) := by
      intro n
      induction n with
      | zero => simp
      | succ k ih =>
        simp only [sumTo_succ]
        rw [ih]
        by_cases hk : y₁ = k
        · subst hk
          have e1 : neqInd y₁ y₁ = 0 := by simp [neqInd]
          have e2 : (if y₁ < y₁ then w y₁ * w y₁ else 0) = 0 := by simp
          have e3 : (if y₁ < y₁ + 1 then w y₁ * w y₁ else 0) = w y₁ * w y₁ := by simp
          rw [e1, e2, e3]; grind
        · have e1 : neqInd y₁ k = 1 := by simp [neqInd, hk]
          rw [e1]
          by_cases hlt : y₁ < k
          · have e2 : (if y₁ < k then w y₁ * w y₁ else 0) = w y₁ * w y₁ := by simp [hlt]
            have e3 : (if y₁ < k + 1 then w y₁ * w y₁ else 0) = w y₁ * w y₁ := by simp; omega
            rw [e2, e3]; grind
          · have e2 : (if y₁ < k then w y₁ * w y₁ else 0) = 0 := by simp [hlt]
            have e3 : (if y₁ < k + 1 then w y₁ * w y₁ else 0) = 0 := by simp; omega
            rw [e2, e3]; grind
    rw [key K]; simp [hy]
  rw [sumTo_congr K _ _ hrow, sumTo_sub, sumTo_mul_right]

/-! ## U-statistic unbiasedness for `m` i.i.d. votes

`sumVec K m f` sums `f` over all vote lists of length `m` with entries in `{0..K-1}`; `prodW w l` is the
product of the weights of the list entries, so `sumVec K m (fun l => prodW w l * X l)` is `W^m` times the
expectation of `X` under `m` i.i.d. votes from the law `w / W`. -/

def sumVec (K : Nat) : Nat → (List Nat → Int) → Int
  | 0, f => f []
  | m + 1, f => sumTo K (fun y => sumVec K m (fun l => f (y :: l)))

def prodW (w : Nat → Int) : List Nat → Int
  | [] => 1
  | y :: l => w y * prodW w l

/-- Sum over all ordered pairs of distinct POSITIONS of `g (l[a]) (l[b])`. -/
def pairSum (g : Nat → Nat → Int) : List Nat → Int
  | [] => 0
  | y :: l => pairSum g l + (l.map (fun z => g y z + g z y)).foldr (· + ·) 0

/-- `Σ_{z ∈ l} h z`. -/
def listSum (h : Nat → Int) (l : List Nat) : Int := (l.map h).foldr (· + ·) 0

theorem listSum_cons (h : Nat → Int) (y : Nat) (l : List Nat) : listSum h (y :: l) = h y + listSum h l := rfl

theorem pairSum_cons (g : Nat → Nat → Int) (y : Nat) (l : List Nat) :
    pairSum g (y :: l) = pairSum g l + listSum (fun z => g y z + g z y) l := rfl

theorem sumVec_add (K m : Nat) (f g : List Nat → Int) :
    sumVec K m (fun l => f l + g l) = sumVec K m f + sumVec K m g := by
  induction m generalizing f g with
  | zero => rfl
  | succ k ih =>
    simp only [sumVec]
    rw [← sumTo_add]
    apply sumTo_congr; intro y _; exact ih _ _

theorem sumVec_mul_left (K m : Nat) (c : Int) (f : List Nat → Int) :
    sumVec K m (fun l => c * f l) = c * sumVec K m f := by
  induction m generalizing f with
  | zero => rfl
  | succ k ih =>
    simp only [sumVec]
    rw [← sumTo_mul_left]
    apply sumTo_congr; intro y _; exact ih _

theorem sumVec_congr (K m : Nat) (f g : List Nat → Int) (h : ∀ l, f l = g l) : sumVec K m f = sumVec K m g := by
  have : f = g := funext h
  rw [this]

/-- Total mass: `Σ_l Π w = W^m`. -/
theorem sumVec_prod (K m : Nat) (w : Nat → Int) : sumVec K m (fun l => prodW w l) = (sumTo K w) ^ m := by
  induction m with
  | zero => simp [sumVec, prodW]
  | succ k ih =>
    simp only [sumVec, prodW]
    have : ∀ y, sumVec K k (fun l => w y * prodW w l) = w y * (sumTo K w) ^ k := by
      intro y; rw [sumVec_mul_left, ih]
    simp only [this]
    rw [sumTo_mul_right, Int.pow_succ]; grind

theorem sumVec_succ (K m : Nat) (f : List Nat → Int) :
    sumVec K (m + 1) f = sumTo K (fun y => sumVec K m (fun l => f (y :: l))) := rfl

/-- First moment: `Σ_l (Π w) · Σ_{z∈l} h z = (m+1) W^m Σ_y w y h y` over lists of length `m+1`. -/
theorem sumVec_prod_listSum (K m : Nat) (w h : Nat → Int) :
    sumVec K (m + 1) (fun l => prodW w l * listSum h l)
      = ((m + 1 : Nat) : Int) * (sumTo K w) ^ m * sumTo K (fun y => w y * h y) := by
  induction m with
  | zero =>
    rw [sumVec_succ]
    have e : ∀ y, sumVec K 0 (fun l => prodW w (y :: l) * listSum h (y :: l)) = w y * h y := by
      intro y; simp [sumVec, prodW, listSum]
    simp only [e]; simp
  | succ k ih =>
    rw [sumVec_succ K (k + 1)]
    have e : ∀ y, sumVec K (k + 1) (fun l => prodW w (y :: l) * listSum h (y :: l))
        = (w y * h y) * (sumTo K w) ^ (k + 1)
          + w y * (((k + 1 : Nat) : Int) * (sumTo K w) ^ k * sumTo K (fun y => w y * h y)) := by
      intro y
      have hl : ∀ l, prodW w (y :: l) * listSum h (y :: l) = (w y * h y) * prodW w l + w y * (prodW w l * listSum h l) := by
        intro l; simp only [prodW, listSum_cons]; grind
      rw [sumVec_congr K (k + 1) _ _ hl, sumVec_add, sumVec_mul_left, sumVec_mul_left, sumVec_prod, ih]
    simp only [e]
    rw [sumTo_add, sumTo_mul_right, sumTo_mul_right, Int.pow_succ]
    push_cast; grind

/-- `Σ_y Σ_z w y w z (g y z + g z y) = 2 Σ_y Σ_z w y w z g y z`. -/
theorem sym_pair (K : Nat) (w : Nat → Int) (g : Nat → Nat → Int) :
    sumTo K (fun y => sumTo K (fun z => w y * w z * (g y z + g z y)))
      = 2 * sumTo K (fun y₁ => sumTo K (fun y₂ => w y₁ * w y₂ * g y₁ y₂)) := by
  have e : ∀ y, sumTo K (fun z => w y * w z * (g y z + g z y))
      = sumTo K (fun z => w y * w z * g y z) + sumTo K (fun z => w z * w y * g z y) := by
    intro y; rw [← sumTo_add]; apply sumTo_congr; intro z _; grind
  simp only [e]
  rw [sumTo_add, sumTo_swap K K (fun y z => w z * w y * g z y)]
  grind

/-- **U-statistic unbiasedness (any pair function `g`, any number of categories, `m + 2 ≥ 2` votes).**
Summing over every list of `m + 2` votes in `{0..K-1}` with weight `Π_a w (v a)` (i.e. `W^(m+2)` times the
expectation under i.i.d. votes from the law `w / W`), the sum over ordered pairs of distinct positions of
`g (v a) (v b)` equals `(m+2)(m+1) W^m Σ_{y₁,y₂} w y₁ w y₂ g y₁ y₂`. Dividing by `(m+2)(m+1) W^(m+2)`:
the average over distinct ordered pairs has expectation `E g(Y₁, Y₂)`, the one-pair expectation. -/
theorem ustat_unbiased (K m : Nat) (w : Nat → Int) (g : Nat → Nat → Int) :
    sumVec K (m + 2) (fun l => prodW w l * pairSum g l)
      = ((m + 2 : Nat) : Int) * ((m + 1 : Nat) : Int) * (sumTo K w) ^ m
          * sumTo K (fun y₁ => sumTo K (fun y₂ => w y₁ * w y₂ * g y₁ y₂)) := by
  induction m with
  | zero =>
    rw [show (0 + 2 : Nat) = 0 + 1 + 1 from rfl, sumVec_succ K (0 + 1)]
    have e : ∀ y, sumVec K (0 + 1) (fun l => prodW w (y :: l) * pairSum g (y :: l))
        = sumTo K (fun z => w y * w z * (g y z + g z y)) := by
      intro y; rw [sumVec_succ]; apply sumTo_congr; intro z _
      simp [sumVec, prodW, pairSum]
    simp only [e]
    rw [sym_pair]; simp
  | succ k ih =>
    rw [show k + 1 + 2 = (k + 2) + 1 by omega, sumVec_succ K (k + 2)]
    have hfm := sumVec_prod_listSum K (k + 1) w
    rw [show k + 1 + 1 = k + 2 by omega] at hfm
    have e : ∀ y, sumVec K (k + 2) (fun l => prodW w (y :: l) * pairSum g (y :: l))
        = w y * (((k + 2 : Nat) : Int) * ((k + 1 : Nat) : Int) * (sumTo K w) ^ k
              * sumTo K (fun y₁ => sumTo K (fun y₂ => w y₁ * w y₂ * g y₁ y₂)))
          + ((k + 2 : Nat) : Int) * (sumTo K w) ^ (k + 1) * sumTo K (fun z => w y * w z * (g y z + g z y)) := by
      intro y
      have hl : ∀ l, prodW w (y :: l) * pairSum g (y :: l)
          = w y * (prodW w l * pairSum g l) + w y * (prodW w l * listSum (fun z => g y z + g z y) l) := by
        intro l; simp only [prodW, pairSum_cons]; grind
      rw [sumVec_congr K (k + 2) _ _ hl, sumVec_add, sumVec_mul_left, sumVec_mul_left, ih, hfm]
      have hm : sumTo K (fun z => w y * w z * (g y z + g z y)) = w y * sumTo K (fun z => w z * (g y z + g z y)) := by
        rw [← sumTo_mul_left]; apply sumTo_congr; intro z _; grind
      rw [hm]; grind
    simp only [e]
    rw [sumTo_add, sumTo_mul_right, sumTo_mul_left, sym_pair, Int.pow_succ]
    push_cast; grind

/-- nRPS floor: with `g y₁ y₂ = |y₁ - y₂|`, the U-statistic numerator has expectation
`(m+2)(m+1) W^m · 2 Σ_r F r (W - F r)`; dividing by `2 (K-1) (m+2)(m+1) W^(m+2)` gives
`E[Ĥ_nRPS] = (1/(K-1)) Σ_r F_p(r)(1 - F_p(r))`, the population nRPS Bayes floor, for every `K` and `m ≥ 2`. -/
theorem nrps_floor_unbiased (K m : Nat) (w : Nat → Int) :
    sumVec K (m + 2) (fun l => prodW w l * pairSum (fun a b => (((a : Int) - (b : Int)).natAbs : Int)) l)
      = ((m + 2 : Nat) : Int) * ((m + 1 : Nat) : Int) * (sumTo K w) ^ m
          * (2 * sumTo (K - 1) (fun r => cdfW K w id r * (sumTo K w - cdfW K w id r))) := by
  rw [ustat_unbiased, ← pair_expectation]

/-- Brier floor: with `g = 1[· ≠ ·]`, `E[Ĥ_Brier] = 1 - Σ_y p_y²` for every `K` and `m ≥ 2`
(multiply out: numerator `(m+2)(m+1) W^m (W² - Σ w²)`). -/
theorem brier_floor_unbiased (K m : Nat) (w : Nat → Int) :
    sumVec K (m + 2) (fun l => prodW w l * pairSum neqInd l)
      = ((m + 2 : Nat) : Int) * ((m + 1 : Nat) : Int) * (sumTo K w) ^ m
          * (sumTo K w * sumTo K w - sumTo K (fun y => w y * w y)) := by
  rw [ustat_unbiased, brier_pair_expectation]

/-! ## Concrete instances (the hypotheses can hold; closed by kernel evaluation) -/

/-- UNT scale (`K = 6`), law with weights `(1, 0, 2, 0, 0, 3)`: both sides of `pair_expectation` equal 74. -/
theorem instance_unt_K6 :
    sumTo 6 (fun y₁ => sumTo 6 (fun y₂ => [1, 0, 2, 0, 0, 3].getD y₁ 0 * [1, 0, 2, 0, 0, 3].getD y₂ 0
        * (((y₁ : Int) - (y₂ : Int)).natAbs : Int))) = 74 ∧
    2 * sumTo 5 (fun r => cdfW 6 (fun y => [1, 0, 2, 0, 0, 3].getD y 0) id r
        * (sumTo 6 (fun y => [1, 0, 2, 0, 0, 3].getD y 0) - cdfW 6 (fun y => [1, 0, 2, 0, 0, 3].getD y 0) id r)) = 74 := by
  decide

/-- Three votes `(0, 2, 2)` on a three-point scale: `Σ_{a,b} |v a - v b| = 8 = 2 Σ_r C r (3 - C r)`,
`C = (1, 1)`. The U-statistic is `8 / (3·2) / (2·2) = 1/3`. -/
theorem instance_panel_three_votes :
    sumTo 3 (fun a => sumTo 3 (fun b => ((([0, 2, 2].getD a 0 : Nat) : Int) - (([0, 2, 2].getD b 0 : Nat) : Int)).natAbs)) = 8 ∧
    2 * sumTo 2 (fun r => cdfW 3 (fun _ => 1) (fun a => [0, 2, 2].getD a 0) r * (3 - cdfW 3 (fun _ => 1) (fun a => [0, 2, 2].getD a 0) r)) = 8 := by
  decide

/-- Two votes on two categories with law weights `(1, 1)`: the U-statistic numerator `Σ_l Π w · pairSum` is
`2·1·W^0·(W² - Σ w²) = 2` for the Brier pair term. -/
theorem instance_brier_two_votes :
    sumVec 2 2 (fun l => prodW (fun _ => 1) l * pairSum neqInd l) = 4 := by
  decide

end Exp79

#print axioms Exp79.thr_sum_eq_dist
#print axioms Exp79.thr_half_eq_half_dist
#print axioms Exp79.pair_expectation_general
#print axioms Exp79.pair_expectation
#print axioms Exp79.pair_sum_closed_form
#print axioms Exp79.brier_pair_expectation
#print axioms Exp79.sumVec_prod
#print axioms Exp79.sumVec_prod_listSum
#print axioms Exp79.ustat_unbiased
#print axioms Exp79.nrps_floor_unbiased
#print axioms Exp79.brier_floor_unbiased
#print axioms Exp79.instance_unt_K6
#print axioms Exp79.instance_panel_three_votes
#print axioms Exp79.instance_brier_two_votes
