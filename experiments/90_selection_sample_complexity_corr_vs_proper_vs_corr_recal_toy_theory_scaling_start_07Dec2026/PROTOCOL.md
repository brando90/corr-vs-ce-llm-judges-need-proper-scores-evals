# Experiment 90 protocol (pre-registration): how many labeled items does each ruler need to pick the better judge?

**Written:** 12-07-2026 (America/Los_Angeles), before any empirical run of `scripts/run_sweep.py` or `scripts/pairwise_theory.py`. Only data loading and item and judge counts were looked at before this file was committed. The toy example and the Lean theorems (Section 2) were written first; they use no data.

**Source of the question.** Brando's 11-27-2026 notebook note, Day 5: "Corr vs CE: +1 ex. to the synthetic/toy examples; → theoretical derivation; → empirics & sample complexity, N; ≈ scaling laws." Reading used here: one more toy example where the rulers disagree, a derivation of when and by how much they disagree and of the finite-sample selection error, an N sweep on real multi-annotator data, and a scaling-law fit of selection error against N. The repository already measures how many labels a calibration head needs to fit (Experiments 28, 31, 79, 87). This experiment measures something else: how many labeled items a ruler needs to choose the right judge (Experiment 59 asked this at 25 to 200 single ratings with five judges and one target).

**Spend:** CPU only; frozen forecasts; no model calls; API spend $0 (nothing added to the shared $2,000 ceiling).

## 1. Rulers, targets and arms

A *ruler* turns $N$ labeled items with $k$ human ratings each into a pick among the candidate judges.

- `P` (correlation): the judge with the largest Pearson correlation between its expected score $E_q[y]$ (labels coded $0,\dots,K-1$, as in Experiment 59) and the mean of the item's $k$ sampled ratings. A judge with constant expected score on the sample gets $-\infty$.
- `S` (raw proper score): the judge with the smallest mean primary proper score of its raw forecast over the $N k$ (item, rating) pairs. Primary score: Brier on the ChaosNLI sets, normalized ranked probability score (nRPS) on DICES and on VeriBench `R_v1`.
- `S_CE` (raw cross-entropy): the same with log loss (forecasts floored at $10^{-6}$, as the frozen loader does).

A *target* is the quantity the pick is judged on, computed on held-out truth items with all their ratings:

- `T_raw`: expected single-rating primary score of the raw forecast under the item's empirical rating distribution (deploy the judge as is).
- `T_cal`: the same after recalibration, 5-fold cross-fitted inside the truth half (folds by group), so the recalibrator is never scored on items it was fitted on. Recalibrator: the Experiment 57 multinomial-logit map on $[\log q, 1]$ (ridge $10^{-3}$) for ChaosNLI and DICES; for `R_v1` (6 classes, about 36 truth items) a cumulative-logit ordinal model on the judge's expected score (the cert-judge `fit_ce_ordinal` form, $\ell_2 = 10^{-3}$), because a 42-parameter multinomial map would overfit.

Named arms reported: on `T_raw`: `P`, `S`, `S_CE`. On `T_cal`: `P` (this is correlation-then-recalibrate), `S` then recalibrate, `S_CE` then recalibrate. The oracle pick is the judge with the smallest target value in that truth half.

**Regret** of an arm = target value of its pick minus the oracle's, divided by the truth half's base-rate risk (the marginal rating distribution of the truth half as the forecast), times 100: points of skill. **P(wrong pick)** = share of draws whose pick is not the oracle. **P(regret > 1)** = share with regret above 1 point of skill.

## 2. Theory (no data)

- Toy example (`scripts/toy_exact.py`, exact fractions; `lean/SelectionSC/Basic.lean`): four equally weighted binary items with $p^* \in \{1/10, 3/10, 7/10, 9/10\}$ and three judges. `qCal` is calibrated but coarse, `qAff` $= 2/5 + p^*/4$ is a perfect ranker squashed affinely, `qMono` is a perfect ranker with a monotone non-affine distortion. Raw Brier ranks `qCal` first, Pearson ranks `qAff` first and `qMono` last, and after monotone recalibration `qMono` and `qAff` are both Bayes-optimal.
- General statements: the expected-Brier gap is the gap in squared distance to $p^*$; the best affine recalibration of $q$ has excess $V_p(1-\rho^2)$, so Pearson orders judges exactly as best-affine-recalibrated Brier does, and label noise rescales every judge's correlation by the same factor; Hoeffding's bound on the raw-score ruler's wrong-pick probability, $\exp(-2N\Delta^2/w^2)$, and the $N$ it implies for a target error $\delta$.
- Scaling heuristic (numerically checked, not in Lean): for a pair with gap $\Delta$ and per-item difference SD $\sigma$, the normal approximation gives $P(\text{wrong}) \approx \Phi(-\sqrt{N}\Delta/\sigma)$ and regret $\Delta\,\Phi(-\sqrt{N}\Delta/\sigma)$. Integrating over a gap density $f$ with $f(0) > 0$ gives regret $\approx f(0)\sigma^2/(4N)$ and $P(\text{wrong}) \approx f(0)\sigma/\sqrt{2\pi N}$: power laws with exponents 1 and 1/2 while many near-ties remain, and exponential decay once $N \gg \sigma^2/\Delta_{\min}^2$ for a fixed pool.

## 3. Data (frozen; no new labels)

- D1–D5: the frozen Experiment 39 bundle through the Experiment 57 loader (`experiments/57_*/scripts/frozen.py`): ChaosNLI SNLI (600 items, 554 image groups), MNLI-m (600), alphaNLI (400), DICES-350 (350), DICES-990 (400 items); five frozen frontier judges. Groups: SNLI image; otherwise the item.
- D6: VeriBench `R_v1` ratings, `brando90/veribench` Experiment 100 `inputs/items.jsonl` (SHA-256 `ad9ed552fc2ffac6328e6010bf6be82215dd74f1eddd791622d433126877a96c`; 75 items, 25 tasks, 4 or 5 ratings per item on 0–5). Judges: the cert-judge Experiment 39 harvest (`brando90/cert-judge` at `11ab48e4f4597fa5da13d124d7feb56ddc231f04`, 60 configurations, three `crit` repeats per item, scores in $[0,1]$), turned into 6-class forecasts by `binned_repeats_to_probs` (bin $\lfloor 5s + 0.5 \rfloor$, Laplace $\alpha = 0.5$), exactly as cert-judge Experiment 70 did. Item set fixed before any outcome: the 72 items scored by at least 57 of the 60 configurations (25 tasks); judges: the 59 configurations with a valid score on all 72 (drops `qwen36|LEX`). Groups: task. The `R_v1` train/val/test split is not used; every item is in the pool/truth splitting below.

## 4. Design

- **Grid.** $N \in \{4, 8, 16, 32, 64, 128, 256\}$, capped at the pool size (cells whose cap binds are labeled "capped"); $k \in \{1, 2, 4, 8\}$ ratings per labeled item ($k \in \{1, 2, 4\}$ on `R_v1`). Ratings are drawn without replacement from the item's ratings; labeled items without replacement from the pool.
- **Point estimates:** 200 random group splits of the original items into a 50% pool and a 50% truth half; in each, 25 independent labeled draws per $(N, k)$. Mean over the 5,000 draws.
- **Intervals:** item-clustered bootstrap. 200 replicates; each resamples groups with replacement from the full set, then splits the distinct resampled groups 50/50 (duplicates stay in one half), then runs 25 draws per $(N, k)$. 95% percentile interval of the replicate means. Paired differences between arms use the same draws.
- **Seeds:** `numpy.random.SeedSequence([20261207, 90, set, rep, kind])`.

## 5. Hypotheses and decision rules (fixed now)

- **H1 (theory).** The Lean project builds with no `sorry`, and `#print axioms` lists only `propext`, `Classical.choice`, `Quot.sound`. The exact-fraction script reproduces every Lean number.
- **H2 (`T_raw`, consistency).** `S` is the consistent ruler for `T_raw` and `P` is not. Prediction: at the largest uncapped-or-capped $N$ with $k = 1$, mean regret of `S` is below that of `P` in at least 4 of the 6 sets, and the paired `P` minus `S` interval lies above 0 in at least 3.
- **H3 (`T_cal`, the Experiment 59 question).** No directional prediction. The theorem says Pearson is the consistent ruler for best-affine-recalibrated Brier; the recalibrators used here are not affine. Reported as is, including if correlation-then-recalibrate beats raw proper selection (Experiment 59 found it beat cross-validated proper selection in 20 of 20 cells).
- **H4 (finite-sample theory, `S`, $k=1$, full data, labeled items drawn with replacement, 4,000 draws per cell).** For every judge pair and $N$ on the grid: (a) the empirical wrong-order rate never exceeds the Hoeffding bound by more than 3 Monte Carlo standard errors; (b) the normal approximation $\Phi(-\sqrt{N}\Delta/\sigma)$ has mean absolute error at most 0.05 over pairs and $N$ in each set.
- **H5 (scaling).** Fit $r(N) = c + a N^{-b}$ ($a, b, c \ge 0$, least squares on the grid means, $k = 1$) to mean regret of each arm and target, and also the exponential form $c + a e^{-N/\tau}$. Prediction: on `R_v1` (59 judges, many near-ties) the regret exponent $b$ of `S` on `T_raw` has a bootstrap interval that includes 1; on the five-judge public sets the exponential form has the lower residual sum of squares in at least 3 of 5. Fitted exponents are reported with bootstrap intervals for every arm, and the same fits for $P(\text{wrong pick})$ (theory: exponent 1/2 in the near-tie regime).
- **H6 (items versus ratings at a fixed label budget).** At budgets $L = Nk \in \{32, 64, 128\}$ (all splits of $L$ on the grid), the `S` arm on `T_raw` has its lowest mean regret at $k = 1$ in at least 4 of the 6 sets. The same table is reported for `P` without a prediction.

Anything not listed here is exploratory and labeled so. Deviations will be logged in `results.md` with the reason.
