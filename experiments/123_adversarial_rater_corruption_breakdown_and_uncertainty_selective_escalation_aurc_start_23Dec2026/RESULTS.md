# Experiment 123 Results: Crowd Validation Rater-Corruption Breakdown (123A) and Uncertainty-Gated Selective Human Escalation AURC (123B)

- **Date:** `2026-12-23`
- **Artifacts:** `results/exp123_results.json`, `scripts/run_exp123.py`, `tests/test_exp123_guards.py` (`4/4` pytest pass)
- **Setup:** All `7` strictly distinct primary multi-rater corpora (`Exp 94` Humicroedit, SBIC, DynaSent R1, DynaSent R2; `Exp 112b` HelpSteer2 F6; `Exp 113A` FRANK CNN/DM F6; `Exp 117` HelpSteer3-Preference F6; $n=100$, `80 × 5` cluster-disjoint splits). Skill points are scaled by clean held-out test base-rate $\mathrm{nRPS}$ within each bootstrap replicate so the denominator stays invariant across corruption rates $\eta$.

## Part A — Crowd Validation Rater-Corruption Breakdown ($\eta \in \{0.00, 0.10, 0.20, 0.30\}$; Clean Held-Out Test $p^*_i$)

| Corruption Mode | $\eta$ | `Top-1 Pr` vs `Sp` Mean / Med. (Fr-3; CI $<0$) | `Top-1 Pr` vs `Pe` Mean (CI $<0$) | `Simplex-J-Shrink` vs `Sp` Mean (CI $<0$) |
| --- | ---: | ---: | ---: | ---: |
| `uniform_spammer` | `0.00` | +16.26 / +6.39 (+3.77; **0**) | +13.55 (**0**) | +22.93 (**0**) |
| `uniform_spammer` | `0.10` | +16.05 / +6.28 (+3.72; **0**) | +13.92 (**0**) | +22.83 (**0**) |
| `uniform_spammer` | `0.20` | +16.02 / +5.07 (+3.10; **0**) | +14.28 (**0**) | +22.84 (**0**) |
| `uniform_spammer` | `0.30` | +14.25 / +5.10 (+2.76; **0**) | +12.95 (**0**) | +21.55 (**0**) |
| `midpoint_clicker` | `0.10` | +16.33 / +5.37 (+3.53; **0**) | +13.84 (**0**) | +22.96 (**0**) |
| `midpoint_clicker` | `0.20` | +15.15 / +5.43 (+2.70; **0**) | +13.11 (**0**) | +22.28 (**0**) |
| `midpoint_clicker` | `0.30` | +12.36 / +3.36 (+2.16; **0**) | +10.73 (**0**) | +20.84 (**0**) |
| `contrarian_flip` | `0.10` | +16.00 / +5.31 (+3.32; **0**) | +14.42 (**0**) | +22.77 (**0**) |
| `contrarian_flip` | `0.20` | +14.48 / +5.07 (+2.06; **0**) | +13.68 (**0**) | +21.53 (**0**) |
| `contrarian_flip` | `0.30` | +12.21 / +2.19 (+0.89; **1**) | +11.47 (**1**) | +20.84 (**0**) |

- **Takeaway:** Proper-score selection retains `0/7` CIs `< 0` up to `30%` uniform spammer and midpoint-clicker corruption (`+14.25` and `+12.36` sp vs Spearman; Frontier-3 `+2.76` and `+2.16` sp). Under adversarial contrarian flipping ($K - 1 - y$), `Top-1 Proper` stays `0/7` CIs `< 0` through `20%` and hits its first reversal (`1/7` CI `< 0`) at `30%`, whereas `Simplex-J-Shrink` stays **`0/7` CIs `< 0` across all 3 corruption modes through `30%`** (`+20.84` to `+21.55` sp vs Spearman).

## Part B — Uncertainty-Gated Human Escalation / Selective Prediction AURC ($\alpha \in [0, 0.50]$, Clean Validation)

| Selective Prediction Metric (sp) | All-7 Mean | All-7 Med. | Frontier-3 Mean | Pos / 7 (CI $>0$ / $<0$) |
| --- | ---: | ---: | ---: | :---: |
| Selective AURC: `Top-1 Proper` vs `Top-1 Spearman` | **+11.48** | +4.77 | **+2.83** | 6/7 (5 / **0**) |
| Selective AURC: `Top-1 Proper` vs `Top-1 Pearson` | **+9.93** | +3.04 | **+1.89** | 6/7 (3 / **0**) |
| Selective AURC: `Simplex-J` vs `Top-1 Spearman` | **+14.59** | +8.24 | **+3.79** | **7/7** (**7** / **0**) |
| 20%-Escalation Gain: `Top-1 Proper` vs `Top-1 Spearman` | **+12.34** | +4.71 | **+2.90** | 6/7 (2 / **0**) |
| 20%-Escalation Gain: `Simplex-J` vs `Top-1 Spearman` | **+16.26** | +9.75 | **+4.02** | **7/7** (**7** / **0**) |
| **Within-Judge Uncertainty-Ranking Gain** (`U_RPS` vs Random 20% esc., `Top-1 Pr`) | **+4.14** | +4.24 | **+3.68** | 6/7 (**6** / **0**) |

- **Takeaway:** Ranking held-out items by Lean-proved Bayes self-expected ordinal uncertainty $U_{\mathrm{RPS}}(q_i) = \frac{1}{K-1}\sum_{c<K-1} F_c(q_i)(1 - F_c(q_i))$ (`Exp 122A`) turns distributional judge forecasts into an actionable human-escalation gate: `Top-1 Proper` beats `Spearman`/`Pearson` on Selective AURC (`+11.48/+9.93` sp, Frontier-3 `+2.83/+1.89` sp, `0/7` CIs `< 0`), `Simplex-J` beats `Spearman` on **7/7** corpora (`7/7` CIs `> 0`, `+14.59` sp AURC), and within the same `Top-1 Proper` judge, $U_{\mathrm{RPS}}$-gated 20% escalation saves **`+4.14` sp** (Frontier-3 `+3.68` sp, `6/7` CIs `> 0`) over random 20% escalation.
