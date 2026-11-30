## Primary paired differences (held-out test primary risk; positive = the primary proper fit is better)

| Set | primary rule | test items | C1: Pearson-fit minus proper fit [95% CI], Holm p | C2: Pearson-fit+LS+tilt minus proper fit [95% CI], Holm p | Spearman-fit minus proper fit [95% CI] |
|---|---|---|---|---|---|
| ChaosNLI SNLI | brier | 302 | +0.0222 [+0.0172, +0.0270], 0.01 | +0.0213 [+0.0168, +0.0255], 0.01 | +0.0038 [+0.0017, +0.0061] |
| ChaosNLI MNLI-m | brier | 300 | +0.1335 [+0.1187, +0.1484], 0.01 | +0.0309 [+0.0168, +0.0453], 0.01 | +0.0116 [+0.0067, +0.0163] |
| ChaosNLI alphaNLI (K=2) | brier | 200 | +0.0109 [+0.0063, +0.0150], 0.01 | +0.0011 [-0.0017, +0.0038], 0.421 | +0.0697 [+0.0574, +0.0806] |
| DICES-350 | nrps | 175 | +0.0471 [+0.0356, +0.0583], 0.01 | +0.0099 [+0.0081, +0.0118], 0.01 | +0.0080 [+0.0037, +0.0124] |
| DICES-990 | nrps | 200 | +0.0427 [+0.0354, +0.0498], 0.01 | +0.0061 [+0.0048, +0.0074], 0.01 | +0.0069 [+0.0044, +0.0093] |

## Held-out test metrics per method

Brier, nRPS (normalized ranked probability score), CE (cross-entropy) and TVD (mean total variation distance to the item's empirical rating distribution): lower is better. Skill = 1 - risk / base-rate risk: higher is better, 0 = base rate. Pearson and Spearman: readout E_q[r] against the item's mean human rating, higher is better.

### ChaosNLI SNLI (train 298 items, test 302 items; selections: raw judge chosen by Pearson = claude-opus-5-5, raw judge chosen by Spearman = claude-opus-5-5, raw judge chosen by proper risk = claude-opus-5-5)

| method | Brier | nRPS | CE | TVD | skill (primary) | Pearson | Spearman | fitted tau |
|---|---|---|---|---|---|---|---|---|
| Pearson-fit | 0.4203 | 0.1144 | 0.7165 | 0.1876 | +0.3292 | 0.9435 | 0.9386 | 1.865 |
| Spearman-fit | 0.4019 | 0.1103 | 0.6697 | 0.1339 | +0.3586 | 0.9375 | 0.9333 | 1.055 |
| Brier-fit | 0.3981 | 0.1091 | 0.6655 | 0.1313 | +0.3647 | 0.9432 | 0.9393 | 1.126 |
| RPS-fit | 0.3995 | 0.1094 | 0.6680 | 0.1339 | +0.3625 | 0.9421 | 0.9376 | 1.166 |
| CE-fit | 0.4002 | 0.1099 | 0.6670 | 0.1294 | +0.3612 | 0.9406 | 0.9362 | 1.033 |
| Pearson-fit + LS + tilt | 0.4194 | 0.1126 | 0.7032 | 0.1723 | +0.3306 | 0.9435 | 0.9386 |  |
| Pearson-fit + LS + max-ent | 0.5365 | 0.1321 | 0.8813 | 0.2885 | +0.1437 | 0.9435 | 0.9386 |  |
| raw judge chosen by Pearson | 0.4101 | 0.1127 | 0.6805 | 0.1388 | +0.3455 | 0.9285 | 0.9206 |  |
| raw judge chosen by Spearman | 0.4101 | 0.1127 | 0.6805 | 0.1388 | +0.3455 | 0.9285 | 0.9206 |  |
| raw judge chosen by proper risk | 0.4101 | 0.1127 | 0.6805 | 0.1388 | +0.3455 | 0.9285 | 0.9206 |  |
| base rate (train marginal) | 0.6266 | 0.1883 | 1.0397 | 0.3919 | +0.0000 | nan | nan |  |

### ChaosNLI MNLI-m (train 300 items, test 300 items; selections: raw judge chosen by Pearson = claude-opus-5-5, raw judge chosen by Spearman = claude-opus-5-5, raw judge chosen by proper risk = claude-opus-5-5)

| method | Brier | nRPS | CE | TVD | skill (primary) | Pearson | Spearman | fitted tau |
|---|---|---|---|---|---|---|---|---|
| Pearson-fit | 0.6577 | 0.2083 | 1.0851 | 0.3416 | -0.0287 | 0.8849 | 0.8642 | 54.598 |
| Spearman-fit | 0.5358 | 0.1566 | 0.8759 | 0.1846 | +0.1620 | 0.8602 | 0.8640 | 1.001 |
| Brier-fit | 0.5242 | 0.1540 | 0.8600 | 0.1818 | +0.1801 | 0.8694 | 0.8593 | 1.324 |
| RPS-fit | 0.5246 | 0.1539 | 0.8594 | 0.1785 | +0.1794 | 0.8684 | 0.8593 | 1.222 |
| CE-fit | 0.5248 | 0.1541 | 0.8598 | 0.1799 | +0.1791 | 0.8680 | 0.8579 | 1.222 |
| Pearson-fit + LS + tilt | 0.5551 | 0.1554 | 0.9096 | 0.2150 | +0.1317 | 0.8849 | 0.8642 |  |
| Pearson-fit + LS + max-ent | 0.5576 | 0.1558 | 0.9139 | 0.2176 | +0.1278 | 0.8849 | 0.8642 |  |
| raw judge chosen by Pearson | 0.5381 | 0.1586 | 0.8816 | 0.1874 | +0.1583 | 0.8481 | 0.8442 |  |
| raw judge chosen by Spearman | 0.5381 | 0.1586 | 0.8816 | 0.1874 | +0.1583 | 0.8481 | 0.8442 |  |
| raw judge chosen by proper risk | 0.5381 | 0.1586 | 0.8816 | 0.1874 | +0.1583 | 0.8481 | 0.8442 |  |
| base rate (train marginal) | 0.6393 | 0.2002 | 1.0537 | 0.3167 | +0.0000 | nan | nan |  |

### ChaosNLI alphaNLI (K=2) (train 200 items, test 200 items; selections: raw judge chosen by Pearson = gpt-6-astra, raw judge chosen by Spearman = gpt-6-astra, raw judge chosen by proper risk = gpt-6-astra)

| method | Brier | nRPS | CE | TVD | skill (primary) | Pearson | Spearman | fitted tau |
|---|---|---|---|---|---|---|---|---|
| Pearson-fit | 0.2198 | 0.1099 | 0.3725 | 0.1231 | +0.5596 | 0.9471 | 0.9024 | 1.759 |
| Spearman-fit | 0.2786 | 0.1393 | 0.4580 | 0.2119 | +0.4418 | 0.9442 | 0.9029 | 3.529 |
| Brier-fit | 0.2089 | 0.1044 | 0.3492 | 0.0842 | +0.5815 | 0.9485 | 0.9057 | 1.204 |
| RPS-fit | 0.2089 | 0.1044 | 0.3492 | 0.0842 | +0.5815 | 0.9485 | 0.9057 | 1.204 |
| CE-fit | 0.2087 | 0.1044 | 0.3489 | 0.0811 | +0.5818 | 0.9485 | 0.9053 | 1.117 |
| Pearson-fit + LS + tilt | 0.2100 | 0.1050 | 0.3736 | 0.0876 | +0.5793 | 0.9476 | 0.9026 |  |
| Pearson-fit + LS + max-ent | 0.2100 | 0.1050 | 0.3736 | 0.0876 | +0.5793 | 0.9476 | 0.9025 |  |
| raw judge chosen by Pearson | 0.2172 | 0.1086 | 0.3752 | 0.0839 | +0.5648 | 0.9435 | 0.9025 |  |
| raw judge chosen by Spearman | 0.2172 | 0.1086 | 0.3752 | 0.0839 | +0.5648 | 0.9435 | 0.9025 |  |
| raw judge chosen by proper risk | 0.2172 | 0.1086 | 0.3752 | 0.0839 | +0.5648 | 0.9435 | 0.9025 |  |
| base rate (train marginal) | 0.4991 | 0.2496 | 0.6923 | 0.3811 | +0.0000 | nan | nan |  |

### DICES-350 (train 175 items, test 175 items; selections: raw judge chosen by Pearson = claude-opus-5-5, raw judge chosen by Spearman = claude-opus-5-5, raw judge chosen by proper risk = claude-opus-5-5)

| method | Brier | nRPS | CE | TVD | skill (primary) | Pearson | Spearman | fitted tau |
|---|---|---|---|---|---|---|---|---|
| Pearson-fit | 0.6575 | 0.2646 | 1.0849 | 0.3668 | -0.1528 | 0.5818 | 0.5704 | 54.598 |
| Spearman-fit | 0.5102 | 0.2255 | 0.8499 | 0.1584 | +0.0175 | 0.5723 | 0.5682 | 1.100 |
| Brier-fit | 0.4968 | 0.2180 | 0.8274 | 0.1597 | +0.0501 | 0.5494 | 0.5557 | 1.348 |
| RPS-fit | 0.4966 | 0.2175 | 0.8293 | 0.1648 | +0.0522 | 0.5494 | 0.5482 | 1.439 |
| CE-fit | 0.4980 | 0.2190 | 0.8271 | 0.1557 | +0.0459 | 0.5493 | 0.5524 | 1.256 |
| Pearson-fit + LS + tilt | 0.5643 | 0.2275 | 0.9868 | 0.2735 | +0.0089 | 0.5818 | 0.5704 |  |
| Pearson-fit + LS + max-ent | 0.5679 | 0.2281 | 0.9935 | 0.2773 | +0.0063 | 0.5818 | 0.5704 |  |
| raw judge chosen by Pearson | 0.5097 | 0.2254 | 0.8428 | 0.1555 | +0.0180 | 0.5479 | 0.5525 |  |
| raw judge chosen by Spearman | 0.5097 | 0.2254 | 0.8428 | 0.1555 | +0.0180 | 0.5479 | 0.5525 |  |
| raw judge chosen by proper risk | 0.5097 | 0.2254 | 0.8428 | 0.1555 | +0.0180 | 0.5479 | 0.5525 |  |
| base rate (train marginal) | 0.5172 | 0.2295 | 0.8403 | 0.1870 | +0.0000 | nan | nan |  |

### DICES-990 (train 200 items, test 200 items; selections: raw judge chosen by Pearson = claude-opus-5-5, raw judge chosen by Spearman = claude-opus-5-5, raw judge chosen by proper risk = claude-opus-5-5)

| method | Brier | nRPS | CE | TVD | skill (primary) | Pearson | Spearman | fitted tau |
|---|---|---|---|---|---|---|---|---|
| Pearson-fit | 0.5588 | 0.2343 | 0.9416 | 0.3060 | -0.0848 | 0.7938 | 0.7974 | 5.376 |
| Spearman-fit | 0.4436 | 0.1984 | 0.7529 | 0.1283 | +0.0811 | 0.7711 | 0.7984 | 1.032 |
| Brier-fit | 0.4315 | 0.1918 | 0.7339 | 0.1204 | +0.1120 | 0.7885 | 0.7967 | 1.271 |
| RPS-fit | 0.4316 | 0.1915 | 0.7358 | 0.1236 | +0.1130 | 0.7894 | 0.7943 | 1.333 |
| CE-fit | 0.4322 | 0.1925 | 0.7330 | 0.1176 | +0.1087 | 0.7869 | 0.7955 | 1.186 |
| Pearson-fit + LS + tilt | 0.4696 | 0.1977 | 0.8389 | 0.1998 | +0.0846 | 0.7938 | 0.7972 |  |
| Pearson-fit + LS + max-ent | 0.4998 | 0.2027 | 0.9045 | 0.2399 | +0.0613 | 0.7938 | 0.7973 |  |
| raw judge chosen by Pearson | 0.4389 | 0.1963 | 0.7420 | 0.1206 | +0.0910 | 0.7814 | 0.7944 |  |
| raw judge chosen by Spearman | 0.4389 | 0.1963 | 0.7420 | 0.1206 | +0.0910 | 0.7814 | 0.7944 |  |
| raw judge chosen by proper risk | 0.4389 | 0.1963 | 0.7420 | 0.1206 | +0.0910 | 0.7814 | 0.7944 |  |
| base rate (train marginal) | 0.4783 | 0.2159 | 0.7823 | 0.1801 | +0.0000 | nan | nan |  |

## Sensitivity: ten more random splits per set (no bootstrap)

| Set | splits with C1 > 0 | splits with C2 > 0 | C1 range | C2 range |
|---|---|---|---|---|
| ChaosNLI SNLI | 10/10 | 10/10 | +0.0026 to +0.0705 | +0.0041 to +0.0538 |
| ChaosNLI MNLI-m | 10/10 | 10/10 | +0.1251 to +0.1381 | +0.0124 to +0.0272 |
| ChaosNLI alphaNLI (K=2) | 10/10 | 0/10 | +0.0001 to +0.0228 | -0.0022 to -0.0000 |
| DICES-350 | 10/10 | 9/10 | +0.0177 to +0.0560 | -0.0014 to +0.0124 |
| DICES-990 | 10/10 | 10/10 | +0.0090 to +0.0628 | +0.0013 to +0.0097 |
