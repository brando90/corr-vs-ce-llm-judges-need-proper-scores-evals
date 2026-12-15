### Data

| Quantity | Old frozen (262 ratings, 106 items: native_main + warm-up/setN) | Old reproduced here from the 11-24 clone (same 262) | Bridge: native_main only, 11-26 sync (250 ratings, 100 items) | New: native_main, 12-14-2026 snapshot (318 ratings, 100 items) |
| --- | --- | --- | --- | --- |
| n_items | 106 | 106 | 100 | 100 |
| n_ratings | 262 | 262 | 250 | 318 |
| n_raters | 7 | 7 | 6 | 7 |
| ratings_per_item_median | 2.0 | 2.0 | 2.0 | 3.0 |
| ratings_per_item_max | 4 | 4 | 4 | 5 |
| items_with_at_least_3 | 48 | 48 | 48 | 76 |
| items_with_at_least_4 | 2 | 2 | 2 | 34 |
| train / val / test items | 62 / 20 / 24 | 62 / 20 / 24 | 60 / 20 / 20 | 60 / 20 / 20 |

### Held-out proper scores of the CE head (test items, item-cluster 95% interval, B=1000)

| Quantity | Old frozen (262 ratings, 106 items: native_main + warm-up/setN) | Old reproduced here from the 11-24 clone (same 262) | Bridge: native_main only, 11-26 sync (250 ratings, 100 items) | New: native_main, 12-14-2026 snapshot (318 ratings, 100 items) |
| --- | --- | --- | --- | --- |
| RPS | 0.4068 [0.2404, 0.5939] | 0.4068 [0.2404, 0.5939] | 0.3168 [0.1063, 0.5545] | 0.3395 [0.1405, 0.5894] |
| CE | 1.1245 [0.7249, 1.5686] | 1.1245 [0.7249, 1.5686] | 0.8841 [0.3979, 1.4276] | 0.9197 [0.4922, 1.4299] |
| TVD (plug-in) | 0.4524 [0.3565, 0.5520] | 0.4524 [0.3565, 0.5520] | 0.3557 [0.2393, 0.4784] | 0.3192 [0.2045, 0.4546] |
| Brier | 0.5634 [0.3515, 0.7862] | 0.5634 [0.3515, 0.7862] | 0.4144 [0.1694, 0.6869] | 0.4494 [0.2331, 0.7015] |
| sqrt(RPS) | 0.6378 [0.4903, 0.7706] | 0.6378 [0.4903, 0.7706] | 0.5628 [0.3260, 0.7446] | 0.5827 [0.3749, 0.7677] |
| Pearson, E[grade] vs item mean (secondary) | -0.4714 [-0.7508, -0.0402] | -0.4714 [-0.7508, -0.0402] | -0.4181 [-0.6194, -0.2397] | -0.4046 [-0.6391, -0.1394] |
| Spearman, E[grade] vs item mean (secondary) | -0.3695 | -0.3695 | -0.5011 | -0.3431 |
| uniform CE log(6) | 1.7918 | 1.7918 | 1.7918 | 1.7918 |

### Invariance attacks on the CE head (max |change| of canonical correlations; held-out CE after the map)

| Quantity | Old frozen (262 ratings, 106 items: native_main + warm-up/setN) | Old reproduced here from the 11-24 clone (same 262) | Bridge: native_main only, 11-26 sync (250 ratings, 100 items) | New: native_main, 12-14-2026 snapshot (318 ratings, 100 items) |
| --- | --- | --- | --- | --- |
| reversal | max dCCA 6.6e-15; CE 4.3581 | max dCCA 1.4e-15; CE 4.3581 | max dCCA 5.0e-10; CE 14.7383 | max dCCA 2.0e-15; CE 5.3806 |
| roll_permutation | max dCCA 6.6e-15; CE 2.3467 | max dCCA 6.7e-16; CE 2.3467 | max dCCA 5.5e-10; CE 2.5574 | max dCCA 1.6e-15; CE 2.6517 |
| sign_flip_raw | max dCCA 0.0e+00; CE inf | max dCCA 0.0e+00; CE inf | max dCCA 0.0e+00; CE inf | max dCCA 0.0e+00; CE inf |
| orthogonal_mix | max dCCA 4.2e-14; CE inf | max dCCA 9.2e-14; CE inf | max dCCA 5.3e-09; CE inf | max dCCA 1.3e-13; CE inf |

### Collapse of within-item spread (point mass minus add-one forecast; interval is item bootstrap)

| Quantity | Old frozen (262 ratings, 106 items: native_main + warm-up/setN) | Old reproduced here from the 11-24 clone (same 262) | Bridge: native_main only, 11-26 sync (250 ratings, 100 items) | New: native_main, 12-14-2026 snapshot (318 ratings, 100 items) |
| --- | --- | --- | --- | --- |
| leave-one-rater-out, held-out test | n=13; RPS -0.6364 [-0.8091, -0.4158]; CE 1.0329 [-1.0744, 4.1148]; Brier -0.2208 [-0.5192, 0.1995]; Pearson 0.1283 [0.0718, 0.3564] | n=13; RPS -0.6364 [-0.8091, -0.4158]; CE 1.0329 [-1.0744, 4.1148]; Brier -0.2208 [-0.5192, 0.1995]; Pearson 0.1283 [0.0718, 0.3564] | n=12; RPS -0.6438 [-0.8443, -0.4079]; CE 1.1768 [-1.0342, 4.3762]; Brier -0.2053 [-0.4970, 0.2114]; Pearson 0.1313 [-0.0617, 0.3258] | n=18; RPS -0.4108 [-0.5747, -0.2232]; CE 1.9700 [-0.2165, 4.8282]; Brier -0.0768 [-0.3445, 0.2444]; Pearson 0.0731 [-0.1001, 0.1588] |
| leave-one-rater-out, all items | n=48; RPS -0.5107 [-0.6378, -0.3622]; CE 3.0820 [1.4431, 4.7946]; Brier 0.0340 [-0.1711, 0.2632]; Pearson 0.0251 [0.0133, 0.0601] | n=48; RPS -0.5107 [-0.6378, -0.3622]; CE 3.0820 [1.4431, 4.7946]; Brier 0.0340 [-0.1711, 0.2632]; Pearson 0.0251 [0.0133, 0.0601] | n=48; RPS -0.4954 [-0.6220, -0.3437]; CE 3.0676 [1.4200, 4.8948]; Brier 0.0275 [-0.1783, 0.2487]; Pearson 0.0428 [0.0150, 0.1378] | n=76; RPS -0.4521 [-0.5552, -0.3418]; CE 2.6636 [1.2922, 4.0195]; Brier -0.0010 [-0.1666, 0.1747]; Pearson 0.0665 [0.0369, 0.1345] |
| half-split, held-out test | unavailable (n=1) | unavailable (n=1) | unavailable (n=1) | n=12; RPS -0.5517 [-0.7244, -0.3654]; CE 3.0324 [0.4439, 6.2676]; Brier 0.0391 [-0.2969, 0.4040]; Pearson 0.1690 [-0.1020, 0.5348] |
| half-split, all items | unavailable (n=2) | unavailable (n=2) | unavailable (n=2) | n=34; RPS -0.4629 [-0.6077, -0.3290]; CE 3.7756 [1.9948, 5.6482]; Brier 0.1305 [-0.1067, 0.3851]; Pearson 0.0833 [0.0243, 0.2621] |

### Moment check on held-out items (one-pair Pearson of two ratings; half-mean Pearson)

| Quantity | Old frozen (262 ratings, 106 items: native_main + warm-up/setN) | Old reproduced here from the 11-24 clone (same 262) | Bridge: native_main only, 11-26 sync (250 ratings, 100 items) | New: native_main, 12-14-2026 snapshot (318 ratings, 100 items) |
| --- | --- | --- | --- | --- |
| Pearson, one rating pair | 0.7772 | 0.7772 | 0.7949 | 0.8494 |
| linear R^2 | 0.6041 | 0.6041 | 0.6319 | 0.7214 |
| items with a half-mean pair | 1.0000 | 1.0000 | 1.0000 | 12.0000 |
| Pearson of half means | nan | nan | nan | 0.3656 |
