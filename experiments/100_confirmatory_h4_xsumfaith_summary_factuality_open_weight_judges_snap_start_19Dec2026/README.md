# Exp 100: confirmatory H4 on XSumFaith summary factuality (draft 19 Dec 2026, registration package written 21 Dec 2026)

Second summary-consistency set after Exp 99 (Exp 98 INCONCLUSIVE, Exp 99 CONFIRMED with a qualifier; none of them pooled). Does picking an as-is LLM judge by RPS (a proper score) beat picking by Spearman or Pearson on 1,858 hallucination-flagged XSum summaries (K = 2: not factual / factual; group = source article; one confirmatory set)? Power is unknown, roughly 0 to 1, depending mostly on how much the judges differ in calibration; INCONCLUSIVE is a possible outcome. Read `PROTOCOL.md` first, then `REGISTRATION.md` (status: not frozen while its last line reads `Freeze commit: PENDING`).

| Path | What |
|---|---|
| `PROTOCOL.md`, `REGISTRATION.md` | design, what is frozen, open facts (`REGISTRATION.json` is written after the review) |
| `DRAFT_STATUS.md` | what is done and what is still to do |
| `stage1_sample_size_plan/` | CPU power planning for the fixed 396 analysis articles |
| `manifest/` | committed manifest (ids, article ids, split and text hashes only: no text, no vote, no system name) and its summary with aggregate counts |
| `pilot/` | pins, tokenizer preflight (`token_stats.json`), launcher (cap ledger, throughput rule) |
| `scripts/` | library, runners, manifest builder, preflight, registration writer |
| `tests/` | CPU tests (`python3 -m pytest -q tests` from this folder) |

Article text, summaries, votes and system names stay off Git (full manifest and items live on the compute host under a private folder). Real model runs start only with `pilot/GO_100_RUN.txt` quoting Brando's go and naming the freeze commit; the file is untracked.
