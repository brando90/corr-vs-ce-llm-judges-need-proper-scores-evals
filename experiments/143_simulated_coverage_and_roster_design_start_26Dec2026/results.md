# Simulated coverage and roster design, 12-26-2026

**Status** Complete · [Dated document](https://docs.google.com/document/d/14yp9AFjen82V4WVoXqbPdPKo5i_4YB9FUvWEQANpc7o/edit)

**Last updated** 12-26-2026 12:57 CST

**TLDR** These examples illustrate why the nominal coverage of a test-only interval and the value of six new rosters depend on the design. No human-data estimate follows from the simulation.

| Phase | Evidence |
|---|---|
| Protocol | [21f6889](PROTOCOL.md) before execution |
| Simulation | Two byte-identical runs, [all counts](simulation.json) |
| Independent check | [Verified](verification.txt) all 33 scenarios including interval widths and counts |

## Simulated loss differences on a fixed split

Values are percentages [95% Wilson Monte Carlo intervals] over 2,000 simulated studies in each row. The nominal 95% percentile interval for a mean uses 1,999 resamples per study. The target is either zero across studies or the mean for the realized validation draw. The model adds a common validation effect with standard deviation 0.5 points in the validation rows. In the pairs rows, each adjacent pair shares a random effect with standard deviation one point. All groups have independent Gaussian noise with standard deviation one point.

| Groups | Scenario | Unit resampled | Coverage of zero | Coverage given validation | Mean width (points) |
|---:|---|---|---:|---:|---:|
| 10 | independent | Group | 90.05 [88.66, 91.29] | 90.05 [88.66, 91.29] | 1.135 |
| 10 | validation | Group | 65.70 [63.59, 67.75] | 90.45 [89.08, 91.66] | 1.134 |
| 10 | pairs | Group | 81.20 [79.43, 82.85] | 81.20 [79.43, 82.85] | 1.560 |
| 10 | pairs | Intact pair | 83.70 [82.02, 85.25] | 83.70 [82.02, 85.25] | 1.796 |
| 40 | independent | Group | 93.40 [92.23, 94.41] | 93.40 [92.23, 94.41] | 0.605 |
| 40 | validation | Group | 41.30 [39.16, 43.47] | 93.75 [92.60, 94.73] | 0.606 |
| 40 | pairs | Group | 86.35 [84.78, 87.79] | 86.35 [84.78, 87.79] | 0.852 |
| 40 | pairs | Intact pair | 92.45 [91.21, 93.53] | 92.45 [91.21, 93.53] | 1.031 |
| 100 | independent | Group | 94.35 [93.25, 95.28] | 94.35 [93.25, 95.28] | 0.388 |
| 100 | validation | Group | 29.50 [27.54, 31.54] | 93.80 [92.66, 94.78] | 0.387 |
| 100 | pairs | Group | 88.60 [87.13, 89.92] | 88.60 [87.13, 89.92] | 0.547 |
| 100 | pairs | Intact pair | 94.35 [93.25, 95.28] | 94.35 [93.25, 95.28] | 0.666 |

With a shared validation effect, larger test sets gave tighter intervals around the realized validation choice. Their coverage of the across-study target fell. Treating a pair of groups as one unit helped in the paired cases, with limited improvement at five pairs. These simulations do not supply a correction for the actual panels.

## Crossing new rosters with new tasks

Each simulated cell is the correlation-selected loss minus the proper-score-selected loss in points, positive favoring proper selection. The roster effect has the listed standard deviation (SD) and is shared over tasks. Task effects have SD 2 and are shared across rosters. Cell noise has SD 3. All components are independent centered Gaussian draws. Each row uses 5,000 studies for calibration and 5,000 further studies for evaluation. Each design is paired across effect sizes and methods. Percentages include 95% Wilson Monte Carlo intervals.

The calibrated interval uses the simulated distribution of the mean under that exact design. This is an illustration with known settings. The naive Student interval treats cells as independent. Coverage targets 95%. The last three columns show how often the lower endpoint exceeded a one-point margin at the listed true gain. At one point this is a false positive. At two and four it measures detection in that scenario, for one comparator only.

| Rosters | Tasks | Roster SD | Method | Coverage (%) | Median width | Gain 1 (%) | Gain 2 (%) | Gain 4 (%) |
|---:|---:|---:|---|---:|---:|---:|---:|---:|
| 2 | 2 | 1 | calibrated | 94.72 [94.07, 95.31] | 8.51 | 2.78 [2.36, 3.27] | 7.40 [6.71, 8.16] | 28.68 [27.44, 29.95] |
| 2 | 2 | 1 | naive | 90.66 [89.82, 91.44] | 9.71 | 4.60 [4.05, 5.22] | 8.98 [8.22, 9.80] | 25.64 [24.45, 26.87] |
| 2 | 2 | 4 | calibrated | 94.54 [93.88, 95.14] | 13.80 | 2.66 [2.25, 3.14] | 4.78 [4.22, 5.41] | 13.18 [12.27, 14.15] |
| 2 | 2 | 4 | naive | 86.30 [85.32, 87.23] | 12.84 | 6.98 [6.31, 7.72] | 10.22 [9.41, 11.09] | 21.46 [20.34, 22.62] |
| 2 | 8 | 1 | calibrated | 95.46 [94.85, 96.00] | 4.95 | 2.18 [1.81, 2.62] | 11.60 [10.74, 12.52] | 65.76 [64.43, 67.06] |
| 2 | 8 | 1 | naive | 86.30 [85.32, 87.23] | 3.77 | 6.96 [6.29, 7.70] | 24.02 [22.86, 25.22] | 79.76 [78.62, 80.85] |
| 2 | 8 | 4 | calibrated | 95.32 [94.70, 95.87] | 11.63 | 2.32 [1.94, 2.78] | 5.60 [5.00, 6.27] | 17.82 [16.78, 18.91] |
| 2 | 8 | 4 | naive | 55.72 [54.34, 57.09] | 4.49 | 22.70 [21.56, 23.88] | 33.24 [31.95, 34.56] | 58.32 [56.95, 59.68] |
| 2 | 16 | 1 | calibrated | 95.08 [94.45, 95.65] | 4.05 | 2.20 [1.83, 2.64] | 16.58 [15.57, 17.64] | 83.24 [82.18, 84.25] |
| 2 | 16 | 1 | naive | 78.60 [77.44, 79.71] | 2.60 | 10.80 [9.97, 11.69] | 39.30 [37.95, 40.66] | 94.56 [93.90, 95.16] |
| 2 | 16 | 4 | calibrated | 94.96 [94.32, 95.53] | 11.39 | 2.76 [2.34, 3.25] | 5.82 [5.20, 6.50] | 18.48 [17.43, 19.58] |
| 2 | 16 | 4 | naive | 40.40 [39.05, 41.77] | 2.99 | 30.44 [29.18, 31.73] | 42.82 [41.45, 44.20] | 68.38 [67.08, 69.65] |
| 6 | 2 | 1 | calibrated | 95.84 [95.25, 96.36] | 6.82 | 2.12 [1.76, 2.56] | 7.58 [6.88, 8.35] | 40.88 [39.52, 42.25] |
| 6 | 2 | 1 | naive | 77.50 [76.32, 78.64] | 4.22 | 11.18 [10.34, 12.08] | 26.24 [25.04, 27.48] | 68.30 [67.00, 69.58] |
| 6 | 2 | 4 | calibrated | 95.08 [94.45, 95.65] | 9.14 | 2.40 [2.01, 2.86] | 6.38 [5.74, 7.09] | 25.72 [24.53, 26.95] |
| 6 | 2 | 4 | naive | 78.68 [77.52, 79.79] | 6.14 | 10.66 [9.83, 11.55] | 20.00 [18.91, 21.13] | 48.28 [46.90, 49.67] |
| 6 | 8 | 1 | calibrated | 95.32 [94.70, 95.87] | 3.65 | 2.28 [1.90, 2.73] | 18.76 [17.70, 19.87] | 90.48 [89.64, 91.26] |
| 6 | 8 | 1 | naive | 74.48 [73.25, 75.67] | 2.10 | 12.84 [11.94, 13.80] | 47.72 [46.34, 49.11] | 98.08 [97.66, 98.43] |
| 6 | 8 | 4 | calibrated | 94.84 [94.19, 95.42] | 7.20 | 2.66 [2.25, 3.14] | 7.90 [7.18, 8.68] | 36.94 [35.61, 38.29] |
| 6 | 8 | 4 | naive | 56.12 [54.74, 57.49] | 2.87 | 21.90 [20.78, 23.07] | 39.82 [38.47, 41.18] | 79.18 [78.03, 80.28] |
| 6 | 16 | 1 | calibrated | 95.18 [94.55, 95.74] | 2.83 | 2.52 [2.12, 2.99] | 28.46 [27.23, 29.73] | 98.82 [98.48, 99.08] |
| 6 | 16 | 1 | naive | 70.62 [69.34, 71.87] | 1.49 | 15.34 [14.37, 16.37] | 64.70 [63.36, 66.01] | 99.94 [99.82, 99.98] |
| 6 | 16 | 4 | calibrated | 95.78 [95.19, 96.30] | 6.86 | 2.00 [1.65, 2.43] | 7.76 [7.05, 8.53] | 39.86 [38.51, 41.22] |
| 6 | 16 | 4 | naive | 44.92 [43.55, 46.30] | 2.00 | 27.50 [26.28, 28.75] | 49.18 [47.80, 50.57] | 87.60 [86.66, 88.48] |
| 12 | 2 | 1 | calibrated | 94.80 [94.15, 95.38] | 6.14 | 2.66 [2.25, 3.14] | 9.38 [8.60, 10.22] | 49.54 [48.16, 50.93] |
| 12 | 2 | 1 | naive | 64.44 [63.10, 65.76] | 2.83 | 18.14 [17.10, 19.23] | 39.70 [38.35, 41.06] | 84.70 [83.68, 85.67] |
| 12 | 2 | 4 | calibrated | 94.12 [93.43, 94.74] | 7.48 | 2.56 [2.16, 3.04] | 7.76 [7.05, 8.53] | 34.88 [33.57, 36.21] |
| 12 | 2 | 4 | naive | 72.08 [70.82, 73.31] | 4.24 | 13.58 [12.66, 14.56] | 28.50 [27.27, 29.77] | 65.92 [64.59, 67.22] |
| 12 | 8 | 1 | calibrated | 94.86 [94.21, 95.44] | 3.20 | 2.78 [2.36, 3.27] | 23.70 [22.54, 24.90] | 95.94 [95.36, 96.45] |
| 12 | 8 | 1 | naive | 62.62 [61.27, 63.95] | 1.47 | 18.52 [17.47, 19.62] | 61.42 [60.06, 62.76] | 99.64 [99.43, 99.77] |
| 12 | 8 | 4 | calibrated | 95.28 [94.66, 95.83] | 5.56 | 2.36 [1.97, 2.82] | 10.08 [9.28, 10.95] | 56.94 [55.56, 58.31] |
| 12 | 8 | 4 | naive | 55.16 [53.78, 56.53] | 2.08 | 23.04 [21.89, 24.23] | 49.16 [47.78, 50.55] | 92.04 [91.26, 92.76] |
| 12 | 16 | 1 | calibrated | 95.22 [94.59, 95.78] | 2.42 | 2.34 [1.96, 2.80] | 35.30 [33.99, 36.64] | 99.82 [99.66, 99.91] |
| 12 | 16 | 1 | naive | 62.26 [60.91, 63.59] | 1.05 | 18.06 [17.02, 19.15] | 77.80 [76.63, 78.93] | 99.98 [99.89, 100.00] |
| 12 | 16 | 4 | calibrated | 94.90 [94.25, 95.48] | 5.04 | 2.32 [1.94, 2.78] | 11.28 [10.43, 12.19] | 65.18 [63.85, 66.49] |
| 12 | 16 | 4 | naive | 43.50 [42.13, 44.88] | 1.47 | 28.66 [27.42, 29.93] | 58.14 [56.77, 59.50] | 96.08 [95.51, 96.58] |
| 24 | 2 | 1 | calibrated | 95.12 [94.49, 95.68] | 5.86 | 2.50 [2.10, 2.97] | 10.00 [9.20, 10.86] | 51.50 [50.11, 52.88] |
| 24 | 2 | 1 | naive | 49.40 [48.02, 50.79] | 1.95 | 24.96 [23.78, 26.18] | 49.42 [48.04, 50.81] | 90.94 [90.11, 91.70] |
| 24 | 2 | 4 | calibrated | 95.22 [94.59, 95.78] | 6.69 | 2.58 [2.18, 3.06] | 8.26 [7.53, 9.06] | 42.36 [41.00, 43.73] |
| 24 | 2 | 4 | naive | 62.62 [61.27, 63.95] | 2.96 | 18.30 [17.25, 19.40] | 38.86 [37.52, 40.22] | 81.26 [80.15, 82.32] |
| 24 | 8 | 1 | calibrated | 95.26 [94.64, 95.82] | 3.02 | 2.36 [1.97, 2.82] | 24.58 [23.41, 25.79] | 97.44 [96.96, 97.84] |
| 24 | 8 | 1 | naive | 51.14 [49.75, 52.52] | 1.03 | 24.52 [23.35, 25.73] | 73.68 [72.44, 74.88] | 99.92 [99.79, 99.97] |
| 24 | 8 | 4 | calibrated | 95.24 [94.61, 95.80] | 4.32 | 2.46 [2.07, 2.93] | 14.76 [13.80, 15.77] | 77.44 [76.26, 78.58] |
| 24 | 8 | 4 | naive | 50.26 [48.87, 51.65] | 1.50 | 24.74 [23.56, 25.96] | 58.08 [56.71, 59.44] | 98.20 [97.79, 98.53] |
| 24 | 16 | 1 | calibrated | 95.02 [94.38, 95.59] | 2.22 | 2.64 [2.23, 3.12] | 41.82 [40.46, 43.19] | 99.96 [99.85, 99.99] |
| 24 | 16 | 1 | naive | 48.76 [47.38, 50.15] | 0.74 | 25.80 [24.61, 27.03] | 86.56 [85.59, 87.48] | 100.00 [99.92, 100.00] |
| 24 | 16 | 4 | calibrated | 95.34 [94.72, 95.89] | 3.74 | 2.46 [2.07, 2.93] | 18.24 [17.19, 19.33] | 88.60 [87.69, 89.45] |
| 24 | 16 | 4 | naive | 41.36 [40.00, 42.73] | 1.06 | 29.18 [27.94, 30.46] | 68.34 [67.04, 69.61] | 99.56 [99.33, 99.71] |

The historical rosters cannot identify the new-roster variance used here. A fixed number of new rosters is a design proposal. To justify a power statement, obtain external pilot estimates for this target and account for the number of planned comparisons. See the [reading guide](HOW_TO_READ_RESULTS.md) for scope.

**TLDR-end:** [Selection study design] Calibration only describes the stated simulated settings. Shared task and roster effects can make independent-cell intervals misleading.
