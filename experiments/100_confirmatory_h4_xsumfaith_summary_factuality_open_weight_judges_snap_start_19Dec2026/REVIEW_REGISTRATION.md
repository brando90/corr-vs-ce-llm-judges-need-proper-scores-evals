# Exp 100 pre-registration review (12-21-2026)

**Reviewer:** Claude Opus 5.5 (`claude-opus-5-5`), Claude Code harness (Agent SDK), read-only on the repo. **Commit reviewed:** `d7e513d` (registration CANDIDATE). Exp 100 folder = `experiments/100_confirmatory_h4_xsumfaith_summary_factuality_open_weight_judges_snap_start_19Dec2026/` (paths below are relative to it unless stated).

**What I ran:**
- `python3 -m pytest -q tests`: 16 passed (numpy, scipy, pandas, pyarrow and pytest are importable).
- Decoded `manifest/task_manifest.jsonl.gz`: 1,858 tasks, 495 articles, **0 articles in both splits**, 0 duplicate task ids. Recomputing `pilot_split` reproduces every split label (99 pilot articles). 2 articles have two systems with byte-identical summary text. Analysis group sizes: 1×1, 9×2, 69×3, 317×4.
- Checked that the current file hashes equal REGISTRATION.json.
- Ran `python3 -I -` from `scripts/` (see P1).
- Ran a synthetic check of the registered selector code (`/tmp/exp100sim/sim.py`, synthetic data only, 60 replicates x 10 splits; see S1).
- Diffed the 12-19 draft (`eb4f70f`) against the candidate: between them only comments, docstrings and deadline defaults changed in the code. So the analysis design predates Exp 99's result (`15a6472`, 12-21 00:11), but PROTOCOL.md itself was first written after it.

**Not run:** the HF backend, the launcher, the manifest builder (no GPU, no snapshot, no private data).

---

## 1. Protocol versus code

| # | Item | Verdict |
|---|---|---|
| 1a | Counts: 5,597 rows, 1,869 → 1,858 summaries, 33 NULL, 495 articles, systems, votes per summary 3/2, pilot 364/99, analysis 1,494/396, vote totals 981/110 and 4,001/472. These match `manifest/manifest_summary.json` and `build_manifest100.py:69-80`. Base-rate RPS check: 0.1055 x 0.8945 = 0.094 ("about 0.09"); uniform 0.25. | OK |
| 1b | Seeds 20261410/20261411, n = 100, 1,000 x 50, floor 1e-6, margin 1.0, gate 2,000 draws at 0.90, token cap 16,384, mass gate 0.5 (`exp100_lib.py:121-127`, `run_exp100.py:36-39`, `exp100_pilot_lib.py:22-23`) | OK |
| 1c | Label rule: counts are [no, yes] (`build_manifest100.py:54-57`); index 0 = label "1" = not factual (`exp100_pilot_lib.py:29`, prompt `:42-49`); the RPS cut is on P(not factual); correlation uses x = P(factual) and y in {0 = no, 1 = yes} (`run_exp100.py:101-106`). | OK |
| 1d | Decision rule (`exp100_lib.py:170-180`) = PROTOCOL 6.4: REFUTED first; the margin clause fires on *either* comparator. | OK (see S3) |
| 1e | Regret normalizer (`run_exp100.py:113-114`): pool-half vote share, floored, scored on test-half expected RPS. This matches PROTOCOL 6.3. | OK |
| 1f | `REGISTRATION.md:6` says REGISTRATION.json is "**not written yet**", and `:34` says two tests "pass only after it is written". The JSON exists, its `status` says "REGISTERED BEFORE ANY MODEL OUTPUT" (`REGISTRATION.json:4`), and all tests pass. | **PROBLEM, minor.** Regenerate the JSON after the fixes and reword its status as PENDING until the freeze. Update REGISTRATION.md. |
| 1g | PROTOCOL 6.5 promises an "analysis-split base rate, in-sample" reference. The code calls it `pilot_pool_base_rate_in_sample` and `rps_skill_points_vs_pilot_base_rate_in_sample` (`exp100_pilot_lib.py:280,304`) even on the analysis split. Exp 98's REVIEW_PRIMARY finding 7 flagged this already. | **PROBLEM, minor.** Rename the key, or define it in PROTOCOL 6.5 and the table header. |
| 1h | Launcher comment `launch100.sh:139` says "loads scale too: conservative". `elapsed_s` is measured after the model load (`run_exp100_pilot.py:193`), and a resumed judge's status file is overwritten with its last segment only. The projection therefore excludes the 7 primary loads and can undercount the pilot. | **PROBLEM, minor.** Use the ledger END seconds for the pilot (load included) in the projection, and fix the comment. |
| 1i | PROTOCOL 6.7 and 7.3 say "no leave-one-vote-out reference exists (2 or 3 votes per summary)". This is false: with at least 2 votes, every vote can be predicted from the others. Exp 98's protocol required this reference where at least 2 votes exist, and REVIEW_PRIMARY finding 6 flagged its absence. | **PROBLEM, minor.** Add a descriptive leave-one-vote-out human RPS/CE reference (share of the other votes, same 1e-6 floor), or drop the false claim. |

## 2. Leakage and validity

- **OK: no system, vote or rater field reaches the judge.** `build_items` (`exp100_pilot_lib.py:69-86`) copies only document and summary. `assert_judge_input_clean` (`:97-104`) is enforced per batch. The prompt hash covers the rendered dummy message. XSum `document` excludes the reference summary.
- **OK: pilot data cannot reach the confirmatory selector.** `analyze_primary` rejects non-analysis items (`run_exp100.py:263`). The guard requires the registered analysis input and count hashes. The pilot only gates.
- **OK: articles are the groups.** Each article is in exactly one split (checked on the manifest). Pool and test halves are article-disjoint, asserted at `run_exp100.py:97,104`. Labeled tasks can share articles with each other, never with the test half.
- **OK: one vote per labeled task.** `rng.choice(K, p=H[i])` equals one uniformly drawn vote.
- **Minor:** 2 article-level pairs have identical summary text from two systems, so the judge sees identical inputs twice. Same group, so no leak. Disclose it in PROTOCOL 2.
- **Minor:** the analysis-split class totals (4,001/472) were computed and committed before the freeze. The analysis-split human-count file was built and hashed by the authors. This is aggregate only, and the design cannot be tuned on it much. It is already disclosed.

## 3. Statistics

**S1 (major): the power statement is not a bound, and the protocol misjudges where the effect comes from.**
- `power_planning.py:7-17` transplants Exp 98 MT-Bench effects measured in *skill points*. Skill points divide by the base-rate RPS: about 0.094 here versus about 0.24 on MT-Bench. The same absolute regret is therefore about 2.5x larger in points here.
- The planning sweeps only r ≤ 1, gives per-cell power rather than the joint power both cells need for CONFIRMED, and ignores the main driver on a 90/10 binary set: calibration differences, which only RPS sees.
- My synthetic check with the registered `rep_task` code (396 articles, about 10% factual votes, 7 judges):
  - Equal discrimination, different calibration offsets: effects of +82 and +52 points, intervals [37, 140] and [21, 87].
  - Equal calibration, different discrimination: +3 points, intervals including 0.
- So the effect can be roughly 30x the planning effect, and power can be near 1 or near 0, depending on whether the judges differ mainly in calibration.
- "INCONCLUSIVE is likely" and "power at most about 0.5" (`REGISTRATION.md:13`, `README.md:3`, PROTOCOL 7.1 "does not exceed about 0.52") are not supported.
- **Fix:** state "power unknown; it depends mainly on calibration heterogeneity among the 7 judges, from about 0 to about 1". Drop "at most 0.5" and "likely INCONCLUSIVE", or label the Exp 98-based numbers "one arbitrary scenario, not a bound". Add the calibration-shift scenario to the planning file.

**S2 (major, interpretability): a CONFIRMED here would mostly measure "RPS sees calibration, correlation cannot", which is nearly true by construction.**
- PROTOCOL 7.5 admits this, but no registered analysis separates the two.
- **Fix (CPU only, free now):** register two descriptive secondaries:
  - (a) **Calibration-controlled selection:** fit a 1-parameter logit intercept shift per judge on the 100 labeled tasks, apply it to that judge's pool and test forecasts, then rerun the three selectors and the RPS regret. This tests whether RPS selection still wins once constant bias is removed.
  - (b) **Held-out discrimination regret:** test-half AUC or Spearman regret of each selected judge. This scores the correlation selectors on their own terms.
- Both cannot rescue or overturn the primary. Without them a reviewer can dismiss CONFIRMED as "RPS picks the judge that says 'not factual' most".

**S3 (major): a dominated analysis half yields REFUTED that reads as a substantive finding.**
- The pilot gate uses 99 articles. If one judge dominates on the 396 analysis articles, all selectors pick it, the difference is about 0 with a tight interval, and the margin clause (`exp100_lib.py:175`) returns REFUTED.
- The descriptive full-analysis gate (`run_exp100.py:300`) cannot qualify that result.
- **Fix:** pre-register the wording "REFUTED (selectors agree: analysis pool dominated)" whenever the full-analysis gate is DOMINATED, or map that case to INCONCLUSIVE. Decide now; afterwards it is a forking path.

**S4 (minor): the REFUTED/CONFIRMED asymmetry.** CONFIRMED needs both comparators. REFUTED fires if *either* upper bound is below +1, even when the other comparator is significantly positive. This is inherited from Exp 98/99. State it explicitly in 6.4 as intended, with an example.

**S5 (minor): dependence the bootstrap does not cover.** It resamples articles only. 4 systems and the crowd raters are crossed across articles, so system- and worker-level dependence is ignored and the intervals may be anti-conservative. Add "systems (4) crossed, not resampled" to 7.3.

**S6 (OK):** the metrics handle 2 or 3 votes correctly.
- Expected single-vote RPS `F^2 - 2FG + G` (`exp100_lib.py:42-46`) is correct for fractional G.
- CE and TVD use the vote histogram.
- The Spearman and Pearson panels use the vote share; the selectors use the drawn vote.
- An all-same drawn vote (about 1e-5 per split) gives random picks.
- The vote draw and the bootstrap are deterministic for any worker count (`SeedSequence([seed, si, rep])`).
- n < 100 distinct pool tasks raises `ReadinessFailure`, which gives INCONCLUSIVE. Expected distinct pool tasks are about 470, so this is practically unreachable.
- A pilot pass followed by a partial primary fails the elicitation gate (missing ids), which gives INCONCLUSIVE.

**S7 (OK):** multiplicity is one family of two, and CE and TVD have separate descriptive families. The smallest two-sided p, 2/1001, clears Holm.

**S8 (minor, forking paths):**
- (a) `_registered_analysis_guard` returns before any hash check for `--secondary-unanimous` (`run_exp100.py:473-474`), and the full manifest used for the drop list is not checked against the registered hash. Call `require_registered_full_manifest` and `require_registered_input(a.inputs, ...)` there too.
- (b) The `--forecasts` directory is never checked against `OUT_SHA256SUMS_primary.txt`, nor are the records' `registration_commit` and `revision` fields. Verify both in real modes.
- (c) `--mode exploratory` is unrestricted. Commit to reporting every exploratory run that touches analysis votes.

## 4. Compute and stop rules

**P1 (blocker): the primary stage can never start.**
- `launch100.sh:99` runs `cd "$EXP/scripts" && "$PY" -I - …` and then `import run_exp100`. `-I` drops the current directory from `sys.path`. I reproduced this: `ModuleNotFoundError: No module named 'run_exp100'`.
- This is the same bug Exp 99 hit and worked around with a venv symlink, outside the freeze (`99_*/pilot/PILOT_RUN_NOTE_12-20-2026.md:5`). It was copied unfixed.
- After the freeze, fixing it means a new commit, which breaks `launcher_sha256`. Otherwise it needs an unregistered environment hack again.
- **Fix:** add `sys.path.insert(0, ".")` (or `"scripts"` with `cd "$EXP"`) to that heredoc. Add a CPU test that runs every `-I` heredoc's imports.

**P2 (major): the 2 GPU-hour cap can be overridden from the environment.**
- `CAP_SECONDS="${CAP_SECONDS:-7200}"` and `WORK="${WORK:-…}"` (`launch100.sh:14,18`). Setting `CAP_SECONDS` raises the cap; a new `WORK` starts a fresh, empty ledger.
- The 6-hour cap shared with Exp 99 is not checked at all.
- **Fix:**
  - Hard-code `CAP_SECONDS=7200`, or refuse anything else (and anything above the 6-hour cap minus Exp 99's recorded ledger total).
  - Refuse a `WORK` other than the registered one.
  - Record Exp 99's measured GPU-seconds in REGISTRATION.md.
  - `IDLE_MIB` is also overridable. The compute-app check still protects busy GPUs, but pin it too.

**P3 (minor):**
- `timeout -k 30 "$left"` allows up to 30 s of overage, plus the per-judge 60 s charge rounding. State "≤ about 1 minute", or use `left-60`.
- A hard kill can leave a truncated last JSONL line. On resume, `json.loads` crashes (`run_exp100_pilot.py:192`; `run_exp100.py` has the same pattern), which forces manual surgery on the output files. Register a rule: drop the trailing partial line on resume and log it.

**P4 (minor):**
- The checkout cleanliness check ignores untracked files (`--untracked-files=no`, `:45`), and `scripts/` is `sys.path[0]` for the forecast. A stray untracked module there would shadow a library import. Use `--untracked-files=normal` (excluding only `pilot/GO_100_RUN.txt`) or a fresh clone.
- The cap, the ledger and the empty-GPU rule exist only in the launcher. A direct `run_exp100*.py forecast` call with the go note bypasses them. State this in PROTOCOL 5, or have the Python forecast refuse to run unless an env token set by the launcher is present.

**P5 (minor, process):**
- The go note is self-attestable: any agent can write a file quoting the 12-19 sentence plus a hash. REGISTRATION.md:16 concedes that coverage of Exp 100 is not verifiable.
- Same as Exp 99 F7 (partly declined). Either obtain a dated go from Brando naming Exp 100 and the freeze hash, or state plainly in PROTOCOL 5 that the gate is procedural only.

**OK:**
- No secret is printed (token path only, `set +x`, `umask 077`).
- No paid API is called.
- No process is killed.
- The empty-GPU test requires both memory ≤ 1,000 MiB and no compute app, and an empty UUID fails safe.
- The flock is inherited by the child, which blocks a concurrent relaunch.
- The registration hash check runs before any model load.
- The library-version hash is enforced at the primary.
- The go note must name `REG_COMMIT`, which must be on origin/main and recorded in origin/main's REGISTRATION.md.

## 5. Frozen-registration test and REGISTRATION.json

**F1 (major): the Python freeze check is self-referential.**
- `registration_problems()` (`run_exp100_pilot.py:58-72`) compares files with the REGISTRATION.json *in the same checkout*.
- `require_frozen_registration` accepts any 40-hex string and never checks `git rev-parse HEAD`, nor that the JSON equals `git show <commit>:…/REGISTRATION.json`.
- The CPU analysis (`run_exp100.py analyze`) does not go through the launcher. An edited checkout plus a regenerated JSON therefore passes as "registered".
- **Fix:** in `require_frozen_registration`, require all of:
  - HEAD == commit, or a byte-equal JSON at the commit;
  - the commit is an ancestor of origin/main;
  - origin/main's REGISTRATION.md names the commit.
  Write HEAD into the results.

**F2 (minor): recorded hashes that nothing verifies.**
- `manifest_summary_sha256`, `token_stats_sha256` and `write_registration_json_sha256` are recorded but checked by neither `registration_problems` nor `test_registration_is_frozen`.
- `stage1_sample_size_plan/*` and REGISTRATION.md are not hashed.
- The launcher's commit checkout covers these, but the CPU analysis does not (see F1). Add them to `registration_problems`.

**F3 (minor): missing reproducibility pins.**
- No sha256 of the raw annotation CSV or the three XSum parquet files is recorded, only git and Hub revisions. A third party cannot verify the 1,858-row build except by rebuilding.
- Library versions are a hash recorded at pilot time, not a list. Record the CSV and parquet hashes, plus the exact `torch` and `transformers` versions, in the pilot record.

## 6. Other things a main-venue reviewer would flag

- **Population (minor, already stated):** hallucination-flagged subset, about 10% "factual", 2019-20 summarizers. The likely outcome repeats Exp 99's qualifier: every judge at or below the base rate. The headline should then lead with "least-bad judge".
- **Timeline (minor):** PROTOCOL.md was authored after Exp 99's CONFIRMED result. The code design is fixed at `eb4f70f` (12-19, before that result). Cite `eb4f70f` in REGISTRATION.md as evidence of no tuning on Exp 99.
- **Pretraining exposure (minor, stated):** possible exposure of the judges to the XSum annotations. Fine as a stated limit.

---

## Findings table

| id | severity | file | fix |
|---|---|---|---|
| P1 | blocker | pilot/launch100.sh:99 | add `sys.path.insert(0, ".")` in the `-I` pilot-check heredoc; test all `-I` heredocs |
| S1 | major | PROTOCOL.md 7.1, REGISTRATION.md:13, README.md:3, stage1_sample_size_plan/power_planning.py | state power as unknown (≈0 to ≈1, calibration-driven); drop "at most 0.5" and "likely INCONCLUSIVE"; add a calibration-shift scenario |
| S2 | major | PROTOCOL.md 6.6/7.5, run_exp100.py | register intercept-recalibrated selection and held-out AUC/Spearman regret as descriptive secondaries |
| S3 | major | exp100_lib.py:175, PROTOCOL.md 6.4 | fix in advance what a REFUTED under a DOMINATED full-analysis gate means (qualified label or INCONCLUSIVE) |
| P2 | major | pilot/launch100.sh:14,18,19 | hard-code or refuse overrides of CAP_SECONDS, WORK and IDLE_MIB; record Exp 99's GPU use; enforce the 6 h total |
| F1 | major | scripts/run_exp100_pilot.py:58-81 | anchor the freeze check to git HEAD/commit and origin/main, not the local JSON |
| S8 | minor | scripts/run_exp100.py:473-474, analyze | hash-check the unanimous-secondary inputs and full manifest; verify forecast files against OUT_SHA256SUMS; report all exploratory runs |
| 1f | minor | REGISTRATION.md:6,34; REGISTRATION.json:4 | regenerate the JSON after fixes; status PENDING until freeze |
| 1g | minor | scripts/exp100_pilot_lib.py:280,304 | rename `pilot_pool_base_rate_in_sample` on the analysis split |
| 1h | minor | pilot/launch100.sh:136-139 | project from ledger seconds (loads included); fix the comment |
| 1i | minor | PROTOCOL.md 6.7, 7.3 | add a leave-one-vote-out human reference or remove the false "does not exist" claim |
| S4 | minor | PROTOCOL.md 6.4 | state the either/both asymmetry explicitly |
| S5 | minor | PROTOCOL.md 7.3 | add systems and workers as crossed, unresampled factors |
| P3 | minor | pilot/launch100.sh:164; run_exp100*.py forecast | bound the kill overage; register truncated-line recovery on resume |
| P4 | minor | pilot/launch100.sh:45; PROTOCOL.md 5 | check untracked files; state that the cap is launcher-only, or enforce it in Python |
| P5 | minor | PROTOCOL.md 5, REGISTRATION.md:16 | get a go naming Exp 100 and the hash, or call the gate procedural |
| F2 | minor | scripts/run_exp100_pilot.py:58; tests | verify manifest_summary, token_stats, writer and planning hashes |
| F3 | minor | REGISTRATION.json | record CSV and parquet sha256 plus torch/transformers versions |
| L1 | minor | PROTOCOL.md 2 | disclose the 2 identical-summary pairs; cite `eb4f70f` as the pre-Exp-99 design |

**Recommendation: FREEZE AFTER FIXES.** Required before the freeze: P1, P2, F1, S1, S2, S3. Make the minors in the same commit, regenerate REGISTRATION.json, and rerun the tests.

---

# Response to the review (12-21-2026, ub9sc)

Reviewed commit d7e513d; the fixes below are in the freeze commit. Required: P1, P2, F1, S1, S2, S3 all applied.
- P1: the launcher's `python -I` heredoc has the scripts folder on sys.path; a test runs every such heredoc.
- P2: the launcher fixes CAP_SECONDS, IDLE_MIB, CUDA_POOL, WORK, WORK98, REPO_URL and exits 2 on an environment override; the combined 6 GPU-hour limit with Exp 99 (about 2.9 GPU-hours for its primary) is operator-checked, not code-enforced.
- F1: the Python freeze check is anchored to git (JSON byte-equal at the freeze commit, commit named on origin/main, ancestor of origin/main, HEAD or a descendant); HEAD is written into every result.
- S1: power stated as unknown (about 0 to 1, calibration-driven); calibration-shift scenarios added to the planner.
- S2: intercept-recalibrated selection and held-out AUC / Spearman regret registered as descriptive secondaries (outside the Holm family).
- S3: REFUTED under a DOMINATED full-analysis gate becomes INCONCLUSIVE with the label REFUTED-but-dominated.
Minors applied: S4, S5, S8, 1f, 1g, 1h, 1i, P3, F2, L1 (the manifest has one identical-summary pair in analysis and one triple in pilot, not two pairs). Partly: P4 (cap stays launcher-only; untracked-file check added), P5 (go gate stays procedural; go is Brando's 12-19 13:23 "sure do them, make progress, go!" naming the second summary set), F3 (no CSV/parquet hashes exist in the repo; library versions and provenance are captured in future records).
