# Experiment 98 pilot recovery
Created: 12-16-2026 19:20 PST
Last updated: 12-16-2026 19:31 PST

## Goal
Resume only the registered pilot at 82de36696d3ee2a998145ce018542406b6f2a11e. Test whether a proper score helps select a judge at evaluation time.

## What ran
The previous operator suspended retries. Codex owns one process on skampere2, tmux exp98-recover-1216. Use one empty H200 (device 2 at inspection), BF16, sequential loading, up to about 70 GB, bursts between downloads, estimated 0.6 warm GPU-hours. No API or plan calls. Keep the original 48 GPU-hour experiment cap and three-hour pilot limit. Allow 9,900 more seconds, charging 900 for earlier launches including failed setup, excluding queue time. Timeout records a stop and preserves partial outputs. No automatic retry.

## Results
At 19:31 PST, Qwen2.5-1.5B, Phi-3.5-mini and Qwen2.5-7B each had 880 valid forecasts. See [snapshot](pilot/forecast_progress_12-16-2026.json). The seven judges must each return 880 unique pilot IDs before CPU scoring. Leave the primary split closed.

## Stuck / blocked
Resolved. The system graph library conflicted with the bundled cuDNN engine. A Python startup hook then contaminated the frozen-pin check. Use the installed wheel for both libraries, clear that hook and verify the loaded paths.

## Next steps
1. Check ownership with `tmux has-session -t exp98-recover-1216` and inspect the exit file before any restart.
2. The live job uses recovery-1216b/owner.sh with a remaining limit of 9,870 seconds after charging another 30 seconds for an environment failure. Inspect recovery-1216b/log and recovery-1216b/exit. Do not start another writer.
3. Run `python3 -I pilot/audit_forecasts.py --inputs "$WORK/items_inputs_pilot.jsonl.gz" --out "$WORK/out" --pins pilot/model_pins.json` with the pilot workspace as WORK. Exit 0 permits partial outputs. Require seven completed judges and 6,160 rows before scoring.

## Brando to-do
None.

## Log
12-16-2026 19:20 PST -- Verified the two failed attempts, exits 62 and 21, with no remaining writer.
12-16-2026 19:21 PST -- Matching cuDNN libraries loaded. Missing typing_extensions stopped setup before inference. Restored the shared Python dependency directory without the startup hook.
12-16-2026 19:23 PST -- Resumed at registration 82de366, tmux owner PID 1012438. All 95 tests, dry run and seven tokenizers passed.
12-16-2026 19:31 PST -- Three completed judge receipts matched the pins and registered prompt. No pilot score yet.
