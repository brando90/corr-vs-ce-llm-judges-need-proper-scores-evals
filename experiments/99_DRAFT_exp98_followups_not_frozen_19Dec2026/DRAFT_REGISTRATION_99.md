# DRAFT registration, Exp 99 (12-19-2026): NOT frozen, NOT registered, nothing run

Project "corr vs ce". Follow-up to Exp 98 (INCONCLUSIVE; 3 of 6 tests pass Holm 0.05). This file is a planning draft. It changes nothing in Exp 98, whose verdict stays INCONCLUSIVE (REVIEW_PRIMARY finding 9).
Written by claude-opus-5-5 (Claude Code harness, Stanford Claude plan) via the plan-rr router on skampere1, 12-19-2026; figures checked by ub9sc against exp98 REVIEW_PRIMARY, REGISTRATION and PROTOCOL.
Sources read: `ctx.md` only (exp98 REVIEW_PRIMARY, REGISTRATION, PROTOCOL). The dataset sizes and licences marked **VERIFIED** below were re-read from each source page on Sat 12-19-2026 at about 9:26 AM PST (links in the table). **Everything still marked UNVERIFIED comes from memory** (for example per-stratum or per-item vote counts, label vocabularies, field names, group counts after filtering).
Precondition: run REVIEW_PRIMARY next experiment 1 (CPU sample-size plan) first. It decides whether this run is worth doing and sets the group count. Every "N groups" below is a placeholder until then.

## 1. Candidate datasets

### Next experiment 2: more MT-Bench-type pairwise human-preference groups with ties

| | 2A `lmsys/chatbot_arena_conversations` (Hugging Face, gated) | 2B `lmarena-ai/arena-human-preference-100k` (or the later 140k release) |
|---|---|---|
| Size in groups | VERIFIED ([dataset card](https://huggingface.co/datasets/lmsys/chatbot_arena_conversations)): 33,000 cleaned conversations with pairwise human preferences, 20 models, votes from 13,383 users, collected April to June 2023. Group = conversation, deduplicated by normalized first-turn prompt hash. | VERIFIED ([dataset card](https://huggingface.co/datasets/lmarena-ai/arena-human-preference-100k)): 106,134 rows (about 100k battles; collection year UNVERIFIED). Same grouping. |
| Human votes per item | 1 per conversation (UNVERIFIED). Labels: model_a, model_b, tie, tie (bothbad). | 1 per battle (UNVERIFIED); same label set (UNVERIFIED). |
| Licence | VERIFIED (same card): user prompts CC-BY-4.0, model outputs CC-BY-NC-4.0. Users should also follow each model's terms of use. Whether the gated terms allow our use and storing derived forecasts is UNVERIFIED. | VERIFIED (same card): user prompts CC-BY-4.0; model outputs are governed by the terms of use of the respective model providers. |
| Fit to frozen encoding | Pairwise with ties, so it maps to the three labels (left 0, tie 1, right 2) using the SHA-256 orientation rule in PROTOCOL section 4. Proposed mapping: both tie labels go to label 1. `MTB_INSTR` could be reused verbatim if its wording does not depend on MT-Bench (turn number, category, reference answer). This is unchecked because I did not read `exp98_pilot_lib.py`. Seven pins and the pilot gate carry over. n = 100 is feasible because there are thousands of groups. | Same fit. Newer model pairs are closer in quality, so ties are more frequent. Overlap of its prompts with the judges' pretraining data, or with 2A, is UNVERIFIED. |

Backup if multiple votes per item turn out to matter more than group count: the AlpacaFarm human cross-annotations (`tatsu-lab/alpaca_eval`, about 650 instructions with about 4 votes each; whether ties are allowed and the licence are both UNVERIFIED).

### Next experiment 3: a second summary-consistency set with at least 3 ratings per summary

| | 3A XSumFaith (`google-research-datasets/xsum_hallucination_annotations`, GitHub) | 3B FRANK (`artidoro/frank`, GitHub) |
|---|---|---|
| Size in groups | VERIFIED ([repo](https://github.com/google-research-datasets/xsum_hallucination_annotations)): 500 x 5 document-system pairs (500 articles x 5 systems, so 2,500 summaries). Group = article, 5 times SummEval's 100. | VERIFIED ([repo](https://github.com/artidoro/frank)): 2,250 annotated model outputs from 9 models on 2 datasets (CNN/DM and XSum). Validation split: 671 summaries from 149 articles; test split: 1,575 summaries from 350 articles. Total article count UNVERIFIED. |
| Human votes per item | VERIFIED (same repo): 3 crowdsourced judgements for each of the 500 x 5 document-system pairs; raters annotate unsupported spans. | 3 annotators per summary sentence (UNVERIFIED), annotating error categories. |
| Licence | VERIFIED (same repo): CC BY 4.0. Rights to the underlying BBC article text are a separate question, UNVERIFIED. | VERIFIED (same repo): MIT license. Rights to the underlying CNN/DM and XSum article text are UNVERIFIED. |
| Fit to frozen encoding | **Partial.** The ratings are not 1-5 Likert, so frozen `SUM_INSTR` (5 labels) cannot be reused. A new label set (for example 2 labels: faithful or not, one per rater) and a new prompt would need registering. The seven pins, pilot gate and n = 100 carry over. | **Partial.** A summary-level label has to be derived from sentence-level labels (for example the number of erroneous sentences, binned). The derivation must be frozen before outputs. A new prompt is needed. |

Both 3A and 3B were generated by 2019-2020-era summarizers, not modern chat LLMs (the same caveat as SummEval in PROTOCOL section 3). The review expects a small effect here, because Pearson already picks the RPS-best judge in 87% of draws.

## 2. Chosen candidate: 2A (Chatbot Arena conversations)

Why 2A: it is the only option that may keep the frozen three-label `MTB_INSTR` encoding unchanged. It targets the weakest Exp 98 cells (MT-Spearman +2.53, MT-Pearson +1.74, Holm p 0.7433), and its group count is not capped at 80 the way MT-Bench is. Both 3A and 3B would need a new prompt, so they are riskier as a "smallest next step". If the licence check for 2A fails, use 2B without changing anything else.

### 2.1 Hypotheses
- **H4-Arena (alternative):** on Arena pairwise preferences, choosing a judge by minimum raw RPS on n = 100 singly rated pool tasks gives positive expected held-out raw-RPS regret reduction relative to (a) maximum Spearman and (b) maximum Pearson. The null is zero; the opposite sign favors correlation.
- **Practical-absence margin:** +1 RPS skill point (inherited convention, PROTOCOL section 7).
- **Secondary (cannot rescue the primary):** CE and TVD regrets of the same selected judges, each in its own six-test Holm family. Exp 98's MT-Bench TVD reversal (RPS picked Qwen2.5-7B, correlation picked gemma-3-12b) is a named prediction to check: does it replicate?

### 2.2 Sets and the six-test Holm family
- Freeze the filters before outputs, using metadata only: single-turn conversations, the release's English language field, and no rows flagged by the release's moderation field. Exact field names are UNVERIFIED.
- Split the deduplicated groups into three disjoint **strata** S1, S2, S3, assigned by `SHA-256("exp99-stratum|" + group_id) mod 3`. Then draw the pilot (first 20% of each stratum, by `exp99-pilot` hash) and the analysis split, as in PROTOCOL section 4.
- **One Holm family of six:** {Spearman, Pearson} x {S1, S2, S3}, alpha 0.05. This keeps the Exp 98 shape, so `run_exp98.py` runs with a `SETS` override and no new verdict code. It also turns the rule into an internal triple replication.
- Cost of this choice: each test has a third of the groups. **Design option, not a question:** a single stratum with a two-test family gives more power but a weaker replication claim. The draft defaults to the six-test family.

### 2.3 Decision rule (same as Exp 98, PROTOCOL section 8)
- **CONFIRMED:** all six effects are positive and Holm < 0.05.
- **REFUTED:** any effect is negative and Holm-significant, OR, for either comparator, all three upper 95% bounds are below +1 RPS skill point. Apply REFUTED before CONFIRMED.
- **INCONCLUSIVE:** anything else, including a failed readiness check, a dominated pilot on any stratum (one judge best on RPS, Spearman and Pearson in at least 90% of 2,000 draws), or a pool half with fewer than 100 distinct tasks.
- Report per-comparator labels the same way. The headline uses only these three outcomes. Exp 98 is not pooled into this verdict.

### 2.4 Sample-size rationale (winner's-curse caution)
- The Exp 98 MT-Bench point estimates (+2.53 and +1.74; intervals [-2.34, 8.38] and [-1.98, 6.15]) come from 64 groups. They were selected as a cell worth following up, so they are likely inflated. Plan for a true effect of about +1 point, near the margin, not +2.
- Bootstrap floor: with 1,000 replicates the smallest raw p is 2/1001, about 0.002, and the smallest Holm p in a family of six is about 0.012. That floor is not limiting, but more replicates would not add power. Power comes from more groups.
- Placeholder: **N = 1,000 groups per stratum (3,000 in total) is UNVERIFIED.** Replace it with the count from next experiment 1, scaled to Arena's variance. Next experiment 1 resamples MT-Bench, so it is a proxy only. If that plan says the count needed for +1 at Holm 0.05 exceeds the clean data available, do not run.
- n = 100 labeled pool tasks stays fixed (it is the deployment budget being studied). More groups make the test-half risk more precise. They do not change the selector's labelled-task budget.

### 2.5 Pins and settings reused from Exp 98 (no edits)
- The seven judges and revisions in `pilot/model_pins.json`, unchanged. `MTB_INSTR` and the answer suffixes at version `exp98-prompts-v1-frozen-2026-12-15`, **only if** a human confirms the wording is not specific to MT-Bench. Otherwise this needs a new prompt registration and the draft loses its main advantage.
- Transformers bf16, one forward pass, label-token probabilities, 1e-6 floor, candidate-mass gate (median at least 0.5), 16,384-token cap with no truncation (stop if it is exceeded).
- New seeds (proposed 20261398 for the pilot, 20261399 for the primary). 1,000 replicates x 50 splits; one random vote per labeled task; equal task weights; metric order RPS, CE, TVD, Spearman, Pearson.
- Add the leave-one-vote-out references that Exp 98 skipped (review finding 6), where at least 2 votes exist (probably few rows).

### 2.6 GPU-hours estimate (UNVERIFIED, scaled from Exp 98)
- Exp 98: 25,004 forecasts took about 49 min on one H200, about 0.12 s per forecast at Exp 98 prompt lengths.
- Placeholder run: 3,000 conversations x 7 judges = 21,000 forecasts, so about 41 min if Arena texts are as long as Exp 98's. Arena outputs can be longer, so budget 1-3 H200-hours (the review's range). Cap at 6 GPU-hours (proposed); if the cap is hit, record INCONCLUSIVE.
- Analysis: Exp 98's estimate was about 11 ms per split on one CPU core, so 150,000 splits take about 28 min serially. $0, idle SNAP, no paid keys.

### 2.7 What could go wrong
1. Single votes: test histograms are one-hot, so TVD is biased. RPS against a single vote is still a valid target, but the test is noisier per task.
2. The pilot gate fails because one judge dominates on one stratum, giving INCONCLUSIVE with no rescue.
3. Below-base-rate judges (review finding 4): on MT-Bench the best judge only tied uniform. A "win" could again mean picking the least-bad judge. Report RPS against uniform and base rate for every stratum.
4. Pretraining exposure: Arena 2023 conversations may be in the judges' training data (Qwen2.5 and gemma-3 came out later).
5. The licence forbids the intended use, or gated access is refused, which is a readiness failure. Fall back to 2B under a new draft.
6. `MTB_INSTR` mentions turns, reference answers or MT-Bench categories, which would break verbatim reuse.
7. Duplicate or near-duplicate prompts leak across strata or halves if deduplication is weak. Pre-register the normalization function.
8. Arena users are a different population from MT-Bench's expert raters, so generalization to "MT-Bench-type" is limited.
9. Splitting into strata lowers per-test power. A true +1 effect may end INCONCLUSIVE again. Say so in advance.

## 3. Facts a person must verify before launch
1. Terms of `lmsys/chatbot_arena_conversations`: the licence is VERIFIED (prompts CC-BY-4.0, outputs CC-BY-NC-4.0, 12-19-2026). Still to check: the gated terms of use, and whether research use and storing derived forecasts are allowed.
2. Same terms check for `lmarena-ai/arena-human-preference-100k` / `-140k` (fallback 2B): the licence is VERIFIED for the 100k release (prompts CC-BY-4.0, outputs under each provider's terms, 12-19-2026), so check each provider's terms. The 140k release was not opened.
3. Row count is VERIFIED from the cards (33,000 and 106,134). Still to check: the number of unique first-turn prompts after the frozen normalization, and the count left after the single-turn, English and moderation filters.
4. Votes per conversation: confirm it is 1, or count multiplicity (rows sharing a conversation_id or prompt).
5. The winner label vocabulary (exact strings for tie and tie (bothbad)) and the names of the language and moderation fields.
6. The download link and a pinned Hub revision hash for the chosen release; record its sha256.
7. The full text of `MTB_INSTR` in `exp98_pilot_lib.py`: does it apply to Arena without edits?
8. Whether the SNAP Hugging Face token can access the gated dataset and the three gated judges (Llama-3.1-8B, gemma-3-12b, gemma-3-27b).
9. Token lengths: the share of filtered conversations over 16,384 tokens for each judge's tokenizer.
10. That next experiment 1 has run and produced a group count for a +1-point effect; replace the N = 1,000 placeholder.
11. For 3A and 3B (if pursued later): sizes and the 3A/3B licences are VERIFIED above (12-19-2026). Still to check: the 3B annotators per sentence, label format, total 3B article count, article-text rights and the download URL.
12. The backup AlpacaFarm cross-annotations: votes per item, whether ties are allowed, and the licence.
