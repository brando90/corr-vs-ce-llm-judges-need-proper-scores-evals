#!/bin/bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
cd /lfs/skampere2/0/brando9/cevc_overnight_13dec/repo/experiments/97_posthoc_dynasent_cramers_v_selector_and_four_way_brier_check_start_14Dec2026/scripts
/lfs/skampere2/0/brando9/.virtualenvs/venv_for_poetry/bin/python run_exp97.py --items /lfs/skampere2/0/brando9/cevc_overnight_13dec/items/items.jsonl --forecasts /lfs/skampere2/0/brando9/cevc_overnight_13dec/forecasts --workers 20 --outdir results_3way_with_V &
/lfs/skampere2/0/brando9/.virtualenvs/venv_for_poetry/bin/python run_exp97.py --fourway --items /lfs/skampere2/0/brando9/cevc_overnight_13dec/items/items.jsonl --forecasts /lfs/skampere2/0/brando9/cevc_overnight_13dec/forecasts --workers 20 --outdir results_4way_brier_with_V &
wait; echo E97_DONE
