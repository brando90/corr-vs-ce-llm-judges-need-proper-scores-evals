#!/usr/bin/env bash
# Exp 98 PILOT launch commands. PREPARED 15 Dec 2026. NOT RUN. NOT TO BE EXECUTED before Brando's own words "go 98 run".
# Usage: bash LAUNCH_COMMANDS_PILOT.sh <step>      (steps: cpu_checks, build_inputs, snap_health, preflight, baseline, forecast_all, analyze)
# Each step is a function; nothing runs by default. Every step except cpu_checks and build_inputs also needs pilot/GO_98_RUN.txt (the runner
# refuses without it, exit 3). Editing the PATHS block is the only setup. Nothing here connects anywhere by itself: the operator moves files
# and opens the SNAP shell under the SNAP rules (connection health check, shared cooldown, per-device allocation approval).
set -euo pipefail

# ---------------------------------------------------------------- PATHS (edit)
REPO="${REPO:-$HOME/corr}"                                                    # checkout of main at the REGISTRATION commit
EXP="$REPO/experiments/98_confirmatory_h4_model_output_grading_sets_open_weight_judges_snap_start_14Dec2026"
PY="${PY:-python3}"                                                          # CPU box: needs numpy, scipy, pandas, pyarrow. SNAP: also torch, transformers
RAW="${RAW:-/path/outside/repo/exp98_raw}"                                   # pinned raw releases (hash-checked by build-items), CPU box only
FULL_MANIFEST="${FULL_MANIFEST:-/path/outside/repo/exp98_full/task_manifest_full.jsonl.gz}"  # rebuilt with build_manifest.py, sha ec05c846...f1b4b3
WORK_CPU="${WORK_CPU:-/path/outside/repo/exp98_pilot_work}"                  # raw text and human counts live here, never in git
WORK_SNAP="${WORK_SNAP:-/lfs/skampere2/0/brando9/exp98_pilot}"               # GPU host working dir (Exp 94 pattern; confirm host and path)
REG_COMMIT="${REG_COMMIT:-}"                                                 # the ONE registration commit hash (protocol, manifest, code, prompts, pins)
JUDGES=( "Qwen/Qwen2.5-1.5B-Instruct" "microsoft/Phi-3.5-mini-instruct" "Qwen/Qwen2.5-7B-Instruct" "mistralai/Mistral-7B-Instruct-v0.3"
         "meta-llama/Llama-3.1-8B-Instruct" "google/gemma-3-12b-it" "google/gemma-3-27b-it" )   # same seven as PROTOCOL section 5

cpu_checks() {   # CPU only, any machine, no data, no model: tests, then the 20-task synthetic dry run
  cd "$EXP"
  "$PY" -m pytest -q tests/ -p no:cacheprovider                              # 34 frozen-lib and smoke tests plus the pilot-package tests
  "$PY" scripts/run_exp98_pilot.py dry-run --out "$WORK_CPU/dry_run"        # SYNTHETIC stub, fake judges; prints DRY-RUN OK
  "$PY" scripts/run_exp98_pilot.py status                                    # go note absent until Brando's word
}

build_inputs() { # CPU box only. Judge inputs (text, no labels) and human counts are written SEPARATELY, outside the repo.
  cd "$EXP"
  "$PY" scripts/run_exp98_pilot.py build-items --raw "$RAW" --full-manifest "$FULL_MANIFEST" --out "$WORK_CPU/items_pilot"
  # expect n_items 880 (206 / 320 / 354) and hash_mismatches 0. Then copy ONLY items_inputs_pilot.jsonl.gz to the GPU host, for example:
  #   scp "$WORK_CPU/items_pilot/items_inputs_pilot.jsonl.gz" <snap-host>:"$WORK_SNAP"/      # operator step, under the SNAP rules
  # human_counts_pilot.jsonl.gz stays on the CPU box.
}

snap_health() {  # on the GPU host, after the go. Read-only checks.
  hostname; date
  nvidia-smi --query-gpu=index,name,memory.used,memory.total,utilization.gpu --format=csv
  # Use only GPUs with ~0 MiB used and no other user's process. Ask for the per-device allocation approval, then:
  #   export CUDA_VISIBLE_DEVICES=<approved index>      # two indices only for gemma-3-27b if one device is too small
  echo "CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-UNSET (set it before any forecast)}"
  df -h "$WORK_SNAP" || true
}

preflight() {    # GPU host or any host with the HF token: tokenizers only, no weights, no forward pass
  : "${HF_TOKEN:?HF_TOKEN needed for the three gated models (the token Brando provides, ask first)}"
  cd "$EXP"
  "$PY" scripts/run_exp98_pilot.py preflight --inputs "$WORK_SNAP/items_inputs_pilot.jsonl.gz" --out "$WORK_SNAP/out"
}

baseline() {     # at most 5 minutes on ONE empty device: 20 tasks, smallest judge, written to out/preflight (never mixed with real forecasts)
  : "${CUDA_VISIBLE_DEVICES:?set the approved device first}"; : "${REG_COMMIT:?set the registration commit}"
  cd "$EXP"
  time "$PY" scripts/run_exp98_pilot.py forecast --inputs "$WORK_SNAP/items_inputs_pilot.jsonl.gz" --out "$WORK_SNAP/out" \
      --judge "Qwen/Qwen2.5-1.5B-Instruct" --registration-commit "$REG_COMMIT" --limit 20 --deadline-hours 0.1
  # read elapsed_s in forecast_status_*.json; tune --batch-hs2 / --batch-sum / --batch-mtb; replace the estimate in PILOT_COST_ESTIMATE.md
}

forecast_all() { # seven judges one at a time, resumable (re-run the same line to continue), 3 wall-hour clock per judge process
  : "${CUDA_VISIBLE_DEVICES:?set the approved device first}"; : "${REG_COMMIT:?set the registration commit}"
  cd "$EXP"
  for j in "${JUDGES[@]}"; do
    dm="cuda:0"; [ "$j" = "google/gemma-3-27b-it" ] && [ "${GEMMA27_TWO_GPUS:-0}" = "1" ] && dm="auto"   # needs two approved devices
    "$PY" scripts/run_exp98_pilot.py forecast --inputs "$WORK_SNAP/items_inputs_pilot.jsonl.gz" --out "$WORK_SNAP/out" \
        --judge "$j" --registration-commit "$REG_COMMIT" --device-map "$dm" || { echo "STOP: $j exited non-zero (4 = deadline or token cap)"; return 1; }
  done
}

analyze() {      # CPU box. Copy "$WORK_SNAP/out/*.jsonl" back first. Reads human counts only here, after the elicitation gate inside analyze.
  cd "$EXP"
  "$PY" scripts/run_exp98_pilot.py analyze --inputs "$WORK_CPU/items_pilot/items_inputs_pilot.jsonl.gz" --human "$WORK_CPU/items_pilot/human_counts_pilot.jsonl.gz" \
      --forecasts "$WORK_CPU/out" --out "$WORK_CPU/results"
  # decision is one of PILOT_PASSED_non_dominant_on_all_three_sets, INCONCLUSIVE_dominant_pool, INCONCLUSIVE_readiness_failure.
  # Then: copy pilot_results.json and PILOT_TABLE.md into experiments/98_*/pilot/results/, update results.md, commit to main.
}

[ $# -eq 1 ] || { echo "usage: $0 <cpu_checks|build_inputs|snap_health|preflight|baseline|forecast_all|analyze>"; exit 2; }
case "$1" in
  cpu_checks|build_inputs) "$1" ;;
  snap_health|preflight|baseline|forecast_all|analyze)
    [ -f "$EXP/pilot/GO_98_RUN.txt" ] || { echo "REFUSED: $EXP/pilot/GO_98_RUN.txt missing. A real run starts only on Brando's own words 'go 98 run'."; exit 3; }
    "$1" ;;
  *) echo "unknown step $1"; exit 2 ;;
esac
