# Experiment 98 pilot recovery
Created: 12-16-2026 19:20 PST
Last updated: 12-16-2026 19:20 PST

## Goal
Resume only the registered pilot at 82de36696d3ee2a998145ce018542406b6f2a11e. Test whether a proper score helps select a judge at evaluation time.

## What ran
The previous operator suspended retries. Codex owns one process on skampere2, tmux exp98-recover-1216. Use one empty H200 (device 2 at inspection), BF16, sequential loading, up to about 70 GB, bursts between downloads, estimated 0.6 warm GPU-hours. No API or plan calls. Keep the original 48 GPU-hour experiment cap and three-hour pilot limit. Allow 9,900 more seconds, charging 900 for earlier launches including failed setup, excluding queue time. Timeout records a stop and preserves partial outputs. No automatic retry.

## Results
Zero forecasts of 6,160 before recovery. The seven judges must each return 880 unique pilot IDs before CPU scoring. Leave the primary split closed.

## Stuck / blocked
The system graph library conflicted with the bundled cuDNN engine. A Python startup hook then contaminated the frozen-pin check. Use the installed wheel for both libraries, clear that hook and verify the loaded paths.

## Next steps
1. Check ownership with `tmux has-session -t exp98-recover-1216` and inspect the exit file before any restart.
2. For this initial recovery only, from the existing pilot workspace run `WORK=$PWD CUDA_VISIBLE_DEVICES=2 REMAINING_SECONDS=9900 bash recover_pilot.sh`. Deduct elapsed time on any subsequent restart. Keep the private go note outside Git.
3. Check live files under `out/` against the frozen inputs and pins. Keep model inputs and individual ratings private.

## Brando to-do
None.

## Log
12-16-2026 19:20 PST -- Verified the two failed attempts, exits 62 and 21, with no remaining writer.
