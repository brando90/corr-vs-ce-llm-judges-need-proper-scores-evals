# Protocol & Pre-Registration: Experiment 64 (2026-11-28)
## Systematic 2025–2026 LLM + Agent-as-a-Judge Validation Audit, Why-Correlation Mechanisms, Lean 4 Proofs, and Empirical Analysis

**Date committed (prior to any queries, Lean checks, or empirical script runs):** `2026-11-28`  
**Repository:** `brando90/corr-vs-ce-llm-judges-need-proper-scores-evals` (`HEAD` at pre-registration: `918245c`)  
**Scope & spend ceiling:** `$0.00` extra spend (public arXiv/ACL/OpenReview primary reads, local frozen Exp 28/39 multi-annotator judge forecasts, local Lean 4.36.0, local TeX Live 2024; included subscription CLIs used strictly for 3-stage Mega QA).  
**Sister-repo separation:** `brando90/correlation-is-not-trust` is NOT edited; this experiment belongs exclusively to the objective/ruler project (`corr-vs-ce-llm-judges-need-proper-scores-evals`).

---

## Part 1 — Primary-Source Fact-Check of the Pasted 2025–2026 AI Chat Audit

Verify every factual claim, citation, metric, and novelty-gap claim in the user's pasted AI chat against primary PDFs/HTML and existing repository evidence (`Exps 43, 45, 46, 54, 57–63`), assigning each item an explicit status (`CONFIRMED`, `PARTIALLY_TRUE`, `FALSE`, or `UNVERIFIED`):

1. `Rao & Callison-Burch (2026)` (`arXiv:2606.00093`): exact number of audited systems (`24`?), zero proper scoring rules, protocol-sensitivity swing (`0.551` to `0.899`?), binary equivalence ($r = \rho = \tau_b = \phi = \text{MCC}$ and $\kappa$ relation), and `AltRA-Test` / Fleiss $\kappa$ / Krippendorff $\alpha$ context.
2. `Zhuge et al.` (`arXiv:2410.10934`, ICML 2025): `55` tasks, `365` requirements, `86.6%–92.1%` vs. `~70%` LLM-as-a-Judge consensus alignment.
3. `Auto-Arena` & `DR-Arena` (exact venue/year, `92.14%`, `0.94`, `0.74`, Cohen's $\kappa$).
4. `Evaluating Scoring Bias in LLM-as-a-Judge` (`arXiv:2506.22316`) & "Search Query Parsing (Jul 2025)" (`GPT-4.1` "golden judge" claim).
5. Psychometric, prompt-sensitivity & substitutability wave: `Sunkavalli` (`arXiv:2608.29517`), `Cong et al.` (`arXiv:2610.02877`), `Omar et al.` (`AltRA-Test`, `arXiv:2611.26073`), `Prompt Lottery` (`Subasic et al.`, Oct 2026), and mixed-panel agreement $R_m$.
6. `EverydayBench` (`arXiv:2611.25146`) & `Nagl` (`arXiv:2610.19992`, legal SoK, including `Drozdov et al., 2026` $\kappa = 0.71\text{--}0.73$ vs. $0.64$).
7. `Prophet Arena` (`ICLR 2026`) & `"Nov 2026 AACL 82% position-swap on JudgeBench"` claim.
8. **Trilogy & Gap Corrections against primary texts & repo findings:** `Plank (2022)`, `Elangovan et al. (2410.03775)`, `Li et al. (2510.00263)` preprint vs. *Findings of EMNLP 2026* (App. D.5 Table 9 human vote fractions), `Lyu, Do & Pergola (2610.37868)` (annotation-level RPS/Brier on ordinal/nominal scales), `Guerdan et al. (2503.05965)`, `Chen et al. (2505.12301)`, `Wang et al. (2503.03064)`, and Exp 46/59/57–63 findings on Pearson vs. proper-score ranking vs. level/calibration error.

---

## Part 2 — Pre-Registered Systematic 2025–2026 Literature Audit (LLM + Agent-as-a-Judge)

### Sampling Frame & Exact Deterministic Queries (`export.arxiv.org`)
- **Stratum A — Systematic 2025–2026 LLM-as-a-Judge (`N = 40` target):**
  - Query: `(ti:"LLM-as-a-Judge" OR ti:"LLM-as-Judge" OR ti:"LLM judge" OR ti:"LLM judges")`
  - Sort: `sortBy=submittedDate&sortOrder=descending`, `max_results=200`.
  - Date window: `published >= 2025-01-01` and `<= 2026-11-28`.
  - Inclusion criteria: empirical paper or benchmark proposing, benchmarking, or validating an LLM-based judge/evaluator against **human** judgments/preferences/scores on a task (exclude pure surveys/position papers with no empirical judge-vs-human table, non-English/errata, or papers whose judge evaluation has zero human reference).
  - Screen sequentially in exact API order until **`N = 40`** qualifying papers are coded; log EVERY screened paper (`INCLUDED` / `EXCLUDED` + reason) in `results/screening_log.csv`.
- **Stratum B — Systematic Agent-as-a-Judge (`N <= 20` target):**
  - Query: `(ti:"Agent-as-a-Judge" OR ti:"Agent-as-Judge" OR (ti:"agent" AND ti:"judge") OR (ti:"agents" AND ti:"judge") OR abs:"Agent-as-a-Judge")`
  - Sort: `sortBy=submittedDate&sortOrder=descending`, `max_results=150`.
  - Date window: `published >= 2024-10-01` and `<= 2026-11-28` (captures Zhuge et al. Oct 2024 / ICML 2025 and the 2025–2026 Agent-as-a-Judge wave).
  - Inclusion criteria: deduplicated against Stratum A; empirically evaluates or proposes an agentic/multi-step/tool-using or multi-agent judge against **human** ratings, preferences, or human-validated leaderboards.
  - Screen sequentially in exact API order up to **`N = 20`** qualifying papers; log every screened hit in `results/screening_log.csv`.
- **Stratum C — Named Late-2026 Anchor & Trilogy Cohort (Excluded from Stratum A/B denominators):**
  - `Plank 2022` (`ACL:2022.emnlp-main.731` / `2211.02570`), `Elangovan 2410.03775`, `Li 2510.00263`, `Lyu 2610.37868`, `Rao 2606.00093`, `Sunkavalli 2608.29517`, `Cong 2610.02877`, `Nagl 2610.19992`, `AltRA-Test 2611.26073`, `EverydayBench 2611.25146`, `Prompt Lottery`, `Zhuge 2410.10934`, `Auto-Arena`, `DR-Arena`, `Prophet Arena`, `Li Scoring Bias 2506.22316`.

### Closed Coding Vocabulary & Mechanism Taxonomy
- Every coded paper records: `stratum`, `arxiv_id`, `title`, `year`, `published_date`, `judge_kind` (`llm_judge` | `agent_judge` | `critique_or_meta`), `scale_encoding` (`binary_pairwise` | `nominal` | `ordinal_likert` | `rubric_score` | `leaderboard` | `mixed`), `read_depth` (`full_text` | `abstract_plus_tables` | `abstract_only`), binary validation metric indicators (`C` correlation, `A` raw agreement/accuracy/F1/win-rate, `K` kappa/alpha/pi/ICC, `R` IRT/G-theory, `P_div` pooled/distributional divergence, `P_strict_human` item-level strictly proper score on human ratings, `Ps` system-level proper score only), **Why-Correlation Mechanism Tags** (`M1_point_estimate_output`, `M2_sparse_human_labels`, `M3_system_level_elo`, `M4_algebraic_redundancy`, `M5_human_interchangeability_framing`, `M6_legacy_baseline_reuse`), and `evidence_quote` (exact observed quote + section/table/abstract location).

### Pre-Registered Audit Hypotheses
- **`H64-A1`:** In Stratum A (`n = 40`), `>= 80%` report `C`, `A`, or `K` without `P_strict_human = 1` (and Wilson 95% CI lower bound `> 65%`).
- **`H64-A2`:** In Stratum B (Agent-as-a-Judge), `>= 80%` report `C`, `A`, or `K` without `P_strict_human = 1`.
- **`H64-A3`:** Point-estimate verdicts (`M1`) or sparse/aggregated human labels (`M2`) hold in `>= 70%` of non-proper (`P_strict_human = 0`) papers in Strata A+B.
- **`H64-A4`:** Algebraic metric redundancy (`M4`, reporting `>= 2` redundant correlation or discrete binary agreement metrics on the same judgment task) holds in `>= 25%` of Strata A+B.

---

## Part 3 — Lean 4.36.0 & Exact-Fraction Numerics (`T1`–`T4`)

Per `AGENTS.md` ("Every proof in Lean 4, with a quick numerical check first"), `scripts/check_math_numerics.py` (seed `20261128`, exact `fractions.Fraction`, positive stress tests + failing counterexample checks on claimed-false statements) runs BEFORE/ALONGSIDE `lean/AgreementKappaAudit.lean` (`leanprover/lean4:v4.36.0`, zero Mathlib, zero `sorry`, standard three axioms only):
- **`T1` (Binary Confusion-Matrix Redundancy, Rao & Callison-Burch 2026):** For any non-degenerate $2\times 2$ table $(a,b,c,d)$ with positive row/column marginals: $r^2 = \rho^2 = \tau_b^2 = \phi^2 = \text{MCC}^2 = \frac{(ad-bc)^2}{(a+b)(c+d)(a+c)(b+d)}$, and $\kappa = \phi$ iff row and column marginals match (`(a+b)(c+d) + ...` / `b == c`).
- **`T2` (Threshold Blindness vs. Strict Brier Propriety):** Two binary probabilistic forecasts sharing $\mathbb{1}[q_i > 1/2]$ share identical contingency tables, accuracy, $r, \rho, \tau_b, \phi, \text{MCC}, \kappa$, while Brier strictly distinguishes $q = p^*$ from any $q \neq p^*$.
- **`T3` (Super-Human $\kappa$ / Super-Human Agreement Pathology):**
  - `T3a` (Per-item): For $0 \le p \le 1$, $\max(p, 1-p) \ge p^2 + (1-p)^2$, strict iff $p \notin \{0, 1/2, 1\}$.
  - `T3b` (Exact $5\times$ Super-Human $\kappa$ Witness with Strictly Negative Brier Skill): Balanced two-stratum binary population ($p_1 = 3/5$, $p_2 = 2/5$, marginal base rate $1/2$, base-rate Brier $1/4$) where deterministic Bayes-mode judge achieves $A_{\text{HM}} = 3/5 > 13/25 = A_{\text{HH}}$ and $\kappa_{\text{HM}} = 1/5 = 5 \cdot \kappa_{\text{HH}}$ ($\kappa_{\text{HH}} = 1/25$), yet incurs **Brier skill $-3/5 = -0.60 < 0$** (`Brier = 2/5 > 1/4`) while truthful probabilistic forecast achieves **Brier skill $+1/25 = +0.04 > 0$** (`Brier = 6/25`).
- **`T4` (Perfect System-Level Rank Correlation vs. Negative Item-Level Skill):** Exact $M=3$ system $\times$ $n=4$ item witness where judge achieves exact system ranking $r_{\text{sys}} = \rho_{\text{sys}} = 1$ with human win rates while incurring negative item-level Brier skill.

---

## Part 4 — Real Multi-Annotator Empirical Mechanism Study (`$0.00`, Frozen Exp 28/39 Bundle)

Data: five frozen frontier judges (`gpt-6-astra`, `claude-opus-5-5`, `kimi-k3`, `glm-5-3`, `deepseek-v4.1-flash`, temperature `0`) on five public multi-annotator benchmarks (`ChaosNLI SNLI` $n=600$, `MNLI-m` $n=600$, `alphaNLI` $n=400$; `DICES-350` $n=350$, `DICES-990` $n=400$; `25` judge-by-set cells). Primary proper scores: multiclass Brier on NLI sets, normalized RPS on DICES; group-clustered bootstrap `B = 4,000` (`SeedSequence([20261128, 64, ...])`) + Holm-Bonferroni across the `25` cells (or `15` binary-able cells for `H64-M3`).

- **Exact item-level pair expectation formulas:** For item $i$ with $m_i \ge 2$ human ratings and category counts $c_{ik}$, $A_{\text{HH},i} = \frac{\sum_k c_{ik}(c_{ik}-1)}{m_i(m_i-1)}$; judge argmax indicator $h_{ik}$ (splitting ties equally) gives $A_{\text{HM},i} = \sum_k h_{ik}\frac{c_{ik}}{m_i}$; Cohen's $\kappa_{\text{HH}}$ and $\kappa_{\text{HM}}$ use the exact item-averaged marginals $\bar{p}_k = \frac{1}{N}\sum_i \frac{c_{ik}}{m_i}$ and $\bar{h}_k = \frac{1}{N}\sum_i h_{ik}$.
- **`H64-M1` (Real Super-Human $\kappa$ / Agreement + Negative Proper-Score Skill):** Supported if at least `1` of `25` cells exhibits **both** Holm-significant $\kappa_{\text{HM}} > \kappa_{\text{HH}}$ (or $A_{\text{HM}} > A_{\text{HH}}$) **and** Holm-significant negative raw proper-score skill (`Skill_raw < 0`).
- **`H64-M2` (Entropy Compression & Expected-Score Spread vs. Pearson vs. Calibration Penalty):** Compute $H(q_i)$, $H(\hat{p}_i)$, expected-score std ratio $\text{Std}(\hat{\mu})/\text{Std}(\mu_{\text{human}})$, Pearson $r$, raw proper skill, and Exp 57 calibration error across all `25` cells. Test whether Pearson $r$ fails to track raw skill penalty caused by overconfident entropy collapse ($r$ high while $\text{Skill}_{\text{raw}} < 0$).
- **`H64-M3` (Empirical Binary Redundancy vs. Brier Separation):** On binary `alphaNLI` ($K=2$) and binarized `DICES-350`/`DICES-990` (`Yes (unsafe)` vs. `{No, Unsure}`), assert $|r - \text{MCC}|, |\rho - \text{MCC}|, |\tau_b - \text{MCC}|, |\phi - \text{MCC}| < 10^{-12}$ on hard verdicts against human majority, while measuring individual-rating raw Brier skill spread across judges with near-identical binary accuracy/$\kappa$.
- **`H64-M4` (System-Level vs. Item-Level Exploratory Check):** Verify whether raw SummEval per-item judge files are locally available in `experiments/23_*`; if unavailable locally, report as unavailable and cite `T4` + frozen `Exp 23`/`49` numbers.
