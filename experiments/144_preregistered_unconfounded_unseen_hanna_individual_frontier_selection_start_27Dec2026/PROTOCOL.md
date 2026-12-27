# Experiment 144 — Preregistered Unconfounded Unseen Frontier Judge Selection on HANNA (12-27-2026)

## 1. Motivation & Design Integrity
This study directly addresses the core gap identified across all four independent Round 20 reviews (`qa/round20/`): evaluating whether item-level strictly proper score selection (`nRPS`) improves over correlation (`Spearman`, `Pearson`) and `Expected-Grade MSE` selection **and** beats a budget-matched constant baseline on a:
1. **Completely unseen public corpus** (`HANNA`, Chhun et al., COLING 2022, MIT License, `dig-team/hanna-benchmark-asg` — zero prior exposure in Exps 00–143);
2. **$K = 5$ ordinal multi-annotator human rating scale** (`Relevance` 1–5, exactly 3 individual human raters per story);
3. **100% untruncated full text** (no length cap, no dropped rows);
4. **Strictly individually prompted elicitation (1 story per API call, zero multi-item batching)**;
5. **Unconditional multi-split uncertainty** (`200` outer prompt-cluster-disjoint 48/48 splits × `5` vote draws = `1,000` replications), incorporating both validation-draw selection variance and test-cluster sampling variance;
6. **Downstream decision evaluation** (11-system ranking Kendall $\tau$ and pass-rate MAE for votes $\ge 4$).

## 2. Frozen Sample & Rubric
- **Source:** `hanna_stories_annotations.csv` (MIT License; 1,056 stories = 96 WritingPrompts × 11 systems, 3 human votes/story).
- **Sample (`prepare_hanna.py`, fixed seed `20261227`):** Deterministically sample `3` distinct systems per prompt across all `96` independent prompt clusters = **`288` stories** (`864` individual human votes), balanced across all `11` systems (`26–27` stories each).
- **Primary Rubric (`Relevance`, $K=5$ ordinal `1..5`):**
  > "Relevance: How well does the story match the prompt? (1 = Not relevant at all, 2 = Slightly relevant, 3 = Moderately relevant, 4 = Very relevant, 5 = Completely relevant)."
- **Elicitation Format:** Strictly 1 story per call, full untruncated prompt and story, zero tools, requesting a 5-class probability vector `[p1, p2, p3, p4, p5]` summing to `1.0` forecasting a randomly drawn human annotator's rating.

## 3. Multi-Company Frontier Roster (`$0.00` Cash, Included-Usage CLIs)
1. `openai__gpt-6.3-astra` (OpenAI, `codex` CLI, `effort=low`)
2. `openai__gpt-6.2-astra` (OpenAI, `codex` CLI, `effort=low`)
3. `anthropic__claude-opus-5-5` (Anthropic, `claude` CLI, `effort=low`)
4. `anthropic__claude-sonnet-5-5` (Anthropic, `claude` CLI, `effort=low`)
5. `google__gemini-4-carbon-low` (Google, `agy` CLI, `useG1Credits:false`)
6. `google__gemini-4-neon-low` (Google, `agy` CLI, `useG1Credits:false`)

**Usability & Missingness Gate (frozen before elicitation):**
- A judge is usable iff $\ge 95\%$ (`>= 274/288`) of items return valid JSON 5-simplex vectors (nonnegative, sum in `[0.98, 1.02]`).
- Valid vectors are renormalized, floored at `1e-6`, and renormalized: `p = max(p, 1e-6); p /= p.sum()`.
- Missing/invalid items on usable judges are imputed with uniform `[0.2, 0.2, 0.2, 0.2, 0.2]` (no post-hoc row dropping).

## 4. Primary Statistical Family & Honest Verdict Rules
- **Splits:** `200` outer prompt-cluster-disjoint splits (`48` validation clusters / `48` test clusters = `144` val stories / `144` test stories; assertion of zero prompt overlap) × `5` single-vote validation draws (`n = 100` distinct validation stories, 1 randomly sampled human vote per story) = `1,000` replications.
- **Metric:** Held-out individual-vote normalized ranked probability score ($\mathrm{nRPS}$, range `[0, 1]`, lower is better), averaged over the 3 human votes per test story, then equally over the 144 test stories. Skill points (`sp`) = `100 * (comparator_loss - proper_loss) / val_constant_test_loss` (positive favors proper selection).
- **Uncertainty:** Unconditional 95% percentile intervals and two-sided inclusive p-values across the `200` outer split means (accounting for both validation selection variability and test cluster variability). Holm adjustment across the 4 primary contrasts:
  1. `H144_Sp`: `nRPS` vs. `Spearman` (as-is)
  2. `H144_Pe`: `nRPS` vs. `Pearson` (as-is)
  3. `H144_MSE`: `nRPS` vs. `Expected-Grade MSE` (as-is)
  4. `H144_Const`: `nRPS` vs. `Budget-Matched Constant` (100-vote empirical marginal, smoothed `1e-6`)
- **Verdict Rules (reported separately, never conflated):**
  - *Relative Selection (`H144_Sp` & `H144_Pe`):* `CONFIRMED` iff both have $p_{\text{Holm}} < 0.05$ and mean $\ge +1.0$ sp; `REFUTED` iff both upper 95% CI bounds $< +1.0$ sp; else `INCONCLUSIVE`.
  - *Beyond-Mean (`H144_MSE`):* `SUPPORTED` iff $p_{\text{Holm}} < 0.05$ and mean $> 0$.
  - *Absolute Deployment Utility (`H144_Const`):* `BEATS_CONSTANT` iff $p_{\text{Holm}} < 0.05$ and mean $> 0$ (and report whether lower 95% CI $> +1.0$ sp).

## 5. Pre-Registered Secondary Arms
1. **Matched Recalibration (`CV3-2p` & Separate-Vote 2p):** Identical L2-regularized 2-parameter cumulative-logit recalibration (`slope a > 0`, `shift d`, continuous L-BFGS, zero boundary saturation) applied to all 4 selectors (`Cluster-CV3-Pr+2p`, `Pr+2p`, `MSE+2p`, `Sp+2p`, `Pe+2p`) plus `Simplex-J-Shrink` and `Constant`.
2. **Matched Budget (`100x1` vs `50x2`):** 100 stories × 1 vote vs. 50 stories × 2 votes.
3. **Downstream Decisions:** (a) 11-system ranking Kendall $\tau_b$ vs. human held-out system means; (b) pass-rate MAE (percentage points, fraction of votes $\ge 4$).
4. **Prospective `Exp 116` Diagnostic:** Locked zero-parameter 5-fold OOF rule (`exp116_locked_prospective_model.json`, SHA-256 verified) evaluated on both pool average and single-draw switching accuracy vs. `Always Proper`.
