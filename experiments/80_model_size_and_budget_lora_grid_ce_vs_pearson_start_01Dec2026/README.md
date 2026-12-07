# Experiment 80: Model-Size and Rating-Budget LoRA Scaling Grid (Cross-Entropy (`CE`) vs `Pearson` and `Pearson-Then-Calibrate`)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/80_model_size_and_budget_lora_grid_ce_vs_pearson_start_01Dec2026/README.md>

**As of:** 12-07-2026. **Status:** done (all 1,260 trainings and the scoring finished; one report-script fix, see `results.md` caveat 8). Pre-registered success rule NOT met: H80-1, H80-2, H80-3 and H80-4 fail; raw CE has the lower primary score than raw Pearson in 102 of 112 settings (51 Holm-significant 'beats', 0 reversed); after logit calibration 1 Holm win in 112.

- **Question:** Across the 5-size `Qwen3` ladder (`0.6B`, `1.7B`, `4B-Instruct-2507`, `8B`, `14B`) and the 2-size `Llama-3`
  check (`3.2-3B-Instruct`, `3.1-8B-Instruct`) at total rating budgets `B_total in {16, 64, 256, 1024}` on ChaosNLI, alphaNLI,
  DICES and HelpSteer2, does low-rank adaptation (LoRA) training with `CE` beat `Pearson`-trained LoRA and
  `Pearson-then-calibrate`, and does `CE` follow a joint `(N, P)` saturating scaling law?
- **Pre-registered protocol:** [`PROTOCOL.md`](PROTOCOL.md) (unaltered). Choices the protocol left open and all deviations,
  fixed before scoring: [`ANALYSIS_CLARIFICATIONS.md`](ANALYSIS_CLARIFICATIONS.md).
- **Results:** [`results.md`](results.md) (bottom line first), [`HOW_TO_READ_RESULTS.md`](HOW_TO_READ_RESULTS.md),
  [`results/tables_main.md`](results/tables_main.md), [`results/tables_full.md`](results/tables_full.md),
  [`results/hypotheses.json`](results/hypotheses.json), `figures/*.png`, [`results/headline_exp80.md`](results/headline_exp80.md), completion note [`DONE.md`](DONE.md), QA report [`qa/exp80_qa_07Dec2026.md`](qa/exp80_qa_07Dec2026.md).
- **Executed by:** Claude Opus 5.5 (`claude-opus-5-5`) in the Claude Code CLI, personal lane, effort high, on
  `skampere1.stanford.edu` GPUs 0, 4 and 7 (NVIDIA A100-SXM4-80GB) for the trainings; scoring, report and `results.md` by Claude Sonnet 5.5
  (`claude-sonnet-5-5`) in Claude Code (Agent SDK, headless), CPU only. Provider API spend `$0.00` (API keys unset in every command).

## Layout

| Path | What |
|---|---|
| `scripts/env_exp80.sh` | environment for every command (keys unset, offline Hugging Face, clean `PYTHONPATH`) |
| `scripts/rebuild_bundle_exp80.py`, `scripts/verify_bundle_semantics_exp80.py` | rebuild the Experiment 29 bundle; byte and semantic checks |
| `scripts/train_exp80_lora.py` | sanity / extract / train phases; imports Experiment 29's LoRA harness unchanged |
| `scripts/run_queue_exp80.py` | GPU queue with the live idle-GPU checks |
| `scripts/score_exp80.py` | calibration, proper scores, crossed bootstrap, Holm families, scaling surfaces |
| `scripts/parity_exp80.py` | fresh runs vs archived Experiment 24/29 predictions (diagnostic) |
| `scripts/make_report_exp80.py` | pre-registered verdicts, tables and figures |
| `scripts/headline_exp80.py` | win counts and the nRPS / CE / TVD, slope and surface tables for `results.md` (`results/headline_exp80.md`) |
| `tests/test_exp80.py` | pytest gates (finite-difference LoRA gradients, cached-prefix parity, digit tokens, deterministic scoring) |
| `results/sanity/` | per-checkpoint GPU sanity JSONs (exact parameter counts, digit ids, cached-vs-live differences) |
| `results/predictions/` | one `.npz` of cal / val / test forecasts and one provenance JSON per (model, suite) |
| `figures/` | four PNG figures (`ax.grid(True)`) |
| `logs/` | `queue_state.json` tracked; `*.log` files are gitignored |
| `results/tables_main.md`, `results/tables_full.md`, `results/hypotheses.json`, `results/headline_exp80.md` | report tables, hypothesis verdicts, win counts and slope/surface tables |
| `results/parity_vs_archives.csv`/`.json`, `results/bundle_semantics_check.json`, `results/bundle_verification.json`, `results/data_manifest.json` | parity and bundle checks |
| `PROTOCOL.md`, `ANALYSIS_CLARIFICATIONS.md`, `HOW_TO_READ_RESULTS.md`, `DONE.md` | pre-registration (unaltered), choices and deviations, reading guide, completion note |
| `qa/` | independent QA report |
| `results/scored/` | `scores.csv`, `holm_families_F1_F2_F4.csv`, `holm_family_F3_slopes.csv`, `scaling_surfaces.csv`, `contrasts_descriptive.csv`, `human_floors.json`, `calibration_logs.csv`, `training_runs.csv`, `scoring_meta.json` |

## Reproduce

```bash
cd experiments/80_model_size_and_budget_lora_grid_ce_vs_pearson_start_01Dec2026
source scripts/env_exp80.sh
$PY scripts/rebuild_bundle_exp80.py            # raw files to /tmp/exp29_public_raw, bundle copy to /lfs/skampere1/0/brando9/exp80_cache
$PY scripts/verify_bundle_semantics_exp80.py
$PY scripts/run_queue_exp80.py                 # all GPU work (re-checks nvidia-smi before every launch)
$PY -m pytest -q tests/test_exp80.py
$PY scripts/score_exp80.py && $PY scripts/parity_exp80.py && $PY scripts/make_report_exp80.py && $PY scripts/headline_exp80.py .
```
