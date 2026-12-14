# Experiment 94: confirmatory H4 on four never-used rating sets with seven open-weight judges | start 12-13-2026

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/94_confirmatory_h4_four_unused_rating_sets_open_weight_judges_snap_start_13Dec2026/README.md>

**TLDR:** Status: DONE (12-14-2026 00:40 PST). This is a preregistered confirmatory test of H4: for a judge deployed as is, choosing it by a strictly proper score (nRPS) on 100 single-rated items gives lower held-out regret than choosing it by Spearman or Pearson correlation. **Preregistered verdict: CONFIRMED against both Spearman and Pearson.**
- Proper selection is Holm-significantly better in 3 of 4 sets, covering all 3 families: Humicroedit, SBIC, and DynaSent round 1.
- No set favours correlation. DynaSent round 2, with 720 items and near-tied judges, is null.
- In the 3 significant sets (DynaSent R2 is null and excluded here), effects range from +5 to +74 skill points, with intervals that exclude 0. Excluding Humicroedit, whose 7 judges all lose to a constant base-rate predictor, the range is +5.0 to +19.9 points (SBIC and DynaSent R1, both comparators). The DynaSent family counts only through round 1; round 2 is null, so the DynaSent replication holds in one of its two rounds.
- The same 3 sets are significant at n = 25 and on the non-circular TVD target (TVD differences are in percentage points of 100 x TVD, not base-rate-normalized skill points).

Caveats: the judges are 1.5B to 27B open-weight models, and most score below the human base rate as deployed. Humicroedit's huge effect (+74) comes from all 7 judges being badly miscalibrated, with raw skill from -0.65 to -1.99. This does **not** show the effect for frontier judges: on Exp 92's frontier judges the comparison was significant in only 3 of 9 sets against Spearman and 1 of 9 against Pearson (seen data, post hoc). Data never used in the repo: Humicroedit, SBIC, and DynaSent R1/R2. Judges ran locally on SNAP GPUs, **USD 0**. Run by Grok Bot for Brando Miranda.

| File | What |
|---|---|
| `PROTOCOL.md` | preregistration, commit 1c686f3, before any forecast was scored |
| `AMENDMENT_01.md` | label-token bug fix (Mistral, Phi), before scoring (0d1e2a6) |
| `AMENDMENT_02.md` | plan-QA fixes, both reviewers GO-AFTER-FIXES: all-3-families bar, 50 splits, symmetric verdict, Exp 93 calibrator, gemma-3-27b-it added; before scoring (4868824) |
| `scripts/` | `prep_exp94.py` (data), `run_judges.py` (forecasts), `run_exp94.py` (analysis) |
| `data_frozen/` | items and the 7 judges' forecasts (gz) |
| `results/` | `hypotheses.json`, `part1_cells.csv`, `part2_strata.csv`, `part3_selection.csv`, `part3_draws.jsonl.gz` (raw results auto-committed in 7f69897 before this write-up) |
| `qa/` | plan and results reviews |

## Primary result (n = 100, raw nRPS target, 1,000 item-clustered replicates x 50 splits, two-sided Holm over 4 sets)
The difference is the regret of the correlation-selected judge minus the regret of the proper-selected judge, in skill points. Positive favours proper selection.

| set | items | vs Spearman [95% CI] | p_Holm | vs Pearson [95% CI] | p_Holm |
|---|---|---|---|---|---|
| Humicroedit (funniness 0-3) | 3,024 | **+74.15 [+63.80, +84.95]** | 0.008 | **+71.99 [+61.64, +82.95]** | 0.008 |
| SBIC offensiveness | 4,087 | **+19.92 [+16.57, +23.32]** | 0.008 | **+11.26 [+8.28, +14.04]** | 0.008 |
| DynaSent R1 (valence) | 3,600 | **+6.78 [+3.85, +10.19]** | 0.008 | **+4.96 [+2.65, +7.61]** | 0.008 |
| DynaSent R2 (valence) | 720 | -0.58 [-3.04, +2.59] | 0.61 | +0.21 [-1.92, +2.66] | 0.84 |

The p-values carry the (count + 1) / (B + 1) floor, so 0.002 is the smallest two-sided p and 0.008 the smallest Holm value. The pooled means below are dominated by Humicroedit and are secondary; read the per-set rows first. Pooled over the sets with per-family weights, the means are +32.4 [+28.6, +36.0] points against Spearman and +28.6 [+25.0, +32.3] against Pearson. With equal weight per set they are +25.1 [+22.2, +28.1] and +22.1 [+19.3, +24.9]. At n = 100, raw-proper selection picks the test-half best judge in 99.99% of draws on Humicroedit, 99.0% on SBIC, 58% on DynaSent R1 and 21% on DynaSent R2. Spearman selection does so in 5.9%, 16.2%, 12.1% and 25.3%.

## Secondary
- **n = 25:** the same verdict by the same rule. Humicroedit +72.5, SBIC +15.5, DynaSent R1 +4.6 against Spearman; DynaSent R2 +0.3 [-2.2, +3.0].
- **TVD target** (differences in 100 x TVD percentage points, not skill points), which neither selector optimizes, at n = 100 against Spearman: Humicroedit +10.3 pp [+8.4, +12.4], SBIC +6.0 [+5.1, +7.1], DynaSent R1 +3.1 [+2.0, +4.5], all Holm-significant; DynaSent R2 +0.05. The advantage is not only criterion-matching.
- **Kappa and accuracy selectors** against raw proper are Holm-significant in 2 and 1 of 4 sets (Humicroedit, SBIC; Humicroedit only). Hard-argmax accuracy therefore ties raw proper selection on 3 of 4 sets at n = 100 (SBIC +0.66 [-0.34, +2.29], DynaSent R1 +0.20 [-1.22, +1.71], R2 +1.45 [-0.33, +3.68]). This is consistent with correlation losing mainly through blindness to level and scale rather than through a lack of full probability calibration.
- **After recalibration (H3), n = 100, Spearman-then-recalibrate minus cross-validated calibrated proper selection (B):** Humicroedit -0.20 [-0.95, +0.50] is equivalent within +/-1 point. SBIC is +3.75 [+2.18, +5.40] (Holm-significant: correlation selection stays worse even after recalibration). DynaSent R1 is +0.89 [-0.13, +1.95] and R2 +1.28 [-0.68, +3.60]. Against raw-proper-then-recalibrate (C), Humicroedit favours correlation, -2.34 [-3.35, -1.42], and SBIC favours proper, +5.82 [+4.45, +7.32]. After recalibration the picture is mixed and depends on the set.
- **Descriptive H1:** 7 judge-set cells have Spearman of 0.5 or more and raw skill whose interval lies wholly below the human base rate: 5 of 7 judges on SBIC, and Qwen2.5-1.5B on both DynaSent sets. On Humicroedit every judge is far below base rate (raw skill -0.65 to -1.99) while Spearman is only 0.13 to 0.34. The best-correlated judge (Llama-3.1-8B, 0.34) is not the best by proper score (Mistral-7B, -0.65). Kendall tau between the Spearman and raw-skill rankings is -0.24 on Humicroedit, 0.43 on SBIC and DynaSent R1, and 0.81 on DynaSent R2.

## What this does and does not show
- **Shows:** on fresh data, with every choice fixed in advance, the claim that proper-score selection beats correlation selection for as-is deployment holds in 3 of 3 families, against both correlations, at 25 and 100 labels, and on a target that neither selector optimizes.
- **Does not show that the effect is large for frontier judges.** These 1.5B to 27B judges are poorly calibrated: most raw skills are below 0, and Humicroedit's are far below. In that regime, picking by correlation often picks an overconfident judge. On Exp 92's frontier judges the same comparison was significant in only 3 of 9 sets against Spearman and 1 of 9 against Pearson (seen data, post hoc). The size of the gain scales with how miscalibrated the candidate judges are.
- **Does not show that correlation is fine once you recalibrate.** H3 is mixed (equivalent on 1 set; proper better on SBIC against Spearman only). Stated symmetrically: against Pearson, 0 of 4 sets are Holm-significant for calibrated proper selection (B) at n = 100, and 0 of 4 for either correlation at n = 25; against Spearman only SBIC is. Against raw-proper-then-recalibrate (C), correlation wins on Humicroedit.
- **Deployable pool vs below-base-rate pool.** 18 of 28 judge-set cells have raw skill below 0 (5 of 28 have intervals wholly above 0; none on Humicroedit or DynaSent R2). Humicroedit supplies 76% (24.7 of 32.4) of the family-weighted pooled gain against Spearman and 84% (24.0 of 28.6) against Pearson. Read the pooled means as a statement about pools that include badly miscalibrated judges. The effect for pools restricted to judges that beat the base rate is in Exp 96 Part D (DynaSent R1 +4.48, R2 null; descriptive).
- The target is criterion-matched by design (deployed loss = proper score). TVD is the non-circular check. It agrees in sign on the same 3 sets, at about 1/3 to 1/7 of the nRPS effect size (in its own units), so it supports but does not settle the circularity concern.
- **Results QA:** Cursor CLI (Grok 4.5, because the default model's weekly quota ran out) said GO-AFTER-FIXES on framing; the numbers and the CONFIRMED call match the amended protocol. Applied: scope of the effect-size sentence, DynaSent counted through R1 only, pooled means marked as Humicroedit-dominated, frontier caveat in the TLDR. Gemini via agy (gemini-4-carbon) reviewed after its quota reset: GO-AFTER-FIXES, all numbers and the CONFIRMED verdict match the protocol; its four reporting fixes (TVD units, deployable vs below-base-rate pools, accuracy tie, symmetric H3) are applied above, after checking each against results/. Raw reviews: `qa/results_review_cursor_12-14-2026.txt`, `qa/results_review_gemini_carbon_12-14-2026.txt`.

## Limits
- 7 open-weight judges with one prompt each, next-token label probabilities, temperature-free. 4 sets in 3 families. All are short-text human-rating tasks, not grading LLM outputs.
- DynaSent neutral and mixed were merged into one midpoint (fixed in the PROTOCOL); the 4-way Brier sensitivity was run afterwards as post hoc Exp 97.
- One rating per distinct pool item (Exp 92 design); Gemini's objection is recorded in AMENDMENT_02.
- Humicroedit grades come from 5 raters, SBIC from 3 to 7 (mean 3.95), so p* is estimated from few ratings. The test target is the expected score under that empirical distribution.

## Compute and spend
SNAP skampere2: shared H200-class GPUs (bf16, HF transformers; the busiest moments needed two GPUs for gemma-3-27b-it) and CPU (48 workers, about 30 min). No other user's jobs were touched. No API calls, **USD 0**.
