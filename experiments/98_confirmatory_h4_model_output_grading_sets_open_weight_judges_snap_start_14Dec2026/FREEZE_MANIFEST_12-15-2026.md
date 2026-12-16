# Exp 98 FREEZE MANIFEST (data and decisions), 15 Dec 2026

**What this is.** The dated freeze note that PROTOCOL.md (draft v0, commit 76ae6ea) and REVIEW.md (commit d9779ae) required before any run. It freezes the data manifest and settles the review's four open calls. It does NOT authorize or contain any model run.
**Scope of Brando's go (Dec 14/15):** data fetch and a frozen manifest only. CPU only, no model runs, no paid API keys, overage or credits, licenses checked. A full run (pilot or primary) needs a separate go from Brando.
**Prepared by:** ub9sc ("ultimate brando9 scalable coworker", the assistant ultimate_brando9 working for Brando Miranda), executed by Claude Code (claude-sonnet-5-5). Base: main at b6eb234 (paper draft v2.1); protocol draft v0 76ae6ea; review d9779ae.
**Metric order everywhere:** RPS (ranked probability score), CE (cross-entropy), TVD (total variation distance); Spearman and Pearson are secondary diagnostics.

## 1. What is frozen as of this note, and what is not

| Frozen now | Not frozen (a real run still needs it) |
|---|---|
| Three sets and their task lists: 4,452 tasks (`manifest/task_manifest.jsonl.gz`, sha256 in `manifest/data_manifest.json`) | Judge prompt templates and the exact rubric wording shown to the judges (HelpSteer2 level descriptions live in the paper appendix, not in the card) |
| Source files, revisions, sizes, sha256 (section 3) | Weight and tokenizer revisions of the seven judges; gated-model access; 16k-context memory check |
| Pilot/analysis split by source group (section 4) and the MT-Bench left/right rule | Label-token extraction check per judge (single-token digit variants) and the one-task-per-set trace |
| Dominance gate: 2,000 group-bootstrap draws, seed 20261298, 90% joint-best, all three sets (decision 1) | The Exp 98 runner `run_exp98.py` (loader with real group ids, CE postprocessor, three-bin verdict wiring); only its pure functions and the override mechanics are tested |
| Scope of SummEval and the wording rule (decision 2) | Registration hash of protocol + code + prompts + model pins, made BEFORE any forecast |
| Data-use rules and license findings (decision 3, section 3) | A GPU allocation (SNAP, Stanford Network Analysis Project, skampere) and the connection rule for it |
| Wrapper tests: 34 pass (decision 4, section 6) | Serial-versus-multiprocessing equality on the real loader; repeat of the tests twice with saved logs on the final runner |

The seven-judge pool, H4 (hypothesis 4: RPS selection beats correlation selection), estimand, Holm family of six, three-bin verdict and resource caps are as written in PROTOCOL.md v0 section 5 to 10 and are unchanged here.

## 2. The four settled decisions

**Decision 1: the 90% pilot dominance gate. DEFAULT: keep it exactly as drafted (90% of 2,000 joint draws, all three sets must be non-dominant, no pool pruning). A stop is an acceptable outcome and is reported as INCONCLUSIVE (dominant pool), never as REFUTED.**
Evidence gathered now (CPU, existing data, no model call): `gate_calibration/gate_on_exp94_forecasts.json` applies the gate to Exp 94's frozen forecasts, which use the same seven judges on four other rating sets.
- On the four full sets (720 to 4,087 tasks) the gate says NON-DOMINANT every time. The joint share of the top judge is 0.00 on Humicroedit, SBIC and DynaSent round 1, and 0.452 on DynaSent round 2 (gemma-3-27b). One judge is RPS-best in 100% of draws on three of the sets, but it is never also Spearman-best and Pearson-best.
- On 80 random pilot-sized subsamples (20 per set, 250 tasks each) the gate tripped 0 of 80 times. Largest top-judge joint share: DynaSent round 2 0.64, DynaSent round 1 0.43, SBIC 0.29, Humicroedit 0.08.
Reading: on data where this pool is known to be non-dominated, the 90% line is far from being hit (max 0.64), so a lower line would give the same answers there and nothing is gained by changing it; the threshold is not validated beyond that. Caveats: Exp 94 sets are not the Exp 98 sets; the 80 subsamples overlap within a set; with only 16 MT-Bench and 20 SummEval pilot groups the group bootstrap makes winners noisier, which lowers joint shares and makes a stop less likely, not more. SummEval consistency is heavily skewed (4,168 of 4,800 expert votes are grade 5, 86.8%), so base-rate-like forecasts will be hard to beat there; that is a risk to the effect, not to the gate.
If the gate does stop Exp 98 on a set, the follow-up is a new registered experiment with a different pool, not a relaxed threshold under Exp 98 (unchanged from PROTOCOL section 6).

**Decision 2: SummEval scope. DEFAULT: keep SummEval; the experiment's scope is "raters grade model outputs", not "modern chat-LLM outputs".** Rationale: replacing a set after seeing its labels' properties is the silent swap the protocol forbids, and no better-documented third set with raw multi-rater votes was identified in this job. Rules that go with it: (a) every sentence about the three sets says "model-output grading" and describes SummEval as 16 older summarization systems released before 2021 (not chat LLMs); (b) HelpSteer2 responses come from ten in-house LLMs (card, none from proprietary providers) and MT-Bench answers from six 2023 chat models, so the two chat-LLM sets are described as such; (c) a pre-declared DESCRIPTIVE table repeats the selector comparison on HelpSteer2 and MT-Bench only; it carries no verdict, no Holm family and cannot rescue or sink the primary result; (d) if Brando wants a strict chat-LLM-only claim, that is a different experiment and a different registration.

**Decision 3: data fetch and licenses. DEFAULT: proceed; all pinned files fetched and hash-verified (section 3). Use is internal research evaluation; raw text and raw rating files are not committed or redistributed.** The repository is public, so the committed manifest holds task ids, source-group ids, split, vote counts (HelpSteer2, MT-Bench) and sha256 of texts only. For SummEval, whose annotation file carries no data license, even the vote counts are replaced by a sha256 per task (`counts_sha256`); the full version is rebuilt locally from the pinned files by `scripts/build_manifest.py RAW OUT FULL_DIR` (full-file sha256 recorded in `split_summary.json`). Readiness failure rule stays: any failed join stops the run; all joins passed (section 4).

**Decision 4: wrapper tests. DEFAULT: the five section-7 overrides are specified, and the parts testable without a model are implemented and tested now; the runner itself is written and tested before registration.** What exists: `scripts/exp98_lib.py` (split, MT-Bench orientation and vote remap, RPS/CE/TVD, input gate, dominance gate, Holm, sign-tail bootstrap p-value, three-bin verdict) with 28 tests, and 6 smoke tests that drive the FROZEN `run_exp94.py` by import-and-override on synthetic data (overrides take effect; n used equals the requested n; serial run deterministic; serial equals multiprocessing under fork; fresh imports hold Exp 94 defaults so workers need an initializer; an instrumented run shows the labeled-pool groups and the test groups never overlap with multi-task groups). Not done: the loader that feeds real group ids, the CE/TVD postprocessor that reuses the selected judges and draws, the six-test Holm and three-bin verdict wired to runner output, and spawn-mode equality. Those are the next code step, still no model call.

## 3. Data manifest (fetched 15 Dec 2026, no authentication, no paid service)

| Set | Source and pinned revision | Files used (bytes, sha256 prefix) | License finding |
|---|---|---|---|
| HelpSteer2 helpfulness (0 to 4) | `nvidia/HelpSteer2` @ `990b2711a36180dd19d9c94b8627844866f8982a` | `validation.jsonl.gz` 581,833 (610eeb52...), `disagreements/disagreements.jsonl.gz` 13,368,757 (53435e0e...); `train.jsonl.gz` 11,315,813 (c0d7e91d...) fetched for the hash check only. All three equal the Exp 24 pins and the Hub's LFS hashes | CC-BY-4.0, verified in the card at the pinned revision (front matter and text); not gated. Requires attribution (Scale AI annotations, NVIDIA release). Responses are from in-house LLMs, none proprietary |
| SummEval expert consistency (1 to 5) | `Yale-LILY/SummEval` annotation file on `storage.googleapis.com/sfr-summarization-repo-research/` (last modified 15 Jul 2020) | `model_annotations.aligned.jsonl` 5,839,062 (f0d4166e...), equals the Exp 23 pin | NO license stated for the annotation file. The repository code is MIT; that is not evidence for the data. The README says annotations and outputs are shared WITHOUT the source articles. Redistribution UNVERIFIED, hence counts are hashed in the public manifest |
| SummEval source articles | `abisee/cnn_dailymail` @ `96df5e686bee6baa90b8bee7c28b81fa3fa6223d`, `3.0.0/test` | `test-00000-of-00001.parquet` 30,000,471 (04e322d2...), equals the Hub's LFS hash; all 100 SummEval article ids found | Apache-2.0 on the dataset card; the card does not address the copyright of the underlying CNN and Daily Mail articles. Use for internal evaluation only |
| MT-Bench human preference | `lmsys/mt_bench_human_judgments` @ `f7d2896d2cc5d80f8b55c2bbc722613555233c25` | `data/human-00000-of-00001-25f4910818759289.parquet` 738,612 (4877bc46...), equals the Hub's LFS hash; `gpt4_pair` parquet 649,996 fetched for the hash check only | CC-BY-4.0 on the card; not gated. The card is silent on the terms of the six answering models (GPT-4, GPT-3.5, Claude-v1, Vicuna-13B, Alpaca-13B, LLaMA-13B), whose own terms may restrict redistribution or commercial use. Evaluation use only, no redistribution of text |

Full URLs, byte counts, and complete hashes: `manifest/data_manifest.json`. Raw files stay outside the repository. Three further files named in the Exp 23 SummEval adapter (BARTScore feature pickle, G-Eval GPT-4 consistency results, G-Eval prompt template) were downloaded once to confirm that the adapter's pins still resolve (hashes matched); they were not opened or parsed and are not used, because PROTOCOL section 3 excludes G-Eval forecasts and BARTScore features from the primary analysis. They are listed in the manifest under `pin_check_only`. These license readings are mine from the pages and cards, not legal advice.

## 4. Join and split results (all pass)

| Set | Tasks | Source groups | Pilot groups / tasks | Analysis groups / tasks | Votes | Votes per task |
|---|---|---|---|---|---|---|
| HelpSteer2 | 1,038 (1,038 of 1,038 joined, 0 missing, 0 conflicting duplicates) | 519 prompts | 103 / 206 | 416 / 832 | 3,610 (grades 0 to 4: 347, 316, 592, 850, 1,505) | 2: 50, 3: 692, 4: 46, 5: 250 |
| SummEval consistency | 1,600 (100 articles x 16 systems) | 100 articles | 20 / 320 | 80 / 1,280 | 4,800 expert (grades 1 to 5: 141, 206, 163, 122, 4,168) | 3 on every task |
| MT-Bench human | 1,814 (question, turn, model pair) | 80 questions | 16 / 354 | 64 / 1,460 | 3,355 (left wins 1,313; tie 780; right wins 1,262 after orientation) | 1: 853, 2: 561, 3: 271, 4: 92, 5: 25, 6: 10, 7: 2 |

Total 4,452 tasks (pilot 880, analysis 3,572); 31,164 forecasts if all seven judges ran everything, 6,160 for a pilot only. These reproduce the protocol's recorded inventories exactly (1,038 / 3,610 votes / 50-692-46-250; 1,600; 1,814 / 3,355 / 853 singletons) and its group counts (103/416, 20/80, 16/64).
Split rule as frozen: groups sorted by ascending sha256 of `exp98-pilot|set|group_id`, first floor(20%) are pilot; set names `helpsteer2`, `summeval_consistency`, `mtbench_human`; group ids are the sha256 of the HelpSteer2 prompt, the SummEval article id, and the MT-Bench question id. Task ids: `helpsteer2/<sha256(prompt, NUL, response)[:24]>`, `summeval/<article id>::<system id>`, `mtbench/q<question>/t<turn>/<model1>__<model2>` with models in ascending name order. MT-Bench orientation: even first byte of sha256 of `exp98-order|task_id` keeps ascending order (first model left), odd reverses; every vote is remapped (left wins 0, tie 1, right wins 2); orientation comes out near balanced (1,313 versus 1,262).
n = 100 feasibility (`manifest/n100_feasibility.json`, 50,000 simulated splits per set, ids and groups only): the smallest pool half holds 242 HelpSteer2, 336 SummEval and 344 MT-Bench tasks, so no primary split falls below 100 distinct tasks.

## 5. Corrections to PROTOCOL v0 found by the fetch

1. **MT-Bench has three vote labels, not a 1 to 7 scale.** `winner` is model_a, model_b or tie. The "1 to 7" in the older catalog is the number of votes per task. The encoding left/tie/right (K = 3) is unaffected.
2. **MT-Bench answers and turn histories are inside the human parquet** (full conversation for both models), and they are identical across the votes of a task (0 conflicts). No separate answer release is needed; the protocol's "answer-release revision UNVERIFIED" blocker is closed.
3. **The SummEval annotation file does not contain the articles** (its README says so). The pinned article source for Exp 98 is the CNN/DailyMail 3.0.0 test split above. The Exp 23 adapter got article text from the BARTScore pickle; that text was not compared with the Hub text here, so whitespace or tokenization differences between the two are possible. The summaries being graded were generated from the original stories; the judge input will use the Hub article text. A text-level cross-check belongs to the pre-run list.
4. Exact pilot and analysis task counts are now known (section 4); PROTOCOL said they were UNVERIFIED.
5. SummEval consistency is 86.8% grade 5 (section 2, decision 1).

## 6. Tests and checks run (CPU, no model calls)

- `pytest tests` in this folder: 34 passed in 68 s (`tests/pytest_log_12-15-2026.txt`). Covers: split sizes and determinism, the committed manifest's groups are disjoint between pilot and analysis and reproduce from the rule, MT-Bench orientation and vote remap invariance, reflection invariance of RPS/CE/TVD, one-hot (near zero after the 1e-6 floor), uniform (CE near log K, undefined correlations), a hand-computed RPS value, label-copy control, dominance gate on a clearly dominant judge and on a non-dominant pair, determinism, task-order shuffling, readiness failure, input gate (wrong dimension, NaN, unnormalized, empty votes), Holm hand example, bootstrap p-value floor, three-bin verdict fixtures (CONFIRMED, REFUTED by a significant negative, REFUTED by the +1 point absence rule, INCONCLUSIVE, REFUTED applied before CONFIRMED), and the frozen-runner smoke tests of decision 4.
- Not yet covered: duplicate token ids and the label-token probability extraction (needs the tokenizers, which is model-side), and the CE/TVD postprocessor (not written yet).
- Reproduce: `python scripts/build_manifest.py RAW manifest FULL_DIR`, `python scripts/write_data_manifest.py RAW .`, `python scripts/check_n100_feasibility.py manifest/task_manifest.jsonl.gz manifest/n100_feasibility.json`, `python scripts/gate_calibration_exp94.py ../94_.../ gate_calibration/gate_on_exp94_forecasts.json --subsamples 20 --size 250` (about 25 minutes on 3 CPU workers). Python 3.12, numpy 2.5.5, pandas 3.1.2, pyarrow 26.0.1, scipy 1.18.1, pytest 9.2.0. Rebuilding the manifest twice gave identical bytes.

## 7. What a real run still needs, and who decides

1. **Brando's separate go for a run** (pilot first, then primary), plus the GPU route: authorized idle SNAP skampere GPUs under the connection rule in PROTOCOL section 10. This note gives no such go and this job made no connection.
2. Finish `run_exp98.py` and its tests (section 2, decision 4), run the tests twice with logs.
3. Freeze the judge prompts and rubric wording (HelpSteer2 level descriptions from the paper appendix), the weight and tokenizer revisions, and check gated-model access and 16k context memory.
4. Text cross-check of the SummEval article source (section 5, item 3); decide the SummEval counts question if public vote counts are wanted (decision 3).
5. Registration: one commit with protocol, this manifest, code, prompts and model pins, BEFORE any forecast; then the pilot only; gate once; stop if any set is dominated.
6. Optional Codex secondary stays optional and subscription-only; nothing here touches it.

## 8. Commit pointers

Protocol draft v0: 76ae6ea. Review: d9779ae. Paper draft v2.1 (base for this work): b6eb234. The commit that adds this note is recorded in the status line of PROTOCOL.md.
