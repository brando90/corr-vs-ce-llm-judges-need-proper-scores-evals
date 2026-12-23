# Round 14 supplement anonymization correction — 12-23-2026

## Superseded result

Round 13 reported `supplement: leaks=0` for the Desktop archive with SHA-256
`9bf10676e637a6b81d695664e2519ba772e30369f460c664e6d59d990f91ba4d`.
That result was a false negative. Direct member inspection found the Exp 114 registration commit
`21a64203b37504e5fe147632091d5545fe599fe8`, the Exp 117 registration commit
`eafd57451008d550499620639ecc3df426dddde7`, and repeated registration fields in optional forecast JSONL.
The earlier broad scan's 6,488 findings were occurrences, not distinct leaks.

This notice supersedes the zero-leak interpretation; frozen Round 13 QA files are not rewritten.

## Correction

`build_anonymous_supplement.py` now enumerates all reachable project commits, sanitizes full and
abbreviated commit IDs (prefix lengths 7–40) in every staged UTF-8 member, rejects binary/PDF matches,
scans raw bytes and decoded PDF Flate streams, and deletes the candidate archive and raises on any finding.
The numerical helper is required from tracked `src/numeric_check.py`, not an optional home-directory file.

## Verification evidence

- New archive SHA-256: `e368168408646b26102c6ebd392dd65bb206b82033f47ffe0b9621cd48b82cc1`.
- 146 members; 6,471 registration-hash occurrences replaced; builder findings: 0.
- Independent scanner: 642 project commits, prefix lengths 7–40, 79 decoded PDF streams, 0 findings.
- Independent `pdfinfo` and `pdftotext` scan: 0 findings.
- Two builds byte-identical; extracted Exp 110 helper self-test and numerical check passed twice identically.
- `pytest tests/test_anonymous_supplement.py`: 6 passed.

Receipts are in `../build_receipts/round14_*`. The Desktop bundle remains on **DO NOT SUBMIT** hold:
this closes the confirmed anonymization blocker but does not clear the separate Experiment 122–123
claim/provenance corrections or the requested final light QA.
