#!/usr/bin/env python3
"""Experiment 79 (12-01-2026): a few summary counts quoted in results.md that are not single cells of the tables
(reads results/fits.csv; writes results/extra_summaries.txt; deterministic)."""
from pathlib import Path

import numpy as np
import pandas as pd

RES = Path(__file__).resolve().parents[1] / "results"
PRIM = {"chaosnli_snli_d1": "brier", "chaosnli_mnli_d1": "brier", "chaosnli_alphanli_d1": "brier", "dices350_d1": "nrps", "dices990_d1": "nrps",
        "chaos3_qwen": "brier", "chaos3_llama": "brier", "hs2_qwen": "nrps", "hs2_qwen_ext": "nrps", "hs2_llama": "nrps"}
f = pd.read_csv(RES / "fits.csv")
x = f[(f.model == "M_human_bayes") & f.panel.isin(PRIM)]
x = x[x.metric == x.panel.map(PRIM)]
lines = ["Primary score, M_human with the Bayes floor; Exp 28 one rating per item (25 curves per method) plus the 5 LoRA panels with >= 8 budgets"]
for m, g in x.groupby("method"):
    lines.append(f"{m}: {len(g)} curves; c_irr lower 95% bound > 0 in {(g.intercept_lo > 0).sum()}; "
                 f"median c_irr / human Bayes floor {np.median(g.intercept / g.L_floor):.3f} (range {(g.intercept / g.L_floor).min():.3f} to {(g.intercept / g.L_floor).max():.3f}); "
                 f"median c_irr {g.intercept.median():.4f}")
(RES / "extra_summaries.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
