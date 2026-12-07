# Experiment 87 follow-up tables (12-07-2026; descriptive, from stored CSVs)

## Smallest budget from which Pearson-then-calibrate has a lower mean RPS than CE-fit at every larger feasible budget (point estimates)

Cells with such a budget: 8 of 20; median over those cells: 64.

| set | judge | smallest sustained budget |
|---|---|---|
| MD-Agreement | claude-opus-5-5 | 128 |
| MD-Agreement | deepseek-v4.1-flash | none (CE-fit lower at the largest feasible N) |
| MD-Agreement | glm-5.3 | none (CE-fit lower at the largest feasible N) |
| MD-Agreement | gpt-6-astra | none (CE-fit lower at the largest feasible N) |
| MD-Agreement | kimi-k3 | none (CE-fit lower at the largest feasible N) |
| MHS | claude-opus-5-5 | none (CE-fit lower at the largest feasible N) |
| MHS | deepseek-v4.1-flash | 64 |
| MHS | glm-5.3 | 64 |
| MHS | gpt-6-astra | 64 |
| MHS | kimi-k3 | 64 |
| POPQUORN | claude-opus-5-5 | none (CE-fit lower at the largest feasible N) |
| POPQUORN | deepseek-v4.1-flash | none (CE-fit lower at the largest feasible N) |
| POPQUORN | glm-5.3 | none (CE-fit lower at the largest feasible N) |
| POPQUORN | gpt-6-astra | none (CE-fit lower at the largest feasible N) |
| POPQUORN | kimi-k3 | none (CE-fit lower at the largest feasible N) |
| Wikipedia Toxicity | claude-opus-5-5 | none (CE-fit lower at the largest feasible N) |
| Wikipedia Toxicity | deepseek-v4.1-flash | 32 |
| Wikipedia Toxicity | glm-5.3 | 128 |
| Wikipedia Toxicity | gpt-6-astra | none (CE-fit lower at the largest feasible N) |
| Wikipedia Toxicity | kimi-k3 | 64 |

## Verdict counts by set, RPS, N = 8 to 256, all feasible (cell, N) pairs: ce_better / indeterminate / comparator_better

| set | vs raw Pearson-fit | vs Pearson-then-calibrate |
|---|---|---|
| MD-Agreement | 30/0/0 | 25/5/0 |
| MHS | 25/0/0 | 11/7/7 |
| POPQUORN | 30/0/0 | 28/2/0 |
| Wikipedia Toxicity | 30/0/0 | 13/14/3 |

## Verdict counts by judge, RPS, N = 8 to 256, all feasible (cell, N) pairs: ce_better / indeterminate / comparator_better

| judge | vs raw Pearson-fit | vs Pearson-then-calibrate |
|---|---|---|
| claude-opus-5-5 | 23/0/0 | 16/7/0 |
| deepseek-v4.1-flash | 23/0/0 | 13/6/4 |
| glm-5.3 | 23/0/0 | 17/4/2 |
| gpt-6-astra | 23/0/0 | 17/4/2 |
| kimi-k3 | 23/0/0 | 14/7/2 |

## Equal-weight pooling over the four sets (mean over sets of the mean over judges; RPS; N <= 128)

| N | CE-fit | raw Pearson-fit | Pearson-then-calibrate | RPS-fit | pooled histogram | uniform | raw judge forecast |
|---|---|---|---|---|---|---|---|
| 8 | 0.1580 | 0.1926 | 0.1815 | 0.1607 | 0.1927 | 0.2219 | 0.1510 |
| 16 | 0.1501 | 0.1907 | 0.1653 | 0.1525 | 0.1850 | 0.2219 | 0.1510 |
| 32 | 0.1456 | 0.1861 | 0.1539 | 0.1466 | 0.1804 | 0.2219 | 0.1510 |
| 64 | 0.1432 | 0.1810 | 0.1467 | 0.1432 | 0.1779 | 0.2219 | 0.1510 |
| 128 | 0.1420 | 0.1746 | 0.1427 | 0.1413 | 0.1766 | 0.2219 | 0.1510 |

## Fixed cells: the 15 non-MHS cells at every budget (MHS has no N >= 256 cells), CE vs Pearson-then-calibrate, RPS: ce_better / indeterminate / pcal_better

| N | all feasible cells | non-MHS cells only |
|---|---|---|
| 8 | 19/1/0 | 14/1/0 |
| 16 | 19/1/0 | 14/1/0 |
| 32 | 14/6/0 | 13/2/0 |
| 64 | 10/6/4 | 10/4/1 |
| 128 | 9/6/5 | 9/5/1 |
| 256 | 6/8/1 | 6/8/1 |
| 512 | 6/8/1 | 6/8/1 |

## Raw judge forecast vs CE-fit, mean RPS point estimates only (no interval): cells where the raw forecast has the lower mean RPS

| N | cells | raw forecast lower | exact tie (to 6 decimals) | CE-fit lower |
|---|---|---|---|---|
| 8 | 20 | 12 | 0 | 8 |
| 16 | 20 | 11 | 0 | 9 |
| 32 | 20 | 10 | 0 | 10 |
| 64 | 20 | 8 | 0 | 12 |
| 128 | 20 | 7 | 0 | 13 |
| 256 | 15 | 6 | 0 | 9 |
| 512 | 15 | 5 | 1 | 9 |
