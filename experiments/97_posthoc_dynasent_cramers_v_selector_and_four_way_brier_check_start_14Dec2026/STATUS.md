# Exp 97 STATUS (14 Dec 2026)

POST HOC, descriptive. Requested as an optional check on 14 Dec 2026. Uses Exp 94 data (already seen), DynaSent R1 and R2, all 7 open-weight judges.

- 3-way (collapsed, nRPS, as in Exp 94) with an added Cramer's V selector: outdir results_3way_with_V
- 4-way (counts4, no collapse, Brier) with the V selector: outdir results_4way_brier_with_V

RUNNING: SNAP skampere2, nohup scripts/run97.sh, log cevc_overnight_13dec/logs/exp97.log
NEXT: summarize per-set regret differences (V minus C, A minus C, AP minus C), write README, commit.
