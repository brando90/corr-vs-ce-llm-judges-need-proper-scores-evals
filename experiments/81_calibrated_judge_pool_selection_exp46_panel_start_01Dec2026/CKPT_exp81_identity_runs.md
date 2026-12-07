# CKPT: Experiment 81 byte-identity runs (12-01-2026)

**As of:** 12-07-2026. Owner: Claude Opus 5.5 (`claude-opus-5-5`), Claude Code CLI, personal lane, `skampere2`.

## State (edit in place)
- Production run (`--workers 100`, experiment folder): DONE 14:07:57 PST, exit 0. Results, tables, figures, README, HOW_TO_READ, tests (16 pass) written.
- Identity run `--workers 8` -> `_build/run_w8`, log `logs/run_identity_workers8.log`: DONE, exit 0 (started 13:47:27 PST, finished 12-01-2026 16:18 PST).
- Identity run `--workers 1` -> `_build/run_w1`, log `logs/run_identity_workers1.log`: DONE, exit 0 (started 13:47:27 PST, finished 12-02-2026 08:05 PST).
- Launcher: `_build/launch.sh W OUT LOG` (unsets provider keys, `CUDA_VISIBLE_DEVICES=""`).
- Done: `scripts/compare_runs.py` wrote `results/determinism_check.md` (PASS, 13 of 13); outcome recorded in `results.md` (Deviation 2) and `README.md`.
- Not done by design (user instruction): git commit/push, emails, Google Docs (lifted for the 12-07-2026 documentation commit).

## Log
- 12-01-2026 14:15 PST: checkpoint created; production verdict "failure" (H81-2, H81-3 fail; H81-1 fails; H81-4 holds).

- 12-07-2026: both identity runs finished with exit 0 (`--workers 8` 12-01 16:18 PST, `--workers 1` 12-02 08:05 PST). `scripts/compare_runs.py` PASS: 13 of 13 files byte-identical across 100, 8 and 1 workers (`results/determinism_check.md`). Closed.
