
### Mean held-out RPS (lower is better), mean over the judges of each set, by method and N

| set | N | CE-fit | raw Pearson-fit | Pearson-then-calibrate | RPS-fit | pooled histogram | uniform |
|---|---|---|---|---|---|---|---|
| mhs_hate | 16 | 0.1837 | 0.2230 | 0.1943 | 0.1871 | 0.2443 | 0.2661 |
| mhs_hate | 64 | 0.1779 | 0.2188 | 0.1741 | 0.1769 | 0.2356 | 0.2661 |
| wiki_toxicity | 16 | 0.0922 | 0.1363 | 0.0995 | 0.0916 | 0.1009 | 0.1296 |
| wiki_toxicity | 64 | 0.0889 | 0.1421 | 0.0894 | 0.0879 | 0.0970 | 0.1296 |
| wiki_toxicity | 256 | 0.0875 | 0.1462 | 0.0860 | 0.0868 | 0.0959 | 0.1296 |
| popquorn_offensiveness | 16 | 0.1288 | 0.1561 | 0.1534 | 0.1295 | 0.1529 | 0.2419 |
| popquorn_offensiveness | 64 | 0.1238 | 0.1424 | 0.1318 | 0.1239 | 0.1463 | 0.2419 |
| popquorn_offensiveness | 256 | 0.1219 | 0.1318 | 0.1258 | 0.1217 | 0.1447 | 0.2419 |
| md_agreement | 16 | 0.1960 | 0.2473 | 0.2142 | 0.2017 | 0.2418 | 0.2500 |
| md_agreement | 64 | 0.1822 | 0.2205 | 0.1915 | 0.1841 | 0.2326 | 0.2500 |
| md_agreement | 256 | 0.1795 | 0.1900 | 0.1835 | 0.1797 | 0.2301 | 0.2500 |

### Mean held-out CE (lower is better), mean over the judges of each set, by method and N

| set | N | CE-fit | raw Pearson-fit | Pearson-then-calibrate | RPS-fit | pooled histogram | uniform |
|---|---|---|---|---|---|---|---|
| mhs_hate | 16 | 0.7953 | 1.0824 | 0.8104 | 0.8445 | 0.9115 | 1.0986 |
| mhs_hate | 64 | 0.7432 | 1.0320 | 0.7318 | 0.7690 | 0.8772 | 1.0986 |
| wiki_toxicity | 16 | 1.0993 | 1.5685 | 1.2618 | 1.0960 | 1.1935 | 1.6094 |
| wiki_toxicity | 64 | 1.0651 | 1.6025 | 1.0732 | 1.0641 | 1.1298 | 1.6094 |
| wiki_toxicity | 256 | 1.0553 | 1.6289 | 1.0079 | 1.0574 | 1.1111 | 1.6094 |
| popquorn_offensiveness | 16 | 1.1677 | 1.4565 | 1.2910 | 1.1900 | 1.2853 | 1.6094 |
| popquorn_offensiveness | 64 | 1.1122 | 1.3005 | 1.1785 | 1.1260 | 1.2251 | 1.6094 |
| popquorn_offensiveness | 256 | 1.0964 | 1.2159 | 1.1172 | 1.1045 | 1.2029 | 1.6094 |
| md_agreement | 16 | 0.6054 | 0.7965 | 0.6260 | 0.6391 | 0.6805 | 0.6931 |
| md_agreement | 64 | 0.5450 | 0.6797 | 0.5680 | 0.5561 | 0.6586 | 0.6931 |
| md_agreement | 256 | 0.5341 | 0.5677 | 0.5456 | 0.5351 | 0.6528 | 0.6931 |

### Mean held-out TVD (lower is better), mean over the judges of each set, by method and N

| set | N | CE-fit | raw Pearson-fit | Pearson-then-calibrate | RPS-fit | pooled histogram | uniform |
|---|---|---|---|---|---|---|---|
| mhs_hate | 16 | 0.2536 | 0.3133 | 0.3117 | 0.2598 | 0.3837 | 0.4920 |
| mhs_hate | 64 | 0.2491 | 0.3361 | 0.2610 | 0.2495 | 0.3749 | 0.4920 |
| wiki_toxicity | 16 | 0.2939 | 0.4396 | 0.3734 | 0.2974 | 0.3403 | 0.5536 |
| wiki_toxicity | 64 | 0.2844 | 0.4515 | 0.2911 | 0.2886 | 0.3080 | 0.5536 |
| wiki_toxicity | 256 | 0.2814 | 0.4633 | 0.2559 | 0.2871 | 0.2984 | 0.5536 |
| popquorn_offensiveness | 16 | 0.2510 | 0.3186 | 0.3523 | 0.2526 | 0.3390 | 0.4992 |
| popquorn_offensiveness | 64 | 0.2357 | 0.2850 | 0.2784 | 0.2357 | 0.3126 | 0.4992 |
| popquorn_offensiveness | 256 | 0.2292 | 0.2604 | 0.2453 | 0.2289 | 0.3045 | 0.4992 |
| md_agreement | 16 | 0.2111 | 0.2711 | 0.2490 | 0.2168 | 0.2976 | 0.3223 |
| md_agreement | 64 | 0.1961 | 0.2423 | 0.2145 | 0.1984 | 0.2891 | 0.3223 |
| md_agreement | 256 | 0.1930 | 0.2105 | 0.2029 | 0.1943 | 0.2867 | 0.3223 |

### Verdict counts (RPS, simultaneous 97.5% one-sided, cells = set x judge): CE-fit vs comparator

| comparator | N | CE better | indeterminate | comparator better | cells |
|---|---|---|---|---|---|
| pearson | 8 | 20 | 0 | 0 | 20 |
| pearson | 16 | 20 | 0 | 0 | 20 |
| pearson | 32 | 20 | 0 | 0 | 20 |
| pearson | 64 | 20 | 0 | 0 | 20 |
| pearson | 128 | 20 | 0 | 0 | 20 |
| pearson | 256 | 15 | 0 | 0 | 15 |
| pearson | 512 | 14 | 1 | 0 | 15 |
| pcal | 8 | 19 | 1 | 0 | 20 |
| pcal | 16 | 19 | 1 | 0 | 20 |
| pcal | 32 | 14 | 6 | 0 | 20 |
| pcal | 64 | 10 | 6 | 4 | 20 |
| pcal | 128 | 9 | 6 | 5 | 20 |
| pcal | 256 | 6 | 8 | 1 | 15 |
| pcal | 512 | 6 | 8 | 1 | 15 |
| hist | 8 | 19 | 1 | 0 | 20 |
| hist | 16 | 19 | 1 | 0 | 20 |
| hist | 32 | 19 | 1 | 0 | 20 |
| hist | 64 | 19 | 1 | 0 | 20 |
| hist | 128 | 19 | 1 | 0 | 20 |
| hist | 256 | 14 | 1 | 0 | 15 |
| hist | 512 | 14 | 1 | 0 | 15 |
| uniform | 8 | 20 | 0 | 0 | 20 |
| uniform | 16 | 20 | 0 | 0 | 20 |
| uniform | 32 | 20 | 0 | 0 | 20 |
| uniform | 64 | 20 | 0 | 0 | 20 |
| uniform | 128 | 20 | 0 | 0 | 20 |
| uniform | 256 | 15 | 0 | 0 | 15 |
| uniform | 512 | 15 | 0 | 0 | 15 |
| rps | 8 | 15 | 3 | 2 | 20 |
| rps | 16 | 15 | 2 | 3 | 20 |
| rps | 32 | 12 | 4 | 4 | 20 |
| rps | 64 | 7 | 8 | 5 | 20 |
| rps | 128 | 6 | 7 | 7 | 20 |
| rps | 256 | 3 | 7 | 5 | 15 |
| rps | 512 | 2 | 8 | 5 | 15 |

### Same, CE and TVD, CE-fit vs Pearson-then-calibrate (cells where CE-fit is better / comparator better)

| metric | N | CE better | comparator better | cells |
|---|---|---|---|---|
| ce | 8 | 11 | 1 | 20 |
| ce | 16 | 13 | 0 | 20 |
| ce | 32 | 14 | 0 | 20 |
| ce | 64 | 12 | 2 | 20 |
| ce | 128 | 9 | 6 | 20 |
| ce | 256 | 6 | 3 | 15 |
| ce | 512 | 4 | 3 | 15 |
| tvd | 8 | 20 | 0 | 20 |
| tvd | 16 | 20 | 0 | 20 |
| tvd | 32 | 19 | 0 | 20 |
| tvd | 64 | 15 | 1 | 20 |
| tvd | 128 | 10 | 2 | 20 |
| tvd | 256 | 8 | 3 | 15 |
| tvd | 512 | 3 | 4 | 15 |

### Secondary: mean Spearman / Pearson of the method's expected score vs the human mean (mean over all cells)

| N | CE-fit (S/P) | raw Pearson-fit (S/P) | Pearson-then-calibrate (S/P) |
|---|---|---|---|
| 8 | 0.710 / 0.737 | 0.710 / 0.716 | 0.428 / 0.435 |
| 16 | 0.710 / 0.743 | 0.711 / 0.723 | 0.521 / 0.538 |
| 32 | 0.710 / 0.746 | 0.712 / 0.732 | 0.593 / 0.611 |
| 64 | 0.710 / 0.748 | 0.713 / 0.740 | 0.639 / 0.652 |
| 128 | 0.710 / 0.749 | 0.714 / 0.749 | 0.665 / 0.672 |
| 256 | 0.694 / 0.753 | 0.700 / 0.757 | 0.659 / 0.669 |
| 512 | 0.694 / 0.754 | 0.701 / 0.760 | 0.666 / 0.674 |
