# Experiment 76: single-label L1 / TVD is improper; Brier and log loss are strictly proper (SNLI)

**TLDR:** On 600 real ChaosNLI-SNLI items with five frozen frontier judges, scoring a forecast by L1 distance to a **single one-hot human label** (equivalently, twice the total variation distance to that label) rewards throwing away uncertainty:
- Sharpening any forecast toward its argmax lowers it monotonically.
- The argmax of the estimated human distribution beats that distribution by 0.178 [0.134, 0.220].

The Brier score and log loss go the other way: they are lowest at or near the honest temperature, and they punish the argmax by +0.163 Brier and +2.79 nats. Every judge's (honest, argmax) pair is a Holm-significant ranking reversal between L1 and Brier. TVD measured against a held-out **multi-rater** distribution, rather than a single label, behaves properly. All five pre-registered hypotheses held. The theory is proved in Lean (12 theorems, zero `sorry`).

Status: complete 12-01-2026. CPU only, \$0, no model calls. Pre-registration: [`PROTOCOL.md`](PROTOCOL.md), commit `4f84825`, pushed before any analysis script was written. Generated tables: [`results/summary.md`](results/summary.md). Figure: [`results/fig_sharpening_curves.svg`](results/fig_sharpening_curves.svg).

## What is scored

The target is $`R(q) = \mathbb{E}_{x \sim D}\, \mathbb{E}_{Y \sim p(\cdot \mid x)}\, S(q(\cdot \mid x), Y)`$, with $`K = 3`$ classes (contradiction, neutral, entailment). The outer expectation is the mean over the 600 items. The inner expectation is estimated in two ways:
- **single:** one held-out human label per item;
- **panel:** the mean over 50 held-out ChaosNLI ratings per item, the unbiased per-sample risk.

Primary design A splits each item's 100 ChaosNLI ratings at random into three disjoint parts, independent given the item:
- 1 rating is the label $`Y`$;
- 49 ratings form the oracle forecaster $`\hat{p}_{A}`$;
- 50 ratings form the reference $`\hat{p}_{B}`$, used for TVD-to-distribution and for the panel expectation.

Forecasts are tempered as $`q^{1/T}`$, where $`T = 0`$ is the argmax one-hot and $`T = \infty`$ is uniform. Every forecast is floored as $`(1 - 3\epsilon)q + \epsilon`$ with $`\epsilon = 10^{-6}`$, which sets the log loss of a one-hot forecast. Intervals come from a bootstrap clustered by SNLI image group (554 groups), 2,000 draws.

Single-label L1 is $`\sum_{k} |q_{k} - e_{Y,k}| = 2(1 - q_{Y})`$, and its expectation is $`1 + \sum_{k} q_{k}(1 - 2p_{k})`$. This is linear in $`q`$, so the best forecast is the vertex at the argmax of $`p`$. The identity matches the real forecasts to 4.4e-16.

## Headline numbers (design A, panel inner expectation, mean over items)

| Forecaster | single-label L1 | Brier | log loss | TVD to held-out $`\hat{p}_{B}`$ |
|---|---|---|---|---|
| Oracle $`\hat{p}_{A}`$, honest (T = 1) | 0.7028 | **0.3573** | **0.6386** | **0.0717** |
| Oracle, argmax (T = 0) | **0.5158** | 0.5108 | 3.5034 | 0.2536 |
| Astra, honest | 0.6611 | 0.4369 | 0.7539 | 0.1715 |
| Astra, argmax | 0.5795 | 0.5795 | 4.0028 | 0.2897 |
| GLM, honest | 0.8140 | 0.4122 | 0.6919 | 0.1633 |
| GLM, argmax | 0.5914 | 0.5861 | 4.0226 | 0.2935 |
| Uniform (T = ∞) | 1.3333 | 0.6667 | 1.0986 | 0.4352 |

Under single-label L1, the argmax of the human distribution is the best forecaster in the table. Under every proper score, the honest distribution is.

**Ranking reversals.** These are honest minus argmax, with a single held-out label. Positive L1 means L1 prefers the argmax; negative Brier means Brier prefers the honest forecast. Holm correction is over 12 tests.

| Forecaster | L1: honest − argmax [95% CI] | Brier: honest − argmax [95% CI] | Holm p (both) |
|---|---|---|---|
| Oracle | +0.178 [+0.134, +0.220] | −0.163 [−0.209, −0.119] | 0.006, 0.006 |
| Astra | +0.092 [+0.066, +0.119] | −0.132 [−0.160, −0.104] | 0.006, 0.006 |
| Opus | +0.212 [+0.172, +0.255] | −0.157 [−0.199, −0.113] | 0.006, 0.006 |
| Kimi | +0.120 [+0.092, +0.148] | −0.142 [−0.172, −0.113] | 0.006, 0.006 |
| GLM | +0.226 [+0.184, +0.268] | −0.171 [−0.214, −0.128] | 0.006, 0.006 |
| DeepSeek | +0.150 [+0.120, +0.179] | −0.144 [−0.174, −0.111] | 0.006, 0.006 |

With 2,000 draws, the smallest attainable Holm p over 12 tests is 0.006, so every reversal is at that floor.

Exploratory: among the 45 pairs of the 10 judge forecasters (5 honest, 5 argmax), L1 and Brier disagree in sign on 31 pairs and reverse with both Holm p < 0.05 on 21 (Holm over 90 tests). Every significant reversal pits an argmax forecast against an honest one. For example, argmax-Astra beats every other honest judge on L1 and loses to each of them on Brier. No pair of two honest judges reversed significantly.

## Pre-registered hypotheses

| Hypothesis | Outcome |
|---|---|
| H1: L1 falls monotonically as T falls, for at least 5 of 6 forecasters (panel); argmax($`\hat{p}_{A}`$) beats $`\hat{p}_{A}`$ on single-label L1 | **Supported.** 6 of 6 strictly monotone (panel). Single-label: 5 of 6; Kimi rises 0.6220 to 0.6256 at the last step, where its 8.7% invalid-then-uniform forecasts tie. −0.178 [−0.220, −0.134] |
| H2: $`\hat{p}_{A}`$ beats its T = 0, 0.5 and 2 versions on Brier and log loss; every judge's Brier and log-loss minimizing temperature is above 0 | **Supported.** Brier +0.163 / +0.022 / +0.041, log loss +2.79 / +0.054 / +0.081, all intervals above 0. Minimizing T: 1.0 to 1.5 for Brier and log loss for every judge (2.0 for Astra's panel Brier) |
| H3: the oracle pair and at least 3 of 5 judge pairs reverse (Holm) | **Supported.** Oracle plus 5 of 5 |
| H4: TVD to the 50-rating $`\hat{p}_{B}`$ is lower for $`\hat{p}_{A}`$ than its argmax; its minimizing T is in {0.75, 1, 1.5}; honest beats argmax for at least 4 of 5 judges | **Supported.** +0.182 [+0.169, +0.194]; minimizing T = 1.0; 5 of 5 judges (+0.10 to +0.16) |
| H5: the dev-calibrated temperature beats argmax on test-split log loss and Brier for all 5 judges | **Supported.** T* from 1.02 to 1.65; log loss −3.02 to −3.29, Brier −0.145 to −0.196, all intervals below 0; single-label L1 still prefers argmax by +0.18 to +0.27 |

**Secondary designs.** These use the original SNLI annotator labels as $`Y`$.
- **B-SNLI:** the oracle is ChaosNLI's 100-rating distribution. L1 still prefers the argmax for every forecaster, with the interval excluding 0 for 5 of 6 (Astra +0.027 [−0.001, +0.055]). Brier prefers the honest forecast for all 6 (−0.20 to −0.29).
- **C-SNLI-only:** the oracle is the remaining 3 or 4 SNLI labels. The judges' rows are identical to B, since only the oracle changes. The 3- or 4-label oracle is so coarse that its argmax does not help on L1 (−0.036 [−0.072, +0.001]), while Brier still prefers it to its argmax.

## Lean 4 (Lean 4.36.0, Mathlib `v4.36.0` / `fc4f59e5`, zero `sorry`, standard axioms only)

File: [`lean/SingleLabelL1/Basic.lean`](lean/SingleLabelL1/Basic.lean); build output [`lean/build_output_01Dec2026.txt`](lean/build_output_01Dec2026.txt); `#print axioms` output [`lean/axioms_output_01Dec2026.txt`](lean/axioms_output_01Dec2026.txt).

| Theorem | Statement |
|---|---|
| `l1_oneHot` | On the simplex, $`\sum_{k} |q_{k} - e_{y,k}| = 2(1 - q_{y})`$ |
| `eL1_identity`, `eL1_eq` | $`\mathbb{E}_{Y \sim p} \sum_{k} |q_{k} - e_{Y,k}| = 1 + \sum_{k} q_{k}(1 - 2p_{k}) = 2(1 - \langle p, q \rangle)`$ |
| `inner_le_max`, `oneHot_simplex` | Helper lemmas |
| `eL1_vertex_le` | The argmax vertex minimizes expected single-label L1 over the simplex |
| `eL1_vertex_lt` | Strict minimizer when the maximum is unique |
| `eL1_improper` | If $`p`$ has a unique maximum and is not a vertex, the truthful forecast is strictly worse than its argmax |
| `brier_oneHot`, `eBrier_identity` | $`\mathbb{E}_{Y \sim p} \sum_{k} (q_{k} - e_{Y,k})^{2} = \sum_{k} (q_{k} - p_{k})^{2} + \sum_{k} p_{k}(1 - p_{k})`$ |
| `eBrier_strictly_proper` | Brier is strictly proper on any finite label set |
| `instance_l1_vs_brier` | For $`p = (1/2, 3/10, 1/5)`$, L1 prefers the vertex while Brier prefers $`p`$ |

Related results already in the repository: Brier decomposition over rationals (`brier_decomposition`, Experiment 35 `BrierCorr.lean`), and log-loss strict propriety (`IrtPropriety.logLoss_strictly_proper`, Experiment 71). Exact-fraction checks ran first ([`scripts/exact_checks.py`](scripts/exact_checks.py)). They cover 2,000 random rational laws, exhaustive rational simplex grids for the argmin, and a claimed-false case ($`\mathbb{E}`$ L1 of the truth 31/25 against 1 for the vertex). All pass.

## Mega QA

**Determinism.** `run_exp76.py`, `make_report.py` and `exact_checks.py` were each run twice. All outputs are byte-identical (SHA-256).

**Tests.** `pytest`: 5 of 5 pass.

**Adversarial review.**
1. **This is not a new theorem.** The improperness of single-label L1 is textbook (it is linear in $`q`$). The contribution is showing that it bites on real judges and real human labels, by large and significant margins, and that it flips rankings.
2. **The log-loss penalty for argmax depends on the floor $`\epsilon`$.** It is about $`-\log \epsilon`$ times the error rate. The Brier and L1 conclusions do not depend on $`\epsilon`$.
3. **The oracle is an estimate.** $`\hat{p}_{A}`$ uses 49 ratings, so it is not the true $`p`$. The rating split makes $`Y`$, $`\hat{p}_{A}`$ and $`\hat{p}_{B}`$ independent given the item, so the comparisons stay unbiased; finite-sample noise in $`\hat{p}_{A}`$ only makes the oracle look worse than the truth would. TVD to $`\hat{p}_{B}`$ carries a positive finite-sample bias of about 0.07 even for the oracle, so it is "proper-ish", not a proper scoring rule.
4. **The ChaosNLI-SNLI subset is selected.** These items were chosen for disagreement (`snli_agree_3`), so its $`p`$ is far from one-hot. That makes the L1 failure larger than on typical high-agreement SNLI items. As $`p`$ approaches a vertex, the argmax and the truth coincide and the gap vanishes.
5. **Prior exposure.** The ratings and judge forecasts were used by earlier experiments. Invalid judge forecasts are replaced by uniform (8.7% for Kimi), as in Experiment 57.
6. **RPS is secondary.** It is reported in `results/summary.md` in the order contradiction < neutral < entailment, because NLI labels are nominal.
7. No second-model QA pass was run.

## Deviations

None from the protocol. Two notes:
- The two items with only 4 original SNLI labels use 3 remaining labels in design C.
- The data are not committed (the Experiment 39 bundle and the ChaosNLI raw file are gitignored). Their SHA-256 values are in `results/exp76_results.json`: bundle `a6271b7a…`, raw `99f9015d…`.

## Reproduce

```bash
python scripts/exact_checks.py
python scripts/run_exp76.py && python scripts/make_report.py   # seconds; needs the Experiment 39 bundle and raw ChaosNLI-SNLI file
python -m pytest -q tests
cd lean && lake exe cache get && lake build && lake env lean Axioms.lean
```

**TLDR-end:** Single-label L1 (2 x TVD to a one-hot human label) is improper on real SNLI judges. Sharpening to the argmax always lowers it, and the argmax of the human distribution beats the distribution itself by 0.178. Brier and log loss reverse every one of those rankings and are minimized near the honest temperature. TVD against a multi-rater distribution behaves properly. Lean: 12 theorems, zero `sorry`.
