# Experiment 147 Results — Lean 4.36.0 Location-Family vs. Four-Way Reversal Theory and Preregistered Multi-Paradigm Unseen ACL 2025 Cultural Familiarity Study

See [`HOW_TO_READ_RESULTS.md`](HOW_TO_READ_RESULTS.md), [`PREREG.md`](PREREG.md), and [`AMENDMENT_01_POSTQA.md`](AMENDMENT_01_POSTQA.md) for complete metric definitions, split-dependence audits, subtraction direction, and frozen decision rules.

| Phase | Description | Status | Key Verified Metric / Artifact |
|---|---|---|---|
| **147A (Lean 4.36.0 + Numerics)** | Homoscedastic `nRPS ∝ MSE` identity + 4-way reversal & deployment sign flip (`lean/MeanVsDist147.lean`) | **DONE** | `7/7` Lean decls (`0 sorry`, `0` warnings, core axioms only); `25,000/25,000` per-declaration checks `PASSED` (`max_abs_err = 8.88e-16`) |
| **147B Freeze & Pre-Registration** | Unseen Apache-2.0 ACL 2025 `CulturalFamiliarity` (`200` items, `100` prompt clusters, `10` countries $\times$ `10` templates, `968` votes, `90` country-scoped raters) | **DONE** | Frozen in `PREREG.md` / `REGISTRATION.json` (`9/9` SHA-256s intact, `forecasts_exist_at_freeze: false`, `0.0%` truncation) |
| **147B 1-Item/Call Elicitation** | `4` frontier companies $\times$ `3` operationalized rubric paradigms (`scalar`, `rubric_conf`, `crowd_dist`) = `12` candidate judges | **DONE** | `2,400/2,400` (`100.00%`) unique valid single-item forecasts (`$0.00` spend, `0` errors) |
| **147B Frozen Analysis & Post-QA Amendment 01** | `1,000 x 5` prompt-cluster splits + Split-0 fixed/joint bootstrap + `252` country-disjoint & `252` template-disjoint splits + identical-vote/$J=4$ controls | **DONE** | Frozen `exp147_results.json` SHA-256 `96ee7e6658658a50...`; Post-QA `exp147_postqa_amendment.json` SHA-256 `22a6c7ceca87f5ef...`; `10/10` `pytest` `PASSED` |

## Primary & Nested-Pool Sensitivity Summary (`1,000` Country-Stratified 50/50 Prompt-Cluster Splits $\times$ `5` Single-Vote Draws, $n = 100$)

*(Metric: held-out individual-vote `nRPS` difference in skill points `sp` = `100 * (comparator_loss - proper_loss) / val_constant_loss`; positive favors proper `nRPS` selection. Central 95% split ranges quantify split-sampling stability over the fixed 200 items.)*

| Candidate Pool | Judges ($J$) | `nRPS` vs. `Expected-Grade MSE` (sp) | $p_{\text{Holm}}$ (`MSE`) | `nRPS` vs. `Spearman` (sp) | `nRPS` vs. `Pearson` (sp) | `nRPS` vs. `Constant` (sp) | `MSE`-Selected vs. `Constant` (sp) | Verdicts (`MSE` / `Corr` / `Const`) |
|---|---:|---|---:|---|---|---|---|---|
| **`Pool-All` (Primary: `scalar + rubric_conf + crowd_dist`)** | `12` | **`+9.99 [+0.00, +22.48]`** (`932` pos, `56` tied, `12` neg; `57.3%` draw disagree) | `0.1379` | **`+17.72 [+3.41, +34.10]`** ($p_{\text{Holm}}=0.0080$, `1000/1000` pos) | **`+21.67 [+4.26, +37.65]`** ($p_{\text{Holm}}=0.0120$, `999/1000` pos) | `-5.69 [-11.05, -0.21]` ($p_{\text{Holm}}=0.0879$) | `-15.67 [-29.43, -4.04]` | **`NOT_CONFIRMED`** / **`CONFIRMED`** / **`DOES_NOT_BEAT_CONSTANT`** |
| **`Pool-SimplexOnly` (`rubric_conf + crowd_dist` ONLY; $\Delta^4$ vectors)** | `8` | `+0.40 [-0.68, +1.88]` (`543` pos, `12` tied, `445` neg; `19.2%` draw disagree) | `0.9151` | `+16.22 [+1.12, +33.96]` ($p_{\text{Holm}}=0.0599$) | **`+20.10 [+1.34, +39.02]`** ($p_{\text{Holm}}=0.0480$; Split-0 boot `+31.12` sp, $p=0.0002$) | `-5.64 [-10.95, -0.55]` ($p_{\text{Holm}}=0.0799$) | `-6.04 [-11.75, -0.89]` | `NOT_CONFIRMED` / `INCONCLUSIVE` / `DOES_NOT_BEAT_CONSTANT` |
| **`Pool-CrowdOnly` (`crowd_dist` ONLY; homogeneous control)** | `4` | `+0.37 [-0.74, +1.93]` (`530` pos, `20` tied, `450` neg; `19.3%` draw disagree) | `0.9411` | `+1.94 [-0.35, +5.11]` ($p_{\text{Holm}}=0.3477$) | `+1.85 [-0.26, +5.04]` ($p_{\text{Holm}}=0.3477$) | `-5.69 [-11.11, -0.18]` ($p_{\text{Holm}}=0.1758$) | `-6.06 [-11.80, -0.41]` | `NOT_CONFIRMED` / `INCONCLUSIVE` / `DOES_NOT_BEAT_CONSTANT` |

### Primary `Pool-All` Fixed-Split (`Split 0, Draw 0`) & Joint Prompt-Cluster Bootstrap Intervals
- **`Split 0, Draw 0` Fixed-Split (`10,000` test-cluster resamples; one of `313/5,000 = 6.26%` 4-way agreement draws choosing `anthropic__claude-opus-5-5__crowd_dist`):** `vs. MSE` `0.00 [0.00, 0.00]` sp ($p_{\text{boot}} = 1.0$), `vs. Spearman` `0.00 [0.00, 0.00]` sp ($p_{\text{boot}} = 1.0$), `vs. Pearson` `0.00 [0.00, 0.00]` sp ($p_{\text{boot}} = 1.0$), `vs. Constant` `-6.48 [-12.85, -0.57]` sp ($p_{\text{boot}} = 0.0324$).
- **`2,000`-Resample Joint Validation+Test Cluster Bootstrap (retaining `Split 0, Draw 0` votes):** `vs. MSE` `+5.53 [-4.24, +25.50]` sp, `vs. Spearman` `+6.95 [-2.32, +35.83]` sp, `vs. Pearson` `+15.33 [-1.57, +53.26]` sp, `vs. Constant` `-5.66 [-13.35, +2.78]` sp (all four intervals include zero).

## Per-Judge Full-Sample Performance (`200` Unseen Items, `968` Human Votes; Uniform `0.1769`, Pooled Constant `0.1559`, LOVO `0.1494`, Bessel Truthful Floor `0.1173` = `+24.75` sp)

| Candidate Judge | Valid | Raw `nRPS` | Skill vs. Const (sp) | Spearman $\rho$ | Pearson $r$ | Vote `MSE` | Item-Mean `MSE` | Spread Gain vs. Sharp (sp) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `google__gemini-4-neon-low__crowd_dist` | `200/200` | `0.1647` | `-5.69` | `0.219` | `0.233` | `1.375` | `0.704` | `+20.87` |
| `anthropic__claude-opus-5-5__crowd_dist` | `200/200` | `0.1675` | `-7.45` | `0.200` | `0.197` | `1.389` | `0.718` | `+23.81` |
| `openai__gpt-6.3-astra__crowd_dist` | `200/200` | `0.1684` | `-8.04` | `0.265` | `0.270` | `1.405` | `0.734` | `+20.90` |
| `xai__grok-4.7-high__crowd_dist` | `200/200` | `0.1720` | `-10.34` | `0.255` | `0.245` | `1.457` | `0.786` | `+24.11` |
| `google__gemini-4-neon-low__scalar` | `200/200` | `0.1962` | `-25.85` | `0.262` | `0.260` | `1.368` | `0.698` | `-0.00` |
| `google__gemini-4-neon-low__rubric_conf` | `200/200` | `0.1969` | `-26.34` | `0.238` | `0.261` | `1.659` | `0.988` | `+20.42` |
| `openai__gpt-6.3-astra__scalar` | `200/200` | `0.1996` | `-28.06` | `0.247` | `0.259` | `1.407` | `0.737` | `-0.00` |
| `anthropic__claude-opus-5-5__rubric_conf` | `200/200` | `0.2037` | `-30.67` | `0.194` | `0.192` | `1.729` | `1.059` | `+22.45` |
| `anthropic__claude-opus-5-5__scalar` | `200/200` | `0.2106` | `-35.11` | `0.164` | `0.175` | `1.489` | `0.818` | `-0.00` |
| `openai__gpt-6.3-astra__rubric_conf` | `200/200` | `0.2183` | `-40.08` | `0.286` | `0.306` | `1.834` | `1.163` | `+16.02` |
| `xai__grok-4.7-high__scalar` | `200/200` | `0.2264` | `-45.22` | `0.145` | `0.153` | `1.647` | `0.976` | `-0.00` |
| `xai__grok-4.7-high__rubric_conf` | `200/200` | `0.2372` | `-52.18` | `0.187` | `0.223` | `2.085` | `1.414` | `+19.29` |

## Mechanistic Diagnosis, Controlled Post-QA Ablations, & Secondary Verification
- **Why Correlation Fails (`CONFIRMED` under frozen multi-split rule, `+17.72/+21.67` sp, $p_{\text{Holm}} = 0.0080/0.0120$):** The single highest-Spearman (`0.286`) and highest-Pearson (`0.306`) candidate across all 12 judges is `openai__gpt-6.3-astra__rubric_conf`, which has `-40.08` sp raw `nRPS` skill (rank 10/12; picked by Spearman/Pearson on `27.0%`/`40.0%` of draws), whereas all 4 `crowd_dist` judges rank #1--#4 on raw `nRPS` (`-5.69` to `-10.34` sp; picked by `nRPS` on `100.0%` of draws).
- **Why `nRPS` Averages `+9.99` sp Lower Regret than `MSE` on `Pool-All` (`932` pos, `56` tied, `12` neg down to `-1.40` sp; `NOT_CONFIRMED` at $p_{\text{Holm}} = 0.1379$) vs. `+0.40/+0.37` sp on `Pool-SimplexOnly`/`Pool-CrowdOnly`:** `google__gemini-4-neon-low__scalar` achieves the #1 lowest individual-vote `MSE` (`1.368` vs. `1.375` for `crowd_dist`) despite minimum adjacent-grade spread (`-25.85` vs. `-5.69` sp), so `MSE` selects `scalar` judges on `47.7%` of draws (`57.3%` draw disagreement, trailing constant by `-15.67` vs. `-5.69` sp). Once `scalar` prompts are removed (`Pool-SimplexOnly`), `MSE` penalizes `rubric_conf`'s larger mean error (`1.659--2.085` vs. `1.375--1.457`), shrinking the observed gap to `+0.40` sp (`19.2%` disagreement; `+0.37` sp, `19.3%` disagreement on `Pool-CrowdOnly`).
- **Controlled Identical-Vote & Size-Matched ($J = 4$) Post-QA Ablation (`AMENDMENT_01_POSTQA.md`):** On identical validation vote vectors (`seed_offset = 0`), `Pool-All` (`+9.99` sp) minus `Pool-SimplexOnly`/`Pool-CrowdOnly` (`+0.39/+0.39` sp) is `+9.59` sp; across all `36` size-matched 4-company mixed $J = 4$ pools, `35/36` are positive, averaging **`+7.02 [+2.48, +11.78]` sp** (`+6.63 [+1.61, +11.39]` sp above `Pool-CrowdOnly` $J = 4$).
- **Country/Rater-Disjoint (`252` splits, `0%` shared country-scoped raters) & Template-Disjoint (`252` splits, `0%` shared question templates) Generalization:**
  - `252` country/rater-disjoint splits (`Pool-All`): vs. `MSE` `+10.09 [-0.51, +23.41]` sp (`200/252` pos, $p_{\text{Holm}}=0.8379$), vs. `Sp` `+15.37 [+1.24, +38.64]` sp ($p_{\text{Holm}}=0.1186$), vs. `Pe` `+19.97 [+3.41, +40.43]` sp ($p_{\text{Holm}}=0.0316$), vs. `Constant` `-4.30 [-12.73, +9.90]` sp; `Pool-SimplexOnly`/`Pool-CrowdOnly` vs. `MSE`: `+0.33`/`+0.20` sp.
  - `252` template-disjoint splits (`Pool-All`): vs. `MSE` `+9.36 [0.00, +21.17]` sp (`228` pos, `22` tied, `2` neg, $p_{\text{Holm}}=0.1976$), vs. `Sp` `+16.08 [+3.21, +31.25]` sp (`251/252` pos), vs. `Pe` `+19.33 [+1.93, +37.32]` sp (`251/252` pos); `Pool-SimplexOnly`/`Pool-CrowdOnly` vs. `MSE`: `+0.39`/`+0.38` sp.
  - Disagreement strata (`Pool-All`): `range >= 2` (`113` items) `+11.40` sp vs. `MSE` (`-1.69` vs. Constant); `range < 2` (`87` items) `+7.65` sp vs. `MSE` (`-12.39` vs. Constant).
- **Matched Distributional Recalibration & `63`-Map Abstention (`100` Outer Splits, `500` Draws):**
  - 1D mean-only recalibrators remove the `Pool-All` MSE gap (`CV3-Pr+2p` vs. `MSE + Mean->Cumulative-Logit`: `-1.71 [-4.40, +0.95]` sp; vs. `MSE + Mean->Tertile-Dirichlet`: `-1.16 [-6.87, +3.73]` sp; vs. `MSE+2p`: `+3.66 [-1.93, +26.20]` sp; vs. `Constant`: `-0.96 [-6.25, +2.92]` sp).
  - Across `500` draws (`1.2%` boundary hits): `Zero-Margin CV` deploys `372/500 = 74.4%` (`284/372 = 76.3%` worse than constant, `-1.66 [-6.28, +1.33]` sp); frozen 6-vs.-4-country `60/40` deploys `93/500 = 18.6%` (`75/93 = 80.6%` harmful, `-0.54 [-3.53, +0.48]` sp); `Exp 145`-matched randomized-cluster `60/40` deploys `197/500 = 39.4%` (`148/197 = 75.1%` harmful, `-0.89 [-4.09, +0.88]` sp); and **`Cluster-SE Bonferroni Margin Gate` abstains `498/500 = 99.6%`** (deploying `2/500 = 0.4%`, both harmful `2/2`, `-0.01 [0.00, 0.00]` sp; `+1.65` sp over zero-margin, `+0.53`/`+0.88` sp over sorted/randomized `60/40`).
- **Downstream Decisions & Locked `Exp 116` Diagnostic (`Pool-All`):**
  - Pass-rate (`score >= 3`) MAE: `Proper` `9.17` pp and `MSE` `8.71` pp vs. `Spearman` `18.80` pp and `Pearson` `21.35` pp (constant `4.96` pp); 3-strategy Kendall $\tau_b$: `0.587` vs. `0.590/0.676/0.661`; 9-variant Kendall $\tau_b$: `0.281` vs. `0.288/0.335/0.333`.
  - Validation-only 5-fold OOF predicts `+9.66` sp vs. `MSE` and `+17.18/+20.81` sp vs. `Sp/Pe`, and locked `Exp 116` (`SHA-256 b555aaa6da78...` verified) predicts `+15.90/+19.26` sp (`100%` regime match).
