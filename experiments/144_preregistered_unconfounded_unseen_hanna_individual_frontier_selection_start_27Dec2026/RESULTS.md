# Experiment 144 Results (`12-27-2026`, `$0.00` spend)

## Preregistration & Integrity
- **Pre-forecast freeze commit:** `6494501` (`REGISTRATION.json` pointer `76c8e7e`, `forecasts_exist_at_freeze: false`).
- **Elicitation completeness:** `6/6` frontier judges (3 companies) achieved **`288/288` (100.0%)** valid simplex forecasts (`1,728/1,728` individual 1-item-per-call responses, zero truncation).
- **Unit & leak-free guards:** `tests/test_exp144_guards.py` **`2/2` PASSED**.

## Per-Judge Raw Performance (288 Stories, 3 Individual Human Raters/Story; Constant nRPS = `0.2040`)
| Judge | Valid | Raw nRPS | Skill vs Const (sp) | Spearman $\rho$ | Pearson $r$ | Expected-Grade MSE |
|---|---:|---:|---:|---:|---:|---:|
| `anthropic__claude-opus-5-5` | 288/288 | **0.1929** | **+5.46** | 0.645 | 0.688 | 0.737 |
| `anthropic__claude-sonnet-5-5` | 288/288 | 0.1931 | **+5.35** | 0.584 | 0.671 | **0.735** |
| `google__gemini-4-carbon-low` | 288/288 | 0.2154 | -5.57 | 0.669 | 0.691 | 1.072 |
| `google__gemini-4-neon-low` | 288/288 | 0.2174 | -6.57 | 0.682 | 0.691 | 1.102 |
| `openai__gpt-6.3-astra` | 288/288 | 0.2200 | -7.83 | **0.702** | **0.716** | 1.094 |
| `openai__gpt-6.2-astra` | 288/288 | 0.2297 | -12.60 | 0.693 | 0.704 | 1.166 |

> **Unconfounded Frontier H1 Reversal:** The two highest-correlation frontier judges (`gpt-6.3-astra`, `gpt-6.2-astra`: Spearman `0.702`/`0.693`, Pearson `0.716`/`0.704`) have the **worst raw skill (`-7.83` / `-12.60` sp)**, whereas the two lowest-correlation frontier judges (`claude-opus-5-5`, `claude-sonnet-5-5`: Spearman `0.645`/`0.584`) are the **only two judges that beat the constant baseline raw (`+5.46` / `+5.35` sp)**.

## Primary 4-Test Holm Family ($n=100$, 200 Prompt-Cluster-Disjoint Splits $\times$ 5 Draws)
| Comparison (Positive Favors Proper `nRPS`) | Mean (sp) | Unconditional 95% CI | Positive Splits | $p_{\text{raw}}$ | $p_{\text{Holm}}$ | Frozen Verdict |
|---|---:|---|---:|---:|---:|---|
| `nRPS` vs `Spearman` | **+12.06** | `[+4.70, +17.43]` | `99.5%` (199/200) | `0.0199` | `0.0796` | **INCONCLUSIVE** |
| `nRPS` vs `Pearson` | **+10.38** | `[+3.58, +16.82]` | `99.0%` (198/200) | `0.0299` | `0.0896` | **INCONCLUSIVE** |
| `nRPS` vs `Expected-Grade MSE` | `-0.03` | `[-0.35, +0.26]` | `19.5%` | `1.0000` | `1.0000` | **NOT_SUPPORTED** |
| `nRPS` vs `Budget-Matched Constant` | **+6.24** | `[+2.08, +11.10]` | `98.5%` (197/200) | `0.0398` | `0.0896` | **DOES_NOT_BEAT_CONSTANT** |

- **Mean held-out individual-vote nRPS:** `Proper 0.1934`, `MSE 0.1933`, `Constant 0.2063`, `Pearson 0.2148`, `Spearman 0.2182` (`joint_best_dominance_frac = 7.4%`).
- **Note on Holm-4 floor:** With `N_SPLITS = 200`, the minimum discrete two-sided $p$-value with `1` negative split is $2\cdot(1+1)/(200+1)=0.0199$, which after multiplying by `4` yields `0.0796 > 0.05`. We report the exact frozen verdicts (`INCONCLUSIVE`, `NOT_SUPPORTED`, `DOES_NOT_BEAT_CONSTANT`) with zero post-hoc rule changes.

## Secondary Arms
- **Recalibrated (`Cluster-CV3-Pr+2p`, $n=100$):** Beats constant by **`+14.54` sp** (`[+9.76, +18.96]`, `100.0%` positive splits, `p_raw = 0.00995`), while tying `Sp+2p` (`-0.20` sp `[-3.54, +1.67]`) and `Pe+2p` (`+0.07` sp `[-2.49, +3.70]`) and edging `MSE+2p` (`+1.74` sp `[-0.80, +4.39]`); `Simplex-J-Shrink` ties `Top-1 Proper` (`-0.09` sp).
- **Matched budget (`50x2` vs `100x1`):** `+11.90` sp vs `Spearman`, `+10.67` sp vs `Pearson`, `+0.01` sp vs `MSE`, `+6.26` sp vs `Constant` (`[+1.58, +11.07]`, `99.5%` positive).
- **Downstream 11-system ranking (Kendall $\tau_b$) & pass-rate MAE ($\ge 4$):** All four selectors yield nearly identical system ranking (`Proper 0.459`, `Sp 0.462`, `Pe 0.458`, `MSE 0.458`); raw `Proper` cuts pass-rate MAE from `19.33` pp (`Sp`) / `18.83` pp (`Pe`) to `16.30` pp (`MSE 16.29` pp), while the **constant baseline still wins pass-rate MAE (`3.89` pp)**.
- **Prospective Exp 116 locked validation-only diagnostic:** Predicts `+11.36 / +10.11` sp vs observed `+12.06 / +10.38` sp (error `0.70 / 0.28` sp, **regime match `True/True`**, single-draw accuracy `89.5% / 82.5%` vs `8.5% / 19.5%` always-no-gain).
