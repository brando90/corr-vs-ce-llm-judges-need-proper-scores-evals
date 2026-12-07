"""Experiment 91 diagnostics: counts of histogram fallbacks (aux = -1), CE-fit optimizer failures, smallest 4-bin occupancy, stage-1 score SD, raw-Pearson norm, NaN Pearson.
Usage: python3 diag91.py ../results/raw_exp91_seeds1000_1199.csv ../results/diagnostics.md   (Claude Code, claude-sonnet-5-5, CPU)"""
import sys, pandas as pd, numpy as np
d = pd.read_csv(sys.argv[1]); out = []
fb = d[(d.method == "pearson_raw")].assign(fallback=lambda x: x.aux == -1).groupby(["scenario", "N"]).fallback.sum().unstack()
out += ["## Histogram fallbacks (training ratings all equal; per 200 seeds)", fb.to_string(), ""]
ce = d[d.method == "ce_fit"].assign(fail=lambda x: x.aux == 0).groupby(["scenario", "N"]).fail.sum().unstack()
out += ["## CE-fit optimizer did not report success (count of 200)", ce.to_string(), ""]
occ = d[d.method == "pearson_cal_4bin"].groupby(["scenario", "N"]).aux.agg(["min", "median"]).unstack(0)
out += ["## Smallest 4-bin training occupancy (min and median over seeds)", occ.to_string(), ""]
sd = d[d.method == "pearson_stage1_score_sd"].groupby(["scenario", "N"]).aux.median().unstack()
out += ["## Stage-1 (Pearson-fit) expected-score SD on training items, median", sd.round(4).to_string(), ""]
nrm = d[d.method == "pearson_raw"].query("aux >= 0").groupby(["scenario", "N"]).aux.median().unstack()
out += ["## Raw Pearson-fit ||W||, median", nrm.round(2).to_string(), ""]
nn = d.groupby(["method"]).apply(lambda g: g[["ce_excess", "pearson"]].isna().sum().to_dict())
out += ["## NaN counts by method", nn.to_string(), ""]
open(sys.argv[2], "w").write("\n".join(out)); print("\n".join(out))
