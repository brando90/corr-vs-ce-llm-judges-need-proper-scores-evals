# Wave 4 checkpoint
Created 12-30-2026 23:48 CST. Last updated 12-31-2026 00:13 CST.

## Goal
Test judge selection on native ordinal ratings after matched calibration, following da374b5. One writer and notifier, vals-codex. No Wave 3 job to resume.

## What ran
Verified input hashes, digit tokenization and imports. Mercury1 occupied, mercury2 idle, no Slurm jobs listed. Existing gateway sockets, zero cooldown. Machine warnings concern an unrelated Claude path and percentage disk space. Under 100 MiB of local writes planned against 248 GiB free, no shared writes. Use four idle A4000 devices on mercury2 in roster order after rechecking. Estimate 4–12 GiB per device for 5–20 minutes, forward passes only. No service. Unset incompatible external Python path. Zero paid budget. Stanford Claude picked for Light QA, snapshot 45% remaining in five-hour window, reading stale. No paid fallback.


Preregistration b92fe12. The first loader run caught an extra leading zero in the registered 7038038 digest. Compare the same 256-bit integer in canonical notation. No changed bytes, protocol change or model calls before this correction. Pilot on mercury2 devices 0–3 from 23:51 CST. The start notice was accepted and checked in Sent. All 7,296 forecasts recovered. Devices returned to 1 MiB. Two identical pilot runs. Pushed sizing at eec269e before main inference.

Nine individual device checks stopped worker launches before any inference. Checked both mercury hosts, all three skampere nodes and the Slurm queue. The first available worker ran SmolLM2 on device 7. Then three devices freed and ran Qwen, Llama and Phi on 0, 1 and 3. No overlap in assignments. All four finished by 23:58:31 CST. Exit handlers recorded 1 MiB per device. No experiment process remained. Later occupancy belongs to other users or tasks. All eight forecast hashes matched the cluster after transfer. No scheduler ID, pending cell or serving process. The scripts and outputs are in this folder. The frozen pilot and final analyses each replayed identically. The connected Drive account could not access the Wave 3 document. This [separate experiment record](https://docs.google.com/document/d/1CdDUriQdMVIUTmTLwGczEuuFi9s7UdNS1aEuNHNXP6o/edit) uses the connected workspace.

The results landed at ce30750, followed by paper integration at 7375af1. Stanford Claude Code (claude-opus-5-5, enterprise account) passed the requested single review with no critical findings. See the [review and fixes](../../paper_latex_and_notes/ICML2027_evals_proper_scores_vs_corr/qa/round25_light_qa_12-31-2026.md). The two staged text inputs were removed from the cluster after verifying the corresponding hashes. All devices were released before the 00:29 CST cutoff.

## Results
As of 12-31-2026 all 19,584 forecasts are present. Test on 1,536 comments. Gain over mean squared error +0.153 skill points, simultaneous 95% interval [−0.066, +0.388]. Over the constant +9.150 [+6.875, +11.443]. The prespecified one-point criterion failed. See [results](results.md). All ten experiment tests and verify149.py passed. The combined suite passed 141 tests. New spend $0.00.

## Stuck / blocked
No outstanding compute. The previous companion file returned access denied. The new companion is in the connected workspace. The [project Drive folder](https://drive.google.com/drive/folders/11Ly-czZrHtucFbrmNKeYbPHVhwVn7od6) holds the review PDF, supplement and combined report.

## Next steps
No pending harvest. For deterministic replay after reconstructing the local inputs, run `python3 verify149.py "$work"` in this folder as described in the [README](README.md). The top open study is a fresh ordinal evaluation of model answers with disjoint prompt families and rater pools. No new study launched.

## Brando to-do
None.
