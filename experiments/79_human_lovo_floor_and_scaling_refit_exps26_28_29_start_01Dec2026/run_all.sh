#!/usr/bin/env bash
# Experiment 79 (12-01-2026): full CPU pipeline. Zero API calls, zero GPUs. Usage: bash run_all.sh  (from this folder)
set -euo pipefail
unset OPENAI_API_KEY ANTHROPIC_API_KEY GEMINI_API_KEY XAI_API_KEY
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONHASHSEED=0
PY=${PY:-.venv/bin/python}
$PY scripts/prepare_inputs.py || [ $? -eq 2 ]   # SHA-256 pins; exit 2 = only the documented Exp 29 bundle-hash deviation
$PY scripts/check_lovo_numerics.py     # exact-fraction numerics (seed 20261201)
$PY scripts/compute_floors.py          # human floors per item
$PY scripts/run_exp28_curves.py --procs 10
$PY scripts/run_lora_curves.py --procs 9
$PY scripts/fit_and_test.py            # joint bootstrap, fits, Holm, hypotheses
$PY scripts/build_tables.py
$PY scripts/make_figures.py
