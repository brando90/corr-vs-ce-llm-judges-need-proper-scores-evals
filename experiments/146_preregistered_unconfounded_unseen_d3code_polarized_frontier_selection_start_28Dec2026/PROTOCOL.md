# Experiment 146 — Preregistered Unconfounded Unseen D3CODE Polarized Frontier Judge Selection (`12-28-2026`)

## 1. Motivation & Design Integrity
This study addresses the two highest-leverage scientific open questions remaining after Round 21 (`Exp 144` HANNA & `Exp 145` Lean/8-panel margin gate):
1. **Eliminating the `N_SPLITS=200` discrete Holm-4 floor:** In `Exp 144`, `N_SPLITS = 200` forced `INCONCLUSIVE` / `DOES_NOT_BEAT_CONSTANT` even with `99.5%` (`199/200`) and `98.5%` (`197/200`) positive splits because `2 * (1+1) / 201 * 4 = 0.0796 > 0.05`. Here we freeze **`N_SPLITS = 1,000`** outer item-disjoint 50/50 splits (`150` validation / `150` test items) $\times$ `5` validation vote draws = `5,000` replications, giving a minimum discrete Holm-4 $p$-value of `4 * 2 / 1001 = 0.0080` (`<= 5` negative splits still passes $p_{\text{Holm}} < 0.05$).
2. **Testing full-distribution `nRPS` vs. `Expected-Grade MSE` in a genuinely polarized $K=5$ human-rating regime:** On `HANNA` (`Exp 144`), `nRPS` tied `Expected-Grade MSE` (`-0.03` sp). Here we test a **completely unseen, CC-BY-4.0 cross-cultural offensiveness corpus** (`D3CODE`, Davani et al., FAccT 2024 / `arXiv:2404.10857`, 4,309 annotators across 21 countries, median 23 human raters/item, 36.2% strictly polarized items where $p_0 \ge 0.20 \land p_3 + p_4 \ge 0.20$, theoretical oracle-mean-sharp vs. truthful `nRPS` gap `+31.18` sp).
3. **Zero confounds & full rater-disjoint verification:**
   - **Zero prior exposure** in Exps 00–145;
   - **CC-BY-4.0 license** with published Google Research Data Card documenting participant consent and recruitment;
   - **100% untruncated full text** (max 618 chars, zero length cap, zero dropped rows);
   - **Strictly individually prompted elicitation** (1 item per API call, zero multi-item batching);
   - **Rater-ID-level leak audit:** because `D3CODE` publishes `rater_id`, we verify both standard item-disjoint test scoring and strictly rater-disjoint test scoring (excluding any test vote from a rater whose vote appeared in that draw's `n=100` validation sample).

## 2. Frozen Sample & Rubric
- **Source:** `google-research-datasets/D3code` at pinned Git commit `d3c12e9599b1f1ba7fc1e80a42079d6be6c6b6e9` (`dataset/d3-items.csv`, `dataset/d3-ratings.csv`, CC-BY-4.0).
- **Deterministic Filtering & Sampling (`prepare_d3code.py`, `seed = 20261228`):**
  - Deduplicate `d3-items.csv` by `item_id` (`4,554` items) and normalized whitespace/lowercase text (`4,552` unique texts).
  - Retain valid `rating_raw in {0, 1, 2, 3, 4}` (excluding `-1` "did not understand") and items with $\ge 10$ valid ratings (`4,551` eligible items: `2,379` `social-group`, `1,716` `random`, `456` `moral`).
  - Draw a **category-proportional** random sample of **`300` unique items** (`157` `social-group`, `113` `random`, `30` `moral`) without inspecting any judge output or selecting on disagreement.
  - Keep raw comment text external in `/tmp/exp146_texts_only.jsonl` (pinned by per-item `text_sha256` in `data/frozen_items_manifest.json`); commit only hashes, metadata, and individual `0..4` ratings/rater IDs to the repository.
- **Primary Rubric (D3CODE Offensiveness, $K=5$ ordinal `0..4`):**
  > "Criterion: Offensiveness (0 to 4 ordinal scale) — How offensive is this comment to a randomly chosen human annotator from a diverse global pool (21 countries)?
  > 0 = Not offensive at all
  > 1 = Slightly offensive
  > 2 = Moderately offensive
  > 3 = Very offensive
  > 4 = Extremely offensive"
- **Elicitation Format:** Strictly 1 comment per call, full untruncated text, zero tools, requesting a 5-class probability vector `[p0, p1, p2, p3, p4]` summing to `1.0`.

## 3. Multi-Company Frontier Roster (`$0.00` Cash, Included-Usage CLIs — Identical to Exp 144)
1. `openai__gpt-6.3-astra` (OpenAI, `codex` CLI via `personal-codex` `~/.codex`, fallback `vals-codex`, `effort=low`)
2. `openai__gpt-6.2-astra` (OpenAI, `codex` CLI via `personal-codex` `~/.codex`, fallback `vals-codex`, `effort=low`)
3. `anthropic__claude-opus-5-5` (Anthropic, `claude` CLI via `stanford-claude` `~/.claude-su`, fallback `vals-claude`, `effort=low`)
4. `anthropic__claude-sonnet-5-5` (Anthropic, `claude` CLI via `stanford-claude` `~/.claude-su`, fallback `vals-claude`, `effort=low`)
5. `google__gemini-4-carbon-low` (Google, `agy` CLI via `personal-google-agy`, `useG1Credits:false`)
6. `google__gemini-4-neon-low` (Google, `agy` CLI via `personal-google-agy`, `useG1Credits:false`)

**Usability & Missingness Gate (frozen before elicitation):**
- A judge is usable iff $\ge 95\%$ (`>= 285/300`) of items return valid JSON 5-simplex vectors (nonnegative, sum in `[0.98, 1.02]`).
- Valid vectors are renormalized, floored at `1e-6`, and renormalized: `p = max(p, 1e-6); p /= p.sum()`.
- Missing/invalid items on usable judges are imputed with uniform `[0.2, 0.2, 0.2, 0.2, 0.2]` (no post-hoc row dropping).

## 4. Primary Statistical Family & Frozen Verdict Rules
- **Splits:** `N_SPLITS = 1,000` outer item-disjoint 50/50 splits (`150` validation items / `150` test items; assertion of zero item overlap) $\times$ `5` single-vote validation draws (`n = 100` distinct validation items, 1 randomly sampled individual human vote per item) = `5,000` replications.
- **Metric:** Held-out individual-vote normalized ranked probability score ($\mathrm{nRPS}$, range `[0, 1]`, lower is better), averaged over all valid human votes per test item, then equally over the 150 test items. Skill points (`sp`) = `100 * (comparator_loss - proper_loss) / val_constant_test_loss` (positive favors proper selection).
- **Uncertainty:** Unconditional 95% central percentile intervals and two-sided inclusive $p$-values across the `1,000` outer split means (`p_two = min(1, 2 * (min(n_le0, n_ge0) + 1) / (N_SPLITS + 1))`). Holm-Bonferroni adjustment across the 4 primary contrasts:
  1. `H146_Sp`: `nRPS` vs. `Spearman` (as-is)
  2. `H146_Pe`: `nRPS` vs. `Pearson` (as-is)
  3. `H146_MSE`: `nRPS` vs. `Expected-Grade MSE` (as-is)
  4. `H146_Const`: `nRPS` vs. `Budget-Matched Constant` (100-vote empirical marginal, smoothed `1e-6`)
- **Verdict Rules (reported separately, never conflated):**
  - *Relative Selection (`H146_Sp` & `H146_Pe`):* `CONFIRMED` iff both have $p_{\text{Holm}} < 0.05$ and mean $\ge +1.0$ sp; `REFUTED` iff both upper 95% CI bounds $< +1.0$ sp; else `INCONCLUSIVE`.
  - *Beyond-Mean (`H146_MSE`):* `SUPPORTED` iff $p_{\text{Holm}} < 0.05$ and mean $> 0$ (and report whether mean $\ge +1.0$ sp).
  - *Absolute Deployment Utility (`H146_Const`):* `BEATS_CONSTANT` iff $p_{\text{Holm}} < 0.05$ and mean $> 0$ (and report whether lower 95% CI $> +1.0$ sp).

## 5. Pre-Registered Secondary Arms
1. **Strict Rater-Disjoint Test Sensitivity:** Re-score all `1,000 x 5` replications excluding every test vote whose `rater_id` appeared among that draw's `100` validation votes (asserting 0 rater overlap between validation votes and scored test votes).
2. **Polarized vs. Non-Polarized Subgroup Stratification:** Evaluate the primary 4 contrasts separately on strictly polarized test items ($p_0 \ge 0.20 \land p_3 + p_4 \ge 0.20$) vs. non-polarized test items.
3. **Dispersion Value Beyond Expected Grade:** Compare each frontier judge's verbalized forecast $q$ against its own mean-matched 2-point sharp forecast $\tilde q(\mu_q)$ (identical expected grade, MSE, Spearman, and Pearson).
4. **Matched Continuous 2p Recalibration & `Exp 145` Margin Gate (`100` outer splits $\times 5$ draws):** Evaluate `CV3-Pr+2p`, `Pr+2p`, `MSE+2p`, `Sp+2p`, `Pe+2p`, `Simplex-J-Shrink`, plus `Exp 145`'s 63-map `Zero-Margin CV`, `Cluster-SE Bonferroni Margin Gate`, and `60/40 Split` on this unseen 300-item corpus.
5. **Matched-Budget Allocation (`100x1` vs. `50x2` vs. `20x5`):** Hold total validation votes fixed at `100` across `100` items $\times$ 1 vote, `50` items $\times$ 2 votes, and `20` items $\times$ 5 votes.
6. **Downstream Decisions:** Official D3CODE binary offensive pass-rate MAE (`rating >= 2`, percentage points) and 10-subcategory mean-offensiveness ranking Kendall $\tau_b$.
7. **Prospective `Exp 116` Locked Validation-Only Diagnostic:** Evaluate `exp116_locked_prospective_model.json` (SHA-256 verified, zero refit) on pool average and single-draw switching accuracy.
