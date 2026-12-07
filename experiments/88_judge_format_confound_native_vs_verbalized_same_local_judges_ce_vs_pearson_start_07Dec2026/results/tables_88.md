
### Mean held-out RPS (lower is better), mean over the 19 used (set, judge) cells

| format | N | CE-fit | raw Pearson-fit | Pearson-then-calibrate | RPS-fit | pooled histogram | uniform |
|---|---|---|---|---|---|---|---|
| native | 8 | 0.2492 | 0.3180 | 0.2386 | 0.2552 | 0.2333 | 0.2372 |
| native | 16 | 0.2413 | 0.3153 | 0.2259 | 0.2448 | 0.2248 | 0.2372 |
| native | 32 | 0.2371 | 0.3118 | 0.2142 | 0.2381 | 0.2195 | 0.2372 |
| native | 64 | 0.2351 | 0.3059 | 0.2057 | 0.2350 | 0.2165 | 0.2372 |
| verbalized | 8 | 0.3183 | 0.3681 | 0.2433 | 0.3152 | 0.2333 | 0.2372 |
| verbalized | 16 | 0.3123 | 0.3665 | 0.2332 | 0.3063 | 0.2248 | 0.2372 |
| verbalized | 32 | 0.3084 | 0.3616 | 0.2247 | 0.3003 | 0.2195 | 0.2372 |
| verbalized | 64 | 0.3061 | 0.3567 | 0.2185 | 0.2969 | 0.2165 | 0.2372 |

### Mean held-out CE (lower is better), mean over the 19 used (set, judge) cells

| format | N | CE-fit | raw Pearson-fit | Pearson-then-calibrate | RPS-fit | pooled histogram | uniform |
|---|---|---|---|---|---|---|---|
| native | 8 | 1.2273 | 2.5301 | 0.9979 | 1.3778 | 0.9631 | 1.0133 |
| native | 16 | 1.1515 | 2.4222 | 0.9455 | 1.2380 | 0.9255 | 1.0133 |
| native | 32 | 1.1220 | 2.3080 | 0.8940 | 1.1628 | 0.9023 | 1.0133 |
| native | 64 | 1.1095 | 2.1753 | 0.8579 | 1.1296 | 0.8894 | 1.0133 |
| verbalized | 8 | 1.8240 | 3.7783 | 1.0045 | 2.5569 | 0.9631 | 1.0133 |
| verbalized | 16 | 1.7383 | 3.7310 | 0.9633 | 2.4241 | 0.9255 | 1.0133 |
| verbalized | 32 | 1.7053 | 3.6225 | 0.9262 | 2.2714 | 0.9023 | 1.0133 |
| verbalized | 64 | 1.6901 | 3.5325 | 0.9000 | 2.0636 | 0.8894 | 1.0133 |

### Mean held-out TVD (lower is better), mean over the 19 used (set, judge) cells

| format | N | CE-fit | raw Pearson-fit | Pearson-then-calibrate | RPS-fit | pooled histogram | uniform |
|---|---|---|---|---|---|---|---|
| native | 8 | 0.3392 | 0.4433 | 0.3350 | 0.3514 | 0.3229 | 0.3864 |
| native | 16 | 0.3289 | 0.4394 | 0.3076 | 0.3364 | 0.3092 | 0.3864 |
| native | 32 | 0.3232 | 0.4339 | 0.2845 | 0.3262 | 0.2999 | 0.3864 |
| native | 64 | 0.3208 | 0.4256 | 0.2676 | 0.3213 | 0.2945 | 0.3864 |
| verbalized | 8 | 0.4252 | 0.4920 | 0.3380 | 0.4273 | 0.3229 | 0.3864 |
| verbalized | 16 | 0.4191 | 0.4904 | 0.3201 | 0.4169 | 0.3092 | 0.3864 |
| verbalized | 32 | 0.4154 | 0.4849 | 0.3058 | 0.4107 | 0.2999 | 0.3864 |
| verbalized | 64 | 0.4134 | 0.4787 | 0.2955 | 0.4073 | 0.2945 | 0.3864 |

### Verdicts, RPS, CE-fit vs comparator, per format (ce_better / indeterminate / comparator_better; cells = set x judge)

| comparator | format | N | CE better | indeterminate | comparator better | cells |
|---|---|---|---|---|---|---|
| pearson | native | 8 | 19 | 0 | 0 | 19 |
| pearson | native | 16 | 19 | 0 | 0 | 19 |
| pearson | native | 32 | 19 | 0 | 0 | 19 |
| pearson | native | 64 | 19 | 0 | 0 | 19 |
| pearson | verbalized | 8 | 16 | 2 | 1 | 19 |
| pearson | verbalized | 16 | 17 | 1 | 1 | 19 |
| pearson | verbalized | 32 | 14 | 4 | 1 | 19 |
| pearson | verbalized | 64 | 14 | 4 | 1 | 19 |
| pcal | native | 8 | 4 | 8 | 7 | 19 |
| pcal | native | 16 | 5 | 8 | 6 | 19 |
| pcal | native | 32 | 2 | 9 | 8 | 19 |
| pcal | native | 64 | 1 | 5 | 13 | 19 |
| pcal | verbalized | 8 | 0 | 4 | 15 | 19 |
| pcal | verbalized | 16 | 0 | 3 | 16 | 19 |
| pcal | verbalized | 32 | 1 | 3 | 15 | 19 |
| pcal | verbalized | 64 | 0 | 4 | 15 | 19 |

### Format interaction on RPS (gap native minus gap verbalized; native_larger = CE advantage larger with native probabilities)

| comparator | N | native larger | indeterminate | verbalized larger | cells |
|---|---|---|---|---|---|
| pearson | 8 | 11 | 5 | 3 | 19 |
| pearson | 16 | 11 | 5 | 3 | 19 |
| pearson | 32 | 10 | 5 | 4 | 19 |
| pearson | 64 | 10 | 4 | 5 | 19 |
| pcal | 8 | 14 | 5 | 0 | 19 |
| pcal | 16 | 14 | 5 | 0 | 19 |
| pcal | 32 | 12 | 7 | 0 | 19 |
| pcal | 64 | 11 | 7 | 1 | 19 |

### Unfitted judge forecast, mean over cells

| format | RPS | CE | TVD | top1 |
|---|---|---|---|---|
| native | 0.3225 | 2.2794 | 0.4623 | 0.4576 |
| verbalized | 0.3477 | 3.2718 | 0.4728 | 0.3677 |
