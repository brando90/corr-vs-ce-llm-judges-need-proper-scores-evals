# Individual forecasts, 12-26-2026

**Doc link** [Experiment 138](README.md)

**TLDR** Freeze the panel and selectors, score the test set only after publishing the decisions.

Created: 12-26-2026 11:54 CST. Last updated: 12-26-2026 11:54 CST.

## Goal
Compare validation selection rules on six disjoint model pairs, conditional on one common human-rating panel.

## What ran
As of 12-26-2026 the preparation rebuild and tokenization probes passed. The reference run uses the Stanford Network Analysis Project skampere3 host with a private local temporary directory on the root volume, separate from two full scratch mounts. CPU, 32 threads, 8 contexts per tensor, no inter-item attention. PyTorch 2.10.0, Transformers 5.27.1. All 24 GPUs checked on the three accessible skampere hosts were occupied at allocation. No GPU reservation or paid compute. Codex coordinates both start and completion notices. Record any execution changes below.

## Results
No predictions or held-out scores yet. Forecast cap 7,200. See [protocol](PROTOCOL.md).

## Stuck / blocked
Nothing. The host's unrelated Claude symlink and shared scratch warnings do not affect local, offline Python inference.

## Next steps
[p 10/10] Execute predict.py as documented and check all forecast digests. Publish the locked decisions before test scoring.

## Brando to-do
None.
