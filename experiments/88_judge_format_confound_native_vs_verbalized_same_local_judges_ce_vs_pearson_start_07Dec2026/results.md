# Experiment 88 results: judge-format confound, native vs verbalized probabilities of the same local judges

**As of:** 12-07-2026. `PROTOCOL.md` (commit 8c3718c) and `AMENDMENT_01_12-07-2026.md` (draw-cache reset after a crash that produced no output) were committed before any score existed. Run 12-07-2026 on skampere1 CPU (Python 3.12, numpy 2.2.6), code written with Claude Code (headless worker, claude-sonnet-5-5). No model call, \$0. Judges: gemma-2-2b, qwen2.5-1.5b, qwen2.5-3b, llama3.2-3b (local, Exp 46 outputs); 19 of 20 (set, judge) cells used (llama3.2-3b on DICES-350 has 93 items valid in both formats, below the 100 minimum); N = 8 to 64 ratings (the 128 cell is infeasible with 80 to 120 training items).

## Bottom line

- **Claim D ("the CE-vs-Pearson sign comes from which judges, not the format") is MIXED, as I predicted.** The sign of the CE advantage over raw Pearson-fit does not flip with format (same sign of the mean RPS gap in 17 of 19 cells at N = 16 and 15 of 19 at N = 64; a decisive verdict flips in 1 of 19 cells, so H88-2 holds and H88-3, the 20% flip bar, fails), but the size of the advantage does depend on format (H88-1 holds): at N = 16 the interaction is decisive in 14 of 19 cells and in 11 of 19 the CE advantage is larger with native probabilities (3 larger with verbalized, 5 indeterminate). Mean RPS gap (raw Pearson minus CE-fit) at N = 16: 0.074 native vs 0.054 verbalized.
- **CE-fit beats raw Pearson-fit in nearly every cell in both formats:** native 19 of 19 at every N; verbalized 17 of 19 at N = 16 (1 comparator better, 1 indeterminate), 14 of 19 at N = 64 (1 comparator better, 4 indeterminate). So within a fixed judge the Exp 18 reading that format cannot reverse the CE-vs-raw-Pearson direction is supported here; the larger native advantage is a magnitude effect.
- **A warning that limits what this says about CE-fit:** with these four small local judges, CE-fit is **not** a good method in absolute terms. Against Pearson-then-calibrate, CE-fit is *worse* in most cells: at N = 16 the comparator is better in 6 of 19 native cells (CE better in 5, 8 indeterminate) and 16 of 19 verbalized cells (CE better in 0); at N = 64, 13 of 19 native and 15 of 19 verbalized. Mean RPS at N = 16: native CE-fit 0.241, Pearson-then-calibrate 0.226, pooled histogram 0.225, uniform 0.237; verbalized CE-fit 0.312 (worse than uniform), Pearson-then-calibrate 0.233. A 27-transform power/shift fit cannot repair a weak judge's ordering, while the four-bin calibration learns the label distribution; this is the opposite of the Exp 87 result with frontier judges, where CE-fit beat Pearson-then-calibrate at N <= 16 in 19 of 20 cells. **Judge quality, not only format, drives which method wins.** (Descriptive; the four-bin calibration and these judges are not a sample of judges in general.)
- Native probabilities are the better raw signal: the unfitted forecast has mean RPS 0.323 native vs 0.348 verbalized, top-1 agreement 0.458 vs 0.368 (`results/raw_judge_scores.csv`), and the CE-fit gap to the histogram is smaller natively (0.241 vs 0.312 at N = 16).
- **Not tested, said plainly:** the 44-judge 3-vote pool and the pool-age and family confounds of Exp 18, and frontier judges in native or 3-vote format. A frontier real-format arm costs about USD 20 to 25 (earlier estimate, not a ledger figure); I did not run it (no paid calls without Brando's word).
- Prior expectation versus outcome: I expected MIXED with a larger native CE advantage and mostly unchanged sign: confirmed on the Pearson contrast. I did not expect CE-fit to lose to Pearson-then-calibrate in most cells with these weak judges.

## Main table (RPS, mean over 19 cells; lower is better; CE, TVD and per-format verdict counts in `results/tables_88.md`)

| format | N | CE-fit | raw Pearson-fit | Pearson-then-calibrate | RPS-fit | pooled histogram | uniform |
|---|---|---|---|---|---|---|---|
| native | 16 | 0.2413 | 0.3153 | 0.2259 | 0.2448 | 0.2248 | 0.2372 |
| native | 64 | 0.2351 | 0.3059 | 0.2057 | 0.2350 | 0.2165 | 0.2372 |
| verbalized | 16 | 0.3123 | 0.3665 | 0.2332 | 0.3063 | 0.2248 | 0.2372 |
| verbalized | 64 | 0.3061 | 0.3567 | 0.2185 | 0.2969 | 0.2165 | 0.2372 |

Verdicts CE-fit vs raw Pearson-fit (ce_better / indeterminate / comparator_better, 19 cells): native N = 16: 19/0/0, N = 64: 19/0/0; verbalized N = 16: 17/1/1, N = 64: 14/4/1. Figures (grid on): `results/fig1_rps_vs_budget_by_format.png`, `results/fig2_ce_advantage_native_vs_verbalized.png`.

## Caveats

1. Six small open-weight models (four used); verbalized outputs of small models are coarse and often invalid, and only items valid in both formats are used, which selects easier items. Item sets are 93 to 150; 19 cells share items within a set, so cells are not independent replications.
2. Intervals are item-clustered and conditional on the training draws (200 per fold), as in Exps 28 and 87.
3. Prior exposure: all five sets, these items and these judges appeared in Exps 28, 46 and 81.
4. "Native" here means llama.cpp next-token label probabilities; in Exps 10 and 18 "native" meant the verbalized vector.
5. The fit method is Exp 28's CE-fit over 27 fixed transforms; a different fit family (for example a learned calibrator) could change the CE-fit conclusions. This experiment cannot say anything about trained judges.
6. Combined QA record for experiments 87 to 89: `../QA_87_88_89_12-07-2026.md`, if present.

## Files

`PROTOCOL.md`, `AMENDMENT_01_12-07-2026.md`, `scripts/` (`run88.py`, `hypotheses88.py`, `make_figures88.py`), `tests/test_exp88.py`, `results/`.
