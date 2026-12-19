# Exp 99 PROTOCOL (12-19-2026): confirmatory H4 on Arena pairwise human preferences, three disjoint strata

Project "corr vs ce". This protocol is a **delta on Exp 98's PROTOCOL.md**: everything not changed below is inherited from Exp 98 sections 5 to 9 (judge pool, elicitation, 1e-6 floor, elicitation gate, pilot dominance gate, selector bootstrap, Holm family, decision rule, metric order RPS, CE, TVD, Spearman, Pearson). Exp 98 stays INCONCLUSIVE (3 of 6 tests passed Holm 0.05). **Exp 99 is its own study. Its verdict is never pooled with Exp 98's.**

## 1. Question

On human pairwise preferences with ties (Chatbot Arena battles), does choosing an as-is judge by minimum raw ranked probability score (RPS) at n = 100 singly rated pool tasks give lower held-out RPS regret than choosing it by maximum Spearman or maximum Pearson correlation? RPS is a proper scoring rule. Correlation is not. Exp 98 saw its weakest cells on the MT-Bench pairwise set (+2.53 and +1.74 RPS skill points, 64 groups, intervals covering zero). Exp 99 asks the same question with about 25 times as many groups per set.

**Concrete case.** Two judges read the same Arena battle (a user prompt and two model replies). Judge P says "left 0.5, tie 0.1, right 0.4"; judge Q says "left 0.9, tie 0.05, right 0.05". A human voted "right". RPS charges the full probability error; correlation only asks whether the ordering of judges' expected labels follows the humans'. We test whether the RPS-chosen judge is better on fresh battles than the correlation-chosen one.

**Hypothesis H4-Arena (alternative).** On each of the three strata, RPS selection has positive expected held-out RPS regret reduction relative to (a) maximum Spearman and (b) maximum Pearson. Null: zero difference; the opposite sign favors correlation. Practical-absence margin: +1 RPS skill point (design convention inherited from Exp 98 section 7).

## 2. Data (pinned, ungated)

- Release: `lmarena-ai/arena-human-preference-140k`, Hub revision `6322995ab34d7c2693e3f47dd13fa5caa0789a74` (Hub createdAt 2025-08-01). Licence per the card: user prompts CC-BY-4.0; model outputs governed by each provider's terms of use. The card was saved at `manifest/hf_card_arena-human-preference-140k_12-19-2026.md`. The gated release `lmsys/chatbot_arena_conversations` (2A in the draft) could not be downloaded with the machine's tokens (GatedRepoError); no terms were accepted; the ungated release (2B) is used, as the draft instructed.
- One row = one vote: `winner` in {model_a, model_b, tie, both_bad}, fields `id, model_a, model_b, winner, evaluation_order, conversation_a, conversation_b, language, conv_metadata` (checked in `manifest/lookup_fields_and_winners.py`). **There is exactly one human vote per battle**, so every test histogram is one-hot.
- Filters (metadata only, applied before any judge output; counts in `manifest/manifest_summary.json`): `evaluation_order == 1`; both conversations exactly [user, assistant]; `language == "en"`; text parts only; non-empty prompt and replies and the identical prompt in both; `model_a != model_b`; valid winner; `sum_assistant_a_tokens`, `sum_assistant_b_tokens` and `context_a_tokens` each at most 2,000 (the release's own counts). Result: 135,634 rows, 43,949 after the filters, **41,041 distinct prompts**.
- Dedup: group = SHA-256 of the normalized first user prompt (`exp99_lib.normalize_prompt`); one row per group, the one with the smallest SHA-256 of `exp99-dedup|<row id>`. A group is therefore one battle, and strata and halves cannot share a prompt.
- Sample: 6,000 groups, the smallest SHA-256 of `exp99-sample|<group_id>`; rank r goes to stratum `arena_s{(r mod 3) + 1}`: **2,000 groups per stratum**. The cap is cost, not data (stage 1 sample-size plan, `stage1_sample_size_plan/`).
- Pilot split per stratum: the first floor(20%) of groups by SHA-256 of `exp99-pilot|set|group_id`: **400 pilot + 1,600 analysis per stratum** (1,200 + 4,800 in total). Pilot ratings never enter confirmatory selector draws.
- Label encoding: left wins 0, tie 1, right wins 2. Left/right orientation by SHA-256 of `exp99-order|task_id` (even first byte: canonical order, the model with the smaller identifier on the left; odd: reversed). Every vote is remapped into this orientation. **`both_bad` and `tie` both map to 1** (registered; a descriptive secondary drops `both_bad` rows, section 6). Raw winner counts per stratum are in `manifest/manifest_summary.json` (both_bad 213 to 233, tie 303 to 321 per stratum).
- Judge-visible input: the user prompt and both replies only. Model names, the winner and all vote fields are rejected by `assert_judge_input_clean`.
- Pretraining exposure: the dataset's Hub creation date (2025-08-01) is after every judge's Hub creation date (latest: gemma-3, 2025-03-01; Hub API on 12-19-2026, saved in `manifest/judge_hub_created_12-19-2026.txt`). Direct exposure of these votes is therefore unlikely, but prompt text may recur in older Arena releases. Not excluded; reported as a risk. The human votes themselves are public, so blinding is procedural only.

## 3. Judges and prompts

- The seven Exp 98 judges at the Exp 98 pinned revisions (`pilot/model_pins.json`, byte-identical to Exp 98's file, sha256 in REGISTRATION.json): Llama-3.1-8B-Instruct, gemma-3-12b-it, Qwen2.5-7B-Instruct, Qwen2.5-1.5B-Instruct, Phi-3.5-mini-instruct, Mistral-7B-Instruct-v0.3, gemma-3-27b-it. Transformers bf16, one forward pass, next-token probabilities over label tokens "1", "2", "3", 1e-6 floor. Transformer judges only; no paid API.
- Prompt: Exp 98's `MTB_INSTR` byte for byte (its wording names no MT-Bench turn, category or reference answer), the conversations wrapped in `<conversation_with_assistant_A>` and `<conversation_with_assistant_B>` tags, and the suffix "Answer with a single digit (1, 2 or 3) and nothing else." Version `exp99-prompts-v1-frozen-2026-12-19`. Test `test_mtb_instr_is_exp98_text_byte_for_byte` checks the byte equality.
- Complete input, no truncation, 16,384-token cap. Tokenizer-only preflight on all 6,000 inputs for all seven tokenizers: every label has a candidate token and every prompt is under the cap (longest 8,884 tokens, Phi-3.5; means 1,500 to 1,900); `pilot/token_stats.json`.
- Elicitation gate: median candidate-token mass at least 0.5 on every stratum for every judge, else INCONCLUSIVE (readiness failure), no judge replaced.

## 4. Pilot and primary

1. **Pilot** (1,200 items x 7 judges): run the forecasts, then the dominance gate on the pilot only: 2,000 group-bootstrap draws, seed **20261398**; a stratum is DOMINATED if one judge is RPS-best, Spearman-best and Pearson-best in at least 90% of draws. The primary proceeds only if the pool is non-dominant on all three strata and the elicitation gate passes. Otherwise the verdict is INCONCLUSIVE and the primary is not run.
2. **Primary** (4,800 items x 7 judges): one pass, then the frozen analysis. Seed **20261399**, n = 100 distinct singly rated pool tasks, 1,000 group-bootstrap replicates x 50 group-disjoint splits, percentile 95% intervals, two-sided sign-tail bootstrap p with the +1 correction, **one Holm family of six** (3 strata x {Spearman, Pearson}), alpha 0.05, margin +1 RPS skill point.
3. **Decision rule (verbatim from Exp 98 section 8).** CONFIRMED: all six effects positive and Holm < 0.05. REFUTED (applied first): any effect negative and Holm-significant, or, for either comparator, all three upper 95% bounds below +1 point. INCONCLUSIVE: anything else, including failed readiness, a dominated pilot, missing results or fewer than 100 distinct pool tasks in any split. **INCONCLUSIVE stays INCONCLUSIVE: no rerun, no extra judges, no new strata, no changed margin after seeing output.**

## 5. Compute and stop rules

Included compute only. SNAP skampere GPUs, empty devices only, round-robin by idle device, one judge at a time. **Cap: 6 GPU-hours of measured wall time in total (pilot + primary + loads), no overage.** The launcher sums the measured `elapsed_s` of every judge run and passes the remainder as that judge's deadline. If the cap is reached before the 7 x 6,000 forecasts exist, the verdict is INCONCLUSIVE (partial forecasts kept, no judge dropped). Estimate from Exp 98's rate (25,004 forecasts in about 49 minutes on one H200): 42,000 forecasts in about 1.5 to 3 hours at Arena prompt lengths. No paid API, no cloud credit. Analysis is CPU only.

## 6. Reporting and secondaries (cannot rescue the primary)

- Metric order RPS, CE, TVD, Spearman, Pearson; raw metrics and selector regrets; uniform and pool base-rate forecasts; RPS skill against both for every stratum and judge (a "win" could again mean picking the least-bad judge).
- CE and TVD regrets of the same selected judges, each with its own Holm family of six. **Named prediction check:** Exp 98's MT-Bench TVD reversal (RPS picked Qwen2.5-7B, correlation picked gemma-3-12b): does the RPS-chosen and correlation-chosen judge disagree again on Arena?
- Descriptive secondary: the same analysis without the `both_bad` rows (id list hash recorded).
- No leave-one-vote-out reference exists (one vote per battle). TVD against a one-hot vote is biased as a distance to the latent human distribution; RPS against a single vote is still the expected-score target. Report both caveats.

## 7. Limits stated in advance

1. **Power.** The stage 1 plan sets 2,000 groups per stratum from a normal approximation to the Exp 98 intervals (planning figure, within a factor of about 1.5). A true effect at or below half the Exp 98 point estimates ends INCONCLUSIVE. The Exp 98 MT-Bench estimates were picked as weak cells, so they are likely inflated (winner's curse); a true effect near the +1 margin is plausible.
2. Pairwise preference is not an absolute grade; Arena voters are not MT-Bench's expert raters; votes carry rater noise that no leave-one-out reference can measure here.
3. The pilot gate is an estimate: dominance can reappear on the analysis half; report best-judge and selector shares after the single run without changing the verdict.
4. Model identities in the data are hidden from judges, but replies of famous models can be recognizable by style.
5. Hub-head revisions of judges are pinned; library versions are recorded, not pinned.

## 8. Differences from Exp 98 code (all tested)

`exp99_lib.py` (strata, Arena orientation and vote remap, normalization, sampling); `exp99_pilot_lib.py` (Arena render, hash over version, MTB_INSTR and labels; forbidden judge-input keys); `run_exp99*.py` (batch size 4 starting value; `--exclude-ids` descriptive secondary); `build_manifest99.py`. The Exp 98 verdict, Holm, gate and metric code is unchanged. Tests: `tests/test_exp99.py` (balanced strata, vote remap, orientation, no-leak render, go-note refusal, dry run, selftest) and `test_registration_is_frozen`.
