# Experiment 88 protocol (preregistered 12-07-2026, before any scoring)

**TLDR:** Exp 18's reconcile found that CE-based judge selection beats Pearson-based selection on a pool of 15 verbalized-probability judges and loses on a pool of 44 older 3-vote judges, and read the sign as coming from **which judges** are in the pool, not from the output format. Pool, age, family and prompt are confounded there. This experiment holds the **judge and the items fixed** and changes only the format: the same four local judges, native next-token label probabilities vs verbalized probability vectors, on the same ChaosNLI and DICES items. Does the CE-fit vs Pearson-fit advantage change with format? $0, no model call. Written by ub9sc (ultimate brando9 scalable coworker, the assistant `ultimate_brando9`) for Brando Miranda, task AT-3854 item 2 of the four next experiments. Code written with Claude Code (headless, claude-sonnet-5-5); all numbers come from CPU scripts here.

## Scope and honest limits

- This is a **fit-method** contrast within judge (CE-fit vs Pearson-fit vs Pearson-then-calibrate on the Exp 28 pipeline), not a replay of Exp 18's pool-selection contrast. It tests the format part of the confound. It cannot test pool age or family (the 44-judge 3-vote pool's outputs are not on disk), and it cannot test **frontier** judges: the real 3-vote or native-probability elicitation for the five frontier judges would cost about USD 20 to 25 (earlier estimate, not a ledger figure) and spends money, so it is **not run**; the gateway returns no logprobs for those judges anyway.
- The judges are six small open-weight local models (Exp 46); "native" = llama.cpp next-token probabilities of the label tokens (renormalized, `label_mass` stored), "verbalized" = the model writes a JSON probability vector. The words differ from Exp 10/18, where "native" meant the verbalized vector.
- Verbalized outputs of small models are coarse and often invalid (invalid counts below); only judges with at least 85% valid verbalized outputs on the 750-item subset are used: gemma-2-2b (730/750), qwen2.5-1.5b (723/750), qwen2.5-3b (682/750), llama3.2-3b (653/750 = 87%). qwen2.5-0.5b (420/750) and llama3.2-1b (0/750) are excluded, rule fixed from the status counts before any score was computed.
- Items: the 750-item Exp 46 subset (150 per set: ChaosNLI SNLI, MNLI-m, alphaNLI, DICES-350, DICES-990). Per (set, judge) only items **valid in both formats** are used, so both formats see identical items. A cell with fewer than 100 such items is skipped (llama3.2-3b on DICES-350 has 93). The item sets are small (about 100 to 150), so the training pool is 80 to 120 items and budgets above the pool are skipped, not truncated.
- Prior exposure: these sets, items and local judges were analysed in Exps 28, 46 and 81 (all five sets). This is not a fresh-data test; the new element is the paired format contrast, which no earlier experiment ran for CE-fit vs Pearson-fit.

## Methods and design (same code as Exp 87)

Fitting and scoring are `experiments/87_*/scripts/lib87.py` (a copy of Exp 28's `lib28.py`, three documented changes): 27 fixed transforms; CE-fit, Pearson-fit and Pearson-then-calibrate (`pcal`, four training quantile bins). 5 group folds (groups = the Exp 28 label groups, so DICES conversations and ChaosNLI images stay together), 200 training draws per fold and budget, N = 8, 16, 32, 64, 128 ratings (one rating per item), seed streams k = 10 to 14 (one per set; `SeedSequence([20261207, 87, 100 + k])` for folds, `[20261207, 87, 200 + k, fold, 1]` for draws) shared by both formats so the training draws are identical across formats. Test score: held-out items against their full empirical rating distribution. RPS is primary, CE and TVD secondary; Spearman and Pearson are in the Exp 87 style secondary tables (not produced here: they are not part of the question).

Contrasts (item-clustered paired bootstrap, 20,000 draws, simultaneous max-t across the five budgets of a cell, 97.5% one-sided, seed `SeedSequence([20261207, 88, 999])`):
- Per format f: gap_f = score(comparator) minus score(CE-fit), positive = CE-fit better; comparators raw Pearson-fit and `pcal`. Verdict `ce_better`, `comparator_better` or `indeterminate`.
- Interaction: gap_native minus gap_verbalized per item (same items), positive = CE advantage larger in native; verdict `native_larger`, `verbalized_larger` or `indeterminate`.

## Hypotheses and decision rules (RPS, comparator raw Pearson unless said; a cell is (set, judge, N); cells are those not skipped)

- **H88-1** (format changes the CE advantage): the interaction is decisive (either direction) in at least 50% of cells at N = 16.
- **H88-2** (same sign across formats): at both N = 16 and N = 64, the sign of the mean gap is the same in both formats in at least 75% of cells.
- **H88-3** (format flips a decisive verdict): at N = 16, `ce_better` in one format and `comparator_better` in the other in at least 20% of cells.
- **Claim D** ("the CE vs Pearson sign comes from which judges, not the format"): SUPPORTED if H88-2 holds and H88-1 and H88-3 fail; REFUTED if H88-3 holds; otherwise MIXED. `pcal` results are reported with the same counts descriptively (`results/hypotheses.json`).
- Prior expectation, stated before scores: MIXED. Native probabilities of small models are near one-hot (low entropy), which makes raw Pearson-fit rankings carry most of the signal and calibration matter most, so I expect the CE advantage to be larger for native than verbalized outputs (H88-1 holds), with the sign usually unchanged.

## Spend and machines

$0. CPU on skampere1 (Stanford). Python 3.12, numpy 2.2.6.

## Input and code fingerprints (SHA-256, 12-07-2026, before any scoring)

| file | SHA-256 |
|---|---|
| `localjudges/gemma-2-2b_native.jsonl` | 9807d8499d5871f43f6c145d4d28609e556c79eaa88acf4920f3c7894b311ebc |
| `localjudges/gemma-2-2b_verbalized.jsonl` | e1185046faba45ea6a1ba229b745de883c44a8ce00ad1f180f0f00058b62c5e5 |
| `localjudges/llama3.2-3b_native.jsonl` | 009c786196c2e3e2bf0f3a8cbc5f17a780bbb989add737a72c0dbeee995c70aa |
| `localjudges/llama3.2-3b_verbalized.jsonl` | ba4a85ddfb7cbfc102a6a4aadbabe96c1b506382caa33e3d36a8662357f4fcac |
| `localjudges/qwen2.5-1.5b_native.jsonl` | 748f94b04a3192031b4f28dc4bff5d6af51542e60dde1e4d133e183fd5b49372 |
| `localjudges/qwen2.5-1.5b_verbalized.jsonl` | 1d3f791c3eb346df0912f70ae3429fff23c9f94f6ae1ce335f472e83ccbe4286 |
| `localjudges/qwen2.5-3b_native.jsonl` | afb4e8d07a81432cccd5ecb29a262e577ca77c6bc0bdf042ac58d0589e784eee |
| `localjudges/qwen2.5-3b_verbalized.jsonl` | 75b3f6af681f1a0e882757e136c8971f1ac6868874c5cde01ce50561a45a1451 |
| `subset_ids.json` | a6d204a5c351c076bfa77f536c6aa25a7c908c13a0a3eaa248d32e4d84f93cde |
| `scripts/hypotheses88.py` | 4eaa434ffc249297cf02dcbab26e90fca0f934c20abb37517e7fde3f85b1e6b7 |
| `scripts/run88.py` | 6f08c5f48181067c76452651c54c3c2a50b31869a5cf5f86b0b07318e59c580d |
| `87_preregistered_budget_crossover_ce_vs_pearson_fresh_families_start_07Dec2026/scripts/lib87.py` | 49b3e07de5a8a327b658cae814cec4a2bffd997385ad946f076058f0142584f1 |
