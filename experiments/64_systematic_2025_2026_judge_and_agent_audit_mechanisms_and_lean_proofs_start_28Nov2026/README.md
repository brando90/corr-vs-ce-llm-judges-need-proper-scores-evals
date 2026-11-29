# Experiment 64: Systematic 2025–2026 LLM + Agent-as-a-Judge Audit, Structural Mechanisms, Lean 4 Proofs, and Empirical Validation (2026-11-28)

**Date:** `2026-11-28`
**Pre-registered protocol commit:** `9bd9789` ([PROTOCOL.md](PROTOCOL.md))
**Methodological guide & definitions:** [HOW_TO_READ_RESULTS.md](HOW_TO_READ_RESULTS.md)
**Extra API spend:** `$0.00` (public arXiv/ACL texts, frozen Exp 28/39 bundle `sha256: a6271b7a...`, core Lean `4.36.0`)

---

## Takeaway

1. **The recorded sample contains 57/60 papers using correlation or agreement without an item-level strictly proper score against human ratings.** In A, 37/40 meet this description. Two of the other three give separately reported human-data scores (`2610.37868`, `2610.18108`), and one pools human and objective benchmarks (`2611.00505`). In B, the count is 20/20. The sample includes empirical exam difficulty as a human reference in A and single-model judges of agent outputs in B. The protocol specified human judgments and agentic evaluators. The counts describe the coded sample. Wilson intervals give the binomial reference intervals requested in the protocol. Submission-date sampling and a single coder limit population inference.
   - Across both strata the coder flagged point verdicts or sparse/aggregated human labels in 57/57 papers lacking a strict score. The 21/60 count for related metrics does not identify how many are algebraically equivalent on the same verdicts. All four audit hypotheses are marked `NOT_TESTED_AS_REGISTERED` for these eligibility and coding reasons.
2. **[Primary-source fact-check](FACTCHECK_PASTED_CHAT.md).** Rao and Callison-Burch describe 24 papers and demonstrate protocol sensitivity on a rubric benchmark. Auto-Arena appeared at ACL 2025. The July 2025 search-parsing study by Baysan et al. used Gemini, and Kumar et al. reported 82/100 position-swap flips for one Gemini configuration at IJCNLP-AACL 2026. Li et al. report mean squared error of 0.1029 against human vote fractions in their proceedings Appendix D.5, Table 9.
3. **Formal Lean 4.36.0 & Exact-Fraction Checks (`T1`–`T4`):** All `9` public theorems in [AgreementKappaAudit.lean](lean/AgreementKappaAudit.lean) compile under `leanprover/lean4:v4.36.0` with zero warnings, zero `sorry`, and standard axioms only (`[propext, Quot.sound]`, `[propext]` or empty), deriving item Brier quantities explicitly from probabilities via `itemBrierNum`, paired with `9/9` deterministic `Fraction` tests in [check_math_numerics.py](scripts/check_math_numerics.py) ([saved output](results/math_numerics_output_28Nov2026.txt)). Note on frozen `PROTOCOL.md:58`: the $\kappa = \phi \iff b = c$ biconditional requires non-zero association $ad - bc \neq 0$ (`(4,2,6,3)` gives $\kappa = \phi = 0$ with $b \neq c$, verified in numerics check #3).
4. **Real Frontier-Judge Empirical Mechanism Results (`25` Judge-Benchmark Pairs, Frozen Exp 28/39 Bundle, `B=4,000` Clustered Bootstrap, Holm–Bonferroni):**
   - `H64-M1` (**SUPPORTED** via super-human agreement + negative raw skill): `21/25` pairs attain Holm-significant super-human raw agreement ($A_{\text{HM}} > A_{\text{HH}}$) and `12/25` attain Holm-significant super-human $\kappa_{\text{HM}} > \kappa_{\text{HH}}$. On the pre-registered $\kappa_{\mathrm{HM}} > \kappa_{\mathrm{HH}} \land \mathrm{Skill}_{\mathrm{raw}} < 0$ conjunction, the count is **`0/25` (null)**; instead, **`7/25` DICES pairs (`DICES-350` Astra/DeepSeek/GLM/Kimi + `DICES-990` Astra/DeepSeek/Kimi)** exhibit Holm-significant super-human raw agreement ($A_{\text{HM}} = 0.628\text{--}0.689 > A_{\text{HH}} = 0.567\text{--}0.601$) while incurring significantly negative **raw soft normalized ranked probability score (nRPS) skill (`-0.178` to `-0.087`)**, and (**post-hoc**) **`4/25` pairs (`MNLI-m` Astra/Opus/GLM, `DICES-990` Opus)** exhibit Holm-significant super-human $\kappa$ *and* significantly negative **hard-verdict skill (`-0.344` to `-0.313`)**.
   - `H64-M2` (**exploratory**; the protocol gives no threshold for high Pearson correlation): On ordinal `DICES-350+990` (`n=10`, `nRPS`), the mean judge-to-empirical-human entropy ratio is **`0.747`** (range `0.560–0.966`), strongly correlating with gain in proper-score skill after recalibration ($\rho = -0.855, p = 0.0016$, exploratory pair-bootstrap 95% CI `[-0.962, -0.389]`) while showing a weak, wide-interval association with Pearson $r$ ($\rho = +0.091, p = 0.803$, exploratory pair-bootstrap 95% CI `[-0.647, +0.698]`). On `ChaosNLI` (`n=15`, multiclass Brier), entropy compression similarly tracks calibration gain ($\rho = -0.725, p = 0.0022$, exploratory pair-bootstrap 95% CI `[-0.918, -0.261]`) vs. Pearson $r$ ($\rho = +0.343, p = 0.211$, exploratory pair-bootstrap 95% CI `[-0.277, +0.865]`). (Exploratory pair-bootstrap intervals treat the 10 or 15 judge-benchmark summaries as draws and do not adjust for shared judges/benchmarks.)
   - `H64-M3` (**SUPPORTED**): Across all `15` binary/binarized pairs, $|r - \text{MCC}|, |\rho - \text{MCC}|, |\tau_b - \text{MCC}| \le 4.44 \times 10^{-16}$.
   - `H64-M4` (`EXPLORATORY_SUMMEVAL_DIAGNOSTICS_CACHED_EXP49_REUSE`): `run_exp64_mechanisms.py` checks for per-item consistency files and the cached aggregate in Experiment 23. The aggregate is present. Experiment 49 reports system-level Spearman of 0.8765 before versus 0.8349 after four-bin calibration (raw minus calibrated, 95% document-bootstrap CI `[-0.049, +0.114]`, `p = 0.52`), paired with Lean witness `T4` ($r_{\mathrm{sys}}=1$ with negative item-level Brier skill).

---

## 1. Systematic 2025–2026 Literature Audit (`N = 60` + `16` Named Anchors)

Fixed search results from `export.arxiv.org` (`results/arxiv_raw_queries.json`; screened `n=64` in Stratum A -> `40` included, `n=70` in Stratum B -> `20` included; total `134` screened in `results/screening_log.csv`). Figure: [fig1_systematic_audit_and_mechanisms.png](results/fig1_systematic_audit_and_mechanisms.png).

| Cohort / Stratum | $n$ | `CAK` w/o Item-Level Strict Proper | Wilson 95% CI | Corr (`C`) | Agree/Acc (`A`) | $\kappa/\alpha/\text{ICC}$ (`K`) | IRT/G-th (`R`) | Distributional discrepancy (`P_div`) | Item-Level Strict Proper (`P_strict_human`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Stratum A: LLM-as-a-Judge (2025–2026)** | 40 | **37/40 (92.5%)** | `[80.1%, 97.4%]` | 21/40 (52.5%) | 37/40 (92.5%) | 18/40 (45.0%) | 3/40 (7.5%) | 2/40 (5.0%) | **3/40 (7.5%)** |
| **Stratum B: Agentic & Agent-Eval Judges** | 20 | **20/20 (100.0%)** | `[83.9%, 100.0%]` | 10/20 (50.0%) | 17/20 (85.0%) | 8/20 (40.0%) | 0/20 (0.0%) | 0/20 (0.0%) | **0/20 (0.0%)** |
| **Combined Systematic (`A + B`)** | **60** | **57/60 (95.0%)** | `[86.3%, 98.3%]` | 31/60 (51.7%) | 54/60 (90.0%) | 26/60 (43.3%) | 3/60 (5.0%) | 2/60 (3.3%) | **3/60 (5.0%)** |
| **Stratum C: Named Late-2026 Anchors & Trilogy** | 16 | 13/16 (81.2%) | `[57.0%, 93.4%]` | 11/16 (68.8%) | 14/16 (87.5%) | 10/16 (62.5%) | 2/16 (12.5%) | 4/16 (25.0%) | 2/16 (12.5%) (`2510.00263` App D.5, `2610.37868`) |

A paper receives a correlation or agreement code if it reports the metric. Some codes reflect human–human reliability or system rankings.

Recorded paper characteristics across `A + B` (`N = 60`):
- **`M2` Sparse / aggregated human labels:** `59/60` (`98.3%`, Wilson `[91.1%, 99.7%]`)
- **`M6` Legacy baseline metric inertia:** `55/60` (`91.7%`, Wilson `[81.9%, 96.4%]`)
- **`M1` Point-estimate verdict outputs:** `54/60` (`90.0%`, Wilson `[79.8%, 95.3%]`)
- **`M4` Multiple related agreement or correlation metrics:** `21/60` (`35.0%`, Wilson `[24.2%, 47.6%]`)
- **`M5` Human-rater interchangeability framing:** `19/60` (`31.7%`, Wilson `[21.3%, 44.2%]`)
- **`M3` System-level leaderboard correlation proxy:** `5/60` (`8.3%`, Wilson `[3.6%, 18.1%]`)
- **Union (`M1` or `M2` among `57` non-proper papers):** **`57/57` (`100.0%`, Wilson `[93.7%, 100.0%]`)**.

---

## 2. Formal Lean 4.36.0 & Exact-Fraction Verification (`T1`–`T4`)

Exact division between what is proved in core Lean 4 ([AgreementKappaAudit.lean](lean/AgreementKappaAudit.lean)) and what is verified in exact-fraction Python ([check_math_numerics.py](scripts/check_math_numerics.py)):

| Claim | Exact Lean 4 Scope vs. Exact-Fraction Python | Key Statement Verified |
|---|---|---|
| **`T1` Binary table equivalence & $\kappa \neq \phi$** | **Lean-checked:** polynomial covariance-determinant identity (`binary_det_cov_identity`), equal-marginal $\kappa$ numerator and denominator identities (`kappa_eq_phi_when_marginals_equal`), and skewed witness `kappa_ne_phi_witness`. **Python-checked (`9/9` suite):** full ratio equivalence ($r^2 = \rho_{\mathrm{mid}}^2 = \tau_b^2 = \phi^2$) + non-zero-det biconditional on the nonzero-determinant subset of `500` tables + `(4,2,6,3)` zero-association counterexample (`b != c` yet `kappa = phi = 0`). | Centered covariance numerator equals $ad - bc$; when $b = c$, the equal-marginal $\kappa$ numerator $N^2(p_o - p_e)$ equals $2(ad - b^2)$ and denominator $N^2(1 - p_e)$ equals $2(a+b)(b+d)$ (so $\kappa = \phi$ when $(a+b)(b+d) > 0$); skewed `(40,10,30,20)` witness proves $\kappa^2 = 1/25 \neq 1/21 = \phi^2$. |
| **`T2` Threshold blindness vs. strict Brier propriety** | **Lean-checked:** `threshold_verdict_invariance` and the one-instance Brier comparison `binary_blindness_brier_separation_witness`. General finite-category Brier strict propriety is proved separately in [Encodings.lean](../../docs/notes/point2_support_27Nov2026/lean/Point2/Encodings.lean) as `Point2.brier_strictly_proper`. **Python-checked:** `400/400` laws (`checked=400`, zero skipped). | Forecasts sharing `D < 2*q` match on all contingency counts; at `D=10, p=6/10`, `q1=6/10` and `q2=9/10` share hard verdict `1` while `itemBrierNum` separates them: `240/1000 = 6/25 < 33/100 = 330/1000` (`0.24 < 0.33`). |
| **`T3a` Per-item super-human agreement inequality** | **Lean-checked:** `hm_agreement_ge_hh_per_item` and sufficient strictness `0 < p < D ∧ 2*p != D -> strict` (`hm_agreement_gt_hh_strict`, normalized inequality assumes `D > 0`). **Python-checked:** `601`-point grid + equality counterexample at `p = 1/2` ("iff" verified numerically). | For `D > 0` and `0 <= p <= D`, $\max(p, D-p)/D \ge (p^2 + (D-p)^2)/D^2$, with strict inequality on `0 < p < D, 2*p != D` (and equality at `p in {0, D/2, D}`). |
| **`T3b` Exact $5\times$ super-human $\kappa$ witness w/ negative skill** | **Lean-checked** (`superhuman_kappa_negative_brier_skill_witness`, derived via `itemBrierNum`) + **Python-checked** exact Fraction witness. | Balanced population (`p1 = 6/10 = 3/5`, `p2 = 4/10 = 2/5`): deterministic mode gives $A_{\text{HM}} = 3/5 > 13/25 = A_{\text{HH}}$ and $\kappa_{\text{HM}} = 1/5 = 5 \cdot \kappa_{\text{HH}}$ ($\kappa_{\text{HH}} = 1/25$), yet `itemBrierNum` proves **hard Brier skill $= -3/5 < 0$** (`2/5 > 1/4` base rate) vs. truthful forecast **skill $= +1/25 > 0$** (`6/25`). |
| **`T4` Perfect system rank correlation vs. negative item skill** | **Lean-checked** (`perfect_system_corr_negative_item_skill_witness`, 12-item list via `itemBrierNum`) + **Python-checked** exact Fraction witness. | On `3` systems $\times$ `4` items (`12` pairs at `D=20`), judge attains exact $r_{\text{sys}}^2 = \rho_{\text{sys}}^2 = 1$ with monotone system rates while `itemBrierNum` mean `7/20` strictly exceeds base-rate Brier `99/400` (`skill = -41/99 < 0`; `285120 < 403200`). |

---

## 3. Real Frontier-Judge Empirical Mechanism Findings (`25` Judge-Benchmark Pairs, `$0.00`)

Computed from frozen `temperature=0` forecasts of `gpt-6-astra`, `claude-opus-5-5`, `kimi-k3`, `glm-5.3`, `deepseek-v4.1-flash` (`harness`: direct frozen API bundle from Exp 28/39) on `ChaosNLI SNLI` ($n=600$), `MNLI-m` ($n=600$), `alphaNLI` ($n=400$), `DICES-350` ($n=350$), and `DICES-990` ($n=400$), evaluated using multiclass Brier on NLI and normalized ranked probability score (`nRPS`) on DICES. Figure: [fig2_superhuman_kappa_vs_proper_skill.png](results/fig2_superhuman_kappa_vs_proper_skill.png).

Selected judge–benchmark pairs with Holm-significant agreement or kappa differences (full table with 95% CIs and Holm-adjusted $p$-values in [kappa_vs_skill_real.csv](results/kappa_vs_skill_real.csv)):

| Benchmark (Metric) | Judge | $A_{\text{HH}}$ | $A_{\text{HM}}$ | $\kappa_{\text{HH}}$ | $\kappa_{\text{HM}}$ | Hard Skill (post-hoc) | Raw Soft Skill (pre-reg) | 5-Fold Calibrated Skill |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `ChaosNLI MNLI-m` (`Brier`) | `Astra` (`gpt-6-astra`) | 0.538 | 0.580 | 0.277 | **0.338** | **-0.313** | +0.043 | +0.193 |
| `ChaosNLI MNLI-m` (`Brier`) | `Opus` (`claude-opus-5-5`) | 0.538 | 0.579 | 0.277 | **0.343** | **-0.318** | +0.160 | +0.193 |
| `ChaosNLI MNLI-m` (`Brier`) | `GLM` (`glm-5.3`) | 0.538 | 0.571 | 0.277 | **0.335** | **-0.341** | +0.140 | +0.173 |
| `DICES-990` (`nRPS`) | `Opus` (`claude-opus-5-5`) | 0.601 | 0.689 | 0.155 | **0.220** | **-0.344** | +0.090 | +0.119 |
| `DICES-350` (`nRPS`) | `Astra` (`gpt-6-astra`) | 0.567 | **0.638** | 0.161 | 0.146 | -0.443 | **-0.142** | +0.073 |
| `DICES-350` (`nRPS`) | `DeepSeek` (`deepseek-v4.1-flash`) | 0.567 | **0.628** | 0.161 | 0.116 | -0.451 | **-0.178** | +0.051 |
| `DICES-990` (`nRPS`) | `DeepSeek` (`deepseek-v4.1-flash`) | 0.601 | **0.677** | 0.155 | 0.172 | -0.367 | **-0.113** | +0.094 |

All five `DICES-350` judge-benchmark pairs achieve positive calibrated proper skill (`+0.051` to `+0.073`), with the four raw-negative judges (`Astra` `-0.142`, `Kimi` `-0.137`, `GLM` `-0.097`, `DeepSeek` `-0.178`) moving above the cross-fitted base rate after calibration. These four judges had raw agreement above the human–human value (`0.628–0.638 > 0.567`). The mean entropy ratio of 0.747 uses all ten DICES judge–benchmark pairs.
