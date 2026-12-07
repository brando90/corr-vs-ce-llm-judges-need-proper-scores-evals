## Histogram fallbacks (training ratings all equal; per 200 seeds)
N         8     16    32    64    128   256   512   1024  2048  4096
scenario                                                            
S1           0     0     0     0     0     0     0     0     0     0
S2           0     0     0     0     0     0     0     0     0     0
S3           0     0     0     0     0     0     0     0     0     0

## CE-fit optimizer did not report success (count of 200)
N         8     16    32    64    128   256   512   1024  2048  4096
scenario                                                            
S1           0     0     0     0     0     0     0     0     0     0
S2           0     0     0     0     0     0     0     0     0     0
S3           0     0     0     0     0     0     0     0     0     0

## Smallest 4-bin training occupancy (min and median over seeds)
             min                  median                
scenario      S1      S2      S3      S1      S2      S3
N                                                       
8            2.0     2.0     2.0     2.0     2.0     2.0
16           4.0     4.0     4.0     4.0     4.0     4.0
32           8.0     8.0     8.0     8.0     8.0     8.0
64          16.0    16.0    16.0    16.0    16.0    16.0
128         32.0    32.0    32.0    32.0    32.0    32.0
256         64.0    64.0    64.0    64.0    64.0    64.0
512        128.0   128.0   128.0   128.0   128.0   128.0
1024       256.0   256.0   256.0   256.0   256.0   256.0
2048       512.0   512.0   512.0   512.0   512.0   512.0
4096      1024.0  1024.0  1024.0  1024.0  1024.0  1024.0

## Stage-1 (Pearson-fit) expected-score SD on training items, median
N         8       16      32      64      128     256     512     1024    2048    4096
scenario                                                                              
S1         0.0  0.0001  0.0001  0.0001  0.0002  0.0004  0.0007  0.0013  0.0027  0.0053
S2         0.0  0.0001  0.0001  0.0001  0.0002  0.0003  0.0005  0.0009  0.0020  0.0035
S3         0.0  0.0001  0.0001  0.0002  0.0003  0.0005  0.0008  0.0017  0.0024  0.0034

## Raw Pearson-fit ||W||, median
N         8     16    32    64    128   256   512   1024  2048  4096
scenario                                                            
S1        0.51  0.57  0.67  0.73  0.71  0.79  0.78  0.79  1.05  1.17
S2        0.60  0.89  1.18  1.34  1.62  1.65  1.92  2.08  2.33  2.53
S3        0.45  0.71  0.95  1.14  1.36  1.63  1.88  1.88  2.16  2.64

## NaN counts by method
method
ce_fit                           {'ce_excess': 0, 'pearson': 0}
histogram                     {'ce_excess': 0, 'pearson': 6000}
pearson_cal_4bin                 {'ce_excess': 0, 'pearson': 0}
pearson_cal_logit                {'ce_excess': 0, 'pearson': 0}
pearson_raw                      {'ce_excess': 0, 'pearson': 0}
pearson_raw_alt_start            {'ce_excess': 0, 'pearson': 0}
pearson_stage1_score_sd    {'ce_excess': 6000, 'pearson': 6000}

## Near-constant stage-1 score (AMENDMENT_02 item 7; added 12-07-2026 after the result review)
Stage-1 (Pearson-fit) expected-score SD on training items, 200 seeds per cell, counts below a threshold (no score was exactly constant: minimum 1.8e-9, exact zeros 0; histogram fallbacks 0):
| N | 8 | 16 | 32 | 64 | 128 | 256 | 512 | 1024 | 2048 | 4096 |
|---|---|---|---|---|---|---|---|---|---|---|
| SD < 1e-6, all 3 scenarios | 37 | 17 | 4 | 11 | 3 | 1 | 2 | 1 | 0 | 0 |
| SD < 1e-4, all 3 scenarios | 483 | 361 | 299 | 242 | 177 | 132 | 70 | 48 | 24 | 15 |
The calibrator standardises the score on the training items before the cubic features (`scripts/toy91.py` lines 130-132, SD floored at 1e-9), so a small scale alone does not break it. Mean-CE blow-ups of the logit calibrator (excess CE > 10 nats): 962 of 6000 fits, all at N <= 64 (N = 8: 542, 16: 317, 32: 93, 64: 10); 726 of those 962 (75%) have stage-1 SD < 1e-4, against 31% (1851 of 6000) of all fits. So blow-ups go with a near-constant score; I did not test that this is the cause (the nRPS medians of flat and non-flat fits differ little at N >= 32).
