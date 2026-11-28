"""Counts, per budget, in how many of Experiment 59's 200 SNLI draws an image is shared across inner folds (original assignment), and the same count after grouping.
No calibration fits: only the replayed random stream. Run: python experiments/62_*/scripts/count_shared_images.py   (about ten seconds)."""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run_exp62 as X  # noqa: E402

for ni, n in enumerate(X.R.GRID):
    orig = grp = 0
    for draw in range(X.R.R_DRAWS):
        st = X.setup(X.NAME, ni, draw)
        g_L = [st["groups"][i] for i in st["L"]]
        orig += X.shared_image_items(g_L, st["folds_orig"]) > 0
        grp += X.shared_image_items(g_L, st["folds_grp"]) > 0
    print(f"n = {n:3d}: draws with an image shared across inner folds, original assignment {orig:3d} of {X.R.R_DRAWS}, grouped assignment {grp} of {X.R.R_DRAWS}")
