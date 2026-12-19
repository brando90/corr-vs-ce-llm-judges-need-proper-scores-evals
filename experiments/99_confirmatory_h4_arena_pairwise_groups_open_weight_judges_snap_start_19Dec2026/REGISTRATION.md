# Exp 99 registration (19 Dec 2026)

**Status: REGISTERED, frozen by the commit named in the `Freeze commit:` line at the end of this file (recorded in a follow-up commit; the launcher requires that origin/main's copy of this file names the commit it runs).** Before any model output: no forecast, no GPU run and no analysis of human votes for Exp 99 exists at the freeze commit. The first version of this registration (commit aaba759) was reviewed by a second, different model; the findings and the fixes are in `REVIEW_REGISTRATION.md`, and the design changed as a result (one pooled confirmatory set, one Holm family of two).
Prepared by ub9sc (ultimate brando9 scalable coworker; Claude Code, claude-sonnet-5-5) for Brando Miranda, on his 12-19-2026 13:23 words "sure do them, make progress, go!" (the go for the Exp 98 follow-ups) and "priority project(s) experiments are a priority especially if not accepted to a main conference or journal".

Machine-readable record: `REGISTRATION.json` (hashes of prompt template, pins, protocol, manifests, all registered scripts, launcher, tests, Exp 98 protocol, and the private inputs). `tests/test_exp99.py::test_registration_is_frozen` fails if any of them changes; every real forecast and analysis re-checks them in Python (`run_exp99_pilot.require_frozen_registration`) and the launcher (`pilot/launch99.sh`) re-checks them on the GPU host before loading a model. Regenerate only before the freeze commit, with `scripts/write_registration_json.py`. This file is not hashed (it records its own freeze commit).

## What is frozen
1. **Question, data, filters, sampling, thirds, split, label encoding, analysis:** `PROTOCOL.md` (sha256 in the JSON). Release `lmarena-ai/arena-human-preference-140k` at revision `6322995ab34d7c2693e3f47dd13fa5caa0789a74`; 6,000 deduplicated groups in three random thirds of 2,000, pilot 400 + analysis 1,600 per third; `both_bad` and `tie` both label 1.
2. **Prompt:** `MTB_INSTR` from Exp 98 byte for byte, version `exp99-prompts-v1-frozen-2026-12-19`, template hash over the rendered message in the JSON.
3. **Pins:** the seven Exp 98 judges at the Exp 98 revisions; `pilot/model_pins.json` is byte-identical to Exp 98's file.
4. **Seeds and settings:** pilot gate 20261398 (2,000 draws, 90%, pooled pilot); primary 20261399 (descriptive thirds 20261400); n = 100; 1,000 replicates x 50 splits; floor 1e-6; margin +1; **one pooled confirmatory set, one Holm family of two**; elicitation gate (median candidate mass at least 0.5); 16,384-token cap; OOM batch halving.
5. **Decision rule:** `PROTOCOL.md` section 6.4 (REFUTED first, then CONFIRMED, else INCONCLUSIVE). INCONCLUSIVE stays INCONCLUSIVE.
6. **Compute:** included SNAP GPUs only, empty devices only, 6 GPU-hours measured in total with a START/END ledger and a hard timeout, no overage, no paid API, transformer judges only, throughput stop rule before the primary.
7. **Inputs checked:** manifest, full-manifest, items and human-count hashes in the JSON; tokenizer preflight passes for all seven judges (`pilot/token_stats.json`).
8. **Go:** a real run needs the go note quoting Brando's go and naming the 40-character freeze commit. Brando's go of 12-19-2026 13:23 is an explicit end-to-end instruction for these experiments ("sure do them, make progress, go!"); the review asked for a separate post-freeze go, and this registration declines that (see `REVIEW_REGISTRATION.md`, F7) but binds every run to the freeze hash.

## Facts verified by lookup (12-19-2026, scripts in `manifest/`)
- The gated 2A release could not be fetched with the machine's tokens (GatedRepoError); no terms accepted; ungated 140k release used (2B, per the draft's fallback).
- One vote per battle; winner strings `model_a`, `model_b`, `tie`, `both_bad`; fields and language/token filters as in `PROTOCOL.md` section 2; row counts in `manifest/manifest_summary.json` (135,634 rows, 43,949 after filters, 41,041 distinct prompts).
- Licence: prompts CC-BY-4.0, outputs per provider terms (card saved in `manifest/`). Research use and storing derived forecasts (probabilities only, no replies) is not restricted by the card; provider terms were not reviewed model by model. This is the one lookup left open.
- `MTB_INSTR` names no MT-Bench turn, category or reference answer: reused unchanged.
- Longest prompt 8,884 tokens (Phi-3.5); no judge exceeds the cap.
- Every judge's Hub creation date is before the dataset's (2025-08-01).

## QA of this registration
A second, different strong model (Claude Opus 5.5, Claude Code harness) reviewed the pre-QA registration (aaba759) before the freeze; findings, fixes and declined items are in `REVIEW_REGISTRATION.md`.

Freeze commit: `<filled in by the commit that records it>`
