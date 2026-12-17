#!/usr/bin/env bash
# Run beside the existing pilot workspace. Keep launch_pilot.sh and the registered checkout intact.
set -euo pipefail
umask 077
: "${WORK:?set WORK to the existing pilot workspace}" "${CUDA_VISIBLE_DEVICES:?one empty GPU required}"
[[ "$CUDA_VISIBLE_DEVICES" =~ ^[0-9]+$ && "$WORK" = /* ]] || exit 2
cd "$WORK"
exec 9>"$WORK/.pilot-recover.lock"
flock -n 9 || { echo 'Another recovery owns this pilot.' >&2; exit 75; }
for job in jobs/job-*; do
    [[ ! -d "$job" || -s "$job/exit" ]] || { echo "Unfinished job $job" >&2; exit 75; }
done
if pgrep -u "$(id -u)" -f '(^|[ /])(launch_pilot[.]sh|run_exp98_pilot[.]py|run98_fix[.]sh)( |$)' >/dev/null; then
    echo 'Pilot process already present.' >&2
    exit 75
fi
unset PYTHONPATH PYTHONHOME TORCH_CUDNN_SDPA_ENABLED HF_TOKEN
# This SNAP venv obtains typing_extensions from the shared Python directory.
# Do not inherit the failed launcher's sitecustomize hook or an empty path entry.
export PYTHONPATH=/dfs/scratch0/brando9/lib/python3.12/site-packages
export PYTHONNOUSERSITE=1
export MODE=pilot CODE_COMMIT=82de36696d3ee2a998145ce018542406b6f2a11e
export REG_COMMIT="$CODE_COMMIT" GO_NOTE_FILE="$WORK/go_note.txt"
export EXPECT_INPUTS_SHA256=1865fdc3137c9760d8ece60d05a0ec4d289834f01eae7ae91cd4f871d2e4c71c
export INPUTS="$WORK/items_inputs_pilot.jsonl.gz" PY="$WORK/venv/bin/python"
printf '%s  %s\n' "$EXPECT_INPUTS_SHA256" "$INPUTS" \
    d62975a9ca668a5a5d441aed014a6f4dcd7f159df54d03ba8b05dfa5faf12218 launch_pilot.sh | sha256sum -c -
[[ "$(git -C repo_82de3669 rev-parse HEAD)" == "$CODE_COMMIT" ]]
src=repo_82de3669/experiments/98_confirmatory_h4_model_output_grading_sets_open_weight_judges_snap_start_14Dec2026
note="$src/pilot/GO_98_RUN.txt"
if [[ -e "$note" ]]; then
    # A failed launch leaves this private copy behind. Never move a different operator's note.
    [[ -f "$note" && ! -L "$note" ]] && cmp -s "$note" "$GO_NOTE_FILE" || exit 10
    mv "$note" "$(mktemp "$WORK/previous-go.XXXXXXXX")"
fi
lib=$("$PY" -I -c 'import sysconfig; print(sysconfig.get_path("purelib"))')/nvidia/cudnn/lib
export LD_LIBRARY_PATH="$lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
"$PY" -I - "$lib" <<'PY'
import ctypes
import pathlib
import sys
lib = pathlib.Path(sys.argv[1]).resolve()
ctypes.CDLL(str(lib / "libcudnn_engines_runtime_compiled.so.9"))
maps = pathlib.Path("/proc/self/maps").read_text().splitlines()
graphs = {pathlib.Path(x.split()[-1]).parent for x in maps if "/libcudnn_graph.so" in x}
if graphs != {lib}:
    raise SystemExit("Mixed cuDNN libraries")
print("Runtime engine and graph loaded from the same wheel.")
PY
# Bound the entire remaining pilot, including downloads. Do not reset after a stop.
: "${REMAINING_SECONDS:?supply the remaining cumulative pilot budget}"
[[ "$REMAINING_SECONDS" =~ ^[1-9][0-9]*$ && "$REMAINING_SECONDS" -le 10800 ]] || exit 2
exec timeout -k 30 "$REMAINING_SECONDS" bash launch_pilot.sh
