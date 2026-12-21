#!/usr/bin/env bash
# Exp 100 forecasts on the SNAP GPU host (skampere2), meant for ssh_launch. STAGE=pilot (364 items x 7 judges) or STAGE=primary (1,494 items x 7 judges).
# Resumable (rerun the same command). Never prints a token, never touches another user's processes, never calls a paid API, never reads human vote counts.
# Required env: STAGE, REG_COMMIT (full 40-character hash of the registration commit, an ancestor of origin/main, checked out detached),
#   GO_NOTE_FILE (file quoting Brando's go "sure do them, make progress, go!" AND naming REG_COMMIT).
# STAGE=primary also needs PILOT_RESULTS (pilot_results.json: status PILOT_PASSED_non_dominant_pooled, real-pilot, registered inputs and judges) and a throughput projection that fits the remaining cap.
# Cap: 2 GPU-hours (this experiment) of measured wall time (process start to exit, model load included) summed over both stages in $WORK/gpu_ledger.tsv (START and END rows;
# a run with no END row is charged up to its last written forecast plus 60 s); each judge run is wrapped in `timeout` at the remaining cap minus 60 s (plus at most 30 s of kill grace), so the cap is never exceeded.
# The 6-GPU-hour total of the whole task (with Exp 99) is NOT enforced here: it is checked by the operator (PROTOCOL section 5); this ledger counts Exp 100 only.
# Safety knobs are fixed in this file and cannot be overridden from the environment: CAP_SECONDS, IDLE_MIB, CUDA_POOL, WORK, WORK98, REPO_URL. An environment variable of one of these names with a
# different value makes the launcher refuse (exit 2) before anything runs. The cap, ledger and empty-GPU rule exist only in this launcher (a direct `run_exp100*.py forecast` call has the go-note and freeze checks but not these).
set -uo pipefail
set +x
umask 077
# ---- registered constants (part of the registered launcher hash); the environment may repeat them but never change them
REG_WORK=/lfs/skampere2/0/brando9/exp100
REG_WORK98=/lfs/skampere2/0/brando9/exp98_pilot
REG_REPO_URL=https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals
REG_CAP_SECONDS=7200
REG_IDLE_MIB=1000
REG_CUDA_POOL="0 1 2 3 4 5 6 7"
for kv in "WORK=$REG_WORK" "WORK98=$REG_WORK98" "REPO_URL=$REG_REPO_URL" "CAP_SECONDS=$REG_CAP_SECONDS" "IDLE_MIB=$REG_IDLE_MIB" "CUDA_POOL=$REG_CUDA_POOL"; do
  n="${kv%%=*}"; v="${kv#*=}"
  if [ -n "${!n+x}" ] && [ "${!n}" != "$v" ]; then echo "FAIL[2]: $n is a registered constant ($v); the environment value '${!n}' is refused" >&2; exit 2; fi
done
STAGE="${STAGE:?set STAGE=pilot|primary}"
REG_COMMIT="${REG_COMMIT:?set REG_COMMIT}"
WORK="$REG_WORK"; WORK98="$REG_WORK98"; REPO_URL="$REG_REPO_URL"; CAP_SECONDS="$REG_CAP_SECONDS"; IDLE_MIB="$REG_IDLE_MIB"; CUDA_POOL="$REG_CUDA_POOL"
EXPDIR="experiments/100_confirmatory_h4_xsumfaith_summary_factuality_open_weight_judges_snap_start_19Dec2026"
LEDGER="$WORK/gpu_ledger.tsv"
JUDGES=( "Qwen/Qwen2.5-1.5B-Instruct" "microsoft/Phi-3.5-mini-instruct" "Qwen/Qwen2.5-7B-Instruct" "mistralai/Mistral-7B-Instruct-v0.3"
         "meta-llama/Llama-3.1-8B-Instruct" "google/gemma-3-12b-it" "google/gemma-3-27b-it" )
case "$STAGE" in
  pilot)   NEED=364; INPUTS="$WORK/private/items/items_inputs_pilot.jsonl.gz";    OUT="$WORK/out_pilot";   SCRIPT=run_exp100_pilot.py; EXPECT=d186ed6f079d8d128e911301ece28ffd821ab291a9267c390aa7d6704b5929f0 ;;
  primary) NEED=1494; INPUTS="$WORK/private/items/items_inputs_analysis.jsonl.gz"; OUT="$WORK/out_primary"; SCRIPT=run_exp100.py;       EXPECT=3892a86cc3c40220f617cb010c854f9e93eff845d3487cdf0a1ccfc807b6f86c ;;
  *) echo "FAIL[2]: STAGE must be pilot or primary"; exit 2 ;;
esac
mkdir -p "$WORK" "$OUT"
LOG="$WORK/run_${STAGE}_$(date +%Y%m%d-%H%M%S).log"
exec > >(tee -a "$LOG") 2>&1
echo "== Exp 100 launcher STAGE=$STAGE $(date) host=$(hostname) =="
fail() { echo "FAIL[$1]: $2" >&2; echo "FAILED $1 $2 $(date)" > "$WORK/STATUS_$STAGE"; exit "$1"; }
exec 9>"$WORK/.launch.lock"; flock -n 9 || fail 75 "another Exp 100 launcher owns $WORK"
[ -n "${GO_NOTE_FILE:-}" ] && [ -s "$GO_NOTE_FILE" ] || fail 10 "GO_NOTE_FILE missing"
grep -qi 'sure do them, make progress, go!' "$GO_NOTE_FILE" || fail 10 "go note does not quote Brando's go"
[[ "$REG_COMMIT" =~ ^[0-9a-f]{40}$ ]] || fail 10 "REG_COMMIT must be the full 40-character hash"
grep -q "$REG_COMMIT" "$GO_NOTE_FILE" || fail 10 "go note does not name the registration commit $REG_COMMIT"
printf '%s  %s\n' "$EXPECT" "$INPUTS" | sha256sum -c - || fail 11 "inputs sha256 mismatch"

SRC="$WORK/repo_${REG_COMMIT:0:8}"
if [ ! -d "$SRC/.git" ]; then git clone -q "$REPO_URL" "$SRC" || fail 20 "git clone failed"; fi
( cd "$SRC" && git fetch -q origin 2>/dev/null; git checkout -q --detach "$REG_COMMIT" ) || fail 20 "cannot check out $REG_COMMIT"
[ "$(git -C "$SRC" rev-parse HEAD)" = "$REG_COMMIT" ] || fail 20 "HEAD is not $REG_COMMIT (give the full hash)"
# local edits AND untracked or ignored files (other than __pycache__ and the go note this launcher copies in) are refused: scripts/ is sys.path[0] for the forecasts, a stray module there would shadow a library import
dirty=$(git -C "$SRC" status --porcelain --untracked-files=normal --ignored -- . ":(exclude)$EXPDIR/pilot/GO_100_RUN.txt" | grep -v '__pycache__/' || true)
[ -z "$dirty" ] || fail 20 "checkout has local edits or untracked/ignored files: $(echo "$dirty" | head -5 | tr '\n' ';')"
git -C "$SRC" merge-base --is-ancestor "$REG_COMMIT" origin/main || fail 20 "$REG_COMMIT is not on origin/main: freeze means pushed to main"
git -C "$SRC" show "origin/main:$EXPDIR/REGISTRATION.md" | grep -q "^Freeze commit: \`$REG_COMMIT\`" || fail 20 "origin/main REGISTRATION.md does not record $REG_COMMIT as the freeze commit"
EXP="$SRC/$EXPDIR"; [ -d "$EXP" ] || fail 20 "experiment folder missing"

unset PYTHONPATH PYTHONHOME TORCH_CUDNN_SDPA_ENABLED HF_TOKEN
export PYTHONPATH=/dfs/scratch0/brando9/lib/python3.12/site-packages PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1
PY="$WORK98/venv/bin/python"; [ -x "$PY" ] || fail 31 "no venv at $WORK98/venv"
for c in "${HF_TOKEN_FILE:-}" "$HOME/keys/master_hf_token.txt" "$HOME/.cache/huggingface/token" "/dfs/scratch0/brando9/keys/master_hf_token.txt"; do
  [ -n "$c" ] && [ -s "$c" ] || continue
  export HF_TOKEN; HF_TOKEN="$(tr -d ' \r\n' < "$c")"; echo "token from file $c (value not printed)"; break
done
[ -n "${HF_TOKEN:-}" ] || fail 30 "no Hugging Face token file"
export HF_HOME="$WORK98/hf_cache" HF_HUB_DISABLE_TELEMETRY=1
lib=$("$PY" -I -c 'import sysconfig; print(sysconfig.get_path("purelib"))')/nvidia/cudnn/lib
export LD_LIBRARY_PATH="$lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
"$PY" -I - "$lib" <<'PYEOF' || fail 13 "cuDNN libraries mixed or missing"
import ctypes, pathlib, sys
lib = pathlib.Path(sys.argv[1]).resolve()
ctypes.CDLL(str(lib / "libcudnn_engines_runtime_compiled.so.9"))
maps = pathlib.Path("/proc/self/maps").read_text().splitlines()
graphs = {pathlib.Path(x.split()[-1]).parent for x in maps if "/libcudnn_graph.so" in x}
if graphs != {lib}:
    raise SystemExit("Mixed cuDNN libraries")
print("Runtime engine and graph loaded from the same wheel.")
PYEOF

# registration gate: every registered hash must match the checkout (prompt, pins, protocol, manifest, all code, this launcher), before any model loads
( cd "$EXP" && "$PY" -I - "$0" <<'PYEOF' ) || fail 21 "registration hashes do not match the checkout"
import json, sys, hashlib
sys.path.insert(0, "scripts")
import exp100_pilot_lib as PL
import run_exp100_pilot as RP
bad = RP.registration_problems()
assert not bad, bad
reg = json.load(open("REGISTRATION.json"))
assert reg["launcher_sha256"] == PL.sha256_file("pilot/launch100.sh"), "launcher in the checkout"
if sys.argv[1] and __import__("os").path.isfile(sys.argv[1]):
    assert hashlib.sha256(open(sys.argv[1], "rb").read()).hexdigest() == reg["launcher_sha256"], "the running launcher is not the registered one"
print("registration hashes match")
PYEOF
pipsha() {   # hash of the sorted list of installed distributions as the runtime sees them (same env as the forecasts)
  "$PY" - <<'PYEOF'
import importlib.metadata as m, hashlib
print(hashlib.sha256("\n".join(sorted(f"{d.metadata['Name']}=={d.version}" for d in m.distributions())).encode()).hexdigest())
PYEOF
}
piplist() {   # exact versions of every installed distribution, plus torch and transformers on their own lines (the pilot record of the library versions, F3)
  "$PY" - <<'PYEOF'
import importlib.metadata as m
for d in sorted(f"{d.metadata['Name']}=={d.version}" for d in m.distributions()):
    print(d)
PYEOF
}
PIP_NOW=$(cd "$WORK" && pipsha)
if [ "$STAGE" = "pilot" ]; then
  [ -s "$WORK/pip_versions_sha256.txt" ] || echo "$PIP_NOW" > "$WORK/pip_versions_sha256.txt"
  [ -s "$WORK/pip_versions_pilot.txt" ] || (cd "$WORK" && piplist > "$WORK/pip_versions_pilot.txt")
fi
[ "$(cat "$WORK/pip_versions_sha256.txt" 2>/dev/null)" = "$PIP_NOW" ] || fail 22 "library versions differ from the pilot's (pip_versions_sha256.txt)"
if [ "$STAGE" = "primary" ]; then
  [ -n "${PILOT_RESULTS:-}" ] && [ -s "$PILOT_RESULTS" ] || fail 12 "PILOT_RESULTS missing"
  [ -s "$LEDGER" ] || fail 12 "no pilot ledger $LEDGER: the primary needs the pilot's GPU ledger (and its throughput record)"
  ( cd "$EXP/scripts" && "$PY" -I - "$PILOT_RESULTS" <<'PYEOF' ) || fail 12 "pilot result is not a registered PILOT_PASSED real pilot"
import sys
sys.path.insert(0, ".")   # python -I drops the working directory from sys.path; the scripts folder is the working directory here (Exp 99 hit this bug)
import run_exp100 as R
ok, note = R.load_pilot_status(sys.argv[1])
print(note)
assert ok
PYEOF
fi
NOTE="$EXP/pilot/GO_100_RUN.txt"; cp "$GO_NOTE_FILE" "$NOTE"; trap 'rm -f "$NOTE"' EXIT

pick_gpu() {   # an empty GPU of the pool (memory.used <= IDLE_MIB and no compute process), or nothing
  local i used apps uuid
  for i in $CUDA_POOL; do
    used=$(nvidia-smi -i "$i" --query-gpu=memory.used --format=csv,noheader,nounits 2>/dev/null | tr -d ' ') || continue
    uuid=$(nvidia-smi -i "$i" --query-gpu=uuid --format=csv,noheader 2>/dev/null | tr -d ' ')
    apps=$(nvidia-smi --query-compute-apps=gpu_uuid --format=csv,noheader 2>/dev/null | grep -c "$uuid" || true)
    if [ -n "$used" ] && [ "$used" -le "$IDLE_MIB" ] && [ "${apps:-0}" -eq 0 ]; then echo "$i"; return 0; fi
  done
  return 1
}
used_seconds() {   # [stage]: END rows count their elapsed seconds (process start to exit, model load included); a START with no END is charged to its judge file's last write plus 60 s. Optional stage filter (pilot|primary), default all.
  "$PY" -I - "$LEDGER" "$WORK" "${1:-}" <<'PYEOF'
import sys, os, datetime
ledger, work, only = sys.argv[1:4]
rows = [l.rstrip("\n").split("\t") for l in open(ledger)] if os.path.exists(ledger) else []
rows = [r for r in rows if not only or r[1] == only]
ends = {(r[1], r[2], r[3]) for r in rows if r[0] == "END"}
tot = sum(int(r[5]) for r in rows if r[0] == "END")
for r in rows:
    if r[0] == "START" and (r[1], r[2], r[3]) not in ends:
        f = os.path.join(work, "out_pilot" if r[1] == "pilot" else "out_primary", r[2].replace("/", "__") + ".jsonl")
        t0 = datetime.datetime.fromisoformat(r[3]).timestamp()
        last = os.path.getmtime(f) if os.path.exists(f) else t0
        tot += int(max(last - t0, 0) + 60)
print(tot)
PYEOF
}
if [ "$STAGE" = "primary" ]; then   # throughput projection: the primary runs only if it can finish inside the remaining cap
  pilot_s=$(used_seconds pilot)   # the pilot's ledger seconds: process start to exit, so every judge's model load is included (the in-process elapsed_s excludes the load and only keeps a resumed run's last segment)
  [ "${pilot_s:-0}" -gt 0 ] || fail 16 "no pilot throughput record in the ledger"
  proj=$("$PY" -I - "$pilot_s" <<'PYEOF'
import sys
t = int(sys.argv[1])
print(int(t * 1494 / 364 * 1.10))   # pilot ledger seconds (loads included) scaled by items, plus a 10% margin; the 7 loads are scaled too, which is conservative
PYEOF
  ) || fail 16 "cannot project the primary time"
  rem=$(( CAP_SECONDS - $(used_seconds) ))
  echo "throughput projection: primary needs about ${proj} s, remaining cap ${rem} s"
  [ "$proj" -le "$rem" ] || fail 16 "projected primary time ${proj} s exceeds the remaining cap ${rem} s: the primary is not run, verdict INCONCLUSIVE"
fi

cd "$EXP" || fail 20 "cannot cd"
for j in "${JUDGES[@]}"; do
  WAIT_START=$(date +%s)
  f="$OUT/$(echo "$j" | sed 's#/#__#g').jsonl"
  have=$( [ -f "$f" ] && wc -l < "$f" || echo 0 )
  if [ "$have" -eq "$NEED" ]; then echo "== $j already complete ($have)"; continue; fi
  while true; do   # polling only: nothing is held on any GPU while waiting
    g=$(pick_gpu) && break
    [ $(( $(date +%s) - WAIT_START )) -lt 21600 ] || fail 14 "no empty GPU for 6 hours of waiting; partial forecasts kept"
    echo "no empty GPU at $(date); polling again in 120 s"; sleep 120
  done
  used=$(used_seconds); left=$(( CAP_SECONDS - used ))
  [ "$left" -gt 900 ] || fail 15 "2 GPU-hour cap reached (used ${used} s): the verdict is INCONCLUSIVE, no overage"
  hours=$("$PY" -I -c "print(round(($left-600)/3600.0, 3))")   # 600 s reserved for model load, which the in-process clock does not count; the hard timeout below is the remainder minus 60 s
  echo "== judge $j on GPU $g $(date) (have $have of $NEED; used ${used} s of $CAP_SECONDS; clock budget ${hours} h; hard timeout $(( left - 60 )) s + at most 30 s kill grace)"
  t0=$(date +%s); tstart=$(date -Is)
  printf 'START\t%s\t%s\t%s\n' "$STAGE" "$j" "$tstart" >> "$LEDGER"
  CUDA_VISIBLE_DEVICES="$g" timeout -k 30 "$(( left - 60 ))" "$PY" scripts/$SCRIPT forecast --inputs "$INPUTS" --out "$OUT" --judge "$j" --registration-commit "$REG_COMMIT" \
      $( [ "$STAGE" = primary ] && echo "--pilot-results $PILOT_RESULTS" ) --device-map cuda:0 --deadline-hours "$hours"
  rc=$?
  printf 'END\t%s\t%s\t%s\t%s\t%s\n' "$STAGE" "$j" "$tstart" "$(date -Is)" "$(( $(date +%s) - t0 ))" >> "$LEDGER"
  [ "$rc" -eq 0 ] || fail 62 "judge $j exited $rc (4 = clock cap, 124 = hard timeout); partial forecasts kept, resumable, no judge replaced"
  n=$(wc -l < "$f"); [ "$n" -eq "$NEED" ] || fail 63 "judge $j has $n forecasts, expected $NEED"
  echo "== judge $j complete ($n) $(date)"
done
( cd "$OUT" && sha256sum *.jsonl forecast_status_*.json ) > "$WORK/OUT_SHA256SUMS_$STAGE.txt"
echo "FORECASTS COMPLETE STAGE=$STAGE (7 x $NEED) $(date)" | tee "$WORK/STATUS_$STAGE"
