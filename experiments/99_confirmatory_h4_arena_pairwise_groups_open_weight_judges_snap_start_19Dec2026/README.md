# Exp 99: confirmatory H4 on Arena pairwise human preferences (19 Dec 2026)

Follow-up to Exp 98 (INCONCLUSIVE, not pooled). Does picking an as-is LLM judge by RPS (a proper score) beat picking by Spearman or Pearson correlation on 6,000 Arena battles (one pooled confirmatory set; three random thirds are descriptive)? Read `PROTOCOL.md` first, then `REGISTRATION.md`.

| Path | What |
|---|---|
| `PROTOCOL.md`, `REGISTRATION.md`, `REGISTRATION.json` | design, what is frozen, hashes |
| `stage1_sample_size_plan/` | CPU plan that set the group count, plus the stage 1b power table for the pooled design |
| `manifest/` | lookups, release card, committed manifest (ids and text hashes only: no text, no per-battle vote, no vote hash; aggregate label counts are in `manifest_summary.json`) |
| `pilot/` | pins, token stats, launcher, pilot results |
| `scripts/` | library, runners, manifest builder |
| `tests/` | CPU tests (`python3 -m pytest -q tests` from this folder) |
| `results.md` | what each stage found |

`REVIEW_REGISTRATION.md` records the independent pre-registration review and the fixes. Text and human votes stay off Git (full manifest and items live on the compute host under a private folder). Real model runs start only with `pilot/GO_99_RUN.txt` quoting Brando's go; the file is untracked.
