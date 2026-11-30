import CorrCovMse.Basic

/-!
# Checks of steps on Brando's pages (transcription.md)
-/

open Finset BigOperators

namespace CorrCovMse

variable {ι : Type*} [Fintype ι]

/-- Page 2 identity, corrected: the mean-difference term is needed,
`E (X - Y)^2 = (E X - E Y)^2 + Var X + Var Y - 2 Cov(X, Y)` for any joint law `w`. -/
theorem sq_diff_full (w X Y : ι → ℝ) (hw : ∑ i, w i = 1) :
    ∑ i, w i * (X i - Y i) ^ 2
      = (wmean w X - wmean w Y) ^ 2 + wvar w X + wvar w Y
        - 2 * ∑ i, w i * (X i - wmean w X) * (Y i - wmean w Y) := by
  have := sq_decomp w (fun i => X i - Y i) hw 0
  have hm : wmean w (fun i => X i - Y i) = wmean w X - wmean w Y := by
    unfold wmean; rw [← Finset.sum_sub_distrib]
    exact Finset.sum_congr rfl (fun i _ => by ring)
  have e0 : ∑ i, w i * (X i - Y i) ^ 2 = ∑ i, w i * (0 - (X i - Y i)) ^ 2 :=
    Finset.sum_congr rfl (fun i _ => by ring)
  rw [e0, this, hm]
  unfold wvar
  rw [hm]
  have e : ∀ i, w i * ((X i - Y i) - (wmean w X - wmean w Y)) ^ 2
      = w i * (X i - wmean w X) ^ 2 + w i * (Y i - wmean w Y) ^ 2
        - 2 * (w i * (X i - wmean w X) * (Y i - wmean w Y)) := by intro i; ring
  rw [Finset.sum_congr rfl (fun i _ => e i), Finset.sum_sub_distrib, Finset.sum_add_distrib,
    ← Finset.mul_sum]
  ring

/-- Page 2 question "if Cov is zero, is `p_X = p_Y`?": no. `X ≡ 0` and `Y` a fair coin,
independent: `Cov = 0`, the laws differ (means 0 and 1/2), and `E (X - Y)^2 = 1/2`. -/
noncomputable def halfW : Fin 2 → ℝ := fun _ => 1 / 2
def zeroX : Fin 2 → ℝ := fun _ => 0
def coinV : Fin 2 → ℝ := fun i => (i : ℕ)

theorem cov_zero_laws_differ :
    (∑ i, halfW i * (zeroX i - wmean halfW zeroX) * (coinV i - wmean halfW coinV)) = 0 ∧
    wmean halfW zeroX ≠ wmean halfW coinV ∧
    (∑ i, halfW i * (zeroX i - coinV i) ^ 2) = 1 / 2 := by
  refine ⟨?_, ?_, ?_⟩
  · norm_num [wmean, halfW, zeroX, coinV, Fin.sum_univ_two]
  · norm_num [wmean, halfW, zeroX, coinV, Fin.sum_univ_two]
  · norm_num [halfW, zeroX, coinV, Fin.sum_univ_two]

end CorrCovMse
