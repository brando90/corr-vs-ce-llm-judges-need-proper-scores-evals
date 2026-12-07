# Experiment 90 results: how many labeled items each ruler needs to pick the better judge

Run 12-07-2026 (America/Los_Angeles) on the box CPU, after the pre-registration [`PROTOCOL.md`](PROTOCOL.md) was pushed to `main` (commit `e8fec4f`). No model calls; API spend $0. Full generated tables: [`results/tables.md`](results/tables.md). Figures: [`figures/`](figures/).

Regret is in points of skill (100 times the target-risk gap to the best judge in the held-out truth half, divided by the base-rate risk). Intervals are 95% item-clustered bootstrap percentile intervals (200 replicates; groups resampled, then a fresh 50/50 split, 25 labeled draws per cell). They include split-to-split variation and are wide.

## 1. Theory (H1: supported)

- **Toy example (exact fractions, Lean-checked).** Four equally weighted binary items with $p^* = 1/10, 3/10, 7/10, 9/10$.

| judge | forecasts | raw Brier excess | $\rho^2$ with $p^*$ | best-affine-recalibrated excess | monotone-recalibrated excess |
|---|---|---|---|---|---|
| `qCal` (calibrated, coarse) | 1/5, 1/5, 4/5, 4/5 | 1/100 | 9/10 | 1/100 | 1/100 |
| `qAff` ($2/5 + p^*/4$) | 17/40, 19/40, 23/40, 25/40 | 91/1600 | 1 | 0 | 0 |
| `qMono` (monotone, non-affine) | 1/10, 1/8, 3/20, 9/10 | 533/6400 | 1690/2891 | 1201/28910 | 0 |

  Raw Brier ranks `qCal` > `qAff` > `qMono`. Pearson ranks `qAff` > `qCal` > `qMono`, which is exactly the best-affine-recalibrated order. After monotone recalibration `qAff` and `qMono` tie at Bayes and `qCal` is last, so Pearson puts a judge that is tied for best last. Each ruler is consistent for one deployment target and wrong for the others.
- **General theorems (Lean, zero `sorry`, standard axioms only; [`lean/axioms_output_07Dec2026.txt`](lean/axioms_output_07Dec2026.txt)):**
  - The expected-Brier gap equals the gap in squared distance to $p^*$.
  - The best affine recalibration leaves excess $V_p(1-\rho^2)$, which is the finite-sample moment identity plus completing the square. So Pearson with $p^*$ orders judges exactly as best-affine-recalibrated Brier does. Label noise multiplies every judge's correlation by the same positive factor.
  - Hoeffding bound for the raw-proper-score ruler: $P(\text{wrong pick}) \le \exp(-2N\Delta^2/w^2)$. So $N \ge w^2\log(1/\delta)/(2\Delta^2)$ guarantees error at most $\delta$.
- **Toy sample complexity (simulated, 20,000 draws, [`results/theory_numerics.json`](results/theory_numerics.json)).** The raw Brier ruler separating `qCal` from `qAff` ($\Delta = 0.0469$) has wrong-pick rate 8.6% at N = 32 and 2.7% at N = 64. The normal approximation puts the 5% point at N ≈ 43; Hoeffding guarantees it at N = 207. The Pearson ruler picking the best judge for its own target (affine-recalibrated Brier, where `qAff` is optimal) is wrong 33% of the time at N = 32, 19% at 64, 8.9% at 128 and 2.5% at 256. On this toy, correlation needs several times more labels to find its own best judge than the proper score needs to find its own.
- **Scaling heuristic (numerically checked, Lean pending).** $\int_0^\infty u\,\Phi(-u)\,du = 1/4$ and $\int_0^\infty \Phi(-u)\,du = 1/\sqrt{2\pi}$ (quadrature 0.25000 and 0.39894). For one judge pair with a gap drawn from a density positive at 0, regret is about $f(0)\sigma^2/(4N)$ and $P(\text{wrong})$ is about $f(0)\sigma/\sqrt{2\pi N}$. The fitted log-log slopes are 1.000 and 0.500. For a fixed pool the decay turns exponential once N is well past $\sigma^2/\Delta_{\min}^2$.

## 2. Finite-sample theory on real data (H4: supported)

Raw proper-score ruler, one rating per labeled item, items drawn with replacement, 4,000 draws per N ([`results/pairwise_theory.json`](results/pairwise_theory.json), figure 3). There are 10 judge pairs on each public set and 1,711 on R_v1, each at 7 values of N. The empirical wrong-order rate never exceeded the Hoeffding bound by more than 3 Monte Carlo standard errors: 0 violations in 12,327 cells. The normal approximation $\Phi(-\sqrt N\Delta/\sigma)$ has mean absolute error 0.010 (SNLI), 0.007 (MNLI-m), 0.029 (alphaNLI), 0.009 (DICES-350), 0.011 (DICES-990) and 0.005 (R_v1). The largest single error is 0.39 (an R_v1 pair at small N, where the discrete score makes ties likely).

## 3. N sweep: who wins, and at what N (k = 1 rating per labeled item)

**Target `T_raw` (deploy the judge as is).** Mean regret, corr vs raw proper score, with the paired difference corr minus proper:

| set | N | corr | proper | CE | corr - proper |
|---|---|---|---|---|---|
| DICES-350 | 16 | 13.32 | 5.39 | 2.44 | 7.94 [3.87, 12.29] |
| DICES-350 | 64 | 12.01 | 0.67 | 0.07 | 11.34 [6.86, 17.55] |
| DICES-990 | 64 | 6.83 | 0.83 | 0.08 | 6.00 [1.85, 10.05] |
| DICES-990 | 200 (all pool) | 2.23 | 0.01 | 0.00 | 2.22 [0.00, 6.38] |
| MNLI-m | 64 | 4.16 | 1.52 | 1.18 | 2.63 [0.06, 5.72] |
| MNLI-m | 256 | 2.08 | 0.51 | 0.48 | 1.57 [-0.39, 5.57] |
| SNLI | 256 | 1.73 | 0.82 | 0.27 | 0.92 [-0.50, 2.79] |
| alphaNLI | 200 (all pool) | 1.19 | 1.44 | 1.72 | -0.25 [-1.04, 0.34] |
| R_v1 | 32 | 10.16 | 6.37 | 5.84 | 3.78 [-2.84, 18.05] |

H2 (pre-registered) is **not supported**. At the largest N, proper has the lower mean regret in 5 of 6 sets, as predicted. The paired interval excludes 0 in only 1 set at that N (DICES-350; DICES-990's lower end is 0.00). At smaller N the gap is clearer: on DICES-350 the interval is above 0 from N = 4 to 256, on DICES-990 from N = 8 to 128, and on R_v1 at N = 4 and 8 (16.47 [1.12, 47.06] and 11.48 [0.85, 39.71]). On binary alphaNLI correlation is nominally better (not significant). In the tested range, correlation's raw-target regret on DICES-350 stays above 10 points at every N: it keeps picking a judge that is not the best raw forecaster.

**Target `T_cal` (deploy after recalibration).** Corr+recal minus proper+recal: SNLI -0.13 to 0.27; MNLI-m 0.03 to 0.25; alphaNLI -0.29 [-1.00, 0.23] at N = 200; DICES-350 0.28 to 0.66; R_v1 2.1 to 5.3. All of these intervals include 0. On DICES-990 the difference is +0.67 to +0.75 points with the interval above 0 at N = 8 to 128 (for example 0.75 [0.21, 1.66] at N = 64), so proper-score selection is better there. **Experiment 59's pattern (correlation-then-recalibrate beat cross-validated proper selection 20/20) does not recur against raw proper selection followed by recalibration.** Correlation-then-recalibrate is never significantly better and is significantly worse on DICES-990. This agrees with Experiment 59's own sensitivity arm (raw proper selection best or tied) and Experiment 81. Experiment 59's path B (cross-validated calibrated selection) was not rerun here. CE-then-recalibrate has the lowest point estimate in most cells (exploratory; not pre-registered as a comparison).

**Smallest N on the grid with mean regret ≤ 1 point / P(wrong) ≤ 0.05** ('-' = not reached):

| set | corr (raw) | corr+recal | proper (raw) | proper+recal | CE (raw) | CE+recal |
|---|---|---|---|---|---|---|
| SNLI | - / - | 256 / - | 256 / - | 256 / - | 128 / - | 128 / - |
| MNLI-m | - / - | 128 / - | 128 / - | 128 / - | 128 / - | 64 / - |
| alphaNLI | - / - | - / - | - / - | - / - | - / - | - / - |
| DICES-350 | - / - | - / - | 64 / 64 | 8 / - | 32 / 32 | 4 / - |
| DICES-990 | - / - | 64 / - | 64 / 128 | 8 / 128 | 32 / 64 | 4 / 64 |
| R_v1 | - / - | - / - | - / - | - / - | - / - | - / - |

On R_v1 (59 judges, pool of 33 to 36 items) no ruler gets P(wrong) below 0.90, and regret plateaus at about 6 to 10 points. With this few items, nothing picks the single best of 59 near-tied configurations. On DICES-350 the recalibrated-target oracle flips between two judges across splits (Astra 77%, Opus 23%), so P(wrong) stays near 0.77 there even though regret is under 1 point.

## 4. Scaling fits (H5: formally supported, weak)

On the five public sets, for the proper ruler on `T_raw`, the exponential form $c + a e^{-N/\tau}$ has the lower residual sum of squares in 5 of 5 (pre-registered prediction: at least 3). On R_v1 the fitted power-law exponent is $b = 0.62$ with bootstrap interval [0.09, 5.00]. The upper end is the fit's bound, the fit uses 4 uncapped N values, and the floor is $c = 2.8$ points. The pre-registered rule (interval includes 1) is met, but the interval is uninformative, so this is not evidence of a $1/N$ law. Public-set power-law exponents for mean regret: proper (raw) 0.27 to 0.64, CE (raw) 0.20 to 0.91, corr (raw) 0.06 to 0.27. Several intervals also run to the bound. These are curves over a fixed five-judge pool and look like exponential approach to 0, not scaling laws. The $N^{-1}$ / $N^{-1/2}$ regime from Section 1 needs many near-tied judges and many more items than R_v1 has.

## 5. Items versus ratings (H6: supported, 5 of 6)

At a fixed label budget $L = Nk \in \{32, 64, 128\}$, the proper ruler's raw-target regret is lowest at $k = 1$ in every budget for MNLI-m, alphaNLI, DICES-350, DICES-990 and R_v1. SNLI misses at L = 32 (k = 2: 3.00 vs k = 1: 3.06, within noise). For corr+recal, k = 1 is also lowest in most cells; the exceptions (DICES-350 at L = 32 and 64, R_v1 at L = 32) are within 0.03 points. Spread the labels over items, one rating each.

## Deviations and clarifications

- H6 counts only budgets that have an uncapped $k = 1$ cell. R_v1 has none at L = 64 or 128, because the pool is under 64 items. The first summary run counted the missing cell as a loss (4 of 6). The clarified rule gives 5 of 6.
- Ties in a ruler are broken uniformly at random. Pearson is undefined (treated as $-\infty$) when a side is constant on the labeled sample. Neither was spelled out in the protocol.
- The H4 MAE averages over many pairs with large gaps, where both prediction and simulation are near 0. The max-error column is the stricter view.

## QA

- `scripts/qa_recompute.py` recomputes raw-target regret for corr and proper independently: its own scoring formulas, split loop and seeds; only data loading is shared. It agrees with the main sweep on DICES-350 N = 64 (12.12 vs 12.01; 0.68 vs 0.67), MNLI-m N = 64 (4.09 vs 4.16; 1.52 vs 1.52), DICES-990 N = 32 (9.11 vs 8.94; 3.05 vs 2.80) and R_v1 N = 16 (13.67 vs 13.84; 7.87 vs 8.16) ([`results/qa_recompute.json`](results/qa_recompute.json)).
- The exact-fraction script reproduces every Lean number, and `tests/test_exp90.py` checks this (7 tests pass). The Lean build is clean and every theorem in `Axioms.lean` lists only `propext`, `Classical.choice`, `Quot.sound`.
