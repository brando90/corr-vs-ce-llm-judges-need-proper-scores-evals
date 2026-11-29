# How to Read Experiment 64 Results (`2026-11-28`)

**Date:** `2026-11-28`

This folder organizes four complementary pillars behind *Experiment 64*, documented according to `AGENTS.md` reporting rules:

---

## 1. File Map

1. **Primary-Source Fact-Check ([FACTCHECK_PASTED_CHAT.md](file:///Users/brandomiranda/judges-dont-need-psychometrics-or-corr/experiments/64_systematic_2025_2026_judge_and_agent_audit_mechanisms_and_lean_proofs_start_28Nov2026/FACTCHECK_PASTED_CHAT.md)):** Line-by-line verification of every paper, venue, number, and novelty-gap claim in the pasted AI chat audit (`CONFIRMED` / `PARTIALLY_TRUE` / `UNVERIFIED`), backed by downloaded PDFs and local experiments `43, 45, 46, 57–63`.
2. **Pre-Registered Systematic 2025–2026 Audit:**
   - [PROTOCOL.md](file:///Users/brandomiranda/judges-dont-need-psychometrics-or-corr/experiments/64_systematic_2025_2026_judge_and_agent_audit_mechanisms_and_lean_proofs_start_28Nov2026/PROTOCOL.md) (frozen at `9bd9789` before running any queries; note on `PROTOCOL.md:58`: the $2 \times 2$ $\kappa = \phi \iff b = c$ biconditional requires non-zero association $ad - bc \neq 0$, as proved by the `(4,2,6,3)` counterexample with $\kappa = \phi = 0$).
   - [results/screening_log.csv](file:///Users/brandomiranda/judges-dont-need-psychometrics-or-corr/experiments/64_systematic_2025_2026_judge_and_agent_audit_mechanisms_and_lean_proofs_start_28Nov2026/results/screening_log.csv): sequential API-order screening log across `64` Stratum A candidate papers (`40` included, `24` excluded) and `54` Stratum B candidate papers (`20` included, `34` excluded; `118` total screened).
   - [results/systematic_census.csv](file:///Users/brandomiranda/judges-dont-need-psychometrics-or-corr/experiments/64_systematic_2025_2026_judge_and_agent_audit_mechanisms_and_lean_proofs_start_28Nov2026/results/systematic_census.csv): closed-vocabulary coding (`C`, `A`, `K`, `R`, `P_div`, `P_strict_human`, `Ps`) + six structural why-correlation mechanism tags (`M1`–`M6`) across Strata A (`n=40`), B (`n=20`), and C (`n=16` named anchors, excluded from A/B denominators).
   - [results/audit_summary.json](file:///Users/brandomiranda/judges-dont-need-psychometrics-or-corr/experiments/64_systematic_2025_2026_judge_and_agent_audit_mechanisms_and_lean_proofs_start_28Nov2026/results/audit_summary.json) & [results/fig1_systematic_audit_and_mechanisms.png](file:///Users/brandomiranda/judges-dont-need-psychometrics-or-corr/experiments/64_systematic_2025_2026_judge_and_agent_audit_mechanisms_and_lean_proofs_start_28Nov2026/results/fig1_systematic_audit_and_mechanisms.png).
3. **Formal Theorems & Deterministic Exact Numerics (`T1`–`T4`):**
   - [lean/AgreementKappaAudit.lean](file:///Users/brandomiranda/judges-dont-need-psychometrics-or-corr/experiments/64_systematic_2025_2026_judge_and_agent_audit_mechanisms_and_lean_proofs_start_28Nov2026/lean/AgreementKappaAudit.lean) + [lean/compile_output_28Nov2026.txt](file:///Users/brandomiranda/judges-dont-need-psychometrics-or-corr/experiments/64_systematic_2025_2026_judge_and_agent_audit_mechanisms_and_lean_proofs_start_28Nov2026/lean/compile_output_28Nov2026.txt) (core Lean `4.36.0`, zero Mathlib, `9` public theorems, zero `sorry`, `[propext, Quot.sound]` or empty axioms).
   - [scripts/check_math_numerics.py](file:///Users/brandomiranda/judges-dont-need-psychometrics-or-corr/experiments/64_systematic_2025_2026_judge_and_agent_audit_mechanisms_and_lean_proofs_start_28Nov2026/scripts/check_math_numerics.py) + saved output [results/math_numerics_output_28Nov2026.txt](file:///Users/brandomiranda/judges-dont-need-psychometrics-or-corr/experiments/64_systematic_2025_2026_judge_and_agent_audit_mechanisms_and_lean_proofs_start_28Nov2026/results/math_numerics_output_28Nov2026.txt): exact `fractions.Fraction` verification (`8/8 PASS`) + failing counterexamples.
4. **Real Multi-Annotator Empirical Mechanisms (`$0.00`, Frozen Exp 28/39 Bundle):**
   - [results/kappa_vs_skill_real.csv](file:///Users/brandomiranda/judges-dont-need-psychometrics-or-corr/experiments/64_systematic_2025_2026_judge_and_agent_audit_mechanisms_and_lean_proofs_start_28Nov2026/results/kappa_vs_skill_real.csv), [results/compression_vs_skill_real.csv](file:///Users/brandomiranda/judges-dont-need-psychometrics-or-corr/experiments/64_systematic_2025_2026_judge_and_agent_audit_mechanisms_and_lean_proofs_start_28Nov2026/results/compression_vs_skill_real.csv), [results/binary_redundancy_real.csv](file:///Users/brandomiranda/judges-dont-need-psychometrics-or-corr/experiments/64_systematic_2025_2026_judge_and_agent_audit_mechanisms_and_lean_proofs_start_28Nov2026/results/binary_redundancy_real.csv), [results/mechanisms_summary.json](file:///Users/brandomiranda/judges-dont-need-psychometrics-or-corr/experiments/64_systematic_2025_2026_judge_and_agent_audit_mechanisms_and_lean_proofs_start_28Nov2026/results/mechanisms_summary.json), and [results/fig2_superhuman_kappa_vs_proper_skill.png](file:///Users/brandomiranda/judges-dont-need-psychometrics-or-corr/experiments/64_systematic_2025_2026_judge_and_agent_audit_mechanisms_and_lean_proofs_start_28Nov2026/results/fig2_superhuman_kappa_vs_proper_skill.png).

---

## 2. Mandatory Methodological Disclosures (`AGENTS.md`)

1. **Split status and prior exposure (frozen reuse):**
   - No new LLM inference or new human labels were generated (`$0.00` spend). All `25` frontier judge-benchmark pairs reuse the **frozen** `temperature=0` judge probability forecasts from Experiment 28/39 (`study_a_bundle.npz`, `sha256: a6271b7a601cebae16a5e7ca4e084312dafa861b98bb8645390cfd9f15326441`), evaluated strictly out-of-sample across **5 group-clustered cross-validation folds** (`make_group_folds`, seed `Z.seed(64, 0, ds_idx)`).
   - **Pre-registered vs. post-hoc:** In `H64-M1`, $\kappa_{\mathrm{HM}} > \kappa_{\mathrm{HH}} \land \mathrm{Skill}_{\mathrm{raw}} < 0$ and $A_{\mathrm{HM}} > A_{\mathrm{HH}} \land \mathrm{Skill}_{\mathrm{raw}} < 0$ are **pre-registered** (`PROTOCOL.md:72`), whereas $\kappa_{\mathrm{HM}} > \kappa_{\mathrm{HH}} \land \mathrm{Skill}_{\mathrm{hard}} < 0$ (`4/25` Holm-significant pairs) directly tests the hard-verdict setting of Lean `T3b` and is **post-hoc**.
2. **Metric definitions, ranges, and direction ("higher vs. lower is better"):**
   - **Multiclass Brier risk** (used on `ChaosNLI SNLI`, `MNLI-m`, `alphaNLI`; range `[0, 2]`, *lower is better*): $S_{\mathrm{Brier}}(q, y) = \sum_{c=1}^K (q_c - \mathbb{1}[y=c])^2$.
   - **Normalized Ranked Probability Score (`nRPS`)** (used on ordinal `DICES-350` and `DICES-990`; range `[0, 1]`, *lower is better*): $\frac{1}{K-1} \sum_{k=1}^{K-1} (F_k(q) - F_k(y))^2$.
   - **Proper-score skill** (`skill_raw`, `skill_hard`, `skill_cal`; range `(-\infty, 1]`, *higher is better*; `< 0` means strictly worse than cross-fitted human base rate): $\mathrm{Skill} = 1 - \frac{\mathbb{E}[\mathrm{risk}_{\mathrm{judge}}]}{\mathbb{E}[\mathrm{risk}_{\mathrm{base}}]}$.
   - **Pairwise human–human vs. human–machine agreement & Cohen's $\kappa$** (range `A \in [0, 1]`, $\kappa \in [-1, 1]$, *higher = stronger agreement*): exact finite-population item-level expectation over $\binom{m_i}{2}$ human pairs (`a_hh`, `k_hh`) vs. judge hard argmax (`a_hm`, `k_hm`).
   - **Shannon entropy ratio** (`entropy_ratio_judge_over_human`, `> 0`, `1.0` = matched human uncertainty; `< 1` = overconfident entropy collapse).
3. **Subtraction order of every reported difference:**
   - `da = a_hm - a_hh` (`> 0` indicates super-human raw agreement).
   - `dk_kappa = kappa_hm - kappa_hh` (`> 0` indicates super-human $\kappa$).
   - `est_cal_gain = skill_cal - skill_raw` (`> 0` indicates calibration improved proper-score skill).
4. **Resampling units & multiple-testing correction:**
   - All `B = 4,000` bootstrap draws use **group-clustered resampling** (`boot_weights_grouped(d["groups"])`): **`ChaosNLI SNLI` resamples by Flickr image cluster (`groups`), while `MNLI-m`, `alphaNLI`, `DICES-350`, and `DICES-990` resample by item (`groups`)**.
   - **Multiplicity:** Family-wise error across all `25` judge-benchmark pairs is controlled via **Holm–Bonferroni** (`holm_bonferroni`) on one-sided bootstrap $p$-values `(1 + #{draw <= 0}) / (B + 1)` (`dk > 0`, `da > 0`) and `(1 + #{draw >= 0}) / (B + 1)` (`skill_raw < 0`, `skill_hard < 0`). `H64-M2` Spearman rank correlations are computed **within compatible metric families** (`DICES` $n=10$ ordinal nRPS; `ChaosNLI` $n=15$ multiclass Brier; plus per-dataset $n=5$ checks), with 95% pair-bootstrap CIs (`4,000` draws).
5. **Calibrator specifications:**
   - 5-fold cross-fitted per-judge calibration uses `src/judge_scores/calibration.py` (`calibration_split`, `L-BFGS-B` optimization minimizing cross-validated proper loss with ridge penalty $\lambda = 10^{-3}$).
