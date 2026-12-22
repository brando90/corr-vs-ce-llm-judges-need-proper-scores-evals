# Exp 112 PROTOCOL (PREREGISTERED BEFORE ANY FORECAST): Multi-Frontier (3-Company) & Above-Base-Rate Model-Output Selection on HelpSteer2

**Date:** 12-21-2026
**Status:** Frozen prior to any HelpSteer2 model call (`$0.00` cash API spend, `0` Cursor credits, subscription CLIs only).

## 1. Research Question & Motivation
In `Exp 98` (`HelpSteer2`, `N = 832` analysis responses), all 7 open-weight judges sat at or below the human base rate (`nRPS` skill $\le 0$), and in `Exp 111` (`CodeSpec-A`/`CodeSpec-B`), the `Frontier-4` pool had only `T = 20–45` task clusters. Exp 112 tests whether selecting an as-is LLM judge by single-rating normalized ranked probability score (`nRPS`) reduces held-out `nRPS` regret relative to Spearman and Pearson correlation across a **homogeneous-elicitation, 6-judge, 3-company frontier pool** on a well-powered (**`T = 240` prompt clusters**, **`N = 480` LLM responses**, **`K = 5`** ordinal grades `0..4`) model-output benchmark (`nvidia/HelpSteer2`, `Exp 98` analysis split).

## 2. Dataset & Frozen Sample
- **Source:** `nvidia/HelpSteer2` @ `990b2711a36180dd19d9c94b8627844866f8982a` (`validation.jsonl.gz` SHA-256 `610eeb52...`, `disagreements/disagreements.jsonl.gz` SHA-256 `53435e0e...`, CC-BY-4.0), restricted strictly to `Exp 98`'s `analysis` split (`416` prompts / `832` responses).
- **Sample:** Deterministic draw of `T = 240` prompt clusters (`N = 480` prompt-response pairs, 2 responses/prompt) via `numpy.random.default_rng(20261221)` over sorted `group_id`s (`manifest/exp112_sample_manifest.json`). Raw texts are fetched ephemerally to `/tmp/exp112_hs2_raw/` and never committed to git (matching `Exp 98` Decision 3).
- **Target:** Individual human helpfulness rating on `0..4` (`0 = not helpful`, `1 = slightly helpful`, `2 = somewhat helpful`, `3 = mostly helpful`, `4 = very helpful`), with equal task weight.

## 3. Fixed 6-Judge Multi-Company Frontier Pool (Homogeneous Verbalized Elicitation)
All `6` judges use the **exact same verbalized crowd-annotator probability-simplex JSON prompt** (`24` items/call = `20` calls/judge, `0` tools, `0` human labels in prompts, `$0.00` cash spend):
1. **OpenAI (`vals-codex`):** `gpt-6.3-astra` (`reasoning_effort=low`)
2. **OpenAI (`vals-codex`):** `gpt-6.2-astra` (`reasoning_effort=low`)
3. **Anthropic (`stanford-claude`):** `claude-opus-5-5` (`effort=low`)
4. **Anthropic (`stanford-claude`):** `claude-sonnet-5-5` (`effort=low`)
5. **Google (`personal-google-agy`, `useG1Credits:false`):** `gemini-4-carbon-low`
6. **Google (`personal-google-agy`, `useG1Credits:false`):** `gemini-4-neon-low`

- **Usability gate:** Valid simplex = length `5`, finite non-negative floats, `0.98 <= sum(p) <= 1.02`, normalized to sum `1` with `1e-6` floor (`Exp 94`/`98`). At most `1` retry for missing/invalid IDs. A judge passes if `>= 95%` (`>= 456/480`) items are valid; residual invalid items are imputed uniform and counted. Judges failing `< 95%` are excluded before inspecting labels; primary analysis requires `>= 3` companies and `>= 4` usable frontier judges.

## 4. Statistical Procedure, Primary Estimand, and Decision Rule
- **Outer prompt-cluster bootstrap:** `B = 1,000` outer prompt-cluster bootstrap replicates (`seed = 202612112`) × `50` random `50/50` prompt-cluster-disjoint splits (`assert len(np.intersect1d(val_g, test_g)) == 0`).
- **Primary budget:** `n = 100` distinct singly-rated validation responses (`1` random human vote drawn per response). Secondary budgets: `n = 25` and `n = 200`.
- **Selectors:** Minimum validation single-rating `nRPS` vs maximum Spearman $\rho$ vs maximum Pearson $r$ (expected grade $\sum_{k=0}^4 k p_k$ vs single validation vote; uniform random tie-breaking within `1e-12`).
- **Primary estimand:** Held-out test `nRPS` regret (in skill points `×100`, normalized by the validation-half human base-rate test `nRPS`, matching `Exp 94`/`96`/`98`) of correlation-selected minus `nRPS`-selected judge (positive favors `nRPS`). Secondary outcomes on the same selections: `CE` regret (nats) and `TVD` regret (`×100`).
- **Prespecified secondary arm (leak-free `val_skill > 0`):** Within each validation draw, restrict selection to judges whose validation single-rating `nRPS` strictly beats the validation-draw empirical marginal base rate (`fallback` to full pool if `< 2` judges pass, reporting exact fallback rate).
- **Dominance diagnostic:** `Exp 98` §6 joint-best share across `2,000` prompt-cluster bootstrap draws (reported transparently alongside full-pool selection).
- **Primary 3-bin decision rule (`n = 100`, two-sided Holm across `{Spearman, Pearson}` at $\alpha = 0.05$, `(count+1)/(B+1)` floor):**
  - **REFUTED** (checked first): either comparator is negative with $p_{\text{Holm}} < 0.05$, OR both 95% CI upper bounds are `< +1.0` skill point.
  - **CONFIRMED:** both comparators are positive with $p_{\text{Holm}} < 0.05$.
  - **INCONCLUSIVE:** all other outcomes (including frontier dominance ceiling or underpowered null).
