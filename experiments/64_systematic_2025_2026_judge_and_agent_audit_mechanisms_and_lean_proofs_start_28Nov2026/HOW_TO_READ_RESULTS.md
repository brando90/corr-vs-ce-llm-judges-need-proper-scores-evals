# How to Read Experiment 64 Results (`2026-11-28`)

**Date:** `2026-11-28`

This folder organizes four complementary pillars behind *Experiment 64*, documented according to `AGENTS.md` reporting rules:

---

## 1. File Map

1. **Primary-Source Fact-Check ([FACTCHECK_PASTED_CHAT.md](FACTCHECK_PASTED_CHAT.md)):** Line-by-line verification of every paper, venue, number, and novelty-gap claim in the pasted AI chat audit (`CONFIRMED` / `PARTIALLY_TRUE`), backed by primary PDFs/HTML and local experiments `43, 45, 46, 57–63, 67`.
2. **Registered search and descriptive census:**
   - [PROTOCOL.md](PROTOCOL.md) (frozen at `9bd9789` before running any queries; note on `PROTOCOL.md:58`: the $2 \times 2$ $\kappa = \phi \iff b = c$ biconditional requires non-zero association $ad - bc \neq 0$, as proved by the `(4,2,6,3)` counterexample with $\kappa = \phi = 0$).
   - [results/screening_log.csv](results/screening_log.csv): sequential API-order screening log across `64` Stratum A candidate papers (`40` included, `24` excluded) and `70` Stratum B candidate papers (`20` included, `50` excluded; `134` total screened).
   - [results/systematic_census.csv](results/systematic_census.csv): closed-vocabulary coding (`C`, `A`, `K`, `R`, `P_div`, `P_strict_human`, `Ps`) + six structural why-correlation mechanism tags (`M1`–`M6`) across Strata A (`n=40`), B (`n=20`), and C (`n=16` named anchors, excluded from A/B denominators). Note: `evidence_quote` contains coder summaries with section/table pointers; only explicitly quoted text is verbatim.
   - The retained sample includes human exam performance as a difficulty reference in A and single-model judges of agent outputs in B. The multiple-metric flag includes measures on different scales or units. The four registered hypotheses are recorded as unevaluated. Wilson intervals are binomial reference intervals for the coded fractions and do not capture selection or coding uncertainty.
   - [results/audit_summary.json](results/audit_summary.json) & [results/fig1_systematic_audit_and_mechanisms.png](results/fig1_systematic_audit_and_mechanisms.png).
3. **Formal Theorems & Deterministic Exact Numerics (`T1`–`T4`):**
   - [lean/AgreementKappaAudit.lean](lean/AgreementKappaAudit.lean) + [lean/compile_output_28Nov2026.txt](lean/compile_output_28Nov2026.txt) (core Lean `4.36.0`, zero Mathlib, `9` public theorems, zero `sorry`, only standard axioms).
   - [scripts/check_math_numerics.py](scripts/check_math_numerics.py) + saved output [results/math_numerics_output_28Nov2026.txt](results/math_numerics_output_28Nov2026.txt): exact `fractions.Fraction` verification (`9/9 PASS`) + failing counterexamples.
4. **Real Multi-Annotator Empirical Mechanisms (`$0.00`, Frozen Exp 28/39 Bundle):**
   - [results/kappa_vs_skill_real.csv](results/kappa_vs_skill_real.csv), [results/compression_vs_skill_real.csv](results/compression_vs_skill_real.csv), [results/binary_redundancy_real.csv](results/binary_redundancy_real.csv), [results/mechanisms_summary.json](results/mechanisms_summary.json), and [results/fig2_superhuman_kappa_vs_proper_skill.png](results/fig2_superhuman_kappa_vs_proper_skill.png).

---

## 2. Mandatory Methodological Disclosures (`AGENTS.md`)

1. **Split status and prior exposure (frozen reuse):**
   - No new LLM inference or new human labels were generated (`$0.00` spend). All `25` frontier judge-benchmark pairs reuse the **frozen** `temperature=0` judge probability forecasts from Experiment 28/39 (`study_a_bundle.npz`, `sha256: a6271b7a601cebae16a5e7ca4e084312dafa861b98bb8645390cfd9f15326441`), previously analyzed in this project. The base rate and calibrator are fitted on the other four of **five group-level folds** for each evaluation item (`make_group_folds`, seed `Z.seed(64, 0, ds_idx)`).
   - **Pre-registered vs. post-hoc:** In `H64-M1`, $\kappa_{\mathrm{HM}} > \kappa_{\mathrm{HH}} \land \mathrm{Skill}_{\mathrm{raw}} < 0$ and $A_{\mathrm{HM}} > A_{\mathrm{HH}} \land \mathrm{Skill}_{\mathrm{raw}} < 0$ are **pre-registered** (`PROTOCOL.md:72`), whereas $\kappa_{\mathrm{HM}} > \kappa_{\mathrm{HH}} \land \mathrm{Skill}_{\mathrm{hard}} < 0$ (`4/25` Holm-significant pairs) directly tests the hard-verdict setting of Lean `T3b` and is **post-hoc**.
2. **Metric definitions, ranges, and direction ("higher vs. lower is better"):**
   - **Multiclass Brier risk** (used on `ChaosNLI SNLI`, `MNLI-m`, `alphaNLI`; range `[0, 2]`, *lower is better*): $S_{\mathrm{Brier}}(q, y) = \sum_{c=1}^K (q_c - \mathbb{1}[y=c])^2$.
   - **Normalized Ranked Probability Score (`nRPS`)** (used on ordinal `DICES-350` and `DICES-990`; range `[0, 1]`, *lower is better*): $\frac{1}{K-1} \sum_{k=1}^{K-1} (F_k(q) - F_k(y))^2$.
   - **Proper-score skill** (`skill_raw`, `skill_hard`, `skill_cal`; range `(-\infty, 1]`, *higher is better*; `< 0` means strictly worse than cross-fitted human base rate): $\mathrm{Skill} = 1 - \frac{\mathbb{E}[\mathrm{risk}_{\mathrm{judge}}]}{\mathbb{E}[\mathrm{risk}_{\mathrm{base}}]}$.
   - **Pairwise human–human vs. human–machine agreement & Cohen's $\kappa$** (range `A \in [0, 1]`, $\kappa \in [-1, 1]$, *higher = stronger agreement*): exact finite-population item-level expectation over $\binom{m_i}{2}$ human pairs (`a_hh`, `k_hh`) vs. judge hard argmax (`a_hm`, `k_hm`). A tied argmax is broken uniformly. Hard-verdict skill averages the proper loss of the possible one-hot verdicts over that tie break. The distinct binary-majority analysis (`H64-M3`) assigns exact 50% ties to the positive class for both the judge and the human vote fraction.
   - **Shannon entropy ratio** is mean judge forecast entropy divided by mean empirical human-rating entropy. A ratio below one indicates lower average forecast entropy. The nominal NLI expected scores use the frozen integer class coding; their correlations depend on that coding.
3. **Subtraction order of every reported difference:**
   - `da = a_hm - a_hh` (`> 0` indicates super-human raw agreement).
   - `dk_kappa = kappa_hm - kappa_hh` (`> 0` indicates super-human $\kappa$).
   - `est_cal_gain = skill_cal - skill_raw` (`> 0` indicates calibration improved proper-score skill).
4. **Resampling units & multiple-testing correction:**
   - The `B = 4,000` within-dataset bootstrap draws use **group-clustered resampling** (`boot_weights_grouped(d["groups"])`): **`ChaosNLI SNLI` resamples by Flickr image cluster (`groups`), while `MNLI-m`, `alphaNLI`, `DICES-350`, and `DICES-990` resample by item (`groups`)**.
   - **Multiplicity & exploratory inference:** Within each endpoint separately, the analysis applies **Holm–Bonferroni** across the `25` judge-benchmark pairs (`holm_bonferroni`) to one-sided percentile-bootstrap $p$-values `(1 + #{draw <= 0}) / (B + 1)` (`dk > 0`, `da > 0`) and `(1 + #{draw >= 0}) / (B + 1)` (`skill_raw < 0`, `skill_hard < 0`). An endpoint’s adjusted value accounts for the 25 pairs within that endpoint only. The bootstrap holds cross-fitted forecasts fixed. `H64-M2` Spearman rank correlations are computed **within compatible metric families** (`DICES` $n=10$ ordinal nRPS; `ChaosNLI` $n=15$ multiclass Brier; plus per-dataset $n=5$ checks). The protocol specified no threshold for “high” Pearson correlation. The reported pair-bootstrap 95% CIs (`4,000` draws) and ordinary Spearman $p$-values are **exploratory descriptive summaries** because observations across judge-dataset pairs share judges and benchmarks. `H64-M4` checks for the per-item consistency inputs, Experiment 23's cached aggregate `diagnostics.csv`, and the saved Experiment 49 result (raw SummEval ratings are not stored under Experiment 23; document-bootstrap Spearman estimates are reused from Experiment 49).
5. **Calibrator specifications:**
   - 5-fold cross-fitted per-judge calibration uses `src/judge_scores/judge_scores/calibration.py` (`calibration_split`), fitting an affine-logit calibration map minimizing rating-weighted **training-fold cross-entropy** from identity initialization with ridge penalty $\lambda = 10^{-3}$ via `L-BFGS-B` (`maxiter = 500`).
