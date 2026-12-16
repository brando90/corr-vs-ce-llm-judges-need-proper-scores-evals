#!/usr/bin/env bash
# Exp 98 PILOT: single self-contained launcher for the GPU host (SNAP skampere), meant for ssh_launch.
# Prepared 15 Dec 2026. NOT RUN. A real run starts only on Brando's own words "go 98 run".
#
# What it does, in order (every step fails loudly with "FAIL[<code>]: ..." and a "who resolves it" line, and writes results.md):
#   1  checks inputs (go note, pinned commit, items file hash, GPU idle and approved, disk)
#   2  clones the repo (https) at the pinned commit
#   3  finds the Hugging Face token (never printed) and checks it, plus access to the 3 gated models at their pinned revisions (no weights)
#   4  sets up a Python env (unless PY is given)
#   5  runs tests + synthetic dry run, tokenizer preflight, then (MODE=baseline|pilot) the forecasts, logging to a results dir
#   6  writes results.md (run facts, token/license checks, per-judge forecast status, file hashes, next step)
# It never creates the go note, never prints a token, never touches another user's processes, never calls a paid API.
# The human vote counts are NOT used here: analysis (RPS, CE, TVD, Spearman, Pearson, dominance gate) runs later on a CPU box.
#
# Usage (on the GPU host):   MODE=<selftest|check|preflight|baseline|pilot> bash launch_pilot.sh
#   selftest  : no network, no GPU, no model: clones from REPO_URL, tests + dry run only (use locally with REPO_URL=<local path>)
#   check     : token + gated-model access + GPU idle + disk, nothing else (read-only; the first thing to run)
#   preflight : check + env + tokenizer preflight (no weights)
#   baseline  : preflight + 20-task slice with Qwen2.5-1.5B (<= 5 min on one empty GPU), written to out/preflight
#   pilot     : preflight + all 7 judges x 880 items (resumable: rerun the same command to continue)
#
# Required env (pilot/baseline/preflight):
#   GO_NOTE_FILE            file quoting Brando's own words "go 98 run" and the time (the runner refuses real models without it)
#   CUDA_VISIBLE_DEVICES    the approved EMPTY device index (two only for gemma-3-27b if one is too small)
#   EXPECT_INPUTS_SHA256    sha256 of items_inputs_pilot.jsonl.gz (printed by build-items on the CPU box)
#   INPUTS                  path of items_inputs_pilot.jsonl.gz on this host (default $WORK/items_inputs_pilot.jsonl.gz; copy it up with ssh_copy)
# Optional env: MIN_FREE_GB (default 170), WORK (default /lfs/skampere2/0/brando9/exp98_pilot), CODE_COMMIT, REG_COMMIT, REPO_URL, PY, HF_TOKEN_FILE, IDLE_MIB,
#   ALLOW_DRAFT=1 (permit preflight/baseline while pins/prompts are NOT frozen; never for MODE=pilot), GEMMA27_TWO_GPUS=1, SKIP_PIP=1
set -uo pipefail
set +x                                    # never trace: it would echo the token
umask 077

MODE="${MODE:-check}"
REPO_URL="${REPO_URL:-https://github.com/brando90/judges-dont-need-psychometrics-or-corr}"
CODE_COMMIT="${CODE_COMMIT:-21edce22c673d769ba1bf0d76b095583b28f3951}"   # package commit; the registration commit replaces it after the freeze
REG_COMMIT="${REG_COMMIT:-$CODE_COMMIT}"
WORK="${WORK:-/lfs/skampere2/0/brando9/exp98_pilot}"
STAMP="$(date +%Y%m%d-%H%M%S)"
RESULTS="${RESULTS:-$WORK/results/${STAMP}_${MODE}}"
OUT="$WORK/out"
INPUTS="${INPUTS:-$WORK/items_inputs_pilot.jsonl.gz}"
IDLE_MIB="${IDLE_MIB:-1000}"
EXPDIR_NAME="experiments/98_confirmatory_h4_model_output_grading_sets_open_weight_judges_snap_start_14Dec2026"
GATED=( "meta-llama/Llama-3.1-8B-Instruct" "google/gemma-3-12b-it" "google/gemma-3-27b-it" )
JUDGES=( "Qwen/Qwen2.5-1.5B-Instruct" "microsoft/Phi-3.5-mini-instruct" "Qwen/Qwen2.5-7B-Instruct" "mistralai/Mistral-7B-Instruct-v0.3"
         "meta-llama/Llama-3.1-8B-Instruct" "google/gemma-3-12b-it" "google/gemma-3-27b-it" )   # same seven as PROTOCOL section 5

case "$MODE" in selftest|check|preflight|baseline|pilot) ;; *) echo "FAIL[2]: unknown MODE=$MODE (selftest|check|preflight|baseline|pilot)"; exit 2 ;; esac
mkdir -p "$RESULTS" || { echo "FAIL[2]: cannot create results dir $RESULTS"; exit 2; }
LOG="$RESULTS/run.log"
exec > >(tee -a "$LOG") 2>&1

STATUS="RUNNING"; FAILMSG=""; HFUSER="not checked"; TOKEN_SRC="not checked"; GATED_RESULT="not checked"; GPU_NOTE="not checked"
PREFLIGHT_NOTE="not run"; TESTS_NOTE="not run"; REAL_HEAD="not cloned"; INPUTS_NOTE="not checked"

write_results() {   # results.md-style summary; safe to call on any exit path. Contains no secret.
  local f="$RESULTS/results.md"
  {
    echo "# Exp 98 pilot launch summary ($MODE), $(date '+%Y-%m-%d %H:%M:%S %Z')"
    echo
    echo "**Status: $STATUS**${FAILMSG:+ ($FAILMSG)}"
    echo
    echo "| Item | Value |"; echo "|---|---|"
    echo "| Host | $(hostname) |"
    echo "| Code commit (checked out) | $REAL_HEAD |"
    echo "| Registration commit passed to the runner | $REG_COMMIT |"
    echo "| Go note | ${GO_NOTE_FILE:-none} |"
    echo "| Hugging Face token | source: $TOKEN_SRC; whoami: $HFUSER |"
    echo "| Gated-model access (7 judges incl. the 3 gated, pinned revisions, config file only) | $GATED_RESULT |"
    echo "| GPU | $GPU_NOTE (CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-unset}) |"
    echo "| Inputs file | $INPUTS_NOTE |"
    echo "| Tests and dry run | $TESTS_NOTE |"
    echo "| Tokenizer preflight | $PREFLIGHT_NOTE |"
    echo "| Log | $LOG |"
    echo
    if [ -n "${PYBIN:-}" ] && [ -d "$OUT" ]; then
      echo "## Forecast status per judge (from forecast_status_*.json; elapsed_s and peak_gpu_mem_gb are measured, replacing the 0.6 GPU-hour estimate)"
      "$PYBIN" - "$OUT" <<'PYEOF' 2>/dev/null || echo "(no status files yet)"
import json, glob, os, sys
rows = []
for d in (sys.argv[1], os.path.join(sys.argv[1], "preflight")):
    for fn in sorted(glob.glob(os.path.join(d, "forecast_status_*.json"))):
        s = json.load(open(fn))
        n = sum(v.get("n_done", v.get("n", 0)) if isinstance(v, dict) else 0 for v in s.get("per_set", {}).values())
        rows.append((os.path.relpath(fn, sys.argv[1]), s.get("judge"), s.get("elapsed_s"), s.get("peak_gpu_mem_gb"), s.get("stopped"), n))
print("| status file | judge | elapsed_s | peak_gpu_mem_gb | stopped | items done this process |"); print("|---|---|---|---|---|---|")
for r in rows: print("| " + " | ".join(str(x) for x in r) + " |")
if not rows: raise SystemExit(1)
tot = sum(r[2] or 0 for r in rows if not r[0].startswith("preflight"))
print(f"\nTotal measured forecast seconds (real run only): {round(tot,1)} (= {round(tot/3600,2)} GPU-hours)")
PYEOF
      echo
      echo "## Output files (sha256)"
      ( cd "$OUT" && find . -maxdepth 2 -type f \( -name '*.jsonl' -o -name '*.json' \) -print0 | sort -z | xargs -0 -r sha256sum ) | sed 's/^/    /'
      echo
    fi
    echo "## Next step"
    case "$STATUS" in
      PASSED) echo "Copy $OUT/*.jsonl (forecasts only, no human counts) back to the CPU box, then run LAUNCH_COMMANDS_PILOT.sh analyze there (reads the human counts and applies the elicitation gate and the 90% dominance gate). Decision is one of PILOT_PASSED_non_dominant_on_all_three_sets, INCONCLUSIVE_dominant_pool, INCONCLUSIVE_readiness_failure. This launcher decides nothing about H4." ;;
      *) echo "Run did not complete: fix the failure above and rerun the same command (forecasts are resumable)." ;;
    esac
  } > "$f"
}

die() {   # die <code> <message> <who/what resolves it>
  STATUS="FAILED"; FAILMSG="$2"
  echo "FAIL[$1]: $2" >&2
  echo "      resolved by: $3" >&2
  write_results
  echo "FAILED. Summary written to $RESULTS/results.md" >&2
  exit "$1"
}
trap 'rc=$?; if [ "$STATUS" = "RUNNING" ]; then STATUS="FAILED"; FAILMSG="unexpected error (exit $rc), see $LOG"; write_results; echo "FAIL[$rc]: unexpected error, see $LOG" >&2; fi' EXIT

echo "== Exp 98 pilot launcher: MODE=$MODE host=$(hostname) $(date) =="

# ------------------------------------------------------------------ 1 checks that need no network
if [ "$MODE" != "selftest" ]; then
  [ -n "${GO_NOTE_FILE:-}" ] && [ -s "$GO_NOTE_FILE" ] || die 10 "GO_NOTE_FILE missing or empty: no go note quoting Brando's words \"go 98 run\"" "Brando saying \"go 98 run\"; then ub9sc writes the note quoting his words and time (this script never creates it)"
  grep -qi 'go 98 run' "$GO_NOTE_FILE" || die 10 "GO_NOTE_FILE does not quote \"go 98 run\"" "ub9sc: write the note with Brando's exact words and time"
  [ -n "${EXPECT_INPUTS_SHA256:-}" ] || die 11 "EXPECT_INPUTS_SHA256 not set" "ub9sc: take it from items_report.json (inputs_sha256) written by build-items on the CPU box"
  [ -s "$INPUTS" ] || die 11 "inputs file not found: $INPUTS" "ub9sc: build items on the CPU box (build-items) and ssh_copy items_inputs_pilot.jsonl.gz here (inputs only, never the human counts)"
  GOT="$(sha256sum "$INPUTS" | cut -d' ' -f1)"
  [ "$GOT" = "$EXPECT_INPUTS_SHA256" ] || die 11 "inputs sha256 mismatch (got $GOT)" "ub9sc: recopy the file or rebuild it from the frozen raw releases"
  INPUTS_NOTE="$INPUTS sha256 verified ($GOT)"
  command -v nvidia-smi >/dev/null 2>&1 || die 12 "nvidia-smi not found: this is not a GPU host" "ub9sc: run on a SNAP skampere GPU node"
  [ -n "${CUDA_VISIBLE_DEVICES:-}" ] || die 12 "CUDA_VISIBLE_DEVICES unset: no approved device" "Brando's per-device allocation approval, then set CUDA_VISIBLE_DEVICES to the approved empty index"
  case "$CUDA_VISIBLE_DEVICES" in *[!0-9,]*) die 12 "CUDA_VISIBLE_DEVICES must be numeric indices, got '$CUDA_VISIBLE_DEVICES'" "ub9sc" ;; esac
  GPU_NOTE=""
  IFS=',' read -r -a IDX <<< "$CUDA_VISIBLE_DEVICES"
  NDEV="${#IDX[@]}"; MINMEM=999999
  for i in "${IDX[@]}"; do
    LINE="$(nvidia-smi -i "$i" --query-gpu=index,uuid,name,memory.used,memory.total --format=csv,noheader,nounits 2>/dev/null)" || die 12 "nvidia-smi cannot see device $i" "ub9sc: pick an existing index"
    UUID="$(echo "$LINE" | cut -d, -f2 | tr -d ' ')"; USED="$(echo "$LINE" | cut -d, -f4 | tr -d ' ')"; TOT="$(echo "$LINE" | cut -d, -f5 | tr -d ' ')"
    APPS="$(nvidia-smi --query-compute-apps=gpu_uuid,pid,used_memory --format=csv,noheader,nounits 2>/dev/null | grep -c "$UUID" || true)"
    if [ "$USED" -gt "$IDLE_MIB" ] || [ "${APPS:-0}" -gt 0 ]; then
      die 13 "GPU $i is not empty (memory.used ${USED} MiB, ${APPS} compute process(es)); SNAP rule: empty devices only" "wait for an empty GPU or ask Brando for another device; never kill another user's job"
    fi
    [ "$TOT" -lt "$MINMEM" ] && MINMEM="$TOT"
    GPU_NOTE="$GPU_NOTE [$i: $(echo "$LINE" | cut -d, -f3 | sed 's/^ //'), ${TOT} MiB, ${USED} MiB used, 0 procs]"
  done
  if [ "$MODE" != "check" ] && [ "$NDEV" -eq 1 ] && [ "$MINMEM" -lt 70000 ]; then
    echo "WARN: device has ${MINMEM} MiB; gemma-3-27b-it (about 55 GB in bf16, 16k context) needs about 70 GB: it will be skipped unless two approved devices (GEMMA27_TWO_GPUS=1) are visible."
  fi
  mkdir -p "$WORK" || die 14 "cannot create WORK=$WORK" "ub9sc: choose a writable path under /lfs/<host>/0/brando9/"
  AVAIL_GB="$(df -P -BG "$WORK" | awk 'NR==2{gsub("G","",$4); print $4}')"
  [ "${AVAIL_GB:-0}" -ge "${MIN_FREE_GB:-170}" ] || die 14 "only ${AVAIL_GB:-?} GB free under $WORK; the 7 judges need about 135 GB of weights plus slack" "ub9sc: free space or set WORK on another /lfs disk (not by deleting other users' files)"
fi

# ------------------------------------------------------------------ 2 clone at the pinned commit
SRC="$WORK/repo_${CODE_COMMIT:0:8}"
if [ ! -d "$SRC/.git" ]; then
  mkdir -p "$WORK"; git clone -q "$REPO_URL" "$SRC" || die 20 "git clone failed from $REPO_URL" "ub9sc: check network/proxy on the host; the repo is public"
fi
( cd "$SRC" && git fetch -q origin 2>/dev/null || true; git checkout -q --detach "$CODE_COMMIT" ) || die 20 "cannot check out $CODE_COMMIT" "ub9sc: confirm the commit is on main"
REAL_HEAD="$(git -C "$SRC" rev-parse HEAD)"
case "$REAL_HEAD" in "$CODE_COMMIT"*) ;; *) die 20 "HEAD $REAL_HEAD != pinned $CODE_COMMIT" "ub9sc" ;; esac
EXP="$SRC/$EXPDIR_NAME"; [ -d "$EXP" ] || die 20 "experiment folder missing at $REAL_HEAD" "ub9sc"
[ -z "$(git -C "$SRC" status --porcelain --untracked-files=no)" ] || die 20 "clone has local edits" "ub9sc: delete $SRC and rerun"
echo "checked out $REAL_HEAD"

# ------------------------------------------------------------------ 2b frozen prompts and pins (registration gate)
PINS_FROZEN="$(python3 -c "import json,sys;print(json.load(open(sys.argv[1])).get('frozen'))" "$EXP/pilot/model_pins.json" 2>/dev/null || echo unknown)"
PROMPT_FROZEN=yes; grep -q 'NOT FROZEN' "$EXP/scripts/exp98_pilot_lib.py" && PROMPT_FROZEN=no
echo "model_pins.json frozen=$PINS_FROZEN; prompts frozen=$PROMPT_FROZEN"
if [ "$MODE" != "selftest" ] && { [ "$PINS_FROZEN" != "True" ] || [ "$PROMPT_FROZEN" != "yes" ]; }; then
  if [ "$MODE" = "pilot" ] || [ "${ALLOW_DRAFT:-0}" != "1" ]; then
    die 21 "prompts and/or model pins are NOT frozen (pins frozen=$PINS_FROZEN, prompts frozen=$PROMPT_FROZEN) at $REAL_HEAD" "Brando's approval of the prompt wording and pins, then ONE registration commit (protocol, manifest, code, prompts, pins, frozen=true) on main; rerun with CODE_COMMIT=REG_COMMIT=<that hash>. ALLOW_DRAFT=1 only permits MODE=preflight/baseline as a non-registered smoke"
  fi
  echo "WARN: ALLOW_DRAFT=1: this $MODE is a NON-REGISTERED smoke on draft prompts/pins; its outputs must not be used as pilot forecasts."
fi
if [ "$MODE" = "pilot" ]; then
  case "$REG_COMMIT" in "$REAL_HEAD"*|"${REAL_HEAD:0:7}"*) ;; *) die 21 "REG_COMMIT $REG_COMMIT is not the checked-out commit $REAL_HEAD" "ub9sc: run the pilot from the registration commit itself" ;; esac
fi

# ------------------------------------------------------------------ 3 Hugging Face token and gated-model access
find_token() {   # sets TOKEN_SRC; exports HF_TOKEN. Never prints the value.
  if [ -n "${HF_TOKEN:-}" ]; then TOKEN_SRC="env HF_TOKEN (already set)"; return 0; fi
  local c
  for c in "${HF_TOKEN_FILE:-}" "$HOME/.cache/huggingface/token" "$HOME/.huggingface/token" "$HOME/keys/master_hf_token.txt" "/dfs/scratch0/brando9/keys/master_hf_token.txt"; do
    [ -n "$c" ] && [ -s "$c" ] || continue
    export HF_TOKEN; HF_TOKEN="$(tr -d ' \r\n' < "$c")"; TOKEN_SRC="file $c"; return 0
  done
  return 1
}
PYBIN="${PY:-}"
if [ "$MODE" != "selftest" ]; then
  find_token || die 30 "no Hugging Face token found (looked at HF_TOKEN, HF_TOKEN_FILE, ~/.cache/huggingface/token, ~/.huggingface/token, ~/keys/master_hf_token.txt, /dfs/scratch0/brando9/keys/master_hf_token.txt)" "Brando: provide the token for the 3 gated models (his 1Password is not reachable by ub9sc), or ub9sc confirms ~/keys/master_hf_token.txt exists on the host over an authorized connection; place it at ~/.cache/huggingface/token with chmod 600"
  export HF_HOME="$WORK/hf_cache"; export HF_HUB_DISABLE_TELEMETRY=1; mkdir -p "$HF_HOME"
  # token check needs huggingface_hub: use PY if given, else the env made in step 4 (created now if absent)
  if [ -z "$PYBIN" ]; then
    VENV="$WORK/venv"
    if [ ! -x "$VENV/bin/python" ]; then
      [ "${SKIP_PIP:-0}" = "1" ] && die 31 "no env and SKIP_PIP=1" "ub9sc: set PY to an env with torch, transformers>=4.56, numpy, scipy, pandas, pyarrow, pytest, accelerate"
      python3 -m venv "$VENV" || die 31 "python3 -m venv failed" "ub9sc: use an existing env via PY=..."
      "$VENV/bin/pip" install -q --upgrade pip && "$VENV/bin/pip" install -q torch "transformers>=4.56" accelerate huggingface_hub numpy scipy pandas pyarrow pytest || die 31 "pip install failed (network/proxy or disk)" "ub9sc: check the host's pip access; library versions are recorded below but NOT pinned by the repo"
    fi
    PYBIN="$VENV/bin/python"
  fi
  "$PYBIN" -m pip freeze 2>/dev/null | grep -i -E '^(torch|transformers|accelerate|huggingface[-_]hub|numpy|scipy|pandas|pyarrow|tokenizers|safetensors)==' > "$RESULTS/pip_versions.txt" || true
  "$PYBIN" - <<'PYEOF' || die 31 "env check failed (torch/transformers/huggingface_hub import, CUDA, or transformers < 4.56)" "ub9sc: fix the env (see run.log)"
import sys
import torch, transformers, huggingface_hub
from packaging.version import Version
assert Version(transformers.__version__.split("+")[0]) >= Version("4.56"), f"transformers {transformers.__version__} < 4.56 (dtype= keyword)"
assert torch.cuda.is_available(), "torch.cuda not available"
print("env ok: torch", torch.__version__, "transformers", transformers.__version__, "hub", huggingface_hub.__version__, "cuda devices visible", torch.cuda.device_count())
PYEOF
  PINS="$EXP/pilot/model_pins.json"
  GATED_JSON="$(printf '%s\n' "${JUDGES[@]}")"   # all seven (3 are gated: Llama, Gemma x2; the other four are checked too, e.g. in case Mistral turns out gated)
  GATED_RESULT="$(RESULTS_HF_USER="$RESULTS/hf_user.txt" GATED_LIST="$GATED_JSON" "$PYBIN" - "$PINS" <<'PYEOF'
import json, os, sys
from huggingface_hub import HfApi, hf_hub_url, get_hf_file_metadata
from huggingface_hub.utils import GatedRepoError, HfHubHTTPError, RepositoryNotFoundError
tok = os.environ["HF_TOKEN"]
pins = {j["model_id"]: j["revision"] for j in json.load(open(sys.argv[1]))["judges"]}
try:
    who = HfApi().whoami(token=tok)
except HfHubHTTPError as e:
    print("TOKEN_REJECTED_HTTP_" + str(getattr(e.response, "status_code", "?"))); sys.exit(3)
except Exception as e:
    print("HUB_UNREACHABLE: " + type(e).__name__); sys.exit(5)
open(os.environ["RESULTS_HF_USER"], "w").write(who.get("name", "?"))
res, bad = [], 0
for m in os.environ["GATED_LIST"].split():
    try:
        get_hf_file_metadata(hf_hub_url(m, "config.json", revision=pins[m]), token=tok)
        res.append(f"{m}@{pins[m][:8]}: OK")
    except GatedRepoError:
        res.append(f"{m}: LICENSE_NOT_ACCEPTED"); bad += 1
    except RepositoryNotFoundError:
        res.append(f"{m}: NOT_FOUND_OR_NO_ACCESS"); bad += 1
    except HfHubHTTPError as e:
        res.append(f"{m}: HTTP_{getattr(e.response, 'status_code', '?')}"); bad += 1
    except Exception as e:
        res.append(f"{m}: {type(e).__name__}"); bad += 1
print("; ".join(res)); sys.exit(4 if bad else 0)
PYEOF
  )"; RC=$?
  HFUSER="$(cat "$RESULTS/hf_user.txt" 2>/dev/null || echo unknown)"
  echo "gated-model check: $GATED_RESULT (rc=$RC)"
  [ "$RC" -ne 3 ] || die 32 "Hugging Face token found ($TOKEN_SRC) but REJECTED by the Hub" "Brando: a fresh token (read scope) for the account that accepted the licenses"
  [ "$RC" -ne 5 ] || die 34 "cannot reach huggingface.co from this host: $GATED_RESULT" "ub9sc: check the host's outbound network/proxy; rerun"
  [ "$RC" -eq 0 ] || die 33 "gated-model access missing: $GATED_RESULT" "Brando, logged in as the token's account, accepts the Llama 3.1 community license (meta-llama/Llama-3.1-8B-Instruct) and the Gemma terms (google/gemma-3-12b-it, google/gemma-3-27b-it) on huggingface.co (plus any other model flagged above, e.g. Mistral); approval can take minutes (Gemma) to hours (Meta)"
  echo "token ok ($TOKEN_SRC), user $HFUSER, all 7 judges reachable at pinned revisions"
fi
[ "$MODE" = "check" ] && { STATUS="PASSED"; write_results; echo "CHECK PASSED. $RESULTS/results.md"; exit 0; }

# ------------------------------------------------------------------ 4/5 tests, dry run, preflight, forecasts
if [ "$MODE" = "selftest" ]; then
  [ -n "$PYBIN" ] || die 31 "selftest needs PY=<python with numpy scipy pandas pyarrow pytest>" "ub9sc"
fi
cd "$EXP" || die 20 "cannot cd $EXP" "ub9sc"
export PYTHONDONTWRITEBYTECODE=1
if "$PYBIN" -m pytest -q tests -p no:cacheprovider > "$RESULTS/pytest.log" 2>&1 && "$PYBIN" scripts/run_exp98_pilot.py dry-run --out "$RESULTS/dry_run" > "$RESULTS/dry_run.log" 2>&1 && grep -q 'DRY-RUN OK' "$RESULTS/dry_run.log"; then
  TESTS_NOTE="pytest passed ($(tail -1 "$RESULTS/pytest.log")); synthetic dry run OK"
else
  TESTS_NOTE="FAILED (see $RESULTS/pytest.log, dry_run.log)"; die 40 "tests or synthetic dry run failed at $REAL_HEAD" "ub9sc: do not run real models on a failing package"
fi
echo "$TESTS_NOTE"
if [ "$MODE" = "selftest" ]; then STATUS="PASSED"; write_results; echo "SELFTEST PASSED. $RESULTS/results.md"; exit 0; fi

mkdir -p "$OUT"
cp "$GO_NOTE_FILE" "$EXP/pilot/GO_98_RUN.txt"            # the operator's note, copied verbatim; untracked, never committed
HF_JOBS=( "$PYBIN" scripts/run_exp98_pilot.py )
"${HF_JOBS[@]}" preflight --inputs "$INPUTS" --out "$OUT"; PRC=$?
if [ "$PRC" -eq 0 ]; then PREFLIGHT_NOTE="all 7 tokenizers pass (label tokens present, longest prompt under 16,384)"; else PREFLIGHT_NOTE="FAILED rc=$PRC (see $OUT/preflight_tokenizers.json)"; fi
[ "$PRC" -eq 0 ] || die 50 "tokenizer preflight failed (a label has no token or a prompt exceeds the cap): INCONCLUSIVE readiness failure per protocol, no judge replaced" "Brando/ub9sc: protocol stop rule; do not truncate or drop a judge"
echo "$PREFLIGHT_NOTE"
[ "$MODE" = "preflight" ] && { STATUS="PASSED"; write_results; echo "PREFLIGHT PASSED. $RESULTS/results.md"; exit 0; }

if [ "$MODE" = "baseline" ]; then
  "${HF_JOBS[@]}" forecast --inputs "$INPUTS" --out "$OUT" --judge "Qwen/Qwen2.5-1.5B-Instruct" --registration-commit "$REG_COMMIT" --limit 20 --deadline-hours 0.1 \
    || die 60 "baseline forecast failed (exit $?)" "ub9sc: read $LOG; fix before the full pilot"
  STATUS="PASSED"; write_results; echo "BASELINE PASSED. Read elapsed_s in $OUT/preflight/forecast_status_*.json, then run MODE=pilot."; exit 0
fi

# MODE=pilot: seven judges, one at a time, resumable
for j in "${JUDGES[@]}"; do
  dm="cuda:0"
  if [ "$j" = "google/gemma-3-27b-it" ]; then
    if [ "${GEMMA27_TWO_GPUS:-0}" = "1" ] && [ "$NDEV" -ge 2 ]; then dm="auto"
    elif [ "$MINMEM" -lt 70000 ]; then die 61 "gemma-3-27b-it needs about 70 GB on one device (have ${MINMEM} MiB) and GEMMA27_TWO_GPUS is not set with two approved devices" "Brando: per-device allocation approval for a second empty GPU, or a larger empty device"; fi
  fi
  echo "== judge $j (device-map $dm) $(date) =="
  "${HF_JOBS[@]}" forecast --inputs "$INPUTS" --out "$OUT" --judge "$j" --registration-commit "$REG_COMMIT" --device-map "$dm"
  rc=$?
  [ "$rc" -eq 0 ] || die 62 "judge $j exited $rc (4 = 3-hour clock or token cap; other = load/runtime failure); stop rule: partial forecasts kept, resumable, no judge replaced or dropped" "ub9sc reports INCONCLUSIVE readiness failure to Brando; rerun the same command to resume if the cause is transient (GPU busy, network)"
done
# row counts per judge must equal 880
for j in "${JUDGES[@]}"; do
  n="$(wc -l < "$OUT/$(echo "$j" | sed 's#/#__#g').jsonl" 2>/dev/null || echo 0)"
  [ "$n" -eq 880 ] || die 63 "judge $j has $n forecasts, expected 880" "ub9sc: rerun to resume"
done
rm -f "$EXP/pilot/GO_98_RUN.txt"
STATUS="PASSED"; write_results
echo "PILOT FORECASTS COMPLETE (7 x 880). Summary: $RESULTS/results.md. Idle-hold rule: no process of mine remains on the GPU."
