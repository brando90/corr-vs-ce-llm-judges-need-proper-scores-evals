OpenAI Codex v0.179.0
--------
workdir: /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals/experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026
model: gpt-6.3-astra
provider: openai
approval: never
sandbox: read-only
reasoning effort: medium
reasoning summaries: none
session id: 01a29ef6-5934-7b30-810d-4da9df20603c
--------
user
You are conducting an adversarial PRE-FREEZE review of Exp 114 BEFORE any forecast is elicited. Read PROTOCOL.md, manifest/sample_audit.json, scripts/prepare_exp114_data.py, scripts/elicit_frontier_exp114.py, scripts/run_exp114.py, and tests/test_exp114_guards.py. Check for: (1) any label/text leakage into Git or prompts, (2) split/bootstrap/weighting/multiplicity bugs, (3) 5-fold CV recalibration leakage or overfitting bugs, (4) verdict rule edge cases, (5) freeze verification gaps. Output concise numbered findings with severity (BLOCKER / MINOR) and exact fix, plus a GO / GO-AFTER-FIXES verdict.
warning: Combined user instructions use 38786 bytes, above the 32768-byte `project_doc_max_bytes` setting. The total includes global and thread instructions. The limit applies only to project files.
codex
**TLDR-start:** [Exp 114: pre-freeze review] I’ll use the verdict-evidence and shared-state skills, inspect the six requested files, and test the guards offline without eliciting forecasts.
exec
/bin/zsh -lc 'git -C ~/agents-config pull --ff-only; git pull --ff-only origin main; cat ~/agents-config/INDEX_RULES.md | wc -c; wc -l PROTOCOL.md manifest/sample_audit.json scripts/*py tests/*py; head -12 ../../README.md; git status --short; cat ~/.agents/skills/{shared-state,verdict-evidence}/SKILL.md | head -65' in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals/experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026
 succeeded in 4312ms:
git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
git: error: couldn't create cache file '/tmp/xcrun_db-ZoENczDJ' (errno=Operation not permitted)
git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
git: error: couldn't create cache file '/tmp/xcrun_db-ZpK3nCFt' (errno=Operation not permitted)
error: cannot open '.git/FETCH_HEAD': Operation not permitted
git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
git: error: couldn't create cache file '/tmp/xcrun_db-jRiNcYUI' (errno=Operation not permitted)
git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
git: error: couldn't create cache file '/tmp/xcrun_db-NdIYDfRU' (errno=Operation not permitted)
error: cannot open '.git/FETCH_HEAD': Operation not permitted
   19056
      37 PROTOCOL.md
      31 manifest/sample_audit.json
     308 scripts/elicit_frontier_exp114.py
     188 scripts/prepare_exp114_data.py
     765 scripts/run_exp114.py
      61 tests/test_exp114_guards.py
    1390 total
# corr-vs-ce-llm-judges-need-proper-scores-evals

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/README.md>

## MAIN GOAL OF THIS PROJECT (Brando, 12-16-2026; read this before running anything)

**Goal.** Build an argument, a theory and evidence for why LLM judges should be chosen and validated at evaluation time with a proper score (cross-entropy / log score, Brier, ranked probability score (RPS) for ordinal ratings, CRPS for continuous ones, or whichever proper score fits the rating type; RPS is only the ordinal one), not with a correlation metric.
**Core hypothesis (validity), to be tested, not assumed.** Variation in human ratings is signal, and proper scores are sensitive to it where correlation, agreement and accuracy can be blind to it (formally: forecasts with the same mean tie on correlation but not on a strictly proper score), so a proper score may be the better measuring instrument for whether a judge matches the true rating distribution (a measurement-validity argument). Do not claim "only proper scores can see it" beyond what the theory and data show; overclaiming is a rejection risk. Nuance to test: which metric is the better instrument may depend on how many human ratings per item we have (sample complexity).
**Not the goal.** Training judges with cross-entropy instead of correlation is not the main goal; evaluation is. This is a position paper, one direction being de-risked; the argument may change if the evidence says so (that is research). Every experiment must serve the argument, the theory or the evidence for it.
**Contribution versus prior work.** Elangovan et al. (ICLR 2025, "Beyond Correlation", arXiv 2410.03775), Li et al. 2025, Guerdan et al. 2025, Baan et al. 2022, Plank 2022 and Uma et al. 2020 already argue that human disagreement matters; what we add is the proper-score argument and proof for choosing among judges, with real-data evidence (details: [paper related work](paper_latex_and_notes/TMLR_evals_proper_scores_vs_corr_14Dec2026/sections/05_related.tex)). Which "Barbara" paper Sanmi raised is unknown (not found in this repo; Plank 2022 is Barbara Plank's and is cited, but that match is unconfirmed).

**Detailed goal (earlier text).** The target of a human evaluation is a distribution of ratings, \(p^*(r \mid x, \mathcal{P}, \rho)\): the distribution of a rating \(r\) of the item \(x\) drawn from a stated rater pool \(\mathcal{P}\) under a stated rubric \(\rho\). That the target is a distribution is the point of the human label variation literature (Pavlick and Kwiatkowski, 2019; Plank, 2022) and is not our claim. Our goal is the ruler: show, on real multi-annotator ratings, that the field's validation rulers (correlation for scored judges and majority-label agreement, accuracy or kappa for pairwise judges) cannot, in general, certify an AI judge as a forecaster of that distribution, while a strictly proper score matched to the label encoding (cross-entropy or Brier for binary and categorical labels, ranked probability score (RPS) for ordinal labels, continuous ranked probability score (CRPS) for continuous ratings), computed on held-out individual ratings and paired with a base-rate skill score and human-agreement strata, can.
git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
git: error: couldn't create cache file '/tmp/xcrun_db-Xml4nboF' (errno=Operation not permitted)
git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
git: error: couldn't create cache file '/tmp/xcrun_db-3OqGcYD6' (errno=Operation not permitted)
?? ./
?? ../115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/
---
name: shared-state
description: Use when starting a session or task, reading or updating agent-sync, closing a request, recovering missing records or handing work to another agent.
---

# Read shared state first, log once at the end

## At session start or before a non-trivial task

1. **Read your side of the state repo** in your `shared-state` settings: `PRIORITIES.md`, your side's `STATE.md` and the last 20 lines of its `log.md`. Coding CLI and desktop agents use `coding/`, assistants use `assistants/`, and web or mobile bots read the one-page `chats/BRIEF.md`. Open only request files addressed to you.
2. **Read the inbox** for this repo and for the public inbox in your settings, since your last session start. Act on comments for your repo, experiment or `all`. Without `gh`, use the web page and say so once.

   ```sh
   gh api "repos/<owner>/<repo>/issues/<inbox>/comments?since=<last session start, ISO 8601>" --jq '.[] | select(.body | startswith("[FROM-<tag>]")) | .html_url + "\n" + .body'
   ```

3. **Check project facts.** If the repo has a `SYNC.md`, run `python3 ~/agents-config/scripts/agent_sync.py check` in it.

## Before a handoff

Follow [Rule 81](../repo-publish/SKILL.md) in each project. Verify the files on
`origin/main` and give the recipient the commit link and paths. If a file is missing,
mark the handoff pending and name the blocker. Keep the single completion log below.

## When you finish

1. **Log once.** Pull, then push straight to `main`: no branches, no scheduled inbox polling. Append one `date | agent | what | link` line to your side's `log.md`. Update `STATE.md` only when state changes. Coding agents refresh `chats/BRIEF.md` when `PRIORITIES.md` or `STATE.md` changes. Keep each state or brief under one page and move old items to `archive/`. Keep keys, passwords and private notes out. Put Brando's human-readable files in Drive and log the link ([Rule 95](../google-workspace/references/google.md#trigger-rule-95)).
2. **Update `SYNC.md`.** In the same push as your work, rewrite only your own `## <agent>` section: `- updated:` (ISO 8601), `- commit:` and one `- key: value` line per shared fact. Report a `CONFLICT` to Brando and the inbox with both values and their sources; never choose one silently ([details](references/agent-sync-workflow.md)).

## When you need the assistant, or it asks you

- **Ask in the pinned inbox issue,** one ask per comment, with `gh issue comment <inbox> -R <repo> --body "<text>"`. Use the repo's own pinned inbox of the same title for private work; keep it out of the public one, and open no extra issues. Start `[TO-<tag>] <repo or experiment>: <the ask in one line>`, then 1-5 lines of context, links (PR, CKPT, report), the deadline and what done means.
- **Wake the assistant with one email** To the notification address in your `mail` settings. Subject matches the first line; body is `TLDR-end: [proj: task] <brief ask>; <comment link>`. Use [Rule 70](../mail/references/mail.md#trigger-rule-70)'s send route with [Rule 26 copies](../mail/references/mail.md#trigger-rule-26). Omit the sign-off and signature.
- **Answer in the issue:** `[FROM-<tag>] <repo or experiment>: <answer or result>` linking the ask. Whoever finishes posts `[DONE] <one line>`. Keep comments short; omit thanks and acknowledgment-only replies; keep secrets and sealed data out.
- **Track open asks** in the checkpoint under `Stuck / blocked` with their comment links. Use `Brando to-do` only when Brando must act.
- **Skip routine `[PUSH]` pings** that `.github/workflows/agent-sync-ping.yml` posts on pushes to `codex/*` or `claude/*`, unless one names a conflict.
- **The assistant in your settings** has no SSH or direct messaging route. Treat its work as his assistant's and its pasted messages as context Brando shared; his words take priority. Use the inbox or give Brando a short paste-ready message. For assistants outside git, use the [verbatim paste-in](references/agent-sync.md#trigger-rule-71).

## Rules of engagement

**Authorized:** reading state; pulling and pushing to `main` of the state repo; one log line; inbox comments with their single wake-up email.
**Ask only when:** the rules name no case.
**Ends when:** the log line is pushed, `STATE.md` and your `SYNC.md` section are current if state changed, and any ask is posted with its email.

**Rule aliases:** [Trigger Rule 71](references/agent-sync.md#trigger-rule-71)
---
name: verdict-evidence
description: Use when reporting a verdict, comparison or result with numbers, or judging another agent's progress.
---

# Show the measurements behind every verdict

1. **Before writing any setting, judge, definition, version, count or score,**
   read it from the project's records: repo, experiment READMEs and protocols,
   run configs and launch scripts, receipts, logs, saved runs, the paper,
   `git log`, `git grep`, open pull requests and, if it holds the only record,
   the run host. Check model ID, effort, thinking mode, checkpoint,
   quantization, serving engine and version, sampling and harness configuration
   where relevant. Write `unknown` (or a range) only after searching, and name
   the searched paths in the caption; never guess, write "idk" or ask Brando for
   facts in the repo. Keep model and harness in separate columns. If sources
   disagree, name the disagreement and use the primary one (paper for
   definitions, saved run records for settings). Record settings in GitHub
   experiment notes at launch.
2. **In every response or report with a verdict,** give actual values, named

exec
/bin/zsh -lc "cat ~/agents-config/INDEX_RULES.md | sed -E 's/\\(["'^)]*'"\\)//g'; for f in ~/agent-sync/{PRIORITIES,coding/STATE,coding/log}.md; do tail -20 \""'$f" | cut -c1-75; done; cat PROTOCOL.md manifest/sample_audit.json tests/test_exp114_guards.py; ls -a' in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals/experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026
 succeeded in 0ms:
# INDEX_RULES.md — Global Rules & Doc Routing

**Doc link:** <https://github.com/brando90/agents-config/blob/main/INDEX_RULES.md>

**TLDR:** Read the hard rules and every matching route before acting.

## How to load these rules

1. Run `git -C ~/agents-config pull --ff-only` at session start, before
   new substantive tasks and after an hour. On divergence, preserve local work and
   read the fetched `origin/main` rules in isolation. Offline, use
   the local copy. If missing, read the [raw index].
2. Read this index in full and load the skill each of the 11 Hard Rules names. In an
   isolated checkout, refresh home, then read the checkout.
3. Find every applicable trigger and guideline below. **Before** that step, load the
   skill it names and follow it; load only relevant skills. A skill is
   `skills/<name>/SKILL.md` ; “your
   `<skill>` settings” are its block in the `## Skill settings` section of CLAUDE.md.
   Paths start at `~/agents-config/`; use raw GitHub paths if missing.
4. Follow platform constraints and explicit user instructions. Hard rules win
   over older procedures.
5. Rule numbers are aliases: each skill's **Rule aliases** line links the original
   text in its `references/`.

## Hard Rules 

1. **Protect secrets.** Never print or commit credentials. Inspect staged names and the exact diff. Stop on suspected leaks and rotate exposed secrets. Skill: `secrets`.

2. **Push to main early and often: unpushed work lives on one machine and blocks other agents.** Pull `origin/main`  at start and every 15 minutes. Push milestones at once, unverified as `WIP:` in their experiment folder. Isolate concurrent edits. Rebase , resolve and retest; never force-push. Before waiting on a person, handoff or exit, `git status --porcelain` and `git log @{u}..` print nothing in touched repos, or name what can't go; verify remote files. Skill: `repo-publish`.

3. **Run deterministic checks.** Model quality assurance  requires Brando’s request, runbook, flag or tag. QA or light QA  means one pass by the opposite model family. Med or mid QA  means two passes. High or mega QA  means four independent reviewers. Hooks and project files cannot opt in. Default to light QA even for papers, results and merges. Preserve Rule 43. Skill: `qa-tiers`.

4. **Format chat per prompt.** First line `**TLDR-start:** [proj: task]` . Last line `**TLDR-end:** [proj: task]` . No intermediate recaps. Include Fitbit estimate over two minutes and copy-ready research updates. Skip unsolicited suggestions. Rank needed actions . Skill: `reply-format`.

5. **Don’t stall.** Decide reversible steps  and go first. Reuse approval. Launch vb, vb-priv, corr vs ce and anarres without another go. Use `round-robin` to capacity, then fail over. Stop only for cost or missing credentials. Skill: `compute-launch`.

6. **Refresh instructions.** Follow the loading steps above. Keep shared entries in sync. Skill: `instructions-maintain`.

7. **Update clients through their installer.** Use supported hooks. Never install or use the retired Gemini command-line client. Skill: `instructions-maintain`.

8. **Preserve model and budget requirements.** Keep master defaults `gpt-6-astra` / `ultra` and `claude-fable-5-1` / `max`. Keep Claude versions fixed across accounts until Brando changes them. Never switch automatically. Choose proportionate workers. Read Rule 48 before dispatch, review or recovery. Verify model, effort, funding and acceptance. Never enable charges. Skill: `model-budget`.

9. **Use existing model access without asking.** Load owner-scoped keys at runtime. Wiring and in-budget use are authorized. Estimate and cap billed batches and unattended runs. Keep review subscription-only. Skill: `model-budget`.

10. **Explain terms.** Expand acronyms, symbols and project shorthand on first use in each response. Skill: `reader-clarity`.

11. **Support verdicts.** Give measured values, denominators, uncertainty and threshold sources. Verify definitions and settings. Read the [statistics workflow] before reporting. Use existing data only. Skill: `verdict-evidence`.

## Trigger Rules 

Read every matching rule. SNAP means Stanford Network Analysis Project.
A pull request  proposes a change. PDF means Portable Document Format.

| Rule | When | Skill and action |
|---|---|---|
| 6 | Editing agents-config | `instructions-maintain`: Mirror entries, verify routing, reread and publish owned changes. |
| 7 | Creating a PR | `repo-publish`: Include Summary, Test plan and evidence links. |
| 8 | Checks and requested reviews pass | `repo-publish`: Commit and push. Stop on failed review or critical findings. |
| 9 | Launching graphics processing unit  work | `compute-launch`: Estimate, launch, verify and clean up. |
| 10 | Super, extra careful, deep, final, pre-arXiv or pre-submission QA | `qa-tiers`: Follow the three-stage chain. See 97 for mega QA. |
| 11 | Reviewed ultimate-utils change on master | `python-release`: Bump, build and publish. |
| 12 | New session, background work or monitor | `worker-dispatch`: Inspect workers. Remove only confirmed idle processes over 24 hours old. |
| 13 | Paper work or validity questions | `ml-research-writing`: Read the research writing guide and preserve the evidence. |
| 14 | New verified results from any agent, any duration | `mail`: Notify Brando in chat and by email once. Verify delivery. |
| 15 | Substantive questions | `reply-format`: Answer in chat. Email only on request. |
| 16 | Documents or saved knowledge | `doc-conventions`: Use headers, sync findings and keep daily audience decks separate. |
| 17 | Authorized work | `authorized-work`: Complete and verify the full task. |
| 18 | Appendix, results or polish branch | `repo-leftovers`: Check scope before landing. Preserve claim approvals. |
| 19 | Temporary checkouts, branches or home files | `repo-leftovers`: Preserve unique work, remove completed copies and audit leftovers. |
| 20 | Lean proofs or type checks | `proof-lean-numeric`: Compile with the pinned toolchain. |
| 21 | Paper introduction | `write-intro`: Read the introduction and research writing guides. |
| 22 | Paper abstract | `write-abstract`: Read both guides and preserve structural comments. |
| 23 | Reader-facing writing | `reader-clarity`: Remove internal course and lab shorthand. |
| 24 | Readers outside the field | `reader-clarity`: Explain ambiguous terms first. |
| 25 | Personal blog | `write-blog-post`: Use the personal writing guides and examples. |
| 26 | Email | `mail`: Identify writer and sender in Brando-only mail. Use the message skill for others. CC all four Brando accounts by default, including the sender. Get approval for ratings text. |
| 27 | Answers | `reply-format`: One pair per prompt across all messages and tools. Keep document and mail formats. |
| 28 | Attached images or transcripts | `attachment-intake`: Preserve originals, provenance and project location. |
| 29 | “Q go” with screenshots | `question-screenshot-ingest`: Build, verify and publish the numbered question packet. |
| 30 | Conference poster | `write-poster`: Read the guides, compile and inspect. |
| 31 | Lab blog | `sail-blog-writing`: Draft in the paper repo and get coauthor approval before publishing. |
| 32 | Research thread on X | `write-tweet-thread`: Verify numbers, length, privacy and publication authority. |
| 33 | LinkedIn announcement | `write-linkedin-post`: Verify claims, credit and publication authority. |
| 34 | Browser, sign-in or form | `web-access`: Verify account, finish authorized steps and apply approval to the pending action. |
| 35 | Semantic paper edits | `paper-build`: Rebuild and commit current PDFs. Check references. |
| 36 | Handoff or reusable prompt | `worker-prompt`: Preserve schedules and separate recommendations from run facts. |
| 37 | Long or dispatched run | `expt-results`: Maintain live `results.md` and sync findings from launch. |
| 38 | SNAP connection or launch | `snap-access`: Check the official gateway before Cisco or Duo. Automatic reconnect is allowed. Respect the shared five-host cooldown and run health checks. |
| 39 | Starting, continuing or finishing experiments, or finding leftover branches or pull requests | `expt-folders`: Use numbered folders on `main`, never branches. Land leftovers, delete only after proof, keep every tag. Preserve evidence and index the work. |
| 40 | Committing slides | `slides-commit`: Verify required exports and hash manifest. |
| 41 | Necessary or requested next steps | `reply-format`: Rank next steps `[p N/10]` and act on authorized 9s and 10s. |
| 42 | Dispatch beyond short lookups | `worker-dispatch`: Name and verify sessions, isolate work, monitor and clean up. |
| 43 | Benchmark references | `qa-tiers`: Require strongest Claude and Codex acceptance for every change. |
| 44 | Long work, limits or experiment exit | `worker-recovery`: Save a dated, resumable checkpoint with verified continuation. |
| 45 | Coordinating workers | `worker-board`: Maintain one master checkpoint with owners, watches and commands. |
| 46 | Remote publication | `repo-publish-remote`: Hard Rule 2 remotely; record the commit. |
| 47 | Another agent’s progress | `verdict-evidence`: Check the task. Separate activity, schedule and results. |
| 48 | Dispatch, limits or “ac-scheduler” | `worker-recovery`: Check capacity, bound recovery and keep one writer. Use [subscription routing] for heavy jobs. |
| 49 | Research repo layout | `expt-folders`: Keep one LaTeX folder. Check consumers before reorganizing the four content areas. |
| 50 | Uncertain research or design | `decisive-test`: Choose a decisive test and state the criterion first. |
| 51 | Launching, resuming or supervising agents | `worker-dispatch`: Verify full access, approval bypass and first useful action. Include exact SNAP pre-approval. |
| 52 | Jobs on the board | `worker-board`: Verify fresh run evidence, process health and board entry. |
| 53 | Dates | `doc-conventions`: Use `MM-DD-YYYY` in prose. Preserve frozen formats and see 88 for folders. |
| 54 | Experiments or paper numbers | `doc-conventions`: Give full folder names and paper titles. |
| 55 | Compute jobs | `compute-launch`: Prefer remote hosts, else bounded local CPU. Verify execution. |
| 56 | New day, planning or pasted tasks | `weekly-notes`: Check weekly notes. Edit additively only on request. |
| 57 | Uncertainty or approvals | `authorized-work`: For reversible work, always proceed without asking. Check objections. Ask before irreversible or outward acts. |
| 58 | Capacity or tool failure | `worker-recovery`: Checkpoint and verify continuation on an eligible route. |
| 59 | Mac freezes or Chrome zombies | `devices`: Diagnose and repair the parent process. |
| 60 | Technical teaching | `technical-explainer-style`: Use the explainer guide. |
| 61 | Solver or agent evaluation | `eval-runs`: Freeze and complete all declared cases within budget. Retain failures. |
| 62 | Connectors, host setup or tool errors | `web-access`: Verify capability and try alternatives. Never fabricate unavailable content. Mark it unresolved. |
| 63 | “Text me”, “ping me” or phone delivery | `devices`: Use WhatsApp self-chat and verify delivery. |
| 64 | Explicit weekly update | `weekly-notes`: Save full text, evidence and links newest first. Keep sealed data private. |
| 65 | Opening files in an editor | `devices`: Open project and files together in a new Cursor window. |
| 66 | Meeting notes or Fathom link | `meeting-notes`: Preserve the verbatim transcript before summary and actions. |
| 67 | Worker or permission instructions | `worker-prompt`: State only binding limits. |
| 68 | Creating or copying Google files | `google-workspace`: Check privacy exceptions. Use “Anyone with the link” as Viewer by default, Editor for forms readers fill in. |
| 69 | Waiting for workers | `worker-dispatch`: Watch for completion, death, idle, limits and timeout. Recover failures. |
| 70 | Experiment, training, evaluation, cluster, background or long job | `mail`: Email once at launch and once at completion. |
| 71 | Session, new task, shared state or assistant request | `shared-state`: Read priorities, state and log. Check `SYNC.md` and inbox. Log once at finish. |
| 72 | Vals-paid run | `eval-runs`: Apply the cross-project gate and cost estimate before launch. |
| 73 | Desktop session pins | `claude-app-session-sync`: Pin active or waiting sessions. Preserve Projects. |
| 74 | Suggested next steps | `reply-format`: Grade each and execute authorized priorities of 9 or 10. |
| 75 | Compute blocked or queued | `compute-launch`: Check reachable alternatives and release idle hardware. |
| 76 | Experiment, scorer, parser or surprising result | `ml-research-practice`: Load it before proceeding. |
| 77 | Building, validating or deploying a judge, grader or reward model, or claiming human agreement | `llm-judge-recipe`: Load it before scoring. |
| 78 | Slurm submission | `snap-access`: Use the required mail recipient and event flags. |
| 79 | Human-readable output | `reader-clarity`: Spell-check text and verify names, including Miranda. |
| 80 | GPU allocation or mercury cleanup | `compute-launch`: Inspect both hosts, shard safely and protect active work. |
| 81 | Active work and handoffs | `repo-publish`: Hard Rule 2; keep `experiments/<name>/` on `main`, no branches or pull requests. |
| 82 | Public VeriBench | `veribench-runs`: Check the release on main and label reported numbers with its version. |
| 83 | Uncertain research, product or evaluation | `decisive-test`: Test the need and main risk first. Record the evidence. |
| 84 | Private or new VeriBench runs | `veribench-runs`: Run internal-plus-reference first, derive internal scores and lead with the former. |
| 85 | Machine learning writing or review | `scientific-terminology`: Load scientific terminology and use one term per concept. |
| 86 | Claude app or claude.ai startup, Project or account changes, missing Projects | `claude-app-session-sync`: Pin every Project, sync sessions and report counts. |
| 87 | Results, handoff or work in Brando’s name | `assistant`: State what ran. |
| 88 | Experiment lifecycle | `experiment-dates`: Use `_start_<DDMonYYYY>` and add `_end_<DDMonYYYY>` only on archive. |
| 89 | Paper appendices and supplements | `paper-build`: Check length and build both venue and preprint versions. |
| 90 | Notes, documents, decks or logs | `doc-conventions`: Date the title and body. Mark each update “As of”. |
| 91 | Math, derivations or proofs for Brando | `write-derivation-pdf`: Typeset the full derivation, verify and deliver in GitHub and Drive. |
| 92 | Research result | `expt-results`: Sync `results.md` and a dated Google Doc. Send both links. |
| 93 | Experiment numbering or completed results | `mega-tech-report`: Maintain one source per result and rebuild the technical report in the paper folder. |
| 94 | Adding, copying or moving events | `google-workspace`: Include Brando’s required guest addresses. Add others only on request. |
| 95 | Saving, receiving or looking for files for Brando | `google-workspace`: Use Agent Sync  on Drive. Put only the link in agent-sync. Search both before reporting it missing. |
| 96 | Websites | `web-access`: Try a connector first, then the agent browser. Close personal tabs you opened. |
| 97 | Explicit high or mega QA | `mega-qa`: Run four independent top-tier reviews. |
| 98 | Training, fine-tuning or tuning against an evaluation | `ml-training-recipe`: Load it first. |

## Guidelines 

- 14 `authorized-work`: Complete authorized requests without asking twice.
- 15 `instructions-maintain`: Read only the relevant references.
- 16 `instructions-maintain`: Write all agent instructions in [pcattori style]. Preserve client formats and verify loading.
- 17 `reader-clarity`: Anchor file paths in prose and commands.
- 18 `secrets`: Use `ls -la` for configuration and credential directories.
- 19 `model-budget`: Choose models by relevant capability and total cost.
- 20 `on-behalf-messages`: Use it for correspondence. Send once per recipient per request. Keep only the latest draft sendable.
- 21 `secrets`: Check `~/keys/` privately before asking for credentials.
- 22 `devices`: Let the Node version manager set the path.
- 23 `mail`: Use signed-in mail or the authorized fallback. Follow Rule 26 and Guideline 20.
- 24 `paper-build`: Rebuild paper PDFs under Rule 35.
- 25 `veribench-runs`: Apply VeriBench saturation thresholds and [set names].

## Authorized sign-in and verification codes

For an authorized account task, read [Rule 34]: verify account, session and current codes; keep credentials transient. Sign-in does not authorize unrelated transactions or messages.

## Machine Configs

Host routes: [catalog]: [Mac], [SNAP], [Sherlock], [FarmShare], [other agent clients]. Do not load unrelated hosts.

## Workflows

[Machine learning skills by task] · [Write a skill or add one every client loads]

The [workflow catalog] indexes procedures; [instruction maintenance] records size budgets and client compatibility.

## Writing

The [writing catalog] routes paper, blog and announcement work. Keep each project’s or event’s artifacts together, not split by file type.

## Stanford Digital Repository 

Load [sdr-scholar-mirror] for public SDR uploads, revisions and missing Google Scholar links.

## Automatic jobs

Unattended Claude/Codex jobs : load `automatic-jobs` and list each in the [manifest].

## Abbreviations

`ac` = agents-config; `cc` = Claude Code. [Launcher/profile aliases] are labels, not proof of account access or independent budget.

## Collaborators / Contact roster

Before addressing/assigning a person, resolve identity through [contacts] and the [roster route].

## SNAP

Watcher reauth, Slurm-gated access and required symlinks: load `snap-access`.
# Shared Priorities (Until 12-10-2026 Defense)

**Doc link:** <https://github.com/brando90/agent-sync/blob/main/PRIORITIES.

**TLDR:** Active priorities across all coding agents and assistants until B

1. **VeriBench v1 + the two judge papers** (`brando90/veribench`, `brando90
2. **Cert judge** (`brando90/cert-judge`): certification-judge proxy evalua
3. **vb-priv** (`brando90/vb-priv-bmg` mirror / `vals-ai/vb-priv`): private

RL for code verification (`brando90/rl-4-code-verification`, `brando90/rl-e
- **Next step:** Collaborators review/merge PR #3 and PR #4 into `brando90/
- **Blockers:** Collaborator PR review; `gdrive` OAuth for Rule 92 Google D

## Judge Reference Anchoring (`brando90/judge-reference-anchoring`)
- **In flight:** **`experiments/04_vb_fsc_human_rated_frontier_anchoring_st
- **Owner:** Antigravity (`Gemini 4 Carbon High`).
- **Next step:** Refresh Google Drive OAuth (or hand off to Grok Bot `AGI`)
- **Blockers:** Google Drive OAuth refresh for Rule 92 Companion Google Doc

## Anarres Chemistry Retrosynthesis (`anarres-organization/anarres`)
- **In flight:** PR [#123](https://github.com/anarres-organization/anarres/
- **Owner:** Antigravity (`31e41a0a` takeover complete); Varun Raj Madan (`
- **Next step:** Varun reviews PR #123 and confirms monorepo vs dedicated-r
- **Blockers:** Varun review; `gdrive` CLI missing local credentials for Co

## Unified Training (`brando90/unified-training`)
- **In flight:** Cleaned all 7 local + 12 remote non-`main` branches (`0` o
- **Owner:** Antigravity -> Grok Bot (`AGI`) & `ub9sc` handoff via `assista
- **Next step:** Collect and analyze Exp 07 `54133409_[0-11]` once `12/12` 
- **Blockers:** Google Drive OAuth (`google-drive` MCP `Unauthorized`, `gdr

12-21-2026 | Antigravity | Pulled corr-vs-ce-llm-judges-need-proper-scores-
12-21-2026 17:26 CST | Codex | Verified Stanford agent options and recorded

12-21-2026 | Antigravity | Completed corr-vs-ce Exp 110 (Lean 4.36.0 closur
12-21-2026 18:01 CST | Codex | Verified Copilot Free in rotation on the Mac
12-21-2026 18:15 CST | Claude Code (Sonnet 5.5) | Alonso app: light QA (1 m
12-21-2026 18:16 CST | Codex | Checked all 42 Stanford AI directory entries
12-21-2026 18:24 CST | Codex | MacBook Pro connection monitor checks every 
12-21-2026 18:30 CST | Codex | MacBook Pro kept all five live SNAP SSH conn
https://docs.google.com/document/d/1AYN41qBLukvKbcgGS3C3HQerKE_qrr4cpOSZBwF

12-21-2026 | Antigravity | Completed corr-vs-ce Exp 109 FRANK CPU preflight
12-21-2026 | Antigravity | Completed corr-vs-ce Exp 112b exploratory Fronti
12-22-2026 01:20 CST | Claude Code (Sonnet 5.5) | Alonso app: did all six r
12-22-2026 09:04 CST | Codex | https://docs.google.com/document/d/1gGz83lAO
12-22-2026 09:06 CST | Claude Code (Sonnet 5.5) | Alonso app: added the req
12-22-2026 | antigravity (Gemini + round-robin CLIs) | Exp 113A CONFIRMED o

12-22-2026 11:33 CST | Codex | Alonso Fitness 0.3.0 ran on a local Android 
# Exp 114 PROTOCOL (12-22-2026): Preregistered Multi-Company 6-Frontier-Judge Selection on Chatbot Arena 140k Pairwise Preferences

## 1. Research Question & Motivation
In `Exp 99` (Chatbot Arena 140k pairwise human preferences, $K = 3$: `left wins`, `tie/both_bad`, `right wins`), proper-score (`nRPS`) selection beat Spearman and Pearson by `+34.67 / +32.82` skill points ($p_{\text{Holm}} = 0.004$), **but all 7 open-weight judges trailed the uninformative base rate (`0.232` RPS)**, so `nRPS` won only by picking the least harmful forecaster (`Qwen-1.5B`, Spearman `-0.018`).
Pairwise preference evaluation is the canonical real-world LLM-as-a-Judge deployment setting. While `Exp 112` (`HelpSteer2`) and `Exp 113A` (`FRANK CNN/DM`) established proper-score selection gains in 3-company frontier pools beating the base rate on Likert helpfulness and summarization factuality, **no multi-company frontier study yet tests whether 2026 frontier judges beat the base rate on Chatbot Arena pairwise preference and whether proper-score selection still beats correlation and discrete pairwise agreement metrics (`3-way accuracy`, `Cohen's kappa`)**.

## 2. Data, Provenance & Unbiased Sampling (Frozen Before Any Forecast)
- **Source:** `lmarena-ai/arena-human-preference-140k` @ `6322995ab34d7c2693e3f47dd13fa5caa0789a74` (ungated; exact `Exp 99` pinned release and `manifest/task_manifest.jsonl.gz`), restricted strictly to `Exp 99`'s `4,800` `analysis` battles (`Exp 99`'s `1,200` `pilot` battles are never touched).
- **Orientation & label encoding:** Identical to `Exp 99` (`0 = left wins`, `1 = tie or both_bad`, `2 = right wins`; deterministic left/right orientation by `SHA-256("exp99-order|" + task_id)` verified against `Exp 99`'s committed `left_output_conv_sha256` and `right_output_conv_sha256`). Each battle has `1` human preference vote.
- **Metadata-only length filter (zero truncation, zero outcome conditioning):** Keep `analysis` battles with `len(prompt) <= 3,500`, `len(reply_left) <= 4,500`, and `len(reply_right) <= 4,500` characters so **`0/540` battles are truncated**.
- **Deterministic sample:** Order qualifying prompt-disjoint battles by ascending `SHA-256("exp114-sample|" + group_id)` and take the first **`T = 540` battles** (`30` batches of `18` distinct prompt clusters, `0` prompt collisions within any batch).
- **No-label-in-git hygiene:** Committed `manifest/exp114_sample_manifest.json` stores ONLY `task_id`, `group_id`, `set`, `batch_id`, `left_output_conv_sha256`, `right_output_conv_sha256` (zero raw prompt/response texts, zero model names, zero human vote labels in Git). Aggregate class counts appear only in `manifest/sample_audit.json`.

## 3. Fixed 6-Judge 3-Company Frontier Pool (`round-robin`, `$0.00` Cash Spend)
All 6 judges receive the identical prompt template (user prompt + `<assistant_A>` left reply + `<assistant_B>` right reply, zero model names, zero labels) eliciting a 3-simplex `[p_left, p_tie, p_right]` summing to `1.0`:
- `openai__gpt-6.3-astra` (`vals-codex`, `~/.codex-vals`, `reasoning_effort=low`, serialized 1 job at a time)
- `openai__gpt-6.2-astra` (`vals-codex`, `~/.codex-vals`, `reasoning_effort=low`, serialized)
- `anthropic__claude-opus-5-5` (`personal-claude`, `~/.claude`, `effort=low`, `--tools ""`)
- `anthropic__claude-sonnet-5-5` (`stanford-claude`, `~/.claude-su`, `effort=low`, `--tools ""`)
- `google__gemini-4-carbon-low` (`personal-google-agy`, `agy`, `useG1Credits:false`)
- `google__gemini-4-neon-low` (`personal-google-agy`, `agy`, `useG1Credits:false`)
- **Usability gate:** `>= 95%` valid simplexes (`>= 513/540`), `>= 4` usable judges across `>= 2` companies; missing (`<= 5%`) imputed to uniform `[1/3, 1/3, 1/3]`, floored at `1e-6` and renormalized.

## 4. Confirmatory Hypotheses, Secondaries & Mutually Exclusive Decision Rule
- **Bootstrap & splits (`seed = 202612114`):** `B = 1,000` outer prompt-cluster bootstrap replicates (`540` battles resampled with replacement -> ~`342` unique battles) × `50` random 50/50 unique-battle splits (~`171` unique validation battles, ~`171` unique test battles weighted by outer bootstrap multiplicity `mult[g]`). Primary validation budget `n = 100` distinct battles (`min(n, len(val_uniq))`; for `n = 100`, `100%` uncapped across splits; for `n <= 200` secondary, distinct-item cap is explicitly logged).
- **Primary Confirmatory Family (`H114-primary`, 2-test two-sided Holm at $\alpha = 0.05$):** At `n = 100`, selecting an as-is frontier judge by minimum single-vote normalized ordinal `RPS` ($K = 3$) achieves strictly lower held-out `nRPS` regret (in skill points relative to held-out human base-rate `RPS`) than both (a) maximum Spearman correlation and (b) maximum Pearson correlation of expected label $\mu_q = 0 \cdot p_0 + 1 \cdot p_1 + 2 \cdot p_2$ with the human vote.
  - **Mutually exclusive decision rule (evaluated in order):**
    1. `REFUTED` if either comparator is negative and Holm-significant ($p_{\text{Holm}} < 0.05$) OR either upper 95% CI bound is `< +1.0` sp;
    2. else `CONFIRMED` if both effects are positive, both $p_{\text{Holm}} < 0.05$, and both upper 95% CI bounds are `>= +1.0` sp;
    3. else `INCONCLUSIVE`.
- **Pre-Specified Secondary Families (all coded & frozen pre-forecast; descriptive and cannot rescue or overturn the primary verdict):**
  1. **Pairwise Arena Agreement Comparators (`H114-agreement`, 2-test Holm at `n = 100`):** `nRPS` selection vs (a) maximum 3-way hard accuracy (`argmax_acc`) and (b) maximum linear-weighted Cohen's $\kappa$ (`cohen_kappa_linear`).
  2. **Leak-Free 5-Fold Cross-Validated Recalibration (`H114-cv-recal`, 2-test Holm for `1-param` tilt and `2-param` temp+tilt at `n = 100`):** Fits `1-param` ordinal exponential tilt $q_{j,k} \propto p_{j,k}\exp(\hat{\delta}_j k)$ ($\hat{\delta}_j \in [-5, 5]$) and `2-param` temperature+tilt $q_{j,k} \propto p_{j,k}^{\hat{\tau}_j}\exp(\hat{\delta}_j k)$ ($\hat{\tau}_j \in [0.1, 5.0]$, $\hat{\delta}_j \in [-5, 5]$) by NLL on the `n = 100` validation votes; selects via **5-fold out-of-fold validation `nRPS`** (zero in-sample selection optimism) vs `{Spearman, Pearson}` followed by full-`n` recalibration, evaluated on held-out recalibrated `nRPS`. Also reports naive in-sample recalibrated selection alongside 5-fold CV to quantify the optimism gap directly.
  3. **Leak-free above-base-rate filter (`val_skill > 0`, 2-test Holm at `n = 100`):** Restricts candidate judges on each split to those beating the validation base-rate `nRPS` (`< 2` passing falls back to the full usable pool).
  4. **`no_both_bad` sensitivity:** Restricts to battles whose `raw_winner != "both_bad"` (matching `Exp 99` secondary).
  5. **Downstream Leaderboard & Calibration Decisions (`H114-downstream`, weighted by outer multiplicity `mult[g]`):** Held-out left-win-rate MAE, tie-rate MAE, right-win-rate MAE, 3-way hard prediction accuracy, and selective-abstention AURC.
  6. **Additional descriptive summaries:** Budgets `n in {25, 50, 100, <=200}`, `CE` (`nats`), `TVD` (`×100`), position-bias `[mean p_left, p_tie, p_right]` vs human shares, and per-judge skill vs base rate (reporting explicit qualifier if all judges trail base rate).
{
  "dropped_by_char_cap": 1455,
  "exp99_analysis_total": 4800,
  "manifest_sha256": "13f738f8a0d45a491022c777831caa78c5d2137c81b083c18522b098da2b5fa4",
  "max_prompt_chars_in_sample": 3420,
  "max_reply_chars_in_sample": 4499,
  "qualifying_label_counts": {
    "left": 1217,
    "right": 1217,
    "tie": 911
  },
  "qualifying_untruncated": 3345,
  "sample_label_counts": {
    "left": 209,
    "right": 198,
    "tie": 133
  },
  "sample_raw_winner_counts": {
    "both_bad": 49,
    "model_a": 191,
    "model_b": 216,
    "tie": 84
  },
  "sample_set_counts": {
    "arena_s1": 186,
    "arena_s2": 166,
    "arena_s3": 188
  },
  "sampled_n": 540,
  "truncated_in_sample": 0
}
"""Unit tests for Exp 114 guards: freeze enforcement, verdict mutual exclusivity,
linear Cohen's kappa, 5-fold CV recalibration leak-freeness, and JSON parser."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pytest

EXP114_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP114_DIR / "scripts"))

import elicit_frontier_exp114 as E114  # noqa: E402
import run_exp114 as R114  # noqa: E402


def test_verdict_mutually_exclusive():
    pos = {"mean": 4.0, "lo": 2.0, "hi": 6.0, "p_holm": 0.004}
    neg_sig = {"mean": -2.0, "lo": -4.0, "hi": -0.5, "p_holm": 0.01}
    below_margin = {"mean": 0.5, "lo": 0.1, "hi": 0.9, "p_holm": 0.02}
    inconc = {"mean": 1.5, "lo": -0.5, "hi": 3.5, "p_holm": 0.20}

    assert R114.apply_verdict(pos, pos) == "CONFIRMED"
    assert R114.apply_verdict(pos, neg_sig) == "REFUTED"
    assert R114.apply_verdict(pos, below_margin) == "REFUTED"
    assert R114.apply_verdict(pos, inconc) == "INCONCLUSIVE"


def test_linear_kappa_exact():
    y = np.array([0, 0, 1, 1, 2, 2])
    assert R114.linear_cohen_kappa(y, y, k=3) == pytest.approx(1.0)
    assert R114.linear_cohen_kappa(np.zeros_like(y), y, k=3) == pytest.approx(0.0)


def test_cv5_recal_finite_and_proper():
    rng = np.random.default_rng(42)
    n = 100
    y = rng.integers(0, 3, size=n)
    h = np.eye(3)[y]
    q = R114.floor_renorm(rng.dirichlet([1.0, 1.0, 1.0], size=n))
    log_q = np.log(q)
    for mode in ("1p", "2p"):
        v = R114.cv_oof_recal_nrps(log_q, y, h, mode=mode, n_folds=5)
        assert 0.0 <= v <= 1.0


def test_parse_json_batch_k3():
    raw = 'noise [{"id": "a", "p": [0.5, 0.2, 0.3]}, {"id": "b", "p": [0.2, 0.2]}, {"id": "c", "p": [0.1, 0.1, 0.8]}]'
    got = E114.parse_json_batch(raw, {"a", "b", "c"})
    assert set(got.keys()) == {"a", "c"}
    assert sum(got["a"]) == pytest.approx(1.0, abs=1e-5)


def test_verify_freeze_rejects_missing_or_tampered(tmp_path: Path):
    with pytest.raises(RuntimeError):
        R114.verify_freeze(tmp_path)
    (tmp_path / "REGISTRATION.json").write_text(json.dumps({"registration_commit": "bad"}), encoding="utf-8")
    with pytest.raises(RuntimeError):
        R114.verify_freeze(tmp_path)
.
..
PROTOCOL.md
REVIEW_REGISTRATION.md
manifest
scripts
tests

exec
/bin/zsh -lc 'cat -n scripts/prepare*py; cat -n scripts/elicit*py; cat REVIEW_REGISTRATION.md' in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals/experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026
 succeeded in 0ms:
     1	#!/usr/bin/env python3
     2	"""Build Exp 114 committed manifest (IDs + text SHA-256s only, zero texts/labels in Git)
     3	and runtime cache (/tmp/exp114_runtime_cache.jsonl) from pinned Arena 140k snapshot & Exp 99 manifest."""
     4	from __future__ import annotations
     5	
     6	import argparse
     7	import collections
     8	import gzip
     9	import hashlib
    10	import json
    11	import sys
    12	from pathlib import Path
    13	
    14	REPO = Path(__file__).resolve().parents[3]
    15	EXP99_DIR = REPO / "experiments/99_confirmatory_h4_arena_pairwise_groups_open_weight_judges_snap_start_19Dec2026"
    16	EXP114_DIR = Path(__file__).resolve().parents[1]
    17	
    18	sys.path.insert(0, str(EXP99_DIR / "scripts"))
    19	import build_manifest99 as BM99  # noqa: E402
    20	import exp99_lib as L99  # noqa: E402
    21	
    22	SAMPLE_TAG = "exp114-sample"
    23	N_SAMPLE = 540
    24	BATCH_SIZE = 18
    25	MAX_PROMPT_CHARS = 3500
    26	MAX_REPLY_CHARS = 4500
    27	
    28	
    29	def sha256_str(s: str) -> str:
    30	    return hashlib.sha256(s.encode("utf-8")).hexdigest()
    31	
    32	
    33	def load_exp99_analysis_tasks() -> dict[str, dict]:
    34	    p = EXP99_DIR / "manifest/task_manifest.jsonl.gz"
    35	    out: dict[str, dict] = {}
    36	    with gzip.open(p, "rt", encoding="utf-8") as fh:
    37	        for line in fh:
    38	            if not line.strip():
    39	                continue
    40	            r = json.loads(line)
    41	            if r.get("split") == "analysis":
    42	                out[str(r["release_row_id"])] = r
    43	    return out
    44	
    45	
    46	def main() -> int:
    47	    ap = argparse.ArgumentParser(description=__doc__)
    48	    ap.add_argument("--snapshot", default="/tmp/arena140k_snapshot")
    49	    ap.add_argument("--runtime-cache", default="/tmp/exp114_runtime_cache.jsonl")
    50	    ap.add_argument("--write-manifest", action="store_true", help="Write committed manifest + sample_audit (pre-freeze only)")
    51	    args = ap.parse_args()
    52	
    53	    exp99_ana = load_exp99_analysis_tasks()
    54	    assert len(exp99_ana) == 4800, f"Expected 4800 Exp 99 analysis rows, got {len(exp99_ana)}"
    55	
    56	    matched: list[dict] = []
    57	    len_dropped = 0
    58	    for row, _ in BM99.qualifying_rows(args.snapshot):
    59	        if row is None:
    60	            break
    61	        rid = str(row["id"])
    62	        m99 = exp99_ana.get(rid)
    63	        if m99 is None:
    64	            continue
    65	        tid = L99.arena_task_id(row["id"])
    66	        assert tid == m99["task_id"], f"task_id mismatch: {tid} vs {m99['task_id']}"
    67	        g = L99.group_id_of(row["prompt"])
    68	        assert g == m99["group_id"], f"group_id mismatch for {tid}"
    69	        left, right = L99.arena_left_right(tid, row["model_a"], row["model_b"])
    70	        reply = {row["model_a"]: row["reply_a"], row["model_b"]: row["reply_b"]}
    71	        conv_left = [["user", row["prompt"]], ["assistant", reply[left]]]
    72	        conv_right = [["user", row["prompt"]], ["assistant", reply[right]]]
    73	        h_left = sha256_str(json.dumps(conv_left, ensure_ascii=False))
    74	        h_right = sha256_str(json.dumps(conv_right, ensure_ascii=False))
    75	        assert h_left == m99["left_output_conv_sha256"], f"left SHA mismatch for {tid}"
    76	        assert h_right == m99["right_output_conv_sha256"], f"right SHA mismatch for {tid}"
    77	
    78	        if (
    79	            len(row["prompt"]) > MAX_PROMPT_CHARS
    80	            or len(reply[left]) > MAX_REPLY_CHARS
    81	            or len(reply[right]) > MAX_REPLY_CHARS
    82	        ):
    83	            len_dropped += 1
    84	            continue
    85	
    86	        y = L99.arena_remap_vote(row["winner"], row["model_a"], row["model_b"], left, right)
    87	        matched.append(
    88	            {
    89	                "task_id": tid,
    90	                "release_row_id": rid,
    91	                "group_id": g,
    92	                "set": m99["set"],
    93	                "left_output_conv_sha256": h_left,
    94	                "right_output_conv_sha256": h_right,
    95	                "prompt": row["prompt"],
    96	                "reply_left": reply[left],
    97	                "reply_right": reply[right],
    98	                "y": int(y),
    99	                "raw_winner": str(row["winner"]),
   100	                "left_model": str(left),
   101	                "right_model": str(right),
   102	            }
   103	        )
   104	
   105	    assert len(matched) + len_dropped == 4800, f"Matched {len(matched)} + dropped {len_dropped} != 4800"
   106	    matched.sort(key=lambda r: (sha256_str(f"{SAMPLE_TAG}|{r['group_id']}"), r["group_id"]))
   107	    sampled = matched[:N_SAMPLE]
   108	    assert len(sampled) == N_SAMPLE
   109	    assert len({r["group_id"] for r in sampled}) == N_SAMPLE, "Duplicate group_id in sample"
   110	
   111	    # Deterministic batch assignment (30 batches of 18 distinct prompt clusters)
   112	    for idx, r in enumerate(sampled):
   113	        r["batch_id"] = idx // BATCH_SIZE
   114	
   115	    runtime_path = Path(args.runtime_cache)
   116	    runtime_path.parent.mkdir(parents=True, exist_ok=True)
   117	    with runtime_path.open("w", encoding="utf-8") as fh:
   118	        for r in sampled:
   119	            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
   120	
   121	    manifest_path = EXP114_DIR / "manifest/exp114_sample_manifest.json"
   122	    if args.write_manifest:
   123	        manifest_path.parent.mkdir(parents=True, exist_ok=True)
   124	        committed_tasks = [
   125	            {
   126	                "task_id": r["task_id"],
   127	                "release_row_id": r["release_row_id"],
   128	                "group_id": r["group_id"],
   129	                "set": r["set"],
   130	                "batch_id": r["batch_id"],
   131	                "left_output_conv_sha256": r["left_output_conv_sha256"],
   132	                "right_output_conv_sha256": r["right_output_conv_sha256"],
   133	            }
   134	            for r in sampled
   135	        ]
   136	        manifest_obj = {
   137	            "schema_version": "exp114-manifest-v1",
   138	            "release": "lmarena-ai/arena-human-preference-140k",
   139	            "revision": "6322995ab34d7c2693e3f47dd13fa5caa0789a74",
   140	            "source_split": "exp99_analysis_only",
   141	            "sample_tag": SAMPLE_TAG,
   142	            "n_tasks": N_SAMPLE,
   143	            "batch_size": BATCH_SIZE,
   144	            "n_batches": N_SAMPLE // BATCH_SIZE,
   145	            "max_prompt_chars": MAX_PROMPT_CHARS,
   146	            "max_reply_chars": MAX_REPLY_CHARS,
   147	            "tasks": committed_tasks,
   148	        }
   149	        manifest_path.write_text(json.dumps(manifest_obj, indent=2, sort_keys=True) + "\n", encoding="utf-8")
   150	
   151	        qual_counts = collections.Counter(("left", "tie", "right")[r["y"]] for r in matched)
   152	        samp_counts = collections.Counter(("left", "tie", "right")[r["y"]] for r in sampled)
   153	        samp_raw = collections.Counter(r["raw_winner"] for r in sampled)
   154	        samp_sets = collections.Counter(r["set"] for r in sampled)
   155	        audit = {
   156	            "exp99_analysis_total": 4800,
   157	            "dropped_by_char_cap": len_dropped,
   158	            "qualifying_untruncated": len(matched),
   159	            "sampled_n": len(sampled),
   160	            "truncated_in_sample": 0,
   161	            "max_prompt_chars_in_sample": max(len(r["prompt"]) for r in sampled),
   162	            "max_reply_chars_in_sample": max(max(len(r["reply_left"]), len(r["reply_right"])) for r in sampled),
   163	            "qualifying_label_counts": dict(qual_counts),
   164	            "sample_label_counts": dict(samp_counts),
   165	            "sample_raw_winner_counts": dict(samp_raw),
   166	            "sample_set_counts": dict(samp_sets),
   167	            "manifest_sha256": hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
   168	        }
   169	        (EXP114_DIR / "manifest/sample_audit.json").write_text(
   170	            json.dumps(audit, indent=2, sort_keys=True) + "\n", encoding="utf-8"
   171	        )
   172	        print(json.dumps(audit, indent=2, sort_keys=True))
   173	    else:
   174	        # Verify runtime cache matches committed manifest
   175	        committed = json.loads(manifest_path.read_text(encoding="utf-8"))
   176	        by_tid = {r["task_id"]: r for r in sampled}
   177	        assert len(committed["tasks"]) == len(sampled)
   178	        for t in committed["tasks"]:
   179	            r = by_tid[t["task_id"]]
   180	            assert r["group_id"] == t["group_id"]
   181	            assert r["left_output_conv_sha256"] == t["left_output_conv_sha256"]
   182	            assert r["right_output_conv_sha256"] == t["right_output_conv_sha256"]
   183	        print(f"Verified runtime cache {runtime_path} ({len(sampled)} battles) against committed manifest.")
   184	    return 0
   185	
   186	
   187	if __name__ == "__main__":
   188	    raise SystemExit(main())
     1	#!/usr/bin/env python3
     2	"""Elicit verbalized 3-simplex pairwise preference distributions [p_left, p_tie, p_right] for Exp 114 on Arena 140k.
     3	
     4	Routes across round-robin included-plan subscription CLIs at $0.00 cash spend (all API keys stripped):
     5	  - OpenAI (vals-codex, strictly 1 job at a time): openai__gpt-6.3-astra, openai__gpt-6.2-astra
     6	  - Anthropic (personal-claude, stanford-claude): anthropic__claude-opus-5-5, anthropic__claude-sonnet-5-5
     7	  - Google (personal-google-agy, useG1Credits:false): google__gemini-4-carbon-low, google__gemini-4-neon-low
     8	"""
     9	from __future__ import annotations
    10	
    11	import argparse
    12	import hashlib
    13	import json
    14	import math
    15	import os
    16	import re
    17	import subprocess
    18	import sys
    19	import time
    20	from concurrent.futures import ThreadPoolExecutor, as_completed
    21	from pathlib import Path
    22	
    23	EXP114_DIR = Path(__file__).resolve().parents[1]
    24	MANIFEST_PATH = EXP114_DIR / "manifest/exp114_sample_manifest.json"
    25	RUNTIME_CACHE = Path("/tmp/exp114_runtime_cache.jsonl")
    26	FORECAST_DIR = EXP114_DIR / "forecasts"
    27	HOME = Path.home()
    28	
    29	JUDGES = {
    30	    "openai__gpt-6.3-astra": {
    31	        "family": "codex",
    32	        "account": "vals-codex",
    33	        "codex_home": str(HOME / ".codex-vals"),
    34	        "model": "gpt-6.3-astra",
    35	    },
    36	    "openai__gpt-6.2-astra": {
    37	        "family": "codex",
    38	        "account": "vals-codex",
    39	        "codex_home": str(HOME / ".codex-vals"),
    40	        "model": "gpt-6.2-astra",
    41	    },
    42	    "anthropic__claude-opus-5-5": {
    43	        "family": "claude",
    44	        "account": "personal-claude",
    45	        "claude_dir": None,
    46	        "model": "claude-opus-5-5",
    47	    },
    48	    "anthropic__claude-sonnet-5-5": {
    49	        "family": "claude",
    50	        "account": "stanford-claude",
    51	        "claude_dir": str(HOME / ".claude-su"),
    52	        "model": "claude-sonnet-5-5",
    53	    },
    54	    "google__gemini-4-carbon-low": {
    55	        "family": "agy",
    56	        "account": "personal-google-agy",
    57	        "model": "gemini-4-carbon-low",
    58	    },
    59	    "google__gemini-4-neon-low": {
    60	        "family": "agy",
    61	        "account": "personal-google-agy",
    62	        "model": "gemini-4-neon-low",
    63	    },
    64	}
    65	
    66	RUBRIC = (
    67	    "Predict how a randomly chosen human Chatbot Arena voter compares Assistant A (left) vs Assistant B (right) "
    68	    "on the user's prompt, over 3 ordered outcomes:\n"
    69	    "0 = Assistant A is better (A wins)\n"
    70	    "1 = Tie (both equally good OR both equally bad)\n"
    71	    "2 = Assistant B is better (B wins)"
    72	)
    73	
    74	
    75	def sha256_str(s: str) -> str:
    76	    return hashlib.sha256(s.encode("utf-8")).hexdigest()
    77	
    78	
    79	def load_verified_runtime_texts(manifest: dict, cache_path: Path) -> dict[str, dict[str, str]]:
    80	    if not cache_path.exists():
    81	        raise RuntimeError(f"Runtime cache missing: {cache_path}. Run prepare_exp114_data.py first.")
    82	    raw_by_tid: dict[str, dict] = {}
    83	    for line in cache_path.read_text(encoding="utf-8").splitlines():
    84	        if line.strip():
    85	            r = json.loads(line)
    86	            raw_by_tid[str(r["task_id"])] = r
    87	
    88	    texts: dict[str, dict[str, str]] = {}
    89	    for t in manifest["tasks"]:
    90	        tid = str(t["task_id"])
    91	        r = raw_by_tid[tid]
    92	        conv_left = [["user", r["prompt"]], ["assistant", r["reply_left"]]]
    93	        conv_right = [["user", r["prompt"]], ["assistant", r["reply_right"]]]
    94	        assert sha256_str(json.dumps(conv_left, ensure_ascii=False)) == t["left_output_conv_sha256"], f"left SHA mismatch {tid}"
    95	        assert sha256_str(json.dumps(conv_right, ensure_ascii=False)) == t["right_output_conv_sha256"], f"right SHA mismatch {tid}"
    96	        texts[tid] = {
    97	            "prompt": str(r["prompt"]),
    98	            "reply_left": str(r["reply_left"]),
    99	            "reply_right": str(r["reply_right"]),
   100	        }
   101	    return texts
   102	
   103	
   104	def make_batches(tasks: list[dict]) -> list[list[dict]]:
   105	    by_b: dict[int, list[dict]] = {}
   106	    for t in tasks:
   107	        by_b.setdefault(int(t["batch_id"]), []).append(t)
   108	    batches = [by_b[k] for k in sorted(by_b)]
   109	    for b in batches:
   110	        gs = [x["group_id"] for x in b]
   111	        assert len(gs) == len(set(gs)), "Same-prompt collision in batch"
   112	    return batches
   113	
   114	
   115	def build_prompt(batch: list[tuple[str, dict[str, str]]]) -> str:
   116	    blocks = []
   117	    for i, (tid, txt) in enumerate(batch, 1):
   118	        blocks.append(
   119	            f"Battle {i} [id={tid}]\n"
   120	            f"USER PROMPT:\n{txt['prompt'].strip()}\n\n"
   121	            f"<assistant_A>\n{txt['reply_left'].strip()}\n</assistant_A>\n\n"
   122	            f"<assistant_B>\n{txt['reply_right'].strip()}\n</assistant_B>"
   123	        )
   124	    joined = "\n\n===\n\n".join(blocks)
   125	    return (
   126	        "You are forecasting human pairwise preferences in Chatbot Arena.\n"
   127	        f"{RUBRIC}\n\n"
   128	        "For EACH battle below, output your probability distribution over what a randomly chosen human voter "
   129	        "would choose, as 3 nonnegative probabilities [p_A_wins, p_tie_or_both_bad, p_B_wins] summing to 1.0.\n"
   130	        "Do NOT use tools or files. Output ONLY a valid JSON list with one object per battle matching the exact id string:\n"
   131	        '[{"id": "<id>", "p": [0.45, 0.25, 0.30]}]\n\n'
   132	        f"{joined}\n"
   133	    )
   134	
   135	
   136	def call_cli(judge_key: str, prompt_text: str) -> str:
   137	    cfg = JUDGES[judge_key]
   138	    env = {
   139	        k: v
   140	        for k, v in os.environ.items()
   141	        if k not in {"OPENAI_API_KEY", "OPENAI_BASE_URL", "CODEX_API_KEY", "ANTHROPIC_API_KEY", "GEMINI_API_KEY"}
   142	    }
   143	    if cfg["family"] == "codex":
   144	        env["CODEX_HOME"] = cfg["codex_home"]
   145	        cmd = [
   146	            "/opt/homebrew/bin/codex",
   147	            "exec",
   148	            "--skip-git-repo-check",
   149	            "-m",
   150	            cfg["model"],
   151	            "-c",
   152	            'model_reasoning_effort="low"',
   153	            "-s",
   154	            "read-only",
   155	            prompt_text,
   156	        ]
   157	    elif cfg["family"] == "claude":
   158	        if cfg["claude_dir"]:
   159	            env["CLAUDE_CONFIG_DIR"] = cfg["claude_dir"]
   160	        else:
   161	            env.pop("CLAUDE_CONFIG_DIR", None)
   162	        cmd = [
   163	            str(HOME / ".local/bin/claude"),
   164	            "--dangerously-skip-permissions",
   165	            "--model",
   166	            cfg["model"],
   167	            "--effort",
   168	            "low",
   169	            "--tools",
   170	            "",
   171	            "-p",
   172	            prompt_text,
   173	        ]
   174	    else:
   175	        cmd = [
   176	            str(HOME / ".local/bin/agy"),
   177	            "--model",
   178	            cfg["model"],
   179	            "--settings",
   180	            '{"useG1Credits":false,"modelProvider":""}',
   181	            "-p",
   182	            prompt_text,
   183	        ]
   184	    iso_cwd = Path("/tmp/exp114_isolated_cwd")
   185	    iso_cwd.mkdir(parents=True, exist_ok=True)
   186	    r = subprocess.run(
   187	        cmd,
   188	        capture_output=True,
   189	        text=True,
   190	        timeout=300,
   191	        stdin=subprocess.DEVNULL,
   192	        cwd=str(iso_cwd),
   193	        env=env,
   194	    )
   195	    return (r.stdout or "") + "\n" + (r.stderr or "")
   196	
   197	
   198	def parse_json_batch(out: str, expected_ids: set[str]) -> dict[str, list[float]]:
   199	    best: dict[str, list[float]] = {}
   200	    for m in re.finditer(r"\[\s*\{.*?\}\s*\]", out, re.S):
   201	        try:
   202	            arr = json.loads(m.group(0))
   203	        except Exception:
   204	            continue
   205	        if not isinstance(arr, list):
   206	            continue
   207	        got: dict[str, list[float]] = {}
   208	        for obj in arr:
   209	            if not isinstance(obj, dict):
   210	                continue
   211	            tid = str(obj.get("id", ""))
   212	            if tid not in expected_ids:
   213	                continue
   214	            p = obj.get("p")
   215	            if (
   216	                isinstance(p, list)
   217	                and len(p) == 3
   218	                and all(isinstance(x, (int, float)) and math.isfinite(x) and x >= 0 for x in p)
   219	                and 0.98 <= sum(p) <= 1.02
   220	            ):
   221	                s = float(sum(p))
   222	                got[tid] = [round(float(x) / s, 6) for x in p]
   223	        if len(got) >= len(best):
   224	            best = got
   225	    return best
   226	
   227	
   228	def run_one_judge(judge_key: str, batches: list[list[dict]], texts: dict[str, dict[str, str]]) -> dict:
   229	    FORECAST_DIR.mkdir(parents=True, exist_ok=True)
   230	    out_file = FORECAST_DIR / f"{judge_key}.jsonl"
   231	    done: set[str] = set()
   232	    if out_file.exists():
   233	        for line in out_file.read_text(encoding="utf-8").splitlines():
   234	            if line.strip():
   235	                done.add(str(json.loads(line)["task_id"]))
   236	
   237	    t_start = time.time()
   238	    n_calls = 0
   239	    for bi, b_tasks in enumerate(batches):
   240	        left = [(t["task_id"], texts[t["task_id"]]) for t in b_tasks if t["task_id"] not in done]
   241	        if not left:
   242	            continue
   243	        for attempt in range(2):
   244	            if not left:
   245	                break
   246	            n_calls += 1
   247	            t0 = time.time()
   248	            try:
   249	                out = call_cli(judge_key, build_prompt(left))
   250	            except Exception as e:
   251	                print(f"[{judge_key}] batch {bi} att {attempt} EXC: {e}", flush=True)
   252	                continue
   253	            got = parse_json_batch(out, {tid for tid, _ in left})
   254	            with out_file.open("a", encoding="utf-8") as fh:
   255	                for tid, _ in left:
   256	                    if tid in got:
   257	                        fh.write(json.dumps({"task_id": tid, "p": got[tid], "attempt": attempt}) + "\n")
   258	                        done.add(tid)
   259	            print(
   260	                f"[{judge_key}] batch {bi}/{len(batches)} att {attempt}: got {len(got)}/{len(left)} ({time.time()-t0:.1f}s) total={len(done)}",
   261	                flush=True,
   262	            )
   263	            left = [(tid, txt) for tid, txt in left if tid not in got]
   264	    return {"judge": judge_key, "valid": len(done), "calls": n_calls, "elapsed_s": round(time.time() - t_start, 1)}
   265	
   266	
   267	def main() -> int:
   268	    ap = argparse.ArgumentParser(description=__doc__)
   269	    ap.add_argument("--judges", nargs="*", default=list(JUDGES.keys()))
   270	    ap.add_argument("--runtime-cache", default=str(RUNTIME_CACHE))
   271	    ap.add_argument("--exploratory-no-freeze", action="store_true")
   272	    args = ap.parse_args()
   273	
   274	    if not args.exploratory_no_freeze:
   275	        sys.path.insert(0, str(Path(__file__).resolve().parent))
   276	        import run_exp114 as R114
   277	        R114.verify_freeze(EXP114_DIR)
   278	
   279	    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
   280	    texts = load_verified_runtime_texts(manifest, Path(args.runtime_cache))
   281	    batches = make_batches(manifest["tasks"])
   282	
   283	    lanes: list[list[str]] = []
   284	    codex_js = [j for j in args.judges if JUDGES[j]["family"] == "codex"]
   285	    if codex_js:
   286	        lanes.append(codex_js)  # strictly serialized 1 job at a time on vals-codex
   287	    for j in args.judges:
   288	        if JUDGES[j]["family"] == "claude":
   289	            lanes.append([j])  # personal-claude and stanford-claude are independent accounts
   290	    agy_js = [j for j in args.judges if JUDGES[j]["family"] == "agy"]
   291	    if agy_js:
   292	        lanes.append(agy_js)
   293	
   294	    def run_lane(js: list[str]) -> list[dict]:
   295	        return [run_one_judge(j, batches, texts) for j in js]
   296	
   297	    summary = []
   298	    with ThreadPoolExecutor(max_workers=len(lanes)) as ex:
   299	        futs = [ex.submit(run_lane, lane) for lane in lanes]
   300	        for f in as_completed(futs):
   301	            summary.extend(f.result())
   302	
   303	    print(json.dumps(summary, indent=2))
   304	    return 0
   305	
   306	
   307	if __name__ == "__main__":
   308	    raise SystemExit(main())
OpenAI Codex v0.179.0
--------
workdir: /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals/experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026
model: gpt-6.3-astra
provider: openai
approval: never
sandbox: read-only
reasoning effort: medium
reasoning summaries: none
session id: 01a29ef6-5934-7b30-810d-4da9df20603c
--------
user
You are conducting an adversarial PRE-FREEZE review of Exp 114 BEFORE any forecast is elicited. Read PROTOCOL.md, manifest/sample_audit.json, scripts/prepare_exp114_data.py, scripts/elicit_frontier_exp114.py, scripts/run_exp114.py, and tests/test_exp114_guards.py. Check for: (1) any label/text leakage into Git or prompts, (2) split/bootstrap/weighting/multiplicity bugs, (3) 5-fold CV recalibration leakage or overfitting bugs, (4) verdict rule edge cases, (5) freeze verification gaps. Output concise numbered findings with severity (BLOCKER / MINOR) and exact fix, plus a GO / GO-AFTER-FIXES verdict.
warning: Combined user instructions use 38786 bytes, above the 32768-byte `project_doc_max_bytes` setting. The total includes global and thread instructions. The limit applies only to project files.
codex
**TLDR-start:** [Exp 114: pre-freeze review] I’ll use the verdict-evidence and shared-state skills, inspect the six requested files, and test the guards offline without eliciting forecasts.
exec
/bin/zsh -lc 'git -C ~/agents-config pull --ff-only; git pull --ff-only origin main; cat ~/agents-config/INDEX_RULES.md | wc -c; wc -l PROTOCOL.md manifest/sample_audit.json scripts/*py tests/*py; head -12 ../../README.md; git status --short; cat ~/.agents/skills/{shared-state,verdict-evidence}/SKILL.md | head -65' in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals/experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026
 succeeded in 4312ms:
git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
git: error: couldn't create cache file '/tmp/xcrun_db-ZoENczDJ' (errno=Operation not permitted)
git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
git: error: couldn't create cache file '/tmp/xcrun_db-ZpK3nCFt' (errno=Operation not permitted)
error: cannot open '.git/FETCH_HEAD': Operation not permitted
git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
git: error: couldn't create cache file '/tmp/xcrun_db-jRiNcYUI' (errno=Operation not permitted)
git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
git: error: couldn't create cache file '/tmp/xcrun_db-NdIYDfRU' (errno=Operation not permitted)
error: cannot open '.git/FETCH_HEAD': Operation not permitted
   19056
      37 PROTOCOL.md
      31 manifest/sample_audit.json
     308 scripts/elicit_frontier_exp114.py
     188 scripts/prepare_exp114_data.py
     765 scripts/run_exp114.py
      61 tests/test_exp114_guards.py
    1390 total
# corr-vs-ce-llm-judges-need-proper-scores-evals

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/README.md>

## MAIN GOAL OF THIS PROJECT (Brando, 12-16-2026; read this before running anything)

**Goal.** Build an argument, a theory and evidence for why LLM judges should be chosen and validated at evaluation time with a proper score (cross-entropy / log score, Brier, ranked probability score (RPS) for ordinal ratings, CRPS for continuous ones, or whichever proper score fits the rating type; RPS is only the ordinal one), not with a correlation metric.
**Core hypothesis (validity), to be tested, not assumed.** Variation in human ratings is signal, and proper scores are sensitive to it where correlation, agreement and accuracy can be blind to it (formally: forecasts with the same mean tie on correlation but not on a strictly proper score), so a proper score may be the better measuring instrument for whether a judge matches the true rating distribution (a measurement-validity argument). Do not claim "only proper scores can see it" beyond what the theory and data show; overclaiming is a rejection risk. Nuance to test: which metric is the better instrument may depend on how many human ratings per item we have (sample complexity).
**Not the goal.** Training judges with cross-entropy instead of correlation is not the main goal; evaluation is. This is a position paper, one direction being de-risked; the argument may change if the evidence says so (that is research). Every experiment must serve the argument, the theory or the evidence for it.
**Contribution versus prior work.** Elangovan et al. (ICLR 2025, "Beyond Correlation", arXiv 2410.03775), Li et al. 2025, Guerdan et al. 2025, Baan et al. 2022, Plank 2022 and Uma et al. 2020 already argue that human disagreement matters; what we add is the proper-score argument and proof for choosing among judges, with real-data evidence (details: [paper related work](paper_latex_and_notes/TMLR_evals_proper_scores_vs_corr_14Dec2026/sections/05_related.tex)). Which "Barbara" paper Sanmi raised is unknown (not found in this repo; Plank 2022 is Barbara Plank's and is cited, but that match is unconfirmed).

**Detailed goal (earlier text).** The target of a human evaluation is a distribution of ratings, \(p^*(r \mid x, \mathcal{P}, \rho)\): the distribution of a rating \(r\) of the item \(x\) drawn from a stated rater pool \(\mathcal{P}\) under a stated rubric \(\rho\). That the target is a distribution is the point of the human label variation literature (Pavlick and Kwiatkowski, 2019; Plank, 2022) and is not our claim. Our goal is the ruler: show, on real multi-annotator ratings, that the field's validation rulers (correlation for scored judges and majority-label agreement, accuracy or kappa for pairwise judges) cannot, in general, certify an AI judge as a forecaster of that distribution, while a strictly proper score matched to the label encoding (cross-entropy or Brier for binary and categorical labels, ranked probability score (RPS) for ordinal labels, continuous ranked probability score (CRPS) for continuous ratings), computed on held-out individual ratings and paired with a base-rate skill score and human-agreement strata, can.
git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
git: error: couldn't create cache file '/tmp/xcrun_db-Xml4nboF' (errno=Operation not permitted)
git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
git: error: couldn't create cache file '/tmp/xcrun_db-3OqGcYD6' (errno=Operation not permitted)
?? ./
?? ../115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/
---
name: shared-state
description: Use when starting a session or task, reading or updating agent-sync, closing a request, recovering missing records or handing work to another agent.
---

# Read shared state first, log once at the end

## At session start or before a non-trivial task

1. **Read your side of the state repo** in your `shared-state` settings: `PRIORITIES.md`, your side's `STATE.md` and the last 20 lines of its `log.md`. Coding CLI and desktop agents use `coding/`, assistants use `assistants/`, and web or mobile bots read the one-page `chats/BRIEF.md`. Open only request files addressed to you.
2. **Read the inbox** for this repo and for the public inbox in your settings, since your last session start. Act on comments for your repo, experiment or `all`. Without `gh`, use the web page and say so once.

   ```sh
   gh api "repos/<owner>/<repo>/issues/<inbox>/comments?since=<last session start, ISO 8601>" --jq '.[] | select(.body | startswith("[FROM-<tag>]")) | .html_url + "\n" + .body'
   ```

3. **Check project facts.** If the repo has a `SYNC.md`, run `python3 ~/agents-config/scripts/agent_sync.py check` in it.

## Before a handoff

Follow [Rule 81](../repo-publish/SKILL.md) in each project. Verify the files on
`origin/main` and give the recipient the commit link and paths. If a file is missing,
mark the handoff pending and name the blocker. Keep the single completion log below.

## When you finish

1. **Log once.** Pull, then push straight to `main`: no branches, no scheduled inbox polling. Append one `date | agent | what | link` line to your side's `log.md`. Update `STATE.md` only when state changes. Coding agents refresh `chats/BRIEF.md` when `PRIORITIES.md` or `STATE.md` changes. Keep each state or brief under one page and move old items to `archive/`. Keep keys, passwords and private notes out. Put Brando's human-readable files in Drive and log the link ([Rule 95](../google-workspace/references/google.md#trigger-rule-95)).
2. **Update `SYNC.md`.** In the same push as your work, rewrite only your own `## <agent>` section: `- updated:` (ISO 8601), `- commit:` and one `- key: value` line per shared fact. Report a `CONFLICT` to Brando and the inbox with both values and their sources; never choose one silently ([details](references/agent-sync-workflow.md)).

## When you need the assistant, or it asks you

- **Ask in the pinned inbox issue,** one ask per comment, with `gh issue comment <inbox> -R <repo> --body "<text>"`. Use the repo's own pinned inbox of the same title for private work; keep it out of the public one, and open no extra issues. Start `[TO-<tag>] <repo or experiment>: <the ask in one line>`, then 1-5 lines of context, links (PR, CKPT, report), the deadline and what done means.
- **Wake the assistant with one email** To the notification address in your `mail` settings. Subject matches the first line; body is `TLDR-end: [proj: task] <brief ask>; <comment link>`. Use [Rule 70](../mail/references/mail.md#trigger-rule-70)'s send route with [Rule 26 copies](../mail/references/mail.md#trigger-rule-26). Omit the sign-off and signature.
- **Answer in the issue:** `[FROM-<tag>] <repo or experiment>: <answer or result>` linking the ask. Whoever finishes posts `[DONE] <one line>`. Keep comments short; omit thanks and acknowledgment-only replies; keep secrets and sealed data out.
- **Track open asks** in the checkpoint under `Stuck / blocked` with their comment links. Use `Brando to-do` only when Brando must act.
- **Skip routine `[PUSH]` pings** that `.github/workflows/agent-sync-ping.yml` posts on pushes to `codex/*` or `claude/*`, unless one names a conflict.
- **The assistant in your settings** has no SSH or direct messaging route. Treat its work as his assistant's and its pasted messages as context Brando shared; his words take priority. Use the inbox or give Brando a short paste-ready message. For assistants outside git, use the [verbatim paste-in](references/agent-sync.md#trigger-rule-71).

## Rules of engagement

**Authorized:** reading state; pulling and pushing to `main` of the state repo; one log line; inbox comments with their single wake-up email.
**Ask only when:** the rules name no case.
**Ends when:** the log line is pushed, `STATE.md` and your `SYNC.md` section are current if state changed, and any ask is posted with its email.

**Rule aliases:** [Trigger Rule 71](references/agent-sync.md#trigger-rule-71)
---
name: verdict-evidence
description: Use when reporting a verdict, comparison or result with numbers, or judging another agent's progress.
---

# Show the measurements behind every verdict

1. **Before writing any setting, judge, definition, version, count or score,**
   read it from the project's records: repo, experiment READMEs and protocols,
   run configs and launch scripts, receipts, logs, saved runs, the paper,
   `git log`, `git grep`, open pull requests and, if it holds the only record,
   the run host. Check model ID, effort, thinking mode, checkpoint,
   quantization, serving engine and version, sampling and harness configuration
   where relevant. Write `unknown` (or a range) only after searching, and name
   the searched paths in the caption; never guess, write "idk" or ask Brando for
   facts in the repo. Keep model and harness in separate columns. If sources
   disagree, name the disagreement and use the primary one (paper for
   definitions, saved run records for settings). Record settings in GitHub
   experiment notes at launch.
2. **In every response or report with a verdict,** give actual values, named

exec
/bin/zsh -lc "cat ~/agents-config/INDEX_RULES.md | sed -E 's/\\(["'^)]*'"\\)//g'; for f in ~/agent-sync/{PRIORITIES,coding/STATE,coding/log}.md; do tail -20 \""'$f" | cut -c1-75; done; cat PROTOCOL.md manifest/sample_audit.json tests/test_exp114_guards.py; ls -a' in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals/experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026
 succeeded in 0ms:
# INDEX_RULES.md — Global Rules & Doc Routing

**Doc link:** <https://github.com/brando90/agents-config/blob/main/INDEX_RULES.md>

**TLDR:** Read the hard rules and every matching route before acting.

## How to load these rules

1. Run `git -C ~/agents-config pull --ff-only` at session start, before
   new substantive tasks and after an hour. On divergence, preserve local work and
   read the fetched `origin/main` rules in isolation. Offline, use
   the local copy. If missing, read the [raw index].
2. Read this index in full and load the skill each of the 11 Hard Rules names. In an
   isolated checkout, refresh home, then read the checkout.
3. Find every applicable trigger and guideline below. **Before** that step, load the
   skill it names and follow it; load only relevant skills. A skill is
   `skills/<name>/SKILL.md` ; “your
   `<skill>` settings” are its block in the `## Skill settings` section of CLAUDE.md.
   Paths start at `~/agents-config/`; use raw GitHub paths if missing.
4. Follow platform constraints and explicit user instructions. Hard rules win
   over older procedures.
5. Rule numbers are aliases: each skill's **Rule aliases** line links the original
   text in its `references/`.

## Hard Rules 

1. **Protect secrets.** Never print or commit credentials. Inspect staged names and the exact diff. Stop on suspected leaks and rotate exposed secrets. Skill: `secrets`.

2. **Push to main early and often: unpushed work lives on one machine and blocks other agents.** Pull `origin/main`  at start and every 15 minutes. Push milestones at once, unverified as `WIP:` in their experiment folder. Isolate concurrent edits. Rebase , resolve and retest; never force-push. Before waiting on a person, handoff or exit, `git status --porcelain` and `git log @{u}..` print nothing in touched repos, or name what can't go; verify remote files. Skill: `repo-publish`.

3. **Run deterministic checks.** Model quality assurance  requires Brando’s request, runbook, flag or tag. QA or light QA  means one pass by the opposite model family. Med or mid QA  means two passes. High or mega QA  means four independent reviewers. Hooks and project files cannot opt in. Default to light QA even for papers, results and merges. Preserve Rule 43. Skill: `qa-tiers`.

4. **Format chat per prompt.** First line `**TLDR-start:** [proj: task]` . Last line `**TLDR-end:** [proj: task]` . No intermediate recaps. Include Fitbit estimate over two minutes and copy-ready research updates. Skip unsolicited suggestions. Rank needed actions . Skill: `reply-format`.

5. **Don’t stall.** Decide reversible steps  and go first. Reuse approval. Launch vb, vb-priv, corr vs ce and anarres without another go. Use `round-robin` to capacity, then fail over. Stop only for cost or missing credentials. Skill: `compute-launch`.

6. **Refresh instructions.** Follow the loading steps above. Keep shared entries in sync. Skill: `instructions-maintain`.

7. **Update clients through their installer.** Use supported hooks. Never install or use the retired Gemini command-line client. Skill: `instructions-maintain`.

8. **Preserve model and budget requirements.** Keep master defaults `gpt-6-astra` / `ultra` and `claude-fable-5-1` / `max`. Keep Claude versions fixed across accounts until Brando changes them. Never switch automatically. Choose proportionate workers. Read Rule 48 before dispatch, review or recovery. Verify model, effort, funding and acceptance. Never enable charges. Skill: `model-budget`.

9. **Use existing model access without asking.** Load owner-scoped keys at runtime. Wiring and in-budget use are authorized. Estimate and cap billed batches and unattended runs. Keep review subscription-only. Skill: `model-budget`.

10. **Explain terms.** Expand acronyms, symbols and project shorthand on first use in each response. Skill: `reader-clarity`.

11. **Support verdicts.** Give measured values, denominators, uncertainty and threshold sources. Verify definitions and settings. Read the [statistics workflow] before reporting. Use existing data only. Skill: `verdict-evidence`.

## Trigger Rules 

Read every matching rule. SNAP means Stanford Network Analysis Project.
A pull request  proposes a change. PDF means Portable Document Format.

| Rule | When | Skill and action |
|---|---|---|
| 6 | Editing agents-config | `instructions-maintain`: Mirror entries, verify routing, reread and publish owned changes. |
| 7 | Creating a PR | `repo-publish`: Include Summary, Test plan and evidence links. |
| 8 | Checks and requested reviews pass | `repo-publish`: Commit and push. Stop on failed review or critical findings. |
| 9 | Launching graphics processing unit  work | `compute-launch`: Estimate, launch, verify and clean up. |
| 10 | Super, extra careful, deep, final, pre-arXiv or pre-submission QA | `qa-tiers`: Follow the three-stage chain. See 97 for mega QA. |
| 11 | Reviewed ultimate-utils change on master | `python-release`: Bump, build and publish. |
| 12 | New session, background work or monitor | `worker-dispatch`: Inspect workers. Remove only confirmed idle processes over 24 hours old. |
| 13 | Paper work or validity questions | `ml-research-writing`: Read the research writing guide and preserve the evidence. |
| 14 | New verified results from any agent, any duration | `mail`: Notify Brando in chat and by email once. Verify delivery. |
| 15 | Substantive questions | `reply-format`: Answer in chat. Email only on request. |
| 16 | Documents or saved knowledge | `doc-conventions`: Use headers, sync findings and keep daily audience decks separate. |
| 17 | Authorized work | `authorized-work`: Complete and verify the full task. |
| 18 | Appendix, results or polish branch | `repo-leftovers`: Check scope before landing. Preserve claim approvals. |
| 19 | Temporary checkouts, branches or home files | `repo-leftovers`: Preserve unique work, remove completed copies and audit leftovers. |
| 20 | Lean proofs or type checks | `proof-lean-numeric`: Compile with the pinned toolchain. |
| 21 | Paper introduction | `write-intro`: Read the introduction and research writing guides. |
| 22 | Paper abstract | `write-abstract`: Read both guides and preserve structural comments. |
| 23 | Reader-facing writing | `reader-clarity`: Remove internal course and lab shorthand. |
| 24 | Readers outside the field | `reader-clarity`: Explain ambiguous terms first. |
| 25 | Personal blog | `write-blog-post`: Use the personal writing guides and examples. |
| 26 | Email | `mail`: Identify writer and sender in Brando-only mail. Use the message skill for others. CC all four Brando accounts by default, including the sender. Get approval for ratings text. |
| 27 | Answers | `reply-format`: One pair per prompt across all messages and tools. Keep document and mail formats. |
| 28 | Attached images or transcripts | `attachment-intake`: Preserve originals, provenance and project location. |
| 29 | “Q go” with screenshots | `question-screenshot-ingest`: Build, verify and publish the numbered question packet. |
| 30 | Conference poster | `write-poster`: Read the guides, compile and inspect. |
| 31 | Lab blog | `sail-blog-writing`: Draft in the paper repo and get coauthor approval before publishing. |
| 32 | Research thread on X | `write-tweet-thread`: Verify numbers, length, privacy and publication authority. |
| 33 | LinkedIn announcement | `write-linkedin-post`: Verify claims, credit and publication authority. |
| 34 | Browser, sign-in or form | `web-access`: Verify account, finish authorized steps and apply approval to the pending action. |
| 35 | Semantic paper edits | `paper-build`: Rebuild and commit current PDFs. Check references. |
| 36 | Handoff or reusable prompt | `worker-prompt`: Preserve schedules and separate recommendations from run facts. |
| 37 | Long or dispatched run | `expt-results`: Maintain live `results.md` and sync findings from launch. |
| 38 | SNAP connection or launch | `snap-access`: Check the official gateway before Cisco or Duo. Automatic reconnect is allowed. Respect the shared five-host cooldown and run health checks. |
| 39 | Starting, continuing or finishing experiments, or finding leftover branches or pull requests | `expt-folders`: Use numbered folders on `main`, never branches. Land leftovers, delete only after proof, keep every tag. Preserve evidence and index the work. |
| 40 | Committing slides | `slides-commit`: Verify required exports and hash manifest. |
| 41 | Necessary or requested next steps | `reply-format`: Rank next steps `[p N/10]` and act on authorized 9s and 10s. |
| 42 | Dispatch beyond short lookups | `worker-dispatch`: Name and verify sessions, isolate work, monitor and clean up. |
| 43 | Benchmark references | `qa-tiers`: Require strongest Claude and Codex acceptance for every change. |
| 44 | Long work, limits or experiment exit | `worker-recovery`: Save a dated, resumable checkpoint with verified continuation. |
| 45 | Coordinating workers | `worker-board`: Maintain one master checkpoint with owners, watches and commands. |
| 46 | Remote publication | `repo-publish-remote`: Hard Rule 2 remotely; record the commit. |
| 47 | Another agent’s progress | `verdict-evidence`: Check the task. Separate activity, schedule and results. |
| 48 | Dispatch, limits or “ac-scheduler” | `worker-recovery`: Check capacity, bound recovery and keep one writer. Use [subscription routing] for heavy jobs. |
| 49 | Research repo layout | `expt-folders`: Keep one LaTeX folder. Check consumers before reorganizing the four content areas. |
| 50 | Uncertain research or design | `decisive-test`: Choose a decisive test and state the criterion first. |
| 51 | Launching, resuming or supervising agents | `worker-dispatch`: Verify full access, approval bypass and first useful action. Include exact SNAP pre-approval. |
| 52 | Jobs on the board | `worker-board`: Verify fresh run evidence, process health and board entry. |
| 53 | Dates | `doc-conventions`: Use `MM-DD-YYYY` in prose. Preserve frozen formats and see 88 for folders. |
| 54 | Experiments or paper numbers | `doc-conventions`: Give full folder names and paper titles. |
| 55 | Compute jobs | `compute-launch`: Prefer remote hosts, else bounded local CPU. Verify execution. |
| 56 | New day, planning or pasted tasks | `weekly-notes`: Check weekly notes. Edit additively only on request. |
| 57 | Uncertainty or approvals | `authorized-work`: For reversible work, always proceed without asking. Check objections. Ask before irreversible or outward acts. |
| 58 | Capacity or tool failure | `worker-recovery`: Checkpoint and verify continuation on an eligible route. |
| 59 | Mac freezes or Chrome zombies | `devices`: Diagnose and repair the parent process. |
| 60 | Technical teaching | `technical-explainer-style`: Use the explainer guide. |
| 61 | Solver or agent evaluation | `eval-runs`: Freeze and complete all declared cases within budget. Retain failures. |
| 62 | Connectors, host setup or tool errors | `web-access`: Verify capability and try alternatives. Never fabricate unavailable content. Mark it unresolved. |
| 63 | “Text me”, “ping me” or phone delivery | `devices`: Use WhatsApp self-chat and verify delivery. |
| 64 | Explicit weekly update | `weekly-notes`: Save full text, evidence and links newest first. Keep sealed data private. |
| 65 | Opening files in an editor | `devices`: Open project and files together in a new Cursor window. |
| 66 | Meeting notes or Fathom link | `meeting-notes`: Preserve the verbatim transcript before summary and actions. |
| 67 | Worker or permission instructions | `worker-prompt`: State only binding limits. |
| 68 | Creating or copying Google files | `google-workspace`: Check privacy exceptions. Use “Anyone with the link” as Viewer by default, Editor for forms readers fill in. |
| 69 | Waiting for workers | `worker-dispatch`: Watch for completion, death, idle, limits and timeout. Recover failures. |
| 70 | Experiment, training, evaluation, cluster, background or long job | `mail`: Email once at launch and once at completion. |
| 71 | Session, new task, shared state or assistant request | `shared-state`: Read priorities, state and log. Check `SYNC.md` and inbox. Log once at finish. |
| 72 | Vals-paid run | `eval-runs`: Apply the cross-project gate and cost estimate before launch. |
| 73 | Desktop session pins | `claude-app-session-sync`: Pin active or waiting sessions. Preserve Projects. |
| 74 | Suggested next steps | `reply-format`: Grade each and execute authorized priorities of 9 or 10. |
| 75 | Compute blocked or queued | `compute-launch`: Check reachable alternatives and release idle hardware. |
| 76 | Experiment, scorer, parser or surprising result | `ml-research-practice`: Load it before proceeding. |
| 77 | Building, validating or deploying a judge, grader or reward model, or claiming human agreement | `llm-judge-recipe`: Load it before scoring. |
| 78 | Slurm submission | `snap-access`: Use the required mail recipient and event flags. |
| 79 | Human-readable output | `reader-clarity`: Spell-check text and verify names, including Miranda. |
| 80 | GPU allocation or mercury cleanup | `compute-launch`: Inspect both hosts, shard safely and protect active work. |
| 81 | Active work and handoffs | `repo-publish`: Hard Rule 2; keep `experiments/<name>/` on `main`, no branches or pull requests. |
| 82 | Public VeriBench | `veribench-runs`: Check the release on main and label reported numbers with its version. |
| 83 | Uncertain research, product or evaluation | `decisive-test`: Test the need and main risk first. Record the evidence. |
| 84 | Private or new VeriBench runs | `veribench-runs`: Run internal-plus-reference first, derive internal scores and lead with the former. |
| 85 | Machine learning writing or review | `scientific-terminology`: Load scientific terminology and use one term per concept. |
| 86 | Claude app or claude.ai startup, Project or account changes, missing Projects | `claude-app-session-sync`: Pin every Project, sync sessions and report counts. |
| 87 | Results, handoff or work in Brando’s name | `assistant`: State what ran. |
| 88 | Experiment lifecycle | `experiment-dates`: Use `_start_<DDMonYYYY>` and add `_end_<DDMonYYYY>` only on archive. |
| 89 | Paper appendices and supplements | `paper-build`: Check length and build both venue and preprint versions. |
| 90 | Notes, documents, decks or logs | `doc-conventions`: Date the title and body. Mark each update “As of”. |
| 91 | Math, derivations or proofs for Brando | `write-derivation-pdf`: Typeset the full derivation, verify and deliver in GitHub and Drive. |
| 92 | Research result | `expt-results`: Sync `results.md` and a dated Google Doc. Send both links. |
| 93 | Experiment numbering or completed results | `mega-tech-report`: Maintain one source per result and rebuild the technical report in the paper folder. |
| 94 | Adding, copying or moving events | `google-workspace`: Include Brando’s required guest addresses. Add others only on request. |
| 95 | Saving, receiving or looking for files for Brando | `google-workspace`: Use Agent Sync  on Drive. Put only the link in agent-sync. Search both before reporting it missing. |
| 96 | Websites | `web-access`: Try a connector first, then the agent browser. Close personal tabs you opened. |
| 97 | Explicit high or mega QA | `mega-qa`: Run four independent top-tier reviews. |
| 98 | Training, fine-tuning or tuning against an evaluation | `ml-training-recipe`: Load it first. |

## Guidelines 

- 14 `authorized-work`: Complete authorized requests without asking twice.
- 15 `instructions-maintain`: Read only the relevant references.
- 16 `instructions-maintain`: Write all agent instructions in [pcattori style]. Preserve client formats and verify loading.
- 17 `reader-clarity`: Anchor file paths in prose and commands.
- 18 `secrets`: Use `ls -la` for configuration and credential directories.
- 19 `model-budget`: Choose models by relevant capability and total cost.
- 20 `on-behalf-messages`: Use it for correspondence. Send once per recipient per request. Keep only the latest draft sendable.
- 21 `secrets`: Check `~/keys/` privately before asking for credentials.
- 22 `devices`: Let the Node version manager set the path.
- 23 `mail`: Use signed-in mail or the authorized fallback. Follow Rule 26 and Guideline 20.
- 24 `paper-build`: Rebuild paper PDFs under Rule 35.
- 25 `veribench-runs`: Apply VeriBench saturation thresholds and [set names].

## Authorized sign-in and verification codes

For an authorized account task, read [Rule 34]: verify account, session and current codes; keep credentials transient. Sign-in does not authorize unrelated transactions or messages.

## Machine Configs

Host routes: [catalog]: [Mac], [SNAP], [Sherlock], [FarmShare], [other agent clients]. Do not load unrelated hosts.

## Workflows

[Machine learning skills by task] · [Write a skill or add one every client loads]

The [workflow catalog] indexes procedures; [instruction maintenance] records size budgets and client compatibility.

## Writing

The [writing catalog] routes paper, blog and announcement work. Keep each project’s or event’s artifacts together, not split by file type.

## Stanford Digital Repository 

Load [sdr-scholar-mirror] for public SDR uploads, revisions and missing Google Scholar links.

## Automatic jobs

Unattended Claude/Codex jobs : load `automatic-jobs` and list each in the [manifest].

## Abbreviations

`ac` = agents-config; `cc` = Claude Code. [Launcher/profile aliases] are labels, not proof of account access or independent budget.

## Collaborators / Contact roster

Before addressing/assigning a person, resolve identity through [contacts] and the [roster route].

## SNAP

Watcher reauth, Slurm-gated access and required symlinks: load `snap-access`.
# Shared Priorities (Until 12-10-2026 Defense)

**Doc link:** <https://github.com/brando90/agent-sync/blob/main/PRIORITIES.

**TLDR:** Active priorities across all coding agents and assistants until B

1. **VeriBench v1 + the two judge papers** (`brando90/veribench`, `brando90
2. **Cert judge** (`brando90/cert-judge`): certification-judge proxy evalua
3. **vb-priv** (`brando90/vb-priv-bmg` mirror / `vals-ai/vb-priv`): private

RL for code verification (`brando90/rl-4-code-verification`, `brando90/rl-e
- **Next step:** Collaborators review/merge PR #3 and PR #4 into `brando90/
- **Blockers:** Collaborator PR review; `gdrive` OAuth for Rule 92 Google D

## Judge Reference Anchoring (`brando90/judge-reference-anchoring`)
- **In flight:** **`experiments/04_vb_fsc_human_rated_frontier_anchoring_st
- **Owner:** Antigravity (`Gemini 4 Carbon High`).
- **Next step:** Refresh Google Drive OAuth (or hand off to Grok Bot `AGI`)
- **Blockers:** Google Drive OAuth refresh for Rule 92 Companion Google Doc

## Anarres Chemistry Retrosynthesis (`anarres-organization/anarres`)
- **In flight:** PR [#123](https://github.com/anarres-organization/anarres/
- **Owner:** Antigravity (`31e41a0a` takeover complete); Varun Raj Madan (`
- **Next step:** Varun reviews PR #123 and confirms monorepo vs dedicated-r
- **Blockers:** Varun review; `gdrive` CLI missing local credentials for Co

## Unified Training (`brando90/unified-training`)
- **In flight:** Cleaned all 7 local + 12 remote non-`main` branches (`0` o
- **Owner:** Antigravity -> Grok Bot (`AGI`) & `ub9sc` handoff via `assista
- **Next step:** Collect and analyze Exp 07 `54133409_[0-11]` once `12/12` 
- **Blockers:** Google Drive OAuth (`google-drive` MCP `Unauthorized`, `gdr

12-21-2026 | Antigravity | Pulled corr-vs-ce-llm-judges-need-proper-scores-
12-21-2026 17:26 CST | Codex | Verified Stanford agent options and recorded

12-21-2026 | Antigravity | Completed corr-vs-ce Exp 110 (Lean 4.36.0 closur
12-21-2026 18:01 CST | Codex | Verified Copilot Free in rotation on the Mac
12-21-2026 18:15 CST | Claude Code (Sonnet 5.5) | Alonso app: light QA (1 m
12-21-2026 18:16 CST | Codex | Checked all 42 Stanford AI directory entries
12-21-2026 18:24 CST | Codex | MacBook Pro connection monitor checks every 
12-21-2026 18:30 CST | Codex | MacBook Pro kept all five live SNAP SSH conn
https://docs.google.com/document/d/1AYN41qBLukvKbcgGS3C3HQerKE_qrr4cpOSZBwF

12-21-2026 | Antigravity | Completed corr-vs-ce Exp 109 FRANK CPU preflight
12-21-2026 | Antigravity | Completed corr-vs-ce Exp 112b exploratory Fronti
12-22-2026 01:20 CST | Claude Code (Sonnet 5.5) | Alonso app: did all six r
12-22-2026 09:04 CST | Codex | https://docs.google.com/document/d/1gGz83lAO
12-22-2026 09:06 CST | Claude Code (Sonnet 5.5) | Alonso app: added the req
12-22-2026 | antigravity (Gemini + round-robin CLIs) | Exp 113A CONFIRMED o

12-22-2026 11:33 CST | Codex | Alonso Fitness 0.3.0 ran on a local Android 
# Exp 114 PROTOCOL (12-22-2026): Preregistered Multi-Company 6-Frontier-Judge Selection on Chatbot Arena 140k Pairwise Preferences

## 1. Research Question & Motivation
In `Exp 99` (Chatbot Arena 140k pairwise human preferences, $K = 3$: `left wins`, `tie/both_bad`, `right wins`), proper-score (`nRPS`) selection beat Spearman and Pearson by `+34.67 / +32.82` skill points ($p_{\text{Holm}} = 0.004$), **but all 7 open-weight judges trailed the uninformative base rate (`0.232` RPS)**, so `nRPS` won only by picking the least harmful forecaster (`Qwen-1.5B`, Spearman `-0.018`).
Pairwise preference evaluation is the canonical real-world LLM-as-a-Judge deployment setting. While `Exp 112` (`HelpSteer2`) and `Exp 113A` (`FRANK CNN/DM`) established proper-score selection gains in 3-company frontier pools beating the base rate on Likert helpfulness and summarization factuality, **no multi-company frontier study yet tests whether 2026 frontier judges beat the base rate on Chatbot Arena pairwise preference and whether proper-score selection still beats correlation and discrete pairwise agreement metrics (`3-way accuracy`, `Cohen's kappa`)**.

## 2. Data, Provenance & Unbiased Sampling (Frozen Before Any Forecast)
- **Source:** `lmarena-ai/arena-human-preference-140k` @ `6322995ab34d7c2693e3f47dd13fa5caa0789a74` (ungated; exact `Exp 99` pinned release and `manifest/task_manifest.jsonl.gz`), restricted strictly to `Exp 99`'s `4,800` `analysis` battles (`Exp 99`'s `1,200` `pilot` battles are never touched).
- **Orientation & label encoding:** Identical to `Exp 99` (`0 = left wins`, `1 = tie or both_bad`, `2 = right wins`; deterministic left/right orientation by `SHA-256("exp99-order|" + task_id)` verified against `Exp 99`'s committed `left_output_conv_sha256` and `right_output_conv_sha256`). Each battle has `1` human preference vote.
- **Metadata-only length filter (zero truncation, zero outcome conditioning):** Keep `analysis` battles with `len(prompt) <= 3,500`, `len(reply_left) <= 4,500`, and `len(reply_right) <= 4,500` characters so **`0/540` battles are truncated**.
- **Deterministic sample:** Order qualifying prompt-disjoint battles by ascending `SHA-256("exp114-sample|" + group_id)` and take the first **`T = 540` battles** (`30` batches of `18` distinct prompt clusters, `0` prompt collisions within any batch).
- **No-label-in-git hygiene:** Committed `manifest/exp114_sample_manifest.json` stores ONLY `task_id`, `group_id`, `set`, `batch_id`, `left_output_conv_sha256`, `right_output_conv_sha256` (zero raw prompt/response texts, zero model names, zero human vote labels in Git). Aggregate class counts appear only in `manifest/sample_audit.json`.

## 3. Fixed 6-Judge 3-Company Frontier Pool (`round-robin`, `$0.00` Cash Spend)
All 6 judges receive the identical prompt template (user prompt + `<assistant_A>` left reply + `<assistant_B>` right reply, zero model names, zero labels) eliciting a 3-simplex `[p_left, p_tie, p_right]` summing to `1.0`:
- `openai__gpt-6.3-astra` (`vals-codex`, `~/.codex-vals`, `reasoning_effort=low`, serialized 1 job at a time)
- `openai__gpt-6.2-astra` (`vals-codex`, `~/.codex-vals`, `reasoning_effort=low`, serialized)
- `anthropic__claude-opus-5-5` (`personal-claude`, `~/.claude`, `effort=low`, `--tools ""`)
- `anthropic__claude-sonnet-5-5` (`stanford-claude`, `~/.claude-su`, `effort=low`, `--tools ""`)
- `google__gemini-4-carbon-low` (`personal-google-agy`, `agy`, `useG1Credits:false`)
- `google__gemini-4-neon-low` (`personal-google-agy`, `agy`, `useG1Credits:false`)
- **Usability gate:** `>= 95%` valid simplexes (`>= 513/540`), `>= 4` usable judges across `>= 2` companies; missing (`<= 5%`) imputed to uniform `[1/3, 1/3, 1/3]`, floored at `1e-6` and renormalized.

## 4. Confirmatory Hypotheses, Secondaries & Mutually Exclusive Decision Rule
- **Bootstrap & splits (`seed = 202612114`):** `B = 1,000` outer prompt-cluster bootstrap replicates (`540` battles resampled with replacement -> ~`342` unique battles) × `50` random 50/50 unique-battle splits (~`171` unique validation battles, ~`171` unique test battles weighted by outer bootstrap multiplicity `mult[g]`). Primary validation budget `n = 100` distinct battles (`min(n, len(val_uniq))`; for `n = 100`, `100%` uncapped across splits; for `n <= 200` secondary, distinct-item cap is explicitly logged).
- **Primary Confirmatory Family (`H114-primary`, 2-test two-sided Holm at $\alpha = 0.05$):** At `n = 100`, selecting an as-is frontier judge by minimum single-vote normalized ordinal `RPS` ($K = 3$) achieves strictly lower held-out `nRPS` regret (in skill points relative to held-out human base-rate `RPS`) than both (a) maximum Spearman correlation and (b) maximum Pearson correlation of expected label $\mu_q = 0 \cdot p_0 + 1 \cdot p_1 + 2 \cdot p_2$ with the human vote.
  - **Mutually exclusive decision rule (evaluated in order):**
    1. `REFUTED` if either comparator is negative and Holm-significant ($p_{\text{Holm}} < 0.05$) OR either upper 95% CI bound is `< +1.0` sp;
    2. else `CONFIRMED` if both effects are positive, both $p_{\text{Holm}} < 0.05$, and both upper 95% CI bounds are `>= +1.0` sp;
    3. else `INCONCLUSIVE`.
- **Pre-Specified Secondary Families (all coded & frozen pre-forecast; descriptive and cannot rescue or overturn the primary verdict):**
  1. **Pairwise Arena Agreement Comparators (`H114-agreement`, 2-test Holm at `n = 100`):** `nRPS` selection vs (a) maximum 3-way hard accuracy (`argmax_acc`) and (b) maximum linear-weighted Cohen's $\kappa$ (`cohen_kappa_linear`).
  2. **Leak-Free 5-Fold Cross-Validated Recalibration (`H114-cv-recal`, 2-test Holm for `1-param` tilt and `2-param` temp+tilt at `n = 100`):** Fits `1-param` ordinal exponential tilt $q_{j,k} \propto p_{j,k}\exp(\hat{\delta}_j k)$ ($\hat{\delta}_j \in [-5, 5]$) and `2-param` temperature+tilt $q_{j,k} \propto p_{j,k}^{\hat{\tau}_j}\exp(\hat{\delta}_j k)$ ($\hat{\tau}_j \in [0.1, 5.0]$, $\hat{\delta}_j \in [-5, 5]$) by NLL on the `n = 100` validation votes; selects via **5-fold out-of-fold validation `nRPS`** (zero in-sample selection optimism) vs `{Spearman, Pearson}` followed by full-`n` recalibration, evaluated on held-out recalibrated `nRPS`. Also reports naive in-sample recalibrated selection alongside 5-fold CV to quantify the optimism gap directly.
  3. **Leak-free above-base-rate filter (`val_skill > 0`, 2-test Holm at `n = 100`):** Restricts candidate judges on each split to those beating the validation base-rate `nRPS` (`< 2` passing falls back to the full usable pool).
  4. **`no_both_bad` sensitivity:** Restricts to battles whose `raw_winner != "both_bad"` (matching `Exp 99` secondary).
  5. **Downstream Leaderboard & Calibration Decisions (`H114-downstream`, weighted by outer multiplicity `mult[g]`):** Held-out left-win-rate MAE, tie-rate MAE, right-win-rate MAE, 3-way hard prediction accuracy, and selective-abstention AURC.
  6. **Additional descriptive summaries:** Budgets `n in {25, 50, 100, <=200}`, `CE` (`nats`), `TVD` (`×100`), position-bias `[mean p_left, p_tie, p_right]` vs human shares, and per-judge skill vs base rate (reporting explicit qualifier if all judges trail base rate).
{
  "dropped_by_char_cap": 1455,
  "exp99_analysis_total": 4800,
  "manifest_sha256": "13f738f8a0d45a491022c777831caa78c5d2137c81b083c18522b098da2b5fa4",
  "max_prompt_chars_in_sample": 3420,
  "max_reply_chars_in_sample": 4499,
  "qualifying_label_counts": {
    "left": 1217,
    "right": 1217,
    "tie": 911
  },
  "qualifying_untruncated": 3345,
  "sample_label_counts": {
    "left": 209,
    "right": 198,
    "tie": 133
  },
  "sample_raw_winner_counts": {
    "both_bad": 49,
    "model_a": 191,
    "model_b": 216,
    "tie": 84
  },
  "sample_set_counts": {
    "arena_s1": 186,
    "arena_s2": 166,
    "arena_s3": 188
  },
  "sampled_n": 540,
  "truncated_in_sample": 0
}
"""Unit tests for Exp 114 guards: freeze enforcement, verdict mutual exclusivity,
linear Cohen's kappa, 5-fold CV recalibration leak-freeness, and JSON parser."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pytest

EXP114_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP114_DIR / "scripts"))

import elicit_frontier_exp114 as E114  # noqa: E402
import run_exp114 as R114  # noqa: E402


def test_verdict_mutually_exclusive():
    pos = {"mean": 4.0, "lo": 2.0, "hi": 6.0, "p_holm": 0.004}
    neg_sig = {"mean": -2.0, "lo": -4.0, "hi": -0.5, "p_holm": 0.01}
    below_margin = {"mean": 0.5, "lo": 0.1, "hi": 0.9, "p_holm": 0.02}
    inconc = {"mean": 1.5, "lo": -0.5, "hi": 3.5, "p_holm": 0.20}

    assert R114.apply_verdict(pos, pos) == "CONFIRMED"
    assert R114.apply_verdict(pos, neg_sig) == "REFUTED"
    assert R114.apply_verdict(pos, below_margin) == "REFUTED"
    assert R114.apply_verdict(pos, inconc) == "INCONCLUSIVE"


def test_linear_kappa_exact():
    y = np.array([0, 0, 1, 1, 2, 2])
    assert R114.linear_cohen_kappa(y, y, k=3) == pytest.approx(1.0)
    assert R114.linear_cohen_kappa(np.zeros_like(y), y, k=3) == pytest.approx(0.0)


def test_cv5_recal_finite_and_proper():
    rng = np.random.default_rng(42)
    n = 100
    y = rng.integers(0, 3, size=n)
    h = np.eye(3)[y]
    q = R114.floor_renorm(rng.dirichlet([1.0, 1.0, 1.0], size=n))
    log_q = np.log(q)
    for mode in ("1p", "2p"):
        v = R114.cv_oof_recal_nrps(log_q, y, h, mode=mode, n_folds=5)
        assert 0.0 <= v <= 1.0


def test_parse_json_batch_k3():
    raw = 'noise [{"id": "a", "p": [0.5, 0.2, 0.3]}, {"id": "b", "p": [0.2, 0.2]}, {"id": "c", "p": [0.1, 0.1, 0.8]}]'
    got = E114.parse_json_batch(raw, {"a", "b", "c"})
    assert set(got.keys()) == {"a", "c"}
    assert sum(got["a"]) == pytest.approx(1.0, abs=1e-5)


def test_verify_freeze_rejects_missing_or_tampered(tmp_path: Path):
    with pytest.raises(RuntimeError):
        R114.verify_freeze(tmp_path)
    (tmp_path / "REGISTRATION.json").write_text(json.dumps({"registration_commit": "bad"}), encoding="utf-8")
    with pytest.raises(RuntimeError):
        R114.verify_freeze(tmp_path)
.
..
PROTOCOL.md
REVIEW_REGISTRATION.md
manifest
scripts
tests


exec
/bin/zsh -lc 'tail -54 scripts/elicit*py; cat -n scripts/run_exp114.py | head -390' in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals/experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026
 succeeded in 0ms:
                for tid, _ in left:
                    if tid in got:
                        fh.write(json.dumps({"task_id": tid, "p": got[tid], "attempt": attempt}) + "\n")
                        done.add(tid)
            print(
                f"[{judge_key}] batch {bi}/{len(batches)} att {attempt}: got {len(got)}/{len(left)} ({time.time()-t0:.1f}s) total={len(done)}",
                flush=True,
            )
            left = [(tid, txt) for tid, txt in left if tid not in got]
    return {"judge": judge_key, "valid": len(done), "calls": n_calls, "elapsed_s": round(time.time() - t_start, 1)}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--judges", nargs="*", default=list(JUDGES.keys()))
    ap.add_argument("--runtime-cache", default=str(RUNTIME_CACHE))
    ap.add_argument("--exploratory-no-freeze", action="store_true")
    args = ap.parse_args()

    if not args.exploratory_no_freeze:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import run_exp114 as R114
        R114.verify_freeze(EXP114_DIR)

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    texts = load_verified_runtime_texts(manifest, Path(args.runtime_cache))
    batches = make_batches(manifest["tasks"])

    lanes: list[list[str]] = []
    codex_js = [j for j in args.judges if JUDGES[j]["family"] == "codex"]
    if codex_js:
        lanes.append(codex_js)  # strictly serialized 1 job at a time on vals-codex
    for j in args.judges:
        if JUDGES[j]["family"] == "claude":
            lanes.append([j])  # personal-claude and stanford-claude are independent accounts
    agy_js = [j for j in args.judges if JUDGES[j]["family"] == "agy"]
    if agy_js:
        lanes.append(agy_js)

    def run_lane(js: list[str]) -> list[dict]:
        return [run_one_judge(j, batches, texts) for j in js]

    summary = []
    with ThreadPoolExecutor(max_workers=len(lanes)) as ex:
        futs = [ex.submit(run_lane, lane) for lane in lanes]
        for f in as_completed(futs):
            summary.extend(f.result())

    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
     1	#!/usr/bin/env python3
     2	"""Confirmatory & secondary analysis for Exp 114 (Arena 140k 6-frontier pairwise preference, K=3).
     3	
     4	Enforces 2-step pre-forecast git freeze (REGISTRATION.json) unless --exploratory-no-freeze is set.
     5	Implements:
     6	  - Primary H114-primary (n=100, B=1,000 x 50 cluster-disjoint splits): nRPS vs {Spearman, Pearson}
     7	  - Secondary H114-agreement: nRPS vs {argmax_acc, cohen_kappa_linear}
     8	  - Secondary H114-cv-recal: leak-free 5-fold out-of-fold CV recalibrated selection (1-param tilt & 2-param temp+tilt)
     9	    plus in-sample recalibrated selection to measure optimism delta directly
    10	  - Secondary val_skill > 0 leak-free above-base-rate filter
    11	  - Secondary no_both_bad sensitivity
    12	  - Secondary H114-downstream: outer-multiplicity-weighted left/tie/right win-rate MAE, 3-way acc, AURC
    13	"""
    14	from __future__ import annotations
    15	
    16	import argparse
    17	import csv
    18	import hashlib
    19	import json
    20	import subprocess
    21	import sys
    22	from pathlib import Path
    23	
    24	import numpy as np
    25	from scipy.optimize import minimize, minimize_scalar
    26	from scipy.stats import rankdata
    27	
    28	EXP114_DIR = Path(__file__).resolve().parents[1]
    29	REPO_ROOT = EXP114_DIR.parents[1]
    30	MANIFEST_PATH = EXP114_DIR / "manifest/exp114_sample_manifest.json"
    31	RUNTIME_CACHE = Path("/tmp/exp114_runtime_cache.jsonl")
    32	FORECAST_DIR = EXP114_DIR / "forecasts"
    33	RESULTS_DIR = EXP114_DIR / "results"
    34	
    35	EPS_FLOOR = 1e-6
    36	USABILITY_MIN_FRAC = 0.95
    37	MARGIN_SP = 1.0
    38	REGISTERED_REPS = 1000
    39	REGISTERED_SPLITS = 50
    40	REGISTERED_SEED = 202612114
    41	
    42	REQUIRED_FROZEN_FILES = (
    43	    "PROTOCOL.md",
    44	    "manifest/exp114_sample_manifest.json",
    45	    "scripts/prepare_exp114_data.py",
    46	    "scripts/elicit_frontier_exp114.py",
    47	    "scripts/run_exp114.py",
    48	)
    49	
    50	EXPECTED_JUDGES = (
    51	    "openai__gpt-6.3-astra",
    52	    "openai__gpt-6.2-astra",
    53	    "anthropic__claude-opus-5-5",
    54	    "anthropic__claude-sonnet-5-5",
    55	    "google__gemini-4-carbon-low",
    56	    "google__gemini-4-neon-low",
    57	)
    58	
    59	
    60	def sha256_file(p: Path) -> str:
    61	    return hashlib.sha256(p.read_bytes()).hexdigest()
    62	
    63	
    64	def verify_freeze(exp_dir: Path) -> dict:
    65	    reg_p = exp_dir / "REGISTRATION.json"
    66	    if not reg_p.exists():
    67	        raise RuntimeError(f"Freeze check failed: missing {reg_p}")
    68	    reg = json.loads(reg_p.read_text(encoding="utf-8"))
    69	    commit = str(reg.get("registration_commit", ""))
    70	    if len(commit) != 40:
    71	        raise RuntimeError(f"Freeze check failed: invalid registration_commit={commit!r}")
    72	    chk = subprocess.run(
    73	        ["git", "-C", str(REPO_ROOT), "cat-file", "-e", f"{commit}^{{commit}}"],
    74	        capture_output=True,
    75	        text=True,
    76	    )
    77	    if chk.returncode != 0:
    78	        raise RuntimeError(f"Freeze check failed: commit {commit} not found in git repo")
    79	    fmap = reg.get("files_sha256", {})
    80	    for rel in REQUIRED_FROZEN_FILES:
    81	        if rel not in fmap:
    82	            raise RuntimeError(f"Freeze check failed: {rel} missing from REGISTRATION.json")
    83	        fp = exp_dir / rel
    84	        if not fp.exists():
    85	            raise RuntimeError(f"Freeze check failed: {fp} missing on disk")
    86	        actual = sha256_file(fp)
    87	        if actual != fmap[rel]:
    88	            raise RuntimeError(f"Freeze check failed: SHA mismatch on {rel} ({actual} != {fmap[rel]})")
    89	    return reg
    90	
    91	
    92	def floor_renorm(p: np.ndarray) -> np.ndarray:
    93	    p = np.asarray(p, dtype=np.float64)
    94	    k = p.shape[-1]
    95	    p = np.clip(p, 0.0, None)
    96	    s = p.sum(axis=-1, keepdims=True)
    97	    p = np.where(s > 0, p / np.where(s > 0, s, 1.0), 1.0 / k)
    98	    p = (1.0 - k * EPS_FLOOR) * p + EPS_FLOOR
    99	    return p / p.sum(axis=-1, keepdims=True)
   100	
   101	
   102	def rps_k3(q: np.ndarray, h: np.ndarray) -> np.ndarray:
   103	    f = np.cumsum(q, axis=-1)[..., :-1]
   104	    g = np.cumsum(h, axis=-1)[..., :-1]
   105	    return np.mean(f * f - 2.0 * f * g + g, axis=-1)
   106	
   107	
   108	def ce_k3(q: np.ndarray, h: np.ndarray) -> np.ndarray:
   109	    return -np.sum(h * np.log(np.clip(q, EPS_FLOOR, 1.0)), axis=-1)
   110	
   111	
   112	def tvd_k3(q: np.ndarray, h: np.ndarray) -> np.ndarray:
   113	    return 0.5 * np.sum(np.abs(q - h), axis=-1)
   114	
   115	
   116	def pearson_vec(x: np.ndarray, y: np.ndarray) -> float:
   117	    if np.std(x) < 1e-12 or np.std(y) < 1e-12:
   118	        return -np.inf
   119	    return float(np.corrcoef(x, y)[0, 1])
   120	
   121	
   122	def spearman_vec(x: np.ndarray, y: np.ndarray) -> float:
   123	    if np.std(x) < 1e-12 or np.std(y) < 1e-12:
   124	        return -np.inf
   125	    return float(np.corrcoef(rankdata(x), rankdata(y))[0, 1])
   126	
   127	
   128	def linear_cohen_kappa(y_pred: np.ndarray, y_true: np.ndarray, k: int = 3) -> float:
   129	    n = len(y_true)
   130	    if n == 0:
   131	        return -np.inf
   132	    # Observed linear disagreement
   133	    d_obs = float(np.mean(np.abs(y_pred - y_true) / (k - 1)))
   134	    p_hist = np.bincount(y_pred, minlength=k) / n
   135	    t_hist = np.bincount(y_true, minlength=k) / n
   136	    idx = np.arange(k, dtype=np.float64)
   137	    w_mat = np.abs(idx[:, None] - idx[None, :]) / (k - 1)
   138	    d_exp = float(p_hist @ w_mat @ t_hist)
   139	    if d_exp < 1e-12:
   140	        return -np.inf
   141	    return float(1.0 - d_obs / d_exp)
   142	
   143	
   144	def pick_max(vals: np.ndarray, rng: np.random.Generator) -> int:
   145	    m = np.max(vals)
   146	    if not np.isfinite(m):
   147	        return int(rng.integers(len(vals)))
   148	    c = np.where(vals >= m - 1e-12)[0]
   149	    return int(rng.choice(c))
   150	
   151	
   152	def holm_adjust(pvals: list[float]) -> list[float]:
   153	    m = len(pvals)
   154	    order = np.argsort(pvals)
   155	    adj = np.empty(m, dtype=np.float64)
   156	    running = 0.0
   157	    for rank, idx in enumerate(order):
   158	        val = (m - rank) * pvals[idx]
   159	        running = max(running, val)
   160	        adj[idx] = min(1.0, running)
   161	    return [float(x) for x in adj]
   162	
   163	
   164	def summarize_boot(arr: np.ndarray) -> dict:
   165	    arr = np.asarray(arr, dtype=np.float64)
   166	    b = len(arr)
   167	    p_up = (1.0 + float(np.sum(arr <= 0.0))) / (b + 1.0)
   168	    p_dn = (1.0 + float(np.sum(arr >= 0.0))) / (b + 1.0)
   169	    p2 = min(1.0, 2.0 * min(p_up, p_dn))
   170	    return {
   171	        "mean": float(np.mean(arr)),
   172	        "median": float(np.median(arr)),
   173	        "lo": float(np.percentile(arr, 2.5)),
   174	        "hi": float(np.percentile(arr, 97.5)),
   175	        "p_unadj": float(p2),
   176	    }
   177	
   178	
   179	def apply_verdict(sp_stat: dict, pe_stat: dict, margin_sp: float = MARGIN_SP) -> str:
   180	    """Mutually exclusive decision rule (REFUTED checked first, then CONFIRMED, else INCONCLUSIVE)."""
   181	    for st in (sp_stat, pe_stat):
   182	        if (st["mean"] < 0.0 and st["p_holm"] < 0.05) or (st["hi"] < margin_sp):
   183	            return "REFUTED"
   184	    if (
   185	        sp_stat["mean"] > 0.0
   186	        and pe_stat["mean"] > 0.0
   187	        and sp_stat["p_holm"] < 0.05
   188	        and pe_stat["p_holm"] < 0.05
   189	        and sp_stat["hi"] >= margin_sp
   190	        and pe_stat["hi"] >= margin_sp
   191	    ):
   192	        return "CONFIRMED"
   193	    return "INCONCLUSIVE"
   194	
   195	
   196	# --- Ordinal exponential tilt (1-param) & temperature + tilt (2-param) recalibrators ---
   197	GRADES = np.array([0.0, 1.0, 2.0], dtype=np.float64)
   198	
   199	
   200	def apply_tilt_1p(log_q: np.ndarray, delta: float) -> np.ndarray:
   201	    logits = log_q + delta * GRADES[None, :]
   202	    logits = logits - np.max(logits, axis=-1, keepdims=True)
   203	    e = np.exp(logits)
   204	    return floor_renorm(e / np.sum(e, axis=-1, keepdims=True))
   205	
   206	
   207	def fit_tilt_1p(log_q: np.ndarray, y: np.ndarray) -> float:
   208	    def nll(d: float) -> float:
   209	        logits = log_q + d * GRADES[None, :]
   210	        lse = np.log(np.sum(np.exp(logits - np.max(logits, axis=-1, keepdims=True)), axis=-1)) + np.max(logits, axis=-1)
   211	        return float(np.mean(lse - logits[np.arange(len(y)), y])) + 1e-4 * d * d
   212	
   213	    res = minimize_scalar(nll, bounds=(-5.0, 5.0), method="bounded")
   214	    return float(res.x)
   215	
   216	
   217	def apply_temp_tilt_2p(log_q: np.ndarray, tau: float, delta: float) -> np.ndarray:
   218	    logits = tau * log_q + delta * GRADES[None, :]
   219	    logits = logits - np.max(logits, axis=-1, keepdims=True)
   220	    e = np.exp(logits)
   221	    return floor_renorm(e / np.sum(e, axis=-1, keepdims=True))
   222	
   223	
   224	def fit_temp_tilt_2p(log_q: np.ndarray, y: np.ndarray) -> tuple[float, float]:
   225	    def nll(params: np.ndarray) -> float:
   226	        tau, d = float(params[0]), float(params[1])
   227	        logits = tau * log_q + d * GRADES[None, :]
   228	        m = np.max(logits, axis=-1)
   229	        lse = np.log(np.sum(np.exp(logits - m[:, None]), axis=-1)) + m
   230	        # Tiny L2 anchor around (tau=1, delta=0) for finite-n stability
   231	        return float(np.mean(lse - logits[np.arange(len(y)), y])) + 1e-3 * ((tau - 1.0) ** 2 + d * d)
   232	
   233	    res = minimize(nll, x0=np.array([1.0, 0.0]), bounds=[(0.1, 5.0), (-5.0, 5.0)], method="L-BFGS-B")
   234	    return float(res.x[0]), float(res.x[1])
   235	
   236	
   237	def cv_oof_recal_nrps(log_q: np.ndarray, y: np.ndarray, h: np.ndarray, mode: str, n_folds: int = 5) -> float:
   238	    """Strictly leak-free K-fold out-of-fold validation nRPS for recalibrated judge selection."""
   239	    n = len(y)
   240	    oof_rps = np.empty(n, dtype=np.float64)
   241	    for f in range(n_folds):
   242	        val_mask = (np.arange(n) % n_folds) == f
   243	        tr_mask = ~val_mask
   244	        if mode == "1p":
   245	            d = fit_tilt_1p(log_q[tr_mask], y[tr_mask])
   246	            q_val = apply_tilt_1p(log_q[val_mask], d)
   247	        else:
   248	            tau, d = fit_temp_tilt_2p(log_q[tr_mask], y[tr_mask])
   249	            q_val = apply_temp_tilt_2p(log_q[val_mask], tau, d)
   250	        oof_rps[val_mask] = rps_k3(q_val, h[val_mask])
   251	    return float(np.mean(oof_rps))
   252	
   253	
   254	def weighted_aurc(q: np.ndarray, y: np.ndarray, w: np.ndarray) -> float:
   255	    """Weighted selective-abstention AURC ordered by descending max-class confidence."""
   256	    conf = np.max(q, axis=-1)
   257	    err = (np.argmax(q, axis=-1) != y).astype(np.float64)
   258	    order = np.argsort(-conf, kind="mergesort")
   259	    w_ord = w[order]
   260	    e_ord = err[order]
   261	    cum_w = np.cumsum(w_ord)
   262	    cum_err = np.cumsum(w_ord * e_ord)
   263	    tot_w = cum_w[-1]
   264	    risks = cum_err / cum_w
   265	    # Trapezoid / step integral over coverage in (0, 1]
   266	    return float(np.sum(w_ord * risks) / tot_w)
   267	
   268	
   269	def load_data(runtime_cache: Path) -> tuple[list[dict], list[str], np.ndarray, np.ndarray, np.ndarray, dict]:
   270	    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
   271	    raw_by_tid: dict[str, dict] = {}
   272	    for line in runtime_cache.read_text(encoding="utf-8").splitlines():
   273	        if line.strip():
   274	            r = json.loads(line)
   275	            raw_by_tid[str(r["task_id"])] = r
   276	
   277	    tasks = []
   278	    for t in manifest["tasks"]:
   279	        r = raw_by_tid[str(t["task_id"])]
   280	        tasks.append(
   281	            {
   282	                "task_id": str(t["task_id"]),
   283	                "group_id": str(t["group_id"]),
   284	                "y": int(r["y"]),
   285	                "raw_winner": str(r["raw_winner"]),
   286	            }
   287	        )
   288	    n_items = len(tasks)
   289	    y = np.array([t["y"] for t in tasks], dtype=np.int64)
   290	    h = np.eye(3, dtype=np.float64)[y]
   291	
   292	    usable_judges: list[str] = []
   293	    excluded_judges: dict[str, dict] = {}
   294	    q_list: list[np.ndarray] = []
   295	    valid_counts: dict[str, int] = {}
   296	
   297	    for j in EXPECTED_JUDGES:
   298	        fp = FORECAST_DIR / f"{j}.jsonl"
   299	        preds: dict[str, list[float]] = {}
   300	        if fp.exists():
   301	            for line in fp.read_text(encoding="utf-8").splitlines():
   302	                if line.strip():
   303	                    obj = json.loads(line)
   304	                    preds[str(obj["task_id"])] = obj["p"]
   305	        n_valid = sum(1 for t in tasks if t["task_id"] in preds)
   306	        valid_counts[j] = n_valid
   307	        frac = n_valid / n_items
   308	        if frac < USABILITY_MIN_FRAC:
   309	            excluded_judges[j] = {"valid": n_valid, "total": n_items, "frac": round(frac, 4)}
   310	            continue
   311	        mat = np.empty((n_items, 3), dtype=np.float64)
   312	        for i, t in enumerate(tasks):
   313	            p = preds.get(t["task_id"], [1.0 / 3.0, 1.0 / 3.0, 1.0 / 3.0])
   314	            mat[i] = p
   315	        q_list.append(floor_renorm(mat))
   316	        usable_judges.append(j)
   317	
   318	    companies = {j.split("__")[0] for j in usable_judges}
   319	    if len(usable_judges) < 4 or len(companies) < 2:
   320	        raise RuntimeError(f"Usability gate failed: usable={usable_judges}, companies={companies}")
   321	
   322	    Q = np.stack(q_list, axis=0)  # (J, N, 3)
   323	    meta = {"usable_judges": usable_judges, "excluded_judges": excluded_judges, "valid_counts": valid_counts}
   324	    return tasks, usable_judges, Q, y, h, meta
   325	
   326	
   327	def compute_judge_table(judges: list[str], Q: np.ndarray, y: np.ndarray, h: np.ndarray) -> tuple[list[dict], dict]:
   328	    emp = np.mean(h, axis=0)
   329	    base_rps = float(np.mean(rps_k3(np.broadcast_to(emp, h.shape), h)))
   330	    unif_rps = float(np.mean(rps_k3(np.full_like(h, 1.0 / 3.0), h)))
   331	    rows = []
   332	    for ji, j in enumerate(judges):
   333	        q = Q[ji]
   334	        mu = q @ GRADES
   335	        pred = np.argmax(q, axis=-1)
   336	        r = float(np.mean(rps_k3(q, h)))
   337	        rows.append(
   338	            {
   339	                "judge": j,
   340	                "company": j.split("__")[0],
   341	                "nrps": r,
   342	                "skill_sp": 100.0 * (1.0 - r / base_rps),
   343	                "ce_nats": float(np.mean(ce_k3(q, h))),
   344	                "tvd_x100": 100.0 * float(np.mean(tvd_k3(q, h))),
   345	                "spearman": spearman_vec(mu, y.astype(np.float64)),
   346	                "pearson": pearson_vec(mu, y.astype(np.float64)),
   347	                "acc_3way": float(np.mean(pred == y)),
   348	                "kappa_linear": linear_cohen_kappa(pred, y, k=3),
   349	                "mean_p_left": float(np.mean(q[:, 0])),
   350	                "mean_p_tie": float(np.mean(q[:, 1])),
   351	                "mean_p_right": float(np.mean(q[:, 2])),
   352	            }
   353	        )
   354	    ref = {
   355	        "n_items": int(len(y)),
   356	        "emp_left": float(emp[0]),
   357	        "emp_tie": float(emp[1]),
   358	        "emp_right": float(emp[2]),
   359	        "base_rate_rps": base_rps,
   360	        "uniform_rps": unif_rps,
   361	        "n_judges_above_base": sum(1 for r in rows if r["skill_sp"] > 0.0),
   362	    }
   363	    return rows, ref
   364	
   365	
   366	def compute_joint_dominance(Q: np.ndarray, y: np.ndarray, h: np.ndarray, seed: int = 202612115, draws: int = 2000) -> float:
   367	    J, N, _ = Q.shape
   368	    rng = np.random.default_rng(seed)
   369	    rps_mat = np.stack([rps_k3(Q[j], h) for j in range(J)], axis=0)
   370	    mu_mat = np.einsum("jnk,k->jn", Q, GRADES)
   371	    y_f = y.astype(np.float64)
   372	    same = 0
   373	    for _ in range(draws):
   374	        idx = rng.integers(0, N, size=N)
   375	        best_r = int(np.argmin(np.mean(rps_mat[:, idx], axis=1)))
   376	        sp = [spearman_vec(mu_mat[j, idx], y_f[idx]) for j in range(J)]
   377	        pe = [pearson_vec(mu_mat[j, idx], y_f[idx]) for j in range(J)]
   378	        if best_r == int(np.argmax(sp)) == int(np.argmax(pe)):
   379	            same += 1
   380	    return float(same / draws)
   381	
   382	
   383	def run_bootstrap_block(
   384	    Q: np.ndarray,
   385	    y: np.ndarray,
   386	    h: np.ndarray,
   387	    budgets: tuple[int, ...],
   388	    reps: int,
   389	    splits: int,
   390	    seed: int,

exec
/bin/zsh -lc "cat -n scripts/run_exp114.py | tail -375; head -6 REVIEW_REGISTRATION.md | cut -c1-140; python3 -B -m pytest -s -p no:cacheprovider -q tests -k 'not freeze' 2>&1 | tail -12; shasum -a 256 manifest/exp114*; head -19 manifest/exp114*" in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals/experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026
 succeeded in 95ms:
   391	    run_recal_cv: bool = True,
   392	    recal_reps: int = 200,
   393	    recal_splits: int = 10,
   394	) -> dict:
   395	    J, N, _ = Q.shape
   396	    rng = np.random.default_rng(seed)
   397	
   398	    rps_mat = np.stack([rps_k3(Q[j], h) for j in range(J)], axis=0)
   399	    ce_mat = np.stack([ce_k3(Q[j], h) for j in range(J)], axis=0)
   400	    tvd_mat = np.stack([tvd_k3(Q[j], h) for j in range(J)], axis=0)
   401	    mu_mat = np.einsum("jnk,k->jn", Q, GRADES)
   402	    pred_mat = np.argmax(Q, axis=-1)
   403	    logQ = np.log(np.clip(Q, EPS_FLOOR, 1.0))
   404	    y_f = y.astype(np.float64)
   405	
   406	    # Storage per budget for primary & val_skill>0
   407	    out_budgets: dict[int, dict[str, np.ndarray]] = {}
   408	    cap_counts = {n: 0 for n in budgets}
   409	    min_val_uniq = 10**9
   410	    for n in budgets:
   411	        out_budgets[n] = {
   412	            k: np.zeros(reps, dtype=np.float64)
   413	            for k in (
   414	                "sp_nrps", "pe_nrps", "sp_ce", "pe_ce", "sp_tvd", "pe_tvd",
   415	                "valpos_sp_nrps", "valpos_pe_nrps", "valpos_fb",
   416	            )
   417	        }
   418	
   419	    # Extra n=100 secondaries (agreement comparators, downstream, pick shares)
   420	    agree_res = {k: np.zeros(reps, dtype=np.float64) for k in ("acc_nrps", "kappa_nrps", "acc_ce", "kappa_ce")}
   421	    down_keys = ("left_mae", "tie_mae", "right_mae", "acc_3way", "aurc")
   422	    down_res = {f"{comp}_{dk}": np.zeros(reps, dtype=np.float64) for comp in ("sp", "pe") for dk in down_keys}
   423	    pick_counts = {sel: np.zeros(J, dtype=np.int64) for sel in ("nrps", "spearman", "pearson", "acc", "kappa")}
   424	
   425	    # Pre-generate outer bootstrap + splits so all comparators share identical splits
   426	    for r in range(reps):
   427	        draw = rng.integers(0, N, size=N)
   428	        uniq, counts = np.unique(draw, return_counts=True)
   429	        u_len = len(uniq)
   430	        half = u_len // 2
   431	
   432	        acc_b = {n: {k: 0.0 for k in out_budgets[n]} for n in budgets}
   433	        acc_ag = {k: 0.0 for k in agree_res}
   434	        acc_dn = {k: 0.0 for k in down_res}
   435	
   436	        for _ in range(splits):
   437	            perm = rng.permutation(u_len)
   438	            val_u = uniq[perm[:half]]
   439	            tst_u = uniq[perm[half:]]
   440	            tst_w = counts[perm[half:]].astype(np.float64)
   441	            tst_w_norm = tst_w / np.sum(tst_w)
   442	            min_val_uniq = min(min_val_uniq, len(val_u))
   443	
   444	            # Pool-half base rate on unique val items (matching Exp 99 / 112 / 113)
   445	            emp_val = np.mean(h[val_u], axis=0)
   446	            base_tst_rps = float(np.sum(tst_w_norm * rps_k3(np.broadcast_to(emp_val, (len(tst_u), 3)), h[tst_u])))
   447	            scale = 100.0 / base_tst_rps
   448	
   449	            tst_rps_j = rps_mat[:, tst_u] @ tst_w_norm
   450	            tst_ce_j = ce_mat[:, tst_u] @ tst_w_norm
   451	            tst_tvd_j = tvd_mat[:, tst_u] @ tst_w_norm
   452	
   453	            # Downstream per-judge metrics on test half (weighted by outer multiplicity tst_w)
   454	            emp_tst = h[tst_u].T @ tst_w_norm  # (3,)
   455	            j_left_mae = np.abs(np.einsum("jn,n->j", Q[:, tst_u, 0], tst_w_norm) - emp_tst[0])
   456	            j_tie_mae = np.abs(np.einsum("jn,n->j", Q[:, tst_u, 1], tst_w_norm) - emp_tst[1])
   457	            j_right_mae = np.abs(np.einsum("jn,n->j", Q[:, tst_u, 2], tst_w_norm) - emp_tst[2])
   458	            j_acc3 = (pred_mat[:, tst_u] == y[tst_u][None, :]) @ tst_w_norm
   459	            j_aurc = np.array([weighted_aurc(Q[j, tst_u], y[tst_u], tst_w) for j in range(J)], dtype=np.float64)
   460	
   461	            val_perm = rng.permutation(val_u)
   462	            for n in budgets:
   463	                n_eff = min(n, len(val_perm))
   464	                if n_eff < n:
   465	                    cap_counts[n] += 1
   466	                v_idx = val_perm[:n_eff]
   467	                yv = y[v_idx]
   468	                yvf = y_f[v_idx]
   469	
   470	                v_rps = np.mean(rps_mat[:, v_idx], axis=1)
   471	                v_sp = np.array([spearman_vec(mu_mat[j, v_idx], yvf) for j in range(J)])
   472	                v_pe = np.array([pearson_vec(mu_mat[j, v_idx], yvf) for j in range(J)])
   473	
   474	                j_r = pick_max(-v_rps, rng)
   475	                j_s = pick_max(v_sp, rng)
   476	                j_p = pick_max(v_pe, rng)
   477	
   478	                acc_b[n]["sp_nrps"] += scale * (tst_rps_j[j_s] - tst_rps_j[j_r])
   479	                acc_b[n]["pe_nrps"] += scale * (tst_rps_j[j_p] - tst_rps_j[j_r])
   480	                acc_b[n]["sp_ce"] += tst_ce_j[j_s] - tst_ce_j[j_r]
   481	                acc_b[n]["pe_ce"] += tst_ce_j[j_p] - tst_ce_j[j_r]
   482	                acc_b[n]["sp_tvd"] += 100.0 * (tst_tvd_j[j_s] - tst_tvd_j[j_r])
   483	                acc_b[n]["pe_tvd"] += 100.0 * (tst_tvd_j[j_p] - tst_tvd_j[j_r])
   484	
   485	                # Leak-free val_skill > 0 filter
   486	                emp_v = np.mean(h[v_idx], axis=0)
   487	                base_v_rps = float(np.mean(rps_k3(np.broadcast_to(emp_v, (n_eff, 3)), h[v_idx])))
   488	                elig = np.where(v_rps < base_v_rps)[0]
   489	                if len(elig) < 2:
   490	                    elig = np.arange(J)
   491	                    acc_b[n]["valpos_fb"] += 1.0
   492	                jr_e = elig[pick_max(-v_rps[elig], rng)]
   493	                js_e = elig[pick_max(v_sp[elig], rng)]
   494	                jp_e = elig[pick_max(v_pe[elig], rng)]
   495	                acc_b[n]["valpos_sp_nrps"] += scale * (tst_rps_j[js_e] - tst_rps_j[jr_e])
   496	                acc_b[n]["valpos_pe_nrps"] += scale * (tst_rps_j[jp_e] - tst_rps_j[jr_e])
   497	
   498	                if n == 100:
   499	                    v_acc = np.mean(pred_mat[:, v_idx] == yv[None, :], axis=1)
   500	                    v_kap = np.array([linear_cohen_kappa(pred_mat[j, v_idx], yv, k=3) for j in range(J)])
   501	                    j_a = pick_max(v_acc, rng)
   502	                    j_k = pick_max(v_kap, rng)
   503	
   504	                    pick_counts["nrps"][j_r] += 1
   505	                    pick_counts["spearman"][j_s] += 1
   506	                    pick_counts["pearson"][j_p] += 1
   507	                    pick_counts["acc"][j_a] += 1
   508	                    pick_counts["kappa"][j_k] += 1
   509	
   510	                    acc_ag["acc_nrps"] += scale * (tst_rps_j[j_a] - tst_rps_j[j_r])
   511	                    acc_ag["kappa_nrps"] += scale * (tst_rps_j[j_k] - tst_rps_j[j_r])
   512	                    acc_ag["acc_ce"] += tst_ce_j[j_a] - tst_ce_j[j_r]
   513	                    acc_ag["kappa_ce"] += tst_ce_j[j_k] - tst_ce_j[j_r]
   514	
   515	                    # Downstream: positive favors nRPS (lower MAE/AURC, higher acc_3way)
   516	                    for comp, jc in (("sp", j_s), ("pe", j_p)):
   517	                        acc_dn[f"{comp}_left_mae"] += 100.0 * (j_left_mae[jc] - j_left_mae[j_r])
   518	                        acc_dn[f"{comp}_tie_mae"] += 100.0 * (j_tie_mae[jc] - j_tie_mae[j_r])
   519	                        acc_dn[f"{comp}_right_mae"] += 100.0 * (j_right_mae[jc] - j_right_mae[j_r])
   520	                        acc_dn[f"{comp}_acc_3way"] += 100.0 * (j_acc3[j_r] - j_acc3[jc])
   521	                        acc_dn[f"{comp}_aurc"] += 100.0 * (j_aurc[jc] - j_aurc[j_r])
   522	
   523	        for n in budgets:
   524	            for k in out_budgets[n]:
   525	                out_budgets[n][k][r] = acc_b[n][k] / splits
   526	        for k in agree_res:
   527	            agree_res[k][r] = acc_ag[k] / splits
   528	        for k in down_res:
   529	            down_res[k][r] = acc_dn[k] / splits
   530	
   531	    # Format primary & budget summaries
   532	    primary_by_n = {}
   533	    valpos_by_n = {}
   534	    for n in budgets:
   535	        sp_s = summarize_boot(out_budgets[n]["sp_nrps"])
   536	        pe_s = summarize_boot(out_budgets[n]["pe_nrps"])
   537	        ph = holm_adjust([sp_s["p_unadj"], pe_s["p_unadj"]])
   538	        sp_s["p_holm"], pe_s["p_holm"] = ph[0], ph[1]
   539	
   540	        sp_ce = summarize_boot(out_budgets[n]["sp_ce"])
   541	        pe_ce = summarize_boot(out_budgets[n]["pe_ce"])
   542	        ph_ce = holm_adjust([sp_ce["p_unadj"], pe_ce["p_unadj"]])
   543	        sp_ce["p_holm"], pe_ce["p_holm"] = ph_ce[0], ph_ce[1]
   544	
   545	        sp_tv = summarize_boot(out_budgets[n]["sp_tvd"])
   546	        pe_tv = summarize_boot(out_budgets[n]["pe_tvd"])
   547	        ph_tv = holm_adjust([sp_tv["p_unadj"], pe_tv["p_unadj"]])
   548	        sp_tv["p_holm"], pe_tv["p_holm"] = ph_tv[0], ph_tv[1]
   549	
   550	        primary_by_n[str(n)] = {
   551	            "vs_spearman_nrps_sp": sp_s,
   552	            "vs_pearson_nrps_sp": pe_s,
   553	            "vs_spearman_ce_nats": sp_ce,
   554	            "vs_pearson_ce_nats": pe_ce,
   555	            "vs_spearman_tvd_x100": sp_tv,
   556	            "vs_pearson_tvd_x100": pe_tv,
   557	            "cap_frac": cap_counts[n] / (reps * splits),
   558	        }
   559	
   560	        vp_sp = summarize_boot(out_budgets[n]["valpos_sp_nrps"])
   561	        vp_pe = summarize_boot(out_budgets[n]["valpos_pe_nrps"])
   562	        ph_vp = holm_adjust([vp_sp["p_unadj"], vp_pe["p_unadj"]])
   563	        vp_sp["p_holm"], vp_pe["p_holm"] = ph_vp[0], ph_vp[1]
   564	        valpos_by_n[str(n)] = {
   565	            "vs_spearman_nrps_sp": vp_sp,
   566	            "vs_pearson_nrps_sp": vp_pe,
   567	            "fallback_frac": float(np.mean(out_budgets[n]["valpos_fb"])),
   568	        }
   569	
   570	    # Agreement secondary
   571	    ag_acc = summarize_boot(agree_res["acc_nrps"])
   572	    ag_kap = summarize_boot(agree_res["kappa_nrps"])
   573	    ph_ag = holm_adjust([ag_acc["p_unadj"], ag_kap["p_unadj"]])
   574	    ag_acc["p_holm"], ag_kap["p_holm"] = ph_ag[0], ph_ag[1]
   575	    agreement_n100 = {
   576	        "vs_acc_3way_nrps_sp": ag_acc,
   577	        "vs_kappa_linear_nrps_sp": ag_kap,
   578	        "vs_acc_3way_ce_nats": summarize_boot(agree_res["acc_ce"]),
   579	        "vs_kappa_linear_ce_nats": summarize_boot(agree_res["kappa_ce"]),
   580	    }
   581	
   582	    # Downstream secondary
   583	    downstream_n100 = {}
   584	    for dk in down_keys:
   585	        s_sp = summarize_boot(down_res[f"sp_{dk}"])
   586	        s_pe = summarize_boot(down_res[f"pe_{dk}"])
   587	        ph_d = holm_adjust([s_sp["p_unadj"], s_pe["p_unadj"]])
   588	        s_sp["p_holm"], s_pe["p_holm"] = ph_d[0], ph_d[1]
   589	        downstream_n100[dk] = {"vs_spearman_pp": s_sp, "vs_pearson_pp": s_pe}
   590	
   591	    # Leak-free 5-fold CV recalibration secondary (1p tilt and 2p temp+tilt) at n=100
   592	    recal_out = {}
   593	    if run_recal_cv:
   594	        rng_rc = np.random.default_rng(seed + 777)
   595	        for mode in ("1p", "2p"):
   596	            cv_sp = np.zeros(recal_reps, dtype=np.float64)
   597	            cv_pe = np.zeros(recal_reps, dtype=np.float64)
   598	            ins_sp = np.zeros(recal_reps, dtype=np.float64)
   599	            ins_pe = np.zeros(recal_reps, dtype=np.float64)
   600	            opt_gap = np.zeros(recal_reps, dtype=np.float64)  # test RPS(ins) - test RPS(cv) in sp (>0 means CV beats in-sample)
   601	
   602	            for r in range(recal_reps):
   603	                draw = rng_rc.integers(0, N, size=N)
   604	                uniq, counts = np.unique(draw, return_counts=True)
   605	                half = len(uniq) // 2
   606	                s_cv_sp = s_cv_pe = s_ins_sp = s_ins_pe = s_opt = 0.0
   607	
   608	                for _ in range(recal_splits):
   609	                    perm = rng_rc.permutation(len(uniq))
   610	                    val_u = uniq[perm[:half]]
   611	                    tst_u = uniq[perm[half:]]
   612	                    tst_w = counts[perm[half:]].astype(np.float64)
   613	                    tst_w_norm = tst_w / np.sum(tst_w)
   614	
   615	                    emp_val = np.mean(h[val_u], axis=0)
   616	                    base_tst_rps = float(np.sum(tst_w_norm * rps_k3(np.broadcast_to(emp_val, (len(tst_u), 3)), h[tst_u])))
   617	                    scale = 100.0 / base_tst_rps
   618	
   619	                    v_idx = rng_rc.permutation(val_u)[: min(100, len(val_u))]
   620	                    yv = y[v_idx]
   621	                    hv = h[v_idx]
   622	                    yvf = y_f[v_idx]
   623	
   624	                    v_sp = np.array([spearman_vec(mu_mat[j, v_idx], yvf) for j in range(J)])
   625	                    v_pe = np.array([pearson_vec(mu_mat[j, v_idx], yvf) for j in range(J)])
   626	                    v_cv = np.empty(J, dtype=np.float64)
   627	                    v_ins = np.empty(J, dtype=np.float64)
   628	                    tst_recal_rps = np.empty(J, dtype=np.float64)
   629	
   630	                    for j in range(J):
   631	                        v_cv[j] = cv_oof_recal_nrps(logQ[j, v_idx], yv, hv, mode=mode, n_folds=5)
   632	                        if mode == "1p":
   633	                            d = fit_tilt_1p(logQ[j, v_idx], yv)
   634	                            q_v_rc = apply_tilt_1p(logQ[j, v_idx], d)
   635	                            q_t_rc = apply_tilt_1p(logQ[j, tst_u], d)
   636	                        else:
   637	                            tau, d = fit_temp_tilt_2p(logQ[j, v_idx], yv)
   638	                            q_v_rc = apply_temp_tilt_2p(logQ[j, v_idx], tau, d)
   639	                            q_t_rc = apply_temp_tilt_2p(logQ[j, tst_u], tau, d)
   640	                        v_ins[j] = float(np.mean(rps_k3(q_v_rc, hv)))
   641	                        tst_recal_rps[j] = float(np.sum(tst_w_norm * rps_k3(q_t_rc, h[tst_u])))
   642	
   643	                    j_cv = pick_max(-v_cv, rng_rc)
   644	                    j_ins = pick_max(-v_ins, rng_rc)
   645	                    j_s = pick_max(v_sp, rng_rc)
   646	                    j_p = pick_max(v_pe, rng_rc)
   647	
   648	                    s_cv_sp += scale * (tst_recal_rps[j_s] - tst_recal_rps[j_cv])
   649	                    s_cv_pe += scale * (tst_recal_rps[j_p] - tst_recal_rps[j_cv])
   650	                    s_ins_sp += scale * (tst_recal_rps[j_s] - tst_recal_rps[j_ins])
   651	                    s_ins_pe += scale * (tst_recal_rps[j_p] - tst_recal_rps[j_ins])
   652	                    s_opt += scale * (tst_recal_rps[j_ins] - tst_recal_rps[j_cv])
   653	
   654	                cv_sp[r] = s_cv_sp / recal_splits
   655	                cv_pe[r] = s_cv_pe / recal_splits
   656	                ins_sp[r] = s_ins_sp / recal_splits
   657	                ins_pe[r] = s_ins_pe / recal_splits
   658	                opt_gap[r] = s_opt / recal_splits
   659	
   660	            st_cv_sp, st_cv_pe = summarize_boot(cv_sp), summarize_boot(cv_pe)
   661	            ph_cv = holm_adjust([st_cv_sp["p_unadj"], st_cv_pe["p_unadj"]])
   662	            st_cv_sp["p_holm"], st_cv_pe["p_holm"] = ph_cv[0], ph_cv[1]
   663	
   664	            st_in_sp, st_in_pe = summarize_boot(ins_sp), summarize_boot(ins_pe)
   665	            ph_in = holm_adjust([st_in_sp["p_unadj"], st_in_pe["p_unadj"]])
   666	            st_in_sp["p_holm"], st_in_pe["p_holm"] = ph_in[0], ph_in[1]
   667	
   668	            recal_out[mode] = {
   669	                "reps": recal_reps,
   670	                "splits": recal_splits,
   671	                "cv5_vs_spearman_nrps_sp": st_cv_sp,
   672	                "cv5_vs_pearson_nrps_sp": st_cv_pe,
   673	                "insample_vs_spearman_nrps_sp": st_in_sp,
   674	                "insample_vs_pearson_nrps_sp": st_in_pe,
   675	                "insample_minus_cv5_test_regret_sp": summarize_boot(opt_gap),
   676	            }
   677	
   678	    total_picks = reps * splits
   679	    pick_shares = {sel: [round(float(x / total_picks), 4) for x in cnts] for sel, cnts in pick_counts.items()}
   680	    return {
   681	        "primary_as_is": primary_by_n,
   682	        "val_filtered_above_base": valpos_by_n,
   683	        "secondary_agreement_n100": agreement_n100,
   684	        "secondary_downstream_n100": downstream_n100,
   685	        "secondary_recal_n100": recal_out,
   686	        "pick_shares_n100": pick_shares,
   687	        "min_val_uniq": int(min_val_uniq),
   688	    }
   689	
   690	
   691	def main() -> int:
   692	    ap = argparse.ArgumentParser(description=__doc__)
   693	    ap.add_argument("--runtime-cache", default=str(RUNTIME_CACHE))
   694	    ap.add_argument("--reps", type=int, default=REGISTERED_REPS)
   695	    ap.add_argument("--splits", type=int, default=REGISTERED_SPLITS)
   696	    ap.add_argument("--seed", type=int, default=REGISTERED_SEED)
   697	    ap.add_argument("--exploratory-no-freeze", action="store_true")
   698	    args = ap.parse_args()
   699	
   700	    reg = None
   701	    if not args.exploratory_no_freeze:
   702	        reg = verify_freeze(EXP114_DIR)
   703	        if (args.reps, args.splits, args.seed) != (REGISTERED_REPS, REGISTERED_SPLITS, REGISTERED_SEED):
   704	            raise RuntimeError("Non-registered reps/splits/seed require --exploratory-no-freeze")
   705	
   706	    tasks, judges, Q, y, h, meta = load_data(Path(args.runtime_cache))
   707	    judge_rows, ref = compute_judge_table(judges, Q, y, h)
   708	    dom = compute_joint_dominance(Q, y, h)
   709	
   710	    main_res = run_bootstrap_block(
   711	        Q, y, h, budgets=(25, 50, 100, 200), reps=args.reps, splits=args.splits, seed=args.seed, run_recal_cv=True
   712	    )
   713	    p100 = main_res["primary_as_is"]["100"]
   714	    verdict = apply_verdict(p100["vs_spearman_nrps_sp"], p100["vs_pearson_nrps_sp"])
   715	
   716	    # no_both_bad sensitivity
   717	    keep_nb = np.array([t["raw_winner"] != "both_bad" for t in tasks], dtype=bool)
   718	    nb_res = run_bootstrap_block(
   719	        Q[:, keep_nb, :], y[keep_nb], h[keep_nb], budgets=(100,), reps=args.reps, splits=args.splits,
   720	        seed=args.seed + 1000, run_recal_cv=False,
   721	    )
   722	
   723	    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
   724	    full = {
   725	        "schema_version": "exp114-results-v1",
   726	        "mode": "exploratory" if args.exploratory_no_freeze else "confirmatory",
   727	        "registration_commit": reg["registration_commit"] if reg else None,
   728	        "headline_verdict_n100": verdict,
   729	        "all_judges_below_base_rate": ref["n_judges_above_base"] == 0,
   730	        "joint_dominance_frac": dom,
   731	        "reference": ref,
   732	        "pool_meta": meta,
   733	        "judges": judge_rows,
   734	        "primary_as_is": main_res["primary_as_is"],
   735	        "val_filtered_above_base": main_res["val_filtered_above_base"],
   736	        "secondary_agreement_n100": main_res["secondary_agreement_n100"],
   737	        "secondary_downstream_n100": main_res["secondary_downstream_n100"],
   738	        "secondary_recal_n100": main_res["secondary_recal_n100"],
   739	        "pick_shares_n100": {
   740	            sel: {judges[i]: sh for i, sh in enumerate(arr)}
   741	            for sel, arr in main_res["pick_shares_n100"].items()
   742	        },
   743	        "min_val_uniq": main_res["min_val_uniq"],
   744	        "secondary_no_both_bad_n100": {
   745	            "n_items": int(np.sum(keep_nb)),
   746	            "primary_as_is": nb_res["primary_as_is"]["100"],
   747	            "val_filtered_above_base": nb_res["val_filtered_above_base"]["100"],
   748	        },
   749	    }
   750	    (RESULTS_DIR / "exp114_results.json").write_text(json.dumps(full, indent=2) + "\n", encoding="utf-8")
   751	
   752	    with (RESULTS_DIR / "exp114_judge_table.csv").open("w", newline="", encoding="utf-8") as fh:
   753	        w = csv.DictWriter(fh, fieldnames=list(judge_rows[0].keys()))
   754	        w.writeheader()
   755	        w.writerows(judge_rows)
   756	
   757	    print(f"EXP 114 VERDICT (n=100): {verdict}")
   758	    print(f"  Judges > base rate: {ref['n_judges_above_base']}/{len(judges)}, joint dominance: {100*dom:.2f}%")
   759	    print(f"  vs Spearman: {p100['vs_spearman_nrps_sp']['mean']:+.2f} [{p100['vs_spearman_nrps_sp']['lo']:+.2f}, {p100['vs_spearman_nrps_sp']['hi']:+.2f}] sp (p_Holm={p100['vs_spearman_nrps_sp']['p_holm']:.4f})")
   760	    print(f"  vs Pearson:  {p100['vs_pearson_nrps_sp']['mean']:+.2f} [{p100['vs_pearson_nrps_sp']['lo']:+.2f}, {p100['vs_pearson_nrps_sp']['hi']:+.2f}] sp (p_Holm={p100['vs_pearson_nrps_sp']['p_holm']:.4f})")
   761	    return 0
   762	
   763	
   764	if __name__ == "__main__":
   765	    raise SystemExit(main())
OpenAI Codex v0.179.0
--------
workdir: /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals/experiments/114_preregistered_multi_frontier_arena_pairwise_pre
model: gpt-6.3-astra
provider: openai
approval: never
/usr/local/bin/python3: No module named pytest
13f738f8a0d45a491022c777831caa78c5d2137c81b083c18522b098da2b5fa4  manifest/exp114_sample_manifest.json
{
  "batch_size": 18,
  "max_prompt_chars": 3500,
  "max_reply_chars": 4500,
  "n_batches": 30,
  "n_tasks": 540,
  "release": "lmarena-ai/arena-human-preference-140k",
  "revision": "6322995ab34d7c2693e3f47dd13fa5caa0789a74",
  "sample_tag": "exp114-sample",
  "schema_version": "exp114-manifest-v1",
  "source_split": "exp99_analysis_only",
  "tasks": [
    {
      "batch_id": 0,
      "group_id": "3e71de580e6caaf4739577148ca219c4ae9f6212f751d4a2006c2356576c3ee5",
      "left_output_conv_sha256": "e89de3c8bd4220cea48913d496b3e2fc40ca5f6e6e55b7f916ebe681712ccf77",
      "release_row_id": "5299d2fe-801f-4dcc-87fa-ef10a04de4aa",
      "right_output_conv_sha256": "5782596c24ef2dac085580a37e8c8e13faa5d4eafd1d10a5726d31e7b8ed3d43",
      "set": "arena_s3",

exec
/bin/zsh -lc "which -a python3 pytest; ls -d ../../.venv* ~/miniconda*/bin/python* /opt/homebrew/bin/python* 2>/dev/null; git ls-files --others --exclude-standard . 2>/dev/null; python3 -B -c 'import json,collections,gzip,glob
t=json.load(open(\"manifest/exp114_sample_manifest.json\"))[\"tasks\"]
print(len(t),len(set(x[\"group_id\"] for x in t)),len(set(x[\"task_id\"] for x in t)),set(collections.Counter(x[\"batch_id\"] for x in t).values()),set().union(*(x.keys() for x in t)))
print(json.loads(next(gzip.open(glob.glob(\"../99_*/manifest/task_manifest.jsonl.gz\")[0]))).keys())'; ls -d ../../.*env* ~/miniconda3 ~/anaconda3 ~/.venv /opt/homebrew/bin/python3 2>/dev/null; python3 -B -c 'import scipy'" in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals/experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026
 exited 1 in 2792ms:
/usr/local/bin/python3
/usr/bin/python3
/Users/brandomiranda/uv_envs/no-gold-ref-judge/bin/python3
/opt/homebrew/bin/python3
/usr/local/bin/python3
/Users/brandomiranda/uv_envs/no-gold-ref-judge/bin/pytest
zsh:1: no matches found: ../../.venv*
PROTOCOL.md
REVIEW_REGISTRATION.md
manifest/exp114_sample_manifest.json
manifest/sample_audit.json
scripts/elicit_frontier_exp114.py
scripts/prepare_exp114_data.py
scripts/run_exp114.py
tests/test_exp114_guards.py
540 540 540 {18} {'right_output_conv_sha256', 'left_output_conv_sha256', 'release_row_id', 'task_id', 'batch_id', 'group_id', 'set'}
dict_keys(['group_id', 'left_output_conv_sha256', 'release', 'release_revision', 'release_row_id', 'right_output_conv_sha256', 'set', 'split', 'task_id'])
zsh:4: no matches found: ../../.*env*
Traceback (most recent call last):
  File "<string>", line 1, in <module>
ModuleNotFoundError: No module named 'scipy'

exec
/bin/zsh -lc "export PYTHONDONTWRITEBYTECODE=1; pytest -s -p no:cacheprovider -q tests --tb=short 2>&1 | tail -18; ~/uv_envs/no-gold-ref-judge/bin/python3 -B -c 'import sys;sys.path.insert(0,\"scripts\");import run_exp114 as r,elicit_frontier_exp114 as e,numpy as np
print(e.parse_json_batch(\"[{\\\"id\\\":\\\"a\\\",\\\"p\\\":[true,false,false]}]\",{\"a\"}))
q=np.array([[.9,.05,.05],[.8,.1,.1]]); y=np.array([0,1]); w=np.array([1,2]);print(r.weighted_aurc(q,y,w),r.weighted_aurc(q.repeat(w,0),y.repeat(w),np.ones(3)))
s=dict(mean=.5,hi=1.,p_holm=.04);print(r.apply_verdict(s,s));print(r.apply_verdict(s,dict(s,p_holm=.05)))'" in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals/experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026
 succeeded in 3512ms:
....E
==================================== ERRORS ====================================
_______ ERROR at setup of test_verify_freeze_rejects_missing_or_tampered _______
/Library/Frameworks/Python.framework/Versions/3.11/lib/python3.11/tempfile.py:299: in gettempdir
    return _os.fsdecode(_gettempdir())
                        ^^^^^^^^^^^^^
/Library/Frameworks/Python.framework/Versions/3.11/lib/python3.11/tempfile.py:292: in _gettempdir
    tempdir = _get_default_tempdir()
              ^^^^^^^^^^^^^^^^^^^^^^
/Library/Frameworks/Python.framework/Versions/3.11/lib/python3.11/tempfile.py:223: in _get_default_tempdir
    raise FileNotFoundError(_errno.ENOENT,
E   FileNotFoundError: [Errno 2] No usable temporary directory found in ['/var/folders/ym/nmb6wx4n4g1c61lp9hwx4h4c0000gn/T/', '/tmp', '/var/tmp', '/usr/tmp', '/Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals/experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026']
=========================== short test summary info ============================
ERROR tests/test_exp114_guards.py::test_verify_freeze_rejects_missing_or_tampered
4 passed, 1 error in 1.33s
{'a': [1.0, 0.0, 0.0]}
0.4444444444444444 0.38888888888888884
CONFIRMED
INCONCLUSIVE

codex
The manifest hash matches the audit, and all 540 prompt groups are distinct. I found a freeze gap and reproduced a weighting discrepancy. Four guards passed. The read-only workspace blocked the temporary-directory fixture, so I’ll run the freeze guard in memory.
exec
/bin/zsh -lc "~/uv_envs/no-gold-ref-judge/bin/python3 -B -c 'import sys,json,subprocess;from unittest.mock import patch;from pathlib import Path
sys.path.insert(0,\"tests\");import test_exp114_guards as t
r=t.R114; d=r.EXP114_DIR; mem={}; key=d/\"REGISTRATION.json\"; orig=Path.read_text; exists=Path.exists
with patch.object(Path,\"exists\",lambda p: p in mem or exists(p)),patch.object(Path,\"read_text\",lambda p,**kw: mem[p] if p in mem else orig(p,**kw)),patch.object(Path,\"write_text\",lambda p,v,**kw:mem.update({p:v})):
 t.test_verify_freeze_rejects_missing_or_tampered(d);print(\"mock guard passed\")
 c=subprocess.check_output([\"git\",\"rev-parse\",\"HEAD\"],stderr=subprocess.DEVNULL).decode().strip()
 mem[key]=json.dumps(dict(registration_commit=c,files_sha256={p:r.sha256_file(d/p) for p in r.REQUIRED_FROZEN_FILES}))
 print(\"accepted HEAD with untracked files\",r.verify_freeze(d)[\"registration_commit\"]==c)
' ; git status --porcelain -uall -- . 2>/dev/null" in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals/experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026
 succeeded in 4737ms:
mock guard passed
accepted HEAD with untracked files True
?? experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/PROTOCOL.md
?? experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/REVIEW_REGISTRATION.md
?? experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/manifest/exp114_sample_manifest.json
?? experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/manifest/sample_audit.json
?? experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/scripts/elicit_frontier_exp114.py
?? experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/scripts/prepare_exp114_data.py
?? experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/scripts/run_exp114.py
?? experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/tests/test_exp114_guards.py

codex
**Verdict: GO-AFTER-FIXES.** Resolve the blockers before eliciting any forecast.

### BLOCKER

1. **Freeze verification accepts uncommitted files.** `run_exp114.py:64–89` checks that the commit exists and local hashes match a mutable registration file. I reproduced acceptance of `HEAD` while every Exp 114 file was untracked. **Fix:** Compare each registered hash against both the committed Git blob and working file. Require a committed registration receipt on `main`, established before forecasting.

2. **Exploratory forecasts can contaminate confirmatory results.** `elicit_frontier_exp114.py:228–235,269–280` uses the same forecast directory in both modes and resumes existing predictions. **Fix:** Separate exploratory and confirmatory directories. Bind every forecast to the registration digest, judge configuration and batch identifier. Reject mismatched or unregistered records.

3. **Label integrity is unverified.** `prepare_exp114_data.py:115–119` and `run_exp114.py:269–290` allow mutable runtime labels to determine results. Text hashes cannot detect swapped votes. **Fix:** Freeze a digest of canonical ordered `(task_id, y, raw_winner)` records, verify the source snapshot revision and recompute the digest before analysis. Reject duplicates and invalid labels.

4. **Judge isolation does not guarantee label blindness.** `elicit_frontier_exp114.py:136–195,250–251` leaves the combined label/text cache accessible to local clients. Timeout exceptions can also print the complete prompt into logs. **Fix:** Create a separate text-only elicitation cache, enforce tool/file isolation for every provider, and log sanitized exception types without command arguments.

5. **Recalibration bootstrap contradicts the protocol.** `run_exp114.py:392–393,593–609` uses **200 × 10** instead of the registered **1,000 × 50**. The two recalibration modes also consume different random splits. **Fix:** Use the registered replicate and split counts, with shared precomputed sampling indices across both modes and comparators.

6. **Forecast validity gate counts invalid predictions.** `elicit_frontier_exp114.py:198–225` accepts JSON booleans as probabilities. `run_exp114.py:297–316` counts IDs without revalidating probabilities and silently overwrites duplicates. I reproduced acceptance of `[true,false,false]`. **Fix:** Share a strict simplex validator across parsing, resume and analysis. Reject booleans, duplicates, nonfinite values and malformed vectors before computing the 513/540 threshold.

### MINOR

7. **Weighted area under the risk–coverage curve differs from replicated bootstrap observations.** `run_exp114.py:254–266` evaluates risk only after each entire multiplicity block. A deterministic example produced `0.444444` versus `0.388889` with explicit replication. **Fix:** Expand integer multiplicities before cumulative risk computation and freeze the confidence-tie convention.

8. **Recalibration specification and optimism claim need correction.** `run_exp114.py:211–234,624–652` adds undocumented regularization, ignores optimizer success and compares recalibrated ranked probability score selection against raw correlation selection. **Fix:** Register both penalty coefficients and comparator definitions, enforce convergence checks, and describe the reported gap as held-out selection-performance difference. Five-fold cross-validation does not eliminate selection optimism across judges.

9. **Base-rate and multiplicity conventions need explicit registration.** `run_exp114.py:444–447,584–589,660–666` estimates the reference distribution from the entire validation half, including votes outside the nominal 100-vote budget. Secondary Holm adjustments are separate per mode and downstream metric. **Fix:** Specify the reference-data budget and exact hypothesis families. Use only `v_idx` for the reference distribution if 100 votes is a strict total budget.

10. **Verdict boundaries and guard coverage are incomplete.** `run_exp114.py:179–193` correctly implements the stated precedence, but an effect below one skill point can be confirmed when its upper confidence bound reaches one. **Fix:** Explicitly retain that interpretation or change the criterion before freezing. Add tests for equality at `1.0`, adjusted p-value `0.05`, zero effects, nonfinite statistics, actual Git-blob tampering and fold exclusion.

### Checks passed

- Manifest digest matches the audit. All **540/540** task IDs and prompt groups are distinct, with 30 batches of 18.
- No direct vote labels, model metadata or raw texts in the sample manifest. Remove the additional `release_row_id` field to satisfy the protocol’s exact allowlist.
- Primary splits are disjoint, test multiplicities are correctly applied to ranked probability score, and primary two-comparator Holm adjustment is correct.
- Five-fold recalibration excludes each scored fold from fitting. No direct held-out test-label leakage found.
- Four pytest guards passed. The fifth passed with an in-memory filesystem substitute because the workspace is read-only.

No forecasts elicited. No files modified. Git refresh and shared-state logging were blocked by the read-only environment.

**TLDR-end:** [Exp 114: pre-freeze review] **GO-AFTER-FIXES — six blockers. Do not freeze or elicit yet.**
tokens used
55,047
**Verdict: GO-AFTER-FIXES.** Resolve the blockers before eliciting any forecast.

### BLOCKER

1. **Freeze verification accepts uncommitted files.** `run_exp114.py:64–89` checks that the commit exists and local hashes match a mutable registration file. I reproduced acceptance of `HEAD` while every Exp 114 file was untracked. **Fix:** Compare each registered hash against both the committed Git blob and working file. Require a committed registration receipt on `main`, established before forecasting.

2. **Exploratory forecasts can contaminate confirmatory results.** `elicit_frontier_exp114.py:228–235,269–280` uses the same forecast directory in both modes and resumes existing predictions. **Fix:** Separate exploratory and confirmatory directories. Bind every forecast to the registration digest, judge configuration and batch identifier. Reject mismatched or unregistered records.

3. **Label integrity is unverified.** `prepare_exp114_data.py:115–119` and `run_exp114.py:269–290` allow mutable runtime labels to determine results. Text hashes cannot detect swapped votes. **Fix:** Freeze a digest of canonical ordered `(task_id, y, raw_winner)` records, verify the source snapshot revision and recompute the digest before analysis. Reject duplicates and invalid labels.

4. **Judge isolation does not guarantee label blindness.** `elicit_frontier_exp114.py:136–195,250–251` leaves the combined label/text cache accessible to local clients. Timeout exceptions can also print the complete prompt into logs. **Fix:** Create a separate text-only elicitation cache, enforce tool/file isolation for every provider, and log sanitized exception types without command arguments.

5. **Recalibration bootstrap contradicts the protocol.** `run_exp114.py:392–393,593–609` uses **200 × 10** instead of the registered **1,000 × 50**. The two recalibration modes also consume different random splits. **Fix:** Use the registered replicate and split counts, with shared precomputed sampling indices across both modes and comparators.

6. **Forecast validity gate counts invalid predictions.** `elicit_frontier_exp114.py:198–225` accepts JSON booleans as probabilities. `run_exp114.py:297–316` counts IDs without revalidating probabilities and silently overwrites duplicates. I reproduced acceptance of `[true,false,false]`. **Fix:** Share a strict simplex validator across parsing, resume and analysis. Reject booleans, duplicates, nonfinite values and malformed vectors before computing the 513/540 threshold.

### MINOR

7. **Weighted area under the risk–coverage curve differs from replicated bootstrap observations.** `run_exp114.py:254–266` evaluates risk only after each entire multiplicity block. A deterministic example produced `0.444444` versus `0.388889` with explicit replication. **Fix:** Expand integer multiplicities before cumulative risk computation and freeze the confidence-tie convention.

8. **Recalibration specification and optimism claim need correction.** `run_exp114.py:211–234,624–652` adds undocumented regularization, ignores optimizer success and compares recalibrated ranked probability score selection against raw correlation selection. **Fix:** Register both penalty coefficients and comparator definitions, enforce convergence checks, and describe the reported gap as held-out selection-performance difference. Five-fold cross-validation does not eliminate selection optimism across judges.

9. **Base-rate and multiplicity conventions need explicit registration.** `run_exp114.py:444–447,584–589,660–666` estimates the reference distribution from the entire validation half, including votes outside the nominal 100-vote budget. Secondary Holm adjustments are separate per mode and downstream metric. **Fix:** Specify the reference-data budget and exact hypothesis families. Use only `v_idx` for the reference distribution if 100 votes is a strict total budget.

10. **Verdict boundaries and guard coverage are incomplete.** `run_exp114.py:179–193` correctly implements the stated precedence, but an effect below one skill point can be confirmed when its upper confidence bound reaches one. **Fix:** Explicitly retain that interpretation or change the criterion before freezing. Add tests for equality at `1.0`, adjusted p-value `0.05`, zero effects, nonfinite statistics, actual Git-blob tampering and fold exclusion.

### Checks passed

- Manifest digest matches the audit. All **540/540** task IDs and prompt groups are distinct, with 30 batches of 18.
- No direct vote labels, model metadata or raw texts in the sample manifest. Remove the additional `release_row_id` field to satisfy the protocol’s exact allowlist.
- Primary splits are disjoint, test multiplicities are correctly applied to ranked probability score, and primary two-comparator Holm adjustment is correct.
- Five-fold recalibration excludes each scored fold from fitting. No direct held-out test-label leakage found.
- Four pytest guards passed. The fifth passed with an in-memory filesystem substitute because the workspace is read-only.

No forecasts elicited. No files modified. Git refresh and shared-state logging were blocked by the read-only environment.

**TLDR-end:** [Exp 114: pre-freeze review] **GO-AFTER-FIXES — six blockers. Do not freeze or elicit yet.**
