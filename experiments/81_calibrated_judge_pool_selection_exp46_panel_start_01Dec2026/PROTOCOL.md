# Experiment 81 Protocol: Judge-Pool Selection Regret Across Raw, Valid-Native, and Pre-Calibrated Pools Using the Complete Experiment 46 Panel

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/81_calibrated_judge_pool_selection_exp46_panel_start_01Dec2026/PROTOCOL.md>

**As of:** 12-01-2026 (Pacific time). Pre-registered before any analysis script for Experiment 81 is written or executed. Orchestrator: Gemini 4 Carbon (High) in Antigravity CLI (`agy`) on `skampere1.stanford.edu` at base commit `08fedb6e72da23516203dbe512f290d334d221ce`.

**TLDR:** Test why earlier experiments point in different directions when one judge is chosen from a pool. Experiment 18 (its reconciliation run, `experiments/18_*/reconcile_single_judge_selection_21Nov2026/RECONCILE_11-21-2026.md`) and Experiment 20 (`experiments/20_*/RESULTS_11-21-2026.md`) reported, on `75` real expert-rated artifacts, that selecting one judge by cross-entropy (CE, individual-rating log loss) was ahead of selecting by `Pearson` correlation in a closed pool of `15` native-probability judges, and that `Pearson` selection was ahead in a `44`-judge historical `3`-vote pool (a toy synthetic `24`-candidate pool in Experiment 18 also favored `CE`). Experiment 59 (`5`-judge frontier pool, `ChaosNLI` and `DICES`) reported the opposite for its own pool: `Pearson-then-calibrate` [`path A`] had lower selection regret than `3`-fold cross-validated calibrated proper-score selection [`path B`] in all `20` cells, and a sensitivity analysis that was not pre-registered found that selecting by the raw proper score then calibrating the winner [`path C`] had lower regret than correlation in all `8` `DICES` cells. These earlier results are retrospective (prior exposure), come from different pools, data and protocols, and are not treated here as confirmed; this experiment tests why, on a common panel, without assuming either direction. Using the **complete 17-judge Experiment 46 panel** on `ChaosNLI` SNLI/MNLI-m/alphaNLI and `DICES-350/990` (`150` tasks/set) plus the **7-judge panel** on `SummEval` consistency and relevance (`240` tasks/set), pre-register a head-to-head comparison of `path A` (`Pearson-then-calibrate`), `path B` (`CV calibrated proper score`), **`path C` (`raw proper-score select, then calibrate only the winner`)**, `path D` (`top-1 accuracy select, then calibrate`), `path E` (`Spearman-then-calibrate`), and `random_pick` across **three pool regimes**: (R1) full raw pool, (R2) valid native/low-invalid pool (excluding the verbalized entries with an overall invalid rate of `25%` or more: `llama3.2-1b|verbalized` [`100%`] and `qwen2.5-0.5b|verbalized` [`44%`]), and (R3) **domain-pre-calibrated pool** (judges pre-calibrated on a disjoint fold so selection compares calibrated forecasters directly without noisy 3-fold inner calibration on tiny budgets). Provider API spend: `$0.00`.

---

## 1. Question

Why did `Pearson-then-calibrate` (`path A`) beat cross-validated calibrated proper-score selection (`path B`) in Experiment 59? Two distinct mechanisms could explain it:

- **Mechanism M1 (Inner-calibration estimation noise):** Fitting `3` inner cross-validation multinomial-logit calibrators *for every candidate judge* on `16–66` single human ratings (`path B`) injects massive estimation variance that swamps small differences in calibrated skill, whereas `path C` (`select by raw matched proper score on L, then calibrate only the single chosen judge on L`) or selecting from an **already reasonably calibrated judge pool (Regime R3)** avoids inner-CV noise and lets proper-score selection win.
- **Mechanism M2 (Intrinsic correlation advantage at low label budgets):** Even against `path C` and even in a larger `15-to-17`-judge or pre-calibrated pool (Regimes R2 and R3), ranking judges by `Pearson` correlation of expected scores uses scalar signal more sample-efficiently than item-level proper scores at small $n \in \{10, 20, 40, 60\}$.

Testing M1 versus M2 pre-registered on the complete Experiment 46 `17`-judge (`ChaosNLI`/`DICES`) and `7`-judge (`SummEval`) panels settles whether proper-score judge selection fails in general or only when inner-CV calibration is forced onto every candidate at tiny budgets.

---

## 2. What Was Seen Before Freezing

- Experiment 46 complete local-panel scores (`experiments/46_*/results.md`, including our audit findings that `llama3.2-1b|verbalized` is `100%` invalid on all `750` `ChaosNLI`/`DICES` items, `qwen2.5-0.5b|verbalized` is `47–61%` invalid on 4 sets and constant on `alphaNLI`, and `11/12` local entries have negative raw skill) and Experiment 59/61/62 results on the 5-judge frontier pool, and the reported Experiment 18/20 pool-selection results named in the TLDR (read from their result files, not re-run here and not re-checked by recomputation).
- **Not computed or seen before freezing:** Any selection-regret simulation (`path A`, `B`, `C`, `D`, `E`, or `random_pick`) on the 17-judge `ChaosNLI`/`DICES` panel, the 15-judge valid pool, the 7-judge `SummEval` panel, or any pre-calibrated judge pool (Regime R3).

---

## 3. Data, Judge Pools, and SHA-256 Pins (Prior Exposure Declared)

All 7 datasets (`5` `ChaosNLI`/`DICES` sets $\times$ `150` tasks; `2` `SummEval` dimensions $\times$ `240` tasks = `15` articles $\times$ `16` systems) and all judge forecasts are fixed from Experiments 23, 28, and 46 (retrospective, prior exposure; zero new model calls):

- **Subset manifest:** `experiments/46_real_llm_judge_rank_reversal_corr_vs_proper_scores_start_27Nov2026/subset_ids.json` — SHA-256 `a6d204a5c351c076bfa77f536c6aa25a7c908c13a0a3eaa248d32e4d84f93cde`
- **ChaosNLI & DICES labels and 5 frontier judges:** Rebuilt via `experiments/28_*/runners/prepare.py` (`requests.jsonl` SHA-256 `6004ef74d41bfd99415900a4da7661361c2278c2da22db49217d2960d138ee64`; raw SHA-256s pinned in `experiments/39_*/data/SHA256SUMS.txt`) + `forecasts_11-23-2026.csv` (`54fbff95f21b17c3109a926005d6760c2c34dc058fcfbe50c72b56900184f8e2`).
- **SummEval consistency & relevance (`K=5` ordinal grades $1\dots 5$, `3` expert ratings/task, `G-Eval GPT-4` 20-sample histogram):** Rebuilt via `experiments/23_*/summeval/prepare.py` (`199a3493f34bdb3f598b41dbcd7786f3045efd11252f82da9017cf260b9f9176`; raw source SHA-256s verified inside `prepare.py` lines 17–30).
- **12 Local `llama.cpp` `Q4_K_M` Judge Forecast Files (`experiments/46_*/localjudges/*.jsonl`):**
  - `gemma-2-2b_native.jsonl` (`9807d8499d5871f43f6c145d4d28609e556c79eaa88acf4920f3c7894b311ebc`)
  - `gemma-2-2b_verbalized.jsonl` (`e1185046faba45ea6a1ba229b745de883c44a8ce00ad1f180f0f00058b62c5e5`)
  - `llama3.2-1b_native.jsonl` (`80826eb44d74d619b2531924fbfc1578a4737ba8f316f52607a0876301a71742`)
  - `llama3.2-1b_verbalized.jsonl` (`2e9d55fd239fc37e051249290367987a4f19c8ad7a4ce67e9a182f4a9d3be548` — `100%` invalid on ChaosNLI/DICES; retained in R1, excluded by pre-declared rule in R2)
  - `llama3.2-3b_native.jsonl` (`009c786196c2e3e2bf0f3a8cbc5f17a780bbb989add737a72c0dbeee995c70aa`)
  - `llama3.2-3b_verbalized.jsonl` (`ba4a85ddfb7cbfc102a6a4aadbabe96c1b506382caa33e3d36a8662357f4fcac`)
  - `qwen2.5-0.5b_native.jsonl` (`c4a140513df6f4a9d7d77be39ce9d2102071379764adf758642b83a0351b4a22`)
  - `qwen2.5-0.5b_verbalized.jsonl` (`4535c39060dca848e1b7a661382c7fddce78a8d6e2990575b582371565871283`)
  - `qwen2.5-1.5b_native.jsonl` (`748f94b04a3192031b4f28dc4bff5d6af51542e60dde1e4d133e183fd5b49372`)
  - `qwen2.5-1.5b_verbalized.jsonl` (`1d3f791c3eb346df0912f70ae3429fff23c9f94f6ae1ce335f472e83ccbe4286`)
  - `qwen2.5-3b_native.jsonl` (`afb4e8d07a81432cccd5ecb29a262e577ca77c6bc0bdf042ac58d0589e784eee`)
  - `qwen2.5-3b_verbalized.jsonl` (`75b3f6af681f1a0e882757e136c8971f1ac6868874c5cde01ce50561a45a1451`)

---

## 4. Three Pool Regimes, Feasible Budget Grid, Selection Paths, and Metrics

### 4.1 Three Pre-Declared Candidate Judge Pool Regimes
- **Regime R1 (Full Unfiltered Pool — full denominator retained):** All `17` judges on each `ChaosNLI`/`DICES` subset (`5` frontier + `12` local, keeping `llama3.2-1b|verbalized` as uniform with undefined correlation mapped to $-\infty$ as in Exp 59 Amendment A1) and all `7` judges on `SummEval` (`G-Eval GPT-4` + `6` local native).
- **Regime R2 (Valid-Output Pool — `< 25%` overall invalid rate, fixed from `qa/forecast_qa.json` without touching labels):** Drops only parse-broken verbalized entries (`llama3.2-1b|verbalized` [`100%` invalid] and `qwen2.5-0.5b|verbalized` [`44%` invalid]; keeps all `5` frontier judges + all `6` local `native` judges + `4` valid verbalized judges [`gemma-2-2b` `2.7%`, `qwen2.5-1.5b` `3.6%`, `qwen2.5-3b` `9.1%`, `llama3.2-3b` `12.9%` overall invalid; `15` judges total] on `ChaosNLI`/`DICES`, plus a `native-only + frontier` `11`-judge sub-table; on `SummEval` all `7` judges have `0%` invalid rate so R2 = R1).
- **Regime R3 (Domain-Pre-Calibrated Pool — direct test of Mechanism M1):** Each split partitions unique groups into **3 disjoint parts**: `precal_pool` (`30%` of groups: `~45` tasks on `ChaosNLI`/`DICES`, `5` articles = `80` tasks on `SummEval`), `selection_pool` $P$ (`35%` of groups: `~52` tasks on `ChaosNLI`/`DICES`, `5` articles = `80` tasks on `SummEval`), and `test_set` $T$ (`35%` of groups: `~53` tasks on `ChaosNLI`/`DICES`, `5` articles = `80` tasks on `SummEval`). **Small-part rule:** if a split leaves fewer than `5` groups in any of the three parts, that draw is skipped and counted as missing in the denominator of `200` (no replacement draw is made, and the count of skipped draws per cell is reported); the number of groups per set in the `150`-task subset was not verified here, and the helper prints it before running. Every candidate judge is first calibrated on `precal_pool` (one rating per task) so all candidates enter selection already calibrated above or near the base rate; selection then spends $n \in \{10, 20, 40\}$ single ratings from $P$ either **without further recalibration** (pure selection of calibrated judges: `Pearson` vs `raw proper score` vs `accuracy`) or **with pooled recalibration**.

### 4.2 Selection Label Budgets and Paths (`R_draws = 200` random group-disjoint splits per dataset)
- **Deterministic per-draw RNG (`draw_idx` $\in \{0,\dots,199\}$):** Every draw's pool/test group split (`50/50` 2-way in R1/R2; `30/35/35` 3-way in R3), `precal_pool` single-rating draws (in R3), labeled subsample $L \subset P$, single-rating draws $y_L$, group-grouped 3-fold inner CV assignment (`path_B`), and `random_pick` draw are generated from `np.random.default_rng(np.random.SeedSequence([20261201, 81, 1, regime_idx, set_idx, n_idx, draw_idx]))` with integer indices `regime_idx` $\in \{\text{R1}: 0,\; \text{R2}: 1,\; \text{R3}: 2\}$, `set_idx` $\in \{\text{snli}: 0,\; \text{mnli}: 1,\; \text{alphanli}: 2,\; \text{dices350}: 3,\; \text{dices990}: 4,\; \text{summeval\_con}: 5,\; \text{summeval\_rel}: 6\}$, and `n_idx` $\in \{10: 0,\; 20: 1,\; 40: 2,\; 60: 3\}$.
- **Regimes R1 & R2 split and budget grid:** 50/50 group-disjoint split into `pool` $P$ (`~75` tasks on `ChaosNLI`/`DICES`; `7` articles = `112` tasks on `SummEval`, `8` articles = `128` tasks in `T`) and `test` $T$. Because $|P| \approx 75$ on the `150`-task subset, the pre-registered label budget grid is **$n \in \{10, 20, 40, 60\}$ single human ratings** ($1$ rating drawn uniformly from each of $n$ randomly chosen tasks $L \subset P$; every budget satisfies $n \le |P|$ with zero clipping!). Inner folds for `path B` are grouped by image on `SNLI` and by source article on `SummEval` (incorporating Experiment 62's lesson up front!).
- **Six Selection Paths (every chosen judge in R1/R2 is calibrated on all of $L$ via `judge_scores.fit_calibrator` [Experiment 46/59 multinomial logit on `log q`, ridge `1e-3`] and evaluated on all human ratings of $T$):**
  1. **`path_A` (`Pearson-then-calibrate`):** Pick $\arg\max_j r(\mu_{q_j}(L), y_L)$, then calibrate winner on $L$.
  2. **`path_B` (`CV-calibrated proper score`):** Pick $\arg\min_j \text{CV}_3\text{-Risk}(q_j, y_L)$ under the matched primary proper score (group-respecting 3-fold CV), then calibrate winner on all of $L$.
  3. **`path_C` (`Raw proper score, then calibrate winner` — pre-registered primary contender!):** Pick $\arg\min_j \text{Raw-Risk}(q_j, y_L)$ under the matched primary proper score (zero inner calibration noise), then calibrate winner on $L$. Also evaluate `path_C_uncal` (use winner raw without recalibration, important at $n \in \{10, 20\}$ where calibration hurts per Exp 56).
  4. **`path_D` (`Top-1 accuracy, then calibrate`):** Pick $\arg\max_j \text{ind\_accuracy}(q_j, y_L)$, then calibrate winner on $L$.
  5. **`path_E` (`Spearman-then-calibrate`):** Pick $\arg\max_j \rho(\mu_{q_j}(L), y_L)$, then calibrate winner on $L$.
  6. **`random_pick`:** Uniform random choice among all pool judges, calibrated on $L$ (Experiment 61 comparator).

### 4.3 Primary Proper Scores, Regret, and Full Metric Table
- **Encoding-matched primary proper score $S$:** `Multiclass Brier` (and co-reported `CE`) on unordered `ChaosNLI SNLI`, `MNLI-m`, and binary `alphaNLI`; `normalized ranked probability score` (`nRPS`, the ranked probability score (RPS) divided by $K-1$, range $[0, 1]$, lower is better) on ordinal `DICES-350`, `DICES-990`, `SummEval consistency`, and `SummEval relevance`.
- **Selection regret (in skill units, lower is better, $0$ = picked the split's calibrated test oracle):** $\mathrm{Regret}(\text{path}) = \frac{S_T(\hat{q}_{\text{path}}) - \min_j S_T(\hat{q}_j)}{S_T(\text{base\_rate}_P)}$.
- **Full held-out panel of the selected judge (`results.md` table order):** `nRPS`, `CE` (cross-entropy, individual-rating log loss in nats, lower is better), `TVD` (total variation distance, $\frac{1}{2}\sum_r |q_i(r) - \hat{p}_i(r)|$ averaged equally over held-out tasks, range $[0, 1]$, lower is better; a sparse-histogram diagnostic, not a proper individual-rating loss) first, followed by `Brier`, `regret_skill_pts` ($100\times \mathrm{Regret}$), `Spearman`, `Pearson`, `ind_accuracy`, `top1_agreement`, and `share_oracle_picked`.

---

## 5. Resampling Unit, Paired Tests, Holm, and Exact Meaning of "Beats"

- **Resampling unit:** Two uncertainty layers are reported. Only the primary layer is confirmatory: Holm-adjusted p-values, intervals used in "beats" and every hypothesis decision come from it. The secondary layer is reported beside it; if the secondary interval includes zero where the primary excludes it, `results.md` reports that disagreement and does not call the primary finding robust.
  1. **Primary, confirmatory (matching Exp 59):** paired bootstrap over the `200` random group-disjoint pool/test splits (`B_boot = 4,000` bootstrap draws, `SeedSequence([20261201, 81, 0, regime_idx, set_idx, n_idx])`).
  2. **Secondary, item-sampling uncertainty (two-stage outer group bootstrap):** `B_outer = 4,000` outer draws per `(regime, dataset, budget)` cell, never fewer than `1,000` draws. Each outer draw resamples the dataset's groups with replacement, then runs one random group-disjoint split (unique group identities are split, with each group's resampling multiplicity carried as a weight, so no group falls in two parts) and one labeled-subsample draw, seeded via `SeedSequence([20261201, 81, 2, regime_idx, set_idx, n_idx, outer_idx])` for `outer_idx` $\in \{0,\dots,3999\}$, using the same integer maps `regime_idx`, `set_idx`, `n_idx` defined in Section 4.2. If fewer than `1,000` outer draws complete for a cell, no secondary interval is reported for that cell and the cell is listed as missing; the primary layer is never shortened.
- **Paired tests & Holm–Bonferroni (primary layer; Holm is applied inside each family, never across families; every comparison used by a hypothesis belongs to exactly one family; six families, `28 + 28 + 21 + 28 + 16 + 21 = 142` tests in total):** Two-sided `(r+1)/(B+1)` bootstrap p-values across:
  - **Family F1 (Regime R2 valid pool, `path_C` vs `path_A` across `7` datasets $\times$ `4` budgets = `28` settings; decides H81-2).**
  - **Family F2 (Regime R2 valid pool, `path_B` vs `path_A` across `7` datasets $\times$ `4` budgets = `28` settings; replicates the Experiment 59 comparison and decides no hypothesis).**
  - **Family F3 (Regime R3 pre-calibrated pool, `raw proper-score selection` vs `Pearson selection` without post-selection recalibration across `7` datasets $\times$ `3` budgets $\{10, 20, 40\}$ = `21` settings; decides H81-3).**
  - **Family F4 (Regime R2 valid pool, `path_C` vs `path_B` across `7` datasets $\times$ `4` budgets = `28` settings; decides the Holm-significance part of H81-1).**
  - **Family F5 (Regime R2 valid pool, `path_C` vs `path_D` on `DICES-350`, `DICES-990`, `SummEval consistency` and `SummEval relevance` $\times$ `4` budgets = `16` settings; decides H81-4).**
  - **Family F6 (Regime R2 valid pool, `path_C` vs `random_pick` at $n \in \{20, 40, 60\}$ across `7` datasets = `21` settings; decides the "never significantly worse than `random_pick`" clause of H81-1).**
  - Regime R1 (full pool, including the `100%`-invalid judge) and `path_C_uncal` are reported with full denominators and the same intervals but are descriptive: they belong to no family and decide no hypothesis.
- **Exact meaning of "beats":** Selection path $X$ **beats** selection path $Y$ in a declared `(dataset, budget)` setting iff $X$ achieves strictly lower mean held-out primary proper score (equivalently strictly lower mean skill regret, since the oracle and base-rate normalizer are identical on every draw) AND paired two-sided Holm-adjusted $p < 0.05$ AND the paired 95% bootstrap CI excludes zero.

---

## 6. Pre-Registered Hypotheses and Success / Failure Rules

- **H81-1 (`path_C` fixes `path_B`'s inner-CV collapse in Regime R2):** Across the `28` `(7 datasets x 4 budgets)` settings of Regime R2, `path_C` (`raw proper score, then calibrate winner`) beats `path_B` (`3-fold CV calibrated proper score`) in $\ge 18$ of `28` settings by point estimate ($\ge 10$ Holm-significant in F4) and is never significantly worse than `random_pick` at $n \ge 20$ (no setting of F6 with a Holm-significant loss).
- **H81-2 (`path_C` vs `Pearson-then-calibrate` [`path_A`] in Regime R2):** Test head-to-head whether `path_C` beats `path_A` in $\ge 50\%$ (`14/28`) of Regime R2 settings (confirming proper-score selection wins once inner-CV calibration is removed), particularly on `DICES` and `SummEval` where raw calibration spread across the `7–15` judges is large.
- **H81-3 (Pre-calibrated pool Regime R3 — pure selection test):** Once candidate judges are pre-calibrated on disjoint `precal_pool` ratings (Regime R3), selecting among them by the matched proper score beats selecting by `Pearson` correlation in $\ge 12$ of `21` settings (point) and $\ge 6$ of `21` (Holm-significant in F3). A pass is evidence for Mechanism M1 on this panel; it does not by itself explain the difference between Experiment 18/20 and Experiment 59, whose pools and data differ.
- **H81-4 (`Top-1 accuracy` selection `path_D` loses on contested ordinal sets):** `path_C` has lower mean regret than `path_D` (`accuracy` selection) on `DICES-350`, `DICES-990`, `SummEval consistency` and `SummEval relevance` in $\ge 12$ of the `16` F5 settings (point estimate; the Holm-significant count in F5 is reported beside it).

**Success / Failure Rule:**
- **Success for Mechanism M1 (proper-score selection wins when inner-CV calibration noise is removed or judges are pre-calibrated):** H81-1 holds AND (H81-2 OR H81-3 holds).
- **Mixed / inconclusive:** any combination not covered by the two rules (for example H81-1 fails while H81-2 or H81-3 holds), or Holm-significant wins for `path_C` on some datasets together with Holm-significant wins for `path_A` on others. `results.md` then leads with the per-dataset table, states that the result does not support a blanket claim in either direction, and does not call it support for Mechanism M1 or M2.
- **Failure / Confirmation of `Pearson-then-calibrate` dominance for judge selection:** Both H81-2 and H81-3 fail (`Pearson-then-calibrate` [`path_A`] still ties or beats `path_C` in $> 50\%$ of R2 settings AND beats proper-score selection in R3). If this happens, `results.md` states unconditionally in its first paragraph that even with `7–17` judges and even without inner-CV noise, `Pearson` is at least as good as proper scores for *discrete judge selection* at $n \le 60$, so our claim rests strictly on **evaluation reporting, calibration, and end-to-end weight training—not discrete judge selection**.

---

## 7. Three-Pillar Compliance, Hardware, and Cost

1. **Lean 4:** No new mathematical theorem is claimed; existing Lean-checked results (strict propriety of Brier/RPS/CE and Experiment 64's mode/agreement theorems) are cited with exact scope.
2. **`pytest` & Determinism:** `tests/test_exp81.py` tests zero regret when all pool judges are identical, synthetic oracle-recovery under R1/R2/R3, exact image/article inner-fold grouping (zero group leakage across folds), retention of `100%`-invalid `llama3.2-1b|verbalized` in R1, and byte-identical outputs across two runs and across `--workers 1` vs `--workers 8`.
3. **Hardware & Cost:** `skampere1.stanford.edu` CPU only (`8–16` worker processes). The wall time of `15–25` minutes is an unverified estimate (nothing has been run; the host load and CPU count were not verified from the repository clone). Planned provider API spend: **`$0.00`** (no API calls are made; the unset state of the API keys on the host is not verified and the builder checks it before launch). All figures set `ax.grid(True)`.
