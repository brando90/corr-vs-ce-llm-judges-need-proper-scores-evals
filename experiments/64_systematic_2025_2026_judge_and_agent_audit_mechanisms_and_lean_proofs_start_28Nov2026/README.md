# Experiment 64: Systematic 2025–2026 LLM + Agent-as-a-Judge Audit, Structural Mechanisms, Lean 4 Proofs, and Empirical Validation (2026-11-28)

**Date:** `2026-11-28`  
**Pre-registered protocol commit:** `9bd9789` ([PROTOCOL.md](file:///Users/brandomiranda/judges-dont-need-psychometrics-or-corr/experiments/64_systematic_2025_2026_judge_and_agent_audit_mechanisms_and_lean_proofs_start_28Nov2026/PROTOCOL.md))  
**Extra API spend:** `$0.00` (public arXiv/ACL texts, frozen Exp 28/39 bundle `sha256: a6271b7a...`, local Lean 4.36.0)

---

## Takeaway

1. **Both LLM-as-a-Judge and Agent-as-a-Judge remain locked into correlation, hard agreement, and $\kappa/\alpha$ through late 2026 (`57/60 = 95.0%`, Wilson 95% CI `[86.3%, 98.3%]`):**
   - **LLM-as-a-Judge (`Stratum A`, `n = 40`, `59/60` combined A+B papers unseen in Exp 43):** `37/40` (`92.5%`, Wilson `[80.1%, 97.4%]`) evaluate judges with correlation/agreement/$\kappa$ without any item-level strictly proper scoring rule against human labels; only `3/40` (`2611.00505`, `2610.37868`, `2610.18108`) report item-level strict proper scores (`H64-A1`: **SUPPORTED**).
   - **Agent-as-a-Judge (`Stratum B`, `n = 20`):** **`20/20` (`100.0%`, Wilson `[83.9%, 100.0%]`)** lack item-level strictly proper scores (`0/20` proper; `H64-A2`: **SUPPORTED**). Sensitivity check: `A[12]` (`arXiv:2611.14581`, $\tau^2$-bench agent judge) also uses zero proper rules, so grouping all `21` systematically coded agent-judge papers yields **`21/21` (`100.0%`)** without proper rules.
   - **Why-Correlation Mechanisms (`H64-A3`, `H64-A4` SUPPORTED):** Point-estimate verdicts (`M1 = 54/60 = 90.0%`) or sparse/aggregated human labels (`M2 = 59/60 = 98.3%`) appear in **`57/57` (`100.0%`)** of non-proper papers (`M6 = 53/60 = 88.3%`, `M5 = 19/60 = 31.7%`, `M3 = 5/60 = 8.3%`), while **`27/60` (`45.0%`)** report algebraically redundant metrics on the same judgment task (`M4`).
2. **Primary-Source Fact-Check Highlights ([FACTCHECK_PASTED_CHAT.md](file:///Users/brandomiranda/judges-dont-need-psychometrics-or-corr/experiments/64_systematic_2025_2026_judge_and_agent_audit_mechanisms_and_lean_proofs_start_28Nov2026/FACTCHECK_PASTED_CHAT.md)):** Confirms Rao & Callison-Burch (`2606.00093`, `24` systems, `0` proper scores), Zhuge et al. (`2410.10934`), DR-Arena (`2601.10504`, ACL 2026 oral), EverydayBench (`2611.25146`), Nagl (`2610.19992`) + Drozdov et al. (`2610.00609`), and the Aug–Nov 2026 psychometric wave (`2608.29517`, `2610.02877`, `2611.26073`, `2610.38076`). Corrects four misstatements: `Auto-Arena` (`2405.20267`) is **ACL 2025** (not 2026); `"Search Query Parsing (Jul 2025)"` and `"Nov 2026 AACL 82% JudgeBench position-swap"` are **UNVERIFIED** (`0` matching arXiv hits); Li et al. (*Findings EMNLP 2026* PDF) includes App. D.5 Table 9 human-vote **MSE `0.1029`** alongside three other LLM-judge papers (`2610.37868`, `2503.05965`, `2505.12301`, `2503.03064`) using item-level proper rules; and frontier LLM judges fail primarily via **level/scale calibration & super-human agreement/$\kappa$ illusions**, not cross-system rank reversals (`Exp 46/59`).
3. **Formal Lean 4.36.0 Proofs (`T1`–`T4`):** All `10` theorems in [AgreementKappaAudit.lean](file:///Users/brandomiranda/judges-dont-need-psychometrics-or-corr/experiments/64_systematic_2025_2026_judge_and_agent_audit_mechanisms_and_lean_proofs_start_28Nov2026/lean/AgreementKappaAudit.lean) compile under `leanprover/lean4:v4.36.0` with zero warnings, zero `sorry`, and standard axioms only (`[propext, Quot.sound]` or empty), matching `8/8` deterministic `Fraction` tests in [check_math_numerics.py](file:///Users/brandomiranda/judges-dont-need-psychometrics-or-corr/experiments/64_systematic_2025_2026_judge_and_agent_audit_mechanisms_and_lean_proofs_start_28Nov2026/scripts/check_math_numerics.py).
4. **Real Frontier Judges Exhibit Super-Human $\kappa$ & Agreement Illusions (`25` Cells, Frozen Exp 28/39 Bundle, `B=4,000` Clustered Bootstrap, Holm-Bonferroni):**
   - `12/25` cells achieve Holm-significant $\kappa_{\text{HM}} > \kappa_{\text{HH}}$ and **`21/25` achieve Holm-significant $A_{\text{HM}} > A_{\text{HH}}$**; yet **`4/25` (MNLI-m Astra/Opus/GLM, DICES-990 Opus)** exhibit Holm-significant super-human $\kappa$ *and* significantly negative hard-verdict skill (`-0.315` to `-0.297`), while **`7/25` (DICES-350 Astra/DeepSeek/GLM/Kimi + DICES-990 Astra/DeepSeek/Kimi)** exhibit Holm-significant super-human raw agreement ($A_{\text{HM}} = 0.628\text{--}0.689 > A_{\text{HH}} = 0.567\text{--}0.601$) while incurring significantly negative **raw soft RPS skill (`-0.178` to `-0.087`)** (`H64-M1`: **SUPPORTED**).
   - On `DICES-350`/`990`, zero-shot judge entropies collapse to **`0.747x`** human entropy (`0.560x` min), correlating strongly with post-calibration gain ($\rho = -0.852$) even when Pearson $r$ moves oppositely ($\rho = +0.608$) (`H64-M2`: **SUPPORTED**). Across all `15` binary/binarized cells, $|r - \text{MCC}|, |\rho - \text{MCC}|, |\tau_b - \text{MCC}| \le 7.77 \times 10^{-16}$ (`H64-M3`: **SUPPORTED**).

---

## 1. Systematic 2025–2026 Literature Audit (`N = 60` + `16` Named Anchors)

Source queries run via deterministic `export.arxiv.org` retrieval (`results/arxiv_raw_queries.json`; screened `n=64` in Stratum A -> `40` included, `n=54` in Stratum B -> `20` included; total `118` screened in `results/screening_log.csv`). Figure: [fig1_systematic_audit_and_mechanisms.png](file:///Users/brandomiranda/judges-dont-need-psychometrics-or-corr/experiments/64_systematic_2025_2026_judge_and_agent_audit_mechanisms_and_lean_proofs_start_28Nov2026/results/fig1_systematic_audit_and_mechanisms.png).

| Cohort / Stratum | $n$ | `CAK` w/o Item-Level Strict Proper | Wilson 95% CI | Corr (`C`) | Agree/Acc (`A`) | $\kappa/\alpha/\text{ICC}$ (`K`) | IRT/G-th (`R`) | Pooled Div (`P_div`) | Item-Level Strict Proper (`P_strict_human`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Stratum A: LLM-as-a-Judge (2025–2026)** | 40 | **37/40 (92.5%)** | `[80.1%, 97.4%]` | 21/40 (52.5%) | 37/40 (92.5%) | 21/40 (52.5%) | 4/40 (10.0%) | 2/40 (5.0%) | **3/40 (7.5%)** |
| **Stratum B: Agent-as-a-Judge (2024-10..2026-11)** | 20 | **20/20 (100.0%)** | `[83.9%, 100.0%]` | 14/20 (70.0%) | 19/20 (95.0%) | 11/20 (55.0%) | 1/20 (5.0%) | 0/20 (0.0%) | **0/20 (0.0%)** |
| **Combined Systematic (`A + B`)** | **60** | **57/60 (95.0%)** | `[86.3%, 98.3%]` | 35/60 (58.3%) | 56/60 (93.3%) | 32/60 (53.3%) | 5/60 (8.3%) | 2/60 (3.3%) | **3/60 (5.0%)** |
| **Stratum C: Named Late-2026 Anchors & Trilogy** | 16 | 14/16 (87.5%) | `[64.0%, 96.5%]` | 12/16 (75.0%) | 15/16 (93.8%) | 9/16 (56.2%) | 2/16 (12.5%) | 3/16 (18.8%) | 2/16 (12.5%) (`2510.00263` App D.5, `2610.37868`) |

Why correlation & hard agreement persist across `A + B` (`N = 60`):
- **`M2` Sparse / aggregated human labels:** `59/60` (`98.3%`, Wilson `[91.1%, 99.7%]`)
- **`M1` Point-estimate verdict outputs:** `54/60` (`90.0%`, Wilson `[79.9%, 95.3%]`)
- **`M6` Legacy baseline metric inertia:** `53/60` (`88.3%`, Wilson `[77.8%, 94.2%]`)
- **`M4` Algebraic metric redundancy:** `27/60` (`45.0%`, Wilson `[33.1%, 57.5%]`)
- **`M5` Human-rater interchangeability framing:** `19/60` (`31.7%`, Wilson `[21.3%, 44.2%]`)
- **`M3` System-level leaderboard correlation proxy:** `5/60` (`8.3%`, Wilson `[3.6%, 18.1%]`)
- **Union (`M1` or `M2` among `57` non-proper papers):** **`57/57` (`100.0%`, Wilson `[93.7%, 100.0%]`)**.

---

## 2. Formal Lean 4.36.0 & Exact-Fraction Verification (`T1`–`T4`)

Every mathematical claim below is proved both in Lean 4 ([AgreementKappaAudit.lean](file:///Users/brandomiranda/judges-dont-need-psychometrics-or-corr/experiments/64_systematic_2025_2026_judge_and_agent_audit_mechanisms_and_lean_proofs_start_28Nov2026/lean/AgreementKappaAudit.lean)) and numerically verified over exact `Fraction` arithmetic ([check_math_numerics.py](file:///Users/brandomiranda/judges-dont-need-psychometrics-or-corr/experiments/64_systematic_2025_2026_judge_and_agent_audit_mechanisms_and_lean_proofs_start_28Nov2026/scripts/check_math_numerics.py)):

| Claim | Theorem / Script Status | Key Statement Verified |
|---|---|---|
| **`T1` Binary table equivalence & $\kappa \neq \phi$** | **Lean-checked (`AgreementKappaAudit.binary_det_cov_identity`, `kappa_eq_phi_when_marginals_equal`, `kappa_ne_phi_witness`) + `500` exact Fraction tables PASS** | Squared binary covariance equals $(ad-bc)^2$, yielding $\kappa = \phi$ when $b=c$; skewed `(40,10,30,20)` witness proves $\kappa = 1/5 \implies \kappa^2 = 1/25 \neq 1/21 = \phi^2$. |
| **`T2` Threshold blindness vs strict Brier propriety** | **Lean-checked (`threshold_verdict_invariance`, `binary_blindness_brier_separation_witness`) + `400` random laws PASS** | Forecasts sharing side of `1/2` produce identical confusion tables, accuracy, $\kappa$, and $\phi$, whereas Brier strictly separates calibrated predictions from overconfident ones (`7/50 < 23/100`). |
| **`T3a` Per-item super-human agreement inequality** | **Lean-checked (`hm_agreement_ge_hh_per_item`, `hm_agreement_gt_hh_strict`) + `601`-point grid PASS** | For $p \in [0, 1]$, deterministic mode accuracy $\max(p, 1-p) \ge p^2 + (1-p)^2$, strictly greater iff $p \notin \{0, 1/2, 1\}$. |
| **`T3b` Exact $5\times$ super-human $\kappa$ witness w/ negative skill** | **Lean-checked (`superhuman_kappa_negative_brier_skill_witness`) + exact Fraction witness PASS** | Balanced population ($p_1 = 3/5, p_2 = 2/5$): deterministic mode gives $A_{\text{HM}} = 3/5 > 13/25 = A_{\text{HH}}$ and $\kappa_{\text{HM}} = 1/5 = 5 \cdot \kappa_{\text{HH}}$ ($\kappa_{\text{HH}} = 1/25$), yet **hard Brier skill $= -3/5 < 0$** (`2/5 > 1/4` base rate) vs. truthful forecast **skill $= +1/25 > 0$** (`6/25`). |
| **`T4` Perfect system rank correlation vs negative item skill** | **Lean-checked (`perfect_system_corr_negative_item_skill_witness`) + exact Fraction witness PASS** | On $M = 3$ systems $\times$ $n = 4$ items, judge attains exact $r_{\text{sys}}^2 = \rho_{\text{sys}}^2 = 1$ against human win rates while incurring negative item-level Brier skill (`140/400 > 99/400` base rate; skill `-41/99`). |

---

## 3. Real Frontier-Judge Empirical Mechanism Findings (`25` Cells, `$0.00`)

Computed from frozen `temperature=0` forecasts of `gpt-6-astra`, `claude-opus-5-5`, `kimi-k3`, `glm-5-3`, `deepseek-v4.1-flash` (`harness`: direct frozen API bundle from Exp 28/39) on `ChaosNLI SNLI` ($n=600$), `MNLI-m` ($n=600$), `alphaNLI` ($n=400$), `DICES-350` ($n=350$), and `DICES-990` ($n=400$). Figure: [fig2_superhuman_kappa_vs_proper_skill.png](file:///Users/brandomiranda/judges-dont-need-psychometrics-or-corr/experiments/64_systematic_2025_2026_judge_and_agent_audit_mechanisms_and_lean_proofs_start_28Nov2026/results/fig2_superhuman_kappa_vs_proper_skill.png).

Selected Holm-significant super-human illusion cells (full table in [kappa_vs_skill_real.csv](file:///Users/brandomiranda/judges-dont-need-psychometrics-or-corr/experiments/64_systematic_2025_2026_judge_and_agent_audit_mechanisms_and_lean_proofs_start_28Nov2026/results/kappa_vs_skill_real.csv)):

| Benchmark | Judge | $A_{\text{HH}}$ | $A_{\text{HM}}$ | $\kappa_{\text{HH}}$ | $\kappa_{\text{HM}}$ | Hard Skill | Raw Soft Skill | 5-Fold Calibrated Skill |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `ChaosNLI MNLI-m` | `Astra` (`gpt-6-astra`) | 0.538 | 0.580 | 0.277 | **0.338** | **-0.313** | +0.043 | +0.193 |
| `ChaosNLI MNLI-m` | `Opus` (`claude-opus-5-5`) | 0.538 | 0.579 | 0.277 | **0.343** | **-0.297** | +0.160 | +0.193 |
| `ChaosNLI MNLI-m` | `GLM` (`glm-5-3`) | 0.538 | 0.571 | 0.277 | **0.335** | **-0.315** | +0.140 | +0.173 |
| `DICES-990` | `Opus` (`claude-opus-5-5`) | 0.601 | 0.689 | 0.155 | **0.220** | **-0.315** | +0.090 | +0.119 |
| `DICES-350` | `Astra` (`gpt-6-astra`) | 0.567 | **0.638** | 0.161 | 0.146 | -0.437 | **-0.142** | +0.073 |
| `DICES-350` | `DeepSeek` (`deepseek-v4.1-flash`) | 0.567 | **0.628** | 0.161 | 0.116 | -0.393 | **-0.178** | +0.051 |
| `DICES-990` | `DeepSeek` (`deepseek-v4.1-flash`) | 0.601 | **0.677** | 0.155 | 0.172 | -0.320 | **-0.113** | +0.094 |

Every cell on `DICES-350` (`4/5` judges raw-negative: Astra `-0.142`, Kimi `-0.137`, GLM `-0.097`, DeepSeek `-0.178`) flips to **positive proper skill (`+0.051` to `+0.073`) after 5-fold calibration**, directly illustrating how super-human agreement (`0.628–0.638 > 0.567`) conceals severe zero-shot miscalibration (`0.747x` human entropy on DICES).
