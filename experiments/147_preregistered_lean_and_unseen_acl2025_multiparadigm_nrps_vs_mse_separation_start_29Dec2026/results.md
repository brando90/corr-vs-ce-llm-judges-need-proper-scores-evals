# Experiment 147 Results — Lean 4.36.0 Location-Family vs. Four-Way Reversal Theory and Preregistered Multi-Paradigm Unseen ACL 2025 Cultural Familiarity Study

See `HOW_TO_READ_RESULTS.md` and `PREREG.md` for complete metric definitions, split units, subtraction direction, and frozen decision rules.

| Phase | Description | Status | Key Verified Metric / Artifact |
|---|---|---|---|
| **147A (Lean 4.36.0 + Numerics)** | Homoscedastic `nRPS ∝ MSE` equivalence + 4-way reversal & deployment sign flip (`lean/MeanVsDist147.lean`) | **DONE** | `7/7` Lean decls (`0 sorry`, `0` warnings, core axioms only); `25,000/25,000` checks `PASSED` (`max_abs_err = 3.14e-18`) |
| **147B Freeze & Pre-Registration** | Unseen Apache-2.0 ACL 2025 `CulturalFamiliarity` (`200` items, `100` prompt clusters, `10` countries, `968` votes, `90` raters) | **DONE** | Frozen in `PREREG.md` / `REGISTRATION.json` (`forecasts_exist_at_freeze: false`, `0.0%` truncation) |
| **147B 1-Item/Call Elicitation** | `4` frontier companies $\times$`3` paradigms (`scalar`, `rubric_conf`, `crowd_dist`) = `12` candidate judges | **DONE** | `2400/2400` (`100.00%`) unique valid single-item forecasts (`$0.00` spend, `0` errors) |
| **147B Frozen Analysis & Guards** | `1,000 x 5` prompt-cluster splits + `10,000` fixed-split cluster bootstrap + `252` country/rater-disjoint splits + recal/abstention | **DONE** | Byte-identical SHA-256 `96ee7e6658658a50...` across 2 runs; `5/5` `pytest` guards `PASSED` |

## Primary & Controlled Pool-Composition Summary (`1,000` Country-Stratified 50/50 Prompt-Cluster Splits $\times$`5` Single-Vote Draws, $n = 100$)

*(Metric: held-out individual-vote `nRPS` difference in skill points `sp` = `100 * (comparator_loss - proper_loss) / val_constant_loss`; positive favors proper `nRPS` selection.)*

| Candidate Pool | Judges ($J$) | `nRPS` vs. `Expected-Grade MSE` (sp) | $p_{\text{Holm}}$(`MSE`) | `nRPS` vs. `Spearman` (sp) | `nRPS` vs. `Pearson` (sp) | `nRPS` vs. `Constant` (sp) | `MSE`-Selected vs. `Constant` (sp) | Verdicts (`MSE` / `Corr` / `Const`) |
|---|---:|---|---:|---|---|---|---|---|
| **`Pool-All` (Primary: `scalar + rubric_conf + crowd_dist`)** | `12` | **`+9.99 [+0.00, +22.48]`** (`932/1000` pos; `57.3%` draw disagree) | `0.1379` | **`+17.72 [+3.41, +34.10]`** ($p_{\text{Holm}}=0.0080$, `1000/1000` pos) | **`+21.67 [+4.26, +37.65]`** ($p_{\text{Holm}}=0.0120$, `999/1000` pos) | `-5.69 [-11.05, -0.21]` ($p_{\text{Holm}}=0.0879$) | `-15.67 [-29.43, -4.04]` | **`NOT_CONFIRMED`** / **`CONFIRMED`** / **`DOES_NOT_BEAT_CONSTANT`** |
| **`Pool-SimplexOnly` (`rubric_conf + crowd_dist` ONLY; 100% $\Delta^4$vectors)** | `8` | `+0.40 [-0.68, +1.88]` (`543/1000` pos; `19.2%` draw disagree) | `0.9151` | `+16.22 [+1.12, +33.96]` ($p_{\text{Holm}}=0.0599$) | **`+20.10 [+1.34, +39.02]`** ($p_{\text{Holm}}=0.0480$; Split-0 boot `+31.12` sp, $p=0.0002$) | `-5.64 [-10.95, -0.55]` ($p_{\text{Holm}}=0.0799$) | `-6.04 [-11.75, -0.89]` | `NOT_CONFIRMED` / `INCONCLUSIVE` / `DOES_NOT_BEAT_CONSTANT` |
| **`Pool-CrowdOnly` (`crowd_dist` ONLY; homogeneous Exp 144/146 control)** | `4` | `+0.37 [-0.74, +1.93]` (`530/1000` pos) | `0.9411` | `+1.94 [-0.35, +5.11]` ($p_{\text{Holm}}=0.3477$) | `+1.85 [-0.26, +5.04]` ($p_{\text{Holm}}=0.3477$) | `-5.69 [-11.11, -0.18]` ($p_{\text{Holm}}=0.1758$) | `-6.06 [-11.80, -0.41]` | `NOT_CONFIRMED` / `INCONCLUSIVE` / `DOES_NOT_BEAT_CONSTANT` |

## Per-Judge Full-Sample Performance (`200` Unseen Items, `968` Human Votes; Full-Sample Constant `nRPS = 0.1559`, Bessel Truthful Floor `0.1173` = `+24.75` sp)

| Candidate Judge | Valid | Raw `nRPS` | Skill vs. Const (sp) | Spearman $\rho$| Pearson $r$| Vote `MSE` | Item-Mean `MSE` | Spread Gain vs. Sharp (sp) |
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

## Mechanistic Diagnosis & Secondary Verification
- **Why Correlation Fails (`CONFIRMED`, `+17.72/+21.67` sp, $p_{\text{Holm}} = 0.0080/0.0120$):** The single highest-Spearman (`0.286`) and highest-Pearson (`0.306`) candidate across all 12 judges is `openai__gpt-6.3-astra__rubric_conf`, which has `-40.08` sp raw `nRPS` skill (rank 10/12; picked by Spearman/Pearson on `27.0%`/`40.0%` of draws), whereas all 4 `crowd_dist` judges rank #1--#4 on raw `nRPS` (`-5.69` to `-10.34` sp; picked by `nRPS` on `100.0%` of draws, `0.0%` `scalar` or `rubric_conf`).
- **Why `nRPS` Separates from `Expected-Grade MSE` on `Pool-All` (`+9.99` sp, `932/1,000` pos, `NOT_CONFIRMED` at $p_{\text{Holm}} = 0.1379$) yet Ties Within `Pool-SimplexOnly` (`+0.40` sp) and `Pool-CrowdOnly` (`+0.37` sp):** `google__gemini-4-neon-low__scalar` achieves the #1 lowest individual-vote `MSE` (`1.368`, ahead of `crowd_dist` `1.375`), causing `MSE` on `Pool-All` to select 2-point `scalar` judges on `47.7%` of draws (`57.3%` draw disagreement with `nRPS`, losing `-15.67` vs. `-5.69` sp to the constant; `68/1,000` splits tie at `0.00` when `MSE` picks the same `crowd_dist` judge across all 5 draws, including Split 0 `0.00 [0.00, 0.00]` sp, leaving two-sided split-tail $p_{\text{Holm}} = 0.1379$). Once 2-point `scalar` judges are removed (`Pool-SimplexOnly`), `MSE` also rejects `rubric_conf` via its worse mean error (`1.659--2.085` vs. `1.375--1.457`) and converges with `nRPS` (`+0.40` sp, matching `Pool-CrowdOnly` `+0.37` sp).
- **Strict Country- & Rater-Disjoint Generalization (`252 = C(10, 5)` exact 5-country val / 5-country test partitions, `0%` rater/prompt/country overlap):**
  - `Pool-All`: vs. `MSE` `+10.09 [-0.51, +23.41]` sp (`200/252` pos, $p_{\text{Holm}}=0.8379$), vs. `Sp` `+15.37 [+1.24, +38.64]` sp, vs. `Pe` `+19.97 [+3.41, +40.43]` sp, vs. `Constant` `-4.30 [-12.73, +9.90]` sp (`MSE`-selected vs. `Constant`: `-14.39 [-33.79, +2.69]` sp).
  - `Pool-SimplexOnly` vs. `MSE`: `+0.33 [-0.87, +2.10]` sp; `Pool-CrowdOnly` vs. `MSE`: `+0.20 [-0.96, +1.83]` sp.
- **Disagreement-Stratum Dissociation (`Pool-All`):** High-disagreement items (`range >= 2`, `113/200` items) vs. `MSE` `+11.40 [-0.00, +25.42]` sp (vs. `Constant` `-1.69 [-6.64, +3.99]` sp); low-disagreement items (`range < 2`, `87/200` items) vs. `MSE` `+7.65 [+0.00, +20.15]` sp (vs. `Constant` `-12.39 [-26.21, -1.55]` sp).
- **Matched Distributional Recalibration & `Exp 145` 63-Map Abstention (`100` Outer Splits):**
  - Fitting 1D mean-only distributional recalibrators onto the `MSE`-selected judge closes the `Pool-All` gap (`CV3-Pr+2p` vs. `MSE + Mean->Cumulative-Logit`: `-1.71 [-4.40, +0.95]` sp; vs. `MSE + Mean->Tertile-Dirichlet`: `-1.16 [-6.87, +3.73]` sp; vs. `MSE+2p`: `+3.66 [-1.93, +26.20]` sp; vs. `Constant`: `-0.96 [-6.25, +2.92]` sp).
  - Because all 12 raw judges trail the constant on this difficult cross-cultural corpus, naive `Zero-Margin CV` deploys on `74.4%` of draws (`76.3%` bad deploys, `-1.66 [-6.28, +1.33]` sp) and `60/40 Split` deploys on `18.6%` (`-0.54 [-3.53, +0.48]` sp), whereas `Exp 145`'s **`Cluster-SE Bonferroni Margin Gate` abstains on `99.6%` of draws** (`0.4%` deploy, `-0.01 [+0.00, +0.00]` sp; `Margin - Zero = +1.65 [-1.33, +6.28]` sp, `Margin - 60/40 = +0.53 [-0.48, +3.53]` sp; `1.2%` 63-map boundary hits).
- **Downstream Decisions & Locked `Exp 116` Diagnostic (`Pool-All`):**
  - Pass-rate (`score >= 3`) MAE: `Proper` `9.17` pp and `MSE` `8.71` pp halve the error of `Spearman` `18.80` pp and `Pearson` `21.35` pp (constant `4.96` pp); 3-strategy Kendall $\tau_b$: `Proper` `0.587`, `MSE` `0.590`, `Sp` `0.676`, `Pe` `0.661`.
  - Validation-only 5-fold OOF accurately predicts `+9.66` sp vs. `MSE` (observed `+9.99`), `+17.18` sp vs. `Sp` (observed `+17.72`), and `+20.81` sp vs. `Pe` (observed `+21.67`), and locked `Exp 116` 1-feature predicts `+15.90/+19.26` sp (`100%` regime match `True/True`).

