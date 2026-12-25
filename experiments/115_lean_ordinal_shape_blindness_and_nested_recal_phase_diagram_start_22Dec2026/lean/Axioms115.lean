import OrdinalShape115
/-! Prints the axioms each theorem of `OrdinalShape115.lean` depends on.
Run from this folder after `lake exe cache get && lake build`:
  lake env lean Axioms115.lean
Expected for every line: [propext, Classical.choice, Quot.sound]. -/
#print axioms OrdinalShape115.sum_mul_indCdf
#print axioms OrdinalShape115.ordinalRPS_proper_decomp
#print axioms OrdinalShape115.cdf_eq_imp_pmf_eq
#print axioms OrdinalShape115.ordinalRPS_strictly_proper
#print axioms OrdinalShape115.mean_equiv_corr_and_scalar_recal_blind
#print axioms OrdinalShape115.ordinal_k3_mean_matched_neg_skill_witness
#print axioms OrdinalShape115.ordinal_k3_any_mean_recal_lower_bound
#print axioms OrdinalShape115.ordinal_k3_witness_skill_value
