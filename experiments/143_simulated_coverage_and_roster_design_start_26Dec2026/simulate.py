"""Design stress tests only. No measurements, model calls or paper labels."""
from itertools import product
import json
import numpy as np
from scipy.stats import binomtest, t

SEED=202612260143


def frequency(flags):
    n=len(flags)
    hits=int(np.count_nonzero(flags))
    interval=binomtest(hits,n).proportion_ci(.95,method="wilson")
    return dict(count=hits,n=n,value=hits/n,mc95=list(map(float,interval)))


def intervals(x,rng,b=1999,chunk=16):
    n,g=x.shape
    out=np.empty((n,2))
    for start in range(0,n,chunk):
        sub=x[start:start+chunk]
        index=rng.integers(g,size=(len(sub),b,g),dtype=np.int16)
        draws=np.take_along_axis(sub[:,None,:],index,axis=2).mean(2)
        out[start:start+chunk]=np.quantile(draws,[.025,.975],axis=1,method="linear").T
    return out


def coverage(x,conditional,rng):
    ci=intervals(x,rng)
    def covered(target):
        return frequency((ci[:,0]<=target)&(target<=ci[:,1]))
    return dict(population=covered(0.),conditional=covered(conditional),
                width=float((ci[:,1]-ci[:,0]).mean()))


def split_study(g,scenario,rng,n=2000):
    x=rng.standard_normal((n,g))
    common=np.zeros(n)
    if scenario=='validation':
        common=.5*rng.standard_normal(n)
        x+=common[:,None]
    if scenario=='pairs':
        x+=np.repeat(rng.standard_normal((n,g//2)),2,axis=1)
    row=dict(groups=g,scenario=scenario,ordinary=coverage(x,common,rng))
    if scenario=='pairs':
        row['intact']=coverage(x.reshape(n,g//2,2).mean(2),common,rng)
    return row


def crossed(r,k,s,rng,n=5000):
    def studies():
        return (rng.standard_normal((n,r,1))*s+2*rng.standard_normal((n,1,k))
                +3*rng.standard_normal((n,r,k)))
    cal=studies().mean((1,2))
    quantile=np.quantile(abs(cal),.95,method="linear")
    test=studies().reshape(n,-1)
    avg=test.mean(1)
    naive=t.ppf(.975,r*k-1)*test.std(1,ddof=1)/(r*k)**.5
    def measure(half_width):
        return dict(coverage=frequency(abs(avg)<=half_width),median_width=float(2*np.median(half_width)),
                    power={str(d):frequency(avg+d-half_width>1) for d in [1,2,4]})
    return dict(rosters=r,tasks=k,roster_sd=s,
                methods=dict(calibrated=measure(quantile),naive=measure(naive)))


def main():
    streams=iter(map(np.random.default_rng,np.random.SeedSequence(SEED).spawn(33)))
    split=[split_study(g,sc,next(streams)) for g,sc in product((10,40,100),('independent','validation','pairs'))]
    grid=[crossed(r,k,s,next(streams)) for r,k,s in product((2,6,12,24),(2,8,16),(1,4))]
    assert next(streams,None) is None
    print(json.dumps(dict(seed=SEED,split=split,grid=grid),sort_keys=True,indent=2,allow_nan=False))


if __name__=='__main__':
    main()
