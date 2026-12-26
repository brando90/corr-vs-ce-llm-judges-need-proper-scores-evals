"""Numerical sensitivity only. Reuse registered choices and test definitions unchanged."""
from pathlib import Path
import hashlib
import json
import numpy as np

HERE=Path(__file__).resolve().parent
def read(p):
    return json.loads(p.read_bytes())

def array(p):
    assert hashlib.sha256(p.read_bytes()).hexdigest()==read(p.with_suffix('.json'))['output_sha256']
    rows=list(map(json.loads,p.read_bytes().splitlines()))
    assert len(set(row['id'] for row in rows))==len(rows)==900
    return [r['id'] for r in rows], np.array([r['p'] for r in rows])

def compare():
    a,b=HERE,HERE/'batch_one'
    models={}
    for key in ('00','06','07','09'):
        r,s=[p/'predictions'/f'{key}.jsonl' for p in (a,b)]
        m,n=[read(p.with_suffix('.json')) for p in (r,s)]
        assert n['batch']==1
        for f in ('torch','transformers','weights_manifest_sha256','prompt_sha256','digit_ids','pin',
                  'python','device','accelerator','dtype','template','model_index','context','threads'):
            assert m[f]==n[f], f
        ids,p=array(r)
        ids2,q=array(s)
        assert ids==ids2
        tv=.5*np.abs(q-p).sum(1)
        models[key]=dict(rows=len(p),modal_changes=int((q.argmax(1)!=p.argmax(1)).sum()),
                         max_tvd=float(tv.max()),median_tvd=float(np.median(tv)),mean_tvd=float(tv.mean()))
    out=dict(models=models,n=sum(d['rows'] for d in models.values()),
             modal_changes=sum(d['modal_changes'] for d in models.values()))
    for k,root in [('registered',a),('batch_one',b)]:
        t=read(root/'scores.json')
        assert t['lock_sha256']==hashlib.sha256((root/'lock.json').read_bytes()).hexdigest()
        out[k]=dict(choices={s:x['selected'] for s,x in t['arms'].items()},primary=t['primary'],
                    risk={s:x['rps']['value'] for s,x in t['policies'].items()},
                    stable_fraction=t['stability']['contrasts']['constant_minus_rps']['positive'])
    out['same_choices']=out['registered']['choices']==out['batch_one']['choices']
    print(json.dumps(out,indent=2,sort_keys=True,allow_nan=False))

if __name__=='__main__':
    compare()
