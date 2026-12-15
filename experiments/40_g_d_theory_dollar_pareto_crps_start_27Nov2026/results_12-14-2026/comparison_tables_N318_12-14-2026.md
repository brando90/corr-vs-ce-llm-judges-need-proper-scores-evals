### Allocation at fixed rating budget B (test = 40 items of the frozen exp27_split)

| B | Block | Old frozen (N=250) | Old reproduced here | New (N=318) |
| --- | --- | --- | --- | --- |
| 32 | D-study (k, N) | k=2, N=16 | k=2, N=16 | k=2, N=16 |
| 32 | oracle (k, N), chosen on test CE | k=3, N=10 | k=3, N=10 | k=3, N=10 |
| 32 | validation-chosen (k, N) | k=3, N=10 | k=3, N=10 | k=3, N=10 |
| 32 | D-study test CE | 0.8637 [0.7264, 1.0515] | 0.8637 [0.7264, 1.0515] | 0.9013 [0.7943, 1.0657] |
| 32 | oracle test CE | 0.7076 [0.5229, 0.9597] | 0.7076 [0.5228, 0.9597] | 0.6025 [0.4000, 0.8615] |
| 32 | D-study sqrt(RPS) | 0.6095 [0.5332, 0.7170] | 0.6095 [0.5332, 0.7170] | 0.6254 [0.5622, 0.7210] |
| 32 | D-study minus oracle, CE (positive = D-study worse) | 0.1561 [0.0485, 0.2497] | 0.1561 [0.0485, 0.2498] | 0.2988 [0.1372, 0.4274] |
| 64 | D-study (k, N) | k=2, N=32 | k=2, N=32 | k=2, N=32 |
| 64 | oracle (k, N), chosen on test CE | k=3, N=18 | k=3, N=18 | k=3, N=21 |
| 64 | validation-chosen (k, N) | k=3, N=18 | k=3, N=18 | k=3, N=21 |
| 64 | D-study test CE | 0.7348 [0.5814, 0.9411] | 0.7348 [0.5814, 0.9411] | 0.8571 [0.7462, 1.0078] |
| 64 | oracle test CE | 0.6535 [0.4547, 0.9124] | 0.6535 [0.4547, 0.9124] | 0.6437 [0.4927, 0.8391] |
| 64 | D-study sqrt(RPS) | 0.5496 [0.4511, 0.6725] | 0.5496 [0.4511, 0.6725] | 0.6068 [0.5433, 0.7006] |
| 64 | D-study minus oracle, CE (positive = D-study worse) | 0.0813 [0.0128, 0.1406] | 0.0813 [0.0128, 0.1406] | 0.2135 [0.1272, 0.2884] |
| 128 | D-study (k, N) | not on the feasible grid | not on the feasible grid | k=2, N=40 |
| 128 | oracle (k, N), chosen on test CE | not on the feasible grid | not on the feasible grid | k=4, N=14 |
| 128 | validation-chosen (k, N) | not on the feasible grid | not on the feasible grid | k=3, N=31 |
| 128 | D-study test CE | not on the feasible grid | not on the feasible grid | 0.7426 [0.6116, 0.9179] |
| 128 | oracle test CE | not on the feasible grid | not on the feasible grid | 0.6949 [0.5501, 0.8768] |
| 128 | D-study sqrt(RPS) | not on the feasible grid | not on the feasible grid | 0.5532 [0.4705, 0.6626] |
| 128 | D-study minus oracle, CE (positive = D-study worse) | not on the feasible grid | not on the feasible grid | 0.0478 [0.0015, 0.0891] |

### G-study (crossed person design, Henderson III)

| Quantity | Old frozen | Old reproduced | New |
| --- | --- | --- | --- |
| gstudy_train: n_items | 40 | 40 | 40 |
| gstudy_train: n_raters | 6 | 6 | 7 |
| gstudy_train: n_cells | 98 | 98 | 129 |
| gstudy_train: sigma_c2 | 0.7758 | 0.7758 | 0.8678 |
| gstudy_train: sigma_r2 | 0.1030 | 0.1030 | 0.0815 |
| gstudy_train: sigma_res2 | 0.1413 | 0.1413 | 0.2337 |
| gstudy_train: recommended k (Phi>=0.80), Phi(k) | k=2, Phi=0.8640, E_rho2=0.9166 | k=2, Phi=0.8640, E_rho2=0.9166 | k=2, Phi=0.8463, E_rho2=0.8813 |
| gstudy_all: n_items | 100 | 100 | 100 |
| gstudy_all: n_raters | 6 | 6 | 7 |
| gstudy_all: n_cells | 250 | 250 | 318 |
| gstudy_all: sigma_c2 | 0.5754 | 0.5754 | 0.6172 |
| gstudy_all: sigma_r2 | 0.0437 | 0.0437 | 0.0310 |
| gstudy_all: sigma_res2 | 0.1196 | 0.1196 | 0.1553 |
| gstudy_all: recommended k (Phi>=0.80), Phi(k) | k=2, Phi=0.8757, E_rho2=0.9058 | k=2, Phi=0.8757, E_rho2=0.9058 | k=2, Phi=0.8689, E_rho2=0.8883 |

### Dollar frontier (smallest B within +0.05 nats of full-train CE)

| Quantity | Old frozen | Old reproduced | New |
| --- | --- | --- | --- |
| full_train_ce | 0.7049 | 0.7048 | 0.7321 |
| full_train_sqrt_rps | 0.5349 | 0.5349 | 0.5499 |
| B_ce | 32 | 32 | 32 |
| B_sqrt_rps | 32 | 32 | 32 |

### Rebinned CE head vs MSE head, held-out test CE (MSE-head CE is infinite for K=3 and native, so only K=2 has a paired difference)

| Scale | k ratings kept | Old frozen: CE-head CE; MSE-head minus CE-head, CE | New: CE-head CE; MSE-head minus CE-head, CE |
| --- | --- | --- | --- |
| K2 | 1 | 0.2488; 0.1038 [-0.0009, 0.2012] | 0.2404; 0.1403 [0.0480, 0.2238] |
| K2 | 2 | 0.2595; point not defined (MSE-head CE infinite on some item) [-0.0028, 0.2321] | 0.2571; 0.1326 [0.0196, 0.2331] |
| K2 | 4 | not run (fewer than 8 eligible train items or no item with that many ratings) | 0.2388; point not defined (MSE-head CE infinite on some item) [-0.0376, -0.0129] |
| K3 | 1 | 0.2994; point not defined (MSE-head CE infinite on some item) [0.1045, 0.2735] | 0.2907; point not defined (MSE-head CE infinite on some item) [0.1018, 0.2157] |
| K3 | 2 | 0.3070; point not defined (MSE-head CE infinite on some item) [0.0434, 0.1829] | 0.3078; point not defined (MSE-head CE infinite on some item) [0.1238, 0.3469] |
| K3 | 4 | not run (fewer than 8 eligible train items or no item with that many ratings) | 0.2764; point not defined (MSE-head CE infinite on some item) [-0.0325, 0.0187] |
| native | 1 | 0.7144; point not defined (MSE-head CE infinite on some item)  | 0.8161; point not defined (MSE-head CE infinite on some item)  |
| native | 2 | 0.6780; point not defined (MSE-head CE infinite on some item)  | 0.7426; point not defined (MSE-head CE infinite on some item)  |
| native | 4 | not run (fewer than 8 eligible train items or no item with that many ratings) | 0.6949; point not defined (MSE-head CE infinite on some item)  |
