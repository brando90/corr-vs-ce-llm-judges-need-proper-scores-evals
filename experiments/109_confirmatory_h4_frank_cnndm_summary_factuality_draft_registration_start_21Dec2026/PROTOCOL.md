# Exp 109 PROTOCOL (12-21-2026): Confirmatory H4-FRANK + H4-FRANK-recal on FRANK CNN/DM Summary Factuality

**Provenance:** Derived faithfully from `DRAFT_REGISTRATION_109.md` (preserved untouched) and verified against `artidoro/frank` @ `80a88fb12cc0bfc17ff6ee2c5ebb0c4f4dd8a5f4` (`PREFLIGHT_AUDIT_12-21-2026.md`).

## 1. Research Question & Hypotheses
- **H4-FRANK (as-is):** On FRANK CNN/DM summaries (`K = 2`: `1 = not factual`, `2 = factual`), selecting an open-weight LLM judge by minimum single-rating normalized ranked probability score (`RPS`) at `n = 100` singly rated pool tasks gives positive expected held-out `RPS` regret reduction relative to (a) maximum Spearman and (b) maximum Pearson correlation.
- **H4-FRANK-recal (calibration-controlled, confirmatory):** The same comparison after each judge receives a one-parameter logit-intercept shift $d_j \in [-10, 10]$ fitted by maximum likelihood on the same `n = 100` drawn validation votes and applied to labeled and test forecasts.
- **Practical-absence margin:** `+1.0` RPS skill point.

## 2. Data, Overlap Exclusion, Encoding & Split (Frozen)
- **Source:** `artidoro/frank` @ `80a88fb12cc0bfc17ff6ee2c5ebb0c4f4dd8a5f4` (MIT license saved in `manifest/FRANK_LICENSE_MIT.txt`), CNN/DM half only (XSum excluded due to `249/249` overlap with Exp 100 XSumFaith).
- **SummEval overlap exclusion:** Exclude the `3` CNN/DM articles overlapping Exp 98 SummEval (`2c37d44d03ce2e91310339d884d33ee5aabf9abc`, `3ba3bde4a1440134bb38ec22ba50db59986b544c`, `6721edf88c95f480a4db2c63649dbb03736aeadf`), leaving **`247` unseen CNN/DM articles × `5` systems (`bart`, `bert_sum`, `bus`, `pgn`, `s2s`) = `1,235` summaries**.
- **Canonical binary per-annotator vote rule:** Follows `DRAFT_REGISTRATION_109.md` §4: annotator $a \in \{\text{annotator\_0}, \text{annotator\_1}, \text{annotator\_2}\}$ votes `1 = not factual` if $a$ marks any sentence of the summary with any error tag other than `NoE` (including `GramE`); otherwise $a$ votes `2 = factual`. A coded descriptive secondary (`--counts-key counts_ignore_grame`) additionally tests ignoring `GramE`-only errors, alongside `--secondary-unanimous`. **Caveat:** `human_annotations_sentence.json` uses per-sentence keys `annotator_0/1/2` (mean sentence binary majority-`NoE` matches `human_annotations.json`'s `Factuality` on `1,171/1,250` summaries; `results/frank_factuality_79_edge_cases_audit.json` proves `61/79` differences come from `Counter.most_common(1)` insertion-order tie-breaking on 1-1-1 ties where `annotator_0 == NoE` and `18/79` are upstream file disagreements across `12` articles; Exp 109 reads `human_annotations_sentence.json` directly so is unaffected); per-summary linkage of `annotator_k` across sentences is an inherited dataset assumption.
- **Pilot / Analysis split:** Unique CNN/DM article hashes sorted by ascending SHA-256 of `exp109-pilot|frank_cnndm|<article_hash>`: first `floor(0.20 × 247) = 49` articles (`245` summaries) = `pilot`; remaining **`198` articles (`990` summaries)** = `analysis`. Feasibility floor (`§6`): `0.32 × 990 = 316.8 >= 150` (**PASS**).
- **Privacy / non-redistribution:** Raw texts and per-item human votes stay outside Git (`/lfs/skampere2/0/brando9/exp109/private/`); Git tracks only `manifest/task_manifest.jsonl.gz` and `manifest/manifest_summary.json`.

## 3. Judges, Prompt & Statistical Decision Rule
- **Judges:** Exact 7 pinned open-weight models from Exp 98/99/100 (`pilot/model_pins.json`; Hub `last_modified` dates `2024-09-25` through `2025-12-10`, newer than FRANK 2021 — pretraining exposure not ruled out).
- **Prompt:** Byte-identical `SUM_INSTR` and `render_user_message` to Exp 100 (`exp109-prompts-v1-frozen-2026-12-21`), `bf16`, one forward pass, `1e-6` probability floor, `16,384`-token cap, `>= 0.5` median candidate-token mass gate. *(Note: the inherited Exp 100 `SUM_INSTR` wording refers to a "one-sentence summary" even though FRANK CNN/DM summaries are multi-sentence; preserved byte-for-byte per `DRAFT_REGISTRATION_109.md` §7.)*
- **Seeds & bootstrap:** Pilot dominance gate (`2,000` article draws, `90%` threshold, `seed = 20261490`). Primary confirmatory analysis (`seed = 20261491`, `n = 100`, `B = 1,000` article-bootstrap replicates × `50` article-disjoint splits).
- **Primary 4-test Holm family ($\alpha = 0.05$):** `{Spearman, Pearson} × {as-is, recalibrated}`:
  - **REFUTED** (checked first): any of the 4 effects is negative and Holm-significant, OR any of the 4 upper 95% bounds is `< +1.0` sp (turned into `INCONCLUSIVE` / `REFUTED-but-dominated` if full analysis split is `DOMINATED`).
  - **CONFIRMED:** all 4 effects positive and $p_{\text{Holm}} < 0.05$.
  - **INCONCLUSIVE:** all other outcomes (recording descriptive label `as-is-only` if both as-is tests pass Holm `< 0.05` while recalibrated does not).
- **Compute cap:** `1.5` GPU-hours (`5,400` s) on empty SNAP GPUs (`<= 1,000 MiB`, `0` compute apps), `$0.00` cash spend.
