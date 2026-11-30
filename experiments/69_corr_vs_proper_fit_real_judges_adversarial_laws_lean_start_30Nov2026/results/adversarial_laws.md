| law family | laws | LS recovers m | Spearman+LS recovers m | decoder | Brier match | RPS match | min Brier gap | median Brier gap |
|---|---|---|---|---|---|---|---|---|
| random_K2_control | 1965 | 1965 | 486 | bernoulli | 1965 | 1965 | 0 | 0 |
| random_K2_control | 1965 | 1965 | 486 | binomial | 1965 | 1965 | 0 | 0 |
| random_K2_control | 1965 | 1965 | 486 | maxent | 1965 | 1965 | 0 | 4.18e-33 |
| random_K2_control | 1965 | 1965 | 486 | oracle_by_mean | 1965 | 1965 | 0 | 0 |
| random_K3 | 1996 | 1996 | 407 | binomial | 5 | 5 | 0 | 0.075 |
| random_K3 | 1996 | 1996 | 407 | maxent | 7 | 7 | 0 | 0.0675 |
| random_K3 | 1996 | 1996 | 407 | oracle_by_mean | 1837 | 1837 | 0 | 0 |
| random_K4 | 1993 | 1993 | 417 | binomial | 0 | 0 | 0.001 | 0.12 |
| random_K4 | 1993 | 1993 | 417 | maxent | 0 | 0 | 0.00161 | 0.085 |
| random_K4 | 1993 | 1993 | 417 | oracle_by_mean | 1897 | 1897 | 0 | 0 |
| random_K5 | 1998 | 1998 | 408 | binomial | 0 | 0 | 0.0117 | 0.137 |
| random_K5 | 1998 | 1998 | 408 | maxent | 0 | 0 | 0.0078 | 0.0831 |
| random_K5 | 1998 | 1998 | 408 | oracle_by_mean | 1942 | 1942 | 0 | 0 |
| binomial_family_K3_positive_control | 991 | 991 | 207 | binomial | 991 | 991 | 0 | 0 |
| binomial_family_K3_positive_control | 991 | 991 | 207 | maxent | 0 | 0 | 9.11e-06 | 0.0185 |
| binomial_family_K3_positive_control | 991 | 991 | 207 | oracle_by_mean | 991 | 991 | 0 | 0 |
| binomial_family_K5_positive_control | 999 | 999 | 199 | binomial | 999 | 999 | 0 | 0 |
| binomial_family_K5_positive_control | 999 | 999 | 199 | maxent | 0 | 0 | 3.16e-05 | 0.0438 |
| binomial_family_K5_positive_control | 999 | 999 | 199 | oracle_by_mean | 999 | 999 | 0 | 0 |
| mean_ties_K3_adversarial | 821 | 821 | 431 | binomial | 0 | 0 | 0.00294 | 0.0773 |
| mean_ties_K3_adversarial | 821 | 821 | 431 | maxent | 0 | 0 | 0.00136 | 0.0343 |
| mean_ties_K3_adversarial | 821 | 821 | 431 | oracle_by_mean | 0 | 0 | 0.000494 | 0.00286 |

| law family | Spearman+LS matches | of which m has at most 2 values | fixed-decoder matches (binomial, maxent) | of which every item law is in the decoder family |
|---|---|---|---|---|
| random_K2_control | 486 | 486 | 1965, 1965 | 1965, 1965 |
| random_K3 | 407 | 407 | 5, 7 | 5, 7 |
| random_K4 | 417 | 417 | 0, 0 | 0, 0 |
| random_K5 | 408 | 408 | 0, 0 | 0, 0 |
| binomial_family_K3_positive_control | 207 | 207 | 991, 0 | 991, 0 |
| binomial_family_K5_positive_control | 199 | 199 | 999, 0 | 999, 0 |
| mean_ties_K3_adversarial | 431 | 431 | 0, 0 | 0, 0 |
