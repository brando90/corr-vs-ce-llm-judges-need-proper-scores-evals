# CKPT: Experiment 81 byte-identity runs (12-01-2026)

**As of:** 12-01-2026 14:15 PST. Owner: Claude Opus 5.5 (`claude-opus-5-5`), Claude Code CLI, personal lane, `skampere2`.

## State (edit in place)
- Production run (`--workers 100`, experiment folder): DONE 14:07:57 PST, exit 0. Results, tables, figures, README, HOW_TO_READ, tests (16 pass) written.
- Identity run `--workers 8` -> `_build/run_w8`, log `logs/run_identity_workers8.log`: RUNNING (started 13:47:27 PST; about 3.5 h).
- Identity run `--workers 1` -> `_build/run_w1`, log `logs/run_identity_workers1.log`: RUNNING (started 13:47:27 PST; about 24 to 33 h).
- Launcher: `_build/launch.sh W OUT LOG` (unsets provider keys, `CUDA_VISIBLE_DEVICES=""`).
- Next: when both logs end with `exit 0`, run `python experiments/81_*/scripts/compare_runs.py` (writes `results/determinism_check.md`),
  then record the outcome in `results.md` (Reproduce section), `README.md` and `DONE.md`.
- If a run dies: relaunch the same command with `nohup _build/launch.sh 1 _build/run_w1 logs/run_identity_workers1.log &`.
- Not done by design (user instruction): git commit/push, emails, Google Docs.

## Log
- 12-01-2026 14:15 PST: checkpoint created; production verdict "failure" (H81-2, H81-3 fail; H81-1 fails; H81-4 holds).
