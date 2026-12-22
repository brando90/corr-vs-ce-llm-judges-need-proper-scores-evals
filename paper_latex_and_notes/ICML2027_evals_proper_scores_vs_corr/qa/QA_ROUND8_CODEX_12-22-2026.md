OpenAI Codex v0.179.0
--------
workdir: /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals
model: gpt-6.3-astra
provider: openai
approval: never
sandbox: read-only
reasoning effort: high
reasoning summaries: none
session id: 01a29f35-40f4-7450-b8df-b9df4d3bade0
--------
user
Conduct Round 8 independent adversarial QA on Exps 114, 114b, 115A/B, 101f, and the updated ICML 2027 paper. Check: (1) Exp 114 2-step pre-forecast freeze (git show 21a6420 vs REGISTRATION.json and working tree), frozen forecasts untouched by Exp 114b, and honest REFUTED reporting (+0.14/+0.12 sp, 70.25% dom., 4/4 > base; 114b +0.15/+0.04 sp, 5/5 > base); (2) Exp 115A Lean 4.36.0 OrdinalShape115.lean & lean_check_115_report.json (6/6 decls, 0 sorry, core axioms only) + numerical_check_115_report.json (-81.82% witness, 1/16 LB); (3) Exp 115B run_exp115_synthesis.py & exp115b_synthesis.json (mean-matched dispersion & 5-fold CV recalibration leak-freeness); (4) ICML 2027 main.tex/sections/verify_numbers.py (260/260, <=8p body, 0 overfull) and icml2027_anonymous_supplement.zip (98 files, 0 leaks). Return concise numbered findings (BLOCKER / MINOR) and a VERDICT: GO / GO-AFTER-FIXES / NO-GO.
warning: Combined user instructions use 38786 bytes, above the 32768-byte `project_doc_max_bytes` setting. The total includes global and thread instructions. The limit applies only to project files.
codex
**TLDR-start:** [corr-vs-ce: Round 8 independent QA] I’ll use the QA, proof-checking, and paper-build skills to compare the claims with the Git history, saved results, and submission files. I’ll distinguish checks I rerun from evidence I can only inspect.
exec
/bin/zsh -lc "pwd; git --no-optional-locks status -sb; git log -4 --oneline; git log --oneline '@{u}..'; ls ~/agents-config; cat ~/agents-config/INDEX_RULES.md" in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals
 succeeded in 3846ms:
/Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals
git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
git: error: couldn't create cache file '/tmp/xcrun_db-7G22jMEW' (errno=Operation not permitted)
git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
git: error: couldn't create cache file '/tmp/xcrun_db-lZfFsi4V' (errno=Operation not permitted)
## main...origin/main
 M paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/icml2027_anonymous_supplement.zip
 M paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/main.pdf
 M paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/main.tex
 M paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/scripts/build_anonymous_supplement.py
 M paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/scripts/verify_numbers.py
 M paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/01_intro.tex
 M paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/02_theory.tex
 M paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/04b_stress_tests.tex
 M paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/06_limits.tex
 M paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/A_appendix.tex
 M paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/B_overnight_appendix.tex
 M paper_latex_and_notes/mega_tech_report/mega_meta.tex
 M paper_latex_and_notes/mega_tech_report/mega_results.tex
 M paper_latex_and_notes/mega_tech_report/mega_tech_report.pdf
?? experiments/101_lodo_and_random_effects_meta_analysis_sixteen_sets_start_20Dec2026/results/meta_analysis_23sets_sensitivity.json
?? experiments/101_lodo_and_random_effects_meta_analysis_sixteen_sets_start_20Dec2026/scripts/run_exp101_23set_sensitivity.py
?? experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/RESULTS.md
?? experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/exp114b_frontier5_sensitivity/
?? experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/forecasts/
?? experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/results/
?? experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/scripts/run_exp114b_frontier5_sensitivity.py
?? experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/
?? paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/qa/QA_ROUND8_CODEX_12-22-2026.md
?? paper_latex_and_notes/mega_tech_report/results/114_115_arena_frontier_and_ordinal_shape_recal.tex
git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
git: error: couldn't create cache file '/tmp/xcrun_db-gVrUE6xH' (errno=Operation not permitted)
git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
git: error: couldn't create cache file '/tmp/xcrun_db-abrHtX5n' (errno=Operation not permitted)
bb86dc4 Exp 114 registration pointer (FREEZE_SHA=21a64203b375, 0 forecasts)
21a6420 Exp 114 pre-forecast freeze (Arena 140k 6-frontier pairwise preference, all pre-freeze QA fixes applied)
4110212 Exp 113A CONFIRMED on unseen FRANK CNN/DM (+4.42/+2.77 sp as-is, +3.78/+1.18 recal, 6/6 > base), Exp 113B HS2 audit, Exp 101e unseen_19 (+12.43/+8.57), Exp 109 QA hardening, ICML 2027 PDF/78-file 0-leak zip, and 2-family Mid QA (Round 7 GO)
96ed837 Round 7 QA fixes (personal-codex): restore clean-checkout 66-file 0-leak supplement, harden Exp 109 freeze/pilot provenance & fail-closed GPU ledger, refine 53+8 FRANK audit, archive QA report (17/17 pytest, 219/219)
git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
git: error: couldn't create cache file '/tmp/xcrun_db-OcwqiM3l' (errno=Operation not permitted)
git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
git: error: couldn't create cache file '/tmp/xcrun_db-D4tJBsiI' (errno=Operation not permitted)
AGENTS.md
CATALOG.md
CLAUDE.md
INDEX_RULES.md
LICENSE
README.md
archive
automation
bm-agents-config.code-workspace
claude-code-settings.json
config
docs
dotfiles
experiments
jobs-inbox
machine
personal
plugins
r1.sh
rules
scripts
skills
tests
tools
workflows
writing
# INDEX_RULES.md — Global Rules & Doc Routing

**Doc link:** <https://github.com/brando90/agents-config/blob/main/INDEX_RULES.md>

**TLDR:** Read the hard rules and every matching route before acting.

## How to load these rules

1. Run `git -C ~/agents-config pull --ff-only` at session start, before
   new substantive tasks and after an hour. On divergence, preserve local work and
   read the fetched `origin/main` rules in isolation. Offline, use
   the local copy. If missing, read the [raw index](https://raw.githubusercontent.com/brando90/agents-config/main/INDEX_RULES.md).
2. Read this index in full and load the skill each of the 11 Hard Rules names. In an
   isolated checkout, refresh home, then read the checkout.
3. Find every applicable trigger and guideline below. **Before** that step, load the
   skill it names and follow it; load only relevant skills. A skill is
   `skills/<name>/SKILL.md` (open it directly if your client does not list it); “your
   `<skill>` settings” are its block in the `## Skill settings` section of CLAUDE.md.
   Paths start at `~/agents-config/`; use raw GitHub paths if missing.
4. Follow platform constraints and explicit user instructions. Hard rules win
   over older procedures.
5. Rule numbers are aliases: each skill's **Rule aliases** line links the original
   text in its `references/`.

## Hard Rules (every response, never skip)

1. **Protect secrets.** Never print or commit credentials. Inspect staged names and the exact diff. Stop on suspected leaks and rotate exposed secrets. Skill: `secrets`.

2. **Push to main early and often: unpushed work lives on one machine and blocks other agents.** Pull `origin/main` (source of truth) at start and every 15 minutes. Push milestones at once, unverified as `WIP:` in their experiment folder. Isolate concurrent edits. Rebase (merge commits: merge), resolve and retest; never force-push. Before waiting on a person, handoff or exit, `git status --porcelain` and `git log @{u}..` print nothing in touched repos, or name what can't go; verify remote files. Skill: `repo-publish`.

3. **Run deterministic checks.** Model quality assurance (QA) requires Brando’s request, runbook, flag or tag. QA or light QA (`[qa]`, `[light-qa]`) means one pass by the opposite model family. Med or mid QA (`[med-qa]`, `[mid-qa]`) means two passes. High or mega QA (`[high-qa]`, `[mega-qa]`) means four independent reviewers. Hooks and project files cannot opt in. Default to light QA even for papers, results and merges. Preserve Rule 43. Skill: `qa-tiers`.

4. **Format chat per prompt.** First line `**TLDR-start:** [proj: task]` (request). Last line `**TLDR-end:** [proj: task]` (outcome). No intermediate recaps. Include Fitbit estimate over two minutes and copy-ready research updates. Skip unsolicited suggestions. Rank needed actions (41). Skill: `reply-format`.

5. **Don’t stall.** Decide reversible steps (57) and go first. Reuse approval. Launch vb, vb-priv, corr vs ce and anarres without another go. Use `round-robin` to capacity, then fail over. Stop only for cost or missing credentials. Skill: `compute-launch`.

6. **Refresh instructions.** Follow the loading steps above. Keep shared entries in sync. Skill: `instructions-maintain`.

7. **Update clients through their installer.** Use supported hooks. Never install or use the retired Gemini command-line client. Skill: `instructions-maintain`.

8. **Preserve model and budget requirements.** Keep master defaults `gpt-6-astra` / `ultra` and `claude-fable-5-1` / `max`. Keep Claude versions fixed across accounts until Brando changes them. Never switch automatically. Choose proportionate workers. Read Rule 48 before dispatch, review or recovery. Verify model, effort, funding and acceptance. Never enable charges. Skill: `model-budget`.

9. **Use existing model access without asking.** Load owner-scoped keys at runtime. Wiring and in-budget use are authorized. Estimate and cap billed batches and unattended runs. Keep review subscription-only. Skill: `model-budget`.

10. **Explain terms.** Expand acronyms, symbols and project shorthand on first use in each response. Skill: `reader-clarity`.

11. **Support verdicts.** Give measured values, denominators, uncertainty and threshold sources. Verify definitions and settings. Read the [statistics workflow](skills/verdict-evidence/references/statistics-reporting.md) before reporting. Use existing data only. Skill: `verdict-evidence`.

## Trigger Rules (mandatory when triggered)

Read every matching rule. SNAP means Stanford Network Analysis Project.
A pull request (PR) proposes a change. PDF means Portable Document Format.

| Rule | When | Skill and action |
|---|---|---|
| 6 | Editing agents-config | `instructions-maintain`: Mirror entries, verify routing, reread and publish owned changes. |
| 7 | Creating a PR | `repo-publish`: Include Summary, Test plan and evidence links. |
| 8 | Checks and requested reviews pass | `repo-publish`: Commit and push. Stop on failed review or critical findings. |
| 9 | Launching graphics processing unit (GPU) work | `compute-launch`: Estimate, launch, verify and clean up. |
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
| 48 | Dispatch, limits or “ac-scheduler” | `worker-recovery`: Check capacity, bound recovery and keep one writer. Use [subscription routing](skills/model-budget/references/subscription-plan-routing.md) for heavy jobs. |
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
| 95 | Saving, receiving or looking for files for Brando | `google-workspace`: Use Agent Sync (human-readable) on Drive. Put only the link in agent-sync. Search both before reporting it missing. |
| 96 | Websites | `web-access`: Try a connector first, then the agent browser. Close personal tabs you opened. |
| 97 | Explicit high or mega QA | `mega-qa`: Run four independent top-tier reviews. |
| 98 | Training, fine-tuning or tuning against an evaluation | `ml-training-recipe`: Load it first. |

## Guidelines (best practices)

- 14 `authorized-work`: Complete authorized requests without asking twice.
- 15 `instructions-maintain`: Read only the relevant references.
- 16 `instructions-maintain`: Write all agent instructions in [pcattori style](docs/instruction-audit/README.md#write-agent-instructions). Preserve client formats and verify loading.
- 17 `reader-clarity`: Anchor file paths in prose and commands.
- 18 `secrets`: Use `ls -la` for configuration and credential directories.
- 19 `model-budget`: Choose models by relevant capability and total cost.
- 20 `on-behalf-messages`: Use it for correspondence. Send once per recipient per request. Keep only the latest draft sendable.
- 21 `secrets`: Check `~/keys/` privately before asking for credentials.
- 22 `devices`: Let the Node version manager set the path.
- 23 `mail`: Use signed-in mail or the authorized fallback. Follow Rule 26 and Guideline 20.
- 24 `paper-build`: Rebuild paper PDFs under Rule 35.
- 25 `veribench-runs`: Apply VeriBench saturation thresholds and [set names](skills/veribench-runs/references/vb-sets.md).

## Authorized sign-in and verification codes

For an authorized account task, read [Rule 34](skills/web-access/references/web.md#trigger-rule-34): verify account, session and current codes; keep credentials transient. Sign-in does not authorize unrelated transactions or messages.

## Machine Configs

Host routes: [catalog](CATALOG.md#machine-configs): [Mac](machine/mac.md), [SNAP](machine/snap.md), [Sherlock](machine/sherlock-agent-access.md), [FarmShare](machine/farmshare.md), [other agent clients](machine/agent-clis.md). Do not load unrelated hosts.

## Workflows

[Machine learning skills by task](skills/README.md#machine-learning-skills) · [Write a skill or add one every client loads](skills/README.md#write-a-skill)

The [workflow catalog](CATALOG.md#workflows) indexes procedures; [instruction maintenance](docs/instruction-audit/README.md) records size budgets and client compatibility.

## Writing

The [writing catalog](CATALOG.md#writing) routes paper, blog and announcement work. Keep each project’s or event’s artifacts together, not split by file type.

## Stanford Digital Repository (SDR)

Load [sdr-scholar-mirror](skills/sdr-scholar-mirror/SKILL.md) for public SDR uploads, revisions and missing Google Scholar links.

## Automatic jobs

Unattended Claude/Codex jobs (cron, launchd, queues, loops, tmux): load `automatic-jobs` and list each in the [manifest](automation/manifest.md).

## Abbreviations

`ac` = agents-config; `cc` = Claude Code. [Launcher/profile aliases](skills/worker-dispatch/references/launcher-aliases.md#abbreviations) are labels, not proof of account access or independent budget.

## Collaborators / Contact roster

Before addressing/assigning a person, resolve identity through [contacts](personal/contacts.md) and the [roster route](skills/collaborators/references/contact-roster.md#collaborators--contact-roster).

## SNAP

Watcher reauth, Slurm-gated access and required symlinks: load `snap-access`.

exec
/bin/zsh -lc 'head -20 README.md; ls -a; ls -a paper_latex_and_notes/ICML* | head -80; which python3 lean lake pdftotext pdfinfo; ls -R experiments/11[45]_* | head -130; cd ~/agents-config/skills; for s in secrets repo-publish qa-tiers reply-format compute-launch instructions-maintain model-budget reader-clarity verdict-evidence shared-state authorized-work ml-research-practice ml-research-writing llm-judge-recipe scientific-terminology proof-lean-numeric paper-build worker-dispatch worker-recovery assistant doc-conventions; do cat "$s/SKILL.md" | grep -vE '"'"'^($|#|'"\\*\\*Rule aliases)' | head -c 650; echo; done; head -25 verdict-evidence/references/statistics-reporting.md; cd ~/agent-sync && { head -8 PRIORITIES.md; head -10 coding/STATE.md; tail -20 coding/log.md | cut -c1-110; }" in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals
 succeeded in 162ms:
# corr-vs-ce-llm-judges-need-proper-scores-evals

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/README.md>

## MAIN GOAL OF THIS PROJECT (Brando, 12-16-2026; read this before running anything)

**Goal.** Build an argument, a theory and evidence for why LLM judges should be chosen and validated at evaluation time with a proper score (cross-entropy / log score, Brier, ranked probability score (RPS) for ordinal ratings, CRPS for continuous ones, or whichever proper score fits the rating type; RPS is only the ordinal one), not with a correlation metric.
**Core hypothesis (validity), to be tested, not assumed.** Variation in human ratings is signal, and proper scores are sensitive to it where correlation, agreement and accuracy can be blind to it (formally: forecasts with the same mean tie on correlation but not on a strictly proper score), so a proper score may be the better measuring instrument for whether a judge matches the true rating distribution (a measurement-validity argument). Do not claim "only proper scores can see it" beyond what the theory and data show; overclaiming is a rejection risk. Nuance to test: which metric is the better instrument may depend on how many human ratings per item we have (sample complexity).
**Not the goal.** Training judges with cross-entropy instead of correlation is not the main goal; evaluation is. This is a position paper, one direction being de-risked; the argument may change if the evidence says so (that is research). Every experiment must serve the argument, the theory or the evidence for it.
**Contribution versus prior work.** Elangovan et al. (ICLR 2025, "Beyond Correlation", arXiv 2410.03775), Li et al. 2025, Guerdan et al. 2025, Baan et al. 2022, Plank 2022 and Uma et al. 2020 already argue that human disagreement matters; what we add is the proper-score argument and proof for choosing among judges, with real-data evidence (details: [paper related work](paper_latex_and_notes/TMLR_evals_proper_scores_vs_corr_14Dec2026/sections/05_related.tex)). Which "Barbara" paper Sanmi raised is unknown (not found in this repo; Plank 2022 is Barbara Plank's and is cited, but that match is unconfirmed).

**Detailed goal (earlier text).** The target of a human evaluation is a distribution of ratings, \(p^*(r \mid x, \mathcal{P}, \rho)\): the distribution of a rating \(r\) of the item \(x\) drawn from a stated rater pool \(\mathcal{P}\) under a stated rubric \(\rho\). That the target is a distribution is the point of the human label variation literature (Pavlick and Kwiatkowski, 2019; Plank, 2022) and is not our claim. Our goal is the ruler: show, on real multi-annotator ratings, that the field's validation rulers (correlation for scored judges and majority-label agreement, accuracy or kappa for pairwise judges) cannot, in general, certify an AI judge as a forecaster of that distribution, while a strictly proper score matched to the label encoding (cross-entropy or Brier for binary and categorical labels, ranked probability score (RPS) for ordinal labels, continuous ranked probability score (CRPS) for continuous ratings), computed on held-out individual ratings and paired with a base-rate skill score and human-agreement strata, can.

**Established.** Identification (Lean 4 and numerics): forecasts with the same conditional mean tie on Pearson, Spearman, Kendall and MSE whatever the human distribution is, while every strictly proper score ranks the true distribution strictly ahead of every other forecast, including any that shares its mean (strict propriety is Lean-checked per item for Brier and RPS and cited for the log score; averaging over items is argued by hand); agreement of a hard verdict with an individual human rating depends on the forecast only through its mode, so it ties forecasts with the same mode, not the same mean ([core-Lean check](docs/notes/point1_support_27Nov2026/Point1Checks.lean): the mode lemma in general, the same-mean counterexample as a closed instance). Training: for linear heads on seven public multi-annotator sets, the cross-entropy-trained head has lower held-out normalized RPS (range 0 to 1; lower is better) than the Pearson-trained head by up to 0.1282, but the largest five-seed mean gap that remains is 0.0024 (single seeds up to 0.0031) once each head has its own validation-fitted calibration map (Experiment 41, preregistered ridge penalty 0.01; [table](experiments/41_output_space_k_sweep_g_d_study_sufficiency_and_label_dollars_start_27Nov2026/results/k_sweep_summary_table.md)). That closure is in-domain: with 25 single held-out ratings the calibrated Pearson-trained head is still worse than the raw cross-entropy-trained head by 0.0097 to 0.0225 normalized RPS on all 16 views (Experiment 47), and a map fitted on another dataset or rubric reopens the gap in 53 of 82 (judge, source, target) cases (five frozen frontier judges and one G-Eval judge; 33 of the 53 move a map between NLI and DICES, which differ in label set; Experiment 48); the moved map is significantly worse than no calibration in 33 of the 82 (21 of them NLI to or from DICES) and significantly worse than an in-domain map in 78. The 0.1282 is on SummEval crowd, a view on which no head beats the constant forecast, so it is a raw-head gap, not evidence of a judge that works. As skill over the base rate ([Experiment 53](experiments/53_exp41_heads_as_skill_scores_with_item_bootstrap_cis_start_27Nov2026/README.md)), the Pearson-trained head's raw skill is below zero on 15 of 16 views and the calibrated skill difference (CE-trained minus Pearson-trained) is -0.0003 to +0.0098; scored by a proper rule this comparison favors the CE fit by construction, so it supports selecting by correlation and then recalibrating on held-out labels. Practice: in a 49-paper literature check ([Experiment 43](experiments/43_llm_judge_validation_practice_survey_start_27Nov2026/README.md), a purposive sample, not a systematic review), 29 of 30 scored-judge and benchmark papers report correlation, all 13 pairwise-judge papers report agreement, accuracy or kappa, and 43 of 49 have no item-level proper score or divergence (44 of 49 have no item-level strictly proper score once Elangovan et al.'s binned Jensen-Shannon divergence is recoded; only one paper uses an order-aware score; [Experiment 54](experiments/54_exp43_audit_strictly_proper_item_level_recode_start_27Nov2026/README.md)); only 1 of 49 reports IRT or G-theory reliability, so the psychometric turn is an emerging thread. The merged framing Doc is linked from that README. Strata, binned divergence, power and the rater pool (Experiments [44](experiments/44_pool_as_construct_consensus_sharpness_binned_jsd_power_start_27Nov2026/README.md) and [50](experiments/50_stratification_by_human_agreement_proper_gap_vs_corr_start_27Nov2026/README.md); saved forecasts, \$0): the skill of five frozen frontier judges over the base rate falls from 0.27 to 0.91 in Brier score on the three ChaosNLI sets and from 0.16 to 0.30 in normalized RPS on the two DICES sets in the highest-agreement fifth of items to minus 0.28 to 0.11 and minus 0.38 to 0.04 in the lowest, while their Pearson correlation on the contested NLI items stays at 0.38 to 0.86; binned Jensen-Shannon divergence is unchanged (to 2.4e-16) when forecasts are reassigned inside a bin, while the proper-score risk worsens in all 25 judge-by-set cells (by 0.0571 to 0.1075 in Brier score on the three ChaosNLI sets and 0.0086 to 0.0202 in normalized RPS on the two DICES sets); with 400 items and one rating each, the smallest detectable paired difference at 80% power is 0.034 to 0.065 in Brier score on ChaosNLI and 0.014 to 0.025 in normalized RPS on DICES. The rater pool is part of the construct, but demographic sub-pools of DICES (11 to 139 raters) did not detectably change the item-level rating distributions, the scores or the ranking of the frozen judges (pre-registered hypotheses H-P1 and H-P2 not supported; Kendall tau-b between the two pools' judge orders 0.8 or 1.0; a statement about power, not evidence that the pool never matters). Real frontier judges (Experiment 46, interim; frozen forecasts, \$0): on DICES-350, four of five judges are significantly worse than the base rate before calibration (skill in normalized ranked probability score, -0.177 to -0.096) at 80 to 82 percent top-1 agreement with the human majority. The pre-registered primary test, Pearson correlation against the proper score on the frontier panel, finds no significant rank reversal, and neither do top-1 agreement or kappa. Spearman correlation and the Brier score reverse for one judge pair on two sets (GPT-6 Astra above GLM 5.3 on Spearman by 0.021 on SNLI and 0.034 on MNLI, but lower in Brier skill by 0.039 and 0.098; Holm-adjusted p at most 0.042), and no reversal remains after per-judge calibration on held-out ratings. A sensitivity run at B = 20,000 bootstrap draws (a labelled deviation from the frozen B = 4,000) keeps those two frontier reversals (Holm-adjusted p 0.0099 and 0.028) and adds two pairs among small local judges, one of them also on Pearson; both pairs involve a 0.5-billion-parameter model whose verbalized answers are invalid on 52 to 60 percent of items, so they partly contrast confidently wrong with uninformative forecasts. The local-judge panel is partial and the API panel has not run.

**Calibration error, levels and selection (Experiments 57 to 63, 11-28-2026; frozen forecasts and empirical rating laws, \$0).** For any strictly proper score, a forecast's expected score is the uncertainty term, minus resolution, plus calibration error (a classical decomposition: Murphy, 1973; Bröcker, 2009; Lean-checked for scalar squared error and multiclass Brier in [`Murphy.lean`](docs/notes/point2_support_27Nov2026/lean/Point2/Murphy.lean), numerically checked only for cross-entropy and RPS), so raw skill over the base rate is resolution minus calibration error, each in units of the base-rate risk. [Experiment 57](experiments/57_calibration_error_vs_resolution_split_frontier_judges_start_28Nov2026/README.md) estimates the two terms for the five frozen frontier judges with a fitted calibration map, so the estimates are finite-sample and tied to the map family, and raw skill equals calibrated skill minus the estimated calibration gain by construction (largest residual 3e-17, a floating-point check of the code, not evidence about any judge). In that table eight cells (all on DICES) have raw skill below zero while all 25 calibrated skills are above zero, and the pre-registered claim that Pearson correlation tracks calibrated skill better than raw skill held in only 1 of 5 sets, so it is falsified. On the level of a pass rate ([Experiment 58](experiments/58_pass_rate_decisions_raw_vs_hard_vs_calibrated_frontier_judges_start_28Nov2026/README.md)), the raw soft rate misses the human rate by more than 5 points, with the whole interval above 5, in 13 of 25 cells (DICES-350: human unsafe rate 32.7 percent, the judges' raw rates 8.6 to 24.0 percent); calibrated rates are within 0.1 points of the human rate, which is mechanical because the map is fitted to the same labels' base rate. Part of the hard-verdict gap is an estimand gap: a hard-label judge that matched the human majority on every item would itself be 9.8 points below the human rate on DICES-350 (9.5 on DICES-990), because the majority label is unsafe on only 22.9 and 18.8 percent of items against rater shares of 32.7 and 28.2 percent ([Experiment 61](experiments/61_post_hoc_convention_and_comparator_checks_for_exps_58_59_60_start_28Nov2026/README.md), post hoc). Choosing among the five judges by Pearson correlation and then recalibrating had lower mean regret than choosing by a cross-validated proper score in all 20 budget-by-set cells, 17 with the interval below zero (percentile intervals over 200 random pool-and-test splits; [Experiment 59](experiments/59_select_by_correlation_then_calibrate_vs_select_by_proper_score_start_28Nov2026/README.md)): a pre-registered result against our preregistered hypotheses. Against a uniformly random pick (Experiment 61, post hoc) the cross-validated proper-score path has higher mean regret in 11 of 20 cells (9 significant, all at 100 or fewer labeled ratings), the correlation path in 1 (not significant). [Experiment 60](experiments/60_sampled_vs_conditional_mean_oracle_real_rating_sets_start_28Nov2026/README.md) is an oracle check on empirical rating laws with no language model: a judge that samples from the rating law has Pearson r equal to the explained-variance share rho_hat (0.651, 0.192, 0.181 on alphaNLI, DICES-350, DICES-990), the mean judge has 0.802, 0.424, 0.401, and three hypotheses were preregistered, of which H1 and H2 are checks of the algebra and the code on real rating laws and H3 is the ordering that strict propriety already implies, so none is independent evidence about a real judge. The skill of a collapsed forecast depends on how it is formed (Experiment 61): on DICES-350 it is -0.475 for the rounded mean, -0.245 for the modal label and -0.152 for a mean-preserving two-point forecast, against +0.167 for the truthful forecast, and on both DICES sets the truthful forecast beats every collapsed forecast by 0.32 to 0.64 in skill (every interval excludes zero); on alphaNLI, with two labels, the two-point forecast is the truthful forecast. Two later checks: [Experiment 62](experiments/62_exp59_snli_inner_folds_grouped_by_image_sensitivity_start_28Nov2026/README.md) (post hoc) rebuilds Experiment 59's SNLI inner folds by image, which raises path B's mean regret at 25 labels by 1.26 points of skill (interval over splits -0.02 to +2.51) and by at most 0.06 points at the other budgets, with the sign of path A minus path B unchanged; [Experiment 63](experiments/63_claim_checks_after_second_mega_qa_start_28Nov2026/README.md) reruns the numerical and Lean checks that the second mega QA asked for (eleven exact checks pass; eight Lean theorems). [Experiment 64](experiments/64_systematic_2025_2026_judge_and_agent_audit_mechanisms_and_lean_proofs_start_28Nov2026/README.md) (11-28-2026, preregistered, \$0) adds a systematic 2025–2026 census across LLM-as-a-Judge (`37/40 = 92.5%` without item-level strictly proper scores) and agentic/agent-evaluation judges (`20/20 = 100.0%` without strict proper scores; `57/60 = 95.0%` combined, `59/60` unseen in Exp 43), nine core Lean 4.36.0 theorems (`AgreementKappaAudit.lean`: $2\times 2$ polynomial covariance-determinant and equal-marginal $\kappa$ numerator/denominator identities, threshold-side invariance, per-item $A_{\mathrm{HM}} \ge A_{\mathrm{HH}}$ with strictness on $0 < p < D, 2p \neq D$, exact $5\times$ super-human $\kappa$ witness with hard skill `-3/5`, and $r_{\mathrm{sys}}=1$ system-ranking witness with negative item skill, paired with `9/9` exact-fraction checks), and `25`-pair empirical validation (`21/25` Holm-sig super-human agreement, `12/25` super-human $\kappa$, `0/25` pre-registered super-human $\kappa$ + negative raw soft skill, `7/25` DICES super-human agreement + negative raw soft skill, and `4/25` post-hoc super-human $\kappa$ + negative hard skill).

**Open.** (1) Whether correlation- or agreement-based rankings of real judges disagree with proper-score rankings beyond the one frontier pair found so far, and in the local-judge and API panels, which are incomplete (Experiment 46, interim). (2) Whether a pool defined by other attributes, or a judge asked to forecast a sub-pool, changes verdicts at higher power than the DICES sub-pools allowed (Experiment 44 found no detectable pool effect). (3) Whether the training gap survives calibration at LLM scale (the sister repository's Experiment 28 is mixed; [review](experiments/41_output_space_k_sweep_g_d_study_sufficiency_and_label_dollars_start_27Nov2026/qa_of_sister_experiment_28_efdc8c3_11-27-2026/README.md)). (4) That, against an individual human rating, the accuracy of a hard verdict is maximized by a population mode, and that against an empirical panel majority it targets the mode of the panel verdict (which depends on aggregation and tie handling), is argued by hand beyond the closed instances: the lemma that agreement depends on a forecast through its mode is checked in core Lean, and a panel-majority counterexample (two votes, P(1) = 3/5, ties to 0) is checked in Lean in [Experiment 63](experiments/63_claim_checks_after_second_mega_qa_start_28Nov2026/README.md).

**Not claimed.** That the target being a distribution is new (it is Pavlick and Kwiatkowski, 2019, and Plank, 2022), that correlation is always misleading, that a peaked judge is overconfident on consensus items (it is correct there), that the pre-registered Pearson, top-1 or kappa rankings of real judges reverse proper-score rankings (Experiment 46 found no significant case at its frozen B = 4,000; its two Spearman reversals are one judge pair on two sets, and a B = 20,000 sensitivity run adds one Pearson reversal among small local judges; interim), that psychometric methods are unnecessary, that cross-entropy wins at every sample size, that selecting a judge by a cross-validated proper score beats selecting by correlation and then recalibrating (Experiment 59 found the reverse at every label budget on its grid), that synthetic results speak for human raters, or that this is the first work to apply proper scores to LLM judges. Closest prior work: Lyu, Do and Pergola ([arXiv:2610.37868](https://arxiv.org/abs/2610.37868)), Li et al., "Judging with Confidence" ([arXiv:2510.00263](https://arxiv.org/abs/2510.00263), Findings of EMNLP 2026), and the 2025 distributional-judge papers (Elangovan et al., ICLR 2025; Guerdan et al., NeurIPS 2025; Chen et al., NeurIPS 2025).
.
..
.cursor
.git
.gitattributes
.gitignore
.pytest_cache
.slide-sync.json
AGENTS.md
CLAUDE.md
DEFENSE_ONE_SLIDE_EVAL_NOTE.md
LICENSE
README.md
STATUS_11-20-2026.md
STATUS_11-23-2026.md
docs
experiments
paper_latex_and_notes
slides
src
paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr:
.
..
.gitignore
GDOC_COMPANION_UPDATE_12-21-2026.md
STATUS.md
algorithm.sty
algorithmic.sty
fancyhdr.sty
figures
generated
icml2027.bst
icml2027.sty
icml2027_anonymous_supplement.zip
main.aux
main.bbl
main.blg
main.fdb_latexmk
main.fls
main.log
main.out
main.pdf
main.tex
qa
refs.bib
scripts
sections
tests

paper_latex_and_notes/ICML_format_tech_memo_11-25-2026:
.
..
.gitignore
DEPOSIT_11-25-2026.md
HANDOFF_STANFORD_LIBRARY_11-25-2026.md
Makefile
QA_AND_DERIVATION_REVIEW_11-30-2026.md
QA_CORRECTIONS_11-26-2026.md
README.md
algorithm.sty
algorithmic.sty
artifact_source
assets_log.txt
check_numbers.py
checks
deposit
fancyhdr.sty
figures
icml2026.bst
icml2026.sty
make_memo_assets.py
memo_11-25-2026.aux
memo_11-25-2026.bbl
memo_11-25-2026.blg
memo_11-25-2026.fdb_latexmk
memo_11-25-2026.fls
memo_11-25-2026.log
memo_11-25-2026.out
memo_11-25-2026.pdf
memo_11-25-2026.tex
memo_refs.bib
sections
tables
/usr/local/bin/python3
/Users/brandomiranda/.elan/bin/lean
/Users/brandomiranda/.elan/bin/lake
/usr/local/bin/pdftotext
/usr/local/bin/pdfinfo
experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026:
PROTOCOL.md
REGISTRATION.json
REGISTRATION.md
RESULTS.md
REVIEW_REGISTRATION.md
exp114b_frontier5_sensitivity
forecasts
manifest
results
scripts
tests

experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/exp114b_frontier5_sensitivity:
anthropic__claude-opus-5-5_complete.jsonl
exp114b_results.json

experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/forecasts:
anthropic__claude-opus-5-5.jsonl
anthropic__claude-sonnet-5-5.jsonl
google__gemini-4-carbon-low.jsonl
google__gemini-4-neon-low.jsonl
openai__gpt-6.2-astra.jsonl
openai__gpt-6.3-astra.jsonl

experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/manifest:
exp114_sample_manifest.json
sample_audit.json

experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/results:
exp114_judge_table.csv
exp114_results.json

experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/scripts:
__pycache__
elicit_frontier_exp114.py
prepare_exp114_data.py
run_exp114.py
run_exp114b_frontier5_sensitivity.py

experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/scripts/__pycache__:
elicit_frontier_exp114.cpython-311.pyc
run_exp114.cpython-311.pyc

experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/tests:
__pycache__
test_exp114_guards.py

experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/tests/__pycache__:
test_exp114_guards.cpython-311-pytest-9.0.3.pyc

experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026:
PROTOCOL.md
RESULTS.md
lean
results
scripts
tests

experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/lean:
OrdinalShape115.lean
lakefile.toml
lean-toolchain

experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/results:
exp115b_synthesis.json
lean_check_115_report.json
numerical_check_115_report.json

experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/scripts:
__pycache__
lean_check_115.py
numerical_check_115.py
run_exp115_synthesis.py

experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/scripts/__pycache__:
run_exp115_synthesis.cpython-311.pyc

experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/tests:
__pycache__
test_exp115_guards.py

experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/tests/__pycache__:
test_exp115_guards.cpython-311-pytest-9.0.3.pyc
---
name: secrets
description: Use when a task touches credentials, tokens or keys, before committing or pushing a diff, or before asking Brando for a key or password.
---
1. **Before every commit or automated push,** inspect the exact staged diff and filenames for API keys, tokens, passwords, `.env*` (including `.env.local` and `.env.prod`), `*.pem`, `*.key`, `id_rsa*`, `credentials*`, anything under the key directory in your `secrets` settings, and assignments matching `(api[_-]?key|token|password|secret|auth|bearer)\s*[:=]\s*["']?[A-Za-z0-9_\-/+]{16,}`.
2. **On a match,** abort and name the file and line without printing the value. Treat a
---
name: repo-publish
description: Use when editing a repository, committing, pushing to main, preparing a handoff, checking for unpushed work before a wait or exit, merging or opening a pull request.
---
**Push to main early and often: unpushed work lives on one machine and blocks every
other agent.** Use `origin/main` as the source of truth for every project on every host.
Substitute the owner's default branch if it differs.
1. **At task start and every 15 minutes while working**, fetch and integrate upstream
   changes in each active project, even with nothing to push. Repeat before dispatch,
   a long wait, handoff or exit. Push each ver
---
name: qa-tiers
description: Use when Brando asks for QA at any tier, including super-careful, final or pre-submission review, or when a change touches benchmark reference answers.
---
**Default to light QA when asked for QA.** This includes papers, results, shared rules and merges. Increase the tier only on explicit request. If Brando narrows the tier, reuse a matching review of the current work and cancel unneeded review reminders. Keep the separate benchmark reference check below.
**Before any model review,** find the tier in Brando's request, runbook, commit tag or opt-in flag, and match the full phrase before bare `QA`. A model or eff
---
name: reply-format
description: Use when starting, updating or finishing an answer to a user prompt.
---
1. **Start before the first tool call.** Make `**TLDR-start:** [proj: task]` the first line
   Brando sees. Restate his request in 1–2 short sentences. Include the requested output,
   format and key constraints. Use more space only when essential.
   **No intermediate recaps.** Tool calls, progress updates and retries stay inside this
   pair. If you already opened in a progress message, go straight to the answer in the
   final message ([Rule 27](references/reply-format.md#trigger-rule-27)).
2. **For work over two minutes,** put th
---
name: compute-launch
description: Use when launching GPU or other compute work, compute is blocked or queued, or allocated hardware needs cleanup.
---
**Launch without waiting (Brando, 12-16-2026).** vb, vb-priv, corr vs ce and anarres experiments need no go from Brando: his waiver is the go. Launch on the account [`round-robin`](../round-robin/SKILL.md) picks and on free or already-allocated hardware, run to the real limit, then fail over to the next account or host. Stop only for cost (a paid key, overage, top-ups or paid cloud) or a missing credential (no login or allocation for that host), and report that one blocker. vb-priv stays on
---
name: instructions-maintain
description: Use when editing agents-config or a project's agent instructions, refreshing the shared rules, or changing a client's hooks or installer.
---
1. **Before each new non-trivial request,** run `git -C ~/agents-config pull --ff-only`, then reread `~/agents-config/INDEX_RULES.md` and any changed machine or workflow files relevant to your environment. In a long session, check `date` and refresh again once an hour has passed since the last pull.
2. **Before writing or revising any agent instruction** (shared or project entries, Cursor rules, skills, and instructions that templates or hooks generate), read
---
name: model-budget
description: Use when choosing a model, effort or agent harness for a job, loading or wiring a provider key, or launching a billed batch or unattended run.
---
- Use only `claude-opus-5-5`, `claude-sonnet-5-5`, `claude-fable-5-2` or `claude-fable-5-1` for Claude sessions, workers, checks and fallbacks. Keep these versions and each account’s saved default fixed until Brando changes them. Never follow a release, enable automatic switching or add a fallback chain. If a model is unavailable, stop that run. Only Brando can authorize a change.
- Never refuse a permitted task solely because it involves machine learning resea
---
name: reader-clarity
description: Use when writing anything a reader outside the project will see, using acronyms or lab shorthand, or checking a name or spelling.
---
1. **On first use of a term in every response,** expand acronyms (casual
   abbreviations too) and gloss metric symbols, factor names, file or label
   identifiers and project-specific terms. Give opaque labels and borrowed
   metaphors descriptive names, as in
   `IC_pp (fraction of the agent's stated theorems it actually proved)` or
   "the fresh re-run". Re-expand in each new reply, including ordinary chat and
   replies to people other than Brando.
2. **When a code appe
---
name: verdict-evidence
description: Use when reporting a verdict, comparison or result with numbers, or judging another agent's progress.
---
1. **Before writing any setting, judge, definition, version, count or score,**
   read it from the project's records: repo, experiment READMEs and protocols,
   run configs and launch scripts, receipts, logs, saved runs, the paper,
   `git log`, `git grep`, open pull requests and, if it holds the only record,
   the run host. Check model ID, effort, thinking mode, checkpoint,
   quantization, serving engine and version, sampling and harness configuration
   where relevant. Write `unknown` (or a rang
---
name: shared-state
description: Use when starting a session or task, reading or updating agent-sync, closing a request, recovering missing records or handing work to another agent.
---
1. **Read your side of the state repo** in your `shared-state` settings: `PRIORITIES.md`, your side's `STATE.md` and the last 20 lines of its `log.md`. Coding CLI and desktop agents use `coding/`, assistants use `assistants/`, and web or mobile bots read the one-page `chats/BRIEF.md`. Open only request files addressed to you.
2. **Read the inbox** for this repo and for the public inbox in your settings, since your last session start. Act on comments for you
---
name: authorized-work
description: Use when a request is authorized and you feel pulled to stop at a smoke check, ask for confirmation again, or add a limit nobody asked for.
---
1. **Before reporting any authorized task,** run the smoke check, the full end-to-end work and the deterministic verification, then commit and `git push` ([Rule 8](../repo-publish/references/publish-to-main.md#trigger-rule-8)). Stop after the smoke check only on an explicit request such as "smoke only" or "stop after smoke". Run model review only when the owner requested it ([Hard Rule 3](../qa-tiers/references/qa-tiers.md#hard-rule-3)). When checking mid-task, s
---
name: ml-research-practice
description: Use when designing a machine learning experiment, checking an evaluation pipeline, or investigating a surprising benchmark result.
---
What score should a solver get if it follows the instructions exactly?
Answer that question before running the experiment. Compare the prompt
the solver actually receives with the scorer's inputs.
Use the [measurement template and controls](references/guide.md).
Write down the unit, denominator, expected range and failure conditions
for each metric. Follow one item from raw input through the response,
parser and aggregation. Calculate its score by hand.
Try a known g
---
name: ml-research-writing
description: Use when drafting or editing a machine learning paper, checking whether its claims follow from the evidence, or preparing results for the manuscript.
---
State what a reader should believe after seeing the evidence. Identify the
comparison that could change their mind. Use the [research writing guide](references/guide.md)
for Scientific Rigor, Sentence-Level Prose Discipline and the LaTeX source rules.
If the contribution is unclear, compare the [paper archetypes](references/paper-archetypes.md).
A new benchmark needs evidence that it measures what it claims to measure.
A comparison needs a common pr
---
name: llm-judge-recipe
description: Use when building or selecting an LLM judge, collecting ratings for an automated grader, validating a reward model, or assessing a claim of human agreement.
---
Decide whose judgment the model should reproduce. Read the rubric beside
the rated items and score a few yourself. Inspect disagreements, repeated
items and changes to the material the raters saw.
Follow the [judge validation recipe](references/guide.md).
Compare the exact inputs for humans and the model. Trace a rating through
the prompt, response parser, scale conversion and aggregation. Reproduce
known labels and run the prescribed controls b
---
name: scientific-terminology
description: Use when naming or renaming a research concept, or checking terms for consistency in papers, reports, research updates, posters, slides or reviews.
---
Read the paper’s term table first. Ask what each term denotes and how
the authors measure it. If two labels suggest different quantities,
check the definitions before merging them.
Define a new term on first use. Give the type or units when relevant.
Repeat the chosen term in the prose, figures and tables. Switching from
“score” to “degree” can make a reader look for a second metric.
Check a term's standard definition before using it. In 
---
name: proof-lean-numeric
description: Use when a claim, lemma, bound or identity needs proof evidence, when an agent or paper says something is "proved", or when the user says 'prove it', 'Lean check' or 'numerical check'.
---
Adapted from the evidence rule in Pedro Cattori's
[`pr-proof`](https://github.com/pcattori/skills/blob/main/skills/pr-proof/SKILL.md):
proof is evidence you observed yourself in this session. Here the evidence is a
Lean build or a numerical run, never a reading of the argument.
Before any work, write one label next to the claim and keep it through the
report. Report the outcome (passed, failed, inconclusive) separat
---
name: paper-build
description: Use when editing paper source or its appendix, rebuilding PDFs, or preparing venue and preprint versions.
---
**After each semantic edit** to `.tex` or `.bib` (paragraphs, figures, tables, macros, citations, section placement), rebuild and commit the refreshed PDF in the same commit as the source. Cosmetic changes need no per-edit build. Track each active venue's PDF at its paper-directory root (`paper_latex_and_notes/<VENUE_DIR>/00_main_<venue>.pdf`) so it reads on GitHub next to the sources.
1. **Probe the toolchain** with `command -v tectonic || command -v latexmk`. Prefer `tectonic`; fall back to `latexm
---
name: worker-dispatch
description: Use when dispatching or launching a background session or agent, resuming or supervising one, or waiting for a worker to finish.
---
1. **Before you spawn background work,** list old processes: `ps aux | grep -E "(tail -f|run_worker|until.*sleep.*done)" | grep -v grep`. Stop one only if it is over 24 hours old and every applicable check shows it idle: `ps -p $PID -o cputime=` twice, 10 seconds apart, does not rise; `pgrep -P $PID` finds no children and its worker database no claimed jobs; a `tail -f` log is unchanged for an hour; an `until` loop's wait condition is already met. Name new processes descrip
---
name: worker-recovery
description: Use when a usage, context or capacity limit stops work, a tool fails mid-task, or dispatch needs a capacity check or checkpoint.
---
1. **When you start a campaign, sweep, multi-phase experiment or dispatched worker, and before you end
   a session that changed an experiment folder,** write or update `CKPT_<task>.md` there
   ([format](references/limits-and-recovery.md#trigger-rule-44)): set `Created:` once, take
   `Last updated:` from a fresh `date "+%m-%d-%Y %H:%M %Z"` on every edit, then keep in order Goal;
   What ran; Results (denominators and uncertainty, or `none yet`); Stuck / blocked (or `nothi
---
name: assistant
description: Use when reporting results to Brando, handing off a task, drafting a message in his name, or changing his repositories.
---
Lead the answer body with what happened. Say what you checked, what remains uncertain
and which decision depends on it.
Name the model, effort and tools that produced the result. Distinguish
reading a proof from compiling it in Lean. For VeriBench, say whether
each score used differential testing. A queued job establishes only that
the scheduler accepted it.
Use the [research checklist](references/research-results.md) for metrics,
reproducibility and delivery. Use numbered experiment fold
---
name: doc-conventions
description: Use when writing a note, document, deck or log, giving a date, or naming an experiment or paper in prose.
---
1. **When you start or substantially rewrite a document** (`.md`, `.txt` or
   `.rst`, local, staged or committed), put a descriptive `# Title` on the first
   non-blank line and a 1-2 sentence `**TLDR:**` after the link when there is
   one (one line below about 20 lines). An artifact's own format wins, such as
   the `cc.md` prompt summary. A chat response containing a document also
   follows [Hard Rule 4](../reply-format/references/reply-format.md#hard-rule-4).
2. **When you create or edit re
# Workflow: Statistics reporting (agreement, uncertainty, variability)

**Doc link:** <https://github.com/brando90/agents-config/blob/main/skills/verdict-evidence/references/statistics-reporting.md>

**TLDR:** This file lists what to report beside results, and why, in two tiers. The first is Hard Rule 11's minimum, which is cheap and applies to every project: training, reinforcement learning (RL), benchmarks and judges. The second is a fuller checklist for validating an LLM judge or proxy against human labels. Everything is computed from data the experiment already has; costly items count only when the experiment's budget already provides them.

## Global minimum (Hard Rule 11, every project)

| What | Why |
|---|---|
| Measured numbers beside every verdict, with counts, the split and uncertainty when available | "Passed" alone hides how good the result is |
| For correlations: Pearson, Spearman and Kendall, individually | Each captures something different: linear tracking, ranking, pairwise order |
| One absolute-agreement statistic (ICC(A,1), or mean absolute error with mean bias) **only when a score's value is interpreted**: a level, a threshold, "saturated", a mapped scale | Correlations are blind to a constant offset or rescaling (see the worked example below) |
| Repeated scoring: standard deviations and repetition counts, separating raw-repeat variability from repeatability of aggregated scores | Shows how noisy the scorer is, and what was averaged |
| **Computed from data the experiment already has.** The rule never requires extra runs, seeds, model calls or human labels; otherwise write "single run" or "unavailable" | Keeps the rule free for training, RL and API-funded work |
| Prefer cheap, honest reuse of that data for uncertainty and variance: a bootstrap or permutation test over the independent unit (tasks or seeds, not correlated items within them), or statistics over repeats already made; name the method | Uncertainty at no extra cost; resampling the independent unit prevents falsely narrow intervals |
| Thresholds shown with their source (user, protocol or agent-suggested); missing statistics marked "unavailable" | Honest provenance; nothing invented |

## Judge-human agreement checklist

Use this when validating an LLM judge, proxy metric or other scorer against human labels or ground truth. **Free** rows are post-processing on scores already collected (seconds of CPU, no model calls): compute them. **Costly** rows need extra scorer calls or raters: include them only when the protocol and budget already provide them, otherwise write "not measured". Never add calls, repeats or raters just to fill the table; propose them as a budgeted protocol change.

| Question | Report | Cost | Why |
|---|---|---|---|
| Same ordering? | Spearman ρ; Kendall τ-b | Free | Ranking claims ("A ranks above B"). (1 + τ)/2 is about the chance that a random pair is ordered like the reference; τ-b handles ties and small samples |
# Shared Priorities (Until 12-10-2026 Defense)

**Doc link:** <https://github.com/brando90/agent-sync/blob/main/PRIORITIES.md>

**TLDR:** Active priorities across all coding agents and assistants until Brando's 12-10-2026 thesis defense; read at task start before your side's `STATE.md`.

1. **VeriBench v1 + the two judge papers** (`brando90/veribench`, `brando90/trustworthy-theorem-judges`, `brando90/cert-judge`): public `veribench@1.3` (896 tasks), formal specification coverage (FSC) prover trustworthiness (`P_D`, `P_F`), probabilistic human-rating judge (methods ② correlation and ④ proper loss), and name-first (`rater_name`, `rater_id`) human-rating collection.
2. **Cert judge** (`brando90/cert-judge`): certification-judge proxy evaluation, prover-target judge selection (`experiments/66_prover_target_judge_selection/`), and paper framing.
# Coding Agents State (Claude Code, Codex, Pi, Antigravity)

**Doc link:** <https://github.com/brando90/agent-sync/blob/main/coding/STATE.md>

**TLDR:** Current in-flight work, owner, next step and blockers per project for Brando's coding agents (Claude Code, Codex, Pi, Antigravity). Keep under one page; move old items to `archive/`.

Last updated: 12-22-2026

## Corr vs CE ICML 2027 Paper (`brando90/corr-vs-ce-llm-judges-need-proper-scores-evals`)
- **In flight:** Complete & QA-verified on `origin/main` at [`4110212`](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/commit/4110212a00d182d71bec166921c4569772441a58) (`12-22-2026`, `$0.00` spend, `0` Cursor/Grok credits via `round-robin`): atop Exps 110–112b, Antigravity completed **Exp 113A** (preregistered freeze `fe72b3e`/`7dbf5bf`, unseen `FRANK CNN/DM` `T=198` articles / `N=594` summaries / `1,782` votes, `6/6` usable frontier judges across `3` companies all beating base rate by `+25.89..+37.17` sp, dom. `7.4%`): **CONFIRMED** `+4.42 [+2.26,+6.88]` sp (Sp) / `+2.77 [+1.32,+4.44]` sp (Pe, `p_Holm=0.0040`, `CE +0.073/+0.045`), surviving 1-parameter logit-intercept recalibration (`+3.78/+1.18` sp, `p_Holm=0.0040/0.0060`) and `val_skill>0` (`+4.37/+2.75` sp, `0.02%` fb); **Exp 113B** (post hoc `HelpSteer2` `recal` `+1.25/+0.55` sp n.s., `mean_grade_mae` `+0.144/+0.110`, `pass_rate_ge3_mae` `+5.61/+4.36` pp, `p_Holm=0.0040`); **Exp 101e** zero-reuse `unseen_19` DL `+12.43/+8.57` sp (`p_HKSJ=0.0064/0.0213`, `0/19` CIs `<0`); hardened **Exp 109** (`REQUIRED_FROZEN_FILES`, 7-judge `verify_pilot_provenance`, `POINTER_COMMIT` 2-step freeze, `11/11` pytest; SNAP still VPN-blocked at `10:29 CST`, `0` forecasts); updated ICML 2027 `main.pdf` (`16p`, `Impact=8`, `0` overfull, `236/236` `verify_numbers.py`), `78`-file `0`-leak supplement zip + Desktop `~/Desktop/ICML2027_corr_vs_ce_submission_12-22-2026/`, `mega_tech_report.pdf`, and live Companion Google Doc (`1hgCIUd455SJhVS0P1UAGySB28wM3PZMop59uH2TA_IQ`); completed 2-family Mid QA (**Round 7**: `vals-codex gpt-6.3-astra high` + `Google Gemini Neon High` `VERDICT: GO`, all verified fixes applied).
12-21-2026 | Antigravity | Pulled corr-vs-ce-llm-judges-need-proper-scores-evals to 7028a2ad (132/132 ICML che
12-21-2026 17:26 CST | Codex | Verified Stanford agent options and recorded GitHub Education approval in the a

12-21-2026 | Antigravity | Completed corr-vs-ce Exp 110 (Lean 4.36.0 closure of all numbered ICML 2027 Section
12-21-2026 18:01 CST | Codex | Verified Copilot Free in rotation on the MacBook Pro. Scheduled the Student act
12-21-2026 18:15 CST | Claude Code (Sonnet 5.5) | Alonso app: light QA (1 model, 1 stage: one Claude Opus 5.5 
12-21-2026 18:16 CST | Codex | Checked all 42 Stanford AI directory entries, tested Sherlock inference, verifi
12-21-2026 18:24 CST | Codex | MacBook Pro connection monitor checks every minute and can reopen the signed ap
12-21-2026 18:30 CST | Codex | MacBook Pro kept all five live SNAP SSH connections. Verified keepalives and no
https://docs.google.com/document/d/1AYN41qBLukvKbcgGS3C3HQerKE_qrr4cpOSZBwF9rDY/edit?usp=drivesdk

12-21-2026 | Antigravity | Completed corr-vs-ce Exp 109 FRANK CPU preflight (DRAFT_REGISTRATION_109.md untouch
12-21-2026 | Antigravity | Completed corr-vs-ce Exp 112b exploratory Frontier-6 sensitivity (claude-opus-5-5 4
12-22-2026 01:20 CST | Claude Code (Sonnet 5.5) | Alonso app: did all six recommendations of the 12-21 list an
12-22-2026 09:04 CST | Codex | https://docs.google.com/document/d/1gGz83lAOIWJlzkXXHi1Tj2sddGMMc9g49Bs8n727h70
12-22-2026 09:06 CST | Claude Code (Sonnet 5.5) | Alonso app: added the requested date-and-protocol rule to AG
12-22-2026 | antigravity (Gemini + round-robin CLIs) | Exp 113A CONFIRMED on unseen FRANK CNN/DM (6/6 frontier

12-22-2026 11:33 CST | Codex | Alonso Fitness 0.3.0 ran on a local Android emulator and launched on the hosted
12-22-2026 12:47 CST | Codex | Alonso Fitness 0.3.0 passed local iOS and Android cold starts. Xcode 27.3 works

exec
/bin/zsh -lc 'export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0; a=(experiments/114_*); b=(experiments/115_*); c=(experiments/101_*); p=(paper_latex_and_notes/ICML2027_*); ls -a $p; which python3 lean lake pdftotext pdfinfo; du -ah $a $b | tail -100; cat $a/REGISTRATION.json | head -70; git show --format=fuller --stat 21a6420 2>/dev/null; git diff --stat 21a6420 -- $a 2>/dev/null; cat $a/RESULTS.md | head -55; ls -a | grep env' in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals
 exited 1 in 2881ms:
.
..
.gitignore
GDOC_COMPANION_UPDATE_12-21-2026.md
STATUS.md
algorithm.sty
algorithmic.sty
fancyhdr.sty
figures
generated
icml2027.bst
icml2027.sty
icml2027_anonymous_supplement.zip
main.aux
main.bbl
main.blg
main.fdb_latexmk
main.fls
main.log
main.out
main.pdf
main.tex
qa
refs.bib
scripts
sections
tests
/usr/local/bin/python3
/Users/brandomiranda/.elan/bin/lean
/Users/brandomiranda/.elan/bin/lake
/usr/local/bin/pdftotext
/usr/local/bin/pdfinfo
124K	experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/exp114b_frontier5_sensitivity/anthropic__claude-opus-5-5_complete.jsonl
 20K	experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/exp114b_frontier5_sensitivity/exp114b_results.json
144K	experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/exp114b_frontier5_sensitivity
172K	experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/REVIEW_REGISTRATION.md
220K	experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/manifest/exp114_sample_manifest.json
4.0K	experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/manifest/sample_audit.json
224K	experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/manifest
4.0K	experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/tests/test_exp114_guards.py
 24K	experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/tests/__pycache__/test_exp114_guards.cpython-311-pytest-9.0.3.pyc
 24K	experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/tests/__pycache__
 28K	experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/tests
4.0K	experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/REGISTRATION.json
 24K	experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/results/exp114_results.json
4.0K	experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/results/exp114_judge_table.csv
 28K	experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/results
8.0K	experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/RESULTS.md
 16K	experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/scripts/elicit_frontier_exp114.py
 36K	experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/scripts/run_exp114.py
 64K	experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/scripts/__pycache__/run_exp114.cpython-311.pyc
 24K	experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/scripts/__pycache__/elicit_frontier_exp114.cpython-311.pyc
 88K	experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/scripts/__pycache__
 12K	experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/scripts/prepare_exp114_data.py
 12K	experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/scripts/run_exp114b_frontier5_sensitivity.py
164K	experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/scripts
4.0K	experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/REGISTRATION.md
116K	experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/forecasts/openai__gpt-6.3-astra.jsonl
 80K	experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/forecasts/anthropic__claude-opus-5-5.jsonl
  0B	experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/forecasts/anthropic__claude-sonnet-5-5.jsonl
120K	experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/forecasts/google__gemini-4-carbon-low.jsonl
116K	experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/forecasts/openai__gpt-6.2-astra.jsonl
120K	experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/forecasts/google__gemini-4-neon-low.jsonl
552K	experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/forecasts
 12K	experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/PROTOCOL.md
1.3M	experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026
 16K	experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/lean/OrdinalShape115.lean
4.0K	experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/lean/lean-toolchain
4.0K	experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/lean/lakefile.toml
 24K	experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/lean
4.0K	experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/tests/test_exp115_guards.py
 16K	experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/tests/__pycache__/test_exp115_guards.cpython-311-pytest-9.0.3.pyc
 16K	experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/tests/__pycache__
 20K	experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/tests
4.0K	experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/results/lean_check_115_report.json
4.0K	experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/results/numerical_check_115_report.json
 64K	experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/results/exp115b_synthesis.json
 72K	experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/results
8.0K	experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/RESULTS.md
8.0K	experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/scripts/numerical_check_115.py
 56K	experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/scripts/__pycache__/run_exp115_synthesis.cpython-311.pyc
 56K	experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/scripts/__pycache__
 28K	experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/scripts/run_exp115_synthesis.py
4.0K	experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/scripts/lean_check_115.py
 96K	experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/scripts
4.0K	experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/PROTOCOL.md
224K	experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026
{
  "schema_version": "exp114-registration-v1",
  "experiment": "114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026",
  "registration_commit": "21a64203b37504e5fe147632091d5545fe599fe8",
  "generated_utc": "2026-12-22T18:19:49.947481+00:00",
  "files_sha256": {
    "PROTOCOL.md": "be42eef7d2b9af1e9f18160d44fdab34cc83ffa33a3b56f0d3ec060624d37a2e",
    "manifest/exp114_sample_manifest.json": "3be28aff40f0692da7f3d605456afb6a2f0d7eb56c6e3d29449b52bf49dcae28",
    "manifest/sample_audit.json": "477ac381f57cbb42b353defe0da0e3bf3ffefef1b066bde50daa2ba45cf80dfa",
    "scripts/prepare_exp114_data.py": "fb8d0b5233924b26c8b3b10deeddc883c4387127582e38b707062da3e6b29d69",
    "scripts/elicit_frontier_exp114.py": "8fe4784df08210655d26da86ef967ee7234300ec50ccbf8f2d3b30b2e37af830",
    "scripts/run_exp114.py": "063c40663db36f930b7b3308a76ee96d345f1e7e6c945a0a3b0a3028380fab0c"
  }
}
commit 21a64203b37504e5fe147632091d5545fe599fe8
Author:     Brando Miranda <brandojazz@gmail.com>
AuthorDate: Tue Dec 22 12:19:49 2026 -0600
Commit:     Brando Miranda <brandojazz@gmail.com>
CommitDate: Tue Dec 22 12:19:49 2026 -0600

    Exp 114 pre-forecast freeze (Arena 140k 6-frontier pairwise preference, all pre-freeze QA fixes applied)

 .../PROTOCOL.md                                    |   38 +
 .../REVIEW_REGISTRATION.md                         | 2535 ++++++++++++
 .../manifest/exp114_sample_manifest.json           | 4334 ++++++++++++++++++++
 .../manifest/sample_audit.json                     |   32 +
 .../scripts/elicit_frontier_exp114.py              |  353 ++
 .../scripts/prepare_exp114_data.py                 |  222 +
 .../scripts/run_exp114.py                          |  831 ++++
 .../tests/test_exp114_guards.py                    |   69 +
 8 files changed, 8414 insertions(+)
 .../REGISTRATION.json                                      | 14 ++++++++++++++
 .../REGISTRATION.md                                        | 13 +++++++++++++
 2 files changed, 27 insertions(+)
# Exp 114 Results (12-22-2026): Preregistered Multi-Frontier Chatbot Arena 140k Pairwise Preference Selection + Post Hoc 3-Company Frontier-5 Sensitivity (`Exp 114b`)

## 1. Headline Preregistered Verdict (`H114-primary`, `n = 100`, `B = 1,000 x 50` splits)
- **Frozen Registration:** Commit `21a64203b37504e5fe147632091d5545fe599fe8` (pointer `bb86dc4`, pushed to `origin/main` before any forecast; `verify_freeze()` passed against Git blobs and `labels_sha256 = c9a0686d...`).
- **Usable Pool (Frozen Gate `>= 95%`, `>= 4` judges, `>= 2` companies):** **`4` usable frontier judges across `2` companies (`OpenAI` + `Google`), each `540/540` (`100.0%`) valid** (`openai__gpt-6.3-astra`, `openai__gpt-6.2-astra`, `google__gemini-4-carbon-low`, `google__gemini-4-neon-low`). Excluded prior to scoring under `< 95%` gate: `anthropic__claude-opus-5-5` (`359/540 = 66.5%`, `~/.claude` context limit on 10 larger batches) and `anthropic__claude-sonnet-5-5` (`0/540`, `stanford-claude` 5-hour quota limit).
- **Verdict: `REFUTED` (under the `+1.0` sp practical-absence margin; zero reversal in favor of correlation).**
  - **vs Spearman (`n = 100`):** `+0.14 [-0.50, +1.00]` sp ($p_{\text{Holm}} = 1.0000$; CE `+0.001` nats; TVD `-0.08`).
  - **vs Pearson (`n = 100`):** `+0.12 [-0.38, +0.81]` sp ($p_{\text{Holm}} = 1.0000$; upper 95% CI `+0.81 < +1.0` sp triggers `REFUTED`).
  - **Why:** In sharp contrast to `Exp 99` (where `0/7` open-weight judges beat the Arena base rate `0.232`), **all `4/4` 2026 frontier judges beat the human base rate (`0.2347` nRPS, `left=38.7% / tie=24.6% / right=36.7%`) by `+1.76` to `+9.84` sp**, show near-exact marginal calibration (`mean_p_left 0.380–0.424`, `mean_p_tie 0.196–0.229`, `mean_p_right 0.353–0.398`), and are **strongly rank-aligned (`70.25%` joint dominance)** so every selector (`nRPS`, Spearman, Pearson, 3-way accuracy, linear $\kappa$) picks the same top judges (`gemini-4-carbon-low` `40–49%`, `gpt-6.3-astra` `24–32%`, `gemini-4-neon-low` `19–29%`, `gpt-6.2-astra` `0.3–4.2%`).
  - **Scientific boundary established:** Together with `Exp 112` (`HelpSteer2`, `7.25%` dominance -> `CONFIRMED` `+7.14/+4.76` sp) and `Exp 113A` (`FRANK CNN/DM`, `7.4%` dominance -> `CONFIRMED` `+4.42/+2.77` sp), `Exp 114` directly confirms our pool-dominance boundary (`Exp 106`) in a preregistered frontier study and demonstrates genuine falsifiability of the confirmatory rule.

## 2. Per-Judge Performance (`N = 540` Untruncated Prompt-Disjoint Arena 140k Battles)

| Judge | Company | Valid | nRPS | Skill (sp) | CE (nats) | TVD ($\times 100$) | Spearman | Pearson | 3-Way Acc | Linear $\kappa$ | Mean `[L, T, R]` |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `anthropic__claude-opus-5-5` (*Exp 114b*) | Anthropic | 540/540 | 0.2111 | +10.06 | 1.001 | 60.57 | 0.334 | 0.352 | 50.4% | 0.234 | `[0.413, 0.220, 0.367]` |
| `google__gemini-4-carbon-low` | Google | 540/540 | 0.2116 | +9.84 | 1.008 | 58.61 | 0.343 | 0.349 | 51.5% | 0.257 | `[0.424, 0.223, 0.353]` |
| `google__gemini-4-neon-low` | Google | 540/540 | 0.2136 | +8.99 | 1.011 | 58.16 | 0.326 | 0.341 | 50.9% | 0.247 | `[0.386, 0.220, 0.394]` |
| `openai__gpt-6.3-astra` | OpenAI | 540/540 | 0.2152 | +8.31 | 1.013 | 57.24 | 0.330 | 0.337 | 50.4% | 0.244 | `[0.380, 0.229, 0.391]` |
| `openai__gpt-6.2-astra` | OpenAI | 540/540 | 0.2306 | +1.76 | 1.067 | 57.03 | 0.270 | 0.278 | 47.4% | 0.177 | `[0.406, 0.196, 0.398]` |
| *Human Base Rate* | — | 540 | 0.2347 | 0.00 | — | — | — | — | — | — | `[0.387, 0.246, 0.367]` |

## 3. Pre-Specified Secondaries (`n = 100`) & Post Hoc `Exp 114b` 3-Company `Frontier-5` Sensitivity
- **Pairwise Arena Agreement (`H114-agreement`):** vs `argmax_acc`: `+0.14 [-0.79, +1.32]` sp ($p_{\text{Holm}} = 1.0000$); vs `linear_kappa`: `+0.14 [-0.75, +1.35]` sp ($p_{\text{Holm}} = 1.0000$).
- **Leak-Free 5-Fold CV Recalibration (`H114-cv-recal`, `200 x 10` shared splits):**
  - `1-param` tilt: CV5 vs Sp `+0.29 [-0.64, +1.70]`, vs Pe `+0.22 [-0.69, +1.36]` ($p_{\text{Holm}} = 1.0$); in-sample minus CV5 `+0.02 [-0.44, +0.54]` sp.
  - `2-param` temp+tilt: CV5 vs Sp `+0.02 [-0.75, +0.85]`, vs Pe `+0.00 [-0.74, +0.73]` ($p_{\text{Holm}} = 1.0$); in-sample minus CV5 `+0.03 [-0.50, +0.71]` sp.
- **Leak-Free `val_skill > 0` (`6.77%` fallback):** `+0.13 [-0.50, +0.88]` sp (Sp) / `+0.12 [-0.38, +0.81]` sp (Pe, $p_{\text{Holm}} = 1.0$).
- **`no_both_bad` (`N = 491`):** `+0.17 [-0.51, +1.14]` sp (Sp) / `+0.16 [-0.40, +1.09]` sp (Pe, $p_{\text{Holm}} = 1.0$).
- **Downstream (`H114-downstream`, pp):** `left_mae` `-0.14/-0.17`, `tie_mae` `+0.01/-0.00`, `right_mae` `-0.13/-0.08`, `acc_3way` `+0.12/+0.08`, `aurc` `-0.04/-0.06` (all $p_{\text{Holm}} = 1.0$).
- **Post Hoc `Exp 114b` 3-Company `Frontier-5` (`exp114b_frontier5_sensitivity/`, completing `claude-opus-5-5` to `540/540` in `6`-battle chunks without touching frozen `forecasts/`):** All `5/5` judges beat base rate (`+1.76` to `+10.06` sp), joint dominance `55.70%`, same verdict **`REFUTED`** (`+0.15 [-0.68, +1.30]` sp vs Sp, `+0.04 [-0.61, +0.93]` sp vs Pe, $p_{\text{Holm}} = 1.0000$).

exec
/bin/zsh -lc 'export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0; a=(experiments/114_*); b=(experiments/115_*); c=(experiments/101_*); p=(paper_latex_and_notes/ICML2027_*); cat $b/results/*report.json; cat $b/scripts/run_exp115_synthesis.py | grep -nE '"'def |fold|disp|train|test|bootstrap|split|val_|mean_match'; cat "'$c/scripts/*23set*; tail -35 $p/scripts/verify_numbers.py; grep -Ein '"'overfull|undefined|output written|multiply defined' "'$p/main.log; pdfinfo $p/main.pdf | head -20; python3 -V; python3 -c '"'import scipy,numpy'; cat "'$b/lean/lean-toolchain; (cd $b/lean && lean --version && lean OrdinalShape115.lean)' in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals
 exited 1 in 30ms:
{
  "file": "OrdinalShape115.lean",
  "toolchain_pin": "leanprover/lean4:v4.36.0",
  "lean_version": "Lean (version 4.36.0, arm64-apple-darwin24.6.0, commit 611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9, Release)",
  "declarations": [
    "OrdinalShape115.ordinalRPS_proper_decomp",
    "OrdinalShape115.ordinalRPS_strictly_proper",
    "OrdinalShape115.cdf_eq_imp_pmf_eq",
    "OrdinalShape115.mean_equiv_corr_and_scalar_recal_blind",
    "OrdinalShape115.ordinal_k3_mean_matched_neg_skill_witness",
    "OrdinalShape115.ordinal_k3_any_mean_recal_lower_bound"
  ],
  "axioms": {
    "OrdinalShape115.ordinalRPS_proper_decomp": [
      "Classical.choice",
      "Quot.sound",
      "propext"
    ],
    "OrdinalShape115.ordinalRPS_strictly_proper": [
      "Classical.choice",
      "Quot.sound",
      "propext"
    ],
    "OrdinalShape115.cdf_eq_imp_pmf_eq": [
      "Classical.choice",
      "Quot.sound",
      "propext"
    ],
    "OrdinalShape115.mean_equiv_corr_and_scalar_recal_blind": [
      "Classical.choice",
      "Quot.sound",
      "propext"
    ],
    "OrdinalShape115.ordinal_k3_mean_matched_neg_skill_witness": [
      "Classical.choice",
      "Quot.sound",
      "propext"
    ],
    "OrdinalShape115.ordinal_k3_any_mean_recal_lower_bound": [
      "Classical.choice",
      "Quot.sound",
      "propext"
    ]
  },
  "exit_code": 0,
  "problems": [],
  "outcome": "passed",
  "output_tail": "'OrdinalShape115.ordinalRPS_proper_decomp' depends on axioms: [propext, Classical.choice, Quot.sound]\n'OrdinalShape115.ordinalRPS_strictly_proper' depends on axioms: [propext, Classical.choice, Quot.sound]\n'OrdinalShape115.cdf_eq_imp_pmf_eq' depends on axioms: [propext, Classical.choice, Quot.sound]\n'OrdinalShape115.mean_equiv_corr_and_scalar_recal_blind' depends on axioms: [propext, Classical.choice, Quot.sound]\n'OrdinalShape115.ordinal_k3_mean_matched_neg_skill_witness' depends on axioms: [propext, Classical.choice, Quot.sound]\n'OrdinalShape115.ordinal_k3_any_mean_recal_lower_bound' depends on axioms: [propext, Classical.choice, Quot.sound]\n\n"
}
{
  "outcome": "passed",
  "exact_witnesses": {
    "rps_P": "49/200",
    "rps_B": "99/400",
    "rps_Qpt": "9/20",
    "skill_P_pct": 1.0101,
    "skill_Qpt_pct": -81.8182,
    "mean_recal_lb_exact": "1/16",
    "all_exact_match": true
  },
  "random_checks": {
    "n_cases": 10000,
    "max_decomp_err": 2.220446049250313e-16,
    "min_mean_recal_excess": 0.06250825064237567,
    "lb_gap_nonneg": true
  }
}
31:def floor_renorm(p: np.ndarray) -> np.ndarray:
40:def rps_vec(q: np.ndarray, h: np.ndarray) -> np.ndarray:
46:def pearson_1d(x: np.ndarray, y: np.ndarray) -> float:
52:def spearman_1d(x: np.ndarray, y: np.ndarray) -> float:
58:def pick_max(vals: np.ndarray, rng: np.random.Generator) -> int:
66:def mean_matched_adjacent(mu: np.ndarray, K: int) -> np.ndarray:
80:def mean_matched_maxent(mu: np.ndarray, K: int, iters: int = 75) -> np.ndarray:
102:def fit_tilt_1p_k(log_q: np.ndarray, y: np.ndarray, vals: np.ndarray) -> float:
120:def apply_tilt_1p_k(log_q: np.ndarray, delta: float, vals: np.ndarray) -> np.ndarray:
127:def fit_temp_tilt_2p_k(log_q: np.ndarray, y: np.ndarray, vals: np.ndarray) -> tuple[float, float]:
134:    def nll_and_grad(params: np.ndarray) -> tuple[float, np.ndarray]:
153:def apply_temp_tilt_2p_k(log_q: np.ndarray, tau: float, delta: float, vals: np.ndarray) -> np.ndarray:
160:def cv5_oof_nrps(log_q: np.ndarray, y: np.ndarray, h_oh: np.ndarray, vals: np.ndarray, mode: str) -> float:
177:def load_helpsteer2_frontier6() -> dict:
202:        for line in fp.read_text(encoding="utf-8").splitlines():
211:def load_frank_frontier6() -> dict:
228:        for line in (d113 / "forecasts" / f"{j}.jsonl").read_text(encoding="utf-8").splitlines():
237:def load_arena_frontier6() -> dict | None:
251:def load_codespec_s45() -> dict:
267:def load_exp94_sets() -> list[dict]:
303:def run_audit_a_dispersion(ds: dict) -> dict:
312:    Q_adj = mean_matched_adjacent(mu_Q, K)
313:    Q_me = mean_matched_maxent(mu_Q, K)
382:def run_audit_b_recal_phase(ds: dict, budgets: tuple[int, ...] = (25, 50, 100, 200), reps: int = 120, splits: int = 5, seed: int = 202612115) -> dict:
418:            for _ in range(splits):
420:                val_g = uniq_g[perm[:half]]
424:                val_items = np.concatenate([cl_items[g] for g in val_g])
429:                emp_val = np.mean(H[val_items], axis=0)
433:                n_eff = min(n_bud, len(val_items))
436:                v_idx = rng.choice(val_items, size=n_eff, replace=False)
457:                # 1-param & 2-param recalibration on the exact same split & votes
492:                rep_vals[k][r] = acc[k] / splits
502:        summ["cap_frac"] = round(cap_hits / (reps * splits), 4)
504:    return {"dataset": ds["name"], "K": K, "N": int(N), "J": int(J), "reps": reps, "splits": splits, "by_n": out_by_n}
507:def main() -> int:
510:    ap.add_argument("--splits", type=int, default=5)
523:    audit_a = [run_audit_a_dispersion(ds) for ds in audit_a_sets]
531:        futs = [ex.submit(run_audit_b_recal_phase, ds, (25, 50, 100, 200), args.reps, args.splits) for ds in audit_b_sets]
535:    out = {"schema_version": "exp115b-synthesis-v1", "audit_a_dispersion": audit_a, "audit_b_recal_phase": audit_b}
#!/usr/bin/env python3
"""Exp 101f (Descriptive 23-Set & Dedup-Frontier Sensitivity): Adding Exp 114 Arena 140k Frontier Pool.

Preserves all frozen prior Exp 101 outputs unchanged and computes:
  - dedup_19_frontier_arena_hs2: 19 distinct datasets replacing OW HelpSteer2 (Exp 98) with Frontier HelpSteer2 (Exp 112)
    and OW Arena 140k (Exp 99) with Frontier Arena 140k (Exp 114), plus unseen FRANK CNN/DM Frontier (Exp 113A)
  - all_23: all 23 datasets (all_22 + Exp 114 Arena 140k Frontier)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from run_exp101_22set_sensitivity import _row_from_ci, run_bundle  # noqa: E402

REPO = HERE.parents[2]
OUT = HERE.parent / "results"
E111_PATH = REPO / "experiments/111_multi_frontier_above_base_rate_codespec_human_ratings_selection_start_21Dec2026/results/exp111_results.json"
E112_PATH = REPO / "experiments/112_preregistered_multi_frontier_helpsteer2_model_output_selection_start_21Dec2026/results/exp112_results.json"
E113_PATH = REPO / "experiments/113_preregistered_multi_frontier_frank_cnndm_and_recal_downstream_start_22Dec2026/results/exp113a_results.json"
E114_PATH = REPO / "experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/results/exp114_results.json"


def main() -> int:
    m18 = json.loads((OUT / "meta_analysis_18sets_sensitivity.json").read_text(encoding="utf-8"))
    rows18 = list(m18["datasets"])
    assert len(rows18) == 18

    e111 = json.loads(E111_PATH.read_text(encoding="utf-8"))
    e112 = json.loads(E112_PATH.read_text(encoding="utf-8"))
    e113 = json.loads(E113_PATH.read_text(encoding="utf-8"))
    e114 = json.loads(E114_PATH.read_text(encoding="utf-8"))

    r_cs_a = _row_from_ci(
        "Exp111", "multi_tier_11", "codespec_a_all11", "CodeSpec", "POSTHOC",
        e111["within_pool"]["A__All11__m12"]["vs_spearman_nrps_sp"],
        e111["within_pool"]["A__All11__m12"]["vs_pearson_nrps_sp"],
    )
    r_cs_b = _row_from_ci(
        "Exp111", "multi_tier_11", "codespec_b_all11", "CodeSpec", "POSTHOC",
        e111["within_pool"]["B20__All11__m10"]["vs_spearman_nrps_sp"],
        e111["within_pool"]["B20__All11__m10"]["vs_pearson_nrps_sp"],
    )
    r_hs2_f5 = _row_from_ci(
        "Exp112", "frontier_5", "helpsteer2_frontier5", "HelpSteer2", e112["headline_verdict_n100"],
        e112["primary_frontier_all"]["100"]["vs_spearman_nrps_sp"],
        e112["primary_frontier_all"]["100"]["vs_pearson_nrps_sp"],
    )
    r_frank_f = _row_from_ci(
        "Exp113A", f"frontier_{len(e113['usable_judges'])}", "frank_cnndm_frontier", "FRANK_CNNDM",
        e113["headline_verdict_n100"],
        e113["primary_as_is"]["100"]["vs_spearman_nrps_sp"],
        e113["primary_as_is"]["100"]["vs_pearson_nrps_sp"],
    )
    r_arena_f = _row_from_ci(
        "Exp114", f"frontier_{len(e114['pool_meta']['usable_judges'])}", "arena140k_frontier", "Arena140k",
        e114["headline_verdict_n100"],
        e114["primary_as_is"]["100"]["vs_spearman_nrps_sp"],
        e114["primary_as_is"]["100"]["vs_pearson_nrps_sp"],
    )

    dedup_19 = [r for r in rows18 if r["set"] not in ("helpsteer2", "arena_140k")] + [r_hs2_f5, r_arena_f, r_frank_f]
    assert len(dedup_19) == 19
    all_23 = rows18 + [r_cs_a, r_cs_b, r_hs2_f5, r_frank_f, r_arena_f]

    summary = {
        "note": (
            "Descriptive 19-set frontier-dedup and 23-set meta-analysis sensitivities adding Exp 114 preregistered "
            "Arena 140k multi-frontier study."
        ),
        "dedup_19_frontier_arena_hs2": run_bundle(dedup_19, "dedup_19_frontier_arena_hs2"),
        "all_23": run_bundle(all_23, "all_23"),
    }
    out_p = OUT / "meta_analysis_23sets_sensitivity.json"
    out_p.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    for key in ("dedup_19_frontier_arena_hs2", "all_23"):
        print(f"=== {key} ===")
        for comp in ("spearman", "pearson"):
            s = summary[key]["subgroups"][comp][key]
            print(f"  {comp:8s}: DL={s['mu_re']:+.2f} [{s['ci_dl'][0]:+.2f},{s['ci_dl'][1]:+.2f}] HKSJ p={s['p_hksj']:.4f} pos={s['n_pos']}/{s['k']} ci<0={s['n_ci_below_0']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

# PDF + TeX anonymization & compliance checks
pdf = PAPER / "main.pdf"
txt = subprocess.check_output(["pdftotext", str(pdf), "-"], text=True)
pages = [p for p in txt.split("\x0c") if p.strip()]
all_tex_bib = TEX + "\n" + (PAPER / "refs.bib").read_text()
FORBIDDEN_BLIND = [
    "Brando", "Miranda", "Stanford", "brando90", "Sanmi", "Koyejo",
    "VeriBench", "cert-judge", "trustworthy-theorem-judges",
    "correlation-is-not-trust", "2606.19544", "bh388th6008", "YawwpIWqTi", "Seoul",
]
for bad in FORBIDDEN_BLIND:
    checks += 2
    if bad.lower() in txt.lower():
        errors.append(f"FORBIDDEN/DEANONYMIZING/STALE STRING IN PDF: {bad!r}")
    if bad.lower() in all_tex_bib.lower():
        errors.append(f"FORBIDDEN/DEANONYMIZING/STALE STRING IN TEX/BIB: {bad!r}")

impact_page = next((i for i, p in enumerate(pages, 1) if "Impact Statement" in p), None)
ai_page = next((i for i, p in enumerate(pages, 1) if "AI Disclosure Statement" in p), None)
checks += 2
if impact_page is None or impact_page > 9:
    errors.append(f"Impact Statement on page {impact_page}")
if ai_page is None or ai_page > 9:
    errors.append(f"AI Disclosure Statement missing or on page {ai_page}")
if impact_page == 9:
    before_impact = pages[8].split("Impact Statement")[0]
    body_lines = [l.strip() for l in before_impact.splitlines() if l.strip() and not l.strip().isdigit() and "Proper-Score Selection of LLM Judges" not in l]
    if body_lines:
        errors.append(f"MAIN BODY SPILLS ONTO PAGE 9 ({len(body_lines)} lines): {body_lines[:3]}")

print(f"PDF pages={len(pages)}, Impact={impact_page}, AI_Disclosure={ai_page}, Checks={checks}, Errors={len(errors)}")
for e in errors:
    print("  ERROR:", e)
sys.exit(1 if errors else 0)
1222:Output written on main.pdf (16 pages, 428704 bytes).
Title:           Correlation Cannot Certify an LLM Judge as a Forecaster of Human Ratings: Proper-Score Selection in Miscalibrated Judge Pools
Subject:         Proceedings of the International Conference on Machine Learning 2027
Keywords:        LLM judges, strictly proper scoring rules, calibration, evaluation, model selection
Author:          Anonymous Authors
Creator:         LaTeX with hyperref
Producer:        pdfTeX-1.40.26
CreationDate:    Tue Dec 22 13:20:36 2026 CST
ModDate:         Tue Dec 22 13:20:36 2026 CST
Custom Metadata: yes
Metadata Stream: no
Tagged:          no
UserProperties:  no
Suspects:        no
Form:            none
JavaScript:      no
Pages:           16
Encrypted:       no
Page size:       612 x 792 pts (letter)
Page rot:        0
File size:       428704 bytes
Python 3.11.6
Traceback (most recent call last):
  File "<string>", line 1, in <module>
ModuleNotFoundError: No module named 'scipy'
leanprover/lean4:v4.36.0
error: Operation not permitted (os error 1)

exec
/bin/zsh -lc "export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0; a=(experiments/114_*); b=(experiments/115_*); c=(experiments/101_*); p=(paper_latex_and_notes/ICML2027_*); ls -d ~/.elan/toolchains/*; ls -d ~/.*env* ~/min* ~/opt/* ~/.local/* /opt/homebrew/bin/python* 2>/dev/null; ls /usr/local/bin/python*; python3 -c 'import numpy;print(numpy.__version__)'; python3 "'$p/scripts/verify_numbers.py; cat $b/scripts/run_exp115_synthesis.py | sed -n '"'31,101p;160,354p;382,535p'" in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals
 succeeded in 146ms:
/Users/brandomiranda/.elan/toolchains/leanprover--lean4---v4.18.0
/Users/brandomiranda/.elan/toolchains/leanprover--lean4---v4.22.0
/Users/brandomiranda/.elan/toolchains/leanprover--lean4---v4.24.0
/Users/brandomiranda/.elan/toolchains/leanprover--lean4---v4.29.0
/Users/brandomiranda/.elan/toolchains/leanprover--lean4---v4.30.0-rc2
/Users/brandomiranda/.elan/toolchains/leanprover--lean4---v4.33.1
/Users/brandomiranda/.elan/toolchains/leanprover--lean4---v4.34.0
/Users/brandomiranda/.elan/toolchains/leanprover--lean4---v4.35.0
/Users/brandomiranda/.elan/toolchains/leanprover--lean4---v4.35.0-rc3
/Users/brandomiranda/.elan/toolchains/leanprover--lean4---v4.36.0
/Users/brandomiranda/.elan/toolchains/leanprover--lean4---v4.37.1
zsh:1: no matches found: /Users/brandomiranda/opt/*
/usr/local/bin/python-build
/usr/local/bin/python3
/usr/local/bin/python3-config
/usr/local/bin/python3-intel64
/usr/local/bin/python3.11
/usr/local/bin/python3.11-config
/usr/local/bin/python3.11-intel64
/usr/local/bin/python3.12
/usr/local/bin/python3.12-config
Traceback (most recent call last):
  File "/Library/Frameworks/Python.framework/Versions/3.11/lib/python3.11/site-packages/numpy/_core/__init__.py", line 24, in <module>
    from . import multiarray
  File "/Library/Frameworks/Python.framework/Versions/3.11/lib/python3.11/site-packages/numpy/_core/multiarray.py", line 11, in <module>
    from . import _multiarray_umath, overrides
ImportError: dlopen(/Library/Frameworks/Python.framework/Versions/3.11/lib/python3.11/site-packages/numpy/_core/_multiarray_umath.cpython-311-darwin.so, 0x0002): tried: '/Library/Frameworks/Python.framework/Versions/3.11/lib/python3.11/site-packages/numpy/_core/_multiarray_umath.cpython-311-darwin.so' (mach-o file, but is an incompatible architecture (have 'x86_64', need 'arm64e, arm64e.v1, arm64, arm64')), '/System/Volumes/Preboot/Cryptexes/OS/Library/Frameworks/Python.framework/Versions/3.11/lib/python3.11/site-packages/numpy/_core/_multiarray_umath.cpython-311-darwin.so' (no such file), '/Library/Frameworks/Python.framework/Versions/3.11/lib/python3.11/site-packages/numpy/_core/_multiarray_umath.cpython-311-darwin.so' (mach-o file, but is an incompatible architecture (have 'x86_64', need 'arm64e, arm64e.v1, arm64, arm64'))

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  File "<string>", line 1, in <module>
  File "/Library/Frameworks/Python.framework/Versions/3.11/lib/python3.11/site-packages/numpy/__init__.py", line 112, in <module>
    from numpy.__config__ import show_config
  File "/Library/Frameworks/Python.framework/Versions/3.11/lib/python3.11/site-packages/numpy/__config__.py", line 4, in <module>
    from numpy._core._multiarray_umath import (
  File "/Library/Frameworks/Python.framework/Versions/3.11/lib/python3.11/site-packages/numpy/_core/__init__.py", line 85, in <module>
    raise ImportError(msg) from exc
ImportError: 

IMPORTANT: PLEASE READ THIS FOR ADVICE ON HOW TO SOLVE THIS ISSUE!

Importing the numpy C-extensions failed. This error can happen for
many reasons, often due to issues with your setup or how NumPy was
installed.

We have compiled some common reasons and troubleshooting tips at:

    https://numpy.org/devdocs/user/troubleshooting-importerror.html

Please note and check the following:

  * The Python version is: Python 3.11 from "/usr/local/bin/python3"
  * The NumPy version is: "2.4.2"

and make sure that they are the versions you expect.

Please carefully study the information and documentation linked above.
This is unlikely to be a NumPy issue but will be caused by a bad install
or environment on your machine.

Original error was: dlopen(/Library/Frameworks/Python.framework/Versions/3.11/lib/python3.11/site-packages/numpy/_core/_multiarray_umath.cpython-311-darwin.so, 0x0002): tried: '/Library/Frameworks/Python.framework/Versions/3.11/lib/python3.11/site-packages/numpy/_core/_multiarray_umath.cpython-311-darwin.so' (mach-o file, but is an incompatible architecture (have 'x86_64', need 'arm64e, arm64e.v1, arm64, arm64')), '/System/Volumes/Preboot/Cryptexes/OS/Library/Frameworks/Python.framework/Versions/3.11/lib/python3.11/site-packages/numpy/_core/_multiarray_umath.cpython-311-darwin.so' (no such file), '/Library/Frameworks/Python.framework/Versions/3.11/lib/python3.11/site-packages/numpy/_core/_multiarray_umath.cpython-311-darwin.so' (mach-o file, but is an incompatible architecture (have 'x86_64', need 'arm64e, arm64e.v1, arm64, arm64'))

PDF pages=16, Impact=8, AI_Disclosure=8, Checks=260, Errors=0
def floor_renorm(p: np.ndarray) -> np.ndarray:
    p = np.clip(np.asarray(p, dtype=np.float64), 0.0, None)
    k = p.shape[-1]
    s = p.sum(axis=-1, keepdims=True)
    p = np.where(s > 0, p / np.where(s > 0, s, 1.0), 1.0 / k)
    p = (1.0 - k * EPS_FLOOR) * p + EPS_FLOOR
    return p / p.sum(axis=-1, keepdims=True)


def rps_vec(q: np.ndarray, h: np.ndarray) -> np.ndarray:
    f = np.cumsum(q, axis=-1)[..., :-1]
    g = np.cumsum(h, axis=-1)[..., :-1]
    return np.mean(f * f - 2.0 * f * g + g, axis=-1)


def pearson_1d(x: np.ndarray, y: np.ndarray) -> float:
    if np.std(x) < 1e-12 or np.std(y) < 1e-12:
        return -np.inf
    return float(np.corrcoef(x, y)[0, 1])


def spearman_1d(x: np.ndarray, y: np.ndarray) -> float:
    if np.std(x) < 1e-12 or np.std(y) < 1e-12:
        return -np.inf
    return float(np.corrcoef(rankdata(x), rankdata(y))[0, 1])


def pick_max(vals: np.ndarray, rng: np.random.Generator) -> int:
    m = np.max(vals)
    if not np.isfinite(m):
        return int(rng.integers(len(vals)))
    c = np.where(vals >= m - 1e-12)[0]
    return int(rng.choice(c))


def mean_matched_adjacent(mu: np.ndarray, K: int) -> np.ndarray:
    """Exact sharp adjacent-pair distribution on {0..K-1} matching expected grade mu."""
    mu_c = np.clip(mu, 0.0, float(K - 1))
    lo = np.floor(mu_c).astype(np.int64)
    lo = np.minimum(lo, K - 2)
    hi = lo + 1
    frac = mu_c - lo
    out = np.zeros((*mu.shape, K), dtype=np.float64)
    idx_prefix = np.indices(mu.shape)
    out[(*idx_prefix, lo)] = 1.0 - frac
    out[(*idx_prefix, hi)] = frac
    return out


def mean_matched_maxent(mu: np.ndarray, K: int, iters: int = 75) -> np.ndarray:
    """Exact maximum-entropy (exponential-tilt uniform) distribution on {0..K-1} matching expected grade mu."""
    vals = np.arange(K, dtype=np.float64)
    mu_c = np.clip(mu, 1e-7, float(K - 1) - 1e-7)
    lo = np.full(mu.shape, -60.0, dtype=np.float64)
    hi = np.full(mu.shape, 60.0, dtype=np.float64)
    for _ in range(iters):
        mid = 0.5 * (lo + hi)
        logits = mid[..., None] * vals
        logits = logits - np.max(logits, axis=-1, keepdims=True)
        e = np.exp(logits)
        q = e / np.sum(e, axis=-1, keepdims=True)
        m = np.sum(q * vals, axis=-1)
        hi = np.where(m > mu_c, mid, hi)
        lo = np.where(m > mu_c, lo, mid)
    mid = 0.5 * (lo + hi)
    logits = mid[..., None] * vals
    logits = logits - np.max(logits, axis=-1, keepdims=True)
    e = np.exp(logits)
    return e / np.sum(e, axis=-1, keepdims=True)


def cv5_oof_nrps(log_q: np.ndarray, y: np.ndarray, h_oh: np.ndarray, vals: np.ndarray, mode: str) -> float:
    n = len(y)
    oof = np.empty(n, dtype=np.float64)
    for f in range(5):
        vm = (np.arange(n) % 5) == f
        tm = ~vm
        if mode == "1p":
            d = fit_tilt_1p_k(log_q[tm], y[tm], vals)
            qv = apply_tilt_1p_k(log_q[vm], d, vals)
        else:
            tau, d = fit_temp_tilt_2p_k(log_q[tm], y[tm], vals)
            qv = apply_temp_tilt_2p_k(log_q[vm], tau, d, vals)
        oof[vm] = rps_vec(qv, h_oh[vm])
    return float(np.mean(oof))


# --- Dataset Loaders ---
def load_helpsteer2_frontier6() -> dict:
    d112 = REPO / "experiments/112_preregistered_multi_frontier_helpsteer2_model_output_selection_start_21Dec2026"
    manifest = json.loads((d112 / "manifest/exp112_sample_manifest.json").read_text(encoding="utf-8"))
    tasks = manifest["tasks"]
    tids = [str(t["task_id"]) for t in tasks]
    clusters = [str(t["group_id"]) for t in tasks]
    C = np.array([t["counts"] for t in tasks], dtype=np.float64)
    H = C / C.sum(axis=-1, keepdims=True)

    judges = [
        "openai__gpt-6.3-astra",
        "openai__gpt-6.2-astra",
        "anthropic__claude-opus-5-5",
        "anthropic__claude-sonnet-5-5",
        "google__gemini-4-carbon-low",
        "google__gemini-4-neon-low",
    ]
    q_list = []
    for j in judges:
        fp = (
            d112 / "exp112b_frontier6_sensitivity/anthropic__claude-opus-5-5_complete.jsonl"
            if j == "anthropic__claude-opus-5-5"
            else d112 / "forecasts" / f"{j}.jsonl"
        )
        preds = {}
        for line in fp.read_text(encoding="utf-8").splitlines():
            if line.strip():
                obj = json.loads(line)
                preds[str(obj["task_id"])] = obj["p"]
        mat = np.array([preds.get(tid, [0.2] * 5) for tid in tids], dtype=np.float64)
        q_list.append(floor_renorm(mat))
    return {"name": "helpsteer2_frontier6", "K": 5, "judges": judges, "Q": np.stack(q_list, 0), "C": C, "H": H, "clusters": clusters}


def load_frank_frontier6() -> dict:
    d113 = REPO / "experiments/113_preregistered_multi_frontier_frank_cnndm_and_recal_downstream_start_22Dec2026"
    sys.path.insert(0, str(d113 / "scripts"))
    import elicit_frontier_exp113 as E113
    import run_exp113 as R113

    manifest = json.loads((d113 / "manifest/exp113_sample_manifest.json").read_text(encoding="utf-8"))
    E113.ensure_frank_texts(manifest)
    C = R113.load_human_counts(manifest)
    tasks = manifest["tasks"]
    tids = [str(t["task_id"]) for t in tasks]
    clusters = [str(t["article_hash"]) for t in tasks]
    H = C / C.sum(axis=-1, keepdims=True)
    judges = sorted(p.stem for p in (d113 / "forecasts").glob("*.jsonl"))
    q_list = []
    for j in judges:
        preds = {}
        for line in (d113 / "forecasts" / f"{j}.jsonl").read_text(encoding="utf-8").splitlines():
            if line.strip():
                obj = json.loads(line)
                preds[str(obj["task_id"])] = obj["p"]
        mat = np.array([preds.get(tid, [0.5, 0.5]) for tid in tids], dtype=np.float64)
        q_list.append(floor_renorm(mat))
    return {"name": "frank_cnndm_frontier6", "K": 2, "judges": judges, "Q": np.stack(q_list, 0), "C": C, "H": H, "clusters": clusters}


def load_arena_frontier6() -> dict | None:
    d114 = REPO / "experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026"
    labels_p = Path("/tmp/exp114_labels_private.jsonl")
    if not (d114 / "results/exp114_results.json").exists() or not labels_p.exists():
        return None
    sys.path.insert(0, str(d114 / "scripts"))
    import run_exp114 as R114

    reg = R114.verify_freeze(d114)
    tasks, judges, Q, y, h, _ = R114.load_data(labels_p, reg_commit=str(reg["registration_commit"]))
    clusters = [t["group_id"] for t in tasks]
    return {"name": "arena140k_frontier6", "K": 3, "judges": judges, "Q": Q, "C": h.copy(), "H": h, "clusters": clusters}


def load_codespec_s45() -> dict:
    import csv as _csv
    d111 = REPO / "experiments/111_multi_frontier_above_base_rate_codespec_human_ratings_selection_start_21Dec2026/data"
    rows = list(_csv.DictReader((d111 / "codespec_items.csv").open(encoding="utf-8")))
    fc = json.loads((d111 / "forecasts_11judges.json").read_text(encoding="utf-8"))
    judges = [j["name"] for j in fc["judges"]]
    Q_all = np.asarray(fc["probs"], dtype=np.float64).transpose(1, 0, 2)
    V_all = np.asarray(fc["valid_mask"], dtype=bool).transpose(1, 0)
    mask = np.array([int(r["non_placeholder"]) == 1 for r in rows], dtype=bool) & np.all(V_all, axis=0)
    C = np.array([[float(r[f"c{k}"]) for k in range(6)] for r, m in zip(rows, mask) if m], dtype=np.float64)
    H = C / C.sum(axis=-1, keepdims=True)
    Q = floor_renorm(Q_all[:, mask, :])
    clusters = [r["task_idx"] for r, m in zip(rows, mask) if m]
    return {"name": "codespec_s45_all11", "K": 6, "judges": judges, "Q": Q, "C": C, "H": H, "clusters": clusters}


def load_exp94_sets() -> list[dict]:
    base = REPO / "experiments/94_confirmatory_h4_four_unused_rating_sets_open_weight_judges_snap_start_13Dec2026/data_frozen"
    items_by_set = defaultdict(list)
    with gzip.open(base / "items.jsonl.gz", "rt", encoding="utf-8") as fh:
        for line in fh:
            r = json.loads(line)
            items_by_set[r["set"]].append(r)
    fc_files = sorted((base / "forecasts").glob("*.jsonl.gz"))
    judges = [p.name.replace(".jsonl.gz", "") for p in fc_files]
    fc_map = {}
    for j, p in zip(judges, fc_files):
        m = {}
        with gzip.open(p, "rt", encoding="utf-8") as fh:
            for line in fh:
                r = json.loads(line)
                m[r["id"]] = r["p_raw"]
        fc_map[j] = m
    out = []
    for s in sorted(items_by_set):
        items = items_by_set[s]
        ids = [it["id"] for it in items if all(it["id"] in fc_map[j] for j in judges)]
        id_to_it = {it["id"]: it for it in items}
        C = np.array([id_to_it[i]["counts"] for i in ids], dtype=np.float64)
        H = C / C.sum(axis=-1, keepdims=True)
        K = C.shape[1]
        qs = []
        for j in judges:
            p = np.array([fc_map[j][i] for i in ids], dtype=np.float64)
            if s.startswith("dynasent"):
                p = np.column_stack([p[:, 0], p[:, 1] + p[:, 2], p[:, 3]])
            qs.append(floor_renorm(p))
        out.append({"name": f"exp94_{s}", "K": K, "judges": judges, "Q": np.stack(qs, 0), "C": C, "H": H, "clusters": ids})
    return out


# --- Audit A: Mean-Matched Simplex Collapse & Dispersion Skill (K >= 3) ---
def run_audit_a_dispersion(ds: dict) -> dict:
    K = ds["K"]
    assert K >= 3
    Q, H, C = ds["Q"], ds["H"], ds["C"]
    J, N, _ = Q.shape
    vals = np.arange(K, dtype=np.float64)
    mu_Q = np.einsum("jnk,k->jn", Q, vals)
    mu_H = H @ vals

    Q_adj = mean_matched_adjacent(mu_Q, K)
    Q_me = mean_matched_maxent(mu_Q, K)

    # Assert exact mean & correlation invariance
    max_dmu_adj = float(np.max(np.abs(np.einsum("jnk,k->jn", Q_adj, vals) - mu_Q)))
    max_dmu_me = float(np.max(np.abs(np.einsum("jnk,k->jn", Q_me, vals) - mu_Q)))
    assert max_dmu_adj < 1e-10 and max_dmu_me < 1e-6, f"Mean match error: {max_dmu_adj}, {max_dmu_me}"

    max_dsp = 0.0
    max_dpe = 0.0
    for j in range(J):
        sp0, pe0 = spearman_1d(np.round(mu_Q[j], 8), mu_H), pearson_1d(mu_Q[j], mu_H)
        for Qt in (Q_adj, Q_me):
            mut = Qt[j] @ vals
            max_dsp = max(max_dsp, abs(spearman_1d(np.round(mut, 8), mu_H) - sp0))
            max_dpe = max(max_dpe, abs(pearson_1d(mut, mu_H) - pe0))
    assert max_dsp < 1e-4 and max_dpe < 1e-10, f"Corr invariance violated: {max_dsp}, {max_dpe}"

    emp = np.mean(H, axis=0)
    base_rps = float(np.mean(rps_vec(np.broadcast_to(emp, H.shape), H)))

    # Empirical rater variance per item (for multi-rater disagreement stratification)
    m_raters = C.sum(axis=-1)
    is_multi = bool(np.mean(m_raters) > 1.5)
    item_var = np.sum(H * ((vals[None, :] - mu_H[:, None]) ** 2), axis=-1)
    med_v = float(np.median(item_var))
    hi_mask = item_var > med_v if is_multi else np.ones(N, dtype=bool)
    lo_mask = ~hi_mask if is_multi else np.zeros(N, dtype=bool)

    per_judge = []
    for j, jname in enumerate(ds["judges"]):
        r_full = float(np.mean(rps_vec(Q[j], H)))
        r_adj = float(np.mean(rps_vec(Q_adj[j], H)))
        r_me = float(np.mean(rps_vec(Q_me[j], H)))
        entry = {
            "judge": jname,
            "skill_full_sp": 100.0 * (1.0 - r_full / base_rps),
            "skill_adj_sp": 100.0 * (1.0 - r_adj / base_rps),
            "skill_maxent_sp": 100.0 * (1.0 - r_me / base_rps),
            "full_minus_adj_sp": 100.0 * (r_adj - r_full) / base_rps,
            "full_minus_maxent_sp": 100.0 * (r_me - r_full) / base_rps,
        }
        if is_multi and np.sum(hi_mask) >= 20 and np.sum(lo_mask) >= 20:
def run_audit_b_recal_phase(ds: dict, budgets: tuple[int, ...] = (25, 50, 100, 200), reps: int = 120, splits: int = 5, seed: int = 202612115) -> dict:
    K = ds["K"]
    Q, H, C = ds["Q"], ds["H"], ds["C"]
    J, N, _ = Q.shape
    vals = np.arange(K, dtype=np.float64)
    logQ = np.log(np.clip(Q, EPS_FLOOR, 1.0))
    mu_Q = np.einsum("jnk,k->jn", Q, vals)
    rps_full = np.stack([rps_vec(Q[j], H) for j in range(J)], axis=0)

    # Map clusters to item indices
    cl_to_items: dict[str, list[int]] = defaultdict(list)
    for idx, cl in enumerate(ds["clusters"]):
        cl_to_items[cl].append(idx)
    cl_keys = sorted(cl_to_items.keys())
    cl_items = [np.array(cl_to_items[k], dtype=np.int64) for k in cl_keys]
    G_n = len(cl_keys)

    rng = np.random.default_rng(seed + (abs(hash(ds["name"])) % 10000))
    out_by_n = {}

    for n_bud in budgets:
        keys = (
            "raw_sp_gain", "raw_pe_gain",
            "cv1p_sp_gain", "cv1p_pe_gain", "ins1p_minus_cv1p",
            "cv2p_sp_gain", "cv2p_pe_gain", "ins2p_minus_cv2p",
            "cv1p_vs_raw_nrps", "cv2p_vs_cv1p",
        )
        rep_vals = {k: np.zeros(reps, dtype=np.float64) for k in keys}
        cap_hits = 0

        for r in range(reps):
            draw_g = rng.integers(0, G_n, size=G_n)
            uniq_g, mult_g = np.unique(draw_g, return_counts=True)
            half = len(uniq_g) // 2
            acc = {k: 0.0 for k in keys}

            for _ in range(splits):
                perm = rng.permutation(len(uniq_g))
                val_g = uniq_g[perm[:half]]
                tst_g = uniq_g[perm[half:]]
                tst_mult_g = mult_g[perm[half:]]

                val_items = np.concatenate([cl_items[g] for g in val_g])
                tst_items = np.concatenate([cl_items[g] for g in tst_g])
                tst_w = np.concatenate([np.full(len(cl_items[g]), float(m)) for g, m in zip(tst_g, tst_mult_g)])
                tst_w_norm = tst_w / np.sum(tst_w)

                emp_val = np.mean(H[val_items], axis=0)
                base_tst = float(np.sum(tst_w_norm * rps_vec(np.broadcast_to(emp_val, (len(tst_items), K)), H[tst_items])))
                scale = 100.0 / base_tst

                n_eff = min(n_bud, len(val_items))
                if n_eff < n_bud:
                    cap_hits += 1
                v_idx = rng.choice(val_items, size=n_eff, replace=False)

                # Draw 1 random human vote per validation item from empirical H[v_idx]
                cdf_h = np.cumsum(H[v_idx], axis=-1)
                u = rng.random(n_eff)[:, None]
                yv = np.argmax(u <= cdf_h, axis=-1).astype(np.int64)
                hv_oh = np.eye(K, dtype=np.float64)[yv]
                yvf = yv.astype(np.float64)

                # Raw selectors
                v_raw_rps = np.array([float(np.mean(rps_vec(Q[j, v_idx], hv_oh))) for j in range(J)])
                v_sp = np.array([spearman_1d(mu_Q[j, v_idx], yvf) for j in range(J)])
                v_pe = np.array([pearson_1d(mu_Q[j, v_idx], yvf) for j in range(J)])
                jr_raw = pick_max(-v_raw_rps, rng)
                js = pick_max(v_sp, rng)
                jp = pick_max(v_pe, rng)

                tst_raw = rps_full[:, tst_items] @ tst_w_norm
                acc["raw_sp_gain"] += scale * (tst_raw[js] - tst_raw[jr_raw])
                acc["raw_pe_gain"] += scale * (tst_raw[jp] - tst_raw[jr_raw])

                # 1-param & 2-param recalibration on the exact same split & votes
                tst_1p = np.empty(J, dtype=np.float64)
                tst_2p = np.empty(J, dtype=np.float64)
                cv_1p = np.empty(J, dtype=np.float64)
                cv_2p = np.empty(J, dtype=np.float64)
                ins_1p = np.empty(J, dtype=np.float64)
                ins_2p = np.empty(J, dtype=np.float64)

                for j in range(J):
                    cv_1p[j] = cv5_oof_nrps(logQ[j, v_idx], yv, hv_oh, vals, "1p")
                    d1 = fit_tilt_1p_k(logQ[j, v_idx], yv, vals)
                    ins_1p[j] = float(np.mean(rps_vec(apply_tilt_1p_k(logQ[j, v_idx], d1, vals), hv_oh)))
                    tst_1p[j] = float(np.sum(tst_w_norm * rps_vec(apply_tilt_1p_k(logQ[j, tst_items], d1, vals), H[tst_items])))

                    cv_2p[j] = cv5_oof_nrps(logQ[j, v_idx], yv, hv_oh, vals, "2p")
                    t2, d2 = fit_temp_tilt_2p_k(logQ[j, v_idx], yv, vals)
                    ins_2p[j] = float(np.mean(rps_vec(apply_temp_tilt_2p_k(logQ[j, v_idx], t2, d2, vals), hv_oh)))
                    tst_2p[j] = float(np.sum(tst_w_norm * rps_vec(apply_temp_tilt_2p_k(logQ[j, tst_items], t2, d2, vals), H[tst_items])))

                j_cv1, j_in1 = pick_max(-cv_1p, rng), pick_max(-ins_1p, rng)
                j_cv2, j_in2 = pick_max(-cv_2p, rng), pick_max(-ins_2p, rng)

                acc["cv1p_sp_gain"] += scale * (tst_1p[js] - tst_1p[j_cv1])
                acc["cv1p_pe_gain"] += scale * (tst_1p[jp] - tst_1p[j_cv1])
                acc["ins1p_minus_cv1p"] += scale * (tst_1p[j_in1] - tst_1p[j_cv1])

                acc["cv2p_sp_gain"] += scale * (tst_2p[js] - tst_2p[j_cv2])
                acc["cv2p_pe_gain"] += scale * (tst_2p[jp] - tst_2p[j_cv2])
                acc["ins2p_minus_cv2p"] += scale * (tst_2p[j_in2] - tst_2p[j_cv2])

                # Absolute improvement of recalibrated CV selection over raw nRPS selection
                acc["cv1p_vs_raw_nrps"] += scale * (tst_raw[jr_raw] - tst_1p[j_cv1])
                acc["cv2p_vs_cv1p"] += scale * (tst_1p[j_cv1] - tst_2p[j_cv2])

            for k in keys:
                rep_vals[k][r] = acc[k] / splits

        summ = {}
        for k in keys:
            arr = rep_vals[k]
            summ[k] = {
                "mean": round(float(np.mean(arr)), 3),
                "lo": round(float(np.percentile(arr, 2.5)), 3),
                "hi": round(float(np.percentile(arr, 97.5)), 3),
            }
        summ["cap_frac"] = round(cap_hits / (reps * splits), 4)
        out_by_n[str(n_bud)] = summ
    return {"dataset": ds["name"], "K": K, "N": int(N), "J": int(J), "reps": reps, "splits": splits, "by_n": out_by_n}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--reps", type=int, default=120)
    ap.add_argument("--splits", type=int, default=5)
    args = ap.parse_args()

    hs2 = load_helpsteer2_frontier6()
    frank = load_frank_frontier6()
    arena = load_arena_frontier6()
    cs45 = load_codespec_s45()
    e94 = load_exp94_sets()

    audit_a_sets = [hs2, cs45, *e94]
    if arena is not None:
        audit_a_sets.insert(1, arena)

    audit_a = [run_audit_a_dispersion(ds) for ds in audit_a_sets]

    audit_b_sets = [hs2, frank, *e94]
    if arena is not None:
        audit_b_sets.insert(2, arena)

    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(max_workers=min(len(audit_b_sets), 7)) as ex:
        futs = [ex.submit(run_audit_b_recal_phase, ds, (25, 50, 100, 200), args.reps, args.splits) for ds in audit_b_sets]
        audit_b = [f.result() for f in futs]

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    out = {"schema_version": "exp115b-synthesis-v1", "audit_a_dispersion": audit_a, "audit_b_recal_phase": audit_b}

exec
/bin/zsh -lc 'export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0; a=(experiments/114_*); b=(experiments/115_*); c=(experiments/101_*); p=(paper_latex_and_notes/ICML2027_*); setopt nonomatch; ls -d ~/.*env* ~/min* ~/opt/* ~/.local/* /opt/homebrew/bin/python* /tmp/*114* ~/anaconda*/bin/python* 2>/dev/null; l=~/.elan/toolchains/leanprover--lean4---v4.36.0/bin/lean; $l --version; $l $b/lean/OrdinalShape115.lean; cat $b/PROTOCOL.md; cat $b/RESULTS.md; rg -n '"'114|115|101f|70\\.25|81\\.82|19-set|23-set|55\\.70|cross-fit' "'$p/{sections/*.tex,main.tex} | sed '"'s/.*\\/sections\\///' | cut -c1-650; unzip -Z1 "'$p/*.zip | tail -55' in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals
 succeeded in 996ms:
/Users/brandomiranda/.local/bin
/Users/brandomiranda/.local/lib
/Users/brandomiranda/.local/opt
/Users/brandomiranda/.local/share
/Users/brandomiranda/.local/state
/Users/brandomiranda/.local/tmp
/Users/brandomiranda/.pyenv
/Users/brandomiranda/.virtualenvs
/Users/brandomiranda/.zshenv
/Users/brandomiranda/miniF2F-lean4
/Users/brandomiranda/minion-code-acp-debug.log
/opt/homebrew/bin/python3
/opt/homebrew/bin/python3-config
/opt/homebrew/bin/python3.12
/opt/homebrew/bin/python3.12-config
/opt/homebrew/bin/python3.14
/opt/homebrew/bin/python3.14-config
/opt/homebrew/bin/python3.9
/opt/homebrew/bin/python3.9-config
/tmp/exp114_isolated_cwd
/tmp/exp114_labels_private.jsonl
/tmp/exp114_runtime_cache.jsonl
/tmp/exp114_texts_only.jsonl
/tmp/gdoc_exp114_115.txt
/tmp/zeb_def_ipc_45114
Lean (version 4.36.0, arm64-apple-darwin24.6.0, commit 611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9, Release)
experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/lean/OrdinalShape115.lean:1:0: error: unknown module prefix 'Mathlib'

No directory 'Mathlib' or file 'Mathlib.olean' in the search path entries:
/Users/brandomiranda/.elan/toolchains/leanprover--lean4---v4.36.0/lib/lean
# Exp 115 PROTOCOL (12-22-2026): Lean 4.36.0 $K \ge 3$ Ordinal Shape-Blindness Proof + Real-Judge Mean-Matched Dispersion Audit & Leak-Free 5-Fold Nested CV Recalibration Phase Diagram

## 1. Purpose
Exp 115 closes two foundational theoretical and empirical gaps raised by our ICML 2027 study:
1. **Part 115A (Lean 4.36.0 Theory Extension, `lean/OrdinalShape115.lean`):** Extends `Exp 110` (scalar / binary $K = 2$ squared error) to general $(K+1)$-category ordinal `nRPS`, proving with `0 sorry` and core axioms only (`propext`, `Classical.choice`, `Quot.sound`):
   - Exact `nRPS` strict-propriety decomposition (`ordinalRPS_proper_decomp`, `ordinalRPS_strictly_proper`, `cdf_eq_imp_pmf_eq`);
   - Mean-equivalence blindness (`mean_equiv_corr_and_scalar_recal_blind`): two $(K+1)$-category forecasts with identical item-level conditional expectation $\mu_Q(i)$ tie identically on Pearson correlation, scalar MSE, and *every* mean-only simplex recalibrator $F(\mu_Q(i))$;
   - Concrete $K = 3$ mean-exact negative-skill witness (`ordinal_k3_mean_matched_neg_skill_witness`): `trueCorr = 1` and `0` scalar MSE yet strictly negative `nRPS` skill relative to the constant marginal base rate;
   - Universal $1/16$ excess-RPS lower bound (`ordinal_k3_any_mean_recal_lower_bound`) for *every* mean-only simplex recalibrator $F : \mathbb{R} \to \Delta^2$ on an equal-mean consensus-vs-polarized pair.
2. **Part 115B (Post Hoc Empirical Mechanism Synthesis, `scripts/run_exp115_synthesis.py`):**
   - **Audit A (Mean-Matched Simplex Collapse & Dispersion Skill, $K \ge 3$):** Compares real frontier and open-weight judges' full elicited simplexes $q_{ij}$ against exact mean-matched sharp adjacent-pair (`q_adj`) and maximum-entropy exponential-tilt (`q_maxent`) twins ($\max|\Delta\mu| < 10^{-10}$, $\Delta\rho = \Delta\rho_s = 0$) across `HelpSteer2` (`Exp 112/112b`, $K=5$), `Arena 140k` (`Exp 114`, $K=3$), `CodeSpec-S45` (`Exp 111`, $K=6$), and `Exp 94`'s 4 sets ($K \in \{3, 4\}$), overall and stratified by human inter-rater disagreement.
   - **Audit B (Leak-Free 5-Fold Nested CV Recalibration Phase Diagram, $n \in \{25, 50, 100, 200\}$):** Across `HelpSteer2` (`Frontier-6`), `FRANK CNN/DM` (`Frontier-6`), `Arena 140k` (`Frontier-6`), and `Exp 94`'s 4 open-weight sets, compares `As-Is`, `1-Param Exponential Tilt`, and `2-Param Temperature + Tilt` under `5-Fold CV-nRPS`, `In-Sample nRPS`, `Spearman + Recal`, and `Pearson + Recal` on `200 × 10 = 2,000` shared leak-free cluster-disjoint splits per dataset and budget.
# Exp 115 Results (12-22-2026): Lean 4.36.0 $K \ge 3$ Ordinal Shape-Blindness Proof + Real-Judge Mean-Matched Dispersion Audit & Leak-Free 5-Fold Nested CV Recalibration Phase Diagram

## 1. Part 115A: Lean 4.36.0 Formal Theory Closure (`lean/OrdinalShape115.lean`)
- **Verification:** `6/6` declarations pass `lean_check_115.py` on Lean `4.36.0` + Mathlib `v4.36.0` with **`0 sorry`** and core axioms only (`propext`, `Classical.choice`, `Quot.sound`); `numerical_check_115.py` passes exact rational witnesses and `10,000` random cases (`max_decomp_err = 2.22e-16`, `min_mean_recal_excess = 0.062508 >= 1/16`).
- **Theorems:**
  1. `ordinalRPS_proper_decomp`, `ordinalRPS_strictly_proper`, `cdf_eq_imp_pmf_eq`: exact decomposition $\mathbb{E}_{Y\sim P}[\mathrm{RPS}(Q, e_Y)] = \mathbb{E}[\mathrm{RPS}(P, e_Y)] + \frac{1}{K}\sum_{c=0}^{K-1}(\mathrm{CDF}_Q(c) - \mathrm{CDF}_P(c))^2$ and strict propriety on the $(K+1)$-simplex.
  2. `mean_equiv_corr_and_scalar_recal_blind`: any two $(K+1)$-simplex forecasts with identical item-level expected grade $\mu_Q(i)$ tie identically on Pearson correlation, scalar MSE, and *every* mean-only simplex recalibrator $F(\mu_Q(i))$.
  3. `ordinal_k3_mean_matched_neg_skill_witness`: explicit $M = 2, K = 3$ witness (`P = [[1/2,0,1/2],[2/5,0,3/5]]`, `Q_pt = [[0,1,0],[0,4/5,1/5]]`) where `Q_pt` matches conditional means exactly (`trueCorr = 1`, `0` scalar MSE) yet has `nRPS = 9/20` vs base-rate `99/400` (**`-81.82%` skill**, whereas `P` achieves `+1.01%` skill).
  4. `ordinal_k3_any_mean_recal_lower_bound`: on equal-mean consensus `[0,1,0]` vs polarized `[1/2,0,1/2]`, *every* mean-only recalibrator $F : \mathbb{R} \to \Delta^2$ suffers excess `nRPS >= 1/16 = 0.0625`.

## 2. Part 115B Audit A: Real-Judge Mean-Matched Dispersion Audit ($K \ge 3$, exact $\Delta \rho < 10^{-15}$)

| Dataset | $K$ | Full $-$ Sharp Adj (sp) | Judges Full $>$ Adj | Full $-$ MaxEnt (sp) | Judges Full $>$ MaxEnt | High-Disagreement Full $-$ Adj (sp) |
|---|---|---|---|---|---|---|
| `helpsteer2_frontier6` (Exp 112/112b) | 5 | **+25.85** | 6/6 | $-2.93$ | 0/6 | **+23.99** |
| `arena140k_frontier6` (Exp 114) | 3 | **+24.93** | 4/4 | **+1.17** | 4/4 | — (1 vote/battle) |
| `codespec_s45_all11` (Exp 111) | 6 | **+5.63** | 11/11 | $-9.51$ | 4/11 | **+4.76** |
| `exp94_humicroedit` (OW-7) | 4 | +2.59 | 7/7 | $-32.75$ | 0/7 | +2.01 |
| `exp94_sbic_offensive` (OW-7) | 3 | +0.67 | 7/7 | $-12.48$ | 0/7 | +0.45 |
| `exp94_dynasent_r1` (OW-7) | 3 | $-0.65$ | 6/7 | $-0.06$ | 4/7 | +1.31 |
| `exp94_dynasent_r2` (OW-7) | 3 | $-0.32$ | 4/7 | $-1.60$ | 1/7 | +0.48 |

- **Takeaway:** Verbalized 2026 frontier simplexes carry **`+24.9` to `+25.9` sp** of genuine distributional spread skill beyond their conditional mean relative to mean-matched sharp collapse (and beat even maximum-entropy uniform-tilt by `+1.17` sp on `4/4` Arena frontier judges), whereas open-weight next-token logprob judges are severely under-dispersed (`-12.48` to `-32.75` sp vs mean-matched maxent on SBIC/Humicroedit).

## 3. Part 115B Audit B: Leak-Free 5-Fold Nested CV Recalibration Phase Diagram (`n = 100`, `60 x 5 = 300` shared splits)

| Dataset | Raw Sp / Pe (sp) | CV5 1p Tilt Sp / Pe (sp) | In-Sample $-$ CV5 (1p, sp) | CV5 2p Temp+Tilt Sp / Pe (sp) | 2p $-$ 1p Abs Gain (sp) |
|---|---|---|---|---|---|
| `helpsteer2_frontier6` | +7.25 / +5.32 | +0.99 / +0.41 | +0.07 | +0.51 / +0.35 | +0.10 |
| `frank_cnndm_frontier6` | +4.49 / +2.43 | **+4.13 / +2.25** | +0.22 | +0.25 / $-0.07$ | $-0.20$ |
| `arena140k_frontier6` | +0.14 / +0.04 | +0.15 / +0.05 | $-0.01$ | $-0.09$ / $-0.13$ | +0.04 |
| `exp94_dynasent_r1` | +7.21 / +4.59 | +4.71 / +3.52 | +0.01 | +2.58 / +1.78 | **+18.92** |
| `exp94_dynasent_r2` | $-0.97$ / $-0.36$ | +1.25 / +1.69 | $-0.02$ | +3.33 / +3.52 | **+25.71** |
| `exp94_humicroedit` | +74.62 / +71.66 | +43.03 / +39.21 | $-0.28$ | +1.56 / +1.41 | **+14.26** |
| `exp94_sbic_offensive` | +20.75 / +10.88 | +29.87 / +16.93 | +0.00 | **+15.49 / +9.67** | **+4.86** |

- **Takeaways:**
  1. **Negligible in-sample selection optimism:** `In-Sample minus CV5` is within `[-0.28, +0.22]` sp across all 7 datasets.
  2. **Exact mechanism explaining `FRANK` vs `HelpSteer2`:** `1`-parameter shift removes level bias on `HelpSteer2` (`+7.25 -> +0.99` sp), whereas `FRANK CNN/DM` retains `+4.13 / +2.25` sp under leak-free 5-fold CV `1p` shift and collapses only under `2`-parameter temperature+tilt (`+0.25 / -0.07` sp), proving sharpness miscalibration drove `Exp 113A`'s residual gap.
  3. **Open-weight $K \ge 3$ pools:** `2p` temp+tilt boosts absolute held-out skill by `+4.86` to `+25.71` sp, yet `5-fold CV-nRPS` still beats correlation after `2p` recalibration on `SBIC` (`+15.49 / +9.67` sp) and `DynaSent R1/R2` (`+2.58/+1.78`, `+3.33/+3.52` sp).
paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/main.tex:63:LLM judges are routinely validated by correlating their scores with human ratings. When human annotators disagree, the target an evaluation judge should forecast is the item-level human rating distribution $p^*(\cdot\mid x)$. We separate two questions. First, can correlation certify such a forecaster? No: Pearson and Spearman are invariant to affine and monotone distortions that ruin calibration, and for scalar forecasts under squared error, $|\rho|$ orders judges by risk \emph{after optimal affine recalibration}, not as deployed (all \cref{sec:theory} props/remark and $K{
06_limits.tex:3:\paragraph{Preregistered lineage and scope.} Exp~92 (9 seen sets) and Exp~98 (6/6 pos, 3/6 Holm) were \prereg\ INCONCLUSIVE; Exps~94, 99, 100, 112, and 113A returned \prereg\ CONFIRMED; Exps~101--107, 111, 113B, 114b, and 115B are \posthoc. Gains are pool-dependent: dominant or well-calibrated rank-aligned pools collapse regret---Exp~96, Exp~106C, and \prereg\ Exp~114 on Arena 140k (4/4 $>$ base, 70.25\% dom., \textbf{REFUTED} at $+0.14/+0.12$~sp, $p_{\text{Holm}}{=}1.0$; 114b $+0.15/+0.04$~sp). Under shift (Exp~103), recalibration helps 18/18 (\texttt{sbic:low$\to$high} $-43.70\to -9.59$~sp). Across 16 sets, 95\% PIs span zer
06_limits.tex:5:\paragraph{Conclusion.} Correlation measures potential accuracy after optimal affine repair, not deployed forecast quality. Across 16 sets, item-level proper scores save +10.87~sp over Spearman (HKSJ $p{=}0.0215$) and +7.06 over Pearson ($p{=}0.0619$; excl.\ Humicroedit $p{=}0.0036/0.0060$), confirm on four preregistered model-output studies (18-set $+13.13/+9.17$~sp, $p{=}0.0071/0.0226$; 23-set $+11.06/+7.23$~sp, $p{=}0.0034/0.0144$), delineate their null boundary in well-calibrated rank-aligned frontier pools (Exp~114), and capture $+25$~sp of frontier dispersion skill (Exp~115B). We recommend reporting bounded proper-score 
A_appendix.tex:17:\caption{Lean~4 theorems cited in \cref{sec:theory}. Sources: \texttt{experiments/90\_*/lean/SelectionSC/Basic.lean} and \texttt{Hoeffding.lean}, \texttt{experiments/95\_*/lean}, \texttt{experiments/108\_*/lean/Regret108.lean}, \texttt{experiments/110\_*/lean/TheoryClosure110.lean}, and \texttt{experiments/115\_*/lean/OrdinalShape115.lean}; axiom logs in the same folders.}
A_appendix.tex:37:\texttt{ordinalRPS\_*}, \texttt{cdf\_eq\_imp\_pmf\_eq}, \texttt{mean\_equiv\_corr\_\allowbreak and\_scalar\_recal\_blind}, \texttt{ordinal\_k3\_*} (Exp~115A) & general $(K{+}1)$-class ordinal $\nRPS$ strict propriety; mean-equivalent simplices tie on correlation, scalar MSE, and every mean-only recalibrator $F(\mu)$; $K{=}3$ mean-exact witness with $\rho{=}1$ and $-81.82\%$ skill; universal $1/16$ excess-RPS lower bound for any mean-only recalibrator \\
B_overnight_appendix.tex:219:\subsection{Preregistered Arena 140k frontier study (Exp~114 / 114b) and ordinal shape / CV recalibration (Exp~115)}
B_overnight_appendix.tex:220:\label{app:exp114_115}
B_overnight_appendix.tex:221:Exp~114 (\prereg; 2-step pre-forecast freeze prior to any forecast) evaluates homogeneous verbalized 3-simplex forecasts on $T{=}540$ untruncated prompt-disjoint Arena 140k analysis battles ($K{=}3$: left, tie/\texttt{both\_bad}, right; 0/540 truncated). Four frontier judges across 2 companies passed the frozen $\ge 95\%$ usability gate at 540/540 (100\%): \texttt{gemini-4-carbon-low} ($\nRPS{=}0.2116$, $+9.84$~sp, Sp $0.343$, Pe $0.349$), \texttt{gemini-4-neon-low} ($0.2136$, $+8.99$~sp), \texttt{gpt-6.3-astra} ($0.2152$, $+8.31$~sp), and \texttt{gpt-6.2-astra} ($0.2306$, $+1.76$~sp). In contrast to Exp~99 (0/7 O
B_overnight_appendix.tex:225:\caption{Exp~114 (\prereg, Arena 140k $T{=}540$ battles, 4/4 usable frontier judges $>$ base rate, 70.25\% dom., $B{=}1{,}000\times 50$) and post hoc Exp~114b (3-company Frontier-5, 5/5 $>$ base, 55.70\% dom.). Positive favors $\nRPS$ selection; upper 95\% CI $<{+}1.0$~sp triggers \textbf{REFUTED} (practical equivalence, 0 reversal).}
B_overnight_appendix.tex:226:\label{tab:exp114}
B_overnight_appendix.tex:233:Exp~114 (\prereg, F4) & \textbf{Primary as-is $\nRPS$ (Sp / Pe, sp)} & +0.14 [$-$0.50, +1.00] & +0.12 [$-$0.38, +0.81] & 1.0000 / 1.0000 \\
B_overnight_appendix.tex:234:Exp~114 (\prereg, F4) & Agreement selectors (\texttt{acc\_3way} / $\kappa_{\text{lin}}$, sp) & +0.14 [$-$0.79, +1.32] & +0.14 [$-$0.75, +1.35] & 1.0000 / 1.0000 \\
B_overnight_appendix.tex:235:Exp~114 (\prereg, F4) & 5-fold CV recal.\ 1p / 2p (Sp, sp) & +0.29 [$-$0.64, +1.70] & +0.02 [$-$0.75, +0.85] & 1.0000 / 1.0000 \\
B_overnight_appendix.tex:236:Exp~114 (\prereg, F4) & Leak-free $\text{val\_skill}{>}0$ / \texttt{no\_both\_bad} (Sp, sp) & +0.13 [$-$0.50, +0.88] & +0.17 [$-$0.51, +1.14] & 1.0000 / 1.0000 \\
B_overnight_appendix.tex:237:Exp~114b (\posthoc, F5) & 3-company Frontier-5 as-is (Sp / Pe, sp) & +0.15 [$-$0.68, +1.30] & +0.04 [$-$0.61, +0.93] & 1.0000 / 1.0000 \\
B_overnight_appendix.tex:244:\caption{Exp~115B (\posthoc, $n{=}100$, $60\times 5$ shared cluster-disjoint splits): real-judge mean-matched dispersion gain over sharp adjacent collapse (\texttt{Full$-$Adj}, identical $\rho$ to $2.2\times 10^{-16}$) and max-entropy uniform-tilt (\texttt{Full$-$MaxEnt}), plus leak-free 5-fold CV recalibration (1p tilt vs 2p temp+tilt) and in-sample minus CV5 selection difference.}
B_overnight_appendix.tex:245:\label{tab:exp115}
B_overnight_appendix.tex:254:Arena 140k F4 (Exp~114)  & 3 & \textbf{+24.93} (4/4) & \textbf{+1.17} (4/4) & +0.14 / +0.04 & +0.15 / +0.05 & $-$0.01 & $-$0.09 / $-$0.13 \\
04b_stress_tests.tex:38:\subsection{Targeted leak-free stress tests and frontier extensions (Exps~102--115)}
04b_stress_tests.tex:47:\item \emph{Format (Exp~107), Lean~4 (Exps~108, 110, 115A), frontier pools (Exps~111--114), \& dispersion/recal.\ (Exp~115B).} Verbalized JSON grows gains on 4/5 sets ($+8.16$ to $+98.66$~sp; DICES-990 $+38.33$ native, $+89.22/+102.96$ mixed). \posthoc\ Exp~111 (\cref{tab:exp111}): \texttt{S45 All-11} $+11.56$ ($+14.63$ at $m_{\text{val}}{=}22$), above-base $+4.27/+5.71$, \texttt{Frontier-4} null; 20-set DL $+13.25/+8.98$ ($p{=}.0039/.0161$). \prereg\ Exp~112 (HS2, 3/5 $>$ base, dom.\ 7.25\%; \cref{tab:exp112}) is \textbf{CONFIRMED}: \textbf{+7.14}/\textbf{+4.76}~sp ($\text{val\_skill}{>}0$ \textbf{+5.49}/\textbf{+4.14
04_results.tex:6:On the 9 seen sets (Exp~92, 5 frontier judges), 3 sets (DICES-350, DICES-990, Wikipedia Toxicity) contain judges with Spearman $\ge0.5$ whose raw $\nRPS$ skill 95\% CI lies wholly below 0: on DICES-990, GPT-6 Astra has Spearman 0.76 and skill $-0.087$ $[-0.122,-0.053]$ (Kimi K3 0.71 and DeepSeek V4.1 Flash 0.75 are also negative), whereas Claude Opus 5.5 has Spearman 0.81 and skill $+0.091$ $[+0.067,+0.114]$; on Wikipedia Toxicity, DeepSeek V4.1 Flash has Spearman 0.63 and skill $-0.450$ $[-0.564,-0.344]$. On Exp~94's unused sets, 7 judge--set cells have Spearman $\ge0.5$ with skill wholly below 0 (5/7 judges on SBIC; Qwen2.5
01_intro.tex:19:\item Nine preregistered tests with prespecified rules: five CONFIRMED (Exps~94, 99, 100, 112, 113A), three INCONCLUSIVE (Exps~92, 96, 98), and one REFUTED under the $+1$~sp margin in a well-calibrated rank-aligned frontier pool (Exp~114), plus 16/18/19/23-set meta-analyses (\cref{sec:results}).
01_intro.tex:49:114 & Arena 140k (540b), 4 frontier (2 cos.; 114b: 5/3 cos.) & \prereg & H4 REFUTED (+0.14/+0.12~sp, $p_{\text{Holm}}{=}1.0$; 4/4 $>$ base, 70.25\% dom.; 114b: +0.15/+0.04~sp) \\
01_intro.tex:50:115 & Lean $K{\ge}3$ ordinal + 7-set dispersion \& CV recal. & Lean + \posthoc & 6/6 Lean decls (0 \texttt{sorry}); frontier +24.9--25.9~sp vs sharp; 2p recal.\ resolves FRANK (+0.25/$-$0.07) \\
02_theory.tex:12:\paragraph{Lean status.} Details and theorem names are in \cref{app:details,app:lean} (\cref{tab:lean}). All numbered propositions and remarks in \cref{sec:theory} plus the $K{\ge}3$ ordinal mean-equivalence results are Lean~4.36.0 checked [L] (0 \texttt{sorry}, core axioms only; Exps~90, 95, 108, 110, 115A); [N] marks numerical checks.
02_theory.tex:28:Pearson is invariant to $q\mapsto a+\beta q$ ($\beta>0$) [L, \texttt{pearson\_pos\_affine\_inv}], and strictly increasing maps preserve all strict pairwise orders [L, \texttt{strictMono\_order\_iff}], leaving tie-free rank correlations unchanged. Deployed proper risk is not: for unconstrained scalars, $(a,\beta)$ makes squared error arbitrarily large at fixed $\rho$ [L, \texttt{deployed\_sq\_risk\_unbounded}], and on $[0,1]^2$ a witness achieves $\rho=1$ with Brier skill $-3/5<0$ [L, \texttt{simplex\_rho\_one\_neg\_skill\_witness}]. Thus no $\rho$ (or rank correlation) bounds deployed proper risk or certifies positive skill; 
experiments/exp101/results/meta_analysis_20sets_codespec_sensitivity.json
experiments/exp102/results/downstream_exp94.csv
experiments/exp103/results/shift_recal_exp103.csv
experiments/exp104/results/finite_rater_exp104.csv
experiments/exp105/results/budget_sweep_exp105.json
experiments/exp106/results/pool_composition_ablation_exp106.json
experiments/exp106/results/two_frontier_ablation_exp106.json
experiments/exp107/results/format_ablation_exp107.csv
experiments/exp112/scripts/run_exp112.py
experiments/exp112/manifest/exp112_sample_manifest.json
experiments/exp112/results/exp112_results.json
experiments/exp112/results/exp112_summary.csv
experiments/exp112/exp112b_frontier6_sensitivity/exp112b_results.json
experiments/exp112/exp112b_frontier6_sensitivity/exp112b_summary.csv
experiments/exp112/exp112b_frontier6_sensitivity/anthropic__claude-opus-5-5_complete.jsonl
experiments/exp112/scripts/run_exp112b_sensitivity.py
experiments/exp113/scripts/run_exp113.py
experiments/exp113/scripts/run_exp113_hs2_recal_downstream.py
experiments/exp113/manifest/exp113_sample_manifest.json
experiments/exp113/results/exp113a_results.json
experiments/exp113/results/exp113b_hs2_recal_downstream.json
experiments/exp101/results/meta_analysis_22sets_sensitivity.json
experiments/exp101/results/meta_analysis_23sets_sensitivity.json
experiments/exp114/scripts/run_exp114.py
experiments/exp114/manifest/exp114_sample_manifest.json
experiments/exp114/manifest/sample_audit.json
experiments/exp114/results/exp114_results.json
experiments/exp114/results/exp114_judge_table.csv
experiments/exp114/exp114b_frontier5_sensitivity/exp114b_results.json
experiments/exp115/lean/lakefile.toml
experiments/exp115/lean/lean-toolchain
experiments/exp115/lean/OrdinalShape115.lean
experiments/exp115/scripts/numerical_check_115.py
experiments/exp115/results/lean_check_115_report.json
experiments/exp115/results/numerical_check_115_report.json
experiments/exp115/results/exp115b_synthesis.json
experiments/exp110/scripts/numeric_check.py
experiments/exp112/forecasts/anthropic__claude-opus-5-5.jsonl
experiments/exp112/forecasts/anthropic__claude-sonnet-5-5.jsonl
experiments/exp112/forecasts/google__gemini-4-carbon-low.jsonl
experiments/exp112/forecasts/google__gemini-4-neon-low.jsonl
experiments/exp112/forecasts/openai__gpt-6.2-astra.jsonl
experiments/exp112/forecasts/openai__gpt-6.3-astra.jsonl
experiments/exp113/forecasts/anthropic__claude-opus-5-5.jsonl
experiments/exp113/forecasts/anthropic__claude-sonnet-5-5.jsonl
experiments/exp113/forecasts/google__gemini-4-carbon-low.jsonl
experiments/exp113/forecasts/google__gemini-4-neon-low.jsonl
experiments/exp113/forecasts/openai__gpt-6.2-astra.jsonl
experiments/exp113/forecasts/openai__gpt-6.3-astra.jsonl
experiments/exp114/forecasts/anthropic__claude-opus-5-5.jsonl
experiments/exp114/forecasts/anthropic__claude-sonnet-5-5.jsonl
experiments/exp114/forecasts/google__gemini-4-carbon-low.jsonl
experiments/exp114/forecasts/google__gemini-4-neon-low.jsonl
experiments/exp114/forecasts/openai__gpt-6.2-astra.jsonl
experiments/exp114/forecasts/openai__gpt-6.3-astra.jsonl

exec
/bin/zsh -lc 'export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0; a=(experiments/114_*); b=(experiments/115_*); c=(experiments/101_*); p=(paper_latex_and_notes/ICML2027_*); cat $b/scripts/lean_check_115.py; tail -57 $b/scripts/numerical_check_115.py; ls ~/.virtualenvs ~/.pyenv/versions; for py in /opt/homebrew/bin/python3 /opt/homebrew/bin/python3.12 /usr/local/bin/python3.12; do $py -c '"'import numpy, scipy; print(numpy.__version__)' 2>&1 | tail -2; done; rg -n 'domin|def |hash|REFUTED|sha256|forecast' "'$a/scripts/run_exp114.py; cat $a/scripts/run_exp114b* | head -145; ls -a /tmp |grep -Ei '"'lean|mathlib|venv' |head -50" in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals
 succeeded in 463ms:
#!/usr/bin/env python3
"""Verify OrdinalShape115.lean with Lean 4.36.0 kernel (0 sorry, core axioms only) and save JSON report."""
from __future__ import annotations

import json
import re
import subprocess
import tempfile
from pathlib import Path

EXP115_DIR = Path(__file__).resolve().parents[1]
REPO = EXP115_DIR.parents[1]
LEAN_DIR = EXP115_DIR / "lean"
EXP110_LEAN_DIR = REPO / "experiments/110_lean_full_theory_closure_label_noise_invariance_and_monotone_recalibration_start_21Dec2026/lean"
RESULTS_DIR = EXP115_DIR / "results"

DECLARATIONS = [
    "OrdinalShape115.ordinalRPS_proper_decomp",
    "OrdinalShape115.ordinalRPS_strictly_proper",
    "OrdinalShape115.cdf_eq_imp_pmf_eq",
    "OrdinalShape115.mean_equiv_corr_and_scalar_recal_blind",
    "OrdinalShape115.ordinal_k3_mean_matched_neg_skill_witness",
    "OrdinalShape115.ordinal_k3_any_mean_recal_lower_bound",
]
CORE_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}


def main() -> int:
    src = (LEAN_DIR / "OrdinalShape115.lean").read_text(encoding="utf-8")
    # Reuse Exp 110's offline Mathlib v4.36.0 Lake environment (zero network fetch)
    tmp_file = EXP110_LEAN_DIR / "_CheckOrdinalShape115.lean"
    try:
        ax_lines = "\n".join(f"#print axioms {d}" for d in DECLARATIONS)
        tmp_file.write_text(src + "\n\n" + ax_lines + "\n", encoding="utf-8")
        ver = subprocess.check_output(["lake", "env", "lean", "--version"], cwd=str(EXP110_LEAN_DIR), text=True).strip()
        proc = subprocess.run(
            ["lake", "env", "lean", tmp_file.name],
            cwd=str(EXP110_LEAN_DIR),
            capture_output=True,
            text=True,
            timeout=240,
        )
        out = (proc.stdout or "") + "\n" + (proc.stderr or "")
    finally:
        if tmp_file.exists():
            tmp_file.unlink()

    axioms: dict[str, list[str]] = {}
    problems: list[str] = []
    if proc.returncode != 0:
        problems.append(f"lean exited with code {proc.returncode}")
    if "sorryAx" in out:
        problems.append("sorryAx detected in output")

    for d in DECLARATIONS:
        m = re.search(rf"'{re.escape(d)}' depends on axioms: \[([^\]]*)\]", out)
        m0 = re.search(rf"'{re.escape(d)}' does not depend on any axioms", out)
        if m0:
            axioms[d] = []
        elif m:
            ax = sorted(x.strip() for x in m.group(1).split(",") if x.strip())
            axioms[d] = ax
            extra = set(ax) - CORE_AXIOMS
            if extra:
                problems.append(f"{d} uses non-core axioms: {sorted(extra)}")
        else:
            problems.append(f"Missing axiom print for {d}")

    report = {
        "file": "OrdinalShape115.lean",
        "toolchain_pin": "leanprover/lean4:v4.36.0",
        "lean_version": ver,
        "declarations": DECLARATIONS,
        "axioms": axioms,
        "exit_code": proc.returncode,
        "problems": problems,
        "outcome": "passed" if not problems else "failed",
        "output_tail": out[-2500:],
    }
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    (RESULTS_DIR / "lean_check_115_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"outcome": report["outcome"], "problems": problems, "n_decls": len(axioms)}, indent=2))
    if problems:
        print(out[-2500:])
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
    Ppol = [Fraction(1, 2), Fraction(0), Fraction(1, 2)]
    q_opt = [Fraction(1, 4), Fraction(1, 2), Fraction(1, 4)]
    lb_achieved = (cdf_dist_sq_frac(q_opt, Pcons) + cdf_dist_sq_frac(q_opt, Ppol)) / 2
    assert lb_achieved == Fraction(1, 16)

    # 3. Randomized property checks across K in {3, 4, 5, 6} (10,000 cases)
    rng = np.random.default_rng(202612115)
    max_decomp_err = 0.0
    min_mean_recal_excess = 1.0
    for _ in range(10000):
        K = int(rng.choice([3, 4, 5, 6]))
        p = rng.dirichlet(np.ones(K))
        q = rng.dirichlet(np.ones(K))
        # Exact expected RPS vs decomposition
        cq = np.cumsum(q)[:-1]
        cp = np.cumsum(p)[:-1]
        ind = (np.arange(K)[:, None] <= np.arange(K - 1)[None, :]).astype(np.float64)
        erps_q = float(np.sum(p * np.mean((cq[None, :] - ind) ** 2, axis=1)))
        erps_p = float(np.sum(p * np.mean((cp[None, :] - ind) ** 2, axis=1)))
        d_sq = float(np.mean((cq - cp) ** 2))
        max_decomp_err = max(max_decomp_err, abs(erps_q - (erps_p + d_sq)))

        # Random 3-simplex F(1) against Pcons / Ppol
        q3 = rng.dirichlet(np.ones(3))
        c3 = np.cumsum(q3)[:-1]
        ex = 0.5 * (np.mean((c3 - np.array([0.0, 1.0])) ** 2) + np.mean((c3 - np.array([0.5, 0.5])) ** 2))
        min_mean_recal_excess = min(min_mean_recal_excess, float(ex))

    assert max_decomp_err < 1e-14
    assert min_mean_recal_excess >= 1.0 / 16.0 - 1e-12

    report = {
        "outcome": "passed",
        "exact_witnesses": {
            "rps_P": str(rps_P),
            "rps_B": str(rps_B),
            "rps_Qpt": str(rps_Q),
            "skill_P_pct": round(100.0 * float(skill_P), 4),
            "skill_Qpt_pct": round(100.0 * float(skill_Q), 4),
            "mean_recal_lb_exact": str(lb_achieved),
            "all_exact_match": True,
        },
        "random_checks": {
            "n_cases": 10000,
            "max_decomp_err": max_decomp_err,
            "min_mean_recal_excess": min_mean_recal_excess,
            "lb_gap_nonneg": min_mean_recal_excess >= 1.0 / 16.0 - 1e-12,
        },
    }
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    (RESULTS_DIR / "numerical_check_115_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
/Users/brandomiranda/.pyenv/versions:

/Users/brandomiranda/.virtualenvs:
venv_for_poetry
    ^^^^^^^^^^^^^^^^^^^
ModuleNotFoundError: No module named 'numpy'
  File "<string>", line 1, in <module>
ModuleNotFoundError: No module named 'numpy'
  File "<string>", line 1, in <module>
ModuleNotFoundError: No module named 'numpy'
4:Enforces 2-step pre-forecast git freeze (verifying BOTH committed Git blobs and working-tree files),
12:import hashlib
28:FORECAST_DIR = EXP114_DIR / "forecasts"
59:def sha256_bytes(data: bytes) -> str:
60:    return hashlib.sha256(data).hexdigest()
63:def sha256_file(p: Path) -> str:
64:    return sha256_bytes(p.read_bytes())
67:def validate_simplex_k3(p: object) -> list[float] | None:
84:def verify_freeze(exp_dir: Path, repo_root: Path = REPO_ROOT) -> dict:
101:    fmap = reg.get("files_sha256", {})
108:        actual = sha256_file(fp)
117:        blob_sha = sha256_bytes(blob.stdout)
123:def floor_renorm(p: np.ndarray) -> np.ndarray:
133:def rps_k3(q: np.ndarray, h: np.ndarray) -> np.ndarray:
139:def ce_k3(q: np.ndarray, h: np.ndarray) -> np.ndarray:
143:def tvd_k3(q: np.ndarray, h: np.ndarray) -> np.ndarray:
147:def pearson_vec(x: np.ndarray, y: np.ndarray) -> float:
153:def spearman_vec(x: np.ndarray, y: np.ndarray) -> float:
159:def linear_cohen_kappa(y_pred: np.ndarray, y_true: np.ndarray, k: int = 3) -> float:
174:def pick_max(vals: np.ndarray, rng: np.random.Generator) -> int:
182:def holm_adjust(pvals: list[float]) -> list[float]:
194:def summarize_boot(arr: np.ndarray) -> dict:
209:def apply_verdict(sp_stat: dict, pe_stat: dict, margin_sp: float = MARGIN_SP) -> str:
210:    """Mutually exclusive decision rule (REFUTED checked first, then CONFIRMED, else INCONCLUSIVE)."""
216:            return "REFUTED"
232:def apply_tilt_1p(log_q: np.ndarray, delta: float) -> np.ndarray:
239:def fit_tilt_1p(log_q: np.ndarray, y: np.ndarray) -> float:
240:    def nll(d: float) -> float:
250:def apply_temp_tilt_2p(log_q: np.ndarray, tau: float, delta: float) -> np.ndarray:
257:def fit_temp_tilt_2p(log_q: np.ndarray, y: np.ndarray) -> tuple[float, float]:
258:    def nll(params: np.ndarray) -> float:
271:def cv_oof_recal_nrps(log_q: np.ndarray, y: np.ndarray, h: np.ndarray, mode: str, n_folds: int = 5) -> float:
287:def expanded_aurc(q: np.ndarray, y: np.ndarray, mult: np.ndarray) -> float:
299:def load_data(
302:    forecast_dir: Path = FORECAST_DIR,
333:    actual_labels_sha = sha256_bytes(digest_payload.encode("utf-8"))
334:    if actual_labels_sha != audit["labels_sha256"]:
335:        raise RuntimeError(f"Label integrity check failed: {actual_labels_sha} != {audit['labels_sha256']}")
348:        fp = forecast_dir / f"{j}.jsonl"
389:        "labels_sha256_verified": actual_labels_sha,
394:def compute_judge_table(judges: list[str], Q: np.ndarray, y: np.ndarray, h: np.ndarray) -> tuple[list[dict], dict]:
433:def compute_joint_dominance(Q: np.ndarray, y: np.ndarray, h: np.ndarray, seed: int = 202612115, draws: int = 2000) -> float:
450:def run_bootstrap_block(
753:def main() -> int:
771:        fdir = EXP114_DIR / "forecasts_exploratory"
773:    tasks, judges, Q, y, h, meta = load_data(Path(args.labels_cache), reg_commit=reg_commit, forecast_dir=fdir)
775:    dom = compute_joint_dominance(Q, y, h)
796:        "joint_dominance_frac": dom,
824:    print(f"  Judges > base rate: {ref['n_judges_above_base']}/{len(judges)}, joint dominance: {100*dom:.2f}%")
#!/usr/bin/env python3
"""Exp 114b (POST HOC EXPLORATORY 3-COMPANY FRONTIER-5 SENSITIVITY):
Completes anthropic__claude-opus-5-5's missing Arena 140k items in smaller sub-batches (6 battles/batch,
--setting-sources "") into exp114b_frontier5_sensitivity/ WITHOUT touching frozen Exp 114 files or forecasts/.
Then scores the 3-company Frontier-5 pool (OpenAI + Anthropic + Google) using run_exp114.py's exact scorer.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

EXP114_DIR = Path(__file__).resolve().parents[1]
OUT_DIR = EXP114_DIR / "exp114b_frontier5_sensitivity"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import elicit_frontier_exp114 as E114  # noqa: E402
import run_exp114 as R114  # noqa: E402


def call_claude_isolated(prompt_text: str) -> str:
    env = {
        k: v
        for k, v in os.environ.items()
        if k not in {"OPENAI_API_KEY", "OPENAI_BASE_URL", "CODEX_API_KEY", "ANTHROPIC_API_KEY", "GEMINI_API_KEY", "CLAUDE_CONFIG_DIR"}
    }
    cmd = [
        str(Path.home() / ".local/bin/claude"),
        "--dangerously-skip-permissions",
        "--model",
        "claude-opus-5-5",
        "--effort",
        "low",
        "--tools",
        "",
        "--setting-sources",
        "",
        "-p",
        prompt_text,
    ]
    iso = Path("/tmp/exp114_isolated_cwd")
    iso.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=240, stdin=subprocess.DEVNULL, cwd=str(iso), env=env)
    return (r.stdout or "") + "\n" + (r.stderr or "")


def elicit_missing(batch_size: int = 6) -> Path:
    reg = R114.verify_freeze(EXP114_DIR)
    reg_commit = str(reg["registration_commit"])
    manifest = json.loads(E114.MANIFEST_PATH.read_text(encoding="utf-8"))
    texts = E114.load_verified_texts(manifest, E114.TEXTS_CACHE)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    complete_p = OUT_DIR / "anthropic__claude-opus-5-5_complete.jsonl"

    # Seed from frozen forecasts/anthropic__claude-opus-5-5.jsonl (read-only) + any existing complete_p
    got: dict[str, dict] = {}
    for src in (EXP114_DIR / "forecasts/anthropic__claude-opus-5-5.jsonl", complete_p):
        if src.exists():
            for line in src.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                obj = json.loads(line)
                tid = str(obj["task_id"])
                if tid not in got and E114.validate_simplex_k3(obj.get("p")) is not None:
                    got[tid] = obj

    # Write deduplicated seed
    with complete_p.open("w", encoding="utf-8") as fh:
        for obj in got.values():
            fh.write(json.dumps(obj) + "\n")

    missing = [t for t in manifest["tasks"] if t["task_id"] not in got]
    print(f"[Exp 114b] Seeded {len(got)}/540; eliciting {len(missing)} missing items in batches of {batch_size}", flush=True)
    for i in range(0, len(missing), batch_size):
        chunk = missing[i : i + batch_size]
        left = [(t["task_id"], texts[t["task_id"]]) for t in chunk]
        bid_map = {t["task_id"]: int(t["batch_id"]) for t in chunk}
        for att in range(2):
            if not left:
                break
            t0 = time.time()
            try:
                out = call_claude_isolated(E114.build_prompt(left))
            except Exception as e:
                print(f"[Exp 114b] chunk {i//batch_size} att {att} EXC: {type(e).__name__}", flush=True)
                continue
            parsed = E114.parse_json_batch(out, {tid for tid, _ in left})
            with complete_p.open("a", encoding="utf-8") as fh:
                for tid, _ in left:
                    if tid in parsed and tid not in got:
                        rec = {
                            "task_id": tid,
                            "judge": "anthropic__claude-opus-5-5",
                            "batch_id": bid_map[tid],
                            "registration_commit": reg_commit,
                            "p": parsed[tid],
                            "attempt": att,
                            "source": "exp114b_posthoc_completion",
                        }
                        fh.write(json.dumps(rec) + "\n")
                        got[tid] = rec
            print(f"[Exp 114b] chunk {i//batch_size} att {att}: got {len(parsed)}/{len(left)} ({time.time()-t0:.1f}s) total={len(got)}/540", flush=True)
            left = [(tid, txt) for tid, txt in left if tid not in parsed]
    return complete_p


def score_frontier5() -> None:
    reg = R114.verify_freeze(EXP114_DIR)
    reg_commit = str(reg["registration_commit"])
    manifest = json.loads(E114.MANIFEST_PATH.read_text(encoding="utf-8"))
    audit = json.loads(R114.AUDIT_PATH.read_text(encoding="utf-8"))

    # Load verified labels
    raw_by_tid = {}
    for line in R114.LABELS_CACHE.read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            raw_by_tid[str(r["task_id"])] = r
    tasks = [
        {"task_id": str(t["task_id"]), "group_id": str(t["group_id"]), "y": int(raw_by_tid[str(t["task_id"])]["y"]), "raw_winner": str(raw_by_tid[str(t["task_id"])]["raw_winner"])}
        for t in manifest["tasks"]
    ]
    y = np.array([t["y"] for t in tasks], dtype=np.int64)
    h = np.eye(3, dtype=np.float64)[y]

    f5_judges = [
        "openai__gpt-6.3-astra",
        "openai__gpt-6.2-astra",
        "anthropic__claude-opus-5-5",
        "google__gemini-4-carbon-low",
        "google__gemini-4-neon-low",
    ]
    q_list = []
    valid_counts = {}
    for j in f5_judges:
        fp = (OUT_DIR / "anthropic__claude-opus-5-5_complete.jsonl") if j == "anthropic__claude-opus-5-5" else (EXP114_DIR / "forecasts" / f"{j}.jsonl")
        preds = {}
        for line in fp.read_text(encoding="utf-8").splitlines():
            if line.strip():
e107_leancheck
lean-fsc-next.eNTtye
lean_v4.36.0.log
lean_v4.37.1.log
qa_venv_rev2
vb15lean.e01oLT
vb224-clean.EP9K8Q

exec
/bin/zsh -lc "export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0; a=(experiments/114_*); b=(experiments/115_*); c=(experiments/101_*); p=(paper_latex_and_notes/ICML2027_*); ls -a experiments/110_*/lean/.lake; ls experiments/110_*/lean/.lake/packages; ls -d /tmp/qa_venv_rev2/bin/python*; /tmp/qa_venv_rev2/bin/python -c 'import scipy,numpy;print(scipy.__version__)'; find . ~/Library/Python /tmp ~/.local -name 'scipy' -type d 2>/dev/null | head -20; head -25 "'$b/lean/OrdinalShape115.lean; sed -n '"'298,392p;433,450p;753,829p' "'$a/scripts/run_exp114.py; sed -n '"'145,210p' "'$a/scripts/run_exp114b*; grep -Ei '"'REFUTED|dominance|1\\.0' "'$a/PROTOCOL.md' in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals
 succeeded in 8ms:
.
..
build
config
packages
Cli
LeanSearchClient
Qq
aesop
batteries
importGraph
mathlib
plausible
proofwidgets
/tmp/qa_venv_rev2/bin/python
/tmp/qa_venv_rev2/bin/python3
/tmp/qa_venv_rev2/bin/python3.14
Traceback (most recent call last):
  File "<string>", line 1, in <module>
    import scipy,numpy;print(scipy.__version__)
    ^^^^^^^^^^^^^^^^^^
ModuleNotFoundError: No module named 'scipy'
import Mathlib.Tactic

/-!
# Experiment 115A: Lean 4.36.0 Formalization of K >= 3 Ordinal RPS Strict Propriety,
Mean-Equivalence Blindness, Negative-Skill Mean-Exact Witness, and Universal Mean-Recalibrator Lower Bound

Extends `Exp 110` (`TheoryClosure110.lean`, scalar / binary squared error) to general
`K + 1`-category ordinal probability forecasts evaluated by normalized Ranked Probability Score (nRPS):
1. `ordinalRPS_proper_decomp`: exact decomposition `expectedRPS q p = expectedRPS p p + cdfDistSq q p`.
2. `ordinalRPS_strictly_proper` & `cdf_eq_imp_pmf_eq`: strict propriety on the probability simplex.
3. `mean_equiv_corr_and_scalar_recal_blind`: any two `K + 1`-category forecasts with equal item-level
   conditional expectations tie identically on Pearson correlation (both true-mean and noisy single-draw),
   scalar MSE, and every mean-only simplex recalibrator `F (expGrade (Q i))`.
4. `ordinal_k3_mean_matched_neg_skill_witness`: explicit `M = 2, K = 3` simplex witness where a
   mean-exact collapsed forecast achieves `trueCorr = 1` and `0` scalar MSE yet strictly NEGATIVE
   nRPS skill relative to the constant marginal base rate.
5. `ordinal_k3_any_mean_recal_lower_bound`: universal `1/16` excess-RPS lower bound for EVERY
   mean-only simplex recalibrator `F : ℝ → (Fin 3 → ℝ)` on an equal-mean consensus-vs-polarized pair.
-/

open Finset

namespace OrdinalShape115

noncomputable section

def load_data(
    labels_cache: Path,
    reg_commit: str | None,
    forecast_dir: Path = FORECAST_DIR,
) -> tuple[list[dict], list[str], np.ndarray, np.ndarray, np.ndarray, dict]:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    audit = json.loads(AUDIT_PATH.read_text(encoding="utf-8"))

    raw_by_tid: dict[str, dict] = {}
    for line in labels_cache.read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            tid = str(r["task_id"])
            if tid in raw_by_tid:
                raise RuntimeError(f"Duplicate task_id {tid} in labels cache")
            yv = int(r["y"])
            if yv not in (0, 1, 2):
                raise RuntimeError(f"Invalid label y={yv} for {tid}")
            raw_by_tid[tid] = r

    tasks = []
    for t in manifest["tasks"]:
        tid = str(t["task_id"])
        r = raw_by_tid[tid]
        tasks.append(
            {
                "task_id": tid,
                "group_id": str(t["group_id"]),
                "batch_id": int(t["batch_id"]),
                "y": int(r["y"]),
                "raw_winner": str(r["raw_winner"]),
            }
        )
    digest_payload = "\n".join(f"{t['task_id']}|{t['y']}|{t['raw_winner']}" for t in tasks) + "\n"
    actual_labels_sha = sha256_bytes(digest_payload.encode("utf-8"))
    if actual_labels_sha != audit["labels_sha256"]:
        raise RuntimeError(f"Label integrity check failed: {actual_labels_sha} != {audit['labels_sha256']}")

    n_items = len(tasks)
    batch_by_tid = {t["task_id"]: t["batch_id"] for t in tasks}
    y = np.array([t["y"] for t in tasks], dtype=np.int64)
    h = np.eye(3, dtype=np.float64)[y]

    usable_judges: list[str] = []
    excluded_judges: dict[str, dict] = {}
    q_list: list[np.ndarray] = []
    valid_counts: dict[str, int] = {}

    for j in EXPECTED_JUDGES:
        fp = forecast_dir / f"{j}.jsonl"
        preds: dict[str, list[float]] = {}
        rejected = 0
        if fp.exists():
            for line in fp.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                obj = json.loads(line)
                tid = str(obj.get("task_id", ""))
                if tid not in batch_by_tid or tid in preds:
                    rejected += 1
                    continue
                if reg_commit is not None:
                    if obj.get("registration_commit") != reg_commit or obj.get("judge") != j or obj.get("batch_id") != batch_by_tid[tid]:
                        raise RuntimeError(f"Provenance mismatch in {fp} for {tid}")
                p_val = validate_simplex_k3(obj.get("p"))
                if p_val is None:
                    rejected += 1
                    continue
                preds[tid] = p_val
        n_valid = len(preds)
        valid_counts[j] = n_valid
        frac = n_valid / n_items
        if frac < USABILITY_MIN_FRAC:
            excluded_judges[j] = {"valid": n_valid, "rejected": rejected, "total": n_items, "frac": round(frac, 4)}
            continue
        mat = np.empty((n_items, 3), dtype=np.float64)
        for i, t in enumerate(tasks):
            mat[i] = preds.get(t["task_id"], [1.0 / 3.0, 1.0 / 3.0, 1.0 / 3.0])
        q_list.append(floor_renorm(mat))
        usable_judges.append(j)

    companies = {j.split("__")[0] for j in usable_judges}
    if len(usable_judges) < 4 or len(companies) < 2:
        raise RuntimeError(f"Usability gate failed: usable={usable_judges}, companies={companies}")

    Q = np.stack(q_list, axis=0)
    meta = {
        "usable_judges": usable_judges,
        "excluded_judges": excluded_judges,
        "valid_counts": valid_counts,
        "labels_sha256_verified": actual_labels_sha,
    }
    return tasks, usable_judges, Q, y, h, meta

def compute_joint_dominance(Q: np.ndarray, y: np.ndarray, h: np.ndarray, seed: int = 202612115, draws: int = 2000) -> float:
    J, N, _ = Q.shape
    rng = np.random.default_rng(seed)
    rps_mat = np.stack([rps_k3(Q[j], h) for j in range(J)], axis=0)
    mu_mat = np.einsum("jnk,k->jn", Q, GRADES)
    y_f = y.astype(np.float64)
    same = 0
    for _ in range(draws):
        idx = rng.integers(0, N, size=N)
        best_r = int(np.argmin(np.mean(rps_mat[:, idx], axis=1)))
        sp = [spearman_vec(mu_mat[j, idx], y_f[idx]) for j in range(J)]
        pe = [pearson_vec(mu_mat[j, idx], y_f[idx]) for j in range(J)]
        if best_r == int(np.argmax(sp)) == int(np.argmax(pe)):
            same += 1
    return float(same / draws)


def run_bootstrap_block(
def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--labels-cache", default=str(LABELS_CACHE))
    ap.add_argument("--reps", type=int, default=REGISTERED_REPS)
    ap.add_argument("--splits", type=int, default=REGISTERED_SPLITS)
    ap.add_argument("--seed", type=int, default=REGISTERED_SEED)
    ap.add_argument("--exploratory-no-freeze", action="store_true")
    args = ap.parse_args()

    reg = None
    reg_commit = None
    fdir = FORECAST_DIR
    if not args.exploratory_no_freeze:
        reg = verify_freeze(EXP114_DIR)
        reg_commit = str(reg["registration_commit"])
        if (args.reps, args.splits, args.seed) != (REGISTERED_REPS, REGISTERED_SPLITS, REGISTERED_SEED):
            raise RuntimeError("Non-registered reps/splits/seed require --exploratory-no-freeze")
    else:
        fdir = EXP114_DIR / "forecasts_exploratory"

    tasks, judges, Q, y, h, meta = load_data(Path(args.labels_cache), reg_commit=reg_commit, forecast_dir=fdir)
    judge_rows, ref = compute_judge_table(judges, Q, y, h)
    dom = compute_joint_dominance(Q, y, h)

    main_res = run_bootstrap_block(
        Q, y, h, budgets=(25, 50, 100, 200), reps=args.reps, splits=args.splits, seed=args.seed, run_recal_cv=True
    )
    p100 = main_res["primary_as_is"]["100"]
    verdict = apply_verdict(p100["vs_spearman_nrps_sp"], p100["vs_pearson_nrps_sp"])

    keep_nb = np.array([t["raw_winner"] != "both_bad" for t in tasks], dtype=bool)
    nb_res = run_bootstrap_block(
        Q[:, keep_nb, :], y[keep_nb], h[keep_nb], budgets=(100,), reps=args.reps, splits=args.splits,
        seed=args.seed + 1000, run_recal_cv=False,
    )

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    full = {
        "schema_version": "exp114-results-v1",
        "mode": "exploratory" if args.exploratory_no_freeze else "confirmatory",
        "registration_commit": reg_commit,
        "headline_verdict_n100": verdict,
        "all_judges_below_base_rate": ref["n_judges_above_base"] == 0,
        "joint_dominance_frac": dom,
        "reference": ref,
        "pool_meta": meta,
        "judges": judge_rows,
        "primary_as_is": main_res["primary_as_is"],
        "val_filtered_above_base": main_res["val_filtered_above_base"],
        "secondary_agreement_n100": main_res["secondary_agreement_n100"],
        "secondary_downstream_n100": main_res["secondary_downstream_n100"],
        "secondary_recal_n100": main_res["secondary_recal_n100"],
        "pick_shares_n100": {
            sel: {judges[i]: sh for i, sh in enumerate(arr)}
            for sel, arr in main_res["pick_shares_n100"].items()
        },
        "min_val_uniq": main_res["min_val_uniq"],
        "secondary_no_both_bad_n100": {
            "n_items": int(np.sum(keep_nb)),
            "primary_as_is": nb_res["primary_as_is"]["100"],
            "val_filtered_above_base": nb_res["val_filtered_above_base"]["100"],
        },
    }
    (RESULTS_DIR / "exp114_results.json").write_text(json.dumps(full, indent=2) + "\n", encoding="utf-8")

    with (RESULTS_DIR / "exp114_judge_table.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(judge_rows[0].keys()))
        w.writeheader()
        w.writerows(judge_rows)

    print(f"EXP 114 VERDICT (n=100): {verdict}")
    print(f"  Judges > base rate: {ref['n_judges_above_base']}/{len(judges)}, joint dominance: {100*dom:.2f}%")
    print(f"  vs Spearman: {p100['vs_spearman_nrps_sp']['mean']:+.2f} [{p100['vs_spearman_nrps_sp']['lo']:+.2f}, {p100['vs_spearman_nrps_sp']['hi']:+.2f}] sp (p_Holm={p100['vs_spearman_nrps_sp']['p_holm']:.4f})")
    print(f"  vs Pearson:  {p100['vs_pearson_nrps_sp']['mean']:+.2f} [{p100['vs_pearson_nrps_sp']['lo']:+.2f}, {p100['vs_pearson_nrps_sp']['hi']:+.2f}] sp (p_Holm={p100['vs_pearson_nrps_sp']['p_holm']:.4f})")
    return 0


            if line.strip():
                obj = json.loads(line)
                pv = R114.validate_simplex_k3(obj.get("p"))
                if pv is not None and str(obj["task_id"]) not in preds:
                    preds[str(obj["task_id"])] = pv
        valid_counts[j] = len(preds)
        assert len(preds) / len(tasks) >= 0.95, f"{j} below 95%: {len(preds)}/540"
        mat = np.array([preds.get(t["task_id"], [1.0 / 3.0] * 3) for t in tasks], dtype=np.float64)
        q_list.append(R114.floor_renorm(mat))

    Q = np.stack(q_list, axis=0)
    judge_rows, ref = R114.compute_judge_table(f5_judges, Q, y, h)
    dom = R114.compute_joint_dominance(Q, y, h)
    res = R114.run_bootstrap_block(Q, y, h, budgets=(25, 50, 100, 200), reps=1000, splits=50, seed=202612114, run_recal_cv=True)
    p100 = res["primary_as_is"]["100"]
    verdict = R114.apply_verdict(p100["vs_spearman_nrps_sp"], p100["vs_pearson_nrps_sp"])

    out = {
        "schema_version": "exp114b-posthoc-frontier5-v1",
        "status": "POST_HOC_EXPLORATORY_SENSITIVITY",
        "frozen_exp114_registration_commit": reg_commit,
        "frozen_exp114_intact": True,
        "headline_verdict_n100": verdict,
        "joint_dominance_frac": dom,
        "valid_counts": valid_counts,
        "reference": ref,
        "judges": judge_rows,
        "primary_as_is": res["primary_as_is"],
        "val_filtered_above_base": res["val_filtered_above_base"],
        "secondary_agreement_n100": res["secondary_agreement_n100"],
        "secondary_downstream_n100": res["secondary_downstream_n100"],
        "secondary_recal_n100": res["secondary_recal_n100"],
        "pick_shares_n100": {sel: {f5_judges[i]: sh for i, sh in enumerate(arr)} for sel, arr in res["pick_shares_n100"].items()},
    }
    (OUT_DIR / "exp114b_results.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"EXP 114b (POST HOC Frontier-5, 3 cos.) VERDICT: {verdict}")
    print(f"  Judges > base: {ref['n_judges_above_base']}/5, dom: {100*dom:.2f}%")
    print(f"  vs Sp: {p100['vs_spearman_nrps_sp']['mean']:+.2f} [{p100['vs_spearman_nrps_sp']['lo']:+.2f}, {p100['vs_spearman_nrps_sp']['hi']:+.2f}] (p_Holm={p100['vs_spearman_nrps_sp']['p_holm']:.4f})")
    print(f"  vs Pe: {p100['vs_pearson_nrps_sp']['mean']:+.2f} [{p100['vs_pearson_nrps_sp']['lo']:+.2f}, {p100['vs_pearson_nrps_sp']['hi']:+.2f}] (p_Holm={p100['vs_pearson_nrps_sp']['p_holm']:.4f})")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--elicit-only", action="store_true")
    ap.add_argument("--score-only", action="store_true")
    args = ap.parse_args()
    if not args.score_only:
        elicit_missing(batch_size=6)
    if not args.elicit_only:
        score_frontier5()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
All 6 judges receive the identical prompt template (user prompt + `<assistant_A>` left reply + `<assistant_B>` right reply, zero model names, zero labels) eliciting a 3-simplex `[p_left, p_tie, p_right]` summing to `1.0`:
    1. `REFUTED` if either comparator is negative and Holm-significant ($p_{\text{Holm}} < 0.05$) OR either upper 95% CI bound is `< +1.0` sp (practical-absence margin);
    2. else `CONFIRMED` if both effects are positive, both $p_{\text{Holm}} < 0.05$, and both upper 95% CI bounds are `>= +1.0` sp;

codex
The paper verifier passed all 260 checks. I found a discrepancy in Exp 115B that needs a closer look. The outer split keeps articles separate, but the inner folds assign individual rows. I’ll check whether summaries from the same article can cross those folds.
exec
/bin/zsh -lc 'export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0; a=(experiments/114_*); b=(experiments/115_*); c=(experiments/101_*); p=(paper_latex_and_notes/ICML2027_*); export LEAN_PATH=$(echo experiments/110_*/lean/.lake/packages/*/.lake/build/lib/lean | tr '"' ' ':'); (cat "'$b/lean/OrdinalShape115.lean; echo; python3 -c '"'import json,sys;print(\"\\n\".join(\"#print axioms \"+d for d in json.load(open(sys.argv[1]))[\"declarations\"]))' "'$b/results/lean*.json) | ~/.elan/toolchains/leanprover--lean4---v4.36.0/bin/lean --stdin; ls -a ~ |grep -Ei '"'venv|python|env|conda|uv'; ls -d /private/tmp/*env*; find /Users/brandomiranda /private/tmp /opt/homebrew -path '*/site-packages/scipy' -prune 2>/dev/null |head -25" in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals
exec
/bin/zsh -lc "export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0; a=(experiments/114_*); b=(experiments/115_*); c=(experiments/101_*); p=(paper_latex_and_notes/ICML2027_*); rg -n -i 'leak|forbid|anon|strip|redact|zip|sanitize' "'$p/scripts/build_anonymous_supplement.py; rg -n '"'114|115|23set|101f' "'$p/scripts/verify_numbers.py; sed -n '"'218,275p' "'$p/sections/B_overnight_appendix.tex; grep -E '"'REFUTED|23-set|23 sets|FRANK.*2p' "'$p/main.tex $p/sections/{A*,04b*,06*} |cut -c1-2400' in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals
 succeeded in 0ms:
2:"""Build and verify a double-blind anonymized ICML 2027 supplementary code-and-data archive.
4:Packages anonymized LaTeX paper sources, Lean 4 formal proofs (with sanitized relative
6:self-contained .zip archive, then scans 100% of archived filenames and uncompressed bytes
10:    python3 build_anonymous_supplement.py [--out /tmp/icml2027_anonymous_supplement.zip]
18:import zipfile
24:# Case-insensitive forbidden tokens that must NEVER appear in any archived path or byte.
25:FORBIDDEN_TOKENS = [
60:# Files inside the paper directory that are strictly internal and excluded from the blind zip.
66:    "build_anonymous_supplement.py",
67:    "test_anonymous_supplement.py",
99:    # Exp 102-107 leak-free stress-test summaries
142:def _sanitize_bytes(rel_path: str, data: bytes) -> bytes:
143:    """Sanitize known local filesystem paths and workspace labels before archiving."""
167:            obj["source_repo"] = "anonymous_supplement"
194:def _anonymized_arcname(rel_path: str) -> str:
209:        "# Anonymous Supplementary Material (ICML 2027)\n\n"
210:        "This archive contains the double-blind anonymized paper sources, Lean 4.36.0 formal\n"
224:    """Build the anonymized zip archive and verify zero identifying strings."""
240:        arcname = _anonymized_arcname(rel_repo)
248:        arcname = _anonymized_arcname(rel_repo)
249:        data = _sanitize_bytes(rel_repo, src.read_bytes())
257:    # 3. Also include Exp 112, Exp 113, and Exp 114 anonymized forecasts if present
267:                staged.append((_anonymized_arcname(rel_repo), fc.read_bytes()))
270:    readme = ("README_ANONYMOUS_SUPPLEMENT.md", _readme_bytes([a for a, _ in staged]))
273:    # Write deterministic zip (fixed timestamp for reproducible sha256)
274:    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
276:            zi = zipfile.ZipInfo(filename=arcname, date_time=(2026, 12, 21, 0, 0, 0))
277:            zi.compress_type = zipfile.ZIP_DEFLATED
280:    leaks = scan_archive(out_path)
287:        "leaks": leaks,
291:def scan_archive(zip_path: Path) -> list[dict]:
292:    """Scan every filename and every uncompressed byte stream in zip_path for forbidden tokens."""
293:    leaks: list[dict] = []
294:    with zipfile.ZipFile(zip_path, "r") as zf:
297:            for tok in FORBIDDEN_TOKENS:
299:                    leaks.append({"member": info.filename, "where": "filename", "token": tok})
303:            for tok in FORBIDDEN_TOKENS:
305:                    leaks.append({"member": info.filename, "where": "content", "token": tok})
306:    return leaks
310:    ap = argparse.ArgumentParser(description="Build and audit anonymized ICML 2027 supplement zip.")
313:        default="/tmp/icml2027_anonymous_supplement.zip",
314:        help="Output .zip path (default: /tmp/icml2027_anonymous_supplement.zip)",
319:    if res["leaks"]:
320:        print(f"ERROR: Found {len(res['leaks'])} anonymization leak(s)!", file=sys.stderr)
256:# Exp 115A Lean 4.36.0 K>=3 ordinal shape blindness + numerical witness
257:e115_lean_p = REPO / "experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/results/lean_check_115_report.json"
258:e115_num_p = REPO / "experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/results/numerical_check_115_report.json"
259:if e115_lean_p.exists() and e115_num_p.exists():
260:    e115_lean = json.loads(e115_lean_p.read_text())
261:    e115_num = json.loads(e115_num_p.read_text())
263:    if e115_lean.get("outcome") != "passed" or e115_lean.get("problems"):
264:        errors.append("Exp115A lean_check_115_report did not pass")
265:    if e115_num.get("outcome") != "passed" or not e115_num.get("exact_witnesses", {}).get("all_exact_match"):
266:        errors.append("Exp115A numerical_check_115_report did not pass")
268:        "OrdinalShape115.ordinalRPS_proper_decomp",
269:        "OrdinalShape115.ordinalRPS_strictly_proper",
270:        "OrdinalShape115.cdf_eq_imp_pmf_eq",
271:        "OrdinalShape115.mean_equiv_corr_and_scalar_recal_blind",
272:        "OrdinalShape115.ordinal_k3_mean_matched_neg_skill_witness",
273:        "OrdinalShape115.ordinal_k3_any_mean_recal_lower_bound",
276:        if decl not in e115_lean.get("axioms", {}) or not set(e115_lean["axioms"][decl]).issubset(core_axioms):
277:            errors.append(f"Exp115A axiom check failed for {decl}")
278:    check_in("81.82", "Exp115A K=3 mean-exact witness neg skill")
279:    check_in("1/16", "Exp115A K=3 mean-recal lower bound")
281:# Exp 114 preregistered Arena 140k frontier study + Exp 114b + Exp 101f + Exp 115B
282:e114_p = REPO / "experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/results/exp114_results.json"
283:if e114_p.exists():
284:    e114 = json.loads(e114_p.read_text())
286:    if e114.get("headline_verdict_n100") != "REFUTED":
287:        errors.append(f"Exp114 unexpected verdict: {e114.get('headline_verdict_n100')}")
288:    p100 = e114["primary_as_is"]["100"]
289:    check_signed_in(p100["vs_spearman_nrps_sp"]["mean"], "Exp114 primary n=100 Sp mean")
290:    check_signed_in(p100["vs_pearson_nrps_sp"]["mean"], "Exp114 primary n=100 Pe mean")
291:    check_in(f"{100.0 * e114['joint_dominance_frac']:.2f}", "Exp114 joint dominance")
293:e114b_p = REPO / "experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/exp114b_frontier5_sensitivity/exp114b_results.json"
294:if e114b_p.exists():
295:    e114b = json.loads(e114b_p.read_text())
296:    p100b = e114b["primary_as_is"]["100"]
297:    check_signed_in(p100b["vs_spearman_nrps_sp"]["mean"], "Exp114b F5 Sp mean")
298:    check_signed_in(p100b["vs_pearson_nrps_sp"]["mean"], "Exp114b F5 Pe mean")
300:e101f_p = REPO / "experiments/101_lodo_and_random_effects_meta_analysis_sixteen_sets_start_20Dec2026/results/meta_analysis_23sets_sensitivity.json"
301:if e101f_p.exists():
302:    e101f = json.loads(e101f_p.read_text())
304:        a23 = e101f["all_23"]["subgroups"][comp]["all_23"]
305:        check_signed_in(a23["mu_re"], f"Exp101f all_23 {comp} DL")
306:        check_in(f"{a23['p_hksj']:.4f}".lstrip("0"), f"Exp101f all_23 {comp} HKSJ p")
308:e115b_p = REPO / "experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/results/exp115b_synthesis.json"
309:if e115b_p.exists():
310:    e115b = json.loads(e115b_p.read_text())
311:    by_ds_a = {r["dataset"]: r for r in e115b["audit_a_dispersion"]}
312:    check_signed_in(by_ds_a["helpsteer2_frontier6"]["mean_full_minus_adj_sp"], "Exp115B HS2 full-adj")
313:    check_signed_in(by_ds_a["arena140k_frontier6"]["mean_full_minus_adj_sp"], "Exp115B Arena full-adj")
314:    by_ds_b = {r["dataset"]: r for r in e115b["audit_b_recal_phase"]}
315:    check_signed_in(by_ds_b["frank_cnndm_frontier6"]["by_n"]["100"]["cv1p_sp_gain"]["mean"], "Exp115B FRANK cv1p Sp")
316:    check_signed_in(by_ds_b["frank_cnndm_frontier6"]["by_n"]["100"]["cv2p_sp_gain"]["mean"], "Exp115B FRANK cv2p Sp")

\subsection{Preregistered Arena 140k frontier study (Exp~114 / 114b) and ordinal shape / CV recalibration (Exp~115)}
\label{app:exp114_115}
Exp~114 (\prereg; 2-step pre-forecast freeze prior to any forecast) evaluates homogeneous verbalized 3-simplex forecasts on $T{=}540$ untruncated prompt-disjoint Arena 140k analysis battles ($K{=}3$: left, tie/\texttt{both\_bad}, right; 0/540 truncated). Four frontier judges across 2 companies passed the frozen $\ge 95\%$ usability gate at 540/540 (100\%): \texttt{gemini-4-carbon-low} ($\nRPS{=}0.2116$, $+9.84$~sp, Sp $0.343$, Pe $0.349$), \texttt{gemini-4-neon-low} ($0.2136$, $+8.99$~sp), \texttt{gpt-6.3-astra} ($0.2152$, $+8.31$~sp), and \texttt{gpt-6.2-astra} ($0.2306$, $+1.76$~sp). In contrast to Exp~99 (0/7 OW judges $>$ base rate), all 4/4 frontier judges beat the human base rate ($0.2347$) with near-exact marginal calibration and 70.25\% joint dominance, returning \textbf{REFUTED} under the $+1$~sp practical-absence margin ($+0.14$ $[-0.50,+1.00]$~sp vs Spearman, $+0.12$ $[-0.38,+0.81]$~sp vs Pearson, $p_{\text{Holm}}{=}1.0000$; 0 reversal). Post hoc Exp~114b completes \texttt{claude-opus-5-5} to 540/540 ($0.2111$, $+10.06$~sp, 5/5 $>$ base, 55.70\% dom.), yielding the same \textbf{REFUTED} boundary ($+0.15/+0.04$~sp; \cref{tab:exp114}). Adding Exp~114 to Exp~101 (\texttt{all\_23}) preserves DL $+11.06$ ($p_{\text{HKSJ}}{=}0.0034$, 21/23 pos, 0 CIs $<0$) vs Spearman and $+7.23$ ($p_{\text{HKSJ}}{=}0.0144$, 22/23 pos) vs Pearson (\texttt{dedup\_19} replacing OW HS2/Arena with Frontier HS2/Arena: $+8.55/+5.03$~sp, $p_{\text{HKSJ}}{=}0.0241/0.0663$).

\begin{table}[ht]
\centering
\caption{Exp~114 (\prereg, Arena 140k $T{=}540$ battles, 4/4 usable frontier judges $>$ base rate, 70.25\% dom., $B{=}1{,}000\times 50$) and post hoc Exp~114b (3-company Frontier-5, 5/5 $>$ base, 55.70\% dom.). Positive favors $\nRPS$ selection; upper 95\% CI $<{+}1.0$~sp triggers \textbf{REFUTED} (practical equivalence, 0 reversal).}
\label{tab:exp114}
\scriptsize
\resizebox{\linewidth}{!}{%
\begin{tabular}{@{}llrrr@{}}
\toprule
Study & Arm / Comparator ($n{=}100$) & vs Comp.\ 1 [95\% CI] & vs Comp.\ 2 [95\% CI] & $p_{\text{Holm}}$ \\
\midrule
Exp~114 (\prereg, F4) & \textbf{Primary as-is $\nRPS$ (Sp / Pe, sp)} & +0.14 [$-$0.50, +1.00] & +0.12 [$-$0.38, +0.81] & 1.0000 / 1.0000 \\
Exp~114 (\prereg, F4) & Agreement selectors (\texttt{acc\_3way} / $\kappa_{\text{lin}}$, sp) & +0.14 [$-$0.79, +1.32] & +0.14 [$-$0.75, +1.35] & 1.0000 / 1.0000 \\
Exp~114 (\prereg, F4) & 5-fold CV recal.\ 1p / 2p (Sp, sp) & +0.29 [$-$0.64, +1.70] & +0.02 [$-$0.75, +0.85] & 1.0000 / 1.0000 \\
Exp~114 (\prereg, F4) & Leak-free $\text{val\_skill}{>}0$ / \texttt{no\_both\_bad} (Sp, sp) & +0.13 [$-$0.50, +0.88] & +0.17 [$-$0.51, +1.14] & 1.0000 / 1.0000 \\
Exp~114b (\posthoc, F5) & 3-company Frontier-5 as-is (Sp / Pe, sp) & +0.15 [$-$0.68, +1.30] & +0.04 [$-$0.61, +0.93] & 1.0000 / 1.0000 \\
\bottomrule
\end{tabular}}
\end{table}

\begin{table}[ht]
\centering
\caption{Exp~115B (\posthoc, $n{=}100$, $60\times 5$ shared cluster-disjoint splits): real-judge mean-matched dispersion gain over sharp adjacent collapse (\texttt{Full$-$Adj}, identical $\rho$ to $2.2\times 10^{-16}$) and max-entropy uniform-tilt (\texttt{Full$-$MaxEnt}), plus leak-free 5-fold CV recalibration (1p tilt vs 2p temp+tilt) and in-sample minus CV5 selection difference.}
\label{tab:exp115}
\scriptsize
\resizebox{\linewidth}{!}{%
\begin{tabular}{@{}lcrrrrrr@{}}
\toprule
Dataset & $K$ & Full$-$Adj (sp) & Full$-$MaxEnt (sp) & Raw Sp / Pe & CV5 1p Sp / Pe & In$-$CV5 (1p) & CV5 2p Sp / Pe \\
\midrule
HelpSteer2 F6 (Exp~112b) & 5 & \textbf{+25.85} (6/6) & $-$2.93 (0/6) & +7.25 / +5.32 & +0.99 / +0.41 & +0.07 & +0.51 / +0.35 \\
FRANK F6 (Exp~113A)      & 2 & --- & --- & +4.49 / +2.43 & +4.13 / +2.25 & +0.22 & +0.25 / $-$0.07 \\
Arena 140k F4 (Exp~114)  & 3 & \textbf{+24.93} (4/4) & \textbf{+1.17} (4/4) & +0.14 / +0.04 & +0.15 / +0.05 & $-$0.01 & $-$0.09 / $-$0.13 \\
CodeSpec S45 (Exp~111)   & 6 & \textbf{+5.63} (11/11) & $-$9.51 (4/11) & --- & --- & --- & --- \\
Exp~94 Humicroedit (OW7) & 4 & +2.59 (7/7) & $-$32.75 (0/7) & +74.62 / +71.66 & +43.03 / +39.21 & $-$0.28 & +1.56 / +1.41 \\
Exp~94 SBIC (OW7)        & 3 & +0.67 (7/7) & $-$12.48 (0/7) & +20.75 / +10.88 & +29.87 / +16.93 & +0.00 & +15.49 / +9.67 \\
Exp~94 DynaSent R1 (OW7) & 3 & $-$0.65 (6/7) & $-$0.06 (4/7) & +7.21 / +4.59 & +4.71 / +3.52 & +0.01 & +2.58 / +1.78 \\
Exp~94 DynaSent R2 (OW7) & 3 & $-$0.32 (4/7) & $-$1.60 (1/7) & $-$0.97 / $-$0.36 & +1.25 / +1.69 & $-$0.02 & +3.33 / +3.52 \\
\bottomrule
\end{tabular}}
\end{table}
paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/main.tex:LLM judges are routinely validated by correlating their scores with human ratings. When human annotators disagree, the target an evaluation judge should forecast is the item-level human rating distribution $p^*(\cdot\mid x)$. We separate two questions. First, can correlation certify such a forecaster? No: Pearson and Spearman are invariant to affine and monotone distortions that ruin calibration, and for scalar forecasts under squared error, $|\rho|$ orders judges by risk \emph{after optimal affine recalibration}, not as deployed (all \cref{sec:theory} props/remark and $K{\ge}3$ ordinal mean-equivalence blindness---including a $K{=}3$ mean-exact witness with $\rho{=}1$ and $-81.82\%$ skill---are Lean~4 checked, 0 \texttt{sorry}). Second, when selecting an as-is judge from a pool, does an item-level strictly proper score on single human ratings beat correlation? Across \textbf{16 datasets} (12 families)---9 frontier sets (Exp~93), 4 preregistered open-weight sets (Exp~94, CONFIRMED), and 3 preregistered LLM-output sets (Exp~98, INCONCLUSIVE, 3/6 pass, 6/6 pos)---random-effects meta-analysis (Exp~101) shows proper-score selection saves \textbf{+10.87 skill points (sp)} over Spearman (DL [6.54, 15.19], $p=8.5\times10^{-7}$; HKSJ [1.84, 19.89], $p=0.0215$; 14/16 pos, 0/16 CIs $<0$) and \textbf{+7.06} over Pearson (HKSJ [$-0.40$, 14.52], $p=0.0619$; excl.\ Humicroedit $p=0.0036/0.0060$). Four preregistered model-output studies return \textbf{CONFIRMED}: Arena 140k OW (Exp~99, 4{,}800 battles: \textbf{+34.67/+32.82~sp}), XSumFaith OW (Exp~100, 1{,}494 summaries: \textbf{+53.04/+30.76~sp}; recal.\ +18.80/+15.97; all 7 OW $<$ base), HelpSteer2 3-company frontier (Exp~112, 3/5 $>$ base: \textbf{+7.14/+4.76~sp}, $\text{val\_skill}{>}0$ \textbf{+5.49/+4.14}), and unseen FRANK CNN/DM 3-company frontier (Exp~113A, 6/6 $>$ base: \textbf{+4.42/+2.77~sp}, 1p recal.\ \textbf{+3.78/+1.18}, $p_{\text{Holm}}=0.0040/0.0060$). Conversely, a fifth preregistered frontier study on Arena 140k (Exp~114, 540 battles, 4/4 $>$ base, 70.25\% dominance) returns \textbf{REFUTED} under the $+1$~sp margin (+0.14/+0.12~sp, $p_{\text{Holm}}=1.0$, 0 reversal; 3-co.\ Exp~114b +0.15/+0.04), confirming falsifiability in well-calibrated rank-aligned pools. Meta-analytic gains persist across 18 (+13.13/+9.17~sp, $p=0.0071/0.0226$) an
paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/04b_stress_tests.tex:\item \emph{Format (Exp~107), Lean~4 (Exps~108, 110, 115A), frontier pools (Exps~111--114), \& dispersion/recal.\ (Exp~115B).} Verbalized JSON grows gains on 4/5 sets ($+8.16$ to $+98.66$~sp; DICES-990 $+38.33$ native, $+89.22/+102.96$ mixed). \posthoc\ Exp~111 (\cref{tab:exp111}): \texttt{S45 All-11} $+11.56$ ($+14.63$ at $m_{\text{val}}{=}22$), above-base $+4.27/+5.71$, \texttt{Frontier-4} null; 20-set DL $+13.25/+8.98$ ($p{=}.0039/.0161$). \prereg\ Exp~112 (HS2, 3/5 $>$ base, dom.\ 7.25\%; \cref{tab:exp112}) is \textbf{CONFIRMED}: \textbf{+7.14}/\textbf{+4.76}~sp ($\text{val\_skill}{>}0$ \textbf{+5.49}/\textbf{+4.14}, $p_{\text{Holm}}{=}0.0040$; Exp~113B recal.\ $+1.25/+0.55$, MAE $+0.144/+0.110$, pass-rate $+5.61/+4.36$~pp). \prereg\ Exp~113A (FRANK, 6/6 $>$ base, dom.\ 7.4\%; \cref{tab:exp113}) is \textbf{CONFIRMED}: \textbf{+4.42}/\textbf{+2.77}~sp (CE $+0.073/+0.045$; 1p recal.\ \textbf{+3.78}/\textbf{+1.18}). Conversely, \prereg\ Exp~114 (Arena, 4/4 $>$ base, dom.\ 70.25\%; \cref{tab:exp114}) is \textbf{REFUTED} (+0.14/+0.12~sp, $p_{\text{Holm}}{=}1.0$; 114b +0.15/+0.04; 23-set DL $+11.06/+7.23$, $p{=}.0034/.0144$). Exp~115B (\cref{tab:exp115}) shows $+25.85$ (HS2) and $+24.93$~sp (Arena) frontier dispersion skill over sharp mean-matched collapse (identical $\rho$), near-zero CV5 optimism ($\le 0.22$~sp), and 2p recalibration resolving FRANK ($+4.13/+2.25\to +0.25/-0.07$~sp).
paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/06_limits.tex:\paragraph{Preregistered lineage and scope.} Exp~92 (9 seen sets) and Exp~98 (6/6 pos, 3/6 Holm) were \prereg\ INCONCLUSIVE; Exps~94, 99, 100, 112, and 113A returned \prereg\ CONFIRMED; Exps~101--107, 111, 113B, 114b, and 115B are \posthoc. Gains are pool-dependent: dominant or well-calibrated rank-aligned pools collapse regret---Exp~96, Exp~106C, and \prereg\ Exp~114 on Arena 140k (4/4 $>$ base, 70.25\% dom., \textbf{REFUTED} at $+0.14/+0.12$~sp, $p_{\text{Holm}}{=}1.0$; 114b $+0.15/+0.04$~sp). Under shift (Exp~103), recalibration helps 18/18 (\texttt{sbic:low$\to$high} $-43.70\to -9.59$~sp). Across 16 sets, 95\% PIs span zero and Pearson's HKSJ CI crosses zero unless Humicroedit is dropped. All numbered \cref{sec:theory} props/remark and $K{\ge}3$ ordinal shape blindness are Lean~4.36.0 checked (Exps~90, 95, 108, 110, 115A; 0 \texttt{sorry}).
paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/06_limits.tex:\paragraph{Conclusion.} Correlation measures potential accuracy after optimal affine repair, not deployed forecast quality. Across 16 sets, item-level proper scores save +10.87~sp over Spearman (HKSJ $p{=}0.0215$) and +7.06 over Pearson ($p{=}0.0619$; excl.\ Humicroedit $p{=}0.0036/0.0060$), confirm on four preregistered model-output studies (18-set $+13.13/+9.17$~sp, $p{=}0.0071/0.0226$; 23-set $+11.06/+7.23$~sp, $p{=}0.0034/0.0144$), delineate their null boundary in well-calibrated rank-aligned frontier pools (Exp~114), and capture $+25$~sp of frontier dispersion skill (Exp~115B). We recommend reporting bounded proper-score skill ($\nRPS$ or Brier) alongside correlation and selecting as-is judges by the proper score.

exec
/bin/zsh -lc "export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0; a=(experiments/114_*); b=(experiments/115_*); c=(experiments/101_*); p=(paper_latex_and_notes/ICML2027_*); ls -d /private/tmp/*env*; ls -a ~ |grep -Ei 'venv|python|env|conda|uv'; sed -n '25,59p;142,194p;208,224p' "'$p/scripts/build_anonymous_supplement.py; head -50 $c/scripts/run_exp101_22*; cat $b/lean/lakefile.toml; cat $a/REGISTRATION.md; rg -n '"'"'^(theorem|def |axiom|.*sorry|.*admit)'"' "'$b/lean/*.lean; sed -n '"'63p' "'$p/main.tex | cut -c2350-' in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals
 succeeded in 0ms:
/private/tmp/qa_venv_rev2
.conda
.condarc
.ipython
.pyenv
.python_history
.virtualenvs
.zshenv
1"; tmux has -t "$session"; done; ps -u "$USER" -o pid,ppid,etime,args|grep "python3.11 adjudicate_cutover.py" |grep -v -e "bash -lc" -e grep |head; date -u
rl-env-scaling
uv_envs
FORBIDDEN_TOKENS = [
    "brando",
    "miranda",
    "koyejo",
    "sanmi",
    "stanford",
    "_snap_",
    "vals.ai",
    "vals_codex",
    "vals-codex",
    "codex-vals",
    "claude-su",
    "personal-google",
    ".gemini/",
    "valkyrie",
    "brando90",
    "skampere",
    "mercury1",
    "mercury2",
    "veribench",
    "cert-judge",
    "trustworthy-theorem-judges",
    "correlation-is-not-trust",
    "corr-vs-ce-llm-judges",
    "judges-dont-need-psychometrics",
    "ub9sc",
    "grokbot",
    "2606.19544",
    "bh388th6008",
    "yawwpiwqti",
    "/users/",
    "/dfs/",
    "/lfs/",
]

def _sanitize_bytes(rel_path: str, data: bytes) -> bytes:
    """Sanitize known local filesystem paths and workspace labels before archiving."""
    if rel_path.endswith("lean_check_report.json"):
        obj = json.loads(data.decode("utf-8"))
        if "project" in obj:
            obj["project"] = "code/exp110_lean"
        return (json.dumps(obj, indent=2) + "\n").encode("utf-8")
    if rel_path.endswith("run_exp112b_sensitivity.py"):
        text = (
            data.decode("utf-8")
            .replace("stanford-claude", "profile-1")
            .replace("vals-claude", "profile-2")
            .replace("personal-claude", "profile-3")
            .replace(".claude-su", ".claude-p1")
            .replace(".claude-vals", ".claude-p2")
        )
        return text.encode("utf-8")
    if rel_path.endswith("exp112b_results.json"):
        obj = json.loads(data.decode("utf-8"))
        if "elicitation_completion" in obj and isinstance(obj["elicitation_completion"], dict):
            obj["elicitation_completion"]["profiles_used"] = ["subscription_cli"]
        return (json.dumps(obj, indent=2) + "\n").encode("utf-8")
    if rel_path.endswith("exp112_results.json"):
        obj = json.loads(data.decode("utf-8"))
        if "source_repo" in obj:
            obj["source_repo"] = "anonymous_supplement"
        return (json.dumps(obj, indent=2) + "\n").encode("utf-8")
    if rel_path.endswith("exp112_sample_manifest.json"):
        obj = json.loads(data.decode("utf-8"))
        if "source_manifest" in obj:
            obj["source_manifest"] = "helpsteer2_analysis_manifest"
        if "experiment" in obj:
            obj["experiment"] = "exp112_helpsteer2_multi_frontier"
        return (json.dumps(obj, indent=2) + "\n").encode("utf-8")
    if rel_path.endswith("two_frontier_ablation_exp106.json"):
        text = data.decode("utf-8").replace("vals_codex__", "openai__")
        return text.encode("utf-8")
    if rel_path.endswith("run_exp113_hs2_recal_downstream.py"):
        text = data.decode("utf-8").replace(
            'EXP112_DIR = REPO / "experiments/112_preregistered_multi_frontier_helpsteer2_model_output_selection_start_21Dec2026"',
            'EXP112_DIR = Path(__file__).resolve().parents[2] / "exp112"',
        )
        return text.encode("utf-8")
    if rel_path.endswith("numerical_check_exp110.py"):
        text = data.decode("utf-8").replace(
            'NUMERIC_CHECK_DIR = Path.home() / ".gemini/config/skills/proof-lean-numeric/scripts"',
            'NUMERIC_CHECK_DIR = Path(__file__).resolve().parent',
        )
        return text.encode("utf-8")
    return data


def _anonymized_arcname(rel_path: str) -> str:
    text = (
        "# Anonymous Supplementary Material (ICML 2027)\n\n"
        "This archive contains the double-blind anonymized paper sources, Lean 4.36.0 formal\n"
        "proofs (`experiments/exp108/`, `experiments/exp110/`), and de-identified reproduction\n"
        "scripts and summary tables for the empirical studies reported in the manuscript.\n\n"
        "## Verification\n"
        "- Lean 4 proofs: run `lake build` inside `experiments/exp110/lean` (Lean 4.36.0 + Mathlib v4.36.0).\n"
        "- Numerical checks: `python3 experiments/exp110/scripts/numerical_check_exp110.py`.\n"
        "- Selection analyses: `python3 experiments/exp111/scripts/run_exp111.py` and\n"
        "  `python3 experiments/exp112/scripts/run_exp112.py` (when included).\n\n"
        f"Total archived files: {len(members) + 1}\n"
    )
    return text.encode("utf-8")


def build_archive(out_path: Path) -> dict:
    """Build the anonymized zip archive and verify zero identifying strings."""
#!/usr/bin/env python3
"""Exp 101e (Descriptive 19/21/22-Set Sensitivity): Random-Effects Meta-Analysis Adding Exp 113A Unseen FRANK CNN/DM Frontier.

Preserves frozen 16-set, 18-set, 20-set, and 21-set Exp 101 outputs unchanged and computes:
  - unseen_19: 16 baseline sets + Exp 99 Arena 140k + Exp 100 XSumFaith + Exp 113A FRANK CNN/DM Frontier
               (19 strictly distinct datasets with ZERO seen-corpus reuse!)
  - dedup_21_frontier_hs2: unseen_19 + Exp 111 CodeSpec-A/B (All-11), replacing Exp 98 OW HelpSteer2 with Exp 112 Frontier-5 HelpSteer2
  - all_22: all 22 sets (18 + CodeSpec-A/B + Exp 112 Frontier-5 HelpSteer2 + Exp 113A FRANK CNN/DM Frontier)
"""
from __future__ import annotations

import json
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from run_exp101 import dl_hksj_meta, family_cluster  # noqa: E402

REPO = HERE.parents[2]
OUT = HERE.parent / "results"
E111_PATH = REPO / "experiments/111_multi_frontier_above_base_rate_codespec_human_ratings_selection_start_21Dec2026/results/exp111_results.json"
E112_PATH = REPO / "experiments/112_preregistered_multi_frontier_helpsteer2_model_output_selection_start_21Dec2026/results/exp112_results.json"
E113_PATH = REPO / "experiments/113_preregistered_multi_frontier_frank_cnndm_and_recal_downstream_start_22Dec2026/results/exp113a_results.json"


def _row_from_ci(exp: str, pool: str, set_name: str, family: str, verdict: str, sp: dict, pe: dict, lo_k="lo", hi_k="hi") -> dict:
    def mk(d):
        if lo_k in d and hi_k in d:
            lo, hi = float(d[lo_k]), float(d[hi_k])
        elif "ci95_lo" in d and "ci95_hi" in d:
            lo, hi = float(d["ci95_lo"]), float(d["ci95_hi"])
        else:
            lo, hi = float(d["ci95"][0]), float(d["ci95"][1])
        se = float(d["sd"]) if "sd" in d else (hi - lo) / (2.0 * 1.96)
        return {
            "mean": float(d["mean"]),
            "lo": lo,
            "hi": hi,
            "se": se,
            "se_source": "exact_bootstrap_sd" if "sd" in d else "ci95_width_div_3.92",
        }

    return {
        "exp": exp,
        "pool": pool,
        "domain": "llm_output",
        "set": set_name,
        "family": family,
name = "OrdinalShape115"
defaultTargets = ["OrdinalShape115"]

[[require]]
name = "mathlib"
git = "https://github.com/leanprover-community/mathlib4.git"
rev = "v4.36.0"

[[lean_lib]]
name = "OrdinalShape115"
# Exp 114 Pre-Forecast Registration
- **Registration commit (`FREEZE_SHA`):** `21a64203b37504e5fe147632091d5545fe599fe8`
- **Generated UTC:** `2026-12-22T18:19:49.947481+00:00`
- **Forecasts elicited prior to freeze:** `0`

| Frozen File | SHA-256 |
|---|---|
| `PROTOCOL.md` | `be42eef7d2b9af1e9f18160d44fdab34cc83ffa33a3b56f0d3ec060624d37a2e` |
| `manifest/exp114_sample_manifest.json` | `3be28aff40f0692da7f3d605456afb6a2f0d7eb56c6e3d29449b52bf49dcae28` |
| `manifest/sample_audit.json` | `477ac381f57cbb42b353defe0da0e3bf3ffefef1b066bde50daa2ba45cf80dfa` |
| `scripts/prepare_exp114_data.py` | `fb8d0b5233924b26c8b3b10deeddc883c4387127582e38b707062da3e6b29d69` |
| `scripts/elicit_frontier_exp114.py` | `8fe4784df08210655d26da86ef967ee7234300ec50ccbf8f2d3b30b2e37af830` |
| `scripts/run_exp114.py` | `063c40663db36f930b7b3308a76ee96d345f1e7e6c945a0a3b0a3028380fab0c` |
29:def cdf {K : ℕ} (p : Fin (K + 1) → ℝ) (c : Fin K) : ℝ :=
32:def indCdf {K : ℕ} (y : Fin (K + 1)) (c : Fin K) : ℝ :=
35:def rpsSingle {K : ℕ} (q : Fin (K + 1) → ℝ) (y : Fin (K + 1)) : ℝ :=
38:def expectedRPS {K : ℕ} (q p : Fin (K + 1) → ℝ) : ℝ :=
41:def cdfDistSq {K : ℕ} (q p : Fin (K + 1) → ℝ) : ℝ :=
50:theorem ordinalRPS_proper_decomp {K : ℕ} (q p : Fin (K + 1) → ℝ)
85:theorem ordinalRPS_strictly_proper {K : ℕ} (hK : 0 < K) (q p : Fin (K + 1) → ℝ)
182:def expGrade {K : ℕ} (q : Fin (K + 1) → ℝ) : ℝ :=
185:def meanM {M : ℕ} (x : Fin M → ℝ) : ℝ :=
188:def covM {M : ℕ} (x y : Fin M → ℝ) : ℝ :=
191:def varM {M : ℕ} (x : Fin M → ℝ) : ℝ :=
194:def trueCorr {M : ℕ} (q p : Fin M → ℝ) : ℝ :=
197:def meanExpectedRPS {M K : ℕ} (Q P : Fin M → Fin (K + 1) → ℝ) : ℝ :=
200:theorem mean_equiv_corr_and_scalar_recal_blind {M K : ℕ}
218:def Pwit : Fin 2 → Fin 3 → ℝ := ![ ![1/2, 0, 1/2], ![2/5, 0, 3/5] ]
219:def Qpt  : Fin 2 → Fin 3 → ℝ := ![ ![0, 1, 0],     ![0, 4/5, 1/5] ]
220:def Bbase : Fin 2 → Fin 3 → ℝ := ![ ![9/20, 0, 11/20], ![9/20, 0, 11/20] ]
222:theorem ordinal_k3_mean_matched_neg_skill_witness :
274:def Pcons : Fin 3 → ℝ := ![0, 1, 0]
275:def Ppol  : Fin 3 → ℝ := ![1/2, 0, 1/2]
277:theorem ordinal_k3_any_mean_recal_lower_bound (F : ℝ → (Fin 3 → ℝ)) :
/+7.23~sp, $p=0.0034/0.0144$). Leak-free stress tests show gains transfer to downstream decisions (Exp~102, 0/40 reversals), hold at $k=1$ (Exp~104) and $n\in[25,400]$ (Exp~105), track pool non-dominance (Exp~106), grow under verbalization (Exp~107), and reflect $+24.9\text{--}25.9$~sp of frontier dispersion skill plus sharpness miscalibration resolved by 2-parameter recalibration (Exp~115); under shift (Exp~103), recalibration helps 18/18 (cutting \texttt{sbic:low$\to$high} from $-43.70$ to $-9.59$~sp).

 succeeded in 28548ms:
'OrdinalShape115.ordinalRPS_proper_decomp' depends on axioms: [propext, Classical.choice, Quot.sound]
'OrdinalShape115.ordinalRPS_strictly_proper' depends on axioms: [propext, Classical.choice, Quot.sound]
'OrdinalShape115.cdf_eq_imp_pmf_eq' depends on axioms: [propext, Classical.choice, Quot.sound]
'OrdinalShape115.mean_equiv_corr_and_scalar_recal_blind' depends on axioms: [propext, Classical.choice, Quot.sound]
'OrdinalShape115.ordinal_k3_mean_matched_neg_skill_witness' depends on axioms: [propext, Classical.choice, Quot.sound]
'OrdinalShape115.ordinal_k3_any_mean_recal_lower_bound' depends on axioms: [propext, Classical.choice, Quot.sound]
.conda
.condarc
.ipython
.pyenv
.python_history
.virtualenvs
.zshenv
1"; tmux has -t "$session"; done; ps -u "$USER" -o pid,ppid,etime,args|grep "python3.11 adjudicate_cutover.py" |grep -v -e "bash -lc" -e grep |head; date -u
rl-env-scaling
uv_envs
/private/tmp/qa_venv_rev2

exec
/bin/zsh -lc "export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0; a=(experiments/114_*); b=(experiments/115_*); c=(experiments/101_*); p=(paper_latex_and_notes/ICML2027_*); ls ~/uv_envs; cat ~/.conda/environments.txt | head; ls /opt; find /opt /Library/Frameworks -name scipy -type d 2>/dev/null |head -25; arch -x86_64 python3 -c 'import numpy;print(numpy.__version__)'; sed -n '58,100p' "'$c/scripts/run_exp101_22*; sed -n '"'45,115p' "'$c/scripts/run_exp101.py; sed -n '"'83,123p;193,216p' "'$a/scripts/run_exp114.py; ls -lh $p/main.{tex,pdf,log} $p/sections/*.tex | tail -20' in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals
 succeeded in 3441ms:
cert-judge
dark-matter2
no-gold-ref-judge
no-gold-ref-judge-arm64
openreview-uu
self_opt_data_gen
vbdt-valkyrie-service
veribench
veribench-dt
zip-mix
/Users/brandomiranda/opt/anaconda3
/Users/brandomiranda/opt/anaconda3/envs/uutils_env
/Users/brandomiranda/opt/anaconda3/envs/uanatome
/Users/brandomiranda/opt/anaconda3/envs/diversity-for-predictive-success-of-meta-learning
/Users/brandomiranda/opt/anaconda3/envs/ultimate-utils
/Users/brandomiranda/opt/anaconda3/envs/evals_af
/Users/brandomiranda/opt/anaconda3/envs/beyond_scale
/Users/brandomiranda/opt/anaconda3/envs/gold_ai_olympiad
/Users/brandomiranda/opt/anaconda3/envs/putnam_math
/Users/brandomiranda/opt/anaconda3/envs/pred_llm_evals_env
cisco
homebrew
2.4.2
    out = {"k": len(rows), "subgroups": {}, "family_clustered": {}}
    subgroups = {
        label: rows,
        f"{label}_excl_humicroedit": [r for r in rows if r["set"] != "humicroedit"],
        "llm_output_only": [r for r in rows if r["domain"] == "llm_output"],
    }
    for comp in ("spearman", "pearson"):
        out["subgroups"][comp] = {}
        for name, sub in subgroups.items():
            y = np.array([r[comp]["mean"] for r in sub], dtype=float)
            se = np.array([r[comp]["se"] for r in sub], dtype=float)
            res = dl_hksj_meta(y, se)
            res["n_ci_above_0"] = int(sum(1 for r in sub if r[comp]["lo"] > 0))
            res["n_ci_below_0"] = int(sum(1 for r in sub if r[comp]["hi"] < 0))
            out["subgroups"][comp][name] = res
        yf, sef, fams = family_cluster(rows, comp)
        fres = dl_hksj_meta(yf, sef)
        fres["families"] = fams
        out["family_clustered"][comp] = fres
    return out


def main() -> int:
    m18 = json.loads((OUT / "meta_analysis_18sets_sensitivity.json").read_text(encoding="utf-8"))
    rows18 = list(m18["datasets"])
    assert len(rows18) == 18

    e111 = json.loads(E111_PATH.read_text(encoding="utf-8"))
    e112 = json.loads(E112_PATH.read_text(encoding="utf-8"))
    e113 = json.loads(E113_PATH.read_text(encoding="utf-8"))

    r_cs_a = _row_from_ci("Exp111", "multi_tier_11", "codespec_a_all11", "CodeSpec", "POSTHOC",
                          e111["within_pool"]["A__All11__m12"]["vs_spearman_nrps_sp"],
                          e111["within_pool"]["A__All11__m12"]["vs_pearson_nrps_sp"])
    r_cs_b = _row_from_ci("Exp111", "multi_tier_11", "codespec_b_all11", "CodeSpec", "POSTHOC",
                          e111["within_pool"]["B20__All11__m10"]["vs_spearman_nrps_sp"],
                          e111["within_pool"]["B20__All11__m10"]["vs_pearson_nrps_sp"])
    r_hs2_f5 = _row_from_ci("Exp112", "frontier_5", "helpsteer2_frontier5", "HelpSteer2", e112["headline_verdict_n100"],
                            e112["primary_frontier_all"]["100"]["vs_spearman_nrps_sp"],
                            e112["primary_frontier_all"]["100"]["vs_pearson_nrps_sp"])
    r_frank_f = _row_from_ci("Exp113A", f"frontier_{len(e113['usable_judges'])}", "frank_cnndm_frontier", "FRANK_CNNDM",
                             e113["headline_verdict_n100"],
                             e113["primary_as_is"]["100"]["vs_spearman_nrps_sp"],
        rep_means = np.array([np.mean(v) for v in reps.values()], dtype=float)
        out[s] = float(np.std(rep_means, ddof=1))
    return out

def load_all_16() -> list[dict]:
    rows = []
    # Exp 93 (9 sets, frontier pool, n=100)
    e93 = REPO / "experiments/93_calibrator_convergence_fix_and_nominal_association_rerun_nine_sets_start_13Dec2026/results"
    se93_sp = exact_se_from_draws(e93 / "part3_draws.jsonl.gz", 100, "regraw_A", "regraw_C")
    se93_pe = exact_se_from_draws(e93 / "part3_draws.jsonl.gz", 100, "regraw_AP", "regraw_C")
    with open(e93 / "part3_selection.csv") as f:
        for r in csv.DictReader(f):
            if r["n_grid"] != "100":
                continue
            s = r["set"]
            rows.append({
                "exp": "Exp93", "pool": "frontier", "domain": "human_text", "set": s, "family": FAMILY_MAP[s],
                "spearman": {
                    "mean": float(r["raw_A_minus_C"]) * 100.0,
                    "lo": float(r["raw_A_minus_C_lo"]) * 100.0,
                    "hi": float(r["raw_A_minus_C_hi"]) * 100.0,
                    "se": se93_sp[s],
                    "se_source": "exact_draws_sd",
                },
                "pearson": {
                    "mean": float(r["raw_AP_minus_C"]) * 100.0,
                    "lo": float(r["raw_AP_minus_C_lo"]) * 100.0,
                    "hi": float(r["raw_AP_minus_C_hi"]) * 100.0,
                    "se": se93_pe[s],
                    "se_source": "exact_draws_sd",
                },
            })

    # Exp 94 (4 sets, open-weight pool, n=100)
    e94 = REPO / "experiments/94_confirmatory_h4_four_unused_rating_sets_open_weight_judges_snap_start_13Dec2026/results"
    se94_sp = exact_se_from_draws(e94 / "part3_draws.jsonl.gz", 100, "regraw_A", "regraw_C")
    se94_pe = exact_se_from_draws(e94 / "part3_draws.jsonl.gz", 100, "regraw_AP", "regraw_C")
    with open(e94 / "part3_selection.csv") as f:
        for r in csv.DictReader(f):
            if r["n_grid"] != "100":
                continue
            s = r["set"]
            rows.append({
                "exp": "Exp94", "pool": "open_weight", "domain": "human_text", "set": s, "family": FAMILY_MAP[s],
                "spearman": {
                    "mean": float(r["raw_A_minus_C"]) * 100.0,
                    "lo": float(r["raw_A_minus_C_lo"]) * 100.0,
                    "hi": float(r["raw_A_minus_C_hi"]) * 100.0,
                    "se": se94_sp[s],
                    "se_source": "exact_draws_sd",
                },
                "pearson": {
                    "mean": float(r["raw_AP_minus_C"]) * 100.0,
                    "lo": float(r["raw_AP_minus_C_lo"]) * 100.0,
                    "hi": float(r["raw_AP_minus_C_hi"]) * 100.0,
                    "se": se94_pe[s],
                    "se_source": "exact_draws_sd",
                },
            })

    # Exp 98 (3 sets, open-weight pool, LLM-output grading, n=100)
    e98_path = REPO / "experiments/98_confirmatory_h4_model_output_grading_sets_open_weight_judges_snap_start_14Dec2026/primary_cpu/results_12-17-2026/primary_results.json"
    d98 = json.loads(e98_path.read_text())
    z95 = stats.norm.ppf(0.975)
    for s in ["helpsteer2", "summeval_consistency", "mtbench_human"]:
        sp = d98["selector_summary"][s]["diff"]["rps|spearman"]
        pe = d98["selector_summary"][s]["diff"]["rps|pearson"]
        rows.append({
            "exp": "Exp98", "pool": "open_weight", "domain": "llm_output", "set": s, "family": FAMILY_MAP[s],
            "spearman": {
                "mean": float(sp["mean"]), "lo": float(sp["lo"]), "hi": float(sp["hi"]),

def verify_freeze(exp_dir: Path, repo_root: Path = REPO_ROOT) -> dict:
    reg_p = exp_dir / "REGISTRATION.json"
    if not reg_p.exists():
        raise RuntimeError(f"Freeze check failed: missing {reg_p}")
    reg = json.loads(reg_p.read_text(encoding="utf-8"))
    commit = str(reg.get("registration_commit", ""))
    if len(commit) != 40:
        raise RuntimeError(f"Freeze check failed: invalid registration_commit={commit!r}")
    chk = subprocess.run(
        ["git", "-C", str(repo_root), "cat-file", "-e", f"{commit}^{{commit}}"],
        capture_output=True,
        text=True,
    )
    if chk.returncode != 0:
        raise RuntimeError(f"Freeze check failed: commit {commit} not found in git repo")

    rel_exp = exp_dir.resolve().relative_to(repo_root.resolve()).as_posix()
    fmap = reg.get("files_sha256", {})
    for rel in REQUIRED_FROZEN_FILES:
        if rel not in fmap:
            raise RuntimeError(f"Freeze check failed: {rel} missing from REGISTRATION.json")
        fp = exp_dir / rel
        if not fp.exists():
            raise RuntimeError(f"Freeze check failed: {fp} missing on disk")
        actual = sha256_file(fp)
        if actual != fmap[rel]:
            raise RuntimeError(f"Freeze check failed: working-tree SHA mismatch on {rel}")
        blob = subprocess.run(
            ["git", "-C", str(repo_root), "show", f"{commit}:{rel_exp}/{rel}"],
            capture_output=True,
        )
        if blob.returncode != 0:
            raise RuntimeError(f"Freeze check failed: {rel} not committed at {commit}")
        blob_sha = sha256_bytes(blob.stdout)
        if blob_sha != fmap[rel]:
            raise RuntimeError(f"Freeze check failed: Git blob SHA mismatch on {rel} at {commit}")
    return reg


def floor_renorm(p: np.ndarray) -> np.ndarray:

def summarize_boot(arr: np.ndarray) -> dict:
    arr = np.asarray(arr, dtype=np.float64)
    b = len(arr)
    p_up = (1.0 + float(np.sum(arr <= 0.0))) / (b + 1.0)
    p_dn = (1.0 + float(np.sum(arr >= 0.0))) / (b + 1.0)
    p2 = min(1.0, 2.0 * min(p_up, p_dn))
    return {
        "mean": float(np.mean(arr)),
        "median": float(np.median(arr)),
        "lo": float(np.percentile(arr, 2.5)),
        "hi": float(np.percentile(arr, 97.5)),
        "p_unadj": float(p2),
    }


def apply_verdict(sp_stat: dict, pe_stat: dict, margin_sp: float = MARGIN_SP) -> str:
    """Mutually exclusive decision rule (REFUTED checked first, then CONFIRMED, else INCONCLUSIVE)."""
    for st in (sp_stat, pe_stat):
        if not all(math.isfinite(st[k]) for k in ("mean", "hi", "p_holm")):
            return "INCONCLUSIVE"
    for st in (sp_stat, pe_stat):
        if (st["mean"] < 0.0 and st["p_holm"] < 0.05) or (st["hi"] < margin_sp):
            return "REFUTED"
-rw-r--r--  1 brandomiranda  staff    45K Dec 22 13:20 paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/main.log
-rw-r--r--  1 brandomiranda  staff   419K Dec 22 13:20 paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/main.pdf
-rw-r--r--  1 brandomiranda  staff   5.7K Dec 22 13:19 paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/main.tex
-rw-r--r--  1 brandomiranda  staff   8.3K Dec 22 13:17 paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/01_intro.tex
-rw-r--r--  1 brandomiranda  staff   7.5K Dec 22 12:31 paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/02_theory.tex
-rw-r--r--  1 brandomiranda  staff   5.6K Dec 21 17:13 paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/03_methods.tex
-rw-r--r--  1 brandomiranda  staff   8.5K Dec 21 17:13 paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/04_results.tex
-rw-r--r--  1 brandomiranda  staff   9.4K Dec 22 13:19 paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/04b_stress_tests.tex
-rw-r--r--  1 brandomiranda  staff   1.7K Dec 21 17:13 paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/05_related.tex
-rw-r--r--  1 brandomiranda  staff   1.6K Dec 22 13:19 paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/06_limits.tex
-rw-r--r--  1 brandomiranda  staff   6.0K Dec 22 12:37 paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/A_appendix.tex
-rw-r--r--  1 brandomiranda  staff    28K Dec 22 13:18 paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/B_overnight_appendix.tex

exec
/bin/zsh -lc "export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0; a=(experiments/114_*); b=(experiments/115_*); c=(experiments/101_*); p=(paper_latex_and_notes/ICML2027_*); ls -d ~/uv_envs/*/lib/python*/site-packages/{scipy,numpy}(N); ls -la /usr/local/bin/*python* |head; rg -n 'scipy|def dl_|def family_' "'$c/scripts/run_exp101.py; head -32 $b/scripts/run_exp115*; head -45 $a/scripts/run_exp114.py; sed -n '"'450,571p' "'$a/scripts/run_exp114.py; sed -n '"'220,224p' "'$p/sections/B*; arch -x86_64 python3 -B -c '"'
import sys,json,runpy,pathlib
from unittest.mock import patch
f=pathlib.Path(sys.argv[1])
m=runpy.run_path(str(f))
with patch.object(pathlib.Path,\"write_text\",lambda p,data,**kw:print(\"matches file\",json.loads(data)==json.loads(p.read_text()))):
 for _ in range(2): m[\"main\"]()
' "'$b/scripts/numerical*.py' in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals
 succeeded in 6193ms:
/Users/brandomiranda/uv_envs/cert-judge/lib/python3.11/site-packages/numpy
/Users/brandomiranda/uv_envs/cert-judge/lib/python3.11/site-packages/scipy
/Users/brandomiranda/uv_envs/dark-matter2/lib/python3.11/site-packages/numpy
/Users/brandomiranda/uv_envs/dark-matter2/lib/python3.11/site-packages/scipy
/Users/brandomiranda/uv_envs/no-gold-ref-judge/lib/python3.11/site-packages/numpy
/Users/brandomiranda/uv_envs/no-gold-ref-judge/lib/python3.11/site-packages/scipy
/Users/brandomiranda/uv_envs/openreview-uu/lib/python3.11/site-packages/numpy
/Users/brandomiranda/uv_envs/self_opt_data_gen/lib/python3.11/site-packages/numpy
/Users/brandomiranda/uv_envs/self_opt_data_gen/lib/python3.11/site-packages/scipy
/Users/brandomiranda/uv_envs/veribench/lib/python3.11/site-packages/numpy
/Users/brandomiranda/uv_envs/veribench/lib/python3.11/site-packages/scipy
/Users/brandomiranda/uv_envs/zip-mix/lib/python3.11/site-packages/numpy
/Users/brandomiranda/uv_envs/zip-mix/lib/python3.11/site-packages/scipy
-rwxr-xr-x  1 brandomiranda  admin  247 Jan  7  2020 /usr/local/bin/ipython
-rwxr-xr-x  1 brandomiranda  admin  247 Jan  7  2020 /usr/local/bin/ipython3
lrwxr-xr-x@ 1 brandomiranda  admin   39 Feb  2  2026 /usr/local/bin/python-build -> ../Cellar/pyenv/2.6.20/bin/python-build
lrwxr-xr-x  1 root           wheel   70 May  5  2025 /usr/local/bin/python3 -> ../../../Library/Frameworks/Python.framework/Versions/3.11/bin/python3
lrwxr-xr-x  1 root           wheel   77 May  5  2025 /usr/local/bin/python3-config -> ../../../Library/Frameworks/Python.framework/Versions/3.11/bin/python3-config
lrwxr-xr-x  1 root           wheel   78 May  5  2025 /usr/local/bin/python3-intel64 -> ../../../Library/Frameworks/Python.framework/Versions/3.11/bin/python3-intel64
lrwxr-xr-x  1 root           wheel   73 May  5  2025 /usr/local/bin/python3.11 -> ../../../Library/Frameworks/Python.framework/Versions/3.11/bin/python3.11
lrwxr-xr-x  1 root           wheel   80 May  5  2025 /usr/local/bin/python3.11-config -> ../../../Library/Frameworks/Python.framework/Versions/3.11/bin/python3.11-config
lrwxr-xr-x  1 root           wheel   81 May  5  2025 /usr/local/bin/python3.11-intel64 -> ../../../Library/Frameworks/Python.framework/Versions/3.11/bin/python3.11-intel64
lrwxr-xr-x  1 brandomiranda  admin   28 Oct  2 20:42 /usr/local/bin/python3.12 -> /opt/homebrew/bin/python3.12
19:from scipy import stats
127:def dl_hksj_meta(y: np.ndarray, se: np.ndarray) -> dict:
187:def family_cluster(rows: list[dict], comp: str) -> tuple[np.ndarray, np.ndarray, list[str]]:
#!/usr/bin/env python3
"""Exp 115B: Real-Judge Mean-Matched Dispersion Audit (K>=3) & Leak-Free 5-Fold Nested CV Recalibration Phase Diagram.

Read-only post hoc mechanism synthesis across frozen frontier & open-weight datasets:
  - Exp 112/112b HelpSteer2 (Frontier-6, K=5, prompt-cluster-disjoint)
  - Exp 113A FRANK CNN/DM (Frontier-6, K=2, article-cluster-disjoint)
  - Exp 114 Arena 140k (Frontier-6, K=3, battle-disjoint)
  - Exp 111 CodeSpec-S45 (All-11, K=6, Audit A only)
  - Exp 94 4 open-weight sets (Humicroedit K=4, SBIC K=3, DynaSent R1/R2 K=3)
"""
from __future__ import annotations

import argparse
import gzip
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.optimize import minimize, minimize_scalar
from scipy.stats import rankdata

EXP115_DIR = Path(__file__).resolve().parents[1]
REPO = EXP115_DIR.parents[1]
RESULTS_DIR = EXP115_DIR / "results"
EPS_FLOOR = 1e-6


def floor_renorm(p: np.ndarray) -> np.ndarray:
    p = np.clip(np.asarray(p, dtype=np.float64), 0.0, None)
#!/usr/bin/env python3
"""Confirmatory & secondary analysis for Exp 114 (Arena 140k 6-frontier pairwise preference, K=3).

Enforces 2-step pre-forecast git freeze (verifying BOTH committed Git blobs and working-tree files),
label-table SHA-256 verification, strict simplex validation with provenance binding,
shared precomputed splits across 5-fold CV recalibration modes (200 x 10), and expanded-multiplicity AURC.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize, minimize_scalar
from scipy.stats import rankdata

EXP114_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = EXP114_DIR.parents[1]
MANIFEST_PATH = EXP114_DIR / "manifest/exp114_sample_manifest.json"
AUDIT_PATH = EXP114_DIR / "manifest/sample_audit.json"
LABELS_CACHE = Path("/tmp/exp114_labels_private.jsonl")
FORECAST_DIR = EXP114_DIR / "forecasts"
RESULTS_DIR = EXP114_DIR / "results"

EPS_FLOOR = 1e-6
USABILITY_MIN_FRAC = 0.95
MARGIN_SP = 1.0
REGISTERED_REPS = 1000
REGISTERED_SPLITS = 50
REGISTERED_SEED = 202612114
REGISTERED_RECAL_REPS = 200
REGISTERED_RECAL_SPLITS = 10

REQUIRED_FROZEN_FILES = (
    "PROTOCOL.md",
    "manifest/exp114_sample_manifest.json",
    "manifest/sample_audit.json",
    "scripts/prepare_exp114_data.py",
    "scripts/elicit_frontier_exp114.py",
def run_bootstrap_block(
    Q: np.ndarray,
    y: np.ndarray,
    h: np.ndarray,
    budgets: tuple[int, ...],
    reps: int,
    splits: int,
    seed: int,
    run_recal_cv: bool = True,
    recal_reps: int = REGISTERED_RECAL_REPS,
    recal_splits: int = REGISTERED_RECAL_SPLITS,
) -> dict:
    J, N, _ = Q.shape
    rng = np.random.default_rng(seed)

    rps_mat = np.stack([rps_k3(Q[j], h) for j in range(J)], axis=0)
    ce_mat = np.stack([ce_k3(Q[j], h) for j in range(J)], axis=0)
    tvd_mat = np.stack([tvd_k3(Q[j], h) for j in range(J)], axis=0)
    mu_mat = np.einsum("jnk,k->jn", Q, GRADES)
    pred_mat = np.argmax(Q, axis=-1)
    logQ = np.log(np.clip(Q, EPS_FLOOR, 1.0))
    y_f = y.astype(np.float64)

    out_budgets: dict[int, dict[str, np.ndarray]] = {}
    cap_counts = {n: 0 for n in budgets}
    min_val_uniq = 10**9
    for n in budgets:
        out_budgets[n] = {
            k: np.zeros(reps, dtype=np.float64)
            for k in (
                "sp_nrps", "pe_nrps", "sp_ce", "pe_ce", "sp_tvd", "pe_tvd",
                "valpos_sp_nrps", "valpos_pe_nrps", "valpos_fb",
            )
        }

    agree_res = {k: np.zeros(reps, dtype=np.float64) for k in ("acc_nrps", "kappa_nrps", "acc_ce", "kappa_ce")}
    down_keys = ("left_mae", "tie_mae", "right_mae", "acc_3way", "aurc")
    down_res = {f"{comp}_{dk}": np.zeros(reps, dtype=np.float64) for comp in ("sp", "pe") for dk in down_keys}
    pick_counts = {sel: np.zeros(J, dtype=np.int64) for sel in ("nrps", "spearman", "pearson", "acc", "kappa")}

    for r in range(reps):
        draw = rng.integers(0, N, size=N)
        uniq, counts = np.unique(draw, return_counts=True)
        u_len = len(uniq)
        half = u_len // 2

        acc_b = {n: {k: 0.0 for k in out_budgets[n]} for n in budgets}
        acc_ag = {k: 0.0 for k in agree_res}
        acc_dn = {k: 0.0 for k in down_res}

        for _ in range(splits):
            perm = rng.permutation(u_len)
            val_u = uniq[perm[:half]]
            tst_u = uniq[perm[half:]]
            tst_mult = counts[perm[half:]]
            tst_w_norm = tst_mult.astype(np.float64) / float(np.sum(tst_mult))
            min_val_uniq = min(min_val_uniq, len(val_u))

            emp_val = np.mean(h[val_u], axis=0)
            base_tst_rps = float(np.sum(tst_w_norm * rps_k3(np.broadcast_to(emp_val, (len(tst_u), 3)), h[tst_u])))
            scale = 100.0 / base_tst_rps

            tst_rps_j = rps_mat[:, tst_u] @ tst_w_norm
            tst_ce_j = ce_mat[:, tst_u] @ tst_w_norm
            tst_tvd_j = tvd_mat[:, tst_u] @ tst_w_norm

            emp_tst = h[tst_u].T @ tst_w_norm
            j_left_mae = np.abs(np.einsum("jn,n->j", Q[:, tst_u, 0], tst_w_norm) - emp_tst[0])
            j_tie_mae = np.abs(np.einsum("jn,n->j", Q[:, tst_u, 1], tst_w_norm) - emp_tst[1])
            j_right_mae = np.abs(np.einsum("jn,n->j", Q[:, tst_u, 2], tst_w_norm) - emp_tst[2])
            j_acc3 = (pred_mat[:, tst_u] == y[tst_u][None, :]) @ tst_w_norm
            j_aurc = np.array([expanded_aurc(Q[j, tst_u], y[tst_u], tst_mult) for j in range(J)], dtype=np.float64)

            val_perm = rng.permutation(val_u)
            for n in budgets:
                n_eff = min(n, len(val_perm))
                if n_eff < n:
                    cap_counts[n] += 1
                v_idx = val_perm[:n_eff]
                yv = y[v_idx]
                yvf = y_f[v_idx]

                v_rps = np.mean(rps_mat[:, v_idx], axis=1)
                v_sp = np.array([spearman_vec(mu_mat[j, v_idx], yvf) for j in range(J)])
                v_pe = np.array([pearson_vec(mu_mat[j, v_idx], yvf) for j in range(J)])

                j_r = pick_max(-v_rps, rng)
                j_s = pick_max(v_sp, rng)
                j_p = pick_max(v_pe, rng)

                acc_b[n]["sp_nrps"] += scale * (tst_rps_j[j_s] - tst_rps_j[j_r])
                acc_b[n]["pe_nrps"] += scale * (tst_rps_j[j_p] - tst_rps_j[j_r])
                acc_b[n]["sp_ce"] += tst_ce_j[j_s] - tst_ce_j[j_r]
                acc_b[n]["pe_ce"] += tst_ce_j[j_p] - tst_ce_j[j_r]
                acc_b[n]["sp_tvd"] += 100.0 * (tst_tvd_j[j_s] - tst_tvd_j[j_r])
                acc_b[n]["pe_tvd"] += 100.0 * (tst_tvd_j[j_p] - tst_tvd_j[j_r])

                emp_v = np.mean(h[v_idx], axis=0)
                base_v_rps = float(np.mean(rps_k3(np.broadcast_to(emp_v, (n_eff, 3)), h[v_idx])))
                elig = np.where(v_rps < base_v_rps)[0]
                if len(elig) < 2:
                    elig = np.arange(J)
                    acc_b[n]["valpos_fb"] += 1.0
                jr_e = elig[pick_max(-v_rps[elig], rng)]
                js_e = elig[pick_max(v_sp[elig], rng)]
                jp_e = elig[pick_max(v_pe[elig], rng)]
                acc_b[n]["valpos_sp_nrps"] += scale * (tst_rps_j[js_e] - tst_rps_j[jr_e])
                acc_b[n]["valpos_pe_nrps"] += scale * (tst_rps_j[jp_e] - tst_rps_j[jr_e])

                if n == 100:
                    v_acc = np.mean(pred_mat[:, v_idx] == yv[None, :], axis=1)
                    v_kap = np.array([linear_cohen_kappa(pred_mat[j, v_idx], yv, k=3) for j in range(J)])
                    j_a = pick_max(v_acc, rng)
                    j_k = pick_max(v_kap, rng)

                    pick_counts["nrps"][j_r] += 1
                    pick_counts["spearman"][j_s] += 1
                    pick_counts["pearson"][j_p] += 1
                    pick_counts["acc"][j_a] += 1
                    pick_counts["kappa"][j_k] += 1

                    acc_ag["acc_nrps"] += scale * (tst_rps_j[j_a] - tst_rps_j[j_r])
\label{app:exp114_115}
Exp~114 (\prereg; 2-step pre-forecast freeze prior to any forecast) evaluates homogeneous verbalized 3-simplex forecasts on $T{=}540$ untruncated prompt-disjoint Arena 140k analysis battles ($K{=}3$: left, tie/\texttt{both\_bad}, right; 0/540 truncated). Four frontier judges across 2 companies passed the frozen $\ge 95\%$ usability gate at 540/540 (100\%): \texttt{gemini-4-carbon-low} ($\nRPS{=}0.2116$, $+9.84$~sp, Sp $0.343$, Pe $0.349$), \texttt{gemini-4-neon-low} ($0.2136$, $+8.99$~sp), \texttt{gpt-6.3-astra} ($0.2152$, $+8.31$~sp), and \texttt{gpt-6.2-astra} ($0.2306$, $+1.76$~sp). In contrast to Exp~99 (0/7 OW judges $>$ base rate), all 4/4 frontier judges beat the human base rate ($0.2347$) with near-exact marginal calibration and 70.25\% joint dominance, returning \textbf{REFUTED} under the $+1$~sp practical-absence margin ($+0.14$ $[-0.50,+1.00]$~sp vs Spearman, $+0.12$ $[-0.38,+0.81]$~sp vs Pearson, $p_{\text{Holm}}{=}1.0000$; 0 reversal). Post hoc Exp~114b completes \texttt{claude-opus-5-5} to 540/540 ($0.2111$, $+10.06$~sp, 5/5 $>$ base, 55.70\% dom.), yielding the same \textbf{REFUTED} boundary ($+0.15/+0.04$~sp; \cref{tab:exp114}). Adding Exp~114 to Exp~101 (\texttt{all\_23}) preserves DL $+11.06$ ($p_{\text{HKSJ}}{=}0.0034$, 21/23 pos, 0 CIs $<0$) vs Spearman and $+7.23$ ($p_{\text{HKSJ}}{=}0.0144$, 22/23 pos) vs Pearson (\texttt{dedup\_19} replacing OW HS2/Arena with Frontier HS2/Arena: $+8.55/+5.03$~sp, $p_{\text{HKSJ}}{=}0.0241/0.0663$).

\begin{table}[ht]
\centering
matches file True
{
  "outcome": "passed",
  "exact_witnesses": {
    "rps_P": "49/200",
    "rps_B": "99/400",
    "rps_Qpt": "9/20",
    "skill_P_pct": 1.0101,
    "skill_Qpt_pct": -81.8182,
    "mean_recal_lb_exact": "1/16",
    "all_exact_match": true
  },
  "random_checks": {
    "n_cases": 10000,
    "max_decomp_err": 2.220446049250313e-16,
    "min_mean_recal_excess": 0.06250825064237567,
    "lb_gap_nonneg": true
  }
}
matches file True
{
  "outcome": "passed",
  "exact_witnesses": {
    "rps_P": "49/200",
    "rps_B": "99/400",
    "rps_Qpt": "9/20",
    "skill_P_pct": 1.0101,
    "skill_Qpt_pct": -81.8182,
    "mean_recal_lb_exact": "1/16",
    "all_exact_match": true
  },
  "random_checks": {
    "n_cases": 10000,
    "max_decomp_err": 2.220446049250313e-16,
    "min_mean_recal_excess": 0.06250825064237567,
    "lb_gap_nonneg": true
  }
}

exec
/bin/zsh -lc 'export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0; a=(experiments/114_*); b=(experiments/115_*); c=(experiments/101_*); p=(paper_latex_and_notes/ICML2027_*); file ~/uv_envs/*/lib/python*/site-packages/scipy/special/_ufuncs.*so; ls -l ~/uv_envs/cert-judge/bin/python; head -30 $c/scripts/run_exp101.py; sed -n '"'187,208p' "'$c/scripts/run_exp101.py; ls $p/tests; cat $b/tests/*.py | head -70; ls -lT $a/forecasts/; git log -2 --format='"'%h %p %ci' 2>/dev/null; python3 -B -c '
from pathlib import Path
import json,sys,collections,zipfile,runpy,re
a,b,c,p=map(Path,sys.argv[1:])
f=next(p.glob(\"*.zip\"));z=zipfile.ZipFile(f); print(len(z.namelist()),len(set(z.namelist())),z.testzip(),runpy.run_path(str(p/\"scripts/build_anonymous_supplement.py\"))[\"scan_archive\"](f));print(z.namelist()[:22])
for k in (\"112\",\"113\",\"114\"):
 m=json.loads(next(Path(\"experiments\").glob(k+\"_*/manifest/exp*_sample_manifest.json\")).read_text())
 print(k,collections.Counter(collections.Counter(t[\"article_hash\" if k==\"113\" else \"group_id\"] for t in m[\"tasks\"]).values()))
for path in (next(a.glob(\"results/*.json\")),next(a.glob(\"exp114b*/*.json\"))):
 d=json.loads(path.read_text());print(d[\"reference\"],d[\"joint_dominance_frac\"], d[\"headline_verdict_n100\"],[d[\"primary_as_is\"][\"100\"][\"vs_\"+s+\"_nrps_sp\"] for s in [\"spearman\",\"pearson\"]])
for path in a.glob(\"forecasts/*\"):
 assert z.read(\"experiments/exp114/forecasts/\"+path.name)==path.read_bytes()
op=next(a.glob(\"forecasts/*opus*\"));oc=next(a.glob(\"exp114b*/*jsonl\"));print(len(op.read_bytes().splitlines()),oc.read_bytes().startswith(op.read_bytes()),len(oc.read_bytes().splitlines()))
for data in json.loads((b/\"results/exp115b_synthesis.json\").read_text())[\"audit_b_recal_phase\"]:
 print(data[\"dataset\"],data[\"reps\"],data[\"splits\"],data[\"by_n\"][\"100\"][\"cap_frac\"],data[\"by_n\"][\"100\"][\"cv2p_sp_gain\"], data[\"by_n\"][\"100\"][\"cv2p_pe_gain\"])
' "'$a $b $c $p' in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals
 succeeded in 3879ms:
/Users/brandomiranda/uv_envs/cert-judge/lib/python3.11/site-packages/scipy/special/_ufuncs.cpython-311-darwin.so:        Mach-O 64-bit bundle x86_64
/Users/brandomiranda/uv_envs/dark-matter2/lib/python3.11/site-packages/scipy/special/_ufuncs.cpython-311-darwin.so:      Mach-O 64-bit bundle arm64
/Users/brandomiranda/uv_envs/no-gold-ref-judge/lib/python3.11/site-packages/scipy/special/_ufuncs.cpython-311-darwin.so: Mach-O 64-bit bundle arm64
/Users/brandomiranda/uv_envs/self_opt_data_gen/lib/python3.11/site-packages/scipy/special/_ufuncs.cpython-311-darwin.so: Mach-O 64-bit bundle arm64
/Users/brandomiranda/uv_envs/veribench/lib/python3.11/site-packages/scipy/special/_ufuncs.cpython-311-darwin.so:         Mach-O 64-bit bundle arm64
/Users/brandomiranda/uv_envs/zip-mix/lib/python3.11/site-packages/scipy/special/_ufuncs.cpython-311-darwin.so:           Mach-O 64-bit bundle arm64
lrwxr-xr-x@ 1 brandomiranda  staff  65 Mar 14  2026 /Users/brandomiranda/uv_envs/cert-judge/bin/python -> /Library/Frameworks/Python.framework/Versions/3.11/bin/python3.11
#!/usr/bin/env python3
"""Exp 101: Leave-One-Dataset-Out (LODO) & Random-Effects Meta-Analysis Across All 16 Sets (Exps 93 + 94 + 98).

Reads ONLY frozen committed results from Exps 93, 94, and 98 (n=100 common validation budget).
Computes:
  - Per-dataset regret table (Spearman vs Proper, Pearson vs Proper, skill points)
  - Equal-weight mean, median, trimmed mean, and exact binomial sign test
  - DerSimonian-Laird (DL) and Hartung-Knapp-Sidik-Jonkman (HKSJ) random-effects meta-analysis
  - Cochran's Q, tau^2, I^2, and 95% prediction interval
  - Full 16-row LODO sensitivity analysis (especially dropping Humicroedit and SummEval)
  - Family-clustered meta-analysis (12 independent dataset families)
  - Subgroup breakdowns (Frontier 9, Open-Weight Human-Text 4, Open-Weight LLM-Output 3, All Open-Weight 7)
"""
from __future__ import annotations
import csv, gzip, json, math
from collections import defaultdict
from pathlib import Path
import numpy as np
from scipy import stats

REPO = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "results"
OUT.mkdir(parents=True, exist_ok=True)

FAMILY_MAP = {
    "chaosnli_snli": "ChaosNLI", "chaosnli_mnli": "ChaosNLI", "chaosnli_alphanli": "ChaosNLI",
    "dices350": "DICES", "dices990": "DICES",
    "mhs_hate": "MHS", "wiki_toxicity": "WikiTox", "popquorn_offensiveness": "POPQUORN", "md_agreement": "MD",
    "humicroedit": "Humicroedit", "sbic_offensive": "SBIC",
    "dynasent_r1": "DynaSent", "dynasent_r2": "DynaSent",
def family_cluster(rows: list[dict], comp: str) -> tuple[np.ndarray, np.ndarray, list[str]]:
    by_fam = defaultdict(list)
    for r in rows:
        by_fam[r["family"]].append(r[comp])
    fams = sorted(by_fam.keys())
    y = np.array([np.mean([x["mean"] for x in by_fam[f]]) for f in fams], dtype=float)
    # Conservative SE for within-family average: sqrt(mean(se^2)) (assumes corr=1 within family, conservative!)
    se = np.array([math.sqrt(np.mean([x["se"] ** 2 for x in by_fam[f]])) for f in fams], dtype=float)
    return y, se, fams

def main():
    rows = load_all_16()
    assert len(rows) == 16, f"Expected 16 datasets, got {len(rows)}"

    subgroups = {
        "all_16": rows,
        "all_15_excl_humicroedit": [r for r in rows if r["set"] != "humicroedit"],
        "all_14_excl_humicroedit_summeval": [r for r in rows if r["set"] not in ("humicroedit", "summeval_consistency")],
        "frontier_exp93_9": [r for r in rows if r["exp"] == "Exp93"],
        "open_weight_all_7": [r for r in rows if r["pool"] == "open_weight"],
        "open_weight_human_text_exp94_4": [r for r in rows if r["exp"] == "Exp94"],
        "open_weight_human_text_excl_humicroedit_3": [r for r in rows if r["exp"] == "Exp94" and r["set"] != "humicroedit"],
__pycache__
test_anonymous_supplement.py
"""Unit tests for Exp 115 (mean-matched simplex construction, correlation invariance, and Lean/numerical reports)."""
from __future__ import annotations

import sys
from pathlib import Path
import numpy as np
import pytest

EXP115_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP115_DIR / "scripts"))
import run_exp115_synthesis as S115  # noqa: E402


def test_mean_matched_twins_preserve_mean_and_corr_exactly():
    rng = np.random.default_rng(7)
    K = 5
    vals = np.arange(K, dtype=np.float64)
    Q = rng.dirichlet(np.ones(K), size=(4, 80))
    mu = np.einsum("jnk,k->jn", Q, vals)
    y = rng.uniform(0, K - 1, size=80)

    Q_adj = S115.mean_matched_adjacent(mu, K)
    Q_me = S115.mean_matched_maxent(mu, K)

    assert np.allclose(Q_adj.sum(axis=-1), 1.0, atol=1e-12)
    assert np.allclose(Q_me.sum(axis=-1), 1.0, atol=1e-12)
    assert np.max(np.abs(np.einsum("jnk,k->jn", Q_adj, vals) - mu)) < 1e-12
    assert np.max(np.abs(np.einsum("jnk,k->jn", Q_me, vals) - mu)) < 1e-8
    for j in range(4):
        assert S115.pearson_1d(Q_adj[j] @ vals, y) == pytest.approx(S115.pearson_1d(mu[j], y), abs=1e-12)
        assert S115.spearman_1d(Q_me[j] @ vals, y) == pytest.approx(S115.spearman_1d(mu[j], y), abs=1e-12)
total 1104
-rw-r--r--  1 brandomiranda  staff   79385 Dec 22 12:28:51 2026 anthropic__claude-opus-5-5.jsonl
-rw-r--r--  1 brandomiranda  staff       0 Dec 22 12:21:25 2026 anthropic__claude-sonnet-5-5.jsonl
-rw-r--r--  1 brandomiranda  staff  120485 Dec 22 12:32:59 2026 google__gemini-4-carbon-low.jsonl
-rw-r--r--  1 brandomiranda  staff  119260 Dec 22 12:51:58 2026 google__gemini-4-neon-low.jsonl
-rw-r--r--  1 brandomiranda  staff  117413 Dec 22 12:43:32 2026 openai__gpt-6.2-astra.jsonl
-rw-r--r--  1 brandomiranda  staff  117427 Dec 22 12:32:42 2026 openai__gpt-6.3-astra.jsonl
bb86dc4 21a6420 2026-12-22 12:19:49 -0600
21a6420 4110212 2026-12-22 12:19:49 -0600
98 98 None []
['README_ANONYMOUS_SUPPLEMENT.md', 'paper/algorithm.sty', 'paper/algorithmic.sty', 'paper/fancyhdr.sty', 'paper/figures/fig_forest_h4.tex', 'paper/generated/tab_exp94.tex', 'paper/generated/tab_exp94_h3.tex', 'paper/generated/tab_exp96.tex', 'paper/generated/tab_exp97.tex', 'paper/generated/tab_nine.tex', 'paper/icml2027.bst', 'paper/icml2027.sty', 'paper/main.pdf', 'paper/main.tex', 'paper/refs.bib', 'paper/sections/01_intro.tex', 'paper/sections/02_theory.tex', 'paper/sections/03_methods.tex', 'paper/sections/04_results.tex', 'paper/sections/04b_stress_tests.tex', 'paper/sections/05_related.tex', 'paper/sections/06_limits.tex']
112 Counter({2: 240})
113 Counter({3: 198})
114 Counter({1: 540})
{'n_items': 540, 'emp_left': 0.387037037037037, 'emp_tie': 0.2462962962962963, 'emp_right': 0.36666666666666664, 'base_rate_rps': 0.23473079561042523, 'uniform_rps': 0.23672839506172835, 'n_judges_above_base': 4} 0.7025 REFUTED [{'mean': 0.14029502526443827, 'median': 0.11088616108144175, 'lo': -0.5014588382137174, 'hi': 0.9984707275902673, 'p_unadj': 0.6973026973026973, 'p_holm': 1.0}, {'mean': 0.12489790705383254, 'median': 0.09235748081602867, 'lo': -0.3780783531501575, 'hi': 0.8083558429077323, 'p_unadj': 0.7632367632367633, 'p_holm': 1.0}]
{'n_items': 540, 'emp_left': 0.387037037037037, 'emp_tie': 0.2462962962962963, 'emp_right': 0.36666666666666664, 'base_rate_rps': 0.23473079561042523, 'uniform_rps': 0.23672839506172835, 'n_judges_above_base': 5} 0.557 REFUTED [{'mean': 0.14568142127027414, 'median': 0.07759685464822277, 'lo': -0.677145542054, 'hi': 1.3044161390267428, 'p_unadj': 0.8191808191808192, 'p_holm': 1.0}, {'mean': 0.03558595094747317, 'median': 0.0021583247651602534, 'lo': -0.614431747988838, 'hi': 0.9277556129094848, 'p_unadj': 0.997002997002997, 'p_holm': 1.0}]
359 True 540
helpsteer2_frontier6 60 5 0.0 {'mean': 0.507, 'lo': -1.404, 'hi': 3.316} {'mean': 0.349, 'lo': -0.94, 'hi': 2.018}
frank_cnndm_frontier6 60 5 0.0 {'mean': 0.247, 'lo': -1.068, 'hi': 2.152} {'mean': -0.07, 'lo': -1.29, 'hi': 0.82}
arena140k_frontier6 60 5 0.0 {'mean': -0.086, 'lo': -1.447, 'hi': 1.079} {'mean': -0.132, 'lo': -1.173, 'hi': 0.905}
exp94_dynasent_r1 60 5 0.0 {'mean': 2.576, 'lo': -0.229, 'hi': 5.746} {'mean': 1.777, 'lo': -0.596, 'hi': 4.77}
exp94_dynasent_r2 60 5 0.0 {'mean': 3.333, 'lo': -0.145, 'hi': 7.31} {'mean': 3.518, 'lo': 0.57, 'hi': 7.741}
exp94_humicroedit 60 5 0.0 {'mean': 1.56, 'lo': -0.019, 'hi': 3.189} {'mean': 1.406, 'lo': 0.224, 'hi': 2.998}
exp94_sbic_offensive 60 5 0.0 {'mean': 15.489, 'lo': 9.695, 'hi': 20.38} {'mean': 9.666, 'lo': 3.042, 'hi': 15.696}

exec
/bin/zsh -lc 'export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0; a=(experiments/114_*); b=(experiments/115_*); c=(experiments/101_*); p=(paper_latex_and_notes/ICML2027_*); py=~/uv_envs/veribench/bin/python; $py -c '"'import scipy,numpy;from scipy.stats import rankdata;print(scipy.__version__,numpy.__version__);import pytest'; sed -n '85,118p;199,233p;277,291p' "'$b/lean/OrdinalShape115.lean; sed -n '"'351,382p' "'$b/scripts/run_exp115*; cat $a/PROTOCOL.md |tail -20; sed -n '"'122,170p' "'$b/scripts/run_exp115*; cat $p/tests/*.py |head -70' in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals
 succeeded in 2298ms:
1.16.3 2.2.6
theorem ordinalRPS_strictly_proper {K : ℕ} (hK : 0 < K) (q p : Fin (K + 1) → ℝ)
    (hp : ∑ y : Fin (K + 1), p y = 1) :
    expectedRPS p p ≤ expectedRPS q p ∧
    (expectedRPS q p = expectedRPS p p ↔ ∀ c : Fin K, cdf q c = cdf p c) := by
  have hKpos : (0 : ℝ) < (K : ℝ) := Nat.cast_pos.mpr hK
  have hdec := ordinalRPS_proper_decomp q p hp
  have hnn : 0 ≤ cdfDistSq q p := by
    unfold cdfDistSq
    exact div_nonneg (Finset.sum_nonneg (fun c _ => sq_nonneg _)) hKpos.le
  refine ⟨by linarith, ?_⟩
  rw [hdec]
  constructor
  · intro heq
    have hz : cdfDistSq q p = 0 := by linarith
    unfold cdfDistSq at hz
    have hsum0 : ∑ c : Fin K, (cdf q c - cdf p c) ^ 2 = 0 := by
      exact (div_eq_zero_iff.mp hz).resolve_right hKpos.ne'
    intro c
    have hc0 : (cdf q c - cdf p c) ^ 2 = 0 :=
      (Finset.sum_eq_zero_iff_of_nonneg (fun j _ => sq_nonneg _)).mp hsum0 c (Finset.mem_univ c)
    exact sub_eq_zero.mp (sq_eq_zero_iff.mp hc0)
  · intro hall
    have hz : cdfDistSq q p = 0 := by
      unfold cdfDistSq
      simp [hall]
    linarith

lemma cdf_eq_imp_pmf_eq {K : ℕ} (q p : Fin (K + 1) → ℝ)
    (hq : ∑ y : Fin (K + 1), q y = 1) (hp : ∑ y : Fin (K + 1), p y = 1)
    (hcdf : ∀ c : Fin K, cdf q c = cdf p c) :
    ∀ y : Fin (K + 1), q y = p y := by
  have hprefix : ∀ m : ℕ, m ≤ K →
      (∑ k : Fin (K + 1), if k.val ≤ m then q k else 0) =
      (∑ k : Fin (K + 1), if k.val ≤ m then p k else 0) := by

theorem mean_equiv_corr_and_scalar_recal_blind {M K : ℕ}
    (Q1 Q2 P : Fin M → Fin (K + 1) → ℝ)
    (heq : ∀ i : Fin M, expGrade (Q1 i) = expGrade (Q2 i)) :
    trueCorr (fun i => expGrade (Q1 i)) (fun i => expGrade (P i)) =
      trueCorr (fun i => expGrade (Q2 i)) (fun i => expGrade (P i)) ∧
    meanM (fun i => (expGrade (Q1 i) - expGrade (P i)) ^ 2) =
      meanM (fun i => (expGrade (Q2 i) - expGrade (P i)) ^ 2) ∧
    (∀ F : ℝ → (Fin (K + 1) → ℝ),
      meanExpectedRPS (fun i => F (expGrade (Q1 i))) P =
      meanExpectedRPS (fun i => F (expGrade (Q2 i))) P) := by
  have hfun : (fun i => expGrade (Q1 i)) = (fun i => expGrade (Q2 i)) := funext heq
  refine ⟨?_, ?_, ?_⟩
  · rw [hfun]
  · simp only [heq]
  · intro F; simp only [heq]

/-! ## 3. Explicit K = 3 simplex witness: trueCorr = 1 & 0 scalar MSE yet NEGATIVE nRPS skill -/

def Pwit : Fin 2 → Fin 3 → ℝ := ![ ![1/2, 0, 1/2], ![2/5, 0, 3/5] ]
def Qpt  : Fin 2 → Fin 3 → ℝ := ![ ![0, 1, 0],     ![0, 4/5, 1/5] ]
def Bbase : Fin 2 → Fin 3 → ℝ := ![ ![9/20, 0, 11/20], ![9/20, 0, 11/20] ]

theorem ordinal_k3_mean_matched_neg_skill_witness :
    (∀ i, ∑ k : Fin 3, Pwit i k = 1) ∧
    (∀ i, ∑ k : Fin 3, Qpt i k = 1) ∧
    (∀ i, expGrade (Qpt i) = expGrade (Pwit i)) ∧
    trueCorr (fun i => expGrade (Qpt i)) (fun i => expGrade (Pwit i)) = 1 ∧
    meanExpectedRPS Pwit Pwit < meanExpectedRPS Bbase Pwit ∧
    meanExpectedRPS Bbase Pwit < meanExpectedRPS Qpt Pwit := by
  have hPsum0 : ∑ k : Fin 3, Pwit 0 k = 1 := by simp [Pwit, Fin.sum_univ_three]; norm_num
  have hPsum1 : ∑ k : Fin 3, Pwit 1 k = 1 := by simp [Pwit, Fin.sum_univ_three]; norm_num
  have hPsum : ∀ i : Fin 2, ∑ k : Fin 3, Pwit i k = 1 := Fin.forall_fin_two.mpr ⟨hPsum0, hPsum1⟩
  have hQsum0 : ∑ k : Fin 3, Qpt 0 k = 1 := by simp [Qpt, Fin.sum_univ_three]
  have hQsum1 : ∑ k : Fin 3, Qpt 1 k = 1 := by simp [Qpt, Fin.sum_univ_three]; norm_num
theorem ordinal_k3_any_mean_recal_lower_bound (F : ℝ → (Fin 3 → ℝ)) :
    expGrade Pcons = 1 ∧
    expGrade Ppol = 1 ∧
    (1/16 : ℝ) ≤ (cdfDistSq (F (expGrade Pcons)) Pcons + cdfDistSq (F (expGrade Ppol)) Ppol) / 2 := by
  have h1 : expGrade Pcons = 1 := by simp [expGrade, Pcons, Fin.sum_univ_three]
  have h2 : expGrade Ppol = 1 := by simp [expGrade, Ppol, Fin.sum_univ_three]
  refine ⟨h1, h2, ?_⟩
  rw [h1, h2]
  set q : Fin 3 → ℝ := F 1
  have hc0_cons : cdf Pcons 0 = 0 := by simp [cdf, Pcons]
  have hc1_cons : cdf Pcons 1 = 1 := by simp [cdf, Pcons, Fin.sum_univ_three]
  have hc0_pol : cdf Ppol 0 = 1/2 := by simp [cdf, Ppol]
  have hc1_pol : cdf Ppol 1 = 1/2 := by simp [cdf, Ppol, Fin.sum_univ_three]
  have hd_cons : cdfDistSq q Pcons = ((cdf q 0 - 0) ^ 2 + (cdf q 1 - 1) ^ 2) / 2 := by
    simp [cdfDistSq, Fin.sum_univ_two, hc0_cons, hc1_cons]
            "full_minus_adj_sp": 100.0 * (r_adj - r_full) / base_rps,
            "full_minus_maxent_sp": 100.0 * (r_me - r_full) / base_rps,
        }
        if is_multi and np.sum(hi_mask) >= 20 and np.sum(lo_mask) >= 20:
            base_hi = float(np.mean(rps_vec(np.broadcast_to(np.mean(H[hi_mask], axis=0), H[hi_mask].shape), H[hi_mask])))
            base_lo = float(np.mean(rps_vec(np.broadcast_to(np.mean(H[lo_mask], axis=0), H[lo_mask].shape), H[lo_mask])))
            entry["hi_disagree_full_minus_adj_sp"] = 100.0 * (float(np.mean(rps_vec(Q_adj[j, hi_mask], H[hi_mask]))) - float(np.mean(rps_vec(Q[j, hi_mask], H[hi_mask])))) / base_hi
            entry["lo_disagree_full_minus_adj_sp"] = 100.0 * (float(np.mean(rps_vec(Q_adj[j, lo_mask], H[lo_mask]))) - float(np.mean(rps_vec(Q[j, lo_mask], H[lo_mask])))) / base_lo
            entry["hi_disagree_full_minus_maxent_sp"] = 100.0 * (float(np.mean(rps_vec(Q_me[j, hi_mask], H[hi_mask]))) - float(np.mean(rps_vec(Q[j, hi_mask], H[hi_mask])))) / base_hi
        per_judge.append(entry)

    return {
        "dataset": ds["name"],
        "K": K,
        "N": int(N),
        "J": int(J),
        "is_multi_rater": is_multi,
        "max_abs_dmu_adj": max_dmu_adj,
        "max_abs_dmu_maxent": max_dmu_me,
        "max_abs_corr_diff": max(max_dsp, max_dpe),
        "mean_full_minus_adj_sp": float(np.mean([r["full_minus_adj_sp"] for r in per_judge])),
        "mean_full_minus_maxent_sp": float(np.mean([r["full_minus_maxent_sp"] for r in per_judge])),
        "n_judges_full_beats_adj": sum(1 for r in per_judge if r["full_minus_adj_sp"] > 0),
        "n_judges_full_beats_maxent": sum(1 for r in per_judge if r["full_minus_maxent_sp"] > 0),
        "mean_hi_disagree_full_minus_adj_sp": float(np.mean([r["hi_disagree_full_minus_adj_sp"] for r in per_judge])) if (is_multi and "hi_disagree_full_minus_adj_sp" in per_judge[0]) else None,
        "mean_lo_disagree_full_minus_adj_sp": float(np.mean([r["lo_disagree_full_minus_adj_sp"] for r in per_judge])) if (is_multi and "lo_disagree_full_minus_adj_sp" in per_judge[0]) else None,
        "per_judge": per_judge,
    }


# --- Audit B: Leak-Free 5-Fold Nested CV Recalibration Phase Diagram ---
def run_audit_b_recal_phase(ds: dict, budgets: tuple[int, ...] = (25, 50, 100, 200), reps: int = 120, splits: int = 5, seed: int = 202612115) -> dict:
- `anthropic__claude-sonnet-5-5` (`stanford-claude`, `~/.claude-su`, `effort=low`, `--tools ""`)
- `google__gemini-4-carbon-low` (`personal-google-agy`, `agy`, `useG1Credits:false`)
- `google__gemini-4-neon-low` (`personal-google-agy`, `agy`, `useG1Credits:false`)
- **Strict usability & provenance gate:** Every confirmatory forecast record is bound to `registration_commit`, `judge`, and `batch_id`, validated by a shared strict simplex validator rejecting JSON booleans, non-finite values, malformed vectors, and duplicate task IDs. Exploratory runs write to `forecasts_exploratory/` and can never enter confirmatory `forecasts/`. Gate: `>= 95%` valid unique simplexes (`>= 513/540`), `>= 4` usable judges across `>= 2` companies; missing (`<= 5%`) imputed to uniform `[1/3, 1/3, 1/3]`, floored at `1e-6` and renormalized.
- **2-step pre-forecast freeze:** `verify_freeze()` enforces that `REGISTRATION.json` references a committed `registration_commit` whose Git blobs AND working-tree files match every `REQUIRED_FROZEN_FILES` SHA-256 (including `manifest/sample_audit.json`).

## 4. Confirmatory Hypotheses, Secondaries & Mutually Exclusive Decision Rule
- **Bootstrap & splits (`seed = 202612114`):** `B = 1,000` outer prompt-cluster bootstrap replicates (`540` battles resampled with replacement -> ~`342` unique battles) × `50` random 50/50 unique-battle splits (~`171` unique validation battles, ~`171` unique test battles weighted by outer bootstrap multiplicity `mult[g]`). Primary validation budget `n = 100` distinct battles (`min(n, len(val_uniq))`; for `n = 100`, `100%` uncapped across splits; for `n <= 200` secondary, distinct-item cap is explicitly logged). Pool-half base-rate denominator for skill-point normalization is estimated on `val_u` (matching `Exp 99`, `Exp 112`, and `Exp 113A`).
- **Primary Confirmatory Family (`H114-primary`, 2-test two-sided Holm at $\alpha = 0.05$):** At `n = 100`, selecting an as-is frontier judge by minimum single-vote normalized ordinal `RPS` ($K = 3$) achieves strictly lower held-out `nRPS` regret (in skill points relative to held-out human base-rate `RPS`) than both (a) maximum Spearman correlation and (b) maximum Pearson correlation of expected label $\mu_q = 0 \cdot p_0 + 1 \cdot p_1 + 2 \cdot p_2$ with the human vote.
  - **Mutually exclusive decision rule (evaluated in order, matching `Exps 99, 112, 113A`):**
    1. `REFUTED` if either comparator is negative and Holm-significant ($p_{\text{Holm}} < 0.05$) OR either upper 95% CI bound is `< +1.0` sp (practical-absence margin);
    2. else `CONFIRMED` if both effects are positive, both $p_{\text{Holm}} < 0.05$, and both upper 95% CI bounds are `>= +1.0` sp;
    3. else `INCONCLUSIVE`.
- **Pre-Specified Secondary Families (each family carries its own 2-test Holm adjustment; descriptive and cannot rescue or overturn the primary verdict):**
  1. **Pairwise Arena Agreement Comparators (`H114-agreement`, 2-test Holm at `n = 100`):** `nRPS` selection vs (a) maximum 3-way hard accuracy (`argmax_acc`) and (b) maximum linear-weighted Cohen's $\kappa$ (`cohen_kappa_linear`).
  2. **Leak-Free 5-Fold Cross-Validated Recalibration (`H114-cv-recal`, `200` outer replicates × `10` splits = `2,000` shared splits across both modes and comparators at `n = 100`; separate 2-test Holm per mode):** Fits `1-param` ordinal exponential tilt $q_{j,k} \propto p_{j,k}\exp(\hat{\delta}_j k)$ ($\hat{\delta}_j \in [-5, 5]$, L2 penalty `1e-4 * d^2`) and `2-param` temperature+tilt $q_{j,k} \propto p_{j,k}^{\hat{\tau}_j}\exp(\hat{\delta}_j k)$ ($\hat{\tau}_j \in [0.1, 5.0]$, $\hat{\delta}_j \in [-5, 5]$, L2 penalty `1e-3 * ((tau - 1)^2 + d^2)`) by NLL on the `n = 100` validation votes; compares **5-fold out-of-fold validation `nRPS`** selection vs raw `{Spearman, Pearson}` selection, both deploying the full-`n` recalibrator of their chosen judge on held-out test `nRPS`. Also reports naive in-sample recalibrated selection and the held-out selection-performance difference (`in-sample minus 5-fold CV`).
  3. **Leak-free above-base-rate filter (`val_skill > 0`, 2-test Holm at `n = 100`):** Restricts candidate judges on each split to those beating the validation base-rate `nRPS` on `v_idx` (`< 2` passing falls back to the full usable pool).
  4. **`no_both_bad` sensitivity:** Restricts to battles whose `raw_winner != "both_bad"` (`1,000 × 50`, matching `Exp 99` secondary).
  5. **Downstream Leaderboard & Calibration Decisions (`H114-downstream`, separate 2-test Holm per metric, weighted by outer multiplicity `mult[g]` with exact expanded multiplicities for AURC and deterministic mergesort tie-breaking):** Held-out left-win-rate MAE, tie-rate MAE, right-win-rate MAE, 3-way hard prediction accuracy, and selective-abstention AURC.
  6. **Additional descriptive summaries:** Budgets `n in {25, 50, 100, <=200}`, `CE` (`nats`), `TVD` (`×100`), position-bias `[mean p_left, p_tie, p_right]` vs human shares, and per-judge skill vs base rate (reporting explicit qualifier if all judges trail base rate).
    logits = logits - np.max(logits, axis=-1, keepdims=True)
    e = np.exp(logits)
    return floor_renorm(e / np.sum(e, axis=-1, keepdims=True))


def fit_temp_tilt_2p_k(log_q: np.ndarray, y: np.ndarray, vals: np.ndarray) -> tuple[float, float]:
    """L-BFGS-B with exact analytical gradient (jac=True) for 6x speedup."""
    n_idx = np.arange(len(y))
    lq_y = log_q[n_idx, y]
    y_mean = float(np.mean(y))
    lq_y_mean = float(np.mean(lq_y))

    def nll_and_grad(params: np.ndarray) -> tuple[float, np.ndarray]:
        tau, d = float(params[0]), float(params[1])
        logits = tau * log_q + d * vals[None, :]
        m = np.max(logits, axis=-1, keepdims=True)
        e = np.exp(logits - m)
        s = np.sum(e, axis=-1, keepdims=True)
        q = e / s
        lse = np.log(s[:, 0]) + m[:, 0]
        loss = float(np.mean(lse - logits[n_idx, y])) + 1e-3 * ((tau - 1.0) ** 2 + d * d)
        g_tau = float(np.mean(np.sum(q * log_q, axis=-1))) - lq_y_mean + 2e-3 * (tau - 1.0)
        g_d = float(np.mean(q @ vals)) - y_mean + 2e-3 * d
        return loss, np.array([g_tau, g_d], dtype=np.float64)

    res = minimize(nll_and_grad, x0=np.array([1.0, 0.0]), jac=True, bounds=[(0.1, 5.0), (-5.0, 5.0)], method="L-BFGS-B")
    if res.success and np.all(np.isfinite(res.x)):
        return float(res.x[0]), float(res.x[1])
    return 1.0, 0.0


def apply_temp_tilt_2p_k(log_q: np.ndarray, tau: float, delta: float, vals: np.ndarray) -> np.ndarray:
    logits = tau * log_q + delta * vals[None, :]
    logits = logits - np.max(logits, axis=-1, keepdims=True)
    e = np.exp(logits)
    return floor_renorm(e / np.sum(e, axis=-1, keepdims=True))


def cv5_oof_nrps(log_q: np.ndarray, y: np.ndarray, h_oh: np.ndarray, vals: np.ndarray, mode: str) -> float:
    n = len(y)
    oof = np.empty(n, dtype=np.float64)
    for f in range(5):
        vm = (np.arange(n) % 5) == f
        tm = ~vm
        if mode == "1p":
            d = fit_tilt_1p_k(log_q[tm], y[tm], vals)
            qv = apply_tilt_1p_k(log_q[vm], d, vals)
        else:
            tau, d = fit_temp_tilt_2p_k(log_q[tm], y[tm], vals)
"""Tests for the double-blind ICML 2027 anonymized supplementary archive builder."""
from __future__ import annotations

import importlib.util
import zipfile
from pathlib import Path

SCRIPT_PATH = Path(__file__).resolve().parents[1] / "scripts" / "build_anonymous_supplement.py"
spec = importlib.util.spec_from_file_location("build_anonymous_supplement", SCRIPT_PATH)
mod = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(mod)


def test_build_and_zero_leaks(tmp_path: Path):
    out_zip = tmp_path / "icml2027_anonymous_supplement.zip"
    res = mod.build_archive(out_zip)
    assert out_zip.exists()
    assert res["n_files"] >= 15
    assert res["leaks"] == [], f"Unexpected anonymization leaks: {res['leaks']}"

    with zipfile.ZipFile(out_zip, "r") as zf:
        names = set(zf.namelist())
    assert "README_ANONYMOUS_SUPPLEMENT.md" in names
    assert "paper/main.tex" in names
    assert "paper/main.pdf" in names
    assert "experiments/exp108/lean/Regret108.lean" in names
    assert "experiments/exp108/lean/lakefile.toml" in names
    assert "experiments/exp110/lean/TheoryClosure110.lean" in names
    assert "experiments/exp110/lean/lakefile.toml" in names
    assert "experiments/exp110/scripts/numerical_check_exp110.py" in names
    assert "experiments/exp111/scripts/run_exp111.py" in names
    assert "experiments/exp112/manifest/exp112_sample_manifest.json" in names
    # Internal files must never be packaged
    assert not any("qa/" in n for n in names)
    assert not any("verify_numbers.py" in n for n in names)
    assert not any("export_deidentified_data.py" in n for n in names)


def test_scanner_catches_injected_leak(tmp_path: Path):
    bad_zip = tmp_path / "bad.zip"
    with zipfile.ZipFile(bad_zip, "w") as zf:
        zf.writestr("paper/notes.txt", "Prepared at Stanford by Brando Miranda.\n")
    leaks = mod.scan_archive(bad_zip)
    tokens = {x["token"] for x in leaks}
    assert {"stanford", "brando", "miranda"}.issubset(tokens)

exec
/bin/zsh -lc 'export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0; a=(experiments/114_*); b=(experiments/115_*); c=(experiments/101_*); p=(paper_latex_and_notes/ICML2027_*); py=~/uv_envs/veribench/bin/python; export OPENBLAS_NUM_THREADS=1; $py -B -c '"'import sys, json, runpy, subprocess, collections, zipfile, hashlib
from pathlib import Path
from unittest.mock import patch
import numpy as np
a,b,c,p=map(Path,sys.argv[1:])
with patch.object(Path,\"write_text\",lambda p,data,**kw:print(\"101f report reproduced\",json.loads(data)==json.loads(p.read_text()))):
 runpy.run_path(str(next(c.glob(\"scripts/*23set*.py\"))))[\"main\"]()
sys.path.insert(0,str(a/\"scripts\"))
import run_exp114 as r
reg=r.verify_freeze(a.resolve())
print(\"freeze\",reg[\"registration_commit\"],len(reg[\"files_sha256\"]))
assert subprocess.check_output([\"git\",\"show\",\"bb86dc4:\"+str(a)+\"/REGISTRATION.json\"],stderr=subprocess.DEVNULL)==(a/\"REGISTRATION.json\").read_bytes()
tasks,judges,q,y,h,meta=r.load_data(r.LABELS_CACHE,reg[\"registration_commit\"])
print(meta)
o=[json.loads(i) for i in next(a.glob(\"exp114b*/*jsonl\")).read_text().splitlines()]
idx={t[\"task_id\"]:t[\"batch_id\"] for t in tasks}
assert len(o)==len({i[\"task_id\"] for i in o})==len(idx)
assert all(i[\"judge\"]==\"anthropic__claude-opus-5-5\" and i[\"registration_commit\"]==reg[\"registration_commit\"] and i[\"batch_id\"]==idx[i[\"task_id\"]] for i in o)
op={i[\"task_id\"]:r.validate_simplex_k3(i[\"p\"]) for i in o}
qs=dict(zip(judges,q));qs[o[0][\"judge\"]]=r.floor_renorm(np.array([op[t[\"task_id\"]] for t in tasks]))
for path in (next(a.glob(\"results/*.json\")),next(a.glob(\"exp114b*/*.json\"))):
 d=json.loads(path.read_text());js=[j[\"judge\"] for j in d[\"judges\"]];qq=np.stack([qs[j] for j in js])
 rr,ref=r.compute_judge_table(js,qq,y,h);dom=r.compute_joint_dominance(qq,y,h)
 print(\"recomputed\",ref[\"n_judges_above_base\"],dom,rr==d[\"judges\"],ref==d[\"reference\"],dom==d[\"joint_dominance_frac\"])
sys.path.insert(0,str(b/\"scripts\"))
import run_exp115_synthesis as s
ds=[s.load_helpsteer2_frontier6(),s.load_arena_frontier6(),s.load_codespec_s45(),*s.load_exp94_sets()]
d=json.loads(next(b.glob(\"results/exp115b*\")).read_text())
for x,k in zip(ds,d[\"audit_a_dispersion\"]):
 t=s.run_audit_a_dispersion(x)
 print(\"dispersion\",x[\"name\"],round(t[\"mean_full_minus_adj_sp\"],4),[n for n in t if t[n]"'!=k[n]],{n:v for n,v in t.items() if n.startswith("max")})
'"' "'$a $b $c $p' in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals
exec
/bin/zsh -lc 'export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0; a=(experiments/114_*); b=(experiments/115_*); c=(experiments/101_*); p=(paper_latex_and_notes/ICML2027_*); py=~/uv_envs/veribench/bin/python; export OPENBLAS_NUM_THREADS=1; cat $a/tests/test_exp114_guards.py; cat $a/manifest/sample_audit.json; cat $b/results/exp115b* |head -30; cat $p/sections/02_theory.tex |grep -i '"'ordinal'; rg -n '23|115|mean.equiv|81.82' "'$p/sections/A*; sed -n '"'20,32p' "'$a/PROTOCOL.md; rg -n '"'def |labels|hash|forecast|REGISTRATION' "'$a/scripts/elicit* |tail -40; head -14 $a/results/*.csv' in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals
 succeeded in 0ms:
"""Unit tests for Exp 114 guards covering all pre-freeze review findings."""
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


def test_verdict_boundaries_and_mutual_exclusivity():
    pos = {"mean": 4.0, "lo": 2.0, "hi": 6.0, "p_holm": 0.004}
    exact_margin = {"mean": 0.6, "lo": 0.1, "hi": 1.0, "p_holm": 0.049}
    exact_p05 = {"mean": 2.0, "lo": 0.1, "hi": 4.0, "p_holm": 0.05}
    neg_sig = {"mean": -2.0, "lo": -4.0, "hi": -0.5, "p_holm": 0.01}
    below_margin = {"mean": 0.5, "lo": 0.1, "hi": 0.999, "p_holm": 0.02}
    nonfin = {"mean": float("nan"), "lo": 0.0, "hi": 2.0, "p_holm": 0.01}

    assert R114.apply_verdict(pos, pos) == "CONFIRMED"
    assert R114.apply_verdict(pos, exact_margin) == "CONFIRMED"
    assert R114.apply_verdict(pos, exact_p05) == "INCONCLUSIVE"
    assert R114.apply_verdict(pos, neg_sig) == "REFUTED"
    assert R114.apply_verdict(pos, below_margin) == "REFUTED"
    assert R114.apply_verdict(pos, nonfin) == "INCONCLUSIVE"


def test_strict_simplex_rejects_booleans_and_duplicates():
    assert E114.validate_simplex_k3([True, False, False]) is None
    assert R114.validate_simplex_k3([True, False, False]) is None
    assert E114.validate_simplex_k3([0.5, 0.25, 0.25]) == [0.5, 0.25, 0.25]
    raw = '[{"id":"a","p":[true,false,false]},{"id":"b","p":[0.5,0.2,0.3]},{"id":"b","p":[0.1,0.1,0.8]}]'
    got = E114.parse_json_batch(raw, {"a", "b"})
    assert list(got.keys()) == ["b"]
    assert got["b"] == [0.5, 0.2, 0.3]


def test_expanded_aurc_matches_replicated_observations():
    q = np.array([[0.9, 0.05, 0.05], [0.6, 0.2, 0.2]])
    y = np.array([0, 2])  # first correct (err=0), second wrong (err=1)
    mult = np.array([2, 1])
    # Expanded sorted errors: [0, 0, 1] -> cum risks [0/1, 0/2, 1/3] -> mean = 1/9
    assert R114.expanded_aurc(q, y, mult) == pytest.approx(1.0 / 9.0)


def test_linear_kappa_and_cv5_recal():
    y = np.array([0, 0, 1, 1, 2, 2])
    assert R114.linear_cohen_kappa(y, y, k=3) == pytest.approx(1.0)
    rng = np.random.default_rng(42)
    yv = rng.integers(0, 3, size=100)
    hv = np.eye(3)[yv]
    log_q = np.log(R114.floor_renorm(rng.dirichlet([1.0, 1.0, 1.0], size=100)))
    for mode in ("1p", "2p"):
        v = R114.cv_oof_recal_nrps(log_q, yv, hv, mode=mode, n_folds=5)
        assert 0.0 <= v <= 1.0


def test_verify_freeze_rejects_uncommitted_files(tmp_path: Path):
    with pytest.raises(RuntimeError):
        R114.verify_freeze(tmp_path)
    (tmp_path / "REGISTRATION.json").write_text(json.dumps({"registration_commit": "0" * 40}), encoding="utf-8")
    with pytest.raises(RuntimeError):
        R114.verify_freeze(tmp_path)
{
  "dropped_by_char_cap": 1455,
  "exp99_analysis_total": 4800,
  "labels_sha256": "c9a0686d16aa4bb5ed4d422f1992a3a4370931e5c540463b37fc14c38fca162c",
  "manifest_sha256": "3be28aff40f0692da7f3d605456afb6a2f0d7eb56c6e3d29449b52bf49dcae28",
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
{
  "schema_version": "exp115b-synthesis-v1",
  "audit_a_dispersion": [
    {
      "dataset": "helpsteer2_frontier6",
      "K": 5,
      "N": 480,
      "J": 6,
      "is_multi_rater": true,
      "max_abs_dmu_adj": 0.0,
      "max_abs_dmu_maxent": 8.881784197001252e-16,
      "max_abs_corr_diff": 4.0979364362980775e-06,
      "mean_full_minus_adj_sp": 25.85148029801751,
      "mean_full_minus_maxent_sp": -2.933542700572208,
      "n_judges_full_beats_adj": 6,
      "n_judges_full_beats_maxent": 0,
      "mean_hi_disagree_full_minus_adj_sp": 23.98786430903338,
      "mean_lo_disagree_full_minus_adj_sp": 29.968573930720108,
      "per_judge": [
        {
          "judge": "openai__gpt-6.3-astra",
          "skill_full_sp": 10.801909637047268,
          "skill_adj_sp": -11.275595760255431,
          "skill_maxent_sp": 12.897956252502407,
          "full_minus_adj_sp": 22.077505397302684,
          "full_minus_maxent_sp": -2.096046615455139,
          "hi_disagree_full_minus_adj_sp": 21.63922108977201,
          "lo_disagree_full_minus_adj_sp": 24.45376680531675,
          "hi_disagree_full_minus_maxent_sp": -1.935944378540931
        },
\paragraph{Setting.} Items $x_1,\dots,x_M$ have $K$ rating categories and an unknown human rating distribution $p^*_i=p^*(\cdot\mid x_i)\in\Delta^{K-1}$. A judge $j$ outputs a forecast $q_{ij}\in\Delta^{K-1}$. For ordinal labels we score with the normalized ranked probability score \citep{epstein1969scoring},
\paragraph{Lean status.} Details and theorem names are in \cref{app:details,app:lean} (\cref{tab:lean}). All numbered propositions and remarks in \cref{sec:theory} plus the $K{\ge}3$ ordinal mean-equivalence results are Lean~4.36.0 checked [L] (0 \texttt{sorry}, core axioms only; Exps~90, 95, 108, 110, 115A); [N] marks numerical checks.
Pearson is invariant to $q\mapsto a+\beta q$ ($\beta>0$) [L, \texttt{pearson\_pos\_affine\_inv}], and strictly increasing maps preserve all strict pairwise orders [L, \texttt{strictMono\_order\_iff}], leaving tie-free rank correlations unchanged. Deployed proper risk is not: for unconstrained scalars, $(a,\beta)$ makes squared error arbitrarily large at fixed $\rho$ [L, \texttt{deployed\_sq\_risk\_unbounded}], and on $[0,1]^2$ a witness achieves $\rho=1$ with Brier skill $-3/5<0$ [L, \texttt{simplex\_rho\_one\_neg\_skill\_witness}]. Thus no $\rho$ (or rank correlation) bounds deployed proper risk or certifies positive skill; on $K{\ge}3$ ordinal simplices, correlation, scalar MSE, and \emph{every} mean-only recalibrator $F(\E_q[y])$ are blind to spread and shape---a $K{=}3$ witness with $\E_q[y]{=}\E_{p^*}[y]$ ($\rho{=}1$, $0$ MSE) suffers $-81.82\%$ $\nRPS$ skill, and any mean-only recalibrator on an equal-mean consensus-vs-polarized pair incurs excess $\nRPS \ge 1/16$ [L, \texttt{ordinalRPS\_*}, \texttt{mean\_equiv\_*}, \texttt{ordinal\_k3\_*}].
17:\caption{Lean~4 theorems cited in \cref{sec:theory}. Sources: \texttt{experiments/90\_*/lean/SelectionSC/Basic.lean} and \texttt{Hoeffding.lean}, \texttt{experiments/95\_*/lean}, \texttt{experiments/108\_*/lean/Regret108.lean}, \texttt{experiments/110\_*/lean/TheoryClosure110.lean}, and \texttt{experiments/115\_*/lean/OrdinalShape115.lean}; axiom logs in the same folders.}
37:\texttt{ordinalRPS\_*}, \texttt{cdf\_eq\_imp\_pmf\_eq}, \texttt{mean\_equiv\_corr\_\allowbreak and\_scalar\_recal\_blind}, \texttt{ordinal\_k3\_*} (Exp~115A) & general $(K{+}1)$-class ordinal $\nRPS$ strict propriety; mean-equivalent simplices tie on correlation, scalar MSE, and every mean-only recalibrator $F(\mu)$; $K{=}3$ mean-exact witness with $\rho{=}1$ and $-81.82\%$ skill; universal $1/16$ excess-RPS lower bound for any mean-only recalibrator \\
- `google__gemini-4-carbon-low` (`personal-google-agy`, `agy`, `useG1Credits:false`)
- `google__gemini-4-neon-low` (`personal-google-agy`, `agy`, `useG1Credits:false`)
- **Strict usability & provenance gate:** Every confirmatory forecast record is bound to `registration_commit`, `judge`, and `batch_id`, validated by a shared strict simplex validator rejecting JSON booleans, non-finite values, malformed vectors, and duplicate task IDs. Exploratory runs write to `forecasts_exploratory/` and can never enter confirmatory `forecasts/`. Gate: `>= 95%` valid unique simplexes (`>= 513/540`), `>= 4` usable judges across `>= 2` companies; missing (`<= 5%`) imputed to uniform `[1/3, 1/3, 1/3]`, floored at `1e-6` and renormalized.
- **2-step pre-forecast freeze:** `verify_freeze()` enforces that `REGISTRATION.json` references a committed `registration_commit` whose Git blobs AND working-tree files match every `REQUIRED_FROZEN_FILES` SHA-256 (including `manifest/sample_audit.json`).

## 4. Confirmatory Hypotheses, Secondaries & Mutually Exclusive Decision Rule
- **Bootstrap & splits (`seed = 202612114`):** `B = 1,000` outer prompt-cluster bootstrap replicates (`540` battles resampled with replacement -> ~`342` unique battles) × `50` random 50/50 unique-battle splits (~`171` unique validation battles, ~`171` unique test battles weighted by outer bootstrap multiplicity `mult[g]`). Primary validation budget `n = 100` distinct battles (`min(n, len(val_uniq))`; for `n = 100`, `100%` uncapped across splits; for `n <= 200` secondary, distinct-item cap is explicitly logged). Pool-half base-rate denominator for skill-point normalization is estimated on `val_u` (matching `Exp 99`, `Exp 112`, and `Exp 113A`).
- **Primary Confirmatory Family (`H114-primary`, 2-test two-sided Holm at $\alpha = 0.05$):** At `n = 100`, selecting an as-is frontier judge by minimum single-vote normalized ordinal `RPS` ($K = 3$) achieves strictly lower held-out `nRPS` regret (in skill points relative to held-out human base-rate `RPS`) than both (a) maximum Spearman correlation and (b) maximum Pearson correlation of expected label $\mu_q = 0 \cdot p_0 + 1 \cdot p_1 + 2 \cdot p_2$ with the human vote.
  - **Mutually exclusive decision rule (evaluated in order, matching `Exps 99, 112, 113A`):**
    1. `REFUTED` if either comparator is negative and Holm-significant ($p_{\text{Holm}} < 0.05$) OR either upper 95% CI bound is `< +1.0` sp (practical-absence margin);
    2. else `CONFIRMED` if both effects are positive, both $p_{\text{Holm}} < 0.05$, and both upper 95% CI bounds are `>= +1.0` sp;
    3. else `INCONCLUSIVE`.
- **Pre-Specified Secondary Families (each family carries its own 2-test Holm adjustment; descriptive and cannot rescue or overturn the primary verdict):**
4:Reads ONLY /tmp/exp114_texts_only.jsonl (zero labels).
5:Separates confirmatory forecasts (forecasts/) from exploratory (forecasts_exploratory/),
11:import hashlib
25:FORECAST_DIR = EXP114_DIR / "forecasts"
26:EXPLORATORY_DIR = EXP114_DIR / "forecasts_exploratory"
75:def sha256_str(s: str) -> str:
76:    return hashlib.sha256(s.encode("utf-8")).hexdigest()
79:def validate_simplex_k3(p: object) -> list[float] | None:
97:def load_verified_texts(manifest: dict, cache_path: Path) -> dict[str, dict[str, str]]:
123:def make_batches(tasks: list[dict]) -> list[tuple[int, list[dict]]]:
134:def build_prompt(batch: list[tuple[str, dict[str, str]]]) -> str:
145:        "You are forecasting human pairwise preferences in Chatbot Arena.\n"
155:def call_cli(judge_key: str, prompt_text: str) -> str:
217:def parse_json_batch(out: str, expected_ids: set[str]) -> dict[str, list[float]]:
241:def run_one_judge(
307:def main() -> int:
339:    def run_lane(js: list[str]) -> list[dict]:
judge,company,nrps,skill_sp,ce_nats,tvd_x100,spearman,pearson,acc_3way,kappa_linear,mean_p_left,mean_p_tie,mean_p_right
openai__gpt-6.3-astra,openai,0.21522287608860233,8.310762748914946,1.0128221807906297,57.23891717222222,0.32977224979594216,0.3373661163082666,0.5037037037037037,0.24408584753691287,0.379536898425926,0.22933364533333336,0.39112945624074075
openai__gpt-6.2-astra,openai,0.2305886476435799,1.7646376377984607,1.0669550254838152,57.02965854074075,0.26996833333935044,0.27846716695321594,0.4740740740740741,0.17660471850541015,0.4056108942777778,0.1959541158425926,0.39843498987962966
google__gemini-4-carbon-low,google,0.21162607291034052,9.843072631352056,1.0083127319846321,58.611135277777784,0.34285918430642115,0.3487978205407998,0.5148148148148148,0.2572681319295109,0.4240552833888889,0.22251885096296298,0.35342586564814815
google__gemini-4-neon-low,google,0.21363419804668776,8.987571276651218,1.011004273097112,58.15743293518519,0.32626345127332884,0.3408056430968464,0.5092592592592593,0.24721189591078052,0.38559243581481484,0.22003737692592593,0.39437018725925926

exec
/bin/zsh -lc "export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0; a=(experiments/114_*); b=(experiments/115_*); c=(experiments/101_*); p=(paper_latex_and_notes/ICML2027_*); py=~/uv_envs/veribench/bin/python; export OPENBLAS_NUM_THREADS=1; sed -n '174,182p;450,519p;573,632p' "'$a/scripts/run_exp114.py; grep -n '"'max_abs_corr_diff' "'$b/results/exp115*; rg '"'81.82|1/16|115A' "'$p/sections/A*; $py -B -m pytest -q -s -p no:cacheprovider $a/tests $b/tests -k '"'not uncommitted'" in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals
 succeeded in 993ms:
def pick_max(vals: np.ndarray, rng: np.random.Generator) -> int:
    m = np.max(vals)
    if not np.isfinite(m):
        return int(rng.integers(len(vals)))
    c = np.where(vals >= m - 1e-12)[0]
    return int(rng.choice(c))


def holm_adjust(pvals: list[float]) -> list[float]:
def run_bootstrap_block(
    Q: np.ndarray,
    y: np.ndarray,
    h: np.ndarray,
    budgets: tuple[int, ...],
    reps: int,
    splits: int,
    seed: int,
    run_recal_cv: bool = True,
    recal_reps: int = REGISTERED_RECAL_REPS,
    recal_splits: int = REGISTERED_RECAL_SPLITS,
) -> dict:
    J, N, _ = Q.shape
    rng = np.random.default_rng(seed)

    rps_mat = np.stack([rps_k3(Q[j], h) for j in range(J)], axis=0)
    ce_mat = np.stack([ce_k3(Q[j], h) for j in range(J)], axis=0)
    tvd_mat = np.stack([tvd_k3(Q[j], h) for j in range(J)], axis=0)
    mu_mat = np.einsum("jnk,k->jn", Q, GRADES)
    pred_mat = np.argmax(Q, axis=-1)
    logQ = np.log(np.clip(Q, EPS_FLOOR, 1.0))
    y_f = y.astype(np.float64)

    out_budgets: dict[int, dict[str, np.ndarray]] = {}
    cap_counts = {n: 0 for n in budgets}
    min_val_uniq = 10**9
    for n in budgets:
        out_budgets[n] = {
            k: np.zeros(reps, dtype=np.float64)
            for k in (
                "sp_nrps", "pe_nrps", "sp_ce", "pe_ce", "sp_tvd", "pe_tvd",
                "valpos_sp_nrps", "valpos_pe_nrps", "valpos_fb",
            )
        }

    agree_res = {k: np.zeros(reps, dtype=np.float64) for k in ("acc_nrps", "kappa_nrps", "acc_ce", "kappa_ce")}
    down_keys = ("left_mae", "tie_mae", "right_mae", "acc_3way", "aurc")
    down_res = {f"{comp}_{dk}": np.zeros(reps, dtype=np.float64) for comp in ("sp", "pe") for dk in down_keys}
    pick_counts = {sel: np.zeros(J, dtype=np.int64) for sel in ("nrps", "spearman", "pearson", "acc", "kappa")}

    for r in range(reps):
        draw = rng.integers(0, N, size=N)
        uniq, counts = np.unique(draw, return_counts=True)
        u_len = len(uniq)
        half = u_len // 2

        acc_b = {n: {k: 0.0 for k in out_budgets[n]} for n in budgets}
        acc_ag = {k: 0.0 for k in agree_res}
        acc_dn = {k: 0.0 for k in down_res}

        for _ in range(splits):
            perm = rng.permutation(u_len)
            val_u = uniq[perm[:half]]
            tst_u = uniq[perm[half:]]
            tst_mult = counts[perm[half:]]
            tst_w_norm = tst_mult.astype(np.float64) / float(np.sum(tst_mult))
            min_val_uniq = min(min_val_uniq, len(val_u))

            emp_val = np.mean(h[val_u], axis=0)
            base_tst_rps = float(np.sum(tst_w_norm * rps_k3(np.broadcast_to(emp_val, (len(tst_u), 3)), h[tst_u])))
            scale = 100.0 / base_tst_rps

            tst_rps_j = rps_mat[:, tst_u] @ tst_w_norm
            tst_ce_j = ce_mat[:, tst_u] @ tst_w_norm
            tst_tvd_j = tvd_mat[:, tst_u] @ tst_w_norm

            emp_tst = h[tst_u].T @ tst_w_norm
            j_left_mae = np.abs(np.einsum("jn,n->j", Q[:, tst_u, 0], tst_w_norm) - emp_tst[0])
            j_tie_mae = np.abs(np.einsum("jn,n->j", Q[:, tst_u, 1], tst_w_norm) - emp_tst[1])
            j_right_mae = np.abs(np.einsum("jn,n->j", Q[:, tst_u, 2], tst_w_norm) - emp_tst[2])
                    acc_ag["acc_ce"] += tst_ce_j[j_a] - tst_ce_j[j_r]
                    acc_ag["kappa_ce"] += tst_ce_j[j_k] - tst_ce_j[j_r]

                    for comp, jc in (("sp", j_s), ("pe", j_p)):
                        acc_dn[f"{comp}_left_mae"] += 100.0 * (j_left_mae[jc] - j_left_mae[j_r])
                        acc_dn[f"{comp}_tie_mae"] += 100.0 * (j_tie_mae[jc] - j_tie_mae[j_r])
                        acc_dn[f"{comp}_right_mae"] += 100.0 * (j_right_mae[jc] - j_right_mae[j_r])
                        acc_dn[f"{comp}_acc_3way"] += 100.0 * (j_acc3[j_r] - j_acc3[jc])
                        acc_dn[f"{comp}_aurc"] += 100.0 * (j_aurc[jc] - j_aurc[j_r])

        for n in budgets:
            for k in out_budgets[n]:
                out_budgets[n][k][r] = acc_b[n][k] / splits
        for k in agree_res:
            agree_res[k][r] = acc_ag[k] / splits
        for k in down_res:
            down_res[k][r] = acc_dn[k] / splits

    primary_by_n = {}
    valpos_by_n = {}
    for n in budgets:
        sp_s = summarize_boot(out_budgets[n]["sp_nrps"])
        pe_s = summarize_boot(out_budgets[n]["pe_nrps"])
        ph = holm_adjust([sp_s["p_unadj"], pe_s["p_unadj"]])
        sp_s["p_holm"], pe_s["p_holm"] = ph[0], ph[1]

        sp_ce = summarize_boot(out_budgets[n]["sp_ce"])
        pe_ce = summarize_boot(out_budgets[n]["pe_ce"])
        ph_ce = holm_adjust([sp_ce["p_unadj"], pe_ce["p_unadj"]])
        sp_ce["p_holm"], pe_ce["p_holm"] = ph_ce[0], ph_ce[1]

        sp_tv = summarize_boot(out_budgets[n]["sp_tvd"])
        pe_tv = summarize_boot(out_budgets[n]["pe_tvd"])
        ph_tv = holm_adjust([sp_tv["p_unadj"], pe_tv["p_unadj"]])
        sp_tv["p_holm"], pe_tv["p_holm"] = ph_tv[0], ph_tv[1]

        primary_by_n[str(n)] = {
            "vs_spearman_nrps_sp": sp_s,
            "vs_pearson_nrps_sp": pe_s,
            "vs_spearman_ce_nats": sp_ce,
            "vs_pearson_ce_nats": pe_ce,
            "vs_spearman_tvd_x100": sp_tv,
            "vs_pearson_tvd_x100": pe_tv,
            "cap_frac": cap_counts[n] / (reps * splits),
        }

        vp_sp = summarize_boot(out_budgets[n]["valpos_sp_nrps"])
        vp_pe = summarize_boot(out_budgets[n]["valpos_pe_nrps"])
        ph_vp = holm_adjust([vp_sp["p_unadj"], vp_pe["p_unadj"]])
        vp_sp["p_holm"], vp_pe["p_holm"] = ph_vp[0], ph_vp[1]
        valpos_by_n[str(n)] = {
            "vs_spearman_nrps_sp": vp_sp,
            "vs_pearson_nrps_sp": vp_pe,
            "fallback_frac": float(np.mean(out_budgets[n]["valpos_fb"])),
        }

    ag_acc = summarize_boot(agree_res["acc_nrps"])
    ag_kap = summarize_boot(agree_res["kappa_nrps"])
    ph_ag = holm_adjust([ag_acc["p_unadj"], ag_kap["p_unadj"]])
    ag_acc["p_holm"], ag_kap["p_holm"] = ph_ag[0], ph_ag[1]
12:      "max_abs_corr_diff": 4.0979364362980775e-06,
96:      "max_abs_corr_diff": 0.0,
146:      "max_abs_corr_diff": 2.220446049250313e-16,
285:      "max_abs_corr_diff": 1.1102230246251565e-16,
380:      "max_abs_corr_diff": 2.220446049250313e-16,
475:      "max_abs_corr_diff": 5.551115123125783e-17,
570:      "max_abs_corr_diff": 3.3306690738754696e-16,
\texttt{ordinalRPS\_*}, \texttt{cdf\_eq\_imp\_pmf\_eq}, \texttt{mean\_equiv\_corr\_\allowbreak and\_scalar\_recal\_blind}, \texttt{ordinal\_k3\_*} (Exp~115A) & general $(K{+}1)$-class ordinal $\nRPS$ strict propriety; mean-equivalent simplices tie on correlation, scalar MSE, and every mean-only recalibrator $F(\mu)$; $K{=}3$ mean-exact witness with $\rho{=}1$ and $-81.82\%$ skill; universal $1/16$ excess-RPS lower bound for any mean-only recalibrator \\
.....
5 passed, 1 deselected in 0.64s

 succeeded in 32113ms:
101f report reproduced True
=== dedup_19_frontier_arena_hs2 ===
  spearman: DL=+8.55 [+5.49,+11.60] HKSJ p=0.0241 pos=17/19 ci<0=0
  pearson : DL=+5.03 [+3.08,+6.98] HKSJ p=0.0663 pos=18/19 ci<0=0
=== all_23 ===
  spearman: DL=+11.06 [+7.69,+14.42] HKSJ p=0.0034 pos=21/23 ci<0=0
  pearson : DL=+7.23 [+5.02,+9.44] HKSJ p=0.0144 pos=22/23 ci<0=0
freeze 21a64203b37504e5fe147632091d5545fe599fe8 6
{'usable_judges': ['openai__gpt-6.3-astra', 'openai__gpt-6.2-astra', 'google__gemini-4-carbon-low', 'google__gemini-4-neon-low'], 'excluded_judges': {'anthropic__claude-opus-5-5': {'valid': 359, 'rejected': 0, 'total': 540, 'frac': 0.6648}, 'anthropic__claude-sonnet-5-5': {'valid': 0, 'rejected': 0, 'total': 540, 'frac': 0.0}}, 'valid_counts': {'openai__gpt-6.3-astra': 540, 'openai__gpt-6.2-astra': 540, 'anthropic__claude-opus-5-5': 359, 'anthropic__claude-sonnet-5-5': 0, 'google__gemini-4-carbon-low': 540, 'google__gemini-4-neon-low': 540}, 'labels_sha256_verified': 'c9a0686d16aa4bb5ed4d422f1992a3a4370931e5c540463b37fc14c38fca162c'}
recomputed 4 0.7025 True True True
recomputed 5 0.557 True True True
dispersion helpsteer2_frontier6 25.8515 [] {'max_abs_dmu_adj': 0.0, 'max_abs_dmu_maxent': 8.881784197001252e-16, 'max_abs_corr_diff': 4.0979364362980775e-06}
dispersion arena140k_frontier6 24.9251 [] {'max_abs_dmu_adj': 0.0, 'max_abs_dmu_maxent': 4.440892098500626e-16, 'max_abs_corr_diff': 0.0}
dispersion codespec_s45_all11 5.6283 [] {'max_abs_dmu_adj': 0.0, 'max_abs_dmu_maxent': 1.7763568394002505e-15, 'max_abs_corr_diff': 2.220446049250313e-16}
dispersion exp94_dynasent_r1 -0.6544 [] {'max_abs_dmu_adj': 0.0, 'max_abs_dmu_maxent': 4.440892098500626e-16, 'max_abs_corr_diff': 1.1102230246251565e-16}
dispersion exp94_dynasent_r2 -0.3162 [] {'max_abs_dmu_adj': 0.0, 'max_abs_dmu_maxent': 4.440892098500626e-16, 'max_abs_corr_diff': 2.220446049250313e-16}
dispersion exp94_humicroedit 2.5897 [] {'max_abs_dmu_adj': 0.0, 'max_abs_dmu_maxent': 1.3322676295501878e-15, 'max_abs_corr_diff': 5.551115123125783e-17}
dispersion exp94_sbic_offensive 0.6682 [] {'max_abs_dmu_adj': 0.0, 'max_abs_dmu_maxent': 4.440892098500626e-16, 'max_abs_corr_diff': 3.3306690738754696e-16}

exec
/bin/zsh -lc "export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0; a=(experiments/114_*); b=(experiments/115_*); c=(experiments/101_*); p=(paper_latex_and_notes/ICML2027_*); py=~/uv_envs/veribench/bin/python; export OPENBLAS_NUM_THREADS=1; sed -n '82,102p;147,174p' "'$a/scripts/run_exp114.py; sed -n '"'360,380p' "'$b/scripts/run_exp115*; sed -n '"'1,80p' "'$p/sections/02_theory.tex | grep -Ei '"'K.?.?3|81.82|1/16|mean.equ|polariz|ordinal'; rg -in '1/16|81.82|sharpness|dispersion|\\b23.set' "'$p/sections/ | cut -c1-230; ls -lha /tmp/*113*|head; $py -B -c '"'import json,glob; d=json.load(open(glob.glob(\"experiments/101_*/results/*23set*\")[0])); print([(k,x[\"family_clustered\"][\"pearson\"][\"families\"]) for k,x in list(d.items())[1:]]);print(json.load(open(glob.glob(\"experiments/115_*/results/exp115*\")[0]))[\"audit_b_recal_phase\"][1][\"by_n\"][\"100\"])'" in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals
 succeeded in 101ms:


def verify_freeze(exp_dir: Path, repo_root: Path = REPO_ROOT) -> dict:
    reg_p = exp_dir / "REGISTRATION.json"
    if not reg_p.exists():
        raise RuntimeError(f"Freeze check failed: missing {reg_p}")
    reg = json.loads(reg_p.read_text(encoding="utf-8"))
    commit = str(reg.get("registration_commit", ""))
    if len(commit) != 40:
        raise RuntimeError(f"Freeze check failed: invalid registration_commit={commit!r}")
    chk = subprocess.run(
        ["git", "-C", str(repo_root), "cat-file", "-e", f"{commit}^{{commit}}"],
        capture_output=True,
        text=True,
    )
    if chk.returncode != 0:
        raise RuntimeError(f"Freeze check failed: commit {commit} not found in git repo")

    rel_exp = exp_dir.resolve().relative_to(repo_root.resolve()).as_posix()
    fmap = reg.get("files_sha256", {})
    for rel in REQUIRED_FROZEN_FILES:
def pearson_vec(x: np.ndarray, y: np.ndarray) -> float:
    if np.std(x) < 1e-12 or np.std(y) < 1e-12:
        return -np.inf
    return float(np.corrcoef(x, y)[0, 1])


def spearman_vec(x: np.ndarray, y: np.ndarray) -> float:
    if np.std(x) < 1e-12 or np.std(y) < 1e-12:
        return -np.inf
    return float(np.corrcoef(rankdata(x), rankdata(y))[0, 1])


def linear_cohen_kappa(y_pred: np.ndarray, y_true: np.ndarray, k: int = 3) -> float:
    n = len(y_true)
    if n == 0:
        return -np.inf
    d_obs = float(np.mean(np.abs(y_pred - y_true) / (k - 1)))
    p_hist = np.bincount(y_pred, minlength=k) / n
    t_hist = np.bincount(y_true, minlength=k) / n
    idx = np.arange(k, dtype=np.float64)
    w_mat = np.abs(idx[:, None] - idx[None, :]) / (k - 1)
    d_exp = float(p_hist @ w_mat @ t_hist)
    if d_exp < 1e-12:
        return -np.inf
    return float(1.0 - d_obs / d_exp)


def pick_max(vals: np.ndarray, rng: np.random.Generator) -> int:
        per_judge.append(entry)

    return {
        "dataset": ds["name"],
        "K": K,
        "N": int(N),
        "J": int(J),
        "is_multi_rater": is_multi,
        "max_abs_dmu_adj": max_dmu_adj,
        "max_abs_dmu_maxent": max_dmu_me,
        "max_abs_corr_diff": max(max_dsp, max_dpe),
        "mean_full_minus_adj_sp": float(np.mean([r["full_minus_adj_sp"] for r in per_judge])),
        "mean_full_minus_maxent_sp": float(np.mean([r["full_minus_maxent_sp"] for r in per_judge])),
        "n_judges_full_beats_adj": sum(1 for r in per_judge if r["full_minus_adj_sp"] > 0),
        "n_judges_full_beats_maxent": sum(1 for r in per_judge if r["full_minus_maxent_sp"] > 0),
        "mean_hi_disagree_full_minus_adj_sp": float(np.mean([r["hi_disagree_full_minus_adj_sp"] for r in per_judge])) if (is_multi and "hi_disagree_full_minus_adj_sp" in per_judge[0]) else None,
        "mean_lo_disagree_full_minus_adj_sp": float(np.mean([r["lo_disagree_full_minus_adj_sp"] for r in per_judge])) if (is_multi and "lo_disagree_full_minus_adj_sp" in per_judge[0]) else None,
        "per_judge": per_judge,
    }


\paragraph{Setting.} Items $x_1,\dots,x_M$ have $K$ rating categories and an unknown human rating distribution $p^*_i=p^*(\cdot\mid x_i)\in\Delta^{K-1}$. A judge $j$ outputs a forecast $q_{ij}\in\Delta^{K-1}$. For ordinal labels we score with the normalized ranked probability score \citep{epstein1969scoring},
\paragraph{Lean status.} Details and theorem names are in \cref{app:details,app:lean} (\cref{tab:lean}). All numbered propositions and remarks in \cref{sec:theory} plus the $K{\ge}3$ ordinal mean-equivalence results are Lean~4.36.0 checked [L] (0 \texttt{sorry}, core axioms only; Exps~90, 95, 108, 110, 115A); [N] marks numerical checks.
Pearson is invariant to $q\mapsto a+\beta q$ ($\beta>0$) [L, \texttt{pearson\_pos\_affine\_inv}], and strictly increasing maps preserve all strict pairwise orders [L, \texttt{strictMono\_order\_iff}], leaving tie-free rank correlations unchanged. Deployed proper risk is not: for unconstrained scalars, $(a,\beta)$ makes squared error arbitrarily large at fixed $\rho$ [L, \texttt{deployed\_sq\_risk\_unbounded}], and on $[0,1]^2$ a witness achieves $\rho=1$ with Brier skill $-3/5<0$ [L, \texttt{simplex\_rho\_one\_neg\_skill\_witness}]. Thus no $\rho$ (or rank correlation) bounds deployed proper risk or certifies positive skill; on $K{\ge}3$ ordinal simplices, correlation, scalar MSE, and \emph{every} mean-only recalibrator $F(\E_q[y])$ are blind to spread and shape---a $K{=}3$ witness with $\E_q[y]{=}\E_{p^*}[y]$ ($\rho{=}1$, $0$ MSE) suffers $-81.82\%$ $\nRPS$ skill, and any mean-only recalibrator on an equal-mean consensus-vs-polarized pair incurs excess $\nRPS \ge 1/16$ [L, \texttt{ordinalRPS\_*}, \texttt{mean\_equiv\_*}, \texttt{ordinal\_k3\_*}].
paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/04b_stress_tests.tex:47:\item \emph{Format (Exp~107), Lean~4 (Exps~108, 110, 115A), frontier pools (Exps~111--114), \& dispersion/recal.\ (Exp~115B).} Verbalized 
paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/02_theory.tex:28:Pearson is invariant to $q\mapsto a+\beta q$ ($\beta>0$) [L, \texttt{pearson\_pos\_affine\_inv}], and strictly increasing maps preserve all stric
paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/06_limits.tex:5:\paragraph{Conclusion.} Correlation measures potential accuracy after optimal affine repair, not deployed forecast quality. Across 16 sets, item-l
paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/A_appendix.tex:37:\texttt{ordinalRPS\_*}, \texttt{cdf\_eq\_imp\_pmf\_eq}, \texttt{mean\_equiv\_corr\_\allowbreak and\_scalar\_recal\_blind}, \texttt{ordinal\_k3\_
paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/01_intro.tex:19:\item Nine preregistered tests with prespecified rules: five CONFIRMED (Exps~94, 99, 100, 112, 113A), three INCONCLUSIVE (Exps~92, 96, 98), and on
paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/01_intro.tex:50:115 & Lean $K{\ge}3$ ordinal + 7-set dispersion \& CV recal. & Lean + \posthoc & 6/6 Lean decls (0 \texttt{sorry}); frontier +24.9--25.9~sp vs sha
paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/B_overnight_appendix.tex:244:\caption{Exp~115B (\posthoc, $n{=}100$, $60\times 5$ shared cluster-disjoint splits): real-judge mean-matched dispersion gain over sh
total 9984
drwxr-xr-x  131 brandomiranda  wheel   4.1K Dec 19 12:23 .
drwxrwxrwt  743 root           wheel    23K Dec 22 13:26 ..
-rw-------    1 brandomiranda  wheel   608B Dec 19 11:36 .claude-su.auth
-rw-------    1 brandomiranda  wheel   564B Dec 19 11:37 .claude-su.meter
-rw-------    1 brandomiranda  wheel     0B Dec 19 11:36 .claude-su.usage
-rw-------    1 brandomiranda  wheel   588B Dec 19 11:36 .claude-vals.auth
-rw-------    1 brandomiranda  wheel   425B Dec 19 11:37 .claude-vals.meter
-rw-------    1 brandomiranda  wheel   148B Dec 19 11:36 .claude-vals.usage
-rw-------    1 brandomiranda  wheel   291B Dec 19 11:36 .claude.auth
[('dedup_19_frontier_arena_hs2', ['Arena140k', 'ChaosNLI', 'DICES', 'DynaSent', 'FRANK_CNNDM', 'HelpSteer2', 'Humicroedit', 'MD', 'MHS', 'MT-Bench', 'POPQUORN', 'SBIC', 'SummEval', 'WikiTox', 'XSumFaith']), ('all_23', ['Arena140k', 'ChaosNLI', 'CodeSpec', 'DICES', 'DynaSent', 'FRANK_CNNDM', 'HelpSteer2', 'Humicroedit', 'MD', 'MHS', 'MT-Bench', 'POPQUORN', 'SBIC', 'SummEval', 'WikiTox', 'XSumFaith'])]
{'raw_sp_gain': {'mean': 4.492, 'lo': -0.355, 'hi': 10.401}, 'raw_pe_gain': {'mean': 2.431, 'lo': -0.065, 'hi': 6.531}, 'cv1p_sp_gain': {'mean': 4.127, 'lo': -0.356, 'hi': 9.711}, 'cv1p_pe_gain': {'mean': 2.248, 'lo': -0.981, 'hi': 5.551}, 'ins1p_minus_cv1p': {'mean': 0.217, 'lo': -0.807, 'hi': 2.07}, 'cv2p_sp_gain': {'mean': 0.247, 'lo': -1.068, 'hi': 2.152}, 'cv2p_pe_gain': {'mean': -0.07, 'lo': -1.29, 'hi': 0.82}, 'ins2p_minus_cv2p': {'mean': 0.052, 'lo': -0.801, 'hi': 1.288}, 'cv1p_vs_raw_nrps': {'mean': -0.217, 'lo': -2.984, 'hi': 2.529}, 'cv2p_vs_cv1p': {'mean': -0.202, 'lo': -1.932, 'hi': 1.545}, 'cap_frac': 0.0}

codex
All six registration hashes matched both Git and the working tree. I also recompiled all six Lean declarations, reproduced the numerical report twice, and matched Exp 101f and all seven dispersion summaries. I’m now checking the bootstrap results and whether the ZIP contains what a reviewer needs to reproduce them.
exec
/bin/zsh -lc "export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0; a=(experiments/114_*); b=(experiments/115_*); c=(experiments/101_*); p=(paper_latex_and_notes/ICML2027_*); py=~/uv_envs/veribench/bin/python; export OPENBLAS_NUM_THREADS=1; sed -n '516,528p' "'$a/scripts/run_exp114.py; sed -n '"'23,39p' "'$p/sections/02_theory.tex; rg -n '"'cross|115|simplex|81.82|1/16' "'$p/sections/02_theory.tex; rg -n '"'23|19|101f' "'$p/sections/01_intro.tex |cut -c1-340; rg '"'cluster|bootstrap|article' "'$p/sections/03_methods.tex |cut -c1-800; sed -n '"'255,281p' "'$p/scripts/build_anonymous_supplement.py; cat $a/PROTOCOL.md | head -15; git diff --check 2>/dev/null|head' in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals
 succeeded in 1393ms:
            emp_tst = h[tst_u].T @ tst_w_norm
            j_left_mae = np.abs(np.einsum("jn,n->j", Q[:, tst_u, 0], tst_w_norm) - emp_tst[0])
            j_tie_mae = np.abs(np.einsum("jn,n->j", Q[:, tst_u, 1], tst_w_norm) - emp_tst[1])
            j_right_mae = np.abs(np.einsum("jn,n->j", Q[:, tst_u, 2], tst_w_norm) - emp_tst[2])
            j_acc3 = (pred_mat[:, tst_u] == y[tst_u][None, :]) @ tst_w_norm
            j_aurc = np.array([expanded_aurc(Q[j, tst_u], y[tst_u], tst_mult) for j in range(J)], dtype=np.float64)

            val_perm = rng.permutation(val_u)
            for n in budgets:
                n_eff = min(n, len(val_perm))
                if n_eff < n:
                    cap_counts[n] += 1
                v_idx = val_perm[:n_eff]

\Cref{prop:pearson} says what correlation is \emph{for}: it ranks judges by how good they would be after the best affine fix. It says nothing about risk as deployed. (Least squares orders by $\rho^2$ and allows $\beta<0$; selector AP uses signed $\rho$, which gives the same order among positively correlated judges. Murphy's decomposition of the mean-squared-error skill score into $\rho^2$ minus conditional and unconditional bias terms \citep{murphy1988skill} is the population analogue.) In particular:

\begin{remark}[No correlation threshold certifies a forecaster; L]
\label{rem:invariance}
Pearson is invariant to $q\mapsto a+\beta q$ ($\beta>0$) [L, \texttt{pearson\_pos\_affine\_inv}], and strictly increasing maps preserve all strict pairwise orders [L, \texttt{strictMono\_order\_iff}], leaving tie-free rank correlations unchanged. Deployed proper risk is not: for unconstrained scalars, $(a,\beta)$ makes squared error arbitrarily large at fixed $\rho$ [L, \texttt{deployed\_sq\_risk\_unbounded}], and on $[0,1]^2$ a witness achieves $\rho=1$ with Brier skill $-3/5<0$ [L, \texttt{simplex\_rho\_one\_neg\_skill\_witness}]. Thus no $\rho$ (or rank correlation) bounds deployed proper risk or certifies positive skill; on $K{\ge}3$ ordinal simplices, correlation, scalar MSE, and \emph{every} mean-only recalibrator $F(\E_q[y])$ are blind to spread and shape---a $K{=}3$ witness with $\E_q[y]{=}\E_{p^*}[y]$ ($\rho{=}1$, $0$ MSE) suffers $-81.82\%$ $\nRPS$ skill, and any mean-only recalibrator on an equal-mean consensus-vs-polarized pair incurs excess $\nRPS \ge 1/16$ [L, \texttt{ordinalRPS\_*}, \texttt{mean\_equiv\_*}, \texttt{ordinal\_k3\_*}].
\end{remark}

\begin{proposition}[Three rulers, three orders; L]
\label{prop:toy}
An exact-rational three-judge witness gives raw Brier order (Cal, Aff, Mono), Pearson order (Aff, Cal, Mono), and best-monotone-recalibrated \emph{excess} risk (squared distance to $p^*$) putting Aff and Mono at 0 ahead of Cal, which has excess $\ge 1/100$ under \emph{every rational} recalibrator [L, \texttt{toy\_*}, \texttt{toy\_best\_mono\_orders}].
\end{proposition}

Prop.~\ref{prop:pearson} (Pearson; no corresponding result is claimed for Spearman, which is also tested in H3) and the toy example are scalar squared-error statements; the experiments use $K$-category forecasts, the $\nRPS$ and a log-linear recalibrator, for which we claim no ordering theorem. Each ruler is consistent for a different deployment target: the raw proper score for deploying the judge as is, correlation for deploying it after an affine recalibration fitted on labels, and recalibrated proper scores for deploying after a flexible recalibration. This frames the empirical hypotheses below: H4 concerns the as-is target, H3 the recalibrated target.

\subsection{How many single ratings proper-score selection needs}
\begin{proposition}[Wrong-pick bound; L]
12:\paragraph{Lean status.} Details and theorem names are in \cref{app:details,app:lean} (\cref{tab:lean}). All numbered propositions and remarks in \cref{sec:theory} plus the $K{\ge}3$ ordinal mean-equivalence results are Lean~4.36.0 checked [L] (0 \texttt{sorry}, core axioms only; Exps~90, 95, 108, 110, 115A); [N] marks numerical checks.
28:Pearson is invariant to $q\mapsto a+\beta q$ ($\beta>0$) [L, \texttt{pearson\_pos\_affine\_inv}], and strictly increasing maps preserve all strict pairwise orders [L, \texttt{strictMono\_order\_iff}], leaving tie-free rank correlations unchanged. Deployed proper risk is not: for unconstrained scalars, $(a,\beta)$ makes squared error arbitrarily large at fixed $\rho$ [L, \texttt{deployed\_sq\_risk\_unbounded}], and on $[0,1]^2$ a witness achieves $\rho=1$ with Brier skill $-3/5<0$ [L, \texttt{simplex\_rho\_one\_neg\_skill\_witness}]. Thus no $\rho$ (or rank correlation) bounds deployed proper risk or certifies positive skill; on $K{\ge}3$ ordinal simplices, correlation, scalar MSE, and \emph{every} mean-only recalibrator $F(\E_q[y])$ are blind to spread and shape---a $K{=}3$ witness with $\E_q[y]{=}\E_{p^*}[y]$ ($\rho{=}1$, $0$ MSE) suffers $-81.82\%$ $\nRPS$ skill, and any mean-only recalibrator on an equal-mean consensus-vs-polarized pair incurs excess $\nRPS \ge 1/16$ [L, \texttt{ordinalRPS\_*}, \texttt{mean\_equiv\_*}, \texttt{ordinal\_k3\_*}].
3:Automatic judges, usually large language models (LLMs) prompted with a rubric, now grade much of the output of other models \citep{zheng2023judging,liu2023geval}. The standard way to decide whether a judge can be trusted is to collect human ratings on a sample of items and report the correlation or agreement between judge and humans \ci
19:\item Nine preregistered tests with prespecified rules: five CONFIRMED (Exps~94, 99, 100, 112, 113A), three INCONCLUSIVE (Exps~92, 96, 98), and one REFUTED under the $+1$~sp margin in a well-calibrated rank-aligned frontier pool (Exp~114), plus 16/18/19/23-set meta-analyses (\cref{sec:results}).
46:111 & CodeSpec-A/B (45t/160i), 11 judges (4 frontier) & \posthoc & \texttt{All-11} +11.56~sp (\texttt{S45}), oracle skill$>0$ +4.27/+5.71, Frontier-4 null ($-4.19$..$+3.64$); 20-set DL +13.25/+8.98 ($p{=}.0039/.0161$) \\
48:113A & Unseen FRANK CNN/DM (198a/594s), 6 frontier & \prereg & H4 CONFIRMED (+4.42/+2.77~sp, $p_{\text{Holm}}{=}.0040$; recal.\ +3.78/+1.18~sp, $p_{\text{Holm}}{=}.0040/.0060$; 6/6 $>$ base) \\
\paragraph{Selection task.} For a rating set with judges $j=1,\dots,J$, an item-clustered bootstrap replicate resamples items with replacement. Each replicate is split into a \emph{pool} half and a \emph{test} half by item. From the distinct pool items we draw $n$ items (the label budget; primary $n=100$, secondary $n=25$) and one human rating per item from its empirical rating distribution. Each selector picks one judge from these $n$ single ratings (the finite-$N$ statements of \cref{sec:theory} use $N=n$):
Ties are broken at random. The recalibrator is a multinomial logistic map $z=W^\top[\log\max(q,10^{-3}),1]$ fitted by penalized log-likelihood on the sampled ratings, with a ridge penalty pulling $W$ toward the identity map (calibrator F3 of Exp~93: ridge $0.1$, L-BFGS). Each bootstrap replicate averages its 50 pool/test splits, so interval endpoints are percentiles of replicate means. A two-sided $p$-value with the floor cannot go below $2/(G+1)$ for $G=1{,}000$ bootstrap replicates, which after Holm over 4 sets gives the $0.008$ reported in \cref{sec:exp94}.
\paragraph{Targets and regret.} On the test half, each selected judge is scored against the empirical rating distributions. The \emph{raw} target uses the judge as deployed, the \emph{cal} target uses it after recalibration on the sampled ratings, and the \emph{TVD} target uses total variation distance between $q$ and the empirical distribution, which neither selector optimizes. Regret is the selected judge's test risk minus that of the best judge on the test half, divided by the base-rate risk and multiplied by 100 (\q{skill points}); TVD regret is in units of $100\times\TVD$. We report the difference in regret, correlation selector minus proper selector: positive values favour proper selection. Intervals are 2.5 and 97.5 percentiles over replicates; two-sided $p$-values are bootstrap tai
        staged.append(("experiments/exp110/scripts/numeric_check.py", nc_helper.read_bytes()))

    # 3. Also include Exp 112, Exp 113, and Exp 114 anonymized forecasts if present
    for exp_sub in (
        "experiments/112_preregistered_multi_frontier_helpsteer2_model_output_selection_start_21Dec2026/forecasts",
        "experiments/113_preregistered_multi_frontier_frank_cnndm_and_recal_downstream_start_22Dec2026/forecasts",
        "experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/forecasts",
    ):
        fc_dir = REPO_DIR / exp_sub
        if fc_dir.is_dir():
            for fc in sorted(fc_dir.glob("*.jsonl")):
                rel_repo = fc.relative_to(REPO_DIR).as_posix()
                staged.append((_anonymized_arcname(rel_repo), fc.read_bytes()))

    # 4. README
    readme = ("README_ANONYMOUS_SUPPLEMENT.md", _readme_bytes([a for a, _ in staged]))
    staged.insert(0, readme)

    # Write deterministic zip (fixed timestamp for reproducible sha256)
    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for arcname, data in staged:
            zi = zipfile.ZipInfo(filename=arcname, date_time=(2026, 12, 21, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zf.writestr(zi, data)

    leaks = scan_archive(out_path)
    sha256 = hashlib.sha256(out_path.read_bytes()).hexdigest()
# Exp 114 PROTOCOL (12-22-2026): Preregistered Multi-Company 6-Frontier-Judge Selection on Chatbot Arena 140k Pairwise Preferences

## 1. Research Question & Motivation
In `Exp 99` (Chatbot Arena 140k pairwise human preferences, $K = 3$: `left wins`, `tie/both_bad`, `right wins`), proper-score (`nRPS`) selection beat Spearman and Pearson by `+34.67 / +32.82` skill points ($p_{\text{Holm}} = 0.004$), **but all 7 open-weight judges trailed the uninformative base rate (`0.232` RPS)**, so `nRPS` won only by picking the least harmful forecaster (`Qwen-1.5B`, Spearman `-0.018`).
Pairwise preference evaluation is the canonical real-world LLM-as-a-Judge deployment setting. While `Exp 112` (`HelpSteer2`) and `Exp 113A` (`FRANK CNN/DM`) established proper-score selection gains in 3-company frontier pools beating the base rate on Likert helpfulness and summarization factuality, **no multi-company frontier study yet tests whether 2026 frontier judges beat the base rate on Chatbot Arena pairwise preference and whether proper-score selection still beats correlation and discrete pairwise agreement metrics (`3-way accuracy`, `Cohen's kappa`)**.

## 2. Data, Provenance & Unbiased Sampling (Frozen Before Any Forecast)
- **Source:** `lmarena-ai/arena-human-preference-140k` @ `6322995ab34d7c2693e3f47dd13fa5caa0789a74` (ungated; exact `Exp 99` pinned release and `manifest/task_manifest.jsonl.gz`), restricted strictly to `Exp 99`'s `4,800` `analysis` battles (`Exp 99`'s `1,200` `pilot` battles are never touched).
- **Orientation & label encoding:** Identical to `Exp 99` (`0 = left wins`, `1 = tie or both_bad`, `2 = right wins`; deterministic left/right orientation by `SHA-256("exp99-order|" + task_id)` verified against `Exp 99`'s committed `left_output_conv_sha256` and `right_output_conv_sha256`). Each battle has `1` human preference vote.
- **Metadata-only length filter (zero truncation, zero outcome conditioning):** Keep `analysis` battles with `len(prompt) <= 3,500`, `len(reply_left) <= 4,500`, and `len(reply_right) <= 4,500` characters so **`0/540` battles are truncated**.
- **Deterministic sample:** Order qualifying prompt-disjoint battles by ascending `SHA-256("exp114-sample|" + group_id)` and take the first **`T = 540` battles** (`30` batches of `18` distinct prompt clusters, `0` prompt collisions within any batch).
- **No-label-in-git & strict elicitation isolation:** Committed `manifest/exp114_sample_manifest.json` stores ONLY `task_id`, `group_id`, `set`, `batch_id`, `left_output_conv_sha256`, and `right_output_conv_sha256` (zero raw texts, zero model names, zero human vote labels in Git). Runtime outputs split into two separate `/tmp` files: `/tmp/exp114_texts_only.jsonl` (texts only, read by `elicit_frontier_exp114.py`) and `/tmp/exp114_labels_private.jsonl` (labels only, read exclusively by `run_exp114.py` and verified against the frozen whole-table `labels_sha256` recorded in `manifest/sample_audit.json`).

## 3. Fixed 6-Judge 3-Company Frontier Pool (`round-robin`, `$0.00` Cash Spend)
All 6 judges receive the identical prompt template (user prompt + `<assistant_A>` left reply + `<assistant_B>` right reply, zero model names, zero labels) eliciting a 3-simplex `[p_left, p_tie, p_right]` summing to `1.0`:

exec
/bin/zsh -lc 'export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0; a=(experiments/114_*); b=(experiments/115_*); c=(experiments/101_*); p=(paper_latex_and_notes/ICML2027_*); py=~/uv_envs/veribench/bin/python; export OPENBLAS_NUM_THREADS=1; $py -Bu -c '"'import sys, json, runpy, subprocess, collections, zipfile, hashlib
from pathlib import Path
from unittest.mock import patch
import numpy as np
a,b,c,p=map(Path,sys.argv[1:])
with patch.object(Path,\"write_text\",lambda p,data,**kw:print(\"101f report reproduced\",json.loads(data)==json.loads(p.read_text()))):
 runpy.run_path(str(next(c.glob(\"scripts/*23set*.py\"))))[\"main\"]()
sys.path.insert(0,str(a/\"scripts\"))
import run_exp114 as r
reg=json.loads((a/\"REGISTRATION.json\").read_text())
print(\"freeze\",reg[\"registration_commit\"],len(reg[\"files_sha256\"]))

tasks,judges,q,y,h,meta=r.load_data(r.LABELS_CACHE,reg[\"registration_commit\"])
print(meta)
o=[json.loads(i) for i in next(a.glob(\"exp114b*/*jsonl\")).read_text().splitlines()]
idx={t[\"task_id\"]:t[\"batch_id\"] for t in tasks}
assert len(o)==len({i[\"task_id\"] for i in o})==len(idx)
assert all(i[\"judge\"]==\"anthropic__claude-opus-5-5\" and i[\"registration_commit\"]==reg[\"registration_commit\"] and i[\"batch_id\"]==idx[i[\"task_id\"]] for i in o)
op={i[\"task_id\"]:r.validate_simplex_k3(i[\"p\"]) for i in o}
qs=dict(zip(judges,q));qs[o[0][\"judge\"]]=r.floor_renorm(np.array([op[t[\"task_id\"]] for t in tasks]))
for path in (next(a.glob(\"results/*.json\")),next(a.glob(\"exp114b*/*.json\"))):
 d=json.loads(path.read_text());js=[j[\"judge\"] for j in d[\"judges\"]];qq=np.stack([qs[j] for j in js])
 from scipy.stats import rankdata
 rng=np.random.default_rng(202612114)
 loss=((qq[:,:,0]-h[:,0])**2+(qq[:,:,2]-h[:,2])**2)/2
 mu=np.einsum(\"jnk,k->jn\",qq,r.GRADES)
 pred=qq.argmax(-1)
 hit=(pred==y).T
 err=np.abs(pred-y).T
 pm=np.eye(3)[pred.T]
 def corr(x,t):
  x=x-x.mean(-1,keepdims=True)
  t=t-t.mean(-1,keepdims=True)
  return (x*t).sum(-1)/np.sqrt((x*x).sum(-1)*(t*t).sum(-1))
 V=[]; T=[]; A=[]
 for i in range(1000):
  u,w=np.unique(rng.integers(540,size=540),return_counts=True)
  z=len(u)//2
  for k in range(50):
   perm=rng.permutation(len(u))
   val=u[perm[:z]]; tv=perm[z:];test=u[tv]; wt=w[tv]
   v=rng.permutation(val)[:100];V.append(v)
   obs=hit[v].sum(0)
   ex=pm[v].sum(0)@(np.abs(np.arange(3)[:,None]-y[v]).mean(1))
   kappa=1-err[v].sum(0)/ex
   for x in (obs,kappa):
    nt=(x>=x.max()-1e-12).sum()
    if nt>1:rng.integers(nt)
   g=h[val].mean(0)
   base=((g[0]-h[test,0])**2+(g[2]-h[test,2])**2)/2
   T.append(100*(loss[:,test]@wt)/(base@wt))
   if len(V)==500:
    v=np.array(V);t=np.array(T);m=mu[:,v].transpose(1,0,2);yy=y[v][:,None,:].astype(float)
    s=corr(rankdata(m,axis=-1),rankdata(yy,axis=-1)).argmax(1)
    pe=corr(m,yy).argmax(1);rp=loss[:,v].mean(-1).argmin(0)
    ii=np.arange(len(v));A.extend(np.stack([t[ii,s]-t[ii,rp],t[ii,pe]-t[ii,rp]],1))
    V=[];T=[]
 aa=np.array(A).reshape(1000,50,2).mean(1)
 print(js,\"primary replay\",aa.mean(0),np.percentile(aa,[2.5,97.5],axis=0),flush=True)
' "'$a $b $c $p' in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals
 succeeded in 9680ms:
101f report reproduced True
=== dedup_19_frontier_arena_hs2 ===
  spearman: DL=+8.55 [+5.49,+11.60] HKSJ p=0.0241 pos=17/19 ci<0=0
  pearson : DL=+5.03 [+3.08,+6.98] HKSJ p=0.0663 pos=18/19 ci<0=0
=== all_23 ===
  spearman: DL=+11.06 [+7.69,+14.42] HKSJ p=0.0034 pos=21/23 ci<0=0
  pearson : DL=+7.23 [+5.02,+9.44] HKSJ p=0.0144 pos=22/23 ci<0=0
freeze 21a64203b37504e5fe147632091d5545fe599fe8 6
{'usable_judges': ['openai__gpt-6.3-astra', 'openai__gpt-6.2-astra', 'google__gemini-4-carbon-low', 'google__gemini-4-neon-low'], 'excluded_judges': {'anthropic__claude-opus-5-5': {'valid': 359, 'rejected': 0, 'total': 540, 'frac': 0.6648}, 'anthropic__claude-sonnet-5-5': {'valid': 0, 'rejected': 0, 'total': 540, 'frac': 0.0}}, 'valid_counts': {'openai__gpt-6.3-astra': 540, 'openai__gpt-6.2-astra': 540, 'anthropic__claude-opus-5-5': 359, 'anthropic__claude-sonnet-5-5': 0, 'google__gemini-4-carbon-low': 540, 'google__gemini-4-neon-low': 540}, 'labels_sha256_verified': 'c9a0686d16aa4bb5ed4d422f1992a3a4370931e5c540463b37fc14c38fca162c'}
['openai__gpt-6.3-astra', 'openai__gpt-6.2-astra', 'google__gemini-4-carbon-low', 'google__gemini-4-neon-low'] primary replay [0.13403858 0.1146295 ] [[-0.50136706 -0.38441892]
 [ 0.98204958  0.81811467]]
['openai__gpt-6.3-astra', 'openai__gpt-6.2-astra', 'anthropic__claude-opus-5-5', 'google__gemini-4-carbon-low', 'google__gemini-4-neon-low'] primary replay [0.12638768 0.0281413 ] [[-0.60664887 -0.61353355]
 [ 1.37966366  0.92056015]]

exec
/bin/zsh -lc 'export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0; a=(experiments/114_*); b=(experiments/115_*); c=(experiments/101_*); p=(paper_latex_and_notes/ICML2027_*); py=~/uv_envs/veribench/bin/python; export OPENBLAS_NUM_THREADS=1; $py -B -c '"'
from pathlib import Path
import json,sys,zipfile,collections,runpy,re
a,b,c,p=map(Path,sys.argv[1:]);z=zipfile.ZipFile(next(p.glob(\"*.zip\")))
print(\"stale paper files\",[s for s in z.namelist() if s.startswith(\"paper/\") and (p/s[6:]).read_bytes()"'!=z.read(s)])
print("ZIP source SHA hits",[s for s in z.namelist() if b"21a64203b375" in z.read(s)])
print("explicit identifiers",[(s,len(re.findall(rb"(?:['"\\w.-]+@[\\w.-]+\\.[a-z]{2,}|github\\.com/(?"'!leanprover|leanprover-community))",z.read(s),re.I))) for s in z.namelist() if re.search(rb"(?:['"\\w.-]+@[\\w.-]+\\.[a-z]{2,}|github\\.com/(?"'!leanprover|leanprover-community))",z.read(s),re.I)])
print("supplement",z.read("README_ANONYMOUS_SUPPLEMENT.md").decode()[:800])
for e in ["114","115","101"]:
 print(e,[n for n in z.namelist() if "/exp"+e+"/" in n and (".py" in n or "REGISTRATION" in n or "complete" in n)])
print("in supplement", [s for s in z.namelist() if s.endswith("elicit_frontier_exp114.py")])
print("FRANK cluster 1",len(json.loads(next(Path("experiments").glob("113_*/manifest/exp*_sample_manifest.json")).read_text())["tasks"]))
'"' "'$a $b $c $p; sed -n '"'240,270p' "'$b/lean/OrdinalShape115.lean; sed -n '"'45,57p' "'$p/sections/01_intro.tex; grep -n '"'exp114\\|exp115\\|23sets' "'$p/scripts/build_anonymous_supplement.py; git --no-optional-locks status -sb 2>/dev/null |cut -c1-85|tail -14' in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals
 succeeded in 1789ms:
stale paper files ['paper/main.tex', 'paper/sections/01_intro.tex', 'paper/sections/04b_stress_tests.tex', 'paper/sections/06_limits.tex', 'paper/sections/B_overnight_appendix.tex']
ZIP source SHA hits ['experiments/exp114/results/exp114_results.json', 'experiments/exp114/exp114b_frontier5_sensitivity/exp114b_results.json', 'experiments/exp114/forecasts/anthropic__claude-opus-5-5.jsonl', 'experiments/exp114/forecasts/google__gemini-4-carbon-low.jsonl', 'experiments/exp114/forecasts/google__gemini-4-neon-low.jsonl', 'experiments/exp114/forecasts/openai__gpt-6.2-astra.jsonl', 'experiments/exp114/forecasts/openai__gpt-6.3-astra.jsonl']
explicit identifiers [('paper/algorithm.sty', 1), ('paper/algorithmic.sty', 2), ('paper/fancyhdr.sty', 1), ('paper/icml2027.bst', 1), ('paper/icml2027.sty', 1), ('paper/main.tex', 1)]
supplement # Anonymous Supplementary Material (ICML 2027)

This archive contains the double-blind anonymized paper sources, Lean 4.36.0 formal
proofs (`experiments/exp108/`, `experiments/exp110/`), and de-identified reproduction
scripts and summary tables for the empirical studies reported in the manuscript.

## Verification
- Lean 4 proofs: run `lake build` inside `experiments/exp110/lean` (Lean 4.36.0 + Mathlib v4.36.0).
- Numerical checks: `python3 experiments/exp110/scripts/numerical_check_exp110.py`.
- Selection analyses: `python3 experiments/exp111/scripts/run_exp111.py` and
  `python3 experiments/exp112/scripts/run_exp112.py` (when included).

Total archived files: 98

114 ['experiments/exp114/scripts/run_exp114.py']
115 ['experiments/exp115/scripts/numerical_check_115.py']
101 []
in supplement []
FRANK cluster 1 594
    simp [expGrade, Qpt, Fin.sum_univ_three]
  have hmuQ1 : expGrade (Qpt 1) = 6/5 := by
    simp [expGrade, Qpt, Fin.sum_univ_three]; norm_num
  have hmeq : ∀ i : Fin 2, expGrade (Qpt i) = expGrade (Pwit i) :=
    Fin.forall_fin_two.mpr ⟨hmuQ0.trans hmuP0.symm, hmuQ1.trans hmuP1.symm⟩
  have hcorr : trueCorr (fun i => expGrade (Qpt i)) (fun i => expGrade (Pwit i)) = 1 := by
    have hfun : (fun i => expGrade (Qpt i)) = (fun i => expGrade (Pwit i)) := funext hmeq
    rw [hfun]
    have hvar : varM (fun i => expGrade (Pwit i)) = 1/100 := by
      unfold varM covM meanM
      simp [Fin.sum_univ_two, hmuP0, hmuP1]
      norm_num
    unfold trueCorr
    have hcov : covM (fun i => expGrade (Pwit i)) (fun i => expGrade (Pwit i)) = 1/100 := hvar
    rw [hcov, hvar]
    have hsq : Real.sqrt ((1/100 : ℝ) * (1/100 : ℝ)) = 1/100 := by
      rw [← sq, Real.sqrt_sq (by norm_num)]
    rw [hsq]
    norm_num
  have hRPS_P : meanExpectedRPS Pwit Pwit = 49/200 := by
    simp [meanExpectedRPS, expectedRPS, rpsSingle, cdf, indCdf, Pwit, Fin.sum_univ_two, Fin.sum_univ_three]
    norm_num
  have hRPS_B : meanExpectedRPS Bbase Pwit = 99/400 := by
    simp [meanExpectedRPS, expectedRPS, rpsSingle, cdf, indCdf, Pwit, Bbase, Fin.sum_univ_two, Fin.sum_univ_three]
    norm_num
  have hRPS_Q : meanExpectedRPS Qpt Pwit = 9/20 := by
    simp [meanExpectedRPS, expectedRPS, rpsSingle, cdf, indCdf, Pwit, Qpt, Fin.sum_univ_two, Fin.sum_univ_three]
    norm_num
  refine ⟨hPsum, hQsum, hmeq, hcorr, ?_, ?_⟩
  · rw [hRPS_P, hRPS_B]; norm_num
  · rw [hRPS_B, hRPS_Q]; norm_num
101--107 & Exps~93/94/98 (101b: +99/100) & \posthoc & Meta-analysis (16/18 sets) \& 6 leak-free stress tests \\
111 & CodeSpec-A/B (45t/160i), 11 judges (4 frontier) & \posthoc & \texttt{All-11} +11.56~sp (\texttt{S45}), oracle skill$>0$ +4.27/+5.71, Frontier-4 null ($-4.19$..$+3.64$); 20-set DL +13.25/+8.98 ($p{=}.0039/.0161$) \\
112 & HelpSteer2 (240p/480i), 5 frontier (3 cos.) & \prereg & H4 CONFIRMED (+7.14/+4.76~sp, $p_{\text{Holm}}{=}.0040$; leak-free $\text{val\_skill}{>}0$: +5.49/+4.14~sp; 3/5 $>$ base rate) \\
113A & Unseen FRANK CNN/DM (198a/594s), 6 frontier & \prereg & H4 CONFIRMED (+4.42/+2.77~sp, $p_{\text{Holm}}{=}.0040$; recal.\ +3.78/+1.18~sp, $p_{\text{Holm}}{=}.0040/.0060$; 6/6 $>$ base) \\
114 & Arena 140k (540b), 4 frontier (2 cos.; 114b: 5/3 cos.) & \prereg & H4 REFUTED (+0.14/+0.12~sp, $p_{\text{Holm}}{=}1.0$; 4/4 $>$ base, 70.25\% dom.; 114b: +0.15/+0.04~sp) \\
115 & Lean $K{\ge}3$ ordinal + 7-set dispersion \& CV recal. & Lean + \posthoc & 6/6 Lean decls (0 \texttt{sorry}); frontier +24.9--25.9~sp vs sharp; 2p recal.\ resolves FRANK (+0.25/$-$0.07) \\
\bottomrule
\end{tabular}}
\end{table}
123:    "experiments/101_lodo_and_random_effects_meta_analysis_sixteen_sets_start_20Dec2026/results/meta_analysis_23sets_sensitivity.json",
125:    "experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/scripts/run_exp114.py",
126:    "experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/manifest/exp114_sample_manifest.json",
128:    "experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/results/exp114_results.json",
129:    "experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/results/exp114_judge_table.csv",
130:    "experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/exp114b_frontier5_sensitivity/exp114b_results.json",
138:    "experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/results/exp115b_synthesis.json",
211:        "proofs (`experiments/exp108/`, `experiments/exp110/`, `experiments/exp115/`), and de-identified\n"
212:        "reproduction scripts and summary tables for Exps 101--115 (including `exp114/` and `exp115/`).\n\n"
 M paper_latex_and_notes/mega_tech_report/mega_meta.tex
 M paper_latex_and_notes/mega_tech_report/mega_results.tex
 M paper_latex_and_notes/mega_tech_report/mega_tech_report.pdf
?? experiments/101_lodo_and_random_effects_meta_analysis_sixteen_sets_start_20Dec2026
?? experiments/101_lodo_and_random_effects_meta_analysis_sixteen_sets_start_20Dec2026
?? experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_s
?? experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_s
?? experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_s
?? experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_s
?? experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_s
?? experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_
?? paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/qa/QA_ROUND8_CODEX_12-2
?? paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/qa/QA_ROUND8_GEMINI_NEO
?? paper_latex_and_notes/mega_tech_report/results/114_115_arena_frontier_and_ordinal_

exec
/bin/zsh -lc 'export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0; a=(experiments/114_*); b=(experiments/115_*); c=(experiments/101_*); p=(paper_latex_and_notes/ICML2027_*); py=~/uv_envs/veribench/bin/python; export OPENBLAS_NUM_THREADS=1; ls -lT $p/{main.*,*.zip,sections/*} $b/{scripts/*.py,results/*json} | awk '"'{print "'$6,$7,$8,$10}'"'|sed 's|.*/||'; grep -nE 'hash\\(|cv5_oof|vm =|fold|seed|reps.*default' "'$b/scripts/run_exp115*; grep -nE '"'115B|114b|23.set|115\\)|115\\}' "'$p/sections/{04b*,B*,06*} $p/main.tex |cut -c1-75,81-90,98-145,185-265,1050-1850,2180-3100; python3 $p/scripts/verify_numbers.py; grep -E '"'overfull|Overfull|undefined|Output written' "'$p/main.log; date' in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals
 succeeded in 121ms:
exp115b_synthesis.json
lean_check_115_report.json
numerical_check_115_report.json
lean_check_115.py
numerical_check_115.py
run_exp115_synthesis.py
icml2027_anonymous_supplement.zip
main.aux
main.bbl
main.blg
main.fdb_latexmk
main.fls
main.log
main.out
main.pdf
main.tex
01_intro.tex
02_theory.tex
03_methods.tex
04_results.tex
04b_stress_tests.tex
05_related.tex
06_limits.tex
A_appendix.tex
B_overnight_appendix.tex
160:def cv5_oof_nrps(log_q: np.ndarray, y: np.ndarray, h_oh: np.ndarray, vals: np.ndarray, mode: str) -> float:
164:        vm = (np.arange(n) % 5) == f
382:def run_audit_b_recal_phase(ds: dict, budgets: tuple[int, ...] = (25, 50, 100, 200), reps: int = 120, splits: int = 5, seed: int = 202612115) -> dict:
400:    rng = np.random.default_rng(seed + (zlib.crc32(ds["name"].encode("utf-8")) % 10000))
467:                    cv_1p[j] = cv5_oof_nrps(logQ[j, v_idx], yv, hv_oh, vals, "1p")
472:                    cv_2p[j] = cv5_oof_nrps(logQ[j, v_idx], yv, hv_oh, vals, "2p")
510:    ap.add_argument("--reps", type=int, default=120)
paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/04b_strests.tex:3ection{Targeted leak-free stress tests and front
paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/04b_strests.tex:4 \emph{Format (Exp~107), Lean~4 (Exps~108, 110, \& dispersion/recal.\ (Exp~115B).} Verbalized JSON grows gains on 4/5 sets ($+8.114 (Arena, 4/4 $>$ base, dom.\ 70.25\%; \cref{tab:exp114}) is \textbf{REFUTED} (+0.14/+0.12~sp, $p_{\text{Holm}}{=}1.0$; 114b +0.15/+0.04; 23-set DL $+11.06/+7.23$, $p{=}.0034/.0144$). Exp~115B (\cref{tab:exp115}) shows $+25.85$ (HS2) and $+24.93$~sp (Arena) frontier dispersion skill over sharp mean-matched collapse (identical $\rho$), near-zero in-sample vs.\ CV5 gap ($[-0.28,+0.22]$~sp), and 2p recalibration resolving FRANK ($+4.13/+2.25\to +0.25/-0.07$~sp).
paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/B_overnappendix.tection{Additional Stress Tests and Frontier Exte
paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/B_overnappendix.t\subsection{Preregistered Arena 140k frontier st/ CV recalibration (Exp~115)}
paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/B_overnappendix.t\label{app:exp114_115}
paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/B_overnappendix.tExp~114 (\prereg; 2-step pre-forecast freeze prite frontier judges from 3 companies on $T{=}540$ untruncated prompt-disjoint Arene $+1$~sp practical-absence margin ($+0.14$ $[-0.50,+1.00]$~sp vs Spearman, $+0.12$ $[-0.38,+0.81]$~sp vs Pearson, $p_{\text{Holm}}{=}1.0000$; 0 reversal). Post hoc Exp~114b completes \texttt{claude-opus-5-5} to 540/540 ($0.2111$, $+10.06$~sp, 5/5 $>$ base, 55.70\% dom.), yielding the same \textbf{REFUTED} boundary ($+0.15/+0.04$~sp; \cref{tab:exp114}). Adding Exp~114 to Exp~101 (\texttt{all\_23}, pooling both OW and frontier runs on HS2/Arena) preserves DL $+11.06$ ($p_{\text{HKSJ}}{=}0.0034$, 21/23 pos, 0 CIs $<0$) vs Spearman and $+7.23$ ($p_{\text{HKSJ}}{=}0.0144$, 22/23 pos) vs Pearson (family-clustered across 16 families: $+13.33/+9.07$~sp, $p_{\text{HKSJ}}{=}0.0106/0.0330$); deduplicated \texttt{dedup\_19} (replacing OW HS2/Arena with Frontier HS2/Arena) yields $+8.55/+5.03$~sp ($p_{
paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/B_overnappendix.t\caption{Exp~114 (\prereg, Arena 140k $T{=}540$  base rate, 70.25\% dom., $B{=}1{,}000\times 50$) and post hoc Exp~114b (3-compan
paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/B_overnappendix.tExp~114b (\posthoc, F5) & 3-company Frontier-5 a.30] & +0.04 [$-$0.61, +0.93] & 1.0000 / 1.0000 \\
paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/B_overnappendix.t\caption{Exp~115B (\posthoc, $n{=}100$, $60\timeeal-judge mean-matched dispersion gain over sharp adjacent collapse (\texttt{Full
paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/B_overnappendix.t\label{tab:exp115}
paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/06_limix:3:\parageregistered lineage and scope.} Exp~92 (9 seen se \prereg\ INCONCLUSIVE; Exps~94, 99, 100, 112, and 113A returned \prereg\ CONFIR
paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/sections/06_limix:5:\paragnclusion.} Correlation measures potential accuraloyed forecast quality. Across 16 sets, item-level proper scores save +10.87~sp o
paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/main.tex:63:LLM s are routalidated by correlating their scores with human , the target an evaluation judge should forecast is the item-level human rating dExp~94, CONFIRMED), and 3 preregistered LLM-output sets (Exp~98, INCONCLUSIVE, 3/6 pass, 6/6 pos)---random-effects meta-analysis (Exp~101) shows proper-score selection saves \textbf{+10.87 skill points (sp)} over Spearman (DL [6.54, 15.19], $p=8.5\times10^{-7}$; HKSJ [1.84, 19.89], $p=0.0215$; 14/16 pos, 0/16 CIs $<0$) and \textbf{+7.06} over Pearson (HKSJ [$-0.40$, 14.52], $p=0.0619$; excl.\ Humicroedit $p=0.0036/0.0060$). Four preregistered model-output studies return \textbf{CONFIRMED}: Arena 140k OW (Exp~99, 4{,}800 battles: \textbf{+34.67/+32.82~sp}), XSumFaith OW (Exp~100, 1{,}494 summaries: \textbf{+53.04/+30.76~sp}; recal.\ +18.80/+15.97; all 7 OW $<$ base), HelpSteer2 3-company frontier (Exp~112, 3/5 $>$ base: \textbf{+7.14/+4.76~sp}, $\text{val\_skill}{>}0$ \textbf{+5.49/+4.14}), } under the $+1$~sp margin (+0.14/+0.12~sp, $p_{\text{Holm}}=1.0$, 0 reversal; 3-co.\ Exp~114b +0.15/+0.04), confirming falsifiability in well-calibrated rank-aligned pools. Meta-analytic gains persist across 18 (+13.13/+9.17~sp, $p=0.0071/0.0226$) and 23 sets (+11.06/+7.23~sp, $p=0.0034/0.0144$). Leak-free stress tests show gains transfer to downstream decisions (Exp~102, 0/40 reversals), hold at $k=1$ (Exp~104) and $n\in[25,400]$ (Exp~105), track pool non-dominance (Exp~106), grow under verbalization (Exp~107), and reflect $+24.9\text{--}25.9$~sp of frontier dispersion skill over sharp mean-matched collapse plus sharpness miscalibration resolved by 2-parameter recalibration (Exp~115); under shift (Exp~103), recalibration helps 18/18 (cutting \texttt{sbic:low$\to$high} from $-43.70$ to $-9.59$~sp).
PDF pages=16, Impact=8, AI_Disclosure=8, Checks=260, Errors=0
Output written on main.pdf (16 pages, 428704 bytes).
Tue Dec 22 13:27:25 CST 2026

exec
/bin/zsh -lc "export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0; a=(experiments/114_*); b=(experiments/115_*); c=(experiments/101_*); p=(paper_latex_and_notes/ICML2027_*); py=~/uv_envs/veribench/bin/python; export OPENBLAS_NUM_THREADS=1; sed -n '123,144p;182,194p' "'$a/scripts/run_exp114.py; grep -n '"'zlib\\|hash\\|seed\\|cluster\\|reps' "'$b/scripts/run_exp115* |tail -20; sed -n '"'221p;244p' "'$p/sections/B*; ls -lT $b/scripts/run_exp115* $b/results/exp115* $p/main.{pdf,tex} $p/*.zip; rg '"'def ensure_frank_texts|def load_human_counts' -A22 experiments/113_*/scripts/{run_exp113.py,elicit_frontier_exp113.py}|sed 's|.*\\.py.||'" in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals
 succeeded in 0ms:
def floor_renorm(p: np.ndarray) -> np.ndarray:
    p = np.asarray(p, dtype=np.float64)
    k = p.shape[-1]
    p = np.clip(p, 0.0, None)
    s = p.sum(axis=-1, keepdims=True)
    p = np.where(s > 0, p / np.where(s > 0, s, 1.0), 1.0 / k)
    p = (1.0 - k * EPS_FLOOR) * p + EPS_FLOOR
    return p / p.sum(axis=-1, keepdims=True)


def rps_k3(q: np.ndarray, h: np.ndarray) -> np.ndarray:
    f = np.cumsum(q, axis=-1)[..., :-1]
    g = np.cumsum(h, axis=-1)[..., :-1]
    return np.mean(f * f - 2.0 * f * g + g, axis=-1)


def ce_k3(q: np.ndarray, h: np.ndarray) -> np.ndarray:
    return -np.sum(h * np.log(np.clip(q, EPS_FLOOR, 1.0)), axis=-1)


def tvd_k3(q: np.ndarray, h: np.ndarray) -> np.ndarray:
    return 0.5 * np.sum(np.abs(q - h), axis=-1)
def holm_adjust(pvals: list[float]) -> list[float]:
    m = len(pvals)
    order = np.argsort(pvals)
    adj = np.empty(m, dtype=np.float64)
    running = 0.0
    for rank, idx in enumerate(order):
        val = (m - rank) * pvals[idx]
        running = max(running, val)
        adj[idx] = min(1.0, running)
    return [float(x) for x in adj]


def summarize_boot(arr: np.ndarray) -> dict:
182:    clusters = [str(t["group_id"]) for t in tasks]
208:    return {"name": "helpsteer2_frontier6", "K": 5, "judges": judges, "Q": np.stack(q_list, 0), "C": C, "H": H, "clusters": clusters}
222:    clusters = [str(t["article_hash"]) for t in tasks]
234:    return {"name": "frank_cnndm_frontier6", "K": 2, "judges": judges, "Q": np.stack(q_list, 0), "C": C, "H": H, "clusters": clusters}
247:    clusters = [t["group_id"] for t in tasks]
248:    return {"name": "arena140k_frontier6", "K": 3, "judges": judges, "Q": Q, "C": h.copy(), "H": h, "clusters": clusters}
263:    clusters = [r["task_idx"] for r, m in zip(rows, mask) if m]
264:    return {"name": "codespec_s45_all11", "K": 6, "judges": judges, "Q": Q, "C": C, "H": H, "clusters": clusters}
298:        out.append({"name": f"exp94_{s}", "K": K, "judges": judges, "Q": np.stack(qs, 0), "C": C, "H": H, "clusters": ids})
382:def run_audit_b_recal_phase(ds: dict, budgets: tuple[int, ...] = (25, 50, 100, 200), reps: int = 120, splits: int = 5, seed: int = 202612115) -> dict:
391:    # Map clusters to item indices
393:    for idx, cl in enumerate(ds["clusters"]):
399:    import zlib
400:    rng = np.random.default_rng(seed + (zlib.crc32(ds["name"].encode("utf-8")) % 10000))
410:        rep_vals = {k: np.zeros(reps, dtype=np.float64) for k in keys}
413:        for r in range(reps):
503:        summ["cap_frac"] = round(cap_hits / (reps * splits), 4)
505:    return {"dataset": ds["name"], "K": K, "N": int(N), "J": int(J), "reps": reps, "splits": splits, "by_n": out_by_n}
510:    ap.add_argument("--reps", type=int, default=120)
532:        futs = [ex.submit(run_audit_b_recal_phase, ds, (25, 50, 100, 200), args.reps, args.splits) for ds in audit_b_sets]
Exp~114 (\prereg; 2-step pre-forecast freeze prior to any forecast) evaluates 6 candidate frontier judges from 3 companies on $T{=}540$ untruncated prompt-disjoint Arena 140k analysis battles ($K{=}3$: left, tie/\texttt{both\_bad}, right; 0/540 truncated). Four frontier judges across 2 companies passed the frozen $\ge 95\%$ usability gate at 540/540 (100\%): \texttt{gemini-4-carbon-low} ($\nRPS{=}0.2116$, $+9.84$~sp, Sp $0.343$, Pe $0.349$), \texttt{gemini-4-neon-low} ($0.2136$, $+8.99$~sp), \texttt{gpt-6.3-astra} ($0.2152$, $+8.31$~sp), and \texttt{gpt-6.2-astra} ($0.2306$, $+1.76$~sp); \texttt{claude-opus-5-5} (359/540 = 66.5\%, context limit) and \texttt{claude-sonnet-5-5} (0/540, quota limit) were excluded prior to scoring. In contrast to Exp~99 (0/7 OW judges $>$ base rate), all 4/4 frontier judges beat the human base rate ($0.2347$) with near-exact marginal calibration and 70.25\% joint dominance, returning \textbf{REFUTED} under the $+1$~sp practical-absence margin ($+0.14$ $[-0.50,+1.00]$~sp vs Spearman, $+0.12$ $[-0.38,+0.81]$~sp vs Pearson, $p_{\text{Holm}}{=}1.0000$; 0 reversal). Post hoc Exp~114b completes \texttt{claude-opus-5-5} to 540/540 ($0.2111$, $+10.06$~sp, 5/5 $>$ base, 55.70\% dom.), yielding the same \textbf{REFUTED} boundary ($+0.15/+0.04$~sp; \cref{tab:exp114}). Adding Exp~114 to Exp~101 (\texttt{all\_23}, pooling both OW and frontier runs on HS2/Arena) preserves DL $+11.06$ ($p_{\text{HKSJ}}{=}0.0034$, 21/23 pos, 0 CIs $<0$) vs Spearman and $+7.23$ ($p_{\text{HKSJ}}{=}0.0144$, 22/23 pos) vs Pearson (family-clustered across 16 families: $+13.33/+9.07$~sp, $p_{\text{HKSJ}}{=}0.0106/0.0330$); deduplicated \texttt{dedup\_19} (replacing OW HS2/Arena with Frontier HS2/Arena) yields $+8.55/+5.03$~sp ($p_{\text{HKSJ}}{=}0.0241/0.0663$; excl.\ Humicroedit $p{=}0.0037/0.0037$). In Exp~115B (\cref{tab:exp115}), frontier simplices beat sharp mean-matched collapse by $+25.85$ (HS2) and $+24.93$~sp (Arena), while against the mean-only max-entropy baseline 4/4 Arena judges still gain ($+1.17$~sp) whereas 0/6 HS2 judges do ($-2.93$~sp).
\caption{Exp~115B (\posthoc, $n{=}100$, $60\times 5$ shared cluster-disjoint splits): real-judge mean-matched dispersion gain over sharp adjacent collapse (\texttt{Full$-$Adj}, identical $\rho$ to $2.2\times 10^{-16}$) and max-entropy uniform-tilt (\texttt{Full$-$MaxEnt}), plus leak-free 5-fold CV recalibration (1p tilt vs 2p temp+tilt) and in-sample minus CV5 selection difference.}
-rw-r--r--  1 brandomiranda  staff    64354 Dec 22 13:16:30 2026 experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/results/exp115b_synthesis.json
-rw-r--r--  1 brandomiranda  staff    25284 Dec 22 13:26:47 2026 experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/scripts/run_exp115_synthesis.py
-rw-r--r--  1 brandomiranda  staff  1063575 Dec 22 13:20:37 2026 paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/icml2027_anonymous_supplement.zip
-rw-r--r--  1 brandomiranda  staff   428704 Dec 22 13:20:37 2026 paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/main.pdf
-rw-r--r--  1 brandomiranda  staff     5880 Dec 22 13:26:47 2026 paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/main.tex
def ensure_frank_texts(manifest: dict) -> dict[str, dict[str, str]]:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    for rel, fname in [
        ("data/human_annotations_sentence.json", "human_annotations_sentence.json"),
        ("data/benchmark_data.json", "benchmark_data.json"),
    ]:
        out = RAW_DIR / fname
        if not out.exists() or out.stat().st_size == 0:
            urllib.request.urlretrieve(f"{FRANK_BASE}/{rel}", out)

    ann = json.loads((RAW_DIR / "human_annotations_sentence.json").read_text(encoding="utf-8"))
    bench = json.loads((RAW_DIR / "benchmark_data.json").read_text(encoding="utf-8"))
    art_by_hash = {str(r["hash"]): str(r["article"]) for r in bench if len(str(r.get("hash", ""))) == 40 and r.get("article")}
    by_tid: dict[str, tuple[str, str]] = {}
    for r in ann:
        h = str(r.get("hash", ""))
        if len(h) != 40:
            continue
        sys_name = str(r.get("model_name", ""))
        summ = str(r.get("summary", ""))
        tid = "frk/" + sha256_str(f"{h}|{sys_name}|{summ}")[:16]
        by_tid[tid] = (h, summ)

--
def load_human_counts(manifest: dict, ignore_grame: bool = False) -> np.ndarray:
    ann = json.loads((RAW_DIR / "human_annotations_sentence.json").read_text(encoding="utf-8"))
    by_tid: dict[str, list[dict]] = {}
    for r in ann:
        h = str(r.get("hash", ""))
        if len(h) != 40:
            continue
        sys_name = str(r.get("model_name", ""))
        summ = str(r.get("summary", ""))
        tid = "frk/" + hashlib.sha256(f"{h}|{sys_name}|{summ}".encode("utf-8")).hexdigest()[:16]
        by_tid[tid] = r["summary_sentences_annotations"]
    counts = []
    for t in manifest["tasks"]:
        sa = by_tid[t["task_id"]]
        counts.append(annotator_summary_votes(sa, ignore_grame=ignore_grame))
    return np.asarray(counts, dtype=np.float64)


def load_forecasts(manifest: dict, forecast_dir: Path, judge_names: list[str]) -> tuple[list[str], np.ndarray, dict]:
    task_ids = [t["task_id"] for t in manifest["tasks"]]
    N = len(task_ids)
    usability: dict[str, dict] = {}
    usable_names: list[str] = []

exec
/bin/zsh -lc 'export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0; a=(experiments/114_*); b=(experiments/115_*); c=(experiments/101_*); p=(paper_latex_and_notes/ICML2027_*); py=~/uv_envs/veribench/bin/python; export OPENBLAS_NUM_THREADS=1; $py -Bu -c '"'import sys, json, runpy, subprocess, collections, zipfile, hashlib
from pathlib import Path
from unittest.mock import patch
import numpy as np
a,b,c,p=map(Path,sys.argv[1:])
with patch.object(Path,\"write_text\",lambda p,data,**kw:print(\"101f report reproduced\",json.loads(data)==json.loads(p.read_text()))):
 runpy.run_path(str(next(c.glob(\"scripts/*23set*.py\"))))[\"main\"]()
sys.path.insert(0,str(a/\"scripts\"))
import run_exp114 as r
reg=json.loads((a/\"REGISTRATION.json\").read_text())
print(\"freeze\",reg[\"registration_commit\"],len(reg[\"files_sha256\"]))

tasks,judges,q,y,h,meta=r.load_data(r.LABELS_CACHE,reg[\"registration_commit\"])
print(meta)
o=[json.loads(i) for i in next(a.glob(\"exp114b*/*jsonl\")).read_text().splitlines()]
idx={t[\"task_id\"]:t[\"batch_id\"] for t in tasks}
assert len(o)==len({i[\"task_id\"] for i in o})==len(idx)
assert all(i[\"judge\"]==\"anthropic__claude-opus-5-5\" and i[\"registration_commit\"]==reg[\"registration_commit\"] and i[\"batch_id\"]==idx[i[\"task_id\"]] for i in o)
op={i[\"task_id\"]:r.validate_simplex_k3(i[\"p\"]) for i in o}
qs=dict(zip(judges,q));qs[o[0][\"judge\"]]=r.floor_renorm(np.array([op[t[\"task_id\"]] for t in tasks]))
for path in (next(a.glob(\"results/*.json\")),next(a.glob(\"exp114b*/*.json\"))):
 d=json.loads(path.read_text());js=[j[\"judge\"] for j in d[\"judges\"]];qq=np.stack([qs[j] for j in js])
 from scipy.stats import rankdata
 rng=np.random.default_rng(202612114)
 loss=((qq[:,:,0]-h[:,0])**2+(qq[:,:,2]-h[:,2])**2)/2
 mu=np.einsum(\"jnk,k->jn\",qq,r.GRADES)
 pred=qq.argmax(-1)
 hit=(pred==y).T
 err=np.abs(pred-y).T
 pm=np.eye(3)[pred.T]
 def corr(x,t):
  x=x-x.mean(-1,keepdims=True)
  t=t-t.mean(-1,keepdims=True)
  return (x*t).sum(-1)/np.sqrt((x*x).sum(-1)*(t*t).sum(-1))
 def picks(scores):
  eq=scores>=scores.max(1,keepdims=True)-1e-12
  return eq.sum(1),eq.argmax(1)
 A=[];retry=0
 for i in range(1000):
  u,w=np.unique(rng.integers(540,size=540),return_counts=True)
  z=len(u)//2
  done=0
  while done<50:
   vals=[];tests=[];states=[]
   for k in range(50-done):
    perm=rng.permutation(len(u));v=rng.permutation(u[perm[:z]])
    vals.append(v);tests.append(perm[z:]);states.append(rng.bit_generator.state)
    f=v[:100];obs=hit[f].sum(0)
    ex=pm[f].sum(0)@(np.abs(np.arange(3)[:,None]-y[f]).mean(1))
    for x in (obs,1-err[f].sum(0)/ex):
     nt=(x>=x.max()-1e-12).sum()
     if nt>1:rng.integers(nt)
   va=np.array(vals);tt=np.array(tests);test=u[tt];wt=w[tt]
   g=h[va].mean(1)
   base=((g[:,0,None]-h[test,0])**2+(g[:,2,None]-h[test,2])**2)/2
   T=100*(loss[:,test]*wt).sum(-1).T/(base*wt).sum(1)[:,None]
   seq=[];ids=[]
   for n in [25,50,100,200]:
    v=va[:,:n];m=mu[:,v].transpose(1,0,2);yy=y[v][:,None,:].astype(float)
    scores=[-loss[:,v].mean(-1).T,corr(rankdata(m,axis=-1),rankdata(yy,axis=-1)),corr(m,yy)]
    ev=h[v].mean(1)
    elig=(scores[0]>-((ev[:,0]*(1-ev[:,0])+ev[:,2]*(1-ev[:,2]))/2)[:,None])
    elig[elig.sum(1)<2]=True
    for x in scores+[np.where(elig,x,-np.inf) for x in scores]:
     counts,best=picks(x);seq.append((counts,x))
     if n==100:ids.append(best)
    if n==100:
     obs=hit[v].sum(1)
     ex=(pm[v].sum(1)*np.abs(np.arange(3)[None,:,None]-y[v][:,None,:]).mean(2)[:,None,:]).sum(-1)
     kappa=1-err[v].sum(1)/ex
     for x in (obs,kappa):seq.append((picks(x)[0],x))
   # agreement ties are frequent; handle their draws in advance next iteration
   ix=np.where(np.max([x[0] for ii,x in enumerate(seq) if ii not in (18,19)],axis=0)>1)[0]
   end=ix[0]+1 if len(ix) else len(va)
   if len(ix):
    rng.bit_generator.state=states[end-1];retry+=1
    for l,(counts,x) in enumerate(seq):
     if counts[end-1]>1:
      j=r.pick_max(x[end-1],rng)
      if l in (12,13,14):ids[l-12][end-1]=j
   ii=np.arange(end);rp,s,pe=[j[:end] for j in ids[:3]]
   A.extend(np.stack([T[ii,s]-T[ii,rp],T[ii,pe]-T[ii,rp]],1))
   done+=end
 aa=np.array(A).reshape(1000,50,2).mean(1)
 print(js,\"replay\",retry,aa.mean(0),np.percentile(aa,[2.5,97.5],axis=0),flush=True)
' "'$a $b $c $p' in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals
exec
/bin/zsh -lc "export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0; a=(experiments/114_*); b=(experiments/115_*); c=(experiments/101_*); p=(paper_latex_and_notes/ICML2027_*); py=~/uv_envs/veribench/bin/python; export OPENBLAS_NUM_THREADS=1; sed -n '390,448p' "'$b/scripts/run_exp115*; rg '"'RAW_DIR = ' experiments/113_*/scripts/*.py; sed -n '221p;244p' "'$p/sections/B*; ls -lT $b/scripts/run_exp115* $b/results/exp115* $p/main.{pdf,tex} $p/*.zip; head -14 $b/results/exp115*; grep -E '"'reps|splits' "'$b/results/exp115* |head; grep -E '"'115B|reps|split|200|60' "'$b/PROTOCOL.md |tail -1' in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals
 succeeded in 0ms:

    # Map clusters to item indices
    cl_to_items: dict[str, list[int]] = defaultdict(list)
    for idx, cl in enumerate(ds["clusters"]):
        cl_to_items[cl].append(idx)
    cl_keys = sorted(cl_to_items.keys())
    cl_items = [np.array(cl_to_items[k], dtype=np.int64) for k in cl_keys]
    G_n = len(cl_keys)

    import zlib
    rng = np.random.default_rng(seed + (zlib.crc32(ds["name"].encode("utf-8")) % 10000))
    out_by_n = {}

    for n_bud in budgets:
        keys = (
            "raw_sp_gain", "raw_pe_gain",
            "cv1p_sp_gain", "cv1p_pe_gain", "ins1p_minus_cv1p",
            "cv2p_sp_gain", "cv2p_pe_gain", "ins2p_minus_cv2p",
            "cv1p_vs_raw_nrps", "cv2p_vs_cv1p",
        )
        rep_vals = {k: np.zeros(reps, dtype=np.float64) for k in keys}
        cap_hits = 0

        for r in range(reps):
            draw_g = rng.integers(0, G_n, size=G_n)
            uniq_g, mult_g = np.unique(draw_g, return_counts=True)
            half = len(uniq_g) // 2
            acc = {k: 0.0 for k in keys}

            for _ in range(splits):
                perm = rng.permutation(len(uniq_g))
                val_g = uniq_g[perm[:half]]
                tst_g = uniq_g[perm[half:]]
                tst_mult_g = mult_g[perm[half:]]

                val_items = np.concatenate([cl_items[g] for g in val_g])
                tst_items = np.concatenate([cl_items[g] for g in tst_g])
                tst_w = np.concatenate([np.full(len(cl_items[g]), float(m)) for g, m in zip(tst_g, tst_mult_g)])
                tst_w_norm = tst_w / np.sum(tst_w)

                emp_val = np.mean(H[val_items], axis=0)
                base_tst = float(np.sum(tst_w_norm * rps_vec(np.broadcast_to(emp_val, (len(tst_items), K)), H[tst_items])))
                scale = 100.0 / base_tst

                n_eff = min(n_bud, len(val_items))
                if n_eff < n_bud:
                    cap_hits += 1
                v_idx = rng.choice(val_items, size=n_eff, replace=False)

                # Draw 1 random human vote per validation item from empirical H[v_idx]
                cdf_h = np.cumsum(H[v_idx], axis=-1)
                u = rng.random(n_eff)[:, None]
                yv = np.argmax(u <= cdf_h, axis=-1).astype(np.int64)
                hv_oh = np.eye(K, dtype=np.float64)[yv]
                yvf = yv.astype(np.float64)

                # Raw selectors
                v_raw_rps = np.array([float(np.mean(rps_vec(Q[j, v_idx], hv_oh))) for j in range(J)])
                v_sp = np.array([spearman_1d(mu_Q[j, v_idx], yvf) for j in range(J)])
experiments/113_preregistered_multi_frontier_frank_cnndm_and_recal_downstream_start_22Dec2026/scripts/elicit_frontier_exp113.py:RAW_DIR = Path("/tmp/frank_raw_audit")
experiments/113_preregistered_multi_frontier_frank_cnndm_and_recal_downstream_start_22Dec2026/scripts/run_exp113.py:RAW_DIR = Path("/tmp/frank_raw_audit")
Exp~114 (\prereg; 2-step pre-forecast freeze prior to any forecast) evaluates 6 candidate frontier judges from 3 companies on $T{=}540$ untruncated prompt-disjoint Arena 140k analysis battles ($K{=}3$: left, tie/\texttt{both\_bad}, right; 0/540 truncated). Four frontier judges across 2 companies passed the frozen $\ge 95\%$ usability gate at 540/540 (100\%): \texttt{gemini-4-carbon-low} ($\nRPS{=}0.2116$, $+9.84$~sp, Sp $0.343$, Pe $0.349$), \texttt{gemini-4-neon-low} ($0.2136$, $+8.99$~sp), \texttt{gpt-6.3-astra} ($0.2152$, $+8.31$~sp), and \texttt{gpt-6.2-astra} ($0.2306$, $+1.76$~sp); \texttt{claude-opus-5-5} (359/540 = 66.5\%, context limit) and \texttt{claude-sonnet-5-5} (0/540, quota limit) were excluded prior to scoring. In contrast to Exp~99 (0/7 OW judges $>$ base rate), all 4/4 frontier judges beat the human base rate ($0.2347$) with near-exact marginal calibration and 70.25\% joint dominance, returning \textbf{REFUTED} under the $+1$~sp practical-absence margin ($+0.14$ $[-0.50,+1.00]$~sp vs Spearman, $+0.12$ $[-0.38,+0.81]$~sp vs Pearson, $p_{\text{Holm}}{=}1.0000$; 0 reversal). Post hoc Exp~114b completes \texttt{claude-opus-5-5} to 540/540 ($0.2111$, $+10.06$~sp, 5/5 $>$ base, 55.70\% dom.), yielding the same \textbf{REFUTED} boundary ($+0.15/+0.04$~sp; \cref{tab:exp114}). Adding Exp~114 to Exp~101 (\texttt{all\_23}, pooling both OW and frontier runs on HS2/Arena) preserves DL $+11.06$ ($p_{\text{HKSJ}}{=}0.0034$, 21/23 pos, 0 CIs $<0$) vs Spearman and $+7.23$ ($p_{\text{HKSJ}}{=}0.0144$, 22/23 pos) vs Pearson (family-clustered across 16 families: $+13.33/+9.07$~sp, $p_{\text{HKSJ}}{=}0.0106/0.0330$); deduplicated \texttt{dedup\_19} (replacing OW HS2/Arena with Frontier HS2/Arena) yields $+8.55/+5.03$~sp ($p_{\text{HKSJ}}{=}0.0241/0.0663$; excl.\ Humicroedit $p{=}0.0037/0.0037$). In Exp~115B (\cref{tab:exp115}), frontier simplices beat sharp mean-matched collapse by $+25.85$ (HS2) and $+24.93$~sp (Arena), while against the mean-only max-entropy baseline 4/4 Arena judges still gain ($+1.17$~sp) whereas 0/6 HS2 judges do ($-2.93$~sp).
\caption{Exp~115B (\posthoc, $n{=}100$, $60\times 5$ shared cluster-disjoint splits): real-judge mean-matched dispersion gain over sharp adjacent collapse (\texttt{Full$-$Adj}, identical $\rho$ to $2.2\times 10^{-16}$) and max-entropy uniform-tilt (\texttt{Full$-$MaxEnt}), plus leak-free 5-fold CV recalibration (1p tilt vs 2p temp+tilt) and in-sample minus CV5 selection difference.}
-rw-r--r--  1 brandomiranda  staff    64354 Dec 22 13:16:30 2026 experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/results/exp115b_synthesis.json
-rw-r--r--  1 brandomiranda  staff    25284 Dec 22 13:26:47 2026 experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/scripts/run_exp115_synthesis.py
-rw-r--r--  1 brandomiranda  staff  1063575 Dec 22 13:20:37 2026 paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/icml2027_anonymous_supplement.zip
-rw-r--r--  1 brandomiranda  staff   428704 Dec 22 13:20:37 2026 paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/main.pdf
-rw-r--r--  1 brandomiranda  staff     5880 Dec 22 13:26:47 2026 paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/main.tex
{
  "schema_version": "exp115b-synthesis-v1",
  "audit_a_dispersion": [
    {
      "dataset": "helpsteer2_frontier6",
      "K": 5,
      "N": 480,
      "J": 6,
      "is_multi_rater": true,
      "max_abs_dmu_adj": 0.0,
      "max_abs_dmu_maxent": 8.881784197001252e-16,
      "max_abs_corr_diff": 4.0979364362980775e-06,
      "mean_full_minus_adj_sp": 25.85148029801751,
      "mean_full_minus_maxent_sp": -2.933542700572208,
      "reps": 60,
      "splits": 5,
      "reps": 60,
      "splits": 5,
      "reps": 60,
      "splits": 5,
      "reps": 60,
      "splits": 5,
      "reps": 60,
      "splits": 5,
   - **Audit B (Leak-Free 5-Fold Nested CV Recalibration Phase Diagram, $n \in \{25, 50, 100, 200\}$):** Across `HelpSteer2` (`Frontier-6`), `FRANK CNN/DM` (`Frontier-6`), `Arena 140k` (`Frontier-6`), and `Exp 94`'s 4 open-weight sets, compares `As-Is`, `1-Param Exponential Tilt`, and `2-Param Temperature + Tilt` under `5-Fold CV-nRPS`, `In-Sample nRPS`, `Spearman + Recal`, and `Pearson + Recal` on `200 × 10 = 2,000` shared leak-free cluster-disjoint splits per dataset and budget.

exec
/bin/zsh -lc 'export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0; a=(experiments/114_*); b=(experiments/115_*); c=(experiments/101_*); p=(paper_latex_and_notes/ICML2027_*); py=~/uv_envs/veribench/bin/python; export OPENBLAS_NUM_THREADS=1; test -s /tmp/frank_raw_audit/human_annotations_sentence.json && test -s /tmp/frank_raw_audit/benchmark_data.json && $py -Bu -c '"'import sys,json,numpy as np,inspect
from pathlib import Path
sys.path.insert(0,sys.argv[1]+\"/scripts\")
import run_exp115_synthesis as s
saved=json.loads((s.RESULTS_DIR/\"exp115b_synthesis.json\").read_text())
orig=s.cv5_oof_nrps
checks=[]
def audit(*args,**kwargs):
 frame=inspect.currentframe().f_back.f_locals
 if frame[\"n_bud\"]==100 and frame[\"j\"]==0 and args[-1]==\"1p\":
  vals=frame[\"v_idx\"]; g=np.array(frame[\"ds\"][\"clusters\"])
  assert not set(g[vals])&set(g[frame[\"tst_items\"]])
  seen={}
  for i,cl in enumerate(g[vals]):seen.setdefault(cl,set()).add(i%5)
  checks.append(sum(len(fs)>1 for fs in seen.values()))
 return orig(*args,**kwargs)
s.cv5_oof_nrps=audit
for x in [s.load_frank_frontier6(),s.load_helpsteer2_frontier6()]:
 checks.clear()
 t=s.run_audit_b_recal_phase(x,(25,50,100),60,5)
 d=next(k for k in saved[\"audit_b_recal_phase\"] if k[\"dataset\"]==t[\"dataset\"])
 print(t[\"dataset\"],\"crossings\",len(checks),sum(v>0 for v in checks),min(checks),max(checks),np.mean(checks),flush=True)
 print(\"actual v saved\",[(key,v[\"mean\"],d[\"by_n\"][\"100\"][key][\"mean\"]) for key,v in t[\"by_n\"][\"100\"].items() if isinstance(v,dict)],flush=True)
' "'$b' in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals
 succeeded in 20926ms:
101f report reproduced True
=== dedup_19_frontier_arena_hs2 ===
  spearman: DL=+8.55 [+5.49,+11.60] HKSJ p=0.0241 pos=17/19 ci<0=0
  pearson : DL=+5.03 [+3.08,+6.98] HKSJ p=0.0663 pos=18/19 ci<0=0
=== all_23 ===
  spearman: DL=+11.06 [+7.69,+14.42] HKSJ p=0.0034 pos=21/23 ci<0=0
  pearson : DL=+7.23 [+5.02,+9.44] HKSJ p=0.0144 pos=22/23 ci<0=0
freeze 21a64203b37504e5fe147632091d5545fe599fe8 6
{'usable_judges': ['openai__gpt-6.3-astra', 'openai__gpt-6.2-astra', 'google__gemini-4-carbon-low', 'google__gemini-4-neon-low'], 'excluded_judges': {'anthropic__claude-opus-5-5': {'valid': 359, 'rejected': 0, 'total': 540, 'frac': 0.6648}, 'anthropic__claude-sonnet-5-5': {'valid': 0, 'rejected': 0, 'total': 540, 'frac': 0.0}}, 'valid_counts': {'openai__gpt-6.3-astra': 540, 'openai__gpt-6.2-astra': 540, 'anthropic__claude-opus-5-5': 359, 'anthropic__claude-sonnet-5-5': 0, 'google__gemini-4-carbon-low': 540, 'google__gemini-4-neon-low': 540}, 'labels_sha256_verified': 'c9a0686d16aa4bb5ed4d422f1992a3a4370931e5c540463b37fc14c38fca162c'}
['openai__gpt-6.3-astra', 'openai__gpt-6.2-astra', 'google__gemini-4-carbon-low', 'google__gemini-4-neon-low'] replay 62 [0.14029503 0.12489791] [[-0.50145884 -0.37807835]
 [ 0.99847073  0.80835584]]
['openai__gpt-6.3-astra', 'openai__gpt-6.2-astra', 'anthropic__claude-opus-5-5', 'google__gemini-4-carbon-low', 'google__gemini-4-neon-low'] replay 31 [0.14568142 0.03558595] [[-0.67714554 -0.61443175]
 [ 1.30441614  0.92775561]]

exec
/bin/zsh -lc 'export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0; a=(experiments/114_*); b=(experiments/115_*); c=(experiments/101_*); p=(paper_latex_and_notes/ICML2027_*); py=~/uv_envs/veribench/bin/python; export OPENBLAS_NUM_THREADS=1; date; ls -lT $p/main.{pdf,tex,log} $p/*.zip $b/scripts/run_exp115* $b/results/exp115* |cut -b 42-77; python3 $p/scripts/verify_numbers.py; grep -iE '"'overfull|undefined|output written' "'$p/main.log |tail -8; python3 -B -c '"'
from pathlib import Path
import json,sys,zipfile,runpy
a,b,c,p=map(Path,sys.argv[1:]);f=next(p.glob(\"*.zip\")); z=zipfile.ZipFile(f)
print(\"zip\",len(z.namelist()),z.testzip(),len(runpy.run_path(str(p/\"scripts/build_anonymous_supplement.py\"))[\"scan_archive\"](f)),\"stale\",[s for s in z.namelist() if s.startswith(\"paper/\") and (p/s[6:]).read_bytes()"'!=z.read(s)])
print("other files", [s for s in z.namelist() if any(i in s for i in ["115/","114b","23set","REGISTRATION"])])
d=json.loads(next(b.glob("results/exp115b*")).read_text())
for x in d["audit_b_recal_phase"][:2]:print(x["dataset"],x["reps"],x["splits"],[v["mean"] for v in x["by_n"]["100"].values() if isinstance(v,dict)])
d=json.loads(next(c.glob("results/*23sets*")).read_text())
for k,v in list(d.items())[1:]:
 for comp in ["spearman","pearson"]:
  f=v["family_clustered"][comp];print(k,comp, f["mu_re"],f["p_hksj"],v["subgroups"][comp][k+"_excl_humicroedit"]["p_hksj"])
'"' "'$a $b $c $p; sed -n '"'221p;244p;252,254p' "'$p/sections/B*|cut -c1-220,1550-2050; rg -n '"'vm =|crc32|def cv5|n_bud|audit_b_sets =' "'$b/scripts/run_exp115* |head -9; git log -1 --oneline 2>/dev/null' in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals
 succeeded in 1845ms:
Tue Dec 22 13:28:27 CST 2026
54 Dec 22 13:16:30 2026 experiments/
84 Dec 22 13:26:47 2026 experiments/
75 Dec 22 13:20:37 2026 paper_latex_
49 Dec 22 13:20:37 2026 paper_latex_
04 Dec 22 13:20:37 2026 paper_latex_
80 Dec 22 13:26:47 2026 paper_latex_
PDF pages=16, Impact=8, AI_Disclosure=8, Checks=260, Errors=0
Output written on main.pdf (16 pages, 428704 bytes).
zip 98 None 0 stale ['paper/main.tex', 'paper/sections/01_intro.tex', 'paper/sections/04b_stress_tests.tex', 'paper/sections/06_limits.tex', 'paper/sections/B_overnight_appendix.tex']
other files ['experiments/exp101/results/meta_analysis_23sets_sensitivity.json', 'experiments/exp114/exp114b_frontier5_sensitivity/exp114b_results.json', 'experiments/exp115/lean/lakefile.toml', 'experiments/exp115/lean/lean-toolchain', 'experiments/exp115/lean/OrdinalShape115.lean', 'experiments/exp115/scripts/numerical_check_115.py', 'experiments/exp115/results/lean_check_115_report.json', 'experiments/exp115/results/numerical_check_115_report.json', 'experiments/exp115/results/exp115b_synthesis.json']
helpsteer2_frontier6 60 5 [7.252, 5.315, 0.995, 0.413, 0.072, 0.507, 0.349, -0.026, 2.316, 0.097]
frank_cnndm_frontier6 60 5 [4.492, 2.431, 4.127, 2.248, 0.217, 0.247, -0.07, 0.052, -0.217, -0.202]
dedup_19_frontier_arena_hs2 spearman 10.442613302915193 0.03802298544513464 0.003715995103152912
dedup_19_frontier_arena_hs2 pearson 6.3671138583152125 0.09613866409169913 0.003694386719912148
all_23 spearman 13.325440595976715 0.0105711805726892 0.0009704905079292105
all_23 pearson 9.067588363121667 0.03298579445312573 0.0038217706059219436
Exp~114 (\prereg; 2-step pre-forecast freeze prior to any forecast) evaluates 6 candidate frontier judges from 3 companies on $T{=}540$ untruncated prompt-disjoint Arena 140k analysis battles ($K{=}3$: left, tie/\texttt{ (family-clustered across 16 families: $+13.33/+9.07$~sp, $p_{\text{HKSJ}}{=}0.0106/0.0330$); deduplicated \texttt{dedup\_19} (replacing OW HS2/Arena with Frontier HS2/Arena) yields $+8.55/+5.03$~sp ($p_{\text{HKSJ}}{=}0.0241/0.0663$; excl.\ Humicroedit $p{=}0.0037/0.0037$). In Exp~115B (\cref{tab:exp115}), frontier simplices beat sharp mean-matched collapse by $+25.85$ (HS2) and $+24.93$~sp (Arena), while against the mean-only max-entropy baseline 4/4 Arena judges still gain ($+1.17$~sp) whereas
\caption{Exp~115B (\posthoc, $n{=}100$, $60\times 5$ shared cluster-disjoint splits): real-judge mean-matched dispersion gain over sharp adjacent collapse (\texttt{Full$-$Adj}, identical $\rho$ to $2.2\times 10^{-16}$) a
HelpSteer2 F6 (Exp~112b) & 5 & \textbf{+25.85} (6/6) & $-$2.93 (0/6) & +7.25 / +5.32 & +0.99 / +0.41 & +0.07 & +0.51 / +0.35 \\
FRANK F6 (Exp~113A)      & 2 & --- & --- & +4.49 / +2.43 & +4.13 / +2.25 & +0.22 & +0.25 / $-$0.07 \\
Arena 140k F4 (Exp~114)  & 3 & \textbf{+24.93} (4/4) & \textbf{+1.17} (4/4) & +0.14 / +0.04 & +0.15 / +0.05 & $-$0.01 & $-$0.09 / $-$0.13 \\
160:def cv5_oof_nrps(log_q: np.ndarray, y: np.ndarray, h_oh: np.ndarray, vals: np.ndarray, mode: str) -> float:
164:        vm = (np.arange(n) % 5) == f
400:    rng = np.random.default_rng(seed + (zlib.crc32(ds["name"].encode("utf-8")) % 10000))
403:    for n_bud in budgets:
434:                n_eff = min(n_bud, len(val_items))
435:                if n_eff < n_bud:
504:        out_by_n[str(n_bud)] = summ
526:    audit_b_sets = [hs2, frank, *e94]
bb86dc4 Exp 114 registration pointer (FREEZE_SHA=21a64203b375, 0 forecasts)

exec
/bin/zsh -lc 'export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0; a=(experiments/114_*); b=(experiments/115_*); c=(experiments/101_*); p=(paper_latex_and_notes/ICML2027_*); py=~/uv_envs/veribench/bin/python; export OPENBLAS_NUM_THREADS=1; $py -B -c '"'
import sys, numpy as np
sys.path.insert(0,sys.argv[1]+\"/scripts\")
import run_exp115_synthesis as s
for d in [s.load_helpsteer2_frontier6(),*s.load_exp94_sets()]:
 v=np.arange(d[\"K\"],dtype=float);x=np.einsum(\"jnk,k->jn\",d[\"Q\"],v);h=d[\"H\"]@v
 for m in [s.mean_matched_adjacent,s.mean_matched_maxent]:
  w=m(x,len(v))@v
  print(d[\"name\"],m.__name__,max(abs(s.pearson_1d(i,h)-s.pearson_1d(j,h)) for i,j in zip(x,w)),max(abs(s.spearman_1d(np.round(i,8),h)-s.spearman_1d(np.round(j,8),h)) for i,j in zip(x,w)))
' "'$b; ls -lT $a/exp114b*/; grep -n '"'115B\\|115A\\|115\\|114' "'$p/sections/01_intro.tex|cut -c1-340; rg -n '"'sample|judge|hold|rate' "'$p/sections/03_methods.tex |tail -5|cut -c1-430; sed -n '"'255,269p' "'$p/scripts/build_anonymous_supplement.py' in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals
 succeeded in 1435ms:
helpsteer2_frontier6 mean_matched_adjacent 0.0 0.0
helpsteer2_frontier6 mean_matched_maxent 2.220446049250313e-16 4.0979364362980775e-06
exp94_dynasent_r1 mean_matched_adjacent 0.0 0.0
exp94_dynasent_r1 mean_matched_maxent 1.1102230246251565e-16 0.0
exp94_dynasent_r2 mean_matched_adjacent 0.0 0.0
exp94_dynasent_r2 mean_matched_maxent 2.220446049250313e-16 0.0
exp94_humicroedit mean_matched_adjacent 0.0 0.0
exp94_humicroedit mean_matched_maxent 5.551115123125783e-17 0.0
exp94_sbic_offensive mean_matched_adjacent 0.0 0.0
exp94_sbic_offensive mean_matched_maxent 3.3306690738754696e-16 0.0
total 288
-rw-r--r--  1 brandomiranda  staff  126672 Dec 22 12:38:51 2026 anthropic__claude-opus-5-5_complete.jsonl
-rw-r--r--  1 brandomiranda  staff   19022 Dec 22 13:00:07 2026 exp114b_results.json
18:\item A formal separation of what correlation identifies about a probabilistic judge, with all numbered propositions and remarks in \cref{sec:theory} plus $K{\ge}3$ ordinal mean-equivalence blindness---identities, label-noise scaling, invariance and $[0,1]$/$K{=}3$ negative-skill witnesses at $\rho=1$, rational monotone recalibration, 
19:\item Nine preregistered tests with prespecified rules: five CONFIRMED (Exps~94, 99, 100, 112, 113A), three INCONCLUSIVE (Exps~92, 96, 98), and one REFUTED under the $+1$~sp margin in a well-calibrated rank-aligned frontier pool (Exp~114), plus 16/18/19/23-set meta-analyses (\cref{sec:results}).
49:114 & Arena 140k (540b), 4 frontier (2 cos.; 114b: 5/3 cos.) & \prereg & H4 REFUTED (+0.14/+0.12~sp, $p_{\text{Holm}}{=}1.0$; 4/4 $>$ base, 70.25\% dom.; 114b: +0.15/+0.04~sp) \\
50:115 & Lean $K{\ge}3$ ordinal + 7-set dispersion \& CV recal. & Lean + \posthoc & 6/6 Lean decls (0 \texttt{sorry}); frontier +24.9--25.9~sp vs sharp; 2p recal.\ resolves FRANK (+0.25/$-$0.07) \\
7:\item \textbf{B} (calibrated proper): lowest 3-fold cross-validated score after fitting a recalibrator on the sampled ratings;
10:Ties are broken at random. The recalibrator is a multinomial logistic map $z=W^\top[\log\max(q,10^{-3}),1]$ fitted by penalized log-likelihood on the sampled ratings, with a ridge penalty pulling $W$ toward the identity map (calibrator F3 of Exp~93: ridge $0.1$, L-BFGS). Each bootstrap replicate averages its 50 pool/test splits, so interval endpoints are percentiles of replicate means. A two-sided $p$-value with the floor c
12:\paragraph{Targets and regret.} On the test half, each selected judge is scored against the empirical rating distributions. The \emph{raw} target uses the judge as deployed, the \emph{cal} target uses it after recalibration on the sampled ratings, and the \emph{TVD} target uses total variation distance between $q$ and the empirical distribution, which neither selector optimizes. Regret is the selected judge's test risk minu
14:\paragraph{Hypotheses.} H1 (descriptive): judges with high correlation can have skill below 0. H2: calibration cost (raw minus recalibrated risk, as a share of base risk) is larger on the lowest-agreement third of items than on the highest third, where item agreement is the modal share $a_i=\max_k h_{ik}$ of the empirical rating distribution and terciles are formed within each set. H3: after recalibration, correlation-then-
18:\paragraph{Seen-data designs (Exp~92, 93).} Nine multi-rater sets in 6 families: ChaosNLI SNLI, MNLI-m and $\alpha$NLI \citep{nie2020chaosnli}, DICES-350 and DICES-990 \citep{aroyo2023dices}, the Measuring Hate Speech corpus (MHS) \citep{kennedy2020measuring}, Wikipedia Toxicity \citep{wulczyn2017exmachina}, POPQUORN offensiveness \citep{pei2023annotator} and MD-Agreement \citep{leonardelli2021agreeing}; five frontier judge
        staged.append(("experiments/exp110/scripts/numeric_check.py", nc_helper.read_bytes()))

    # 3. Also include Exp 112, Exp 113, and Exp 114 anonymized forecasts if present
    for exp_sub in (
        "experiments/112_preregistered_multi_frontier_helpsteer2_model_output_selection_start_21Dec2026/forecasts",
        "experiments/113_preregistered_multi_frontier_frank_cnndm_and_recal_downstream_start_22Dec2026/forecasts",
        "experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/forecasts",
    ):
        fc_dir = REPO_DIR / exp_sub
        if fc_dir.is_dir():
            for fc in sorted(fc_dir.glob("*.jsonl")):
                rel_repo = fc.relative_to(REPO_DIR).as_posix()
                staged.append((_anonymized_arcname(rel_repo), fc.read_bytes()))

    # 4. README

exec
/bin/zsh -lc 'export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0; a=(experiments/114_*); b=(experiments/115_*); c=(experiments/101_*); p=(paper_latex_and_notes/ICML2027_*); py=~/uv_envs/veribench/bin/python; export OPENBLAS_NUM_THREADS=1; date; ls -lT $p/main.{pdf,tex} $p/*.zip $b/results/exp115* $b/scripts/run_exp115*; sed -n '"'220,228p' "'$p/sections/B*|cut -c1-900; rg -n '"'recal|pair' "'$b/RESULTS.md|tail -5 |cut -c1-400; grep -nE '"'sharpness|23 sets|confirms' "'$p/main.tex|cut -c1850-3100; cat $a/scripts/run_exp114.py |sed -n '"'751,776p'; git --no-optional-locks diff --check 2>/dev/null; git --no-optional-locks log '@{u}..' 2>/dev/null| head -3" in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals
 succeeded in 2558ms:
Tue Dec 22 13:28:54 CST 2026
-rw-r--r--  1 brandomiranda  staff    64354 Dec 22 13:16:30 2026 experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/results/exp115b_synthesis.json
-rw-r--r--  1 brandomiranda  staff    25284 Dec 22 13:26:47 2026 experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/scripts/run_exp115_synthesis.py
-rw-r--r--  1 brandomiranda  staff  1063575 Dec 22 13:20:37 2026 paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/icml2027_anonymous_supplement.zip
-rw-r--r--  1 brandomiranda  staff   428704 Dec 22 13:20:37 2026 paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/main.pdf
-rw-r--r--  1 brandomiranda  staff     5880 Dec 22 13:26:47 2026 paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/main.tex
\label{app:exp114_115}
Exp~114 (\prereg; 2-step pre-forecast freeze prior to any forecast) evaluates 6 candidate frontier judges from 3 companies on $T{=}540$ untruncated prompt-disjoint Arena 140k analysis battles ($K{=}3$: left, tie/\texttt{both\_bad}, right; 0/540 truncated). Four frontier judges across 2 companies passed the frozen $\ge 95\%$ usability gate at 540/540 (100\%): \texttt{gemini-4-carbon-low} ($\nRPS{=}0.2116$, $+9.84$~sp, Sp $0.343$, Pe $0.349$), \texttt{gemini-4-neon-low} ($0.2136$, $+8.99$~sp), \texttt{gpt-6.3-astra} ($0.2152$, $+8.31$~sp), and \texttt{gpt-6.2-astra} ($0.2306$, $+1.76$~sp); \texttt{claude-opus-5-5} (359/540 = 66.5\%, context limit) and \texttt{claude-sonnet-5-5} (0/540, quota limit) were excluded prior to scoring. In contrast to Exp~99 (0/7 OW judges $>$ base rate), all 4/4 frontier judges beat the human base rate ($0.2347$) with near-exact marginal calibration and 70.25\% 

\begin{table}[ht]
\centering
\caption{Exp~114 (\prereg, Arena 140k $T{=}540$ battles, 4/4 usable frontier judges $>$ base rate, 70.25\% dom., $B{=}1{,}000\times 50$) and post hoc Exp~114b (3-company Frontier-5, 5/5 $>$ base, 55.70\% dom.). Positive favors $\nRPS$ selection; upper 95\% CI $<{+}1.0$~sp triggers \textbf{REFUTED} (practical equivalence, 0 reversal).}
\label{tab:exp114}
\scriptsize
\resizebox{\linewidth}{!}{%
4:- **Verification:** `6/6` declarations pass `lean_check_115.py` on Lean `4.36.0` + Mathlib `v4.36.0` with **`0 sorry`** and core axioms only (`propext`, `Classical.choice`, `Quot.sound`); `numerical_check_115.py` passes exact rational witnesses and `10,000` random cases (`max_decomp_err = 2.22e-16`, `min_mean_recal_excess = 0.062508 >= 1/16`).
7:  2. `mean_equiv_corr_and_scalar_recal_blind`: any two $(K+1)$-simplex forecasts with identical item-level expected grade $\mu_Q(i)$ tie identically on Pearson correlation, scalar MSE, and *every* mean-only simplex recalibrator $F(\mu_Q(i))$.
9:  4. `ordinal_k3_any_mean_recal_lower_bound`: on equal-mean consensus `[0,1,0]` vs polarized `[1/2,0,1/2]`, *every* mean-only recalibrator $F : \mathbb{R} \to \Delta^2$ suffers excess `nRPS >= 1/16 = 0.0625`.
40:  3. **Open-weight $K \ge 3$ pools:** `2p` temp+tilt boosts absolute held-out skill by `+4.86` to `+25.71` sp, yet `5-fold CV-nRPS` still beats correlation after `2p` recalibration on `SBIC` (`+15.49 / +9.67` sp) and `DynaSent R1/R2` (`+2.58/+1.78`, `+3.33/+3.52` sp).
 \textbf{+4.42/+2.77~sp}, 1p recal.\ \textbf{+3.78/+1.18}, $p_{\text{Holm}}=0.0040/0.0060$). Conversely, a fifth preregistered model-output study (third multi-frontier) on Arena 140k (Exp~114, 540 battles, 4/4 $>$ base, 70.25\% dominance) returns \textbf{REFUTED} under the $+1$~sp margin (+0.14/+0.12~sp, $p_{\text{Holm}}=1.0$, 0 reversal; 3-co.\ Exp~114b +0.15/+0.04), confirming falsifiability in well-calibrated rank-aligned pools. Meta-analytic gains persist across 18 (+13.13/+9.17~sp, $p=0.0071/0.0226$) and 23 sets (+11.06/+7.23~sp, $p=0.0034/0.0144$). Leak-free stress tests show gains transfer to downstream decisions (Exp~102, 0/40 reversals), hold at $k=1$ (Exp~104) and $n\in[25,400]$ (Exp~105), track pool non-dominance (Exp~106), grow under verbalization (Exp~107), and reflect $+24.9\text{--}25.9$~sp of frontier dispersion skill over sharp mean-matched collapse plus sharpness miscalibration resolved by 2-parameter recalibration (Exp~115); under shift (Exp~103), recalibration helps 18/18 (cutting \texttt{sbic:low$\to$high} from $-43.70$ to $-9.59$~sp).


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--labels-cache", default=str(LABELS_CACHE))
    ap.add_argument("--reps", type=int, default=REGISTERED_REPS)
    ap.add_argument("--splits", type=int, default=REGISTERED_SPLITS)
    ap.add_argument("--seed", type=int, default=REGISTERED_SEED)
    ap.add_argument("--exploratory-no-freeze", action="store_true")
    args = ap.parse_args()

    reg = None
    reg_commit = None
    fdir = FORECAST_DIR
    if not args.exploratory_no_freeze:
        reg = verify_freeze(EXP114_DIR)
        reg_commit = str(reg["registration_commit"])
        if (args.reps, args.splits, args.seed) != (REGISTERED_REPS, REGISTERED_SPLITS, REGISTERED_SEED):
            raise RuntimeError("Non-registered reps/splits/seed require --exploratory-no-freeze")
    else:
        fdir = EXP114_DIR / "forecasts_exploratory"

    tasks, judges, Q, y, h, meta = load_data(Path(args.labels_cache), reg_commit=reg_commit, forecast_dir=fdir)
    judge_rows, ref = compute_judge_table(judges, Q, y, h)
    dom = compute_joint_dominance(Q, y, h)


codex
I reproduced both Arena primary results across 1,000 bootstrap draws and 50 splits per draw. The FRANK rerun found article overlap in all 300 inner cross-validation splits, with no overlap in the outer test sets. The synthesis script also changed during review, so I’m checking the current results and submission files against the latest source.
exec
/bin/zsh -lc "export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0; a=(experiments/114_*); b=(experiments/115_*); c=(experiments/101_*); p=(paper_latex_and_notes/ICML2027_*); py=~/uv_envs/veribench/bin/python; export OPENBLAS_NUM_THREADS=1; sed -n '224,300p' "'$p/scripts/build_anonymous_supplement.py; grep -Ei '"'author|contact|email|@|anon' "'$p/main.tex |cut -c1-250; head -32 $p/scripts/verify_numbers.py; rg -n '"'115|max_abs_corr_diff|mean_full_minus|cv1p_sp_gain|cv2p_sp_gain' "'$p/scripts/verify_numbers.py |tail -14; rg -n '"'REFUTED|equivalence|margin' "'$p/sections/B*|tail -3|cut -c1-450; ls -lT $b/results/exp115*; sed -n '"'236,252p' "'$a/scripts/elicit*' in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals
 succeeded in 0ms:
    """Build the anonymized zip archive and verify zero identifying strings."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    staged: list[tuple[str, bytes]] = []

    # 1. Paper files
    for p in sorted(PAPER_DIR.rglob("*")):
        if not p.is_file():
            continue
        rel_paper = p.relative_to(PAPER_DIR)
        if any(part in PAPER_EXCLUDE_PARTS for part in rel_paper.parts):
            continue
        if p.suffix.lower() not in PAPER_ALLOWED_SUFFIXES:
            continue
        if p.name.startswith("main.") and p.suffix.lower() not in {".tex", ".pdf"}:
            continue
        rel_repo = p.relative_to(REPO_DIR).as_posix()
        arcname = _anonymized_arcname(rel_repo)
        staged.append((arcname, p.read_bytes()))

    # 2. Curated experiment files (fail hard if any curated path is missing)
    for rel_repo in CURATED_EXPT_FILES:
        src = REPO_DIR / rel_repo
        if not src.exists():
            raise FileNotFoundError(f"Missing curated supplement file: {src}")
        arcname = _anonymized_arcname(rel_repo)
        data = _sanitize_bytes(rel_repo, src.read_bytes())
        staged.append((arcname, data))

    # Bundle helper numeric_check.py alongside Exp 110 script if available locally
    nc_helper = Path.home() / ".gemini/config/skills/proof-lean-numeric/scripts/numeric_check.py"
    if nc_helper.exists():
        staged.append(("experiments/exp110/scripts/numeric_check.py", nc_helper.read_bytes()))

    # 3. Also include Exp 112, Exp 113, and Exp 114 anonymized forecasts if present
    for exp_sub in (
        "experiments/112_preregistered_multi_frontier_helpsteer2_model_output_selection_start_21Dec2026/forecasts",
        "experiments/113_preregistered_multi_frontier_frank_cnndm_and_recal_downstream_start_22Dec2026/forecasts",
        "experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/forecasts",
    ):
        fc_dir = REPO_DIR / exp_sub
        if fc_dir.is_dir():
            for fc in sorted(fc_dir.glob("*.jsonl")):
                rel_repo = fc.relative_to(REPO_DIR).as_posix()
                staged.append((_anonymized_arcname(rel_repo), fc.read_bytes()))

    # 4. README
    readme = ("README_ANONYMOUS_SUPPLEMENT.md", _readme_bytes([a for a, _ in staged]))
    staged.insert(0, readme)

    # Write deterministic zip (fixed timestamp for reproducible sha256)
    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for arcname, data in staged:
            zi = zipfile.ZipInfo(filename=arcname, date_time=(2026, 12, 21, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zf.writestr(zi, data)

    leaks = scan_archive(out_path)
    sha256 = hashlib.sha256(out_path.read_bytes()).hexdigest()
    return {
        "out_path": str(out_path),
        "n_files": len(staged),
        "size_bytes": out_path.stat().st_size,
        "sha256": sha256,
        "leaks": leaks,
    }


def scan_archive(zip_path: Path) -> list[dict]:
    """Scan every filename and every uncompressed byte stream in zip_path for forbidden tokens."""
    leaks: list[dict] = []
    with zipfile.ZipFile(zip_path, "r") as zf:
        for info in zf.infolist():
            name_low = info.filename.lower()
            for tok in FORBIDDEN_TOKENS:
                if tok in name_low:
                    leaks.append({"member": info.filename, "where": "filename", "token": tok})
            raw = zf.read(info.filename)
% Anonymized ICML 2027 submission mode by default.
\newcommand{\tabinput}[1]{\@@input #1 }
\begin{icmlauthorlist}
\icmlauthor{Anonymous Author(s)}{anon}
\end{icmlauthorlist}
\icmlaffiliation{anon}{Anonymous Institution}
\icmlcorrespondingauthor{Anonymous Author}{anon@example.org}
AI coding and writing assistants were used during preparation of this work for experiment script scaffolding, LaTeX formatting, and independent adversarial quality-assurance audits of code, tables, and proofs. All experimental protocols, statistical 
#!/usr/bin/env python3
"""Comprehensive verification of ICML 2027 paper numbers against Exps 99-108 JSON/CSV results,
plus ICML 2027 compliance checks (<= 8p main body, Impact Statement, AI Disclosure Statement, anonymization)."""
import csv, glob, json, subprocess, sys
from pathlib import Path

PAPER = Path(__file__).resolve().parents[1]
REPO = PAPER.parents[1]

tex_files = [
    PAPER / "main.tex",
    *sorted((PAPER / "sections").glob("*.tex")),
    *sorted((PAPER / "generated").glob("*.tex")),
]
TEX = "\n".join(p.read_text() for p in tex_files)

errors = []
checks = 0

def check_in(val: str, label: str):
    global checks
    checks += 1
    if val not in TEX:
        errors.append(f"MISSING {label}: {val!r}")

# Exp 99 (Arena 140k)
e99 = json.loads(Path(sorted(glob.glob(str(REPO / "experiments/99_*/primary_analysis/primary_results.json")))[0]).read_text())
for comp in ("spearman", "pearson"):
    d = e99["selector_summary"]["arena"]["diff"][f"rps|{comp}"]
    check_in(f"{d['mean']:.2f}", f"Exp99 primary RPS {comp}")
    check_in(f"{d['lo']:.2f}", f"Exp99 primary RPS {comp} lo")
    check_in(f"{d['hi']:.2f}", f"Exp99 primary RPS {comp} hi")
276:        if decl not in e115_lean.get("axioms", {}) or not set(e115_lean["axioms"][decl]).issubset(core_axioms):
277:            errors.append(f"Exp115A axiom check failed for {decl}")
278:    check_in("81.82", "Exp115A K=3 mean-exact witness neg skill")
279:    check_in("1/16", "Exp115A K=3 mean-recal lower bound")
281:# Exp 114 preregistered Arena 140k frontier study + Exp 114b + Exp 101f + Exp 115B
308:e115b_p = REPO / "experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/results/exp115b_synthesis.json"
309:if e115b_p.exists():
310:    e115b = json.loads(e115b_p.read_text())
311:    by_ds_a = {r["dataset"]: r for r in e115b["audit_a_dispersion"]}
312:    check_signed_in(by_ds_a["helpsteer2_frontier6"]["mean_full_minus_adj_sp"], "Exp115B HS2 full-adj")
313:    check_signed_in(by_ds_a["arena140k_frontier6"]["mean_full_minus_adj_sp"], "Exp115B Arena full-adj")
314:    by_ds_b = {r["dataset"]: r for r in e115b["audit_b_recal_phase"]}
315:    check_signed_in(by_ds_b["frank_cnndm_frontier6"]["by_n"]["100"]["cv1p_sp_gain"]["mean"], "Exp115B FRANK cv1p Sp")
316:    check_signed_in(by_ds_b["frank_cnndm_frontier6"]["by_n"]["100"]["cv2p_sp_gain"]["mean"], "Exp115B FRANK cv2p Sp")
221:Exp~114 (\prereg; 2-step pre-forecast freeze prior to any forecast) evaluates 6 candidate frontier judges from 3 companies on $T{=}540$ untruncated prompt-disjoint Arena 140k analysis battles ($K{=}3$: left, tie/\texttt{both\_bad}, right; 0/540 truncated). Four frontier judges across 2 companies passed the frozen $\ge 95\%$ usability gate at 540/540 (100\%): \texttt{gemini-4-carbon-low} ($\nRPS{=}0.2116$, $+9.84$~sp, Sp $0.343$, Pe $0.349$), 
225:\caption{Exp~114 (\prereg, Arena 140k $T{=}540$ battles, 4/4 usable frontier judges $>$ base rate, 70.25\% dom., $B{=}1{,}000\times 50$) and post hoc Exp~114b (3-company Frontier-5, 5/5 $>$ base, 55.70\% dom.). Positive favors $\nRPS$ selection; upper 95\% CI $<{+}1.0$~sp triggers \textbf{REFUTED} (practical equivalence, 0 reversal).}
-rw-r--r--  1 brandomiranda  staff  64354 Dec 22 13:16:30 2026 experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/results/exp115b_synthesis.json
        if len(got) >= len(best):
            best = got
    return best


def run_one_judge(
    judge_key: str,
    batches: list[tuple[int, list[dict]]],
    texts: dict[str, dict[str, str]],
    out_dir: Path,
    reg_commit: str,
) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / f"{judge_key}.jsonl"
    done: set[str] = set()
    if out_file.exists():
        for line in out_file.read_text(encoding="utf-8").splitlines():

 succeeded in 63321ms:
frank_cnndm_frontier6 crossings 300 300 22 36 29.253333333333334
actual v saved [('raw_sp_gain', 4.21, 4.492), ('raw_pe_gain', 2.575, 2.431), ('cv1p_sp_gain', 3.901, 4.127), ('cv1p_pe_gain', 2.242, 2.248), ('ins1p_minus_cv1p', -0.015, 0.217), ('cv2p_sp_gain', 0.159, 0.247), ('cv2p_pe_gain', -0.124, -0.07), ('ins2p_minus_cv2p', 0.011, 0.052), ('cv1p_vs_raw_nrps', -0.477, -0.217), ('cv2p_vs_cv1p', -0.242, -0.202)]
helpsteer2_frontier6 crossings 300 300 21 34 26.88
actual v saved [('raw_sp_gain', 6.689, 7.252), ('raw_pe_gain', 5.16, 5.315), ('cv1p_sp_gain', 0.921, 0.995), ('cv1p_pe_gain', 0.586, 0.413), ('ins1p_minus_cv1p', 0.028, 0.072), ('cv2p_sp_gain', 0.546, 0.507), ('cv2p_pe_gain', 0.355, 0.349), ('ins2p_minus_cv2p', -0.033, -0.026), ('cv1p_vs_raw_nrps', 3.122, 2.316), ('cv2p_vs_cv1p', -0.085, 0.097)]

exec
/bin/zsh -lc "export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0; a=(experiments/114_*); b=(experiments/115_*); c=(experiments/101_*); p=(paper_latex_and_notes/ICML2027_*); py=~/uv_envs/veribench/bin/python; export OPENBLAS_NUM_THREADS=1; sed -n '275,307p' "'$p/scripts/build_anonymous_supplement.py; grep -n '"'@' "'$p/main.tex; ls -lT $p/*.zip; rg '"'200 ×|60 ×|60 x|crc32' "'$b/PROTOCOL.md $b/RESULTS.md |cut -c1-170' in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals
 succeeded in 0ms:
        for arcname, data in staged:
            zi = zipfile.ZipInfo(filename=arcname, date_time=(2026, 12, 21, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zf.writestr(zi, data)

    leaks = scan_archive(out_path)
    sha256 = hashlib.sha256(out_path.read_bytes()).hexdigest()
    return {
        "out_path": str(out_path),
        "n_files": len(staged),
        "size_bytes": out_path.stat().st_size,
        "sha256": sha256,
        "leaks": leaks,
    }


def scan_archive(zip_path: Path) -> list[dict]:
    """Scan every filename and every uncompressed byte stream in zip_path for forbidden tokens."""
    leaks: list[dict] = []
    with zipfile.ZipFile(zip_path, "r") as zf:
        for info in zf.infolist():
            name_low = info.filename.lower()
            for tok in FORBIDDEN_TOKENS:
                if tok in name_low:
                    leaks.append({"member": info.filename, "where": "filename", "token": tok})
            raw = zf.read(info.filename)
            # Decode permissively for text/code/JSON/TeX/PDF metadata scan
            text_low = raw.decode("latin-1").lower()
            for tok in FORBIDDEN_TOKENS:
                if tok in text_low:
                    leaks.append({"member": info.filename, "where": "content", "token": tok})
    return leaks

34:\newcommand{\tabinput}[1]{\@@input #1 }
53:\icmlcorrespondingauthor{Anonymous Author}{anon@example.org}
-rw-r--r--  1 brandomiranda  staff  1063575 Dec 22 13:20:37 2026 paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/icml2027_anonymous_supplement.zip
experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/PROTOCOL.md:   - **Audit B (Leak-Free 5-Fold Nested CV Recalibration Phase Dia
experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/RESULTS.md:## 3. Part 115B Audit B: Leak-Free 5-Fold Nested CV Recalibration P

exec
/bin/zsh -lc "export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0; a=(experiments/114_*); b=(experiments/115_*); c=(experiments/101_*); p=(paper_latex_and_notes/ICML2027_*); py=~/uv_envs/veribench/bin/python; export OPENBLAS_NUM_THREADS=1; python3 -B -c '
import runpy, io, sys, zipfile, hashlib, types
from pathlib import Path
p=Path(sys.argv[1])
class F(io.BytesIO):
 parent=p
 def read_bytes(self):return self.getvalue()
 def stat(self):return types.SimpleNamespace(st_size=len(self.getvalue()))
buf=F()
out=runpy.run_path(str(p/\"scripts/build_anonymous_supplement.py\"))[\"build_archive\"](buf)
print(out)
z=zipfile.ZipFile(next(p.glob(\"*.zip\")));zz=zipfile.ZipFile(buf)
print(\"diffs\",sorted(set(z.namelist())"'^set(zz.namelist())),[s for s in z.namelist() if s in zz.namelist() and z.read(s)!=zz.read(s)])
'"' "'$p
date; ls -lT $p/main.{pdf,tex,log} $p/*.zip $b/scripts/run_exp115* $b/results/exp115* |cut -b 42-77; python3 $p/scripts/verify_numbers.py; grep -iE '"'overfull|undefined|output written' "'$p/main.log |tail -8; python3 -B -c '"'
from pathlib import Path
import json,sys,zipfile,runpy
a,b,c,p=map(Path,sys.argv[1:]);f=next(p.glob(\"*.zip\")); z=zipfile.ZipFile(f)
print(\"zip\",len(z.namelist()),z.testzip(),len(runpy.run_path(str(p/\"scripts/build_anonymous_supplement.py\"))[\"scan_archive\"](f)),\"stale\",[s for s in z.namelist() if s.startswith(\"paper/\") and (p/s[6:]).read_bytes()"'!=z.read(s)])
print("other files", [s for s in z.namelist() if any(i in s for i in ["115/","114b","23set","REGISTRATION"])])
d=json.loads(next(b.glob("results/exp115b*")).read_text())
for x in d["audit_b_recal_phase"][:2]:print(x["dataset"],x["reps"],x["splits"],[v["mean"] for v in x["by_n"]["100"].values() if isinstance(v,dict)])
d=json.loads(next(c.glob("results/*23sets*")).read_text())
for k,v in list(d.items())[1:]:
 for comp in ["spearman","pearson"]:
  f=v["family_clustered"][comp];print(k,comp, f["mu_re"],f["p_hksj"],v["subgroups"][comp][k+"_excl_humicroedit"]["p_hksj"])
'"' "'$a $b $c $p; sed -n '"'221p;244p;252,254p' "'$p/sections/B*|cut -c1-220,1550-2050; rg -n '"'vm =|crc32|def cv5|n_bud|audit_b_sets =' "'$b/scripts/run_exp115* |head -9; git log -1 --oneline 2>/dev/null' in /Users/brandomiranda/corr-vs-ce-llm-judges-need-proper-scores-evals
 succeeded in 1794ms:
{'out_path': '<__main__.F object at 0x102f22bb0>', 'n_files': 98, 'size_bytes': 1063860, 'sha256': '886b738c8b03e2cbd9893414f285d69c6046e432dab0889ce5d21499ca328b39', 'leaks': []}
diffs [] ['README_ANONYMOUS_SUPPLEMENT.md', 'paper/main.tex', 'paper/sections/01_intro.tex', 'paper/sections/04b_stress_tests.tex', 'paper/sections/06_limits.tex', 'paper/sections/B_overnight_appendix.tex']
Tue Dec 22 13:29:27 CST 2026
54 Dec 22 13:16:30 2026 experiments/
84 Dec 22 13:26:47 2026 experiments/
75 Dec 22 13:20:37 2026 paper_latex_
49 Dec 22 13:20:37 2026 paper_latex_
04 Dec 22 13:20:37 2026 paper_latex_
80 Dec 22 13:26:47 2026 paper_latex_
PDF pages=16, Impact=8, AI_Disclosure=8, Checks=260, Errors=0
Output written on main.pdf (16 pages, 428704 bytes).
zip 98 None 0 stale ['paper/main.tex', 'paper/sections/01_intro.tex', 'paper/sections/04b_stress_tests.tex', 'paper/sections/06_limits.tex', 'paper/sections/B_overnight_appendix.tex']
other files ['experiments/exp101/results/meta_analysis_23sets_sensitivity.json', 'experiments/exp114/exp114b_frontier5_sensitivity/exp114b_results.json', 'experiments/exp115/lean/lakefile.toml', 'experiments/exp115/lean/lean-toolchain', 'experiments/exp115/lean/OrdinalShape115.lean', 'experiments/exp115/scripts/numerical_check_115.py', 'experiments/exp115/results/lean_check_115_report.json', 'experiments/exp115/results/numerical_check_115_report.json', 'experiments/exp115/results/exp115b_synthesis.json']
helpsteer2_frontier6 60 5 [7.252, 5.315, 0.995, 0.413, 0.072, 0.507, 0.349, -0.026, 2.316, 0.097]
frank_cnndm_frontier6 60 5 [4.492, 2.431, 4.127, 2.248, 0.217, 0.247, -0.07, 0.052, -0.217, -0.202]
dedup_19_frontier_arena_hs2 spearman 10.442613302915193 0.03802298544513464 0.003715995103152912
dedup_19_frontier_arena_hs2 pearson 6.3671138583152125 0.09613866409169913 0.003694386719912148
all_23 spearman 13.325440595976715 0.0105711805726892 0.0009704905079292105
all_23 pearson 9.067588363121667 0.03298579445312573 0.0038217706059219436
Exp~114 (\prereg; 2-step pre-forecast freeze prior to any forecast) evaluates 6 candidate frontier judges from 3 companies on $T{=}540$ untruncated prompt-disjoint Arena 140k analysis battles ($K{=}3$: left, tie/\texttt{ (family-clustered across 16 families: $+13.33/+9.07$~sp, $p_{\text{HKSJ}}{=}0.0106/0.0330$); deduplicated \texttt{dedup\_19} (replacing OW HS2/Arena with Frontier HS2/Arena) yields $+8.55/+5.03$~sp ($p_{\text{HKSJ}}{=}0.0241/0.0663$; excl.\ Humicroedit $p{=}0.0037/0.0037$). In Exp~115B (\cref{tab:exp115}), frontier simplices beat sharp mean-matched collapse by $+25.85$ (HS2) and $+24.93$~sp (Arena), while against the mean-only max-entropy baseline 4/4 Arena judges still gain ($+1.17$~sp) whereas
\caption{Exp~115B (\posthoc, $n{=}100$, $60\times 5$ shared cluster-disjoint splits): real-judge mean-matched dispersion gain over sharp adjacent collapse (\texttt{Full$-$Adj}, identical $\rho$ to $2.2\times 10^{-16}$) a
HelpSteer2 F6 (Exp~112b) & 5 & \textbf{+25.85} (6/6) & $-$2.93 (0/6) & +7.25 / +5.32 & +0.99 / +0.41 & +0.07 & +0.51 / +0.35 \\
FRANK F6 (Exp~113A)      & 2 & --- & --- & +4.49 / +2.43 & +4.13 / +2.25 & +0.22 & +0.25 / $-$0.07 \\
Arena 140k F4 (Exp~114)  & 3 & \textbf{+24.93} (4/4) & \textbf{+1.17} (4/4) & +0.14 / +0.04 & +0.15 / +0.05 & $-$0.01 & $-$0.09 / $-$0.13 \\
160:def cv5_oof_nrps(log_q: np.ndarray, y: np.ndarray, h_oh: np.ndarray, vals: np.ndarray, mode: str) -> float:
164:        vm = (np.arange(n) % 5) == f
400:    rng = np.random.default_rng(seed + (zlib.crc32(ds["name"].encode("utf-8")) % 10000))
403:    for n_bud in budgets:
434:                n_eff = min(n_bud, len(val_items))
435:                if n_eff < n_bud:
504:        out_by_n[str(n_bud)] = summ
526:    audit_b_sets = [hs2, frank, *e94]
bb86dc4 Exp 114 registration pointer (FREEZE_SHA=21a64203b375, 0 forecasts)

codex
**Round 8 independent adversarial QA — 1 model, 1 stage**

1. **BLOCKER — Exp 115B inner-fold leakage.** `run_exp115_synthesis.py:164` assigns folds by row index modulo five. My rerun found shared articles or prompts across inner training and validation folds in **300/300 FRANK and 300/300 HelpSteer2 splits**. Outer test sets remained disjoint. Group the inner folds by article or prompt and rerun.

2. **BLOCKER — Exp 115B reproducibility.** The updated deterministic seed does not reproduce `exp115b_synthesis.json`. At validation budget 100, FRANK one-parameter recalibration reproduced **+3.90/+2.24** versus reported **+4.13/+2.25** skill points (Spearman/Pearson). The protocol specifies 200 × 10 splits, while saved results use 60 × 5. Reconcile and regenerate.

3. **BLOCKER — ICML submission synchronization.** `verify_numbers.py` passed **260/260**, the existing PDF has 16 pages, its body ends on page 8, and its log has zero overfull boxes. The ZIP contains **98 files and zero detected forbidden strings**. However, five archived TeX files differ from the current working tree, and the PDF predates those edits. Rebuild both artifacts after corrections.

4. **MINOR — Scientific wording.** All seven dispersion summaries reproduced exactly. HelpSteer2’s maximum-entropy comparison changes Spearman by \(4.10\times10^{-6}\). Qualify exact invariance accordingly. The FRANK results also support a reduced selection gap, without establishing that sharpness miscalibration caused it.

5. **PASS — Exps 114/114b.** All six frozen hashes match `21a6420`, `REGISTRATION.json`, and working-tree bytes. Pointer `bb86dc4` follows the freeze. All 359 original Opus rows survive byte-for-byte in the separate completion. Independent bootstrap replay reproduced **REFUTED** for both studies.

   | Study | Gain vs Spearman / Pearson | Joint dominance | Above base |
   |---|---:|---:|---:|
   | 114 | +0.14 / +0.12 sp | 70.25% | 4/4 |
   | 114b, post hoc | +0.15 / +0.04 sp | 55.70% | 5/5 |

   Gains measure held-out normalized ranked probability score (RPS) skill from proper-score selection. The registered +1-point margin is correctly applied.

6. **PASS — Exp 115A and 101f.** Independently compiled Lean 4.36.0, **6/6 declarations, zero `sorry`, core axioms only**. Two numerical runs reproduced the −81.82% witness, 1/16 lower bound and 10,000 randomized checks. Exp 101f reproduced exactly, including +11.06/+7.23 skill points across 23 entries and +8.55/+5.03 across 19 deduplicated datasets.

Review was read-only. Concurrent edits were preserved.

**TLDR-end:** [corr-vs-ce: Round 8 QA] **VERDICT: NO-GO** pending grouped cross-validation, reproducible regenerated results, and synchronized submission artifacts.
tokens used
127,441
**Round 8 independent adversarial QA — 1 model, 1 stage**

1. **BLOCKER — Exp 115B inner-fold leakage.** `run_exp115_synthesis.py:164` assigns folds by row index modulo five. My rerun found shared articles or prompts across inner training and validation folds in **300/300 FRANK and 300/300 HelpSteer2 splits**. Outer test sets remained disjoint. Group the inner folds by article or prompt and rerun.

2. **BLOCKER — Exp 115B reproducibility.** The updated deterministic seed does not reproduce `exp115b_synthesis.json`. At validation budget 100, FRANK one-parameter recalibration reproduced **+3.90/+2.24** versus reported **+4.13/+2.25** skill points (Spearman/Pearson). The protocol specifies 200 × 10 splits, while saved results use 60 × 5. Reconcile and regenerate.

3. **BLOCKER — ICML submission synchronization.** `verify_numbers.py` passed **260/260**, the existing PDF has 16 pages, its body ends on page 8, and its log has zero overfull boxes. The ZIP contains **98 files and zero detected forbidden strings**. However, five archived TeX files differ from the current working tree, and the PDF predates those edits. Rebuild both artifacts after corrections.

4. **MINOR — Scientific wording.** All seven dispersion summaries reproduced exactly. HelpSteer2’s maximum-entropy comparison changes Spearman by \(4.10\times10^{-6}\). Qualify exact invariance accordingly. The FRANK results also support a reduced selection gap, without establishing that sharpness miscalibration caused it.

5. **PASS — Exps 114/114b.** All six frozen hashes match `21a6420`, `REGISTRATION.json`, and working-tree bytes. Pointer `bb86dc4` follows the freeze. All 359 original Opus rows survive byte-for-byte in the separate completion. Independent bootstrap replay reproduced **REFUTED** for both studies.

   | Study | Gain vs Spearman / Pearson | Joint dominance | Above base |
   |---|---:|---:|---:|
   | 114 | +0.14 / +0.12 sp | 70.25% | 4/4 |
   | 114b, post hoc | +0.15 / +0.04 sp | 55.70% | 5/5 |

   Gains measure held-out normalized ranked probability score (RPS) skill from proper-score selection. The registered +1-point margin is correctly applied.

6. **PASS — Exp 115A and 101f.** Independently compiled Lean 4.36.0, **6/6 declarations, zero `sorry`, core axioms only**. Two numerical runs reproduced the −81.82% witness, 1/16 lower bound and 10,000 randomized checks. Exp 101f reproduced exactly, including +11.06/+7.23 skill points across 23 entries and +8.55/+5.03 across 19 deduplicated datasets.

Review was read-only. Concurrent edits were preserved.

**TLDR-end:** [corr-vs-ce: Round 8 QA] **VERDICT: NO-GO** pending grouped cross-validation, reproducible regenerated results, and synchronized submission artifacts.
