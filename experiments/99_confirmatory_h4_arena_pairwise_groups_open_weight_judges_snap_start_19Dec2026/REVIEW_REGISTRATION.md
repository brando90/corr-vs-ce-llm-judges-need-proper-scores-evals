# Exp 99 pre-registration review (12-19-2026): findings and what was done

**Reviewer:** Claude Opus 5.5 (`claude-opus-5-5`), a different model from the one that wrote the registration (Claude Sonnet 5.5), run read-only in the Claude Code harness (Stanford account, 250-turn cap). **Reviewed commit:** aaba759 (pre-QA candidate). Raw review: [`REVIEW_RAW_aaba759.md`](REVIEW_RAW_aaba759.md), unedited. The reviewer ran the 11 tests (pass) and decoded the committed manifest; it did not run the HF backend, the launcher or the manifest builder (no GPU or snapshot there). Its recommendation: **freeze after fixes**; required F1 to F10, minors in the same commit. Brando was not asked to approve the review.

| id | finding (short) | status |
|---|---|---|
| F1 | stage-1 plan sized for ~50% power and mapped 1 battle to 1 MT-Bench question | fixed: power stated as **unknown, plausibly low**; stage 1b table (`stage1_sample_size_plan/power_pooled_1b.*`); PROTOCOL 7.1 |
| F2 | three random thirds + six-test conjunction only cost power | fixed: **one pooled set, Holm family of two**; thirds descriptive; verdict code, tests, pilot gate pooled |
| F3 | analysis-time settings (judges, n, reps, splits, exclude-ids) not locked; hashes not checked | fixed: real modes refuse unregistered settings; inputs, counts, manifest, commit checked; `--exclude-ids` removed, coded `--secondary-no-both-bad` writes apart |
| F4 | pilot pass not bound to the pool and inputs | fixed: `load_pilot_status` checks status, mode, 7 judges in order, registered pilot input and count hashes, template and code hashes; launcher calls it |
| F5 | freeze did not cover launcher, tests, summary, token stats, Exp 98 protocol; REG_COMMIT not tied to freeze | fixed except REGISTRATION.md itself (it records its own freeze hash); launcher requires REG_COMMIT to be an ancestor of origin/main **and** named in origin/main's REGISTRATION.md; full-manifest and counts hashes checked in code |
| F6 | "inherited from Exp 98" imported unimplemented clauses | fixed: PROTOCOL self-contained; section 8 lists each clause as applies or not; Exp 98 protocol hash recorded |
| F7 | go gate does not prove a post-freeze go | **partly declined**: Brando's 12-19 13:23 words are an explicit end-to-end instruction ("sure do them, make progress, go!"), so no second go is requested; every real run now needs a note naming the 40-character freeze hash (checked in Python and in the launcher) |
| F8 | ledger could lose time if the launcher dies | fixed: START and END rows; unfinished run charged to its last write plus 60 s |
| F9 | position bias can masquerade as proper-score benefit | fixed: registered per-judge forecast-by-label reports, pick shares and a fixed base-rate qualifier |
| F10 | secondaries had no code | fixed: pick shares in `rep_task`, CE and TVD Holm families of two in `decide`, tests |
| F11 | committed manifest leaked every vote via a one-hot hash | fixed: hash dropped, manifest rebuilt on the compute host (full manifest hash unchanged 557f4a21...), README reworded; aggregate label counts remain and are disclosed |
| F12 | overage possible from model-load time | fixed differently: hard `timeout` at the full remaining cap plus a 600 s load reserve in the soft clock budget (an absolute epoch deadline was not added) |
| F13 | libraries not pinned | fixed: one hash of installed versions recorded at the pilot, asserted at the primary |
| F14 | scripts run real judges outside the launcher | fixed: Python registration check in every real forecast, preflight and analysis |
| F15 | no OOM rule | fixed: batch halving, logged, tested path in the code |
| F16 | WAIT_START set once | fixed |
| F17 | stale docstrings; template hash covered too little | fixed: rendered-template hash; docstrings |
| F18 | limits missing | added (PROTOCOL 7): self-identifying replies, near-duplicates, voter clustering, exposure not ruled out, pointwise margin intervals, licence |
| F19 | no throughput stop rule | added (PROTOCOL 5, launcher) |

**Declined optional suggestions:** score both left/right orientations (about 2x compute); strip punctuation in dedup; report prompt overlap with older Arena releases; a regex count of self-identifying replies. Reason: optional, cost or scope, and none changes the registered question. They are named as limits instead.
**Not independently re-reviewed:** the fixes themselves were tested (`tests/test_exp99.py`, CPU, synthetic stub) but not sent to a second review.
