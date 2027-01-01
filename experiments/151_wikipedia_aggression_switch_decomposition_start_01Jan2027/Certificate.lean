import Std

namespace SwitchDiagnostic

theorem net_pair (ab ba a b : Int) :
    ab * (a - b) + ba * (b - a) = (ab - ba) * (a - b) := by
  simp only [Int.mul_sub, Int.sub_mul]
  omega

theorem best_replacement (old replacement best : Int) (h : replacement ≤ best) :
    replacement - old ≤ best - old := by omega

structure Group where
  capacity : Int
  improvement : Int
  edits : Int

def Group.excess (g : Group) (cutoff : Int) : Int :=
  g.capacity * max 0 (g.improvement - cutoff)

def totalEdits : List Group → Int
  | [] => 0
  | g :: rest => g.edits + totalEdits rest

def totalImprovement : List Group → Int
  | [] => 0
  | g :: rest => g.edits * g.improvement + totalImprovement rest

def totalExcess (cutoff : Int) : List Group → Int
  | [] => 0
  | g :: rest => g.excess cutoff + totalExcess cutoff rest

def Valid (groups : List Group) : Prop :=
  ∀ g ∈ groups, 0 ≤ g.edits ∧ g.edits ≤ g.capacity

theorem group_bound (g : Group) (cutoff : Int)
    (nonnegative : 0 ≤ g.edits) (capacity : g.edits ≤ g.capacity) :
    g.edits * g.improvement ≤ cutoff * g.edits + g.excess cutoff := by
  have lower : g.improvement - cutoff ≤ max 0 (g.improvement - cutoff) := Int.le_max_right ..
  have nonnegativeExcess : 0 ≤ max 0 (g.improvement - cutoff) := Int.le_max_left ..
  have shift := Int.mul_le_mul_of_nonneg_left lower nonnegative
  have cap := Int.mul_le_mul_of_nonneg_right capacity nonnegativeExcess
  rw [Int.mul_sub, Int.mul_comm g.edits cutoff] at shift
  unfold Group.excess
  omega

theorem cutoff_bound (groups : List Group) (cutoff : Int) (valid : Valid groups) :
    totalImprovement groups ≤ cutoff * totalEdits groups + totalExcess cutoff groups := by
  induction groups with
  | nil => simp [totalImprovement, totalEdits, totalExcess]
  | cons g rest ih =>
      have hg := valid g (by simp)
      have tailValid : Valid rest := fun x hx => valid x (List.mem_cons_of_mem g hx)
      have headBound := group_bound g cutoff hg.1 hg.2
      have tailBound := ih tailValid
      simp only [totalImprovement, totalEdits, totalExcess, Int.mul_add]
      omega

theorem budget_bound (groups : List Group) (cutoff budget : Int)
    (valid : Valid groups) (nonnegative : 0 ≤ cutoff) (count : totalEdits groups ≤ budget) :
    totalImprovement groups ≤ cutoff * budget + totalExcess cutoff groups := by
  have weighted := Int.mul_le_mul_of_nonneg_left count nonnegative
  have bound := cutoff_bound groups cutoff valid
  omega

-- Per-panel improvements scaled by the common positive skill denominator.
def wikipedia (smol llama phi : Int) : List Group :=
  [⟨464, 35034055745842200, smol⟩, ⟨3205, 13959295068245950, llama⟩,
    ⟨6316, 7118158317015200, phi⟩]

def observed : Int :=
  819 * 40965388368573600 - 253 * 27006093300327650 -
  409 * 33847230051558400 - 157 * 5931332622731400

def onePoint : Int := 20000 * 3897945633055603

theorem wikipedia_fewer_fails (smol llama phi : Int) (valid : Valid (wikipedia smol llama phi))
    (count : smol + llama + phi ≤ 4374) :
    observed + totalImprovement (wikipedia smol llama phi) < onePoint := by
  have hCount : totalEdits (wikipedia smol llama phi) ≤ 4374 := by
    simpa [wikipedia, totalEdits, Int.add_assoc] using count
  have bound := budget_bound (wikipedia smol llama phi) 7118158317015200 4374
    valid (by decide) hCount
  have h : observed + (7118158317015200 * 4374 +
      (464 * (35034055745842200 - 7118158317015200) +
      (3205 * (13959295068245950 - 7118158317015200) + 0))) < onePoint := by decide
  change totalImprovement (wikipedia smol llama phi) ≤
    7118158317015200 * 4374 +
      (464 * (35034055745842200 - 7118158317015200) +
      (3205 * (13959295068245950 - 7118158317015200) + 0)) at bound
  omega

theorem wikipedia_witness :
    Valid (wikipedia 464 3205 706) ∧
      totalEdits (wikipedia 464 3205 706) = 4375 ∧
      onePoint ≤ observed + totalImprovement (wikipedia 464 3205 706) := by
  refine ⟨?_, by decide, by decide⟩
  intro g hg
  simp only [wikipedia, List.mem_cons, List.not_mem_nil, or_false] at hg
  rcases hg with rfl | rfl | rfl <;> decide

def disagreementGroups (smol llama phi : Int) : List Group :=
  [⟨125, 35034055745842200, smol⟩, ⟨696, 13959295068245950, llama⟩,
    ⟨1011, 7118158317015200, phi⟩]

theorem wikipedia_disagreements_ceiling (smol llama phi : Int)
    (valid : Valid (disagreementGroups smol llama phi)) :
    totalImprovement (disagreementGroups smol llama phi) ≤
      totalImprovement (disagreementGroups 125 696 1011) := by
  have bound := cutoff_bound (disagreementGroups smol llama phi) 0 valid
  simpa [disagreementGroups, totalExcess, totalImprovement, Group.excess, Int.max_def]
    using bound

theorem wikipedia_disagreements_cannot_reach_target :
    Valid (disagreementGroups 125 696 1011) ∧
      observed + totalImprovement (disagreementGroups 125 696 1011) < onePoint := by
  refine ⟨?_, by decide⟩
  intro g hg
  simp only [disagreementGroups, List.mem_cons, List.not_mem_nil, or_false] at hg
  rcases hg with rfl | rfl | rfl <;> decide

end SwitchDiagnostic

#print axioms SwitchDiagnostic.net_pair
#print axioms SwitchDiagnostic.best_replacement
#print axioms SwitchDiagnostic.group_bound
#print axioms SwitchDiagnostic.cutoff_bound
#print axioms SwitchDiagnostic.budget_bound
#print axioms SwitchDiagnostic.wikipedia_fewer_fails
#print axioms SwitchDiagnostic.wikipedia_witness
#print axioms SwitchDiagnostic.wikipedia_disagreements_ceiling
#print axioms SwitchDiagnostic.wikipedia_disagreements_cannot_reach_target
