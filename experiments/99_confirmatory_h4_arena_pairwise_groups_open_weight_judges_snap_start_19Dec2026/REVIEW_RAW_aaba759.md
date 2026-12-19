# Pre-registration review: Exp 99 (Arena pairwise, H4), commit aaba759

**Reviewer:** Claude Opus 5.5 (`claude-opus-5-5`), Claude Code harness (Agent SDK), read-only. 1 model, 1 stage. No workspace file was edited.
**Executed:** `python3 -m pytest -q tests` in the experiment folder gave **11 passed** (22 s). I also decoded `manifest/task_manifest.jsonl.gz` (F4), checked the stage-1 arithmetic (F1), diffed `exp99_{lib,pilot_lib}.py` and `run_exp99{,_pilot}.py` against the Exp 98 versions (seed/set changes only, plus `--exclude-ids`), and confirmed with `git log` that no Exp 99 commit touches the Exp 98 folder (the last Exp 98 commit is ceac528, before 9ad105b).
**Not executed:** the HF backend, the launcher and `build_manifest99.py`. There is no GPU, no snapshot and no private manifest here.

Paths are relative to `experiments/99_.../` unless stated.

---

## 1. Protocol versus code

**1a. OK.** Seeds, sizes, split, label rule and decision rule match.
- Seeds: `scripts/exp99_lib.py:16` and `run_exp99.py:32` (20261398 / 20261399). Draws and threshold: `exp99_lib.py:17-18`. Floor: `:20`. n, splits, reps: `run_exp99.py:33-35`.
- Sampling and strata: `exp99_lib.py:75-79` (rank mod 3). Pilot split: `exp99_lib.py:32-37`.
- Dedup: `build_manifest99.py:317`. Filters: `build_manifest99.py:277-299`, in the protocol's order.
- Remap: `exp99_lib.py:54-63`. Orientation: `:44-51`.
- Holm and verdict: `exp99_lib.py:183-227`. REFUTED is applied first.
- Primary n<100: `run_exp99.py:98-99` raises ReadinessFailure, which leads to INCONCLUSIVE at `:262-264`.
- The manifest has 6,000 rows, 6,000 distinct group_ids and 6,000 distinct row ids. The counts are 400/1,600 per stratum.

**1b. PROBLEM, major.** "Inherited from Exp 98 sections 5 to 9" (`PROTOCOL.md:3`) imports items that are neither implemented nor meant to apply:
- the optional Codex frontier secondary judge (Exp 98 §5);
- the n = 25 secondary (Exp 98 §8);
- leave-one-vote-out references (Exp 98 §9);
- the reflected-label invariance test (Exp 98 §4/§9; Exp 99 has none);
- the median `n_used` (Exp 98 §8; the code records only min and max);
- the "trace one pilot task per set" check (Exp 98 §9).

The Exp 98 PROTOCOL.md hash is also not in REGISTRATION.json, so the inherited text is not frozen. Anyone could later run the Codex judge or n = 25 and call it "registered".
**Fix:** make PROTOCOL.md self-contained for §§5-9. Otherwise list each inherited clause as "applies" or "does not apply", and add `exp98_protocol_sha256` to the JSON.

**1c. PROBLEM, minor.** Several docstrings are stale:
- `run_exp99.py:17`, `run_exp99_pilot.py:7,12` and `exp99_hf_judge.py:3` still require "go 99 run". The code checks a different phrase (`run_exp99_pilot.py:39`).
- `run_exp99.py:15-16` says the semantic differences "are listed in REGISTRATION.md". They are not.
- `exp99_lib.py:4` cites Exp 98's FREEZE_MANIFEST.
- `exp99_pilot_lib.py:5` says the prompt was "frozen 15 Dec".

**Fix:** correct these before freeze, because they are hashed.

**1d. PROBLEM, minor.** `prompt_template_hash` (`exp99_pilot_lib.py:63-64`) covers only version, MTB_INSTR and labels. It does not cover the wrapper tags, the `_conv_text` format or the suffix. The code hash of `exp99_pilot_lib.py` does cover them, so nothing is unfrozen, but the name overstates what it hashes.
**Fix:** hash the output of `render_user_message` on a fixed dummy item, or rename the field.

**1e. PROBLEM, minor.** The protocol says the batch size may be lowered by a "5-minute baseline" (`run_exp99_pilot.py:27`, `PROTOCOL.md:59`). No such step exists, and the launcher never passes `--batch`. An OOM on an 8.9k-token prompt with gemma-3-27b at batch 4 would end in `fail 62` and a manual rerun.
**Fix:** register the rule "on OOM, halve the batch, log it, resume".

## 2. Leakage and validity

**2a. OK.** No human data reaches a judge prompt.
- Judge inputs carry only `conv_left` and `conv_right` (`exp99_pilot_lib.py:81-82`). They are checked per batch (`:213`) and per file (`run_exp99.py:379-380`).
- Model names, winner and counts live only in the full manifest and the separate human file.
- Pilot and analysis are group-disjoint. `analyze_primary` rejects non-analysis items (`run_exp99.py:246-247`).
- Pool and test halves are asserted disjoint (`run_exp99.py:95,102`).

**2b. OK.** The remap is correct in both orientations for model_a, model_b, tie and both_bad (`tests/test_exp99.py:24-32`).
- Orientation is a hash of the row id, so it is independent of the winner.
- Observed analysis labels: left 1,763 / right 1,763 / tie 1,274. Pilot: 445 / 425 / 330.
- Swapping the human's on-screen A/B order also removes the voter's position bias from the label. That is fine.

**2c. PROBLEM, minor.** The committed manifest leaks every vote.
- `counts_sha256` (`build_manifest99.py:339`) hashes a one-hot vector, so it takes only 3 values. Hashing [1,0,0], [0,1,0] and [0,0,1] recovers every label, including all 4,800 analysis labels. I verified this.
- `manifest_summary.json` also publishes analysis-split label counts.
- `README.md:9,15` ("no votes") and the REGISTRATION status ("no analysis of human votes") are therefore false as written. The votes are public anyway, so there is no validity loss, but the claim must be true.

**Fix:** drop `counts_sha256` from the committed manifest, or salt it with the full-manifest hash. Reword the README.

**2d. UNSURE, minor.** Replies can name their own model ("As an AI developed by OpenAI…", "I'm Claude"). Model identity predicts the winner. This is legitimate content, not leaked human information, but `PROTOCOL.md` §7.4 mentions only "style".
**Fix:** say "explicit self-identification" in §7.4, and report the share of replies matching a fixed regex as a descriptive count.

**2e. PROBLEM, minor.** Dedup uses exact match after lower-casing and collapsing whitespace (`exp99_lib.py:66-68`). Near-duplicates ("hi", "hi!", "Hello", templated prompts) can sit in different strata or halves. The judges are fixed, so the effect is small. Battles by the same voter are also not clustered, because the release has no voter id.
**Fix:** state both as limits. Optionally also strip punctuation before freezing.

**2f. PROBLEM, major (interpretation).** The correlation selectors cannot see a constant shift in the expected label, but RPS can.
- Position bias is a near-constant shift in a judge's expected label xm. Spearman and Pearson are invariant to it; RPS penalises it.
- On a symmetric, orientation-randomised task, a CONFIRMED could mean only "RPS avoids position-biased judges". That is a real but narrow mechanism.
- Exp 98 REVIEW_PRIMARY finding 4 also showed that the MT-Bench pairwise judges were at or below base rate. A "win" there was least-bad picking.

**Fix:** pre-register three descriptive reports per stratum and judge:
- the signed bias of xm (already computed in `metric_panel`), i.e. the P(left) − P(right) asymmetry;
- whether the RPS-selected and correlation-selected judges differ mainly in signed bias;
- a fixed sentence template that qualifies the headline if every judge's RPS skill against the base rate is ≤ 0.

(Optional, costs about 2× compute: score both orientations.)

## 3. Statistics

**3a. OK.** The metrics handle one vote per task correctly.
- RPS, CE and TVD against a one-hot vector are correct (`exp99_lib.py:89-102`).
- "One random vote per labeled task" is a deterministic no-op on one-hot histograms (`run_exp99.py:101`). It consumes RNG but is harmless.
- Spearman and Pearson against a 3-valued label handle ties through `rankdata`.
- Groups are single battles, so the group bootstrap reduces to an i.i.d. task bootstrap. That is valid under the stated dedup. About 506 distinct pool tasks are expected per split (1,600 × 0.632 / 2), well above n = 100.

**3b. PROBLEM, major (close to blocker for the stated power claims).** The stage-1 plan sizes for about 50% power, and its unit of scaling is unjustified.

- *50% power.* `sample_size_plan.py` solves k = (z·SE/effect)², which sets the expected z equal to the critical z. That gives about **50% power per test**, not 80%. For 80% at α/6, k must be multiplied by 1.74, so MT-Pearson at the observed effect needs k ≈ 17, not 9.9.
- *Joint power is lower still.* CONFIRMED needs all six tests. Across three exchangeable strata, joint power is roughly the per-test power cubed (comparators within a stratum are strongly correlated). At 50% per test that is about 12%.
- *Wrong unit.* "25× the 64 MT-Bench groups" treats one Arena battle (1 task, 1 vote) as equivalent to one MT-Bench question. That question held about 23 tasks and 42 votes: Exp 98's MT-Bench analysis had 1,460 tasks and 2,685 votes. Exp 99 has 1,600 tasks and 1,600 votes per stratum.
- *Power is effectively unknown.* Depending on the design effect, k lies between about 0.6 and 25. Per-test power for MT-Pearson at the observed +1.74 then ranges from about **2% to 94%** (my computation).
- *The protocol overstates.* `PROTOCOL.md` §7.1 ("A true effect at or below half … ends INCONCLUSIVE") implies adequate power at the full effect. That has not been shown.

**Fix (free now):**
- (i) Replace §7.1 and the stage-1 decision text with "power unknown; the plan sizes for ~50% per-test power under an unverified 1 battle ≈ 1 MT-Bench question mapping".
- (ii) Strongly consider the power fix in 3c.
- (iii) Optionally, add a cheap pre-registered throughput check. If pilot throughput leaves room under the 6-hour cap, a larger N would have to be fixed *before* the pilot is analysed, not after.

**3c. PROBLEM, major (design).** The three strata are random thirds of one population (`exp99_lib.py:79`). They add no external validity. The six-test conjunction only costs power: each test gets a third of the data, the per-test threshold is α/6 instead of α/2, and the conjunction requires all three thirds. The draft flagged this as a "design option" (`DRAFT_REGISTRATION_99.md` §2.2). It is not an Exp 98 constraint: Exp 98's three sets were *different datasets*.
**Fix:** register one stratum (4,800 analysis groups) with a two-test Holm family {Spearman, Pearson}. Report the three thirds descriptively. If the conjunctive six-test rule is kept, give its joint power and a justification.

**3d. PROBLEM, major (forking paths in `analyze`).** Analysis-time settings are open:
- `run_exp99.py:458-461` exposes `--judges`, `--reps`, `--splits`, `--n` and `--exclude-ids`. None is checked against REGISTRATION.json.
- `--judges` can drop a judge so that a missing judge never trips the elicitation gate.
- `--exclude-ids` writes the same `primary_results.json` with `mode="real-primary"` (`:427-441`).
- The both_bad id list is built by hand, outside the code.
- `analyze` never checks the registered input and human-counts hashes (`REGISTRATION.json` items), the full-manifest hash, or `registration_commit` (default empty).
- The pilot runner has the same issues: `run_exp99_pilot.py:204` has `--judges` and defaults to `--mode real-pilot`.

**Fix:**
- In real modes, refuse any non-registered n, reps, splits or judge list (all 7 pins required).
- Assert the inputs, human counts and task manifest against REGISTRATION.json.
- Require a valid `--registration-commit`.
- Make the both_bad secondary a separate subcommand that derives the ids from `raw_winner` in the full manifest, writes to a separate directory, and sets `mode="secondary-no-both-bad"`.

**3e. PROBLEM, major.** A pilot "pass" is not bound to the registered pool and inputs.
- `load_pilot_status` (`run_exp99.py:214-221`) and the launcher (`pilot/launch99.sh:82-87`) check only `status` and `mode`.
- A pilot analysed with `--judges` covering 6 judges, or on other inputs, would unlock the 7-judge primary.

**Fix:** also require `judges` to equal the 7 pinned ids in order, `inputs_sha256` to equal `items.pilot_inputs_sha256`, `human_counts_sha256` to equal `pilot_human_counts_sha256`, and `code_sha256` to match the registration.

**3f. PROBLEM, minor-to-major.** Registered secondaries have no code:
- CE and TVD "each with its own Holm family of six" (`PROTOCOL.md:45`) are not computed (`decide` covers only RPS).
- The "named prediction check" needs per-selector pick shares. `rep_task` (`run_exp99.py:74-126`) does not record which judge each selector picked.
- Exp 98 REVIEW_PRIMARY finding 3 needed exactly these shares and had to reconstruct them from the descriptive dominance gate.

Writing this code after outputs exist is a forking path.
**Fix:** before freeze, add pick counts per selector and judge to `rep_task`, Holm per secondary metric to `decide`, and tests for both.

**3g. OK (edge cases).**
- A dominated stratum in the pilot gives INCONCLUSIVE overall (`exp99_pilot_lib.py:363-365`).
- Partial forecasts fail the elicitation gate because tasks are missing (`:308,313`), which gives INCONCLUSIVE, provided 3d is fixed.
- n < 100 gives INCONCLUSIVE.
- Bootstrap floor: the smallest p is 2/1001, so the smallest Holm p is about 0.012 < 0.05. That is feasible.
- The REFUTED margin clause uses pointwise intervals. Exp 98 §8 discloses this limitation, but Exp 99 §7 does not repeat it. Add one line.

## 4. Compute and stop rules (`pilot/launch99.sh`)

**4a. OK.**
- Go-note grep: `:33-34`. Input sha: `:35`.
- Detached clean checkout at REG_COMMIT: `:37-42`. Registration hash gate before any model loads: `:67-79`.
- One judge at a time; empty-GPU check by memory and no compute app (`:91-100`).
- Resumable by line count. Flock: `:32`.
- The HF token is read from a file and never echoed; `set +x`.
- No paid API, no `kill`, nothing that touches another user's process.

**4b. PROBLEM, major.** The cap ledger can lose time.
- The ledger row is written only after the Python process returns (`:122`).
- A launcher killed by SSH drop, SIGKILL or node reboot loses that judge's GPU time from the ledger, so the 6 GPU-hour cap is not enforced across restarts.

**Fix:** append a START row before launch, and on startup charge any START without an END as `now − start`, or rebuild the ledger from the `forecast_status_*` files and log timestamps.

**4c. PROBLEM, minor.** Overage can exceed the reservation.
- Model load is not counted by the in-process clock. Only 300 s is reserved (`:116`), and the deadline is checked only at batch start (`exp99_pilot_lib.py:209`).
- Loading gemma-3-27b from a DFS cache can take more than 300 s, so "no overage" can be violated by load time plus one batch per judge.

**Fix:** pass an absolute wall-clock deadline (`--deadline-epoch`) taken before model load.

**4d. PROBLEM, minor.** `WAIT_START` (`:104,111`) is set once. The "6 h of waiting" check therefore counts compute time too, and it fails spuriously if a GPU is briefly busy late in the run.
**Fix:** reset `WAIT_START` per judge.

**4e. PROBLEM, major (process).** The go gate does not prove a go after the freeze.
- The go phrase ("sure do them, make progress, go!") predates the QA and the freeze. It is quoted verbatim in REGISTRATION.md, REGISTRATION.json and the code.
- Anyone can create a note that satisfies `require_go` (`run_exp99_pilot.py:39`) or `launch99.sh:34`.
- Exp 98 required separate words after freeze ("go 98 run"); here the docstrings still claim "go 99 run".

**Fix:** require a note quoting Brando's post-freeze go, including the freeze commit hash, and check that hash equals `REG_COMMIT`.

**4f. PROBLEM, minor.** The Python scripts can run real judges outside the launcher.
- `run_exp99_pilot.py forecast` with a real judge needs only the go note and any non-empty `--registration-commit` (`:129`).
- It does not check the registration hashes or the ledger.

**Fix:** move the registration-hash check into a Python function called by every real `forecast` and `analyze`.

**4g. PROBLEM, minor.** The software environment is not frozen.
- `launch99.sh:45` puts a shared, mutable `PYTHONPATH=/dfs/scratch0/brando9/lib/python3.12/site-packages` ahead of the Exp 98 venv.
- torch and transformers can change between pilot and primary. Gemma-3 loading paths are version-sensitive.

**Fix:** record a `pip freeze` hash at pilot launch and assert it is identical at primary launch. Otherwise drop the shared PYTHONPATH.

## 5. Frozen-registration test and REGISTRATION.json

**5a. PROBLEM, major.** The freeze does not cover everything that controls the run.
- Not hashed:
  - `pilot/launch99.sh` (cap, GPU rule, judge order, expected input hashes);
  - `scripts/write_registration_json.py`;
  - `tests/test_exp99.py`;
  - `REGISTRATION.md`;
  - `manifest/manifest_summary.json`;
  - `pilot/token_stats.json`;
  - Exp 98 `PROTOCOL.md` (see 1b).
- Hashes recorded but never checked by code: `full_manifest_sha256` and both `*_human_counts_sha256`.
- `test_registration_is_frozen` is self-sealing: rerunning `write_registration_json.py` makes it pass again.
- Nothing ties `REG_COMMIT` to the freeze commit, which is still a placeholder in `REGISTRATION.md:24`.

**Fix:**
- Hash the files above.
- Check the full manifest in `build_items` and the counts in `analyze`.
- In the launcher, require `git merge-base --is-ancestor $REG_COMMIT origin/main` and `git diff --quiet $REG_COMMIT origin/main -- <experiment folder minus results>`.
- Record the freeze hash in a follow-up commit, and have the launcher check that `REG_COMMIT` equals it.

**5b. OK.** The pins file is byte-identical to Exp 98's (tested at `tests/test_exp99.py:115-116`), and the MTB_INSTR bytes match (`:14-21`). I confirmed the render wrapper is unchanged from Exp 98 by diff.

## 6. Other issues a skeptical reviewer would raise

**6a. Minor.** The "pretraining exposure" argument uses Hub *creation* dates. Battle collection predates the release, and older Arena releases (55k, 100k) with overlapping prompts predate gemma-3.
**Fix:** state "exposure not ruled out". Optionally report exact prompt overlap with the 100k release, if it is on disk.

**6b. Minor.** No rule decides what happens if pilot throughput projects that the primary will exceed the remaining cap.
**Fix:** register "if projected primary time > remaining cap, do not start the primary; verdict INCONCLUSIVE (budget)". This saves GPU time for the same outcome.

**6c. Minor.** Library versions are recorded, not pinned (§7.5). Combined with 4g, bf16 batched left-padding numerics may differ between pilot and primary. Fixed by the 4g assertion.

**6d. Minor.** The Arena licence is "provider terms, not reviewed model by model" (`REGISTRATION.md:21`). Storing only probabilities is low risk, but a venue reviewer will ask.
**Fix:** state that no reply text is redistributed.

---

## Findings table

| id | sev | file | fix |
|---|---|---|---|
| F1 (3b) | major (near blocker) | `stage1_sample_size_plan/sample_size_plan.py`, `README.md:23`; `PROTOCOL.md:51` | It sizes for ~50% per-test power and maps 1 battle to 1 MT-Bench question without justification. Restate power as unknown, or redo with 80% power, a design effect and joint power. |
| F2 (3c) | major | `exp99_lib.py:79`; `PROTOCOL.md` §4.2 | Three random thirds plus a six-test conjunction only cost power. Use one stratum and a two-test Holm family, with thirds descriptive, or justify and give joint power. |
| F3 (3d) | major | `run_exp99.py:427-461`; `run_exp99_pilot.py:204` | Lock judges, n, reps and splits in real modes. Assert the input, human and manifest hashes and the registration commit. Make the both_bad secondary a coded subcommand with a separate output. |
| F4 (3e) | major | `run_exp99.py:214-221`; `launch99.sh:82-87` | Bind the pilot pass to the 7 pinned judges, the registered pilot input and count hashes, and the code hashes. |
| F5 (5a) | major | `REGISTRATION.json`, `write_registration_json.py`, `tests/test_exp99.py:100` | Hash the launcher, REGISTRATION.md, tests, summary, token stats and Exp 98 PROTOCOL. Check the full-manifest and counts hashes in code. Tie REG_COMMIT to the freeze commit on main. |
| F6 (1b) | major | `PROTOCOL.md:3` | Make §§5-9 self-contained, or list each inherited clause as applies / does not apply (Codex judge, n = 25, LOVO, reflection test, n_used median, task trace). |
| F7 (4e) | major | `run_exp99_pilot.py:34-41`; `launch99.sh:33-34` | Require a post-freeze go quoting the freeze hash, not a pre-QA phrase. |
| F8 (4b) | major | `launch99.sh:118-122` | Write ledger START rows and charge unfinished runs so a killed launcher cannot bypass the cap. |
| F9 (2f) | major | `PROTOCOL.md` §6 | Pre-register reports of position-bias and signed bias for the selected judges, plus a fixed qualifier if every judge is at or below base rate. |
| F10 (3f) | minor-major | `run_exp99.py:74-210` | Record selector pick shares and add Holm for the CE and TVD families before freeze. |
| F11 (2c) | minor | `build_manifest99.py:339`; `README.md:9,15` | The one-hot `counts_sha256` reveals every vote. Drop or salt it, and fix the "no votes" claim. |
| F12 (4c) | minor | `launch99.sh:116`; `exp99_pilot_lib.py:209` | Use an absolute deadline that includes model load. |
| F13 (4g, 6c) | minor | `launch99.sh:45` | Drop the shared PYTHONPATH, or assert the same `pip freeze` hash for pilot and primary. |
| F14 (4f) | minor | `run_exp99_pilot.py:124-134`; `run_exp99.py:384-399` | Check registration hashes in Python for every real forecast. |
| F15 (1e) | minor | `run_exp99_pilot.py:27` | Register the OOM batch-halving rule. |
| F16 (4d) | minor | `launch99.sh:104,111` | Reset WAIT_START per judge. |
| F17 (1c, 1d) | minor | docstrings; `exp99_pilot_lib.py:63` | Fix the stale "go 99 run" and "listed in REGISTRATION.md" text. Hash the rendered template. |
| F18 (2d, 2e, 6a, 6d, 3g) | minor | `PROTOCOL.md` §2, §7 | Add limits: self-identifying replies, near-duplicate prompts, voter clustering, exposure not ruled out, pointwise margin intervals, licence. |
| F19 (6b) | minor | `PROTOCOL.md` §5 | Add a stop rule based on pilot-throughput projection. |

**Recommendation: FREEZE AFTER FIXES.** Required before freezing: F1, F2 (or an explicit joint-power justification), F3, F4, F5, F6, F7, F8, F9 and F10. The minors are cheap and should go in the same commit.
