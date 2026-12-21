## Round 4 Light QA — `34da2eb`

Verified against [GitHub main HEAD](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/commit/34da2eb6f85a326137313b0134a2b98bd488d30b). **1 model, 1 stage.**

| Check | Result |
|---|---|
| Exp 110 Lean 4.36.0 | **PASS** — freshly compiled all 25 theorems, including all 18 reported declarations. Zero `sorry`, only three standard axioms. No vacuous hypotheses identified. |
| Exp 110 numerics | **PASS** — 40,200 sampled cases, exact witnesses, two byte-identical reruns. |
| Exp 111 task/item separation | **PASS** — 1,050,000 partitions replayed, zero overlap. Original source identifiers also confirm zero cross-pool overlap. |
| Exp 111 paper numbers | **PASS** — 88/88 table values match at displayed precision. |
| Exp 101c | **PASS** — byte-identical reproduction. Correctly labeled descriptive/post hoc. |
| Paper verification | **PASS** — `verify_numbers.py` 190/190, experiment pytest 6/6. |
| Page budget | **PASS** — 15 total pages, eight main-body pages, zero main-body lines on page 9. |
| Anonymization | **PASS** for PDF, TeX, bibliography and Exp 111 `data/`. Source-package caveat below. |

## Required fixes

1. **Exp 111 — oracle leakage.** `run_exp111.py:442–453,478–483` selects Above-Base judges using full-dataset ratings, including test labels. The reported +4.27/+5.71 skill points are oracle-conditioned. Explicitly label these rows and qualify the “leak-free” caption in `B_overnight_appendix.tex:105`. Correct `04b_stress_tests.tex:47`, `06_limits.tex:3` and `01_intro.tex:46` accordingly.

2. **Exp 111 — protocol violation.** `PROTOCOL.md:26` requires the validation-best judge when no candidate beats base rate. `run_exp111.py:291–297` retains all judges instead. Empty candidate sets occurred in **28,614/50,000 CodeSpec-B splits**, 1,022/50,000 A splits and 1/50,000 pooled splits. Fix and rerun the validation-filtered sensitivity.

3. **Exp 110 — overstated Lean coverage.** The word-by-word match fails.
   - `strictMono_order_iff:218` establishes strict-order preservation. Spearman invariance is an additional inference.
   - `toy_any_recal_cal_ge:334` quantifies over rational recalibrators. Section 2 says “every recalibrator” without qualification.
   - `averaged_regret_Ici_le:378` explicitly assumes integrability and the exponential envelope. Preserve these hypotheses.
   - `02_theory.tex:25` overstates unbounded risk for bounded probability forecasts. Restrict unboundedness to unrestricted scalar forecasts.
   - Remove blanket “all claims Lean-checked” language, including the abstract. The consistency statements at lines 33 and 48 lack corresponding cited Lean theorems.

4. **Skill-point comparability.** The normalized ranked probability score difference and ×100 scaling agree. The denominator construction differs. Exp 111 (`309–318`) matches Exp 106’s test-derived base rate, whereas Exp 94 (`181`) estimates the base rate from the selection pool. Disclose this difference in the 20-set sensitivity.

5. **Formatting — visible collision.** Page 3, Equation 1 overlaps Remark 1 in the adjacent column. Confirmed visually and by the **47.38 pt** overfull box at `02_theory.tex:6`. Split the equation. Also resolve the **17.73 pt** appendix table overflow.

6. **Anonymized source package.** Exclude or sanitize `qa/`, `scripts/verify_numbers.py`, Exp 110’s absolute-path JSON report and Exp 111’s export script before anonymous distribution. They contain identifying strings.

**Statistical interpretation:** Exp 111 remains exploratory. Seven of eight primary estimates favor proper selection against each correlation, but **0/8** survive Holm correction for either comparator. Exp 101c’s reported +13.25/+8.98 skill points and respective HKSJ p-values 0.0039/0.0161 reproduce exactly.

Audit only. No manuscript or experiment files changed. The automatic approval policy blocked the private audit-log update.

**TLDR-end:** [corr-vs-ce: Round 4 Light QA] **GO-AFTER-FIXES**