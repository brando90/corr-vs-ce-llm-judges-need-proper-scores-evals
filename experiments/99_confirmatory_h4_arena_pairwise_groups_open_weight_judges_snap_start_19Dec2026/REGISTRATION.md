# Exp 99 registration (19 Dec 2026)

**Status: PRE-QA REGISTRATION CANDIDATE.** Becomes the registration when the QA fixes are in and the freeze commit is on main (its hash is recorded below). Before any model output: no forecast, no GPU run and no analysis of human votes for Exp 99 exists.
Prepared by ub9sc (ultimate brando9 scalable coworker; Claude Code, claude-sonnet-5-5) for Brando Miranda, on his 12-19-2026 13:23 words "sure do them, make progress, go!" (the go for the Exp 98 follow-ups) and "priority project(s) experiments are a priority especially if not accepted to a main conference or journal".

Machine-readable record: `REGISTRATION.json` (hashes of prompt, pins, protocol, manifests, code and the private inputs). `tests/test_exp99.py::test_registration_is_frozen` fails if any of them changes, and the launcher (`pilot/launch99.sh`) re-checks them on the GPU host before loading a model. Regenerate only before the freeze commit, with `scripts/write_registration_json.py`.

## What is frozen
1. **Question, data, filters, sampling, strata, split, label encoding:** `PROTOCOL.md` (sha256 in the JSON). Release `lmarena-ai/arena-human-preference-140k` at revision `6322995ab34d7c2693e3f47dd13fa5caa0789a74`; 6,000 deduplicated groups, 3 strata x 2,000, pilot 400 + analysis 1,600 per stratum; `both_bad` and `tie` both label 1.
2. **Prompt:** `MTB_INSTR` from Exp 98 byte for byte, version `exp99-prompts-v1-frozen-2026-12-19`, template hash in the JSON.
3. **Pins:** the seven Exp 98 judges at the Exp 98 revisions; `pilot/model_pins.json` is byte-identical to Exp 98's file.
4. **Seeds and settings:** pilot gate 20261398 (2,000 draws, 90%); primary 20261399; n = 100; 1,000 replicates x 50 splits; floor 1e-6; margin +1; one Holm family of six; elicitation gate (median candidate mass at least 0.5); 16,384-token cap.
5. **Decision rule:** Exp 98's, verbatim (`PROTOCOL.md` section 4). INCONCLUSIVE stays INCONCLUSIVE.
6. **Compute:** included SNAP GPUs only, empty devices only, 6 GPU-hours measured in total, no overage, no paid API, transformer judges only.
7. **Inputs checked:** manifest and items hashes in the JSON; tokenizer preflight passes for all seven judges (`pilot/token_stats.json`).

## Facts verified by lookup (12-19-2026, scripts in `manifest/`)
- The gated 2A release could not be fetched with the machine's tokens (GatedRepoError); no terms accepted; ungated 140k release used (2B, per the draft's fallback).
- One vote per battle; winner strings `model_a`, `model_b`, `tie`, `both_bad`; fields and language/token filters as in `PROTOCOL.md` section 2; row counts in `manifest/manifest_summary.json` (135,634 rows, 43,949 after filters, 41,041 distinct prompts).
- Licence: prompts CC-BY-4.0, outputs per provider terms (card saved in `manifest/`). Research use and storing derived forecasts (probabilities only, no replies) is not restricted by the card; provider terms were not reviewed model by model. This is the one lookup left open.
- `MTB_INSTR` names no MT-Bench turn, category or reference answer: reused unchanged.
- Longest prompt 8,884 tokens (Phi-3.5); no judge exceeds the cap.
- Every judge's Hub creation date is before the dataset's (2025-08-01).

## QA of this registration
A second, different strong model reviews this file set before the freeze; its findings and the fixes are in `REVIEW_REGISTRATION.md`. Freeze commit: `<filled in the commit that records it>`.
