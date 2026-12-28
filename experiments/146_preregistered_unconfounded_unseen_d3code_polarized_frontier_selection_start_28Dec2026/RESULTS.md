# Experiment 146 Results (`12-28-2026`, `$0.00` spend)

## Preregistration & Integrity
- **Pre-forecast freeze commit:** `cafe4311b947fb779afdec2d91935642dd817037` (`REGISTRATION.json` pointer `d233501`, `forecasts_exist_at_freeze: false`, `8/8` frozen file SHA-256 hashes verified exact match post-run).
- **Corpus:** `google-research-datasets/D3code` (`d3c12e9599b1f1ba7fc1e80a42079d6be6c6b6e9`, CC-BY-4.0, Davani et al. 2024 `arXiv:2404.10857`, zero prior exposure in Exps 00–145): `300` category-proportional deduplicated unique-text items (`157` `social-group`, `113` `random`, `30` `moral`; `9,627` valid `0..4` human votes, median `23.0` / min `16` raters per item, max `298` chars, `0.0%` truncation; `121/300 = 40.33%` strictly polarized where $p_0 \ge 0.20 \land p_3 + p_4 \ge 0.20$).
- **Elicitation completeness:** `6/6` frontier judges across `3` companies passed the $\ge 95\%$ usability gate: **`1,798 / 1,800` (`99.89%`)** valid simplex forecasts (`300/300` each for Claude Opus 5.5, Claude Sonnet 5.5, Gemini 4 Carbon low, Gemini 4 Neon low; `299/300` each for GPT-6.3 Astra and GPT-6.2 Astra; 2 invalid items imputed uniform `[0.2]*5` per frozen protocol).
- **Determinism & leak-free guards:** `analyze_exp146.py` run twice with byte-identical SHA-256 (`f6812bf5b48da69f78b482f1dbe72a6b4fee5de95e9936ea4e0927e28d1b7354`); `tests/test_exp146_guards.py` **`4/4` PASSED**.

## Per-Judge Raw Performance (`300` Items, `9,627` Human Votes; Full-Sample Constant nRPS = `0.1883`, Oracle Truthful = `0.1582` [`+15.98` sp], Oracle Mean-Sharp `MSE=0` = `0.2164` [`-14.91` sp, Dispersion Gap `+30.89` sp])
| Judge | Valid | Raw nRPS | Skill vs Const (sp) | Spearman $\rho$ | Pearson $r$ | Expected-Grade MSE | Dispersion Gain vs Sharp (sp) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `anthropic__claude-opus-5-5` | 300/300 | **0.1780** | **+5.49** | 0.764 | 0.736 | **0.218** | **+27.10** |
| `google__gemini-4-neon-low` | 300/300 | 0.1787 | +5.13 | **0.800** | **0.775** | 0.243 | +22.19 |
| `google__gemini-4-carbon-low` | 300/300 | 0.1802 | +4.30 | 0.781 | 0.756 | 0.253 | +24.14 |
| `openai__gpt-6.3-astra` | 299/300 | 0.1812 | +3.76 | 0.790 | 0.771 | 0.255 | +22.65 |
| `anthropic__claude-sonnet-5-5` | 300/300 | 0.1854 | +1.57 | 0.753 | 0.712 | 0.339 | +21.14 |
| `openai__gpt-6.2-astra` | 299/300 | 0.1902 | -0.98 | 0.759 | 0.729 | 0.351 | +18.52 |

> **Mechanistic Takeaway:** `5/6` frontier judges beat the constant raw (`+1.57` to `+5.49` sp), and **all `6/6` frontier judges capture `+18.52` to `+27.10` sp of distributional spread value** relative to their own mean-matched 2-point sharp forecasts (out of the `+30.89` sp oracle dispersion ceiling). Because every verbalized-distribution judge already outputs spread rather than sharp point masses, between-judge differences in this pool are dominated by expected-grade calibration (`MSE` orders judges identically to `nRPS` at the top and bottom).

## Primary 4-Test Holm Family ($n=100$, `N_SPLITS = 1,000` Item-Disjoint 150/150 Splits $\times$ 5 Draws = `5,000` Replications; Zero Discrete Holm Floor)
| Comparison (Positive Favors Proper `nRPS`) | Mean (sp) | Unconditional 95% CI | Positive Splits | $p_{\text{raw}}$ | $p_{\text{Holm}}$ | Frozen Verdict |
|---|---:|---|---:|---:|---:|---|
| `nRPS` vs `Spearman` | +1.05 | `[-0.19, +2.92]` | `92.6%` (926/1,000) | `0.1499` | `0.4496` | **INCONCLUSIVE** |
| `nRPS` vs `Pearson` | +0.82 | `[-0.19, +2.34]` | `90.5%` (905/1,000) | `0.1918` | `0.4496` | **INCONCLUSIVE** |
| `nRPS` vs `Expected-Grade MSE` | +0.06 | `[-0.73, +0.89]` | `41.3%` (413/1,000) | `1.0000` | `1.0000` | **NOT_SUPPORTED** |
| `nRPS` vs `Budget-Matched Constant` | **+5.81** | **`[+3.28, +8.51]`** | **`100.0%` (1,000/1,000)** | **`0.0020`** | **`0.0080`** | **BEATS_CONSTANT** |

- **Mean held-out individual-vote nRPS:** `Proper 0.1791`, `MSE 0.1792`, `Pearson 0.1806`, `Spearman 0.1811`, `Constant 0.1901` (`joint_best_dominance_frac = 34.92%`).
- **Material absolute deployment utility:** `nRPS` vs `Constant` clears both $p_{\text{Holm}} = 0.0080 < 0.05$ and the `+1.0` sp materiality threshold on its lower 95% bound (`+3.28` sp) across `1,000/1,000` item-disjoint splits.

## Pre-Registered Secondary Arms
1. **Strict Rater-Disjoint Test Sensitivity (`1,000` splits, `97.79%` mean / `97.18%` min test votes retained, `0%` rater overlap):** Confirms **`BEATS_CONSTANT` `+5.83 [+2.41, +9.08]` sp** (`999/1,000` positive, `p_Holm = 0.0160`), with identical point estimates vs `Spearman` (`+1.03` sp), `Pearson` (`+0.80` sp), and `MSE` (`+0.06` sp).
2. **Polarized vs. Non-Polarized Subgroup Dissociation:**
   - **Polarized items (`121/300 = 40.33%`):** `nRPS` vs `Constant` flips **negative (`-1.95 [-5.90, +2.45]` sp, `18.4%` positive)** — even well-calibrated frontier judges trail the constant on cross-culturally polarized items — while the relative gain over correlation doubles (`+1.39` vs `Sp`, `+1.14` vs `Pe`, `+0.08` vs `MSE`).
   - **Non-polarized items (`179/300 = 59.67%`):** `nRPS` crushes `Constant` by **`+12.45 [+8.45, +17.02]` sp (`1,000/1,000` positive)** (`+0.77` vs `Sp`, `+0.54` vs `Pe`, `+0.04` vs `MSE`).
3. **Matched Recalibration (`200` splits, `Cluster-CV3-Pr+2p`) & `Exp 145` Margin Gate (`100 x 5` splits, 63-map grid):**
   - `CV3-Pr+2p` beats `Constant` by **`+8.33 [+4.94, +10.94]` sp (`200/200` positive)** while tying `Sp+2p` (`+0.01` sp), `Pe+2p` (`-0.03` sp), and `MSE+2p` (`-0.00` sp); `Simplex-J-Shrink` adds `+0.30 [-0.16, +1.03]` sp (`80.5%` positive) over raw `Top-1 Proper`.
   - Prospective `Exp 145` 63-map policies (`0.0%` boundary hits): `Always` `+7.84`, `Zero-Margin CV` `+7.62` (`97.4%` dep), `Cluster-SE Bonferroni Margin Gate` **`+1.68 [0.00, +5.28]` sp** (`23.4%` dep, `0/100` negative splits; beats `60/40 Split` `-0.57` sp by `+2.25` sp, trading `-5.94` sp vs `Zero-Margin CV` for zero bad splits).
4. **Matched Budget (`100x1` vs `50x2` vs `20x5`):** `50x2` yields `+1.03/+0.88/+0.05/+5.88` sp (`999/1,000` pos vs const) and `20x5` yields `+1.18/+0.90/+0.06/+6.25` sp (`999/1,000` pos vs const) — virtually invariant across item-vs-rater allocations.
5. **Downstream Decisions:** All four selectors tie on 10-subcategory ranking Kendall $\tau_b$ (`Proper 0.871`, `Sp 0.877`, `Pe 0.878`, `MSE 0.868`); on official binary offensive pass-rate MAE (`rating >= 2`), `Proper` (`4.55` pp) improves slightly over `Spearman` (`5.08` pp) and `Pearson` (`4.91` pp) while `MSE` (`4.30` pp) and `Constant` (`4.04` pp) edge slightly lower.
6. **Prospective `Exp 116` Locked Validation-Only Diagnostic (SHA-256 verified, zero refit):** Predicts **`+1.07` sp** vs observed **`+1.05` sp** (error **`0.02` sp**, regime match `True`) against `Spearman`, and **`+0.86` sp** vs observed **`+0.82` sp** (error **`0.04` sp**, regime match `True`) against `Pearson` (single-draw accuracy `65.5% / 62.5%` vs `63.5% / 70.0%` always-no-gain).
