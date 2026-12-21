# Experiment 111 Protocol: Multi-Frontier (3-Company) & Above-Base-Rate Model-Output Human-Rating Judge Selection (`CodeSpec-A` / `CodeSpec-B`)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/111_multi_frontier_above_base_rate_codespec_human_ratings_selection_start_21Dec2026/PROTOCOL.md>

**TLDR:** Pre-analysis protocol for a **`post hoc`** multi-tier (`11` judges across `3` frontier companies + API + open-weight) and strictly above-base-rate (`skill > 0`) judge-selection study on two task-disjoint 6-class formal code-specification human-rating sets (`CodeSpec-A` and `CodeSpec-B`), using strictly task-disjoint leak-free outer splits and cross-pool transfer (`$0.00` spend, frozen forecasts and de-identified histograms).

- **Date:** 12-21-2026
- **Paper Classification (Honest Provenance):** Explicitly **`post hoc`** (`\posthoc`) on frozen 6-category (`0..5`) probabilistic judge forecasts and de-identified multi-annotator human rating histograms from a previously collected sister-study corpus. Never added to the paper's standalone preregistered (`\prereg`) confirmatory tally.
- **Purpose (Reviewer-2 Closure):** Directly tests two remaining limitations noted in `paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/06_limits.tex`:
  1. In both standalone confirmed model-output studies (Exps 99–100) and Humicroedit (Exp 94), every judge sits below the human base rate (`skill < 0`) and comes from a 7-model small open-weight pool.
  2. Multi-frontier (multi-company) model-output pools where frontier judges beat the human base rate (`skill > 0`) and exhibit cross-set calibration divergence had not yet been evaluated under our leak-free selection-regret framework.

## Datasets (De-Identified, Task-Disjoint, $K = 6$ Ordinal Ratings `0..5`)
1. **`CodeSpec-A`:** `25` distinct programming/specification tasks, `100` agent-generated formal code-specification outputs (`4` outputs/task), `N = 318` human ratings (de-identified per-item count histograms `c0..c5`).
2. **`CodeSpec-B` (primary `S20`):** `20` clean non-placeholder tasks (excluding the `5` pre-identified placeholder-gold tasks), `60` model-generated formal code-specification outputs (`3` outputs/task), `N = 156` expert human ratings. Sensitivity **`CodeSpec-B-all` (`S25`)**: all `25` tasks, `75` outputs, `N = 195` ratings.
3. **`CodeSpec-Pool` (`S45`):** Pooled clean union of `CodeSpec-A` and `CodeSpec-B` (`45` distinct tasks, `160` outputs, `N = 474` ratings; sensitivity `S50`: `50` tasks, `175` outputs, `N = 513` ratings). Zero task overlap between `CodeSpec-A` and `CodeSpec-B`.

## Candidate Judge Pools (`11` Frozen Judges, `$0.00` New Calls)
1. **`All-11` (Multi-Tier Pool, 11 judges):**
   - *4 Frontier CLI judges (3 companies):* `gpt-6-astra` (OpenAI Codex CLI), `gemini-4-argon-high` (Google Antigravity CLI), `gemini-4-neon-high` (Google Antigravity CLI), `claude-opus-5-5-high` (Anthropic).
   - *4 API judges:* `gpt-5.4-verbal`, `gpt-5.4-native`, `gpt-4.1-verbal`, `gpt-4.1-native`.
   - *3 Open-weight judges:* `gpt-oss-20b-verbal`, `qwen3-8b-native`, `qwen3-8b-verbal`.
2. **`Frontier-4` (Multi-Company Frontier Pool, 4 judges):** `gpt-6-astra`, `gemini-4-argon-high`, `gemini-4-neon-high`, `claude-opus-5-5-high`.
3. **`Above-Base-Rate` Sub-Pool (`skill > 0`):**
   - *(a) Oracle `skill > 0` sub-pool:* restricted on each set to judges whose full-set raw `nRPS` skill exceeds `0` (testing whether proper-score selection still matches or beats correlation when every candidate judge beats the human base rate).
   - *(b) Leak-free `Train-Filtered` sub-pool:* on each validation split, restrict to judges with validation raw `nRPS` skill `> 0` (falling back to validation-best `nRPS` if empty) before selecting by `nRPS`, Spearman, or Pearson.
- **Missing-Item Rule:** `10/11` judges cover `175/175` items (`100%`); `qwen3-8b-verbal` has `1` invalid row on `CodeSpec-A` (`99/100` valid, `75/75` on `CodeSpec-B`). Primary `All-11` analysis uses common-valid items (`99/100` on `CodeSpec-A`, `60/60` on `CodeSpec-B`, `159/160` on `S45`); a uniform `1/6` imputation sensitivity on `100%` of items (`100/100`, `160/160`) is co-reported. `Frontier-4` uses `100%` of items (`100/100`, `60/60`, `160/160`).

## Leak-Free Task-Disjoint Evaluation Design
- **Outer Task-Cluster Bootstrap (Strict Zero-Overlap Rule):** Following the Round 1 Mega-QA leak-free design (`Exps 104, 106`), for each replicate `rep` in `1..B` (`B = 1,000`, fixed seed `202612111`), draw multinomial task-cluster bootstrap weights `boot_w` over the `T` unique tasks, and across `S = 50` random splits per replicate:
  1. Partition the `T` **unique** tasks into strictly disjoint `v_tasks` (`M_val` tasks) and `t_tasks` (`T - M_val` tasks) **first**.
  2. Expand each side by `boot_w` (`assert len(np.intersect1d(vi_tasks, ti_tasks)) == 0` on every split; fallback to unweighted unique tasks if `len(vi_tasks) < 2` or `len(ti_tasks) < 2`).
- **Validation Budgets (`M_val` tasks):**
  - `CodeSpec-Pool` (`S45`, `45` tasks): primary `M_val = 28` tasks ($\approx 100$ items, matching the paper's $n = 100$ benchmark) / `17` test tasks, plus half-split `M_val = 22` ($\approx 78$ items) and budget curve `M_val in {6, 12, 22, 28}`.
  - `CodeSpec-A` (`25` tasks): primary half-split `M_val = 12` ($\approx 48$ items) / `13` test tasks, plus `M_val = 6` ($\approx 24$ items).
  - `CodeSpec-B` (`S20`, `20` tasks; `S25` sensitivity): primary half-split `M_val = 10` (`30` items) / `10` test tasks, plus `M_val = 5` (`15` items).
- **Validation Rating Modes:**
  1. Full validation item rating histograms (matching `Exps 93, 94, 98, 106`).
  2. Single-rater validation subsampling `k = 1` (`1` human rating drawn per validation item, matching realistic `k = 1` validation).
- **Cross-Pool Shift Transfer (`CodeSpec-A -> CodeSpec-B` and `CodeSpec-B -> CodeSpec-A`):**
  - `B = 1,000` paired task-cluster bootstrap draws on source tasks (selection) and target tasks (evaluation) with `0` shared tasks, `0` shared items, and disjoint rater cohorts, under both as-is deployment (`H4`) and source-fitted log-linear temperature+bias recalibration (`H3`).
- **Metrics & Inference:**
  - Primary: held-out test `nRPS` regret difference in skill points: `100 * (R_test(j_corr) - R_test(j_nrps)) / R_test(base_rate)` (positive = proper-score selection wins), matching `Exp 94` and `Exp 106` exactly.
  - Secondary: smoothed cross-entropy (`CE`, $\varepsilon = 10^{-3}$ and $10^{-6}$, nats), `100 * TVD`, within-pool log-linear recalibration (`H3`), and two-sided bootstrap p-values (`min(1, 2 * min((1 + #{<=0})/(B+1), (1 + #{>=0})/(B+1)))`) with Holm–Bonferroni adjustment across the primary pool-by-set family.
- **Double-Blind Anonymization Guarantee:** All exported files in `data/` use synthetic indices (`A_000..A_099`, `B_000..B_074`, `A_T00..A_T24`, `B_T00..B_T24`) with zero rater identifiers, zero source benchmark names, and zero author/institution strings.
