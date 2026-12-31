#!/usr/bin/env bash
# One prechecked device per invocation. Arguments are device, roster
# index, Python executable, input, output folder and one or more caches.
set -euo pipefail
unset PYTHONPATH
gpu=$1
index=$2
python_bin=$3
shift 3
export CUDA_VISIBLE_DEVICES="$gpu" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 TOKENIZERS_PARALLELISM=false
export PYTHONDONTWRITEBYTECODE=1
child=''
cleanup() {
    if [[ -n "$child" ]] && kill -0 "$child" 2>/dev/null; then
        kill -TERM "$child" 2>/dev/null || true
        wait "$child" || true
    fi
    nvidia-smi -i "$gpu" --query-gpu=index,memory.used,utilization.gpu --format=csv
    date -u
}
trap cleanup EXIT
trap 'exit 130' HUP INT TERM
date -u
used=$(nvidia-smi -i "$gpu" --query-gpu=memory.used --format=csv,noheader,nounits)
[[ "$used" -lt 20 ]] || { echo 'Device occupied'; exit 1; }
timeout -k 20s 1850s "$python_bin" -u "$(dirname "$0")/forecast.py" "$index" "$@" &
child=$!
wait "$child"
child=''
