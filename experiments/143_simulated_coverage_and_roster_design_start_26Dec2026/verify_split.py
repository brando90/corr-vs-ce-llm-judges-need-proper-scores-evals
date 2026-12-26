"""Independent index arithmetic and order-statistic replay of the simulated group intervals."""
from pathlib import Path
import json
import numpy as np

def replay(x, shift, rng, report):
    n,g=x.shape
    # Flatten group offsets and compute order statistics, without calling the producer.
    all_limits=[]
    for block in np.split(x,n//16):
        ix=rng.integers(0,g,size=(16,1999,g),dtype=np.int16)
        ids=ix+np.arange(16)[:,None,None]*g
        means=block.ravel()[ids].sum(axis=2)/g
        means.partition([49,50,1948,1949],axis=1)
        all_limits.append([.05*means[:,49]+.95*means[:,50],.95*means[:,1948]+.05*means[:,1949]])
    lo,hi=np.hstack(all_limits)
    assert np.isclose((hi-lo).mean(),report['width'],atol=1e-12,rtol=0)
    for name,target in [('population',0),('conditional',shift)]:
        hits=int(((target>=lo)&(target<=hi)).sum())
        saved=report[name]
        assert hits==saved['count'] and hits/n==saved['value'] and n==saved['n']
        for endpoint in saved['mc95']:
            z=abs(hits-n*endpoint)/(n*endpoint*(1-endpoint))**.5
            assert abs(z-1.959963984540054)<1e-10

if __name__=='__main__':
    rows=json.loads(Path(__file__).with_name('simulation.json').read_bytes())['split']
    assert len(rows)==9
    for i,row in enumerate(rows):
        rng=np.random.default_rng(np.random.SeedSequence(202612260143,spawn_key=(i,)))
        g=[10,40,100][i//3]
        assert row['groups']==g and row['scenario']==['independent','validation','pairs'][i%3]
        x=rng.normal(size=(2000,g))
        shift=0
        if i%3==1:
            shift=rng.normal(scale=.5,size=2000)
            x+=shift[:,None]
        if i%3==2:
            u=rng.normal(size=(2000,g//2))
            x[:,::2]+=u
            x[:,1::2]+=u
        replay(x,shift,rng,row['ordinary'])
        if i%3==2:
            replay((x[:,::2]+x[:,1::2])/2,0,rng,row['intact'])
    print('PASS 9 simulated designs, 12 mean widths, 24 coverage counts and Wilson intervals.')
