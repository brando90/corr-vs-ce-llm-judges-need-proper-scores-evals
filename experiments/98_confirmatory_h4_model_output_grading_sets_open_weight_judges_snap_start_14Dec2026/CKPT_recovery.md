# Experiment 98 pilot recovery
Created: 12-16-2026 19:20 PST
Last updated: 12-16-2026 20:35 PST

## Goal
Resume only the registered pilot at 82de36696d3ee2a998145ce018542406b6f2a11e. Test whether a proper score helps select a judge at evaluation time.

## What ran
The previous operator suspended retries. Codex ran one process on skampere2, tmux exp98-recover-1216. Use one empty H200 (device 2 at inspection), BF16, sequential loading, up to about 70 GB, bursts between downloads, estimated 0.6 warm GPU-hours. No API or plan calls. Keep the original 48 GPU-hour experiment cap and three-hour pilot limit. Allow 9,900 more seconds, charging 900 for earlier launches including failed setup, excluding queue time. Timeout records a stop and preserves partial outputs. No automatic retry.

## Results
The owner exited 0 at 19:44:28 PST after 1,286 seconds. All seven judges completed 880 unique frozen IDs each. All 21 median candidate-token masses passed the 0.5 threshold. The [snapshot](pilot/forecast_progress_12-16-2026.json) includes hashes of the uncompressed forecasts and completion receipts. GPU memory returned to zero. The [CPU report](pilot/results/PILOT_TABLE.md) passed the pilot gate on all three datasets. No retries are needed.

## Stuck / blocked
Resolved. The system graph library conflicted with the bundled cuDNN engine. A Python startup hook then contaminated the frozen-pin check. Use the installed wheel for both libraries, clear that hook and verify the loaded paths.

## Reproduction notes
1. Keep the GPU run closed. On skampere2, the pilot directory contains `recovery-1216b/log`, `recovery-1216b/exit`, `results/20261216-192304_pilot/results.md` and `out/`.
2. Recheck the original outputs with `python3 -I pilot/audit_forecasts.py --inputs "$WORK/items_inputs_pilot.jsonl.gz" --out "$WORK/out" --pins pilot/model_pins.json` from this experiment directory. Set WORK to the pilot directory. Require 7 registered completions and 6,160 rows. Exit 0 alone permits partial output.
3. The [forecast files](pilot/forecasts_12-16-2026/) contain only predictions, numeric diagnostics and public manifest identifiers. Decompress each file to its original .jsonl name and match its SHA-256 to the snapshot. Use the original private counts and inputs with `scripts/run_exp98_pilot.py analyze` on CPU. Keep the primary split closed.

## Brando to-do
None.

## Log
12-16-2026 19:20 PST -- Verified the two failed attempts, exits 62 and 21, with no remaining writer.
12-16-2026 19:21 PST -- Matching cuDNN libraries loaded. Missing typing_extensions stopped setup before inference. Restored the shared Python dependency directory without the startup hook.
12-16-2026 19:23 PST -- Resumed at registration 82de366, tmux owner PID 1012438. All 95 tests, dry run and seven tokenizers passed.
12-16-2026 19:31 PST -- Three completed judge receipts matched the pins and registered prompt. No pilot score yet.
12-16-2026 19:44 PST -- All forecasts and seven registered receipts checked. CPU analysis is pending.
12-16-2026 20:35 PST -- Verified the CPU results from cc98e49 against the frozen code and input hashes, all seven forecast files and the recorded 2,000 draws per set. The primary run still needs separate approval.
