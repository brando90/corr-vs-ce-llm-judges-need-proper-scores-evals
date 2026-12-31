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
