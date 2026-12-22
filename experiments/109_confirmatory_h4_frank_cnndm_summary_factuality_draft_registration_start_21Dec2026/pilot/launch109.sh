#!/usr/bin/env bash
# Exp 109 SNAP GPU launcher (skampere2; empty GPU only <=1000 MiB and 0 compute apps; 1.5 GPU-h cap = 5,400 s).
set -uo pipefail
set +x
umask 077

REG_WORK=/lfs/skampere2/0/brando9/exp109
REG_WORK98=/lfs/skampere2/0/brando9/exp98_pilot
REG_CAP_SECONDS=5400
REG_IDLE_MIB=1000
REG_CUDA_POOL="0 1 2 3 4 5 6 7"

STAGE="${STAGE:?set STAGE=pilot|primary}"
REG_COMMIT="${REG_COMMIT:?set REG_COMMIT (40-char sha)}"
WORK="$REG_WORK"; WORK98="$REG_WORK98"; CAP_SECONDS="$REG_CAP_SECONDS"; IDLE_MIB="$REG_IDLE_MIB"; CUDA_POOL="$REG_CUDA_POOL"
EXPDIR="experiments/109_confirmatory_h4_frank_cnndm_summary_factuality_draft_registration_start_21Dec2026"
LEDGER="$WORK/gpu_ledger.tsv"
JUDGES=(
  "Qwen/Qwen2.5-1.5B-Instruct"
  "microsoft/Phi-3.5-mini-instruct"
  "Qwen/Qwen2.5-7B-Instruct"
  "mistralai/Mistral-7B-Instruct-v0.3"
  "meta-llama/Llama-3.1-8B-Instruct"
  "google/gemma-3-12b-it"
  "google/gemma-3-27b-it"
)
case "$STAGE" in
  pilot)   NEED=245; INPUTS="$WORK/private/items_inputs_pilot.jsonl.gz";    OUT="$WORK/out_pilot" ;;
  primary) NEED=990; INPUTS="$WORK/private/items_inputs_analysis.jsonl.gz"; OUT="$WORK/out_primary" ;;
  *) echo "FAIL[2]: STAGE must be pilot or primary" >&2; exit 2 ;;
esac

mkdir -p "$WORK" "$OUT"
LOG="$WORK/run_${STAGE}_$(date +%Y%m%d-%H%M%S).log"
exec > >(tee -a "$LOG") 2>&1
echo "== Exp 109 launcher STAGE=$STAGE $(date) host=$(hostname) =="
fail() { echo "FAIL[$1]: $2" >&2; echo "FAILED $1 $2 $(date)" > "$WORK/STATUS_$STAGE"; exit "$1"; }
exec 9>"$WORK/.launch.lock"; flock -n 9 || fail 75 "another Exp 109 launcher owns $WORK"

SRC="$WORK/repo_${REG_COMMIT:0:8}"
if [ ! -d "$SRC/.git" ]; then git clone -q https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals "$SRC" || fail 20 "git clone failed"; fi
( cd "$SRC" && git fetch -q origin && git checkout -q --detach "$REG_COMMIT" ) || fail 20 "checkout $REG_COMMIT failed"
EXP="$SRC/$EXPDIR"

unset PYTHONPATH PYTHONHOME TORCH_CUDNN_SDPA_ENABLED HF_TOKEN
export PYTHONPATH=/dfs/scratch0/brando9/lib/python3.12/site-packages PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1
PY="$WORK98/venv/bin/python"; [ -x "$PY" ] || fail 31 "no venv at $WORK98/venv"
for c in "${HF_TOKEN_FILE:-}" "$HOME/keys/master_hf_token.txt" "$HOME/.cache/huggingface/token" "/dfs/scratch0/brando9/keys/master_hf_token.txt"; do
  [ -n "$c" ] && [ -s "$c" ] || continue
  export HF_TOKEN; HF_TOKEN="$(tr -d ' \r\n' < "$c")"; break
done
[ -n "${HF_TOKEN:-}" ] || fail 30 "no HF token"
export HF_HOME="$WORK98/hf_cache" HF_HUB_DISABLE_TELEMETRY=1
lib=$("$PY" -I -c 'import sysconfig; print(sysconfig.get_path("purelib"))')/nvidia/cudnn/lib
export LD_LIBRARY_PATH="$lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"

pick_gpu() {
  local i used apps uuid
  for i in $CUDA_POOL; do
    used=$(nvidia-smi -i "$i" --query-gpu=memory.used --format=csv,noheader,nounits 2>/dev/null | tr -d ' ') || continue
    uuid=$(nvidia-smi -i "$i" --query-gpu=uuid --format=csv,noheader 2>/dev/null | tr -d ' ') || continue
    [ -n "$uuid" ] || continue
    apps=$(nvidia-smi --query-compute-apps=gpu_uuid --format=csv,noheader 2>/dev/null) || continue
    n_apps=$(printf '%s\n' "$apps" | grep -c "$uuid" || true)
    if [ -n "$used" ] && [ "$used" -le "$IDLE_MIB" ] && [ "${n_apps:-1}" -eq 0 ]; then echo "$i"; return 0; fi
  done
  return 1
}

used_seconds() {
  "$PY" -I - "$LEDGER" "$WORK" "${1:-}" <<'PYEOF'
import sys, os, datetime, time
ledger, work, only = sys.argv[1:4]
rows = [l.rstrip("\n").split("\t") for l in open(ledger)] if os.path.exists(ledger) else []
rows = [r for r in rows if not only or r[1] == only]
ends = {(r[1], r[2], r[3]) for r in rows if r[0] == "END"}
tot = sum(int(r[5]) for r in rows if r[0] == "END")
now = time.time()
for r in rows:
    if r[0] == "START" and (r[1], r[2], r[3]) not in ends:
        f = os.path.join(work, "out_pilot" if r[1] == "pilot" else "out_primary", r[2].replace("/", "__") + ".jsonl")
        t0 = datetime.datetime.fromisoformat(r[3]).timestamp()
        mtime_elapsed = (os.path.getmtime(f) - t0) if os.path.exists(f) else 0.0
        wall_elapsed = now - t0
        tot += int(max(wall_elapsed, mtime_elapsed, 0.0) + 60)
print(tot)
PYEOF
}

"$PY" -I - "$EXP" "$REG_COMMIT" <<'PYEOF' || fail 11 "REGISTRATION.json freeze verification failed"
import sys
from pathlib import Path
exp = Path(sys.argv[1])
sys.path.insert(0, str(exp / "scripts"))
import exp109_lib as L
L.verify_freeze(exp, expected_commit=sys.argv[2])
PYEOF

if [ "$STAGE" = "primary" ]; then
  [ -n "${PILOT_RESULTS:-}" ] && [ -s "$PILOT_RESULTS" ] || fail 12 "PILOT_RESULTS missing for primary stage"
  "$PY" -I - "$EXP" "$PILOT_RESULTS" "$REG_COMMIT" "$WORK/out_pilot" <<'PYEOF' || fail 12 "pilot gate or provenance check failed"
import json, sys
from pathlib import Path
exp = Path(sys.argv[1])
sys.path.insert(0, str(exp / "scripts"))
import run_exp109 as R
pr = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
R.verify_pilot_provenance(pr, expected_commit=sys.argv[3], pilot_forecasts_dir=Path(sys.argv[4]))
PYEOF
  pilot_s=$(used_seconds pilot)
  [ "${pilot_s:-0}" -gt 0 ] || fail 16 "no pilot throughput record in ledger"
  proj=$("$PY" -I -c "print(int($pilot_s * 990 / 245 * 1.10))")
  rem=$(( CAP_SECONDS - $(used_seconds) ))
  echo "throughput projection: primary needs ~${proj}s, remaining cap ${rem}s"
  [ "$proj" -le "$rem" ] || fail 16 "projected primary time ${proj}s exceeds remaining cap ${rem}s"
fi

cd "$EXP" || fail 20 "cannot cd"
for j in "${JUDGES[@]}"; do
  WAIT_START=$(date +%s)
  f="$OUT/$(echo "$j" | sed 's#/#__#g').jsonl"
  have=$( [ -f "$f" ] && wc -l < "$f" || echo 0 )
  if [ "$have" -eq "$NEED" ]; then echo "== $j already complete ($have)"; continue; fi
  while true; do
    g=$(pick_gpu) && break
    [ $(( $(date +%s) - WAIT_START )) -lt 21600 ] || fail 14 "no empty GPU for 6h"
    echo "no empty GPU at $(date); polling in 120s"; sleep 120
  done
  used=$(used_seconds) || fail 15 "GPU ledger parse failed (fail-closed)"
  left=$(( CAP_SECONDS - used ))
  [ "$left" -gt 300 ] || fail 15 "1.5 GPU-hour cap reached (used ${used}s)"
  hours=$("$PY" -I -c "print(round(max(0.05, ($left-120)/3600.0), 3))")
  echo "== judge $j on GPU $g $(date) (have $have/$NEED; used ${used}s/${CAP_SECONDS}s)"
  t0=$(date +%s); tstart=$(date -Is)
  printf 'START\t%s\t%s\t%s\n' "$STAGE" "$j" "$tstart" >> "$LEDGER"
  CUDA_VISIBLE_DEVICES="$g" timeout -k 30 "$(( left - 60 ))" "$PY" scripts/run_exp109.py forecast \
    --inputs "$INPUTS" --out "$OUT" --judge "$j" --registration-commit "$REG_COMMIT" \
    --device-map cuda:0 --deadline-hours "$hours"
  rc=$?
  printf 'END\t%s\t%s\t%s\t%s\t%s\n' "$STAGE" "$j" "$tstart" "$(date -Is)" "$(( $(date +%s) - t0 ))" >> "$LEDGER"
  [ "$rc" -eq 0 ] || fail 62 "judge $j exited $rc"
  n=$(wc -l < "$f"); [ "$n" -eq "$NEED" ] || fail 63 "judge $j has $n forecasts, expected $NEED"
done
( cd "$OUT" && sha256sum *.jsonl forecast_status_*.json ) > "$WORK/OUT_SHA256SUMS_$STAGE.txt"
echo "FORECASTS COMPLETE STAGE=$STAGE (7 x $NEED) $(date)" | tee "$WORK/STATUS_$STAGE"
