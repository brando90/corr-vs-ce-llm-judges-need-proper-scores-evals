# Experiment 87 follow-up: raw forecast vs CE-fit and separate bootstrap families (RPS; post-hoc; ce_better / indeterminate / comparator_better)

## family = d1_only

| comparator | N=8 | N=16 | N=32 | N=64 | N=128 | N=256 | N=512 |
|---|---|---|---|---|---|---|---|
| pearson | 20/0/0 | 20/0/0 | 20/0/0 | 20/0/0 | 20/0/0 | 15/0/0 | - |
| pcal | 19/1/0 | 19/1/0 | 14/6/0 | 10/7/3 | 9/6/5 | 6/8/1 | - |
| raw_forecast | 5/4/11 | 9/1/10 | 9/4/7 | 10/5/5 | 11/4/5 | 8/4/3 | - |

## family = d2_only

| comparator | N=8 | N=16 | N=32 | N=64 | N=128 | N=256 | N=512 |
|---|---|---|---|---|---|---|---|
| pearson | - | - | - | - | - | - | 14/1/0 |
| pcal | - | - | - | - | - | - | 6/8/1 |
| raw_forecast | - | - | - | - | - | - | 8/5/2 |

## family = all_budgets

| comparator | N=8 | N=16 | N=32 | N=64 | N=128 | N=256 | N=512 |
|---|---|---|---|---|---|---|---|
| pearson | 20/0/0 | 20/0/0 | 20/0/0 | 20/0/0 | 20/0/0 | 15/0/0 | 14/1/0 |
| pcal | 19/1/0 | 19/1/0 | 14/6/0 | 10/6/4 | 9/6/5 | 6/8/1 | 6/8/1 |
| raw_forecast | 5/4/11 | 9/1/10 | 9/4/7 | 10/5/5 | 11/4/5 | 8/4/3 | 8/5/2 |

