# Experiment 109 Results: Preregistered Confirmatory Study on Unseen FRANK CNN/DM (7 Open-Weight Judges)

- **Verdict:** **`CONFIRMED`** (`4/4` primary Holm tests positive and significant at $p_{\mathrm{Holm}} = 0.0080$; `0` reversals)
- **Date completed:** `2026-12-23` (`skampere2.stanford.edu`, empty H200 GPU `<= 1,000 MiB`, `0` compute apps)
- **Pre-Forecast Two-Step Git Freeze (`0` forecasts on disk/LFS at freeze):**
  - `REG_COMMIT`: `c1f0f88cae8f9af0cd78fec073333c84f87c6a08` (`14/14` `REQUIRED_FROZEN_FILES` verified via `exp109_lib.verify_freeze`)
  - `POINTER_COMMIT`: `730a2a9a434bdd6a13d0f751838eecac9efbf006`
- **Observed GPU Wall-Clock Budget:** Pilot `309 s` (`0.086` GPU-h) + Primary `947 s` (`0.263` GPU-h) = **`1,256 s` (`0.349` GPU-h)** under the `1.500` GPU-h cap (`$0.00` cash spend; series total Exps 99 + 100 + 109 = `13,568 s` = `3.769` GPU-h under `6.000` GPU-h cap).
- **Corpus:** `artidoro/frank` (`80a88fb12cc0bfc17ff6ee2c5ebb0c4f4dd8a5f4`), `247` unseen CNN/DM articles (`3` SummEval-overlapping articles excluded pre-freeze): `49` pilot articles (`245` summaries) and `198` analysis articles (`990` summaries, `2,970` human votes, `3` raters/summary).

## Pilot Dominance Gate (`245` summaries, `49` articles)

- **Decision:** `PILOT_PASSED_non_dominant_pooled` (`stop: false`)
- **Top joint-best share:** `0.05%` (`0.0005 < 0.90` threshold; `7/7` judges passed elicitation readiness).

## Primary 4-Test Holm Family (`990` summaries, `198` articles, $n = 100$, $B = 1{,}000 \times 50$ article-disjoint splits)

| Primary Test (`frank_cnndm`) | $\nRPS$ Regret Reduction [95% CI] (sp) | $p_{\mathrm{raw}}$ | $p_{\mathrm{Holm}}$ | CE Gain (nats) | TVD Gain ($\times 100$) |
| --- | ---: | ---: | ---: | ---: | ---: |
| **`as_is \| spearman`** | **+21.24** [+12.64, +31.67] | 0.0020 | **0.0080** | +2.433 [+1.946, +2.923] | +1.53 [$-$0.61, +3.89] |
| **`as_is \| pearson`** | **+12.15** [+4.96, +20.05] | 0.0020 | **0.0080** | +1.349 [+0.888, +1.798] | +0.48 [$-$1.22, +2.24] |
| **`recal \| spearman`** | **+15.30** [+9.38, +22.30] | 0.0020 | **0.0080** | +0.255 [+0.172, +0.355] | +2.32 [+0.84, +3.98] |
| **`recal \| pearson`** | **+7.84** [+3.85, +12.43] | 0.0020 | **0.0080** | +0.157 [+0.089, +0.230] | +0.91 [$-$0.02, +1.96] |

- **Full-analysis dominance gate:** `NON-DOMINANT` (`top_joint_share = 0.05%`).
- **Base-rate qualifier (honest scope):** In-sample balanced base-rate $\nRPS = 0.2500$ (uniform `0.2500`, human leave-one-vote-out `0.2056`). All `7/7` open-weight judges trail the `0.2500` base rate (`Qwen2.5-1.5B` best at `0.2540`, Spearman `+0.430`, vs `gemma-3-27b-it` at `0.3197`, Spearman `+0.621`), so proper-score selection avoids severe miscalibration (up to `+2.433` nats CE saved) while correlation selects sharper but miscalibrated higher-rank judges. On the exact same `198` unseen `FRANK` articles, `Exp 113A` (`6/6` frontier judges beating base rate by `+25.89` to `+37.17` sp) also returns `CONFIRMED` (`+4.42/+2.77` sp as-is; `+3.78/+1.18` sp recalibrated).

## Pre-Specified Secondary Analyses & Discrimination / Clipping Disclosures

- **`counts_ignore_grame` ($N = 990$):** **`CONFIRMED`** (`as_is | spearman` `+14.10` sp, `as_is | pearson` `+6.87` sp).
- **`secondary_unanimous` ($N = 583$ unanimous summaries):** `INCONCLUSIVE` (`as_is | spearman` `+12.96` sp, `as_is | pearson` `+1.12` sp; TVD `-3.94/-2.93`, $p_{\mathrm{Holm}} = 0.024/0.008$).
- **Held-out discrimination trade-off & logit-shift clipping:** Matching `Exp 100`, held-out discrimination favors correlation (`secondary_disc_auc`: `-5.80 [-8.21, -3.53]` / `-4.76 [-6.82, -2.87]`; `secondary_disc_spearman`: `-11.65 [-15.95, -7.31]` / `-9.44 [-13.27, -6.06]`, all $p = 0.002$), and `50.46%` (`176,593 / 350,000`) of preregistered 1-parameter logit-intercept fits hit the $\pm 10$ clip bound.
