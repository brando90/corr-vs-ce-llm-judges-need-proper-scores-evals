# Experiment 78 Protocol: Matched-Rule, Equal-Label-Budget, Accuracy-Included Re-Score of Experiments 26, 28, and 29 Against Pearson-Then-Calibrate

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/78_matched_rule_equal_budget_rescore_exps26_28_29_start_01Dec2026/PROTOCOL.md>

**As of:** 12-01-2026 (Pacific time). Pre-registered before any analysis script for Experiment 78 is written or executed. Orchestrator: Gemini 4 Carbon (High) in Antigravity CLI (`agy`) on `skampere1.stanford.edu` at base commit `08fedb6e72da23516203dbe512f290d334d221ce`.

**TLDR:** Re-score the fixed frontier-judge forecasts of Experiments 26 and 28 and the fixed open-weight low-rank adaptation (LoRA) predictions of Experiments 24, 25, and 29 under a single leak-free, pre-registered evaluation setup: (1) the primary strictly proper score is matched to each dataset's label encoding (`multiclass Brier` and `cross-entropy (CE)` on unordered natural language inference (NLI) and binary `alphaNLI`; `normalized ranked probability score (RPS)` on ordinal `UNT` homework, `DICES-350`, `DICES-990`, and `HelpSteer2`), (2) post-hoc calibration ratings count against the **exact same total human-rating budget** as `CE` fitting/training, (3) `Pearson-then-calibrate` uses a continuous ridge-regularized multinomial-logit map in addition to Experiment 28's 4-bin quantile histogram, and (4) `Spearman`, `Pearson`, individual-rating `accuracy`, majority `top-1 agreement`, and signed `mean bias` are reported as secondary columns alongside `RPS`, `CE`, `total variation distance (TVD)`, and `Brier`. Provider application programming interface (API) spend: `$0.00`.

---

## 1. Question

Does training or fitting a judge with `CE` (or the encoding-matched strictly proper loss) beat training or fitting with `Pearson` correlation—and beat the strong two-stage baseline `Pearson-then-calibrate`—when:

1. the primary evaluation loss matches the label structure (`Brier` and `CE` on unordered NLI; `normalized RPS` on ordinal scales), fixing the Experiment 55 finding that ordinal `RPS` on unordered `ChaosNLI` flatters miscalibrated forecasts;
2. every human rating used for post-hoc calibration is charged to the same total rating budget $B$ (exposing and correcting the 25% extra calibration-label allowance that `pearson_logit_cal` had over `ce_raw` at nominal `b_total` in Experiment 29, and adding the missing continuous `Pearson-then-calibrate` comparator to Experiments 26 and 28); and
3. `accuracy` (both expected individual-rating accuracy and modal majority agreement) is reported side-by-side with proper scores and correlations?

---

## 2. What Was Seen Before Freezing

- Aggregate reports and scripts of Experiments 21, 24, 25, 26, 28, 29, 41, 49, 53, 55, 69, and 75.
- **Not computed or seen before freezing:**
  - Any continuous `Pearson-then-logit-calibrate` score on Experiment 26 (`UNT` homework) or Experiment 28 (`ChaosNLI` and `DICES`) at equal rating budget $B$;
  - Experiment 28's equal-budget learning curves scored under `multiclass Brier` as primary on `ChaosNLI SNLI` and `MNLI-m`;
  - Experiment 29's `chaos3` LoRA runs split and scored separately on unordered `SNLI` and `MNLI-m` under `multiclass Brier` and `CE` with matched total human-rating counts (`actual_labels_used`);
  - Experiment 25's `Llama-3.1-8B-Instruct` `HelpSteer2` predictions scored under the exact Experiment 29 `(K+2)` `logit_cal` versus `1D scalar_cal` equal-budget comparison.

---

## 3. Datasets, Provenance, and SHA-256 Pins (Prior Exposure Declared)

All datasets are retrospective public multi-annotator corpora previously used in Experiments 21–76 (**prior exposure** on all sets; zero unseen prospective VeriBench human ratings are used). Every input file is byte-verified by SHA-256 before scoring; any mismatch aborts execution with nonzero exit code.

### 3.1 Suite S1 — UNT Short-Answer Grading (Experiment 26 + Experiment 21 parity, $K = 6$ ordinal grades $0\dots 5$)
- **Tasks and raters:** `160` student answers across `10` computer-science homework assignments (`16` tasks per assignment, `2` human graders per task = `320` total ratings).
- **Source archive:** `https://web.eecs.umich.edu/~mihalcea/downloads/ShortAnswerGrading_v2.0.zip`
  - Expected SHA-256: `5abee7ee804a2c5ae802b226230fb14c5bdb894f0f33bab6e20b4e7f1ed89247`
  - Rebuilt deterministically via `experiments/21_fresh_task_families_matched_open_closed_judges_start_21Nov2026/short_answers/prepare.py --include-labels`.
- **Pinned repo files:**
  - `experiments/26_five_new_frontier_judges_on_fresh_homework_and_independent_recheck_start_23Nov2026/forecasts/manifest.jsonl` — SHA-256 `ccc5a8ad8cc624f8e1193a06e07d4ec300f3f1284431ef2cfeab7faf5f279a3e`
  - `experiments/26_five_new_frontier_judges_on_fresh_homework_and_independent_recheck_start_23Nov2026/forecasts/forecasts.csv` (`5` single-call frontier judges via Stanford AI Gateway: `gpt-6-astra`, `claude-opus-5-5`, `kimi-k3`, `glm-5.3`, `deepseek-v4.1-flash`) — SHA-256 `c7f8998ef205683585ebde40f7e4f4656e0a88b90e5caad83318fb3786aecf70`
  - Secondary parity check (`2` Experiment 21 judges: `qwen` [`Qwen3.5-9B` Q4_K_M Ollama], `claude` [`Claude Sonnet 5`]): `experiments/21_fresh_task_families_matched_open_closed_judges_start_21Nov2026/short_answers/forecasts.csv` — SHA-256 `c58f08d75a46c1486fe7f1374622749e53a61ad6fdbebc0c3abc5828f776e1e9`

### 3.2 Suite S2 — Public Multi-Annotator Benchmarks with Five Fixed Frontier Judges (Experiment 28)
- **Raw public files** (fetched/verified via `experiments/39_proper_score_vs_d_study_budget_allocation_start_26Nov2026/src/fetch_raw_data.py`; HuggingFace `earino/chaosnli` commit `eb7cc18dbfa0f161d93a2b22c7856ca0faafcf2b` and `google-research-datasets/dices-dataset`):
  - `chaosNLI_snli.jsonl` (`600` tasks, $K=3$ unordered `[contradiction, neutral, entailment]`, `100` ratings/task) — SHA-256 `99f9015ddda7d85f66a087452bc30d53974314fe27e7d589e2f41ad44bd509c1`
  - `chaosNLI_mnli_m.jsonl` (`600` tasks, $K=3$ unordered, `100` ratings/task) — SHA-256 `8eb49b589488e7b1a9ec95fb8a864bd50f0509b4f808eed0aed3f8167617664d`
  - `chaosNLI_alphanli.jsonl` (`400` tasks, $K=2$ binary, `100` ratings/task) — SHA-256 `f55817ecc11a02ba3030cd7d2c567d23843456809020723abad53f4fde024c9e`
  - `diverse_safety_adversarial_dialog_350.csv` (`DICES-350`, `350` tasks, $K=3$ ordinal `No < Unsure < Yes`, `123` ratings/task) — SHA-256 `63cb8620eb04e64957f9e45b1f7cb3d079c4eed8e8b28909f46e0b7038ce4301`
  - `diverse_safety_adversarial_dialog_990.csv` (`DICES-990` subsample, `400` tasks, $K=3$ ordinal `No < Unsure < Yes`, `69–76` ratings/task) — SHA-256 `14332b6391cdee80383b765c734de3bebf6d8553141ee7d2f47ef0910a12fcf7`
- **Rebuilt label table and pinned forecasts:**
  - `experiments/28_public_rating_sets_chaosnli_dices_frontier_judges_ce_vs_pearson_start_23Nov2026/runners/prepare.py` must reproduce `requests.jsonl` SHA-256 `6004ef74d41bfd99415900a4da7661361c2278c2da22db49217d2960d138ee64`.
  - `experiments/28_public_rating_sets_chaosnli_dices_frontier_judges_ce_vs_pearson_start_23Nov2026/forecasts/forecasts_11-23-2026.csv` (`5` frontier judges: `gpt-6-astra`, `claude-opus-5-5`, `kimi-k3`, `glm-5.3`, `deepseek-v4.1-flash`; invalid responses retained and mapped to uniform per Experiment 28) — SHA-256 `54fbff95f21b17c3109a926005d6760c2c34dc058fcfbe50c72b56900184f8e2`.

### 3.3 Suite S3 — Open-Weight LoRA Judges (Experiments 24, 25, and 29; `Qwen3-4B-Instruct-2507` and `Llama-3.1-8B-Instruct`)
- **Bundle builder:** `experiments/29_four_objectives_lora_and_shape_control_chaosnli_dices_helpsteer2_start_23Nov2026/scripts/prepare_exp29_bundle.py` (additionally verifying `nvidia/HelpSteer2` commit `990b2711a36180dd19d9c94b8627844866f8982a`: `disagreements.jsonl.gz` `53435e0e2926620bf08ce91f278d7368ee6903f416a47764fe8839f3b71b3ab4`, `train.jsonl.gz` `c0d7e91d738d42e8a08070db26c4c09a9c7631308e1f0fd380ff43d130c9f713`, `validation.jsonl.gz` `610eeb5289494d613c4c0f70aade2df8df0b499f3a24e76d232f74e6909d010a`), reproducing `exp29_bundle.json` SHA-256 `301869bba02cc7194dfc645a374322bd5cd53e7b4ee4455cd9640d69815d6e89` and `data_manifest.json` SHA-256 `b143cbf3e1627286be082bc3878adb74cd53e454c4665384c353f43b68fa2864`.
- **Pinned LoRA prediction archives (`.npz`):**
  - `experiments/29_*/results/chaos3_qwen_predictions.npz` — SHA-256 `4c1e81ec61bff2d65badbf2355f96868d2ffa6e687482f388e93b7621c5442d4`
  - `experiments/29_*/results/alpha2_qwen_predictions.npz` — SHA-256 `91524881e42aa67a6f4f45056c8da071c41f55a5988116e630e8554c698bf2cf`
  - `experiments/29_*/results/dices3_qwen_predictions.npz` — SHA-256 `a7729d3a7f9543e10ab46e6f590e1a734b2dfcef27411e0484f88450e4a82712`
  - `experiments/29_*/results/hs2_qwen_extra_predictions.npz` — SHA-256 `0505822950261882005c010e81cba1382046b648be40a1e3d14123fdb981678d`
  - `experiments/24_*/results/predictions.npz` (`hs2` Qwen CE & Pearson) — SHA-256 `c6a2581bdfac9680bee1b3437d0b1eb9e1de4ace61602b9e54761f4fece2c90a`
  - `experiments/29_*/results/chaos3_llama_predictions.npz` — SHA-256 `474c95bbabc55fc99352db569a9b30a94546b8acb7862df93eaf95931e67deae`
  - `experiments/29_*/results/dices3_llama_predictions.npz` — SHA-256 `52f95478e4aecbada70b7f7ae286623e0ce6aa6e56d8b50ffa9d23e81561e284`
  - `experiments/25_*/results/llama31_8b_predictions.npz` (`hs2` Llama CE & Pearson, `10` draws, $B_{\text{total}} \in \{16\dots 2048\}$) — SHA-256 `94bac4deeb53213a1c64a8e6faa9f2ca3c1b7db6a6ec264883fadfe7edddfcee`
- **Draw counts per archive (read from the `.npz` key names `draw{i}_d{d}_B{B}_{objective}_{split}` in the repository clone; the `.npz` files have no key called `draws`):** every archive pinned above holds `10` draws (`draw0`–`draw9`) at every stored budget: Experiment 24 `predictions.npz` ($d = 1$ budgets `16…2048`; $d = 2$ budgets `64, 256, 1024`), Experiment 25 `llama31_8b_predictions.npz` (`16…2048`), and the six Experiment 29 archives (`chaos3_qwen` $d = 1$ `16…2048` and $d = 5$ `80, 320, 1280`; `chaos3_llama` `16…2048`; `alpha2_qwen`, `dices3_qwen`, `dices3_llama` `16, 64, 256, 1024`; `hs2_qwen_extra` `16…2048`). No pinned archive holds `5` draws. The `Qwen3-4B` Experiment 25 archive (`20` draws, budgets `512…8192`) is not used in Experiment 78 (it is used in Experiment 79). The `hs2_qwen` cross-entropy and Pearson predictions come from the Experiment 24 archive, and the `hs2_qwen_extra` archive holds the `rps` and `mse` objectives (as wired in `calibrate_and_score_exp29.py` line 36). The number of draws actually scored per panel and budget is printed in `results.md`.

---

## 4. Label-Encoding-Matched Primary Proper Scores and Secondary Metrics

Every forecast $q_i \in \Delta^{K-1}$ is probability-floored identically to Experiments 26, 28, and 46 before log-scoring: $q_i \leftarrow (1 - K\cdot 10^{-6})q_i + 10^{-6}$. For a held-out task $i$ with empirical human rating distribution $\hat{p}_i(r) = c_{i,r} / \sum_{r'} c_{i,r'}$ over $r \in \{0,\dots,K-1\}$, every proper score is computed as the **unbiased per-sample individual-rating risk** (expectation over a single held-out human rating $Y \sim \hat{p}_i$, then weighted equally across held-out tasks):

| Dataset / View | $K$ | Scale Type | Co-Primary / Primary Proper Score(s) (lower is better) | Full Reported Metric Panel (in `results.md` order) |
|---|---:|---|---|---|
| `ChaosNLI SNLI` (S2, S3 `chaos3_snli`), `ChaosNLI MNLI-m` (S2, S3 `chaos3_mnli`), `ChaosNLI combined` (S3 `chaos3`) | 3 | Unordered nominal | **Multiclass Brier** $\sum_{r=0}^{K-1}(q_i(r)^2 - 2 q_i(r)\hat{p}_i(r)) + 1$ (range $[0, 2]$) **and Cross-Entropy (CE)** $-\sum_r \hat{p}_i(r)\log q_i(r)$ (nats; primary test uses Brier as lead and requires reporting CE beside it) | `nRPS` (diagnostic only, labeled unordered), `CE`, `TVD`, `Brier` (primary), `Spearman`, `Pearson`, `ind_accuracy`, `top1_agreement`, `mean_bias` |
| `ChaosNLI alphaNLI` (S2, S3 `alpha2`) | 2 | Binary | **Multiclass Brier** ($= 2\times\text{nRPS}$ identically at $K=2$) **and CE** | `nRPS`, `CE`, `TVD`, `Brier` (primary), `Spearman`, `Pearson`, `ind_accuracy`, `top1_agreement`, `mean_bias` |
| `UNT Homework` (S1), `DICES-350` (S2), `DICES-990` (S2), `DICES combined` (S3 `dices3`), `HelpSteer2` (S3 `hs2_qwen`, `hs2_llama`) | 6, 3, 5 | Ordered ordinal | **Normalized Ranked Probability Score (`nRPS`)** $\frac{1}{K-1}\sum_{r=0}^{K-2}\big(F_{q_i}(r)^2 - 2 F_{q_i}(r) F_{\hat{p}_i}(r) + F_{\hat{p}_i}(r)\big)$ (range $[0, 1]$) | `nRPS` (primary), `CE`, `TVD`, `Brier`, `Spearman`, `Pearson`, `ind_accuracy`, `top1_agreement`, `mean_bias` |

**Secondary metric definitions (computed identically on all held-out tasks):**
- **`TVD`** (range $[0, 1]$, lower is better; sparse-histogram diagnostic, not a proper single-rating loss): $\frac{1}{2}\sum_{r=0}^{K-1}|q_i(r) - \hat{p}_i(r)|$.
- **`Pearson` $r$ and `Spearman` $\rho$** (higher is better): correlation across held-out tasks between forecast mean $\mu_q(i) = \sum_r r\,q_i(r)$ and human mean $\bar{Y}_i = \sum_r r\,\hat{p}_i(r)$ (constant forecast $\operatorname{ptp}(\mu_q) \le 10^{-12}$ recorded as `NaN` in absolute tables and never dropped silently).
- **`ind_accuracy`** (expected individual-rating accuracy, range $[0, 1]$, higher is better): $\sum_r w_{\text{mode}}(q_i, r)\,\hat{p}_i(r)$, where $w_{\text{mode}}(v, r) = \mathbb{1}[v_r \ge \max_{r'} v_{r'} - 10^{-12}] / \sum_{s}\mathbb{1}[v_s \ge \max_{r'} v_{r'} - 10^{-12}]$ splits forecast ties evenly.
- **`top1_agreement`** (modal majority agreement, range $[0, 1]$, higher is better): $\sum_r w_{\text{mode}}(q_i, r)\,w_{\text{mode}}(\hat{p}_i, r)$.
- **`mean_bias`** (signed scalar bias, ideal $0$): $\frac{1}{N_{\text{test}}}\sum_{i}(\mu_q(i) - \bar{Y}_i)$ (judge minus human; positive = lenient).

---

## 5. Equal-Label-Budget Methods Compared

Every comparison fixes the **exact total number of human ratings $B$** consumed by each method:

1. **Suites S1 (`Exp 26`) and S2 (`Exp 28`) — 27-transform head on fixed frontier judges** ($B \in \{4, 8, 16, 32, 64, 128\}$ at $d=1$ [144-task 9-assignment pool limit] and $B \in \{4, 8, 16, 32, 64, 128, 256\}$ at $d=2$ in S1; $B \in \{4, 8, 16, 32, 64, 128, 256\}$ at $d=1$ and $B \in \{10, 20, 40, 80, 160, 320\}$ at $d=5$ in S2; `200` nested draws per fold using the exact Experiment 26 and Experiment 28 RNG seeds):
   - **`ce_fit`:** Select among the 27 transforms by minimizing individual-rating `CE` on all $B$ ratings.
   - **`matched_proper_fit`:** Select among the 27 transforms by minimizing individual-rating `Brier` (unordered NLI / binary) or `nRPS` (ordinal UNT / DICES) on all $B$ ratings.
   - **`pearson_fit` (raw):** Select among the 27 transforms by maximizing `Pearson` $r$ on all $B$ ratings (Experiment 26/28 tie/undefined fallback to identity transform 0).
   - **`pearson_4bin_cal` (`pcal`):** Experiment 28's 4-quantile-bin Laplace-smoothed histogram calibrator fitted on the same $B$ ratings after `pearson_fit`.
   - **`pearson_logit_cal_sameB` (strong equal-budget baseline A1 — zero-split):** Select the 27-transform scalar score $S_i$ by `Pearson` on the $B$ ratings, then fit Experiment 29's continuous `1D scalar_cal` multinomial-logit map ($\operatorname{softmax}(a + b_1 m_{\text{std}} u + b_2 m_{\text{std}} u^2)$, fixed ridge $\lambda = 0.2$ shrinking $a$ toward the smoothed $B$-rating prior and $(b_1, b_2)$ toward $0$, `L-BFGS-B`) on the **same $B$ ratings** (giving `Pearson-then-calibrate` 100% of $B$ for both stages, no sample-splitting penalty).
   - **`pearson_logit_cal_splitB` (honest split-budget baseline A2):** At $n = B/d \ge 4$ tasks, use the first $\lfloor n/2 \rfloor$ drawn tasks ($B/2$ ratings) to select the `Pearson` transform and the disjoint remaining $n - \lfloor n/2 \rfloor$ tasks ($B/2$ ratings) to fit the continuous `1D scalar_cal` map ($\lambda = 0.2$); for $n < 4$, fall back to `sameB` and flag `n < 4` explicitly.
   - **Reference baselines:** `raw_judge` (identity transform 0), `uniform`, and `train_hist` (Laplace-smoothed marginal histogram of the $B$ ratings).

2. **Suite S3 (`Exp 29` + `Exp 24/25`) — Open-weight LoRA weight training (`Qwen3-4B-Instruct-2507`, `Llama-3.1-8B-Instruct`):**
   - Notice in Experiment 29 at nominal budget `b_total`, `ce_raw` consumed only `actual_labels = 0.75 * b_total` (`train_pool` $50\%$ + `val_pool` $25\%$), whereas `pearson_scalar_cal` and `pearson_logit_cal` consumed `1.00 * b_total` (`train + val + cal`). We therefore evaluate two explicit equal-budget pairings:
     - **Pairing E1 (strictly equal `1.00 * b_total` labels):** `ce_logit_cal` (and `rps_logit_cal` where trained) versus `pearson_logit_cal` and `pearson_scalar_cal` at identical `b_total` (fitting the `cal_pool` calibrator by minimizing `CE`, matching Experiment 29).
     - **Pairing E2 (`ce_raw` at `0.75 * b_total` vs `pearson_logit_cal` at `1.00 * b_total`, plus equal-`actual_labels` log-linear interpolation at common label counts $\{24, 48, 96, 192, 384, 768, 1536\}$):** tests whether uncalibrated `ce_raw` beats `Pearson-then-calibrate` even with 25% fewer human ratings, and when matched on actual human ratings spent.
   - Note on `ChaosNLI` checkpoint selection in Suite S3: Experiment 29 selected LoRA checkpoints on `val_pool` using `RPS`. Because `.npz` files store only the selected checkpoints, S3 re-scores those fixed predictions under matched `Brier` and `CE` (on `chaos3` combined and separately on `chaos3_snli` and `chaos3_mnli`), and flags the historical `val_rps` checkpoint selection as an explicit limitation (resolved by fresh `Brier`/`CE`-selected LoRA runs in Experiment 80).

---

## 6. Resampling Unit, Paired Tests, Multiplicity, and Exact Meaning of "Beats"

- **Resampling unit (leak-free cluster bootstrap, `B_boot = 4,000` draws, deterministic `SeedSequence([20261201, 78, suite_id, panel_id])` with integer `suite_id` $\in \{\text{S1}: 0,\; \text{S2}: 1,\; \text{S3}: 2\}$ and `panel_id` $\in \{0,\dots,N_{\text{panels}}-1\}$ in sorted `(dataset, depth)` order within each suite):**
  - **S1 (`UNT`):** Homework assignment cluster (`10` disjoint assignments of `16` tasks each; both bootstrap over assignments and the Experiment 21/26 overlap-adjusted paired $t_9$ interval are reported; cluster bootstrap over assignments is primary for p-values).
  - **S2 (`Exp 28`):** Unique prompt/image group (`554` image groups on `SNLI`, `600` on `MNLI-m`, `400` on `alphaNLI`, `350` on `DICES-350`, `400` on `DICES-990`), plus a secondary **two-stage cluster + Dirichlet/multinomial rater-resampling bootstrap** (`SeedSequence([20261201, 78, 9, suite_id, panel_id])`) quantifying held-out rater-sampling variance.
  - **S3 (`Exp 29` + `Exp 25`):** Crossed `(draw x test_group)` ratio cluster bootstrap (`10` training draws $\times$ unique test groups: `659` groups on `chaos3`, `412` on `alpha2`, `300` on `dices3`, `519` prompts on `HelpSteer2`), identical to Experiment 29's `run_ratio_cluster_bootstrap`.
- **Paired test and p-value:** For comparator $Y$ and target $X$ on primary proper loss $S$ (lower is better), let $\Delta_b = S_b(Y) - S_b(X)$ be the $b$-th paired bootstrap difference ($\Delta > 0$ favors $X$). Report the 95% percentile interval $[\Delta_{0.025}, \Delta_{0.975}]$ and finite-sample two-sided bootstrap p-value:
  $$p = \min\!\Big(1,\; 2\,\frac{\min(\#\{b: \Delta_b \le 0\},\; \#\{b: \Delta_b \ge 0\}) + 1}{B_{\text{boot}} + 1}\Big).$$
- **Holm–Bonferroni multiplicity correction:** Applied within each of five pre-declared test families (Holm is applied inside a family, never across families; every comparison used by a hypothesis in Section 7 belongs to exactly one family; the family sizes below sum to `766` tests: `350 + 70 + 94 + 205 + 47`):
  - **Family F1 (S2 frontier judges, `ce_fit` vs `pearson_fit` raw and vs `pearson_logit_cal_sameB` on encoding-matched primary score at $d=1$, $7$ budgets $\times$ $25$ dataset-judge pairs = `175` settings per comparator; `350` tests total).**
  - **Family F2 (S1 UNT homework, `ce_fit` vs `pearson_fit` and vs `pearson_logit_cal_sameB` on `nRPS` at $d=2$, $7$ budgets $\times$ $5$ judges = `35` settings per comparator; `70` tests total).**
  - **Family F3 (S3 LoRA judges, `ce_logit_cal` vs `pearson_logit_cal` [E1] and `ce_raw` vs `pearson_logit_cal` [E2] on encoding-matched primary score across the `8` panels [`chaos3_qwen` d=1 (8), `chaos3_qwen` d=5 (3), `alpha2_qwen` d=1 (4), `dices3_qwen` d=1 (4), `hs2_qwen` d=1 (8), `chaos3_llama` d=1 (8), `dices3_llama` d=1 (4), `hs2_llama` d=1 (8)] = `47` settings $\times$ `2` pairings = `94` tests total; `Exp 24` `hs2_qwen` `d=2` budgets $\{64, 256, 1024\}$ are reported as a secondary check outside F3, matching `calibrate_and_score_exp29.py` line 36).**
  - **Family F4 (honest split-budget baseline, `ce_fit` vs `pearson_logit_cal_splitB` on the encoding-matched primary score: S2 at $d=1$, $7$ budgets $\times$ $25$ dataset-judge pairs = `175` settings, plus S1 UNT at $d=2$ for $B \in \{8, 16, 32, 64, 128, 256\}$ $\times$ $5$ judges = `30` settings; `205` tests total).** At $d=2$ with $B = 4$ (so $n = 2 < 4$) `splitB` falls back to `sameB` by definition, so that cell is reported with the `n < 4` flag and kept outside F4. F4 is the family that decides the `splitB` clause of H78-2 (the `sameB` clause is decided in F1).
  - **Family F5 (S3 raw comparison, `ce_raw` vs `pearson_raw` on the encoding-matched primary score across the same `8` panels and `47` settings as F3; `47` tests total).** F5 decides the S3 part of H78-1; the S2 part of H78-1 (`ce_fit` vs `pearson_fit`) is decided in F1.
- **Exact meaning of "beats":** Method $X$ **beats** method $Y$ in a declared setting if and only if $X$ has strictly lower mean held-out encoding-matched primary proper score than $Y$ ($\hat{\Delta} = \hat{S}(Y) - \hat{S}(X) > 0$) **and** the paired two-sided Holm–Bonferroni-adjusted $p_{\text{Holm}} < 0.05$ **and** the paired 95% cluster-bootstrap confidence interval excludes zero ($\Delta_{0.025} > 0$).

---

## 7. Pre-Registered Hypotheses and Success / Failure Rules

- **H78-1 (Raw `CE` vs raw `Pearson` under encoding-matched rules, including limited data):** At $d=1$ and budgets $B \in \{16, 32, 64, 128, 256\}$ (`125` S2 settings, tested in F1) and S3 budgets $B_{\text{total}} \ge 64$ (`36` of the `47` F5 settings: `6 + 3 + 3 + 3 + 6 + 6 + 3 + 6` over the eight panels in the order listed in F3; tested in F5), `ce_fit` / `ce_raw` achieves lower point primary proper score than `pearson_fit` / `pearson_raw` in $\ge 90\%$ of the pooled `161` settings and **beats** it (Holm $p < 0.05$ within its family) in $\ge 60\%$ of the pooled `161` settings.
- **H78-2 (`CE` vs continuous `Pearson-then-calibrate` at limited budgets $B \in \{8, 16, 32\}$):** On S2 (`d=1`, `75` dataset-judge settings across $B \in \{8, 16, 32\}$), single-stage `ce_fit` beats `pearson_logit_cal_splitB` (tested in F4) in $\ge 50\%$ of settings and beats `pearson_logit_cal_sameB` (tested in F1) in $\ge 30\%$ of settings on the encoding-matched primary loss. **Outcome labels for H78-2 (reported per clause):** `pass` (the threshold is met); `fail, reversed` (the threshold is not met and `Pearson-then-calibrate` beats `CE` at Holm $p < 0.05$ in more settings than `CE` beats it); `fail, inconclusive` (the threshold is not met and neither direction passes Holm $p < 0.05$ in most settings; reported as not supporting the claim and not as support for the opposite claim).
- **H78-3 (`CE` vs continuous `Pearson-then-calibrate` at moderate/large budgets $B \ge 64$):** On $K \ge 3$ panels (`SNLI`, `MNLI-m`, `DICES-350`, `DICES-990`, `UNT`, `HelpSteer2`), `ce_fit` (S1/S2) and `ce_logit_cal` (S3 Pairing E1) beat `pearson_logit_cal` in $\ge 50\%$ of settings at $B \ge 64$ (for S1 and S2, `pearson_logit_cal` means `pearson_logit_cal_sameB`, tested in F1 and F2; for S3 it is the Experiment 29 `pearson_logit_cal`, tested in F3); on binary `alphaNLI` ($K=2$ control), the calibrated gap is near zero (fewer than $20\%$ significant wins in either direction). H78-3 uses the same outcome labels as H78-2 (`pass`, `fail, reversed`, `fail, inconclusive`).
- **H78-4 (`Accuracy` and `correlation` blindness):** Across S2 and S3 settings at $B \ge 64$ where `ce_fit` / `ce_raw` beats `pearson_fit` / `pearson_raw` on the matched proper score, absolute differences in `Spearman` and `top1_agreement` have median $< 0.03$, confirming that correlation and hard-label accuracy miss large distributional calibration errors while proper scores detect them.

**Overall Success / Failure Decision Rule (reported verbatim in `results.md`):**
- **Supports the strong training claim ("CE training beats Pearson-then-calibrate at equal label budget"):** Both H78-2 and H78-3 pass.
- **Supports only the small-budget / single-stage claim ("CE wins at limited budgets before a second-stage calibrator has enough ratings, and ties once calibrated"):** H78-1 and H78-2 pass, while H78-3 fails (`Pearson-then-calibrate` ties or beats `CE` in $> 50\%$ of $B \ge 64$ settings).
- **Does not support the equal-budget advantage over `Pearson-then-calibrate` (reversed or inconclusive):** Both H78-2 and H78-3 fail (`Pearson-then-calibrate` ties or beats `CE` even at $B \in \{8, 16, 32\}$). If both are `fail, reversed`, `results.md` states plainly in its first paragraph that continuous `Pearson-then-calibrate` matches or beats `CE` at equal label budget, so `CE`'s role on these models is the calibration step rather than replacing correlation-based head/weight fitting. If either is `fail, inconclusive`, `results.md` states in its first paragraph that neither direction passes Holm $p < 0.05$ in most settings, that the result does not support the claim, and that it is not evidence for the opposite claim.
- **Mixed / inconclusive overall:** Any combination not covered above (for example H78-2 fails while H78-3 passes, or H78-1 fails while H78-2 passes). `results.md` then leads with the per-panel table and says that the result does not support a blanket claim in either direction.

---

## 8. Three-Pillar Compliance, Hardware, and Cost

1. **Lean 4:** No new mathematical theorem is claimed in Experiment 78; strict propriety of Brier and RPS (`docs/notes/point2_support_27Nov2026/lean/`), finite full-support log-loss propriety (`experiments/71_*/lean/IrtPropriety/Basic.lean`), binary Brier $= 2\times$ scalar MSE (`experiments/35_*/BrierCorr.lean`), and unbiasedness of per-sample risk (`PlanClaims.lean`) are cited with their exact Lean status labels. No uncompiled claim is called a proof.
2. **`pytest` & Determinism:** `tests/test_exp78.py` tests exact Brier/nRPS/CE/TVD/accuracy identities on rational hand-constructed forecasts, tie-handling edge cases, claimed-false improper reversals, budget accounting (`actual_labels_used` exact check), and byte-identical outputs across two independent runs.
3. **Hardware & Cost:** `skampere1.stanford.edu` CPU only (`8–16` threads, `OMP_NUM_THREADS=1` per worker process), expected wall time `15–25` minutes. Provider API spend: **`$0.00`** (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GEMINI_API_KEY`, `XAI_API_KEY` unset). Every figure sets `ax.grid(True)` on every axis.
