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
REG_COMMIT="${REG_COMMIT:?set REG_COMMIT (40-char frozen content sha)}"
POINTER_COMMIT="${POINTER_COMMIT:?set POINTER_COMMIT (40-char 2-step REGISTRATION.json pointer sha)}"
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

SRC="$WORK/repo_${POINTER_COMMIT:0:8}"
if [ ! -d "$SRC/.git" ]; then git clone -q https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals "$SRC" || fail 20 "git clone failed"; fi
( cd "$SRC" && git fetch -q origin && git checkout -q --detach "$POINTER_COMMIT" ) || fail 20 "checkout $POINTER_COMMIT failed"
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
  "$PY" -I - "$LEDGER" "${1:-}" "${2:-allow_missing}" <<'PYEOF'
import datetime, os, sys
ledger, only, missing_mode = sys.argv[1:4]
if not os.path.exists(ledger):
    if missing_mode == "require_exists":
        raise SystemExit(f"GPU ledger missing: {ledger}")
    print(0)
    raise SystemExit(0)
starts = {}
ends = set()
tot = 0
with open(ledger, encoding="utf-8") as fh:
    for lineno, raw in enumerate(fh, 1):
        line = raw.rstrip("\n")
        if not line:
            continue
        r = line.split("\t")
        kind = r[0]
        if kind == "START":
            if len(r) != 4:
                raise SystemExit(f"Malformed START at line {lineno}: {r}")
            datetime.datetime.fromisoformat(r[3])
            key = (r[1], r[2], r[3])
            if key in starts:
                raise SystemExit(f"Duplicate START at line {lineno}: {key}")
            starts[key] = lineno
        elif kind == "END":
            if len(r) != 6:
                raise SystemExit(f"Malformed END at line {lineno}: {r}")
            datetime.datetime.fromisoformat(r[3])
            datetime.datetime.fromisoformat(r[4])
            dur = int(r[5])
            if dur < 0:
                raise SystemExit(f"Negative duration at line {lineno}: {dur}")
            key = (r[1], r[2], r[3])
            if key not in starts:
                raise SystemExit(f"END without matching START at line {lineno}: {key}")
            if key in ends:
                raise SystemExit(f"Duplicate END at line {lineno}: {key}")
            ends.add(key)
            if not only or r[1] == only:
                tot += dur
        else:
            raise SystemExit(f"Unknown ledger record type at line {lineno}: {kind!r}")
unreconciled = [k for k in starts if k not in ends]
if unreconciled:
    raise SystemExit(f"Unreconciled START record(s) in GPU ledger (fail-closed): {unreconciled}")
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
pins = [j["model_id"] for j in json.loads((exp / "pilot/model_pins.json").read_text(encoding="utf-8"))["judges"]]
pr = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
R.verify_pilot_provenance(pr, expected_commit=sys.argv[3], pilot_forecasts_dir=Path(sys.argv[4]), expected_judges=pins)
PYEOF
  pilot_s=$(used_seconds pilot require_exists) || fail 15 "GPU ledger parse failed for pilot (fail-closed)"
  [ "${pilot_s:-0}" -gt 0 ] || fail 16 "no pilot throughput record in ledger"
  proj=$("$PY" -I -c "print(int($pilot_s * 990 / 245 * 1.10))")
  used_all=$(used_seconds "" require_exists) || fail 15 "GPU ledger parse failed (fail-closed)"
  rem=$(( CAP_SECONDS - used_all ))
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
  printf 'START\t%s\t%s\t%s\n' "$STAGE" "$j" "$tstart" >> "$LEDGER" || fail 15 "failed to append START to GPU ledger"
  CUDA_VISIBLE_DEVICES="$g" timeout -k 30 "$(( left - 60 ))" "$PY" scripts/run_exp109.py forecast \
    --inputs "$INPUTS" --out "$OUT" --judge "$j" --registration-commit "$REG_COMMIT" \
    --device-map cuda:0 --deadline-hours "$hours"
  rc=$?
  printf 'END\t%s\t%s\t%s\t%s\t%s\n' "$STAGE" "$j" "$tstart" "$(date -Is)" "$(( $(date +%s) - t0 ))" >> "$LEDGER" || fail 15 "failed to append END to GPU ledger"
  [ "$rc" -eq 0 ] || fail 62 "judge $j exited $rc"
  n=$(wc -l < "$f"); [ "$n" -eq "$NEED" ] || fail 63 "judge $j has $n forecasts, expected $NEED"
done
( cd "$OUT" && sha256sum *.jsonl forecast_status_*.json ) > "$WORK/OUT_SHA256SUMS_$STAGE.txt"
echo "FORECASTS COMPLETE STAGE=$STAGE (7 x $NEED) $(date)" | tee "$WORK/STATUS_$STAGE"
