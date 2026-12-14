#!/bin/bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
cd /lfs/skampere2/0/brando9/cevc_overnight_13dec/repo/experiments/96_frontier_judge_confirmatory_extension_cli_verbalized_and_base_rate_restricted_start_14Dec2026/scripts
/lfs/skampere2/0/brando9/.virtualenvs/venv_for_poetry/bin/python run_exp96.py --label "Part D descriptive base-rate-restricted" --judges google/gemma-3-12b-it,Qwen/Qwen2.5-7B-Instruct,microsoft/Phi-3.5-mini-instruct,mistralai/Mistral-7B-Instruct-v0.3,google/gemma-3-27b-it --sets dynasent_r1 --items /lfs/skampere2/0/brando9/cevc_overnight_13dec/items/items.jsonl --forecasts /lfs/skampere2/0/brando9/cevc_overnight_13dec/forecasts --workers 24 --outdir results_partD_dynasent_r1
/lfs/skampere2/0/brando9/.virtualenvs/venv_for_poetry/bin/python run_exp96.py --label "Part D descriptive base-rate-restricted" --judges meta-llama/Llama-3.1-8B-Instruct,google/gemma-3-12b-it,Qwen/Qwen2.5-7B-Instruct,google/gemma-3-27b-it --sets dynasent_r2 --items /lfs/skampere2/0/brando9/cevc_overnight_13dec/items/items.jsonl --forecasts /lfs/skampere2/0/brando9/cevc_overnight_13dec/forecasts --workers 24 --outdir results_partD_dynasent_r2
echo PARTD_DONE
