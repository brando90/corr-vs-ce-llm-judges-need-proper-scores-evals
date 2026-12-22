# Exp 109 CPU Preflight Audit: `artidoro/frank` CNN/DM Summary Factuality (12-21-2026)

**As of:** 12-21-2026 (local Mac CPU only, `$0.00`, zero model runs, zero GPU usage).
**Draft audited (untouched):** `DRAFT_REGISTRATION_109.md` (authored by `ub9sc`).
**Machine-readable receipt:** `results/preflight_audit_12-21-2026.json` (`2/2` `pytest` passing in `tests/test_preflight_exp109.py`).

## Verdict: `BLOCKERS_FOUND` (1 Minor Pre-Freeze Action Required: Exclude 3 Overlapping SummEval Articles)

All core data-availability, license, per-annotator, and sample-size feasibility gates in Sections 4, 6, and 10 of `DRAFT_REGISTRATION_109.md` **PASS** on `artidoro/frank` @ `80a88fb12cc0bfc17ff6ee2c5ebb0c4f4dd8a5f4`, with **one exact overlap catch**: `3` of `250` FRANK CNN/DM articles (`15` summaries) overlap `Exp 98` SummEval's `100` CNN/DM articles and must be excluded before freezing the manifest (leaving **`247` non-overlapping CNN/DM articles / `1,235` summaries**, still well above Section 6's `0.32 × N >= 150` floor at `395.2`).

## Gate-by-Gate Audit Table

| §10 Check | Measured Fact (`artidoro/frank` @ `80a88fb1`) | Gate Status |
|---|---|---|
| License (`§10.1`) | Repository `LICENSE` is MIT (`1,073` B, SHA-256 `3ac303fd...`); CNN/DM articles follow internal evaluation-only reuse (matching `Exp 98` Decision 3) | **PASS** |
| Pinned files (`§10.2`) | `human_annotations_sentence.json` (`9,943,311` B, SHA-256 `a17c6fb1...`, `2,246` records); `benchmark_data.json` (`7,824,473` B, SHA-256 `37b2871c...`, `2,246` records) | **PASS** |
| Per-annotator labels (`§4`, `§10.3`) | Released for `100%` of sentences (`4,942/4,942` across full FRANK = `3,915` CNN/DM + `1,027` XSum; all `3,915/3,915` CNN/DM sentences have exactly `3` individual keys: `annotator_0`, `annotator_1`, `annotator_2`); Section 4 majority-only stop rule does **NOT** trigger | **PASS** |
| Error typology & unit (`§4`, `§10.4`) | Sentence-level annotations across `9` tags (full-FRANK aggregate totals: `NoE` `8,962`, `EntE` `1,770`, `OutE` `1,610`, `CircE` `840`, `CorefE` `807`, `RelE` `730`, `GramE` `708`, `LinkE` `374`, `OtherE` `160`; `3,915` CNN/DM sentences). Disclose at future freeze that aggregate sentence-level tag counts were inspected in preflight (zero summary-level base rates or judge forecasts computed), and confirm whether `annotator_k` is the same rater across sentences of one summary | **PASS (confirm linking at freeze)** |
| CNN/DM counts & `§6` floor (`§6`, `§10.5`) | `k = 250` CNN/DM articles × `m = 5` systems (`bart`, `bert_sum`, `bus`, `pgn`, `s2s`) = `1,250` summaries (`375` `valid`, `875` `test`); `0.32 × 1,250 = 400.0 >= 150` (after excluding `3` SummEval overlap articles: `247` articles / `1,235` summaries -> `395.2 >= 150`; after reserving a `20%` pilot split of `49` articles: `198` analysis articles / `990` summaries -> `0.32 × 990 = 316.8 >= 150`) | **PASS** |
| Article-ID overlap (`§3`, `§10.6`) | **XSum:** `249/249` (`100%`) overlap `Exp 100` XSumFaith (`495` articles) -> validates excluding XSum. **CNN/DM:** **`3/250` articles overlap `Exp 98` SummEval** (`2c37d44d03ce2e91310339d884d33ee5aabf9abc`, `3ba3bde4a1440134bb38ec22ba50db59986b544c`, `6721edf88c95f480a4db2c63649dbb03736aeadf`) | **ACTION REQUIRED (drop 3 articles at freeze)** |
| Article text provenance (`§10.7`) | `250/250` CNN/DM records include full `article` text directly inside `human_annotations_sentence.json` and `benchmark_data.json` | **PASS** |

## Pre-Freeze Prescription
Before freezing `Exp 109` for a future SNAP GPU run:
1. Exclude the `3` SummEval-overlapping CNN/DM article hashes (`15` summaries), freezing the remaining `247` CNN/DM articles (`1,235` summaries; `5` systems/article).
2. Confirm per-summary `annotator_0/1/2` linkage across sentences and `GramE` handling (whether grammar-only errors count as factual or non-factual) in `artidoro/frank`'s paper/code before locking the binary summary-level `NoE` rule.
3. Complete the remaining non-data pre-freeze items (`§10.8` tokenizer preflight, `§10.9` exact GPU-hour ledgers, `§10.10` judge Hub creation dates, and `§10.11` explicit go + opposite-model-family review) before launching any SNAP GPU job.
4. No model inference or GPU compute was run in this preflight audit (`$0.00`).

## 79/1,250 Sentence-vs-Summary `Factuality` Edge-Case Audit (Resolved 12-22-2026)
- **Script & receipt:** `scripts/audit_frank_factuality_edge_cases.py` -> `results/frank_factuality_79_edge_cases_audit.json`.
- **Algebraic breakdown on all `1,250` FRANK CNN/DM summaries:**
  - Binary per-sentence majority (`NoE >= 2/3`) matches `human_annotations.json`'s `Factuality` column on **`1,171/1,250`** (`79` discrepancies).
  - **`61/79` (`77.2%`)** are exact 3-way 1-1-1 sentence ties where `annotator_0 == ['NoE']` and annotators 1 & 2 mark two distinct non-`NoE` error categories: `collections.Counter(tags).most_common(1)` insertion-order tie-breaking selects `annotator_0` (`'NoE'`, factual `1.0`), whereas binary `NoE >= 2/3` scores the sentence non-factual (`0.0`). Under `Counter.most_common(1)`, exact agreement rises to **`1,231/1,250`** (`98.5%`).
  - The remaining **`18/79`** (`22.8%`; plus `1` row `20b231e5.../bus` matched by binary majority but not `mc1`, for `19` total non-`mc1` rows across `12` articles) are upstream discrepancies between `human_annotations.json` (including its per-category columns such as `CorefE`/`Other`) and unweighted 3-annotator counts in `human_annotations_sentence.json`.
- **Impact on Exp 109:** **None.** Exp 109's canonical binary per-annotator vote rule reads `human_annotations_sentence.json` directly and never uses `human_annotations.json`'s `Factuality` column, so it is unaffected by `Counter.most_common(1)` tie-breaking.
