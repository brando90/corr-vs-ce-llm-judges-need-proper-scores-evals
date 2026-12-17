# Exp 98 pilot: state handed over by ub9sc (ultimate brando9 scalable coworker), Wed 2026-12-16 19:22 PT

Result so far: NO forecasts, no RPS / CE / TVD numbers. The pilot has never completed one judge.

Host: skampere2.stanford.edu, dir /lfs/skampere2/0/brando9/exp98_pilot/ (guarded launch_pilot.sh, registration commit 82de366, inputs sha256 1865fdc3137c9760d8ece60d05a0ec4d289834f01eae7ae91cd4f871d2e4c71c).

| job | when | exit | what happened |
|---|---|---|---|
| job-417826aa | 10:52 | 62 | judge 1 (Qwen2.5-1.5B) cuDNN SDPA load error (CUDNN_STATUS_SUBLIBRARY_LOADING_FAILED) |
| job-9c2c379c | 10:59 | 13 | no empty GPU |
| job-8afb01e3 | 11:56 | 13 | no empty GPU |
| job-3e5db1f5 | 16:42 | 40 | guard tests failed: my own go note was left in the host clone (not a code bug) |
| job-db4b2ea6 | 18:13 | 62 | GPU 2 empty, 95 pytest pass, then the same cuDNN SDPA error on judge 1, results/20261216-181310_pilot, no forecasts. TORCH_CUDNN_SDPA_ENABLED=0 did NOT fix it |

Lessons:
- Remove pilot/GO_98_RUN.txt from the host clone before running the guard (a stale note makes two tests fail, exit 40).
- Unset HF_TOKEN; use HF_TOKEN_FILE=$HOME/keys/master_hf_token.txt (valid, 7 judges reachable at pinned revisions).
- cuDNN error comes through transformers sdpa_attention_forward. Untested fixes: torch.backends.cuda.enable_cudnn_sdp(False) in code, attn_implementation="eager", or matching cuDNN libs (see recover_pilot.sh).
- Go note: Brando 10:38 / 10:42 Dec 16, pilot only (not primary, not anarres D12).

Plan once the pilot runs: pull out/*.jsonl and results.md, analyze on CPU (human counts local), report RPS, CE, TVD first with harness and model. Ask Brando for a second word on the primary only if no judge dominates on all three sets (HelpSteer2, SummEval consistency, MT-Bench human).

ub9sc launches nothing for Exp 98 now; Brando's Mac Codex owns the retry. No scheduled retry exists.
