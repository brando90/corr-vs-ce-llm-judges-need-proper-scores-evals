#!/usr/bin/env bash
# Run on the preflighted host with device IDs given in roster order.
set -euo pipefail
umask 077
stage=$1
python_bin=$2
shift 2
[[ "$stage" =~ ^(pilot|main)$ && "$#" -eq 4 ]]
[[ $(printf '%s\n' "$@" | sort -u | wc -l) == 4 ]]
mkdir -p "$stage" logs
pids=()
finish() {
    for p in "${pids[@]}"; do kill -TERM "$p" 2>/dev/null || true; done
    wait || true
    nvidia-smi --query-gpu=index,memory.used,utilization.gpu --format=csv
}
trap finish EXIT
trap 'exit 130' HUP INT TERM
i=0
for gpu in "$@"; do
    bash batch.sh "$gpu" "$i" "$python_bin" "$stage.jsonl" "$stage" \
        /dfs/scratch0/brando9/hf_cache/hub /dfs/scratch0/brando9/at1025_hf/hub \
        >> "logs/$stage.$i.log" 2>&1 &
    pids+=("$!")
    i=$((i+1))
done
failed=0
for p in "${pids[@]}"; do wait "$p" || failed=1; done
pids=()
wc -l "$stage"/*.jsonl
exit "$failed"
