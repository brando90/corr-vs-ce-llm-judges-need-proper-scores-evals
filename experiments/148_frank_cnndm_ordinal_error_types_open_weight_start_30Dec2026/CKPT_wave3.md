# Wave 3 checkpoint (12-30-2026)

As of 12-30-2026 the predecessor ended at 188cd8a. No pending predecessor job found. Owner and sole notifier is personal-codex. Start 22:27 UTC, stop cluster polling by 23:12 UTC. Direct batch only, no inference service. On mercury2 use idle graphics processing units 0 through 4 in roster order after recheck. Estimate 3–13 GiB per device, compute-bound during forward passes, roughly 4–20 minutes depending on throughput. Read cached weights, local writes under 100 MiB against 283 GiB free. No shared storage writes or Claude dependency. No paid calls.
