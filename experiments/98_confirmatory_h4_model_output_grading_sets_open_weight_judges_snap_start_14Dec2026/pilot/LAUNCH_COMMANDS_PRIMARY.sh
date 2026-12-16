#!/usr/bin/env bash
# Exp 98 PRIMARY (confirmatory H4) launch commands. PREPARED 15 Dec 2026. NOT RUN. NOT TO BE EXECUTED before (1) a PASSED real pilot and (2) Brando's own words
# for the primary (his "go 98 run" covers the pilot only unless it says otherwise: ask). Usage: bash LAUNCH_COMMANDS_PRIMARY.sh <step>
# Steps: build_inputs (CPU), forecast_all (GPU host, seven judges, resumable), analyze (CPU, 16 workers, about 2 to 5 minutes). Every step except build_inputs
# also needs pilot/GO_98_RUN.txt and pilot/results/pilot_results.json with mode real-pilot and decision PILOT_PASSED_non_dominant_on_all_three_sets
# (run_exp98.py enforces both again). Nothing here connects anywhere; moving files and opening SNAP stay operator steps under the SNAP rules.
set -euo pipefail
REPO="${REPO:-$HOME/corr}"                                                     # checkout of the REGISTRATION commit
EXP="$REPO/experiments/98_confirmatory_h4_model_output_grading_sets_open_weight_judges_snap_start_14Dec2026"
PY="${PY:-python3}"
RAW="${RAW:-/path/outside/repo/exp98_raw}"
FULL_MANIFEST="${FULL_MANIFEST:-/path/outside/repo/exp98_full/task_manifest_full.jsonl.gz}"
WORK_CPU="${WORK_CPU:-/path/outside/repo/exp98_primary_work}"
WORK_SNAP="${WORK_SNAP:-/lfs/skampere2/0/brando9/exp98_primary}"
REG_COMMIT="${REG_COMMIT:-}"
PILOT_RESULTS="${PILOT_RESULTS:-$EXP/pilot/results/pilot_results.json}"
JUDGES=( "Qwen/Qwen2.5-1.5B-Instruct" "microsoft/Phi-3.5-mini-instruct" "Qwen/Qwen2.5-7B-Instruct" "mistralai/Mistral-7B-Instruct-v0.3"
         "meta-llama/Llama-3.1-8B-Instruct" "google/gemma-3-12b-it" "google/gemma-3-27b-it" )

build_inputs() {   # CPU only; raw text and human counts stay outside git
  cd "$EXP"; "$PY" scripts/run_exp98.py build-items --raw "$RAW" --full-manifest "$FULL_MANIFEST" --out "$WORK_CPU/items_analysis"
  # expect n_items 3,572 (832 / 1,280 / 1,460) and hash_mismatches 0; copy ONLY items_inputs_analysis.jsonl.gz to the GPU host.
}
forecast_all() {   # GPU host; 3,572 tasks x 7 judges = 25,004 forecasts; stops at the registered caps (48 GPU-hours)
  : "${CUDA_VISIBLE_DEVICES:?set the approved device first}"; : "${REG_COMMIT:?set the registration commit}"
  cd "$EXP"
  for j in "${JUDGES[@]}"; do
    dm="cuda:0"; [ "$j" = "google/gemma-3-27b-it" ] && [ "${GEMMA27_TWO_GPUS:-0}" = "1" ] && dm="auto"
    "$PY" scripts/run_exp98.py forecast --inputs "$WORK_SNAP/items_inputs_analysis.jsonl.gz" --out "$WORK_SNAP/out_analysis" --judge "$j" \
        --registration-commit "$REG_COMMIT" --pilot-results "$PILOT_RESULTS" --device-map "$dm" || { echo "STOP: $j exited non-zero"; return 1; }
  done
}
analyze() {        # CPU box with the analysis forecasts copied back; human counts are read here, after the elicitation gate
  : "${REG_COMMIT:?set the registration commit}"; cd "$EXP"
  "$PY" scripts/run_exp98.py analyze --inputs "$WORK_CPU/items_analysis/items_inputs_analysis.jsonl.gz" --human "$WORK_CPU/items_analysis/human_counts_analysis.jsonl.gz" \
      --forecasts "$WORK_CPU/out_analysis" --pilot-results "$PILOT_RESULTS" --registration-commit "$REG_COMMIT" --workers 16 --out "$WORK_CPU/results_primary"
}

[ $# -eq 1 ] || { echo "usage: $0 <build_inputs|forecast_all|analyze>"; exit 2; }
case "$1" in
  build_inputs) "$1" ;;
  forecast_all|analyze)
    [ -f "$EXP/pilot/GO_98_RUN.txt" ] || { echo "REFUSED: no pilot/GO_98_RUN.txt (Brando's own words)."; exit 3; }
    [ -f "$PILOT_RESULTS" ] || { echo "REFUSED: no passed pilot result at $PILOT_RESULTS."; exit 3; }
    "$1" ;;
  *) echo "unknown step $1"; exit 2 ;;
esac
