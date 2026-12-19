"""Exp 99 lookups on lmarena-ai/arena-human-preference-140k (public, ungated). Prints facts; no model, no labels used for any selection.
Usage: python3 inspect_arena140k.py <snapshot_dir>"""
import sys, glob, json, hashlib, re, collections
import pyarrow.parquet as pq
snap=sys.argv[1]
files=sorted(glob.glob(snap+'/data/*.parquet'))
print('files',len(files))
n=0; win=collections.Counter(); order=collections.Counter(); turns=collections.Counter(); sess=collections.Counter()
cols=None; ex=None; firstprompt=collections.Counter(); lens=[]; lang=collections.Counter()
for f in files:
    pf=pq.ParquetFile(f)
    if cols is None: cols=pf.schema_arrow.names; print('columns',cols)
    for b in pf.iter_batches(batch_size=4000):
        d=b.to_pylist()
        for r in d:
            n+=1; win[r['winner']]+=1; order[r['evaluation_order']]+=1
            ca=r['conversation_a']; turns[len(ca)//2]+=1
            sess[r['evaluation_session_id']]+=1
            if ex is None: ex=r
            u=ca[0]['content']
            u=u if isinstance(u,str) else ''.join(p.get('text') or '' for p in u)
            firstprompt[hashlib.sha256(re.sub(r'\s+',' ',u.strip().lower()).encode()).hexdigest()]+=1
print('rows',n); print('winner',dict(win)); print('evaluation_order',dict(sorted(order.items())[:6]))
print('turns(conv_a pairs)',dict(sorted(turns.items())[:6]))
print('distinct sessions',len(sess),'distinct first-prompts',len(firstprompt),'prompts with >1 row',sum(1 for v in firstprompt.values() if v>1))
print('example keys',{k:(str(v)[:150]) for k,v in ex.items() if k not in('conversation_a','conversation_b','full_conversation')})
print('conv_a example',json.dumps(ex['conversation_a'])[:600])
