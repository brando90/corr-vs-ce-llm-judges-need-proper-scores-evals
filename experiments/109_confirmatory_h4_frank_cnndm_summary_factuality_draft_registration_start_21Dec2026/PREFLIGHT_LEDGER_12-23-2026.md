# Experiment 109 Pre-Forecast GPU Budget Ledger (2026-12-23)

This ledger reconciles real observed SNAP GPU wall-clock time from Experiments 99 and 100 on `skampere2.stanford.edu` before freezing Experiment 109 (`0` Experiment 109 forecasts on disk or `/lfs`).

## Reconciled Series GPU Usage (`skampere2.stanford.edu`)

| Experiment | Stage | Observed Wall-Clock (s) | Observed GPU-Hours | Source on `skampere2` |
| --- | --- | ---: | ---: | --- |
| Experiment 99 (Arena 140k, 7 OW judges) | Pilot | 2,129 | 0.591 | `/lfs/skampere2/0/brando9/exp99/out_pilot/summary.json` |
| Experiment 99 (Arena 140k, 7 OW judges) | Primary | 8,609 | 2.391 | `/lfs/skampere2/0/brando9/exp99/out_primary/summary.json` |
| Experiment 100 (XSumFaith, 7 OW judges) | Pilot | 449 | 0.125 | `/lfs/skampere2/0/brando9/exp100/out_pilot/summary.json` |
| Experiment 100 (XSumFaith, 7 OW judges) | Primary | 1,125 | 0.313 | `/lfs/skampere2/0/brando9/exp100/out_primary/summary.json` |
| **Combined Prior Series Total** | **Exps 99 + 100** | **12,312** | **3.420** | Verified `2026-12-23` |

## Remaining Series Budget vs. Experiment 109 Cap

- **Series cap:** `6.000` GPU-hours (`21,600` s)
- **Prior used (Exps 99 + 100):** `3.420` GPU-hours (`12,312` s)
- **Remaining under series cap:** **`2.580` GPU-hours (`9,288` s)**
- **Experiment 109 hard cap:** `1.500` GPU-hours (`5,400` s)
- **Budget check:** **PASS** (`2.580 >= 1.500` GPU-hours).
- **Cash spend:** `$0.00` (institutional SNAP H200 GPU; empty GPU only `<= 1,000 MiB` and `0` compute apps).
