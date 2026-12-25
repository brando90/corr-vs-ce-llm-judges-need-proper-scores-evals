import OrdinalShape115
open OrdinalShape115
/- Negative control (must FAIL to compile): the witness skill is -9/11, not -4/5. -/
example : 1 - meanExpectedRPS Qpt Pwit / meanExpectedRPS Bbase Pwit = -4/5 := by
  have hRPS_B : meanExpectedRPS Bbase Pwit = 99/400 := (ordinal_k3_witness_skill_value).2.2.1
  have hRPS_Q : meanExpectedRPS Qpt Pwit = 9/20 := (ordinal_k3_witness_skill_value).2.2.2.1
  rw [hRPS_B, hRPS_Q]; norm_num
