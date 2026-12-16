# Exp 98 registration (15 Dec 2026)

**Status:** REGISTERED BEFORE ANY MODEL OUTPUT. No forecast, GPU job or SNAP model run exists. Prepared by ub9sc (Claude Code, claude-sonnet-5-5) for Brando Miranda, on his 12-15-2026 5:42 PM and 5:44 PM voice notes ("make progress on whatever is missing in my priority projects"; "go run the experiment so that when I'm back we have some update"). This commit freezes the wording and pins; it is NOT the go for the pilot. A real model run starts only on Brando's own words "go 98 run" (see `pilot/GO_98_RUN_CHECKLIST.md`).

The machine-readable record is `REGISTRATION.json` (hashes of the prompt template, pins, protocol, manifests and code). `tests/test_run_exp98.py::test_registration_is_frozen` fails if the prompt wording or the pins change after this commit. **Registration commit: `82de36696d3ee2a998145ce018542406b6f2a11e`** (the commit that adds this file); it is the value of `REG_COMMIT` and `CODE_COMMIT` for every run (a later commit that only records the hash, docs or ledger rows does not replace it).

## What is frozen

1. **Prompt wording:** `exp98_pilot_lib.py` (`HS2_INSTR`, `SUM_INSTR`, `MTB_INSTR`, answer suffixes, `SET_LABELS`), version `exp98-prompts-v1-frozen-2026-12-15`, template hash in `REGISTRATION.json`. The wording is the draft v0 text of 14-15 Dec unchanged; only the version string changed. It was never tried on any model.
2. **Pins:** `pilot/model_pins.json`, `frozen: true`. Seven judges at the Hub head revisions of 2026-12-15; re-checked against the Hub API on 2026-12-15 (all seven equal). Gated: Llama-3.1-8B-Instruct, gemma-3-12b-it, gemma-3-27b-it (licences must be accepted by the Hugging Face account that owns the token).
3. **Design constants** (PROTOCOL sections 6 to 9): pilot gate 2,000 group-bootstrap draws, seed 20261298, 90% threshold; primary seed 20261299, n = 100 labeled tasks (stop if a split cannot provide 100), 1,000 replicates x 50 splits per set, one random human vote per labeled task, random ties within 1e-12, floor 1e-6 applied once, +1 p-value floor, percentile 95% intervals over replicate means, one Holm family of six, REFUTED margin +1 RPS skill point. Metric order: RPS, CE, TVD, Spearman, Pearson.
4. **Code:** `run_exp98_pilot.py` (pilot), `run_exp98.py` (primary), `exp98_lib.py`, `exp98_pilot_lib.py`, `exp98_hf_judge.py`. Hashes in `REGISTRATION.json`.

## Semantic differences of `run_exp98.py` from the Exp 94 runner (PROTOCOL 7 item 1 planned an import-and-override wrapper; this is a self-contained re-implementation, so it is not byte-identical to S94code)

- Same rep_task procedure: resample source groups, split distinct resampled groups into pool and test halves, choose n distinct pool tasks, draw one human vote per task, pick judges by minimum raw RPS, maximum Spearman, maximum Pearson, random ties, oracle = lowest test risk, regret normalized by the pool-half base-rate test RPS.
- Real source-group ids (HelpSteer2 prompt, SummEval article, MT-Bench question); asserts group-disjoint halves and that no labeled task shares a group with the test half; stops with a readiness failure if any pool half has fewer than 100 distinct tasks.
- Records TVD and CE regrets for the SAME selected judges (own oracles; CE in nats, TVD in 100 x units); no calibrator, no kappa/accuracy selectors, no H3.
- The 50 splits of a replicate are averaged first; intervals and p-values use the 1,000 replicate means. Verdict uses `exp98_lib.verdict` (REFUTED before CONFIRMED).
- The seed sequence is `[20261299, set index, replicate]`, so results do not depend on the worker count (tested: serial equals multiprocessing).

## Tested (CPU only)

`pytest -q tests/` (pilot package, frozen library, wrapper smoke and the new primary tests) and `run_exp98.py selftest` on synthetic data (fake judges, invented votes: not a result). Not tested: a real GPU, a real model, the real Hugging Face token, real data through `build-items` for the analysis split (same code path as the pilot's, split name `analysis`).

## Still UNVERIFIED at registration

- That the token on SNAP has accepted the three licences (a token file exists on skampere1; its validity cannot be checked by the assistant, see `results.md`).
- That Exp 94's weights equal the pinned revisions (Exp 94 recorded none).
- Library versions on the GPU host are recorded in each run folder but not pinned by the repo.
- The HF backend has never run on a real model: the first baseline may need code fixes (they would be new commits after this one, never a change of prompts or pins).
- The primary runner's speed on the real 3,572 x 7 forecasts (selector bootstrap measured at about 11 ms per split on one CPU core, so 150,000 splits take about 28 minutes serially).
