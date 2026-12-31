# Wave 4 checkpoint
Created 12-30-2026 23:48 CST. Last updated 12-30-2026 23:48 CST.

## Goal
Test judge selection on native ordinal ratings after matched calibration, following da374b5. One writer and notifier, vals-codex. No Wave 3 job to resume.

## What ran
Verified input hashes, digit tokenization and imports. Mercury1 occupied, mercury2 idle, no Slurm jobs listed. Existing gateway sockets, zero cooldown. Machine warnings concern an unrelated Claude path and percentage disk space. Under 100 MiB of local writes planned against 248 GiB free, no shared writes. Use four idle A4000 devices on mercury2 in roster order after rechecking. Estimate 4–12 GiB per device for 5–20 minutes, forward passes only. No service. Unset incompatible external Python path. Zero paid budget. Stanford Claude picked for Light QA, snapshot 45% remaining in five-hour window, reading stale. No paid fallback.

## Results
No scores yet. [Live results](results.md). Cluster polling ends by 00:29 CST on 12-31-2026.

## Stuck / blocked
Nothing.

## Next steps
Run the pilot after the freeze. Preserve the two independent inference stages and all digests.

## Brando to-do
None.

As of 12-30-2026 23:53 CST, preregistration b92fe12 is on main. Pilot began 23:51 CST with four 100% or loading devices, worker processes 825963, 825954, 825978, 825976. All 7,296 predictions recovered, after which devices 0–3 each showed 1 MiB. The start notification was accepted and verified in Sent with only the requested recipient. The first preparation attempt failed on an extra zero before the 64-digit digest for 7038038. The parser now reads it as the identical integer, verified against the same Figshare file. No plan edits, source changes or attempted model calls before this correction. All five controls passed. Two independent pilot runs produced identical JSON. The chosen sample size is 1,536 per split. Main stage command on mercury2 in /lfs/mercury2/0/brando9/corr149_wave4 after rechecking devices and copying text-only main.jsonl and main_receipt.json:

    bash launch.sh main /lfs/mercury2/0/brando9/uv_envs/veribench/bin/python 0 1 2 3

Harvest in this folder with `scp -r mercury2:/lfs/mercury2/0/brando9/corr149_wave4/main forecasts/`. Do not duplicate an existing batch.
