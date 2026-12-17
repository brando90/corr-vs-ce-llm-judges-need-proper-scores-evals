#!/usr/bin/env bash
# Exp 98 PRIMARY forecasts (confirmatory H4): 3,572 analysis tasks x 7 open-weight judges = 25,004 forecasts, resumable.
# Written by ub9sc (ultimate brando9 scalable coworker), Thu 2026-12-17, for the SNAP skampere2 host, meant for ssh_launch.
# Reuses the pilot workspace on the host (registered checkout, venv, HF cache) and the recovered cuDNN environment (recover_pilot.sh).
# It never prints a token, never touches another user's processes, never calls a paid API, never reads human vote counts.
# Required env: CUDA_POOL (space-separated GPU indexes it may use, default "0 1 2 3 4 5 6 7"), PRIMARY_GO_NOTE (file quoting the go for the primary).
# Stops (exit != 0, partial forecasts kept, rerun resumes): any judge fails, a count is wrong, the global clock (MAX_SECONDS, default 36000) runs out.
set -uo pipefail
set +x
umask 077
WORK="${WORK:-/lfs/skampere2/0/brando9/exp98_pilot}"
PRIM="$WORK/primary"
CODE_COMMIT=82de36696d3ee2a998145ce018542406b6f2a11e
EXP="$WORK/repo_82de3669/experiments/98_confirmatory_h4_model_output_grading_sets_open_weight_judges_snap_start_14Dec2026"
INPUTS="$PRIM/items_inputs_analysis.jsonl.gz"
EXPECT_INPUTS_SHA256=fa78ca8aaef6900a6d3077d16185e184955484b1604c72a8af9f6bbf4c74b1fc
PILOT_RESULTS="$PRIM/pilot_results.json"
OUT="$PRIM/out_analysis"
NEED=3572
IDLE_MIB="${IDLE_MIB:-1000}"
CUDA_POOL="${CUDA_POOL:-0 1 2 3 4 5 6 7}"
MAX_SECONDS="${MAX_SECONDS:-36000}"
JUDGES=( "Qwen/Qwen2.5-1.5B-Instruct" "microsoft/Phi-3.5-mini-instruct" "Qwen/Qwen2.5-7B-Instruct" "mistralai/Mistral-7B-Instruct-v0.3"
         "meta-llama/Llama-3.1-8B-Instruct" "google/gemma-3-12b-it" "google/gemma-3-27b-it" )
mkdir -p "$PRIM" "$OUT"
LOG="$PRIM/run_$(date +%Y%m%d-%H%M%S).log"
exec > >(tee -a "$LOG") 2>&1
echo "== Exp 98 PRIMARY launcher $(date) host=$(hostname) =="
fail() { echo "FAIL[$1]: $2" >&2; echo "FAILED $1 $2 $(date)" > "$PRIM/STATUS"; exit "$1"; }

exec 9>"$PRIM/.primary.lock"
flock -n 9 || fail 75 "another primary launcher owns $PRIM"
if ps -u "$(id -u)" -o args= | grep -E '(launch_pilot[.]sh|run_exp98_pilot[.]py|run98_fix[.]sh|run_exp98[.]py)' | grep -v grep >/dev/null; then
  fail 75 "a pilot or primary process of this user is already running"
fi
[ -n "${PRIMARY_GO_NOTE:-}" ] && [ -s "$PRIMARY_GO_NOTE" ] || fail 10 "PRIMARY_GO_NOTE missing"
grep -qi 'go 98 run' "$PRIMARY_GO_NOTE" || fail 10 "go note does not carry the go phrase"
printf '%s  %s\n' "$EXPECT_INPUTS_SHA256" "$INPUTS" | sha256sum -c - || fail 11 "inputs sha256 mismatch"
[ "$(git -C "$WORK/repo_82de3669" rev-parse HEAD)" = "$CODE_COMMIT" ] || fail 20 "registered checkout is not at $CODE_COMMIT"
[ -z "$(git -C "$WORK/repo_82de3669" status --porcelain --untracked-files=no)" ] || fail 20 "registered checkout has local edits"
python3 - "$PILOT_RESULTS" <<'PY' || fail 12 "pilot result is not PILOT_PASSED real-pilot"
import json, sys
r = json.load(open(sys.argv[1]))
assert r["decision"]["status"] == "PILOT_PASSED_non_dominant_on_all_three_sets" and r["mode"] == "real-pilot", r.get("decision")
print("pilot gate:", r["decision"]["status"], r["mode"])
PY

unset PYTHONPATH PYTHONHOME TORCH_CUDNN_SDPA_ENABLED HF_TOKEN
export PYTHONPATH=/dfs/scratch0/brando9/lib/python3.12/site-packages PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1
PY="$WORK/venv/bin/python"
[ -x "$PY" ] || fail 31 "no venv at $WORK/venv"
for c in "${HF_TOKEN_FILE:-}" "$HOME/keys/master_hf_token.txt" "$HOME/.cache/huggingface/token" "/dfs/scratch0/brando9/keys/master_hf_token.txt"; do
  [ -n "$c" ] && [ -s "$c" ] || continue
  export HF_TOKEN; HF_TOKEN="$(tr -d ' \r\n' < "$c")"; echo "token from file $c (value not printed)"; break
done
[ -n "${HF_TOKEN:-}" ] || fail 30 "no Hugging Face token file"
export HF_HOME="$WORK/hf_cache" HF_HUB_DISABLE_TELEMETRY=1
lib=$("$PY" -I -c 'import sysconfig; print(sysconfig.get_path("purelib"))')/nvidia/cudnn/lib
export LD_LIBRARY_PATH="$lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
"$PY" -I - "$lib" <<'PY' || fail 13 "cuDNN libraries mixed or missing"
import ctypes, pathlib, sys
lib = pathlib.Path(sys.argv[1]).resolve()
ctypes.CDLL(str(lib / "libcudnn_engines_runtime_compiled.so.9"))
maps = pathlib.Path("/proc/self/maps").read_text().splitlines()
graphs = {pathlib.Path(x.split()[-1]).parent for x in maps if "/libcudnn_graph.so" in x}
if graphs != {lib}:
    raise SystemExit("Mixed cuDNN libraries")
print("Runtime engine and graph loaded from the same wheel.")
PY

NOTE="$EXP/pilot/GO_98_RUN.txt"
if [ -e "$NOTE" ]; then cmp -s "$NOTE" "$PRIMARY_GO_NOTE" || fail 10 "a different go note is already in the checkout"; fi
cp "$PRIMARY_GO_NOTE" "$NOTE"
trap 'rm -f "$NOTE"' EXIT

pick_gpu() {   # prints the index of an empty GPU from CUDA_POOL, or nothing
  local i used apps uuid
  for i in $CUDA_POOL; do
    used=$(nvidia-smi -i "$i" --query-gpu=memory.used --format=csv,noheader,nounits 2>/dev/null | tr -d ' ') || continue
    uuid=$(nvidia-smi -i "$i" --query-gpu=uuid --format=csv,noheader 2>/dev/null | tr -d ' ')
    apps=$(nvidia-smi --query-compute-apps=gpu_uuid --format=csv,noheader 2>/dev/null | grep -c "$uuid" || true)
    if [ -n "$used" ] && [ "$used" -le "$IDLE_MIB" ] && [ "${apps:-0}" -eq 0 ]; then echo "$i"; return 0; fi
  done
  return 1
}

START=$(date +%s)
cd "$EXP" || fail 20 "cannot cd $EXP"
for j in "${JUDGES[@]}"; do
  f="$OUT/$(echo "$j" | sed 's#/#__#g').jsonl"
  have=$( [ -f "$f" ] && wc -l < "$f" || echo 0 )
  if [ "$have" -eq "$NEED" ]; then echo "== $j already complete ($have)"; continue; fi
  while true; do   # wait (polling only, nothing held on any GPU) for an empty device
    el=$(( $(date +%s) - START ))
    [ "$el" -lt "$MAX_SECONDS" ] || fail 14 "global clock ($MAX_SECONDS s) ran out before $j"
    g=$(pick_gpu) && break
    echo "no empty GPU at $(date); polling again in 300 s"; sleep 300
  done
  left=$(( MAX_SECONDS - el ))
  hours=$("$PY" -c "print(max(0.1, round($left/3600.0, 2)))")
  echo "== judge $j on GPU $g $(date) (have $have of $NEED, clock budget ${hours} h)"
  CUDA_VISIBLE_DEVICES="$g" "$PY" scripts/run_exp98.py forecast --inputs "$INPUTS" --out "$OUT" --judge "$j" \
      --registration-commit "$CODE_COMMIT" --pilot-results "$PILOT_RESULTS" --device-map cuda:0 --deadline-hours "$hours"
  rc=$?
  [ "$rc" -eq 0 ] || fail 62 "judge $j exited $rc (4 = clock/token cap); partial forecasts kept, resumable, no judge replaced"
  n=$(wc -l < "$f"); [ "$n" -eq "$NEED" ] || fail 63 "judge $j has $n forecasts, expected $NEED"
  echo "== judge $j complete ($n) $(date)"
done
( cd "$OUT" && sha256sum *.jsonl forecast_status_*.json ) > "$PRIM/OUT_SHA256SUMS.txt"
echo "PRIMARY FORECASTS COMPLETE (7 x $NEED = 25004) $(date)" | tee "$PRIM/STATUS"
