"""Exp 99 stage 1: CPU sample-size plan from Exp 98 published summary statistics.
Approximation (normal, SE from 95% interval width), NOT a rerun of the group bootstrap (the human counts stay on the Mac).
Usage: python3 sample_size_plan.py primary_results.json out.json"""
import json, sys, math
from statistics import NormalDist
N=NormalDist()
d=json.load(open(sys.argv[1]))
cells=d['decision']['cells']
fam=6
out={}
def p_at(mean,se,k,shrink): return 2*(1-N.cdf(abs(mean*shrink)/(se/math.sqrt(k))))
rows=[]
for c,v in cells.items():
    se=(v['hi']-v['lo'])/(2*1.96)
    for shrink in (1.0,0.75,0.5):
        # smallest k (multiple of Exp 98 groups) with raw p <= alpha/m for m in {1,2 (Arena family of 2), 6}
        res={}
        for m in (1,2,6):
            thr=0.05/m
            k=1
            lo,hi=1,100000
            if p_at(v['mean'],se,1,shrink)<=thr: res[m]=1.0
            else:
                z=N.inv_cdf(1-thr/2)
                res[m]=round((z*se/(v['mean']*shrink))**2,2)
        rows.append(dict(cell=c,mean=round(v['mean'],2),se=round(se,2),shrink=shrink,
            p_at_k={k:round(p_at(v['mean'],se,k,shrink),4) for k in (1,2,4,8)},k_needed_raw_p_for_family_size=res))
json.dump(rows,open(sys.argv[2],'w'),indent=1)
for r in rows: print(r['cell'],r['mean'],r['se'],r['shrink'],r['p_at_k'],r['k_needed_raw_p_for_family_size'])
