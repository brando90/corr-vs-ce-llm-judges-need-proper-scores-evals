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
